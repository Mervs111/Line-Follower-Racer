// LineFollower.h — library utama robot line follower LFM X1 (ESP32 DevKit, 12 sensor QRE1113 + mux, TB6612FNG).
// Fungsi di sini dipanggil langsung oleh blok Mind+ (1 blok = 1 fungsi), jadi namanya dijaga tetap.
// Aturan: tanpa delay() dan String di jalur kendali; kompatibel Arduino-ESP32 core 2.x dan 3.x.
#pragma once

#include <Arduino.h>

#include "LfCompat.h"
#include "Pins.h"
#include "RobotConfig.h"

#define LF_VERSION "0.1.0"

// Nomor tombol board interface, urut kiri -> kanan.
enum LfButton : uint8_t { BTN_NONE = 0, BTN_BACK = 1, BTN_UP = 2, BTN_OK = 3, BTN_DOWN = 4, BTN_NEXT = 5 };

// ---- Path planning per indeks (gaya blok Ichiduino): tiap indeks = pemicu -> aksi -> ikuti garis sejauh mm.
// Pemicu: kapan aksi dijalankan.
enum LfTrigger : uint8_t {
  TRIG_JUNCTION = 0,  // persimpangan apa saja (cabang kiri atau kanan)
  TRIG_LEFT = 1,      // ada cabang kiri
  TRIG_RIGHT = 2,     // ada cabang kanan
  TRIG_BOTH = 3,      // cabang kiri dan kanan (simpang T dari batang / perempatan)
  TRIG_END = 4,       // garis habis (ujung garis)
  TRIG_DIRECT = 5     // langsung, tanpa menunggu sensor
};
// Aksi di persimpangan. Belok dan berhenti dilakukan dengan poros roda tepat di tengah persimpangan (encoder).
enum LfAction : uint8_t {
  ACT_FORWARD = 0,  // lurus melewati persimpangan
  ACT_LEFT = 1,     // belok kiri (putar di tempat sampai garis kiri terkunci sensor tengah)
  ACT_RIGHT = 2,    // belok kanan
  ACT_UTURN = 3,    // putar balik
  ACT_STOP = 4      // berhenti (akhir rute)
};
enum LfRouteState : uint8_t { ROUTE_IDLE = 0, ROUTE_RUNNING = 1, ROUTE_DONE = 2, ROUTE_FAILED = 3 };

struct LfStep {
  uint8_t trigger;    // LfTrigger
  uint8_t action;     // LfAction
  uint8_t speed;      // PWM ikut garis sesudah aksi (dipakai sampai indeks berikutnya beraksi)
  uint16_t followMm;  // sesudah aksi: ikuti garis sejauh ini dulu, pemicu berikutnya belum dicek
  bool whiteLine;     // sesudah aksi ikuti garis putih (false = hitam)
};

// Catatan waktu mulai (ms) untuk penghitung yang memakai 0 = "belum mulai". Jangan memakai millis() | 1: pada milidetik genap
// hasilnya 1 ms di depan, selisih tak bertandanya meluap, dan batas waktu langsung dianggap lewat (ditemukan 19/12).
inline uint32_t lfStampMs() {
  const uint32_t t = millis();
  return t ? t : 1;
}

class LineFollower {
 public:
  static constexpr uint8_t SENSOR_COUNT = Config::SENSOR_COUNT;

  // Inisialisasi semua pin dan muat kalibrasi dari NVS. Panggil sekali di setup().
  // Motor tetap mati (STBY LOW) sampai motor() dipanggil.
  void begin();

  // ---------------------------------------------------------------- sensor mentah
  // Baca 12 sensor lewat mux ke out[0..11] (S1 paling kiri .. S12 paling kanan), nilai ADC 0-4095.
  // QRE1113 dengan pull-up: makin gelap permukaan, makin besar nilainya.
  void readRaw(uint16_t out[]);
  // Uji hardware: pilih kanal mux 0..15 (S1 = kanal MUX_FIRST_CHANNEL) lalu baca ADC; kanal TETAP terpilih sesudahnya
  // supaya tegangan pin S0..S3 bisa diukur multimeter.
  uint16_t readMuxChannel(uint8_t ch);

  // ---------------------------------------------------------------- kalibrasi
  // Kalibrasi selama durationMs. spin = false: geser robot melintasi garis dengan tangan (semua sensor harus
  // pernah melihat garis dan lantai). spin = true: robot berayun kiri-kanan sendiri di atas garis.
  // Min/max tiap sensor disimpan ke NVS (Preferences). Return true kalau ke-12 sensor melihat beda gelap-terang.
  // Menunggu sampai selesai (tanpa delay(); loop millis()).
  bool calibrate(uint16_t durationMs = 3000, bool spin = false);
  // Versi tanpa menunggu (untuk menu OLED): start, update berulang-ulang, lalu finish.
  // mask = sensor yang dikalibrasi (bit i = S(i+1)), mis. CAL_S1_S6 lalu CAL_S7_S12: hasil sensor di luar mask tidak
  // berubah. Kalau belum pernah ada kalibrasi sama sekali, sensor di luar mask dianggap mati sampai gilirannya.
  static constexpr uint16_t CAL_ALL = (uint16_t)((1u << SENSOR_COUNT) - 1);
  static constexpr uint16_t CAL_S1_S6 = (uint16_t)((1u << (SENSOR_COUNT / 2)) - 1);
  static constexpr uint16_t CAL_S7_S12 = (uint16_t)(CAL_ALL & ~CAL_S1_S6);
  void calibrationStart(uint16_t mask = CAL_ALL);
  void calibrationUpdate();
  bool calibrationFinish(bool save = true);
  // Penutup untuk kalibrasi putih: calibrationStart(), calibrationUpdate() berulang selagi robot DIAM dengan ke-12
  // sensor di atas putih, lalu fungsi ini. Putih tiap sensor = rata-rata bacaan, hitam = blackRaw (tidak diukur).
  // Sensor yang bacaannya loncat-loncat atau terlalu gelap dimatikan. Tidak bisa mengenali sensor yang macet di angka
  // kecil (terlihat seperti putih sempurna): cek dengan menggeser garis. Return true kalau semua sensor di mask baik.
  bool calibrationFinishWhite(uint16_t blackRaw = Config::WHITE_CAL_BLACK_RAW, bool save = true);
  // Muat kalibrasi dari NVS (begin() sudah memanggilnya). false kalau belum pernah kalibrasi.
  bool loadCalibration();
  bool saveCalibration();
  bool isCalibrated() const { return calibrated_; }
  // Sensor yang dikalibrasi oleh calibrationStart() terakhir.
  uint16_t calibrationMask() const { return calMask_; }
  // Bit i = 1 kalau sensor S(i+1) gagal di kalibrasi terakhir (beda gelap-terang terlalu kecil).
  uint16_t calibrationBadMask() const { return calBadMask_; }
  // Bagian dari calibrationBadMask() yang gagal karena loncat-loncat di kalibrasi putih terakhir.
  uint16_t calibrationNoisyMask() const { return calNoisyMask_; }
  // Urutan sensor dibalik (S1 <-> S12) tanpa mengubah kode, mis. kalau "garis di kiri" terbaca di kanan. Kalibrasi
  // ikut dibalik; di NVS kalibrasi selalu disimpan menurut urutan kanal mux, jadi tidak rusak saat urutan diganti.
  void setSensorReversed(bool reversed);
  bool sensorReversed() const { return sensorReversed_; }
  const uint16_t* calibrationMin() const { return calMin_; }
  const uint16_t* calibrationMax() const { return calMax_; }

  // Penyesuaian otomatis saat mulai (19/12). Robot DIAM dengan garis di bawah sensor (bukan di persimpangan): putih dibaca
  // ulang dari sensor di luar garis, putih sensor di garis dan tetangganya ditaksir dari situ, hitam diskalakan dari sensor
  // di garis. Berlaku sampai penyesuaian atau kalibrasi berikutnya, tidak disimpan, dan selalu dihitung dari kalibrasi
  // tersimpan (tidak menumpuk). Kalau bacaan meragukan, kalibrasi tersimpan dipakai apa adanya. Menunggu ±0,15 s.
  enum Adapt : uint8_t { ADAPT_NONE, ADAPT_OK, ADAPT_OFF, ADAPT_WHITE_LINE, ADAPT_NO_CAL, ADAPT_UNSTABLE, ADAPT_NO_LINE, ADAPT_ODD };
  Adapt adaptStart();
  void setAutoAdapt(bool on) { adaptOn_ = on; }
  bool autoAdapt() const { return adaptOn_; }
  Adapt adaptResult() const { return adapt_; }
  // Sensor yang gelap di luar garis (ADAPT_ODD) atau bacaannya goyang (ADAPT_UNSTABLE), bit i = S(i+1).
  uint16_t adaptOddMask() const { return adaptOdd_; }

  // ---------------------------------------------------------------- garis
  // true = garis hitam di lantai putih (default), false = garis putih di lantai hitam.
  void setLineColor(bool blackOnWhite);
  bool lineIsBlack() const { return blackLine_; }
  // Baca ulang ke-12 sensor (disaring: nilai tengah 3 bacaan terakhir) dan hitung posisi. Fungsi di bawah memanggilnya sendiri kalau bacaan terakhir
  // lebih tua dari 0,5 ms, jadi biasanya tidak perlu dipanggil manual.
  void readSensors();
  // Nilai sensor ternormalisasi 0-1000 (1000 = tepat di atas garis). n = 1..12 (S1 paling kiri).
  uint16_t sensorValue(uint8_t n);
  // Array 12 nilai ternormalisasi dari bacaan terakhir (tanpa membaca ulang).
  const uint16_t* sensorValues() const { return val_; }
  // Bacaan terakhir apa adanya, tanpa membaca ulang dan tanpa mengubah hitungan cabang (siaran ke halaman web).
  struct SensorFrame {
    const uint16_t* raw;  // mentah asli, belum disaring
    const uint16_t* val;  // 0-1000
    int pos;
    bool line, left, right;
  };
  SensorFrame lastFrame() const { return {hist_[histPos_], val_, position_, lineSeen_, branchL_, branchR_}; }
  uint32_t sensorAgeUs() const { return micros() - lastReadUs_; }
  // Lama membaca ke-12 sensor satu kali (us), diukur di bacaan terakhir.
  uint16_t scanUs() const { return scanUs_; }
  // Bit i = 1 kalau sensor S(i+1) melihat garis (nilai >= 500).
  uint16_t sensorPattern();
  // Posisi garis -1000..1000: 0 = tengah, + = garis di kanan robot, -1000/1000 = di bawah S1/S12.
  // Rata-rata berbobot memakai koordinat x busur sensor (rev B). Garis hilang -> nilai ujung sisi terakhir.
  int position();
  bool lineDetected();
  // Jumlah sensor yang melihat garis.
  uint8_t sensorsOnLine();

  // Ambang garis: nilai ternormalisasi (0-1000) mulai sensor dianggap melihat garis (pola sensor, cabang, kunci belok).
  // Derau: nilai sampai sebesar ini tidak ikut menghitung posisi. Derau selalu di bawah ambang. Bawaan
  // Config::LINE_THRESHOLD dan Config::NOISE_FLOOR.
  void setLineThreshold(int v) {
    threshold_ = constrain(v, 100, 900);
    setNoiseFloor(noiseFloor_);
  }
  int lineThreshold() const { return threshold_; }
  void setNoiseFloor(int v) { noiseFloor_ = constrain(v, 0, threshold_ - 50); }
  int noiseFloor() const { return noiseFloor_; }

  // ---------------------------------------------------------------- persimpangan
  // Cabang kiri / kanan: sensor lengan (S1-S3 / S10-S12, |x| >= 28 mm) melihat garis. Di garis lurus garis 2 cm
  // tidak sampai ke sensor ini kecuali robot melenceng > ±16 mm. Harus terlihat Config::BRANCH_CONFIRM bacaan
  // berturut-turut, supaya satu bacaan yang loncat tidak dianggap persimpangan.
  bool branchLeft();
  bool branchRight();
  // Ada persimpangan: cabang kiri atau kanan terlihat (simpang T, simpang 4, ujung garis melintang).
  bool junction();

  // ---------------------------------------------------------------- motor
  // Kecepatan motor kiri dan kanan -255..255 (+ = maju, 0 = rem). Arah tiap motor bisa dibalik di RobotConfig.h.
  void motor(int left, int right);
  // Rem kedua motor (short brake TB6612).
  void stop();
  // Lepas kedua motor (STBY LOW, roda bebas). motor() berikutnya menyalakan lagi.
  void release();
  // Kompensasi tegangan (default nyala): PWM dikali 6,0 V / V_baterai supaya motor 6 V tidak kelebihan tegangan
  // dan kecepatan tidak berubah saat baterai turun. motor(255, 255) = setara 6 V di motor.
  void setVoltageCompensation(bool on) { voltageComp_ = on; }
  // Batas percepatan maju (mm/s², 0 = mati) untuk follow(), maju lurus di rute, dan forwardMm(): PWM dasar naik
  // bertahap supaya hidung robot tidak terangkat. Rem, belok, dan motor() langsung tidak dibatasi.
  // Default Config::ACCEL_MAX_MM_S2.
  void setAccelLimit(float mmPerS2) { accelMmS2_ = mmPerS2 > 0.0f ? mmPerS2 : 0.0f; }
  float accelLimit() const { return accelMmS2_; }
  // Balik arah motor (bawaan Config::MOTOR_L_INVERT / MOTOR_R_INVERT).
  void setMotorInvert(bool left, bool right) {
    motInvL_ = left;
    motInvR_ = right;
  }
  bool motorInverted(bool right) const { return right ? motInvR_ : motInvL_; }
  // Penyeimbang motor (persen, -30..30): + = motor kanan diperlambat, - = motor kiri. Berlaku untuk semua gerakan.
  void setMotorTrim(float percent) { trim_ = constrain(percent, -30.0f, 30.0f); }
  float motorTrim() const { return trim_; }

  // ---------------------------------------------------------------- encoder
  // Hitungan encoder sejak begin()/resetEncoders() (+ = maju). Bawaan 840 hitungan per putaran roda (RobotConfig.h).
  long encoderLeft();
  long encoderRight();
  void resetEncoders();
  // Jarak tempuh rata-rata kedua roda sejak reset (mm).
  float distanceMm();
  // Sudut putar robot sejak reset (derajat, + = berlawanan jarum jam / ke kiri), dari selisih encoder.
  float headingDeg();
  // Ukuran roda hasil ukur: hitungan per putaran roda (100..5000), diameter ban (20..80 mm), jarak tengah ban kiri-kanan
  // (50..200 mm). Nilai di luar rentang diabaikan (yang lama tetap). Bawaan dari RobotConfig.h.
  void setWheelCal(int cpr, float diameterMm, float trackMm);
  int encoderCpr() const { return cpr_; }
  float wheelDiameterMm() const { return wheelMm_; }
  float wheelTrackMm() const { return trackMm_; }
  float mmPerCount() const { return mmPerCount_; }
  // Balik arah hitungan encoder (bawaan Config::ENC_L_INVERT / ENC_R_INVERT); hitungan mulai lagi dari 0.
  void setEncoderInvert(bool left, bool right);
  bool encoderInverted(bool right) const { return right ? encInvR_ : encInvL_; }
  // Level pin encoder sekarang (bit 0 = A, bit 1 = B), untuk uji kabel.
  static uint8_t encoderPins(bool right);

  // ---------------------------------------------------------------- PID ikut garis
  // Satu langkah PID ikut garis pada laju tetap 1 kHz; kalau dipanggil lebih cepat langsung return.
  // Panggil terus-menerus di loop() tanpa delay(). speed = PWM dasar 0..255.
  // kp per satuan posisi (posisi -1000..1000), kd per perubahan posisi tiap 1 ms.
  // Titik awal tuning (dari simulasi): follow(120, 0.07, 3.5).
  void follow(int speed, float kp, float kd);
  // Lupakan error sebelumnya (suku D mulai dari nol). follow() melakukannya sendiri sesudah jeda > 20 ms.
  void resetFollow() { followStarted_ = false; }
  // Penghalus PID (19/12). dMs: perubahan posisi (suku D) diratakan dengan konstanta waktu ini. zone: posisi sampai
  // +-zone dianggap tepat di tengah; di luarnya dikurangi zone, jadi koreksi tidak melompat di batasnya. 0 = mati.
  void setSmoothing(int dMs, int zone) {
    dFilterMs_ = constrain(dMs, 0, 100);
    deadZone_ = constrain(zone, 0, 200);
  }
  int dFilterMs() const { return dFilterMs_; }
  int deadZone() const { return deadZone_; }
  // Garis hilang selama ini saat ikut garis / rute = berhenti (ms).
  void setLostStopMs(int ms) { lostStopMs_ = (uint16_t)constrain(ms, 50, 3000); }
  uint16_t lostStopMs() const { return lostStopMs_; }
  // follow() yang mengerem lalu melambat ke cornerSlow() selama cabang / tikungan tajam terlihat atau garis hilang,
  // dan kembali ke speed CORNER_HOLD_MS sesudahnya. cornerSlow() 0 = sama dengan follow().
  void followCorner(int speed, float kp, float kd);
  // PWM pelan di cabang dan sebelum belok di rute (0 = mati). Default Config::CORNER_PWM.
  void setCornerSlow(int pwm) { cornerPwm_ = pwm > 0 ? (pwm < 255 ? pwm : 255) : 0; }
  int cornerSlow() const { return cornerPwm_; }
  // Koreksi PID terakhir (selisih PWM kiri-kanan / 2), untuk tampilan/log.
  int lastCorrection() const { return lastCorrection_; }

  // Kp/Kd yang dipakai rute dan gerak terukur di bawah (follow() tetap menerima kp/kd sendiri).
  void setPID(float kp, float kd) {
    kp_ = kp;
    kd_ = kd;
  }
  float routeKp() const { return kp_; }
  float routeKd() const { return kd_; }

  // ---------------------------------------------------------------- path planning per indeks
  // Tanpa menunggu (untuk program dengan menu): routeBegin() lalu panggil routeUpdate() terus di loop() sampai
  // hasilnya bukan ROUTE_RUNNING. steps harus tetap ada selama rute berjalan.
  void routeBegin(const LfStep* steps, uint8_t count);
  LfRouteState routeUpdate();
  void routeStop();  // hentikan rute + rem motor
  LfRouteState routeState() const { return routeState_; }
  uint8_t routeIndex() const { return routeIdx_ + 1; }  // indeks yang sedang dikerjakan (1 = pertama)
  uint8_t routeCount() const { return routeCount_; }
  const char* routeMessage() const { return routeMsg_; }  // keterangan selesai/gagal
  void setRouteBeep(bool on) { routeBeep_ = on; }        // bunyi pendek tiap aksi dimulai

  // Menunggu sampai selesai (untuk blok Mind+): kerjakan satu indeks. Panggil berurutan, indeks 1, 2, 3, ...
  // Antar panggilan robot tetap jalan (tidak berhenti). Tombol apa pun = batal: motor berhenti dan semua
  // runIndex() berikutnya langsung return false sampai routeReset().
  bool runIndex(uint8_t trigger, uint8_t action, int speed, int followMm, bool whiteLine = false);
  void routeReset();

  // ---------------------------------------------------------------- gerak terukur (menunggu sampai selesai)
  // Maju lurus sejauh mm (negatif = mundur) memakai encoder. Tombol apa pun = batal (return false).
  bool forwardMm(int speed, int mm);
  // Putar di tempat sejauh deg derajat (+ = kiri / berlawanan jarum jam), dari selisih encoder.
  bool turnDegrees(int speed, int deg);
  // Putar di tempat ke kiri/kanan sampai sensor tengah menemukan garis (minimal 60 derajat).
  bool turnToLine(bool left, int speed);
  // Ikuti garis (PID rute, setPID) selama ms milidetik. Robot tetap jalan sesudahnya supaya langkah berikutnya
  // menyambung (berhenti sendiri 300 ms kemudian kalau tidak ada perintah gerak lagi). Garis hilang 1,5 s = gagal.
  bool followMs(int speed, uint32_t ms);
  // Motor kiri/kanan (-255..255) selama ms milidetik, lalu rem.
  bool motorMs(int left, int right, uint32_t ms);
  // Rem lalu diam selama ms milidetik (tetap bisa dibatalkan tombol / pembatal tambahan).
  bool waitMs(uint32_t ms);
  // Untuk perulangan di program sendiri: cek tombol / pembatal tambahan (paling sering tiap 10 ms).
  // true = dibatalkan (motor sudah direm, fungsi menunggu berikutnya langsung false sampai routeReset()).
  bool pollAbort() { return aborted_ || waitAbort(); }

  // ---------------------------------------------------------------- rute terpendek (grid)
  // Rute terpendek di grid cols x rows simpul (simpul (x, y), x ke timur, y ke utara, maks 8 x 8). Robot
  // diletakkan tepat sesudah simpul start menghadap heading (0 timur, 1 utara, 2 barat, 3 selatan) dan wajib
  // berangkat ke arah itu. blocked = daftar simpul terlarang sebagai pasangan x, y (nBlocked pasangan).
  // Dari rute sama panjang dipilih yang beloknya paling sedikit. Hasil ditulis ke out sebagai indeks
  // (pemicu persimpangan, aksi lurus/kiri/kanan, terakhir berhenti). Return jumlah indeks, 0 = tidak ada rute.
  static uint8_t planGridRoute(uint8_t cols, uint8_t rows, uint8_t startX, uint8_t startY, uint8_t heading,
                               uint8_t goalX, uint8_t goalY, const uint8_t* blocked, uint8_t nBlocked,
                               LfStep* out, uint8_t maxSteps, uint8_t speed, uint16_t followMm);
  // Versi blok: simpul terhalang dikumpulkan dulu (maks 16), lalu runShortestRoute() membuat rute dan
  // menjalankannya indeks demi indeks dengan runIndex() (menunggu sampai berhenti di tujuan).
  void clearBlockedNodes() { nBlocked_ = 0; }
  void blockNode(uint8_t x, uint8_t y);
  bool runShortestRoute(uint8_t cols, uint8_t rows, uint8_t startX, uint8_t startY, uint8_t heading, uint8_t goalX,
                        uint8_t goalY, int speed, int followMm = 80);

  // ---------------------------------------------------------------- buzzer
  // Bunyikan buzzer selama ms milidetik. Tidak menunggu: buzzer dimatikan oleh timer.
  void beep(uint16_t ms);

  // ---------------------------------------------------------------- tombol (5 tombol tangga resistor, GPIO34)
  // Tombol yang sedang ditekan saat ini (LfButton, BTN_NONE = tidak ada), tanpa debounce.
  uint8_t readButton();
  // true selama tombol id (1..5, lihat LfButton) ditekan, sesudah stabil 20 ms.
  bool buttonPressed(uint8_t id);
  // Tombol yang baru saja ditekan (sekali per tekanan), BTN_NONE kalau tidak ada. Panggil berulang-ulang.
  uint8_t buttonClicked();
  // Matikan tombol (mis. board interface dilepas / tombol rusak): semua fungsi tombol lalu membaca BTN_NONE.
  // Bawaan nyala.
  void setButtonsEnabled(bool on) { btnEnabled_ = on; }
  bool buttonsEnabled() const { return btnEnabled_; }
  // Pembatal tambahan untuk fungsi yang menunggu (runIndex, forwardMm, turnDegrees, turnToLine, runRoute): fn
  // dipanggil tiap ±10 ms selama menunggu, true = batalkan (mis. tombol STOP di halaman web). nullptr = tidak ada.
  void setAbortCheck(bool (*fn)()) { abortFn_ = fn; }

  // ---------------------------------------------------------------- baterai
  // Tegangan baterai (V), dirata-rata. 0 kalau baterai tidak terpasang (mis. hanya USB).
  float batteryVoltage();
  uint16_t batteryMillivolts();
  // true kalau baterai terpasang dan di bawah 6,8 V (3,4 V per sel): segera cas.
  bool batteryLow();
  // true = baterai di bawah 3,2 V per sel selama 0,5 detik: motor() mengerem dan rute / fungsi yang menunggu dihentikan,
  // sampai tegangan di atas 3,5 V per sel (dicas / diganti).
  bool batteryCut();
  // Koreksi pembacaan: volt = tegangan yang sama menurut multimeter. false = baterai tidak terbaca / selisih > 25%.
  bool calibrateBattery(float volt);
  void setBatteryTrim(float k) { vbatTrim_ = constrain(k, 0.75f, 1.25f); }
  float batteryTrim() const { return vbatTrim_; }

 private:
  void driveRaw(int left, int right);
  void driveBase(int base, int corr);  // motor(base + corr, base - corr) dengan batas percepatan pada base
  void refreshSensors();
  float wheelSpeed();    // mm/s roda tercepat dari encoder, jendela 10 ms (-1 = belum ada data)
  void cornerBegin(int cruise);  // mulai mengerem untuk cabang / belok; cruise = PWM jalan biasa
  int cornerBase();      // PWM dasar selama melambat: 0 = masih mengerem, lalu PWM pelan
  void updateButtons();
  void updateBattery(bool force = false);

  // path planning (LfRoute.cpp)
  enum Phase : uint8_t { PH_WATCH, PH_CHECK, PH_SKIP, PH_CROSS, PH_APPROACH, PH_SETTLE, PH_TURN, PH_POST };
  void routeStart(const LfStep* steps, uint8_t count, bool chain);
  void phaseBegin(Phase p);
  void beginAction();
  void startPost();
  void finishStep();
  void routeFail(const char* msg);
  void straight();
  int approachPwm() const;  // PWM maju lurus di persimpangan
  bool matches(uint8_t trigger) const;  // cabang yang sudah terlihat (brL_/brR_) cocok dengan pemicu
  float phaseMm();
  float phaseDeg();
  float arcMm(float deg) const;  // busur tiap roda saat putar di tempat sejauh deg
  bool reached(float targetMm, int pwm);
  void checkEncoderAlive();
  bool waitAbort();
  void syncButtons();
  void armChainWatchdog();
  void disarmChainWatchdog();

  float kp_ = 0.07f, kd_ = 3.5f;
  const LfStep* steps_ = nullptr;
  uint8_t routeCount_ = 0, routeIdx_ = 0;
  LfRouteState routeState_ = ROUTE_IDLE;
  Phase phase_ = PH_WATCH;
  const char* routeMsg_ = "";
  bool routeBeep_ = false;
  bool chain_ = false;       // mode runIndex(): akhir langkah tidak mengerem
  bool chainFresh_ = true;   // runIndex() pertama sesudah routeReset()
  bool aborted_ = false;
  int curSpeed_ = 120;
  int32_t phEncL_ = 0, phEncR_ = 0;  // encoder saat fase mulai
  uint32_t phMs_ = 0, routeTickUs_ = 0;
  float ignoreMm_ = 0, toCenterMm_ = 0;
  uint32_t lostSinceMs_ = 0;
  uint16_t lostStopMs_ = Config::LOST_STOP_MS;
  bool endPending_ = false;
  bool brL_ = false, brR_ = false;
  bool encDead_ = false;
  LfStep single_ = {};
  volatile bool chainWdArmed_ = false;
  uint8_t blocked_[32] = {};  // pasangan x, y simpul terhalang
  uint8_t nBlocked_ = 0;

  // tombol
  uint8_t btnRaw_ = BTN_NONE;
  uint8_t btnStable_ = BTN_NONE;
  uint8_t btnClickPending_ = BTN_NONE;
  uint32_t btnChangedMs_ = 0;
  bool btnEnabled_ = true;
  bool (*abortFn_)() = nullptr;

  // baterai & motor
  bool voltageComp_ = true;
  uint16_t vbatMv_ = 0;
  uint32_t vbatReadMs_ = 0;
  bool vbatHave_ = false;
  float vbatTrim_ = Config::VBAT_TRIM;
  bool vbatCut_ = false;
  uint32_t vbatLowMs_ = 0;  // sejak kapan di bawah VBAT_CUT_MV (0 = tidak)

  // PID
  bool followStarted_ = false;
  uint32_t lastFollowUs_ = 0;
  int prevError_ = 0;
  float dFilt_ = 0.0f;
  int dFilterMs_ = Config::D_FILTER_MS;
  int deadZone_ = Config::DEAD_ZONE;
  int lastCorrection_ = 0;

  // sensor & kalibrasi
  uint16_t raw_[SENSOR_COUNT] = {};        // mentah sesudah disaring (nilai tengah 3 bacaan terakhir)
  uint16_t hist_[3][SENSOR_COUNT] = {};    // 3 bacaan mentah terakhir, histPos_ = yang terbaru
  uint8_t histPos_ = 0;
  uint16_t scanUs_ = 0;
  bool sampleSensors();    // baca + saring ke raw_; true = riwayat baru diisi ulang (bacaan sebelumnya basi)
  uint16_t val_[SENSOR_COUNT] = {};
  uint16_t calMin_[SENSOR_COUNT];
  uint16_t calMax_[SENSOR_COUNT];
  uint16_t workMin_[SENSOR_COUNT];
  uint16_t workMax_[SENSOR_COUNT];
  uint32_t workSum_[SENSOR_COUNT] = {};    // jumlah dan jumlah kuadrat bacaan selama kalibrasi (kalibrasi putih)
  uint64_t workSumSq_[SENSOR_COUNT] = {};
  uint32_t workCount_ = 0;
  uint16_t calBadMask_ = 0;
  uint16_t calNoisyMask_ = 0;
  uint16_t calMask_ = CAL_ALL;
  bool haveCal_ = false;   // calMin_/calMax_ berisi hasil kalibrasi (bukan rentang bawaan 0-4095)
  bool calibrationEnd(bool any, bool save);
  bool sensorReversed_ = Config::SENSOR_REVERSED;
  void updateCalState();   // hitung calBadMask_ + calibrated_ dari rentang calMin_/calMax_
  uint16_t useMin_[SENSOR_COUNT];  // yang dipakai readSensors(): calMin_/calMax_, atau hasil adaptStart()
  uint16_t useMax_[SENSOR_COUNT];
  void useCalibration();   // salin calMin_/calMax_ ke useMin_/useMax_
  Adapt adaptMeasure();
  bool adaptOn_ = true;
  Adapt adapt_ = ADAPT_NONE;
  uint16_t adaptOdd_ = 0;
  void reverseCal();
  bool calibrated_ = false;
  bool blackLine_ = true;
  bool haveRead_ = false;
  uint32_t lastReadUs_ = 0;
  uint16_t pattern_ = 0;
  uint8_t armCount_[2] = {};               // cabang kiri, kanan: sudah berapa bacaan berturut-turut terlihat
  bool branchL_ = false, branchR_ = false;
  int position_ = 0;
  int lastSeenPos_ = 0;
  bool lineSeen_ = false;

  // hasil ukur robot (bawaan RobotConfig.h)
  int threshold_ = Config::LINE_THRESHOLD;
  int noiseFloor_ = Config::NOISE_FLOOR;
  int cpr_ = (int)Config::ENCODER_CPR;
  float wheelMm_ = Config::WHEEL_DIAMETER_MM;
  float trackMm_ = Config::WHEEL_TRACK_MM;
  float mmPerCount_ = Config::MM_PER_COUNT;
  float trim_ = 0.0f;
  bool motInvL_ = Config::MOTOR_L_INVERT, motInvR_ = Config::MOTOR_R_INVERT;
  bool encInvL_ = Config::ENC_L_INVERT, encInvR_ = Config::ENC_R_INVERT;

  bool motorsEnabled_ = false;
  int lastLeft_ = 0, lastRight_ = 0;
  // melambat di cabang
  int cornerPwm_ = Config::CORNER_PWM;
  int slowPwm_ = 0, cruisePwm_ = 0;  // PWM pelan cabang ini dan PWM jalan biasanya
  bool cornerOn_ = false, braking_ = false, stalled_ = false;
  uint32_t brakeMs_ = 0, cornerMs_ = 0, movedMs_ = 0;
  int32_t spL_ = 0, spR_ = 0;
  uint32_t spUs_ = 0;
  float spMmS_ = -1.0f;
  float accelMmS2_ = Config::ACCEL_MAX_MM_S2;
  float basePwm_ = 0;     // rata-rata PWM kiri-kanan terakhir (dengan pecahan, untuk batas percepatan)
  uint32_t baseUs_ = 0;   // waktu motor() terakhir
};
