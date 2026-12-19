// Diag.cpp — uji dan kalibrasi lewat konsol / halaman web: uji kabel encoder (enc pin), ukur hitungan per putaran roda
// (ukur roda), setelan motor (cpr, roda, jarakban, trim, balik), setelan sensor (ambang, derau), dan cek sensor.
// Semua setelan disimpan di NVS "lfm_app" dengan kunci sendiri-sendiri; kunci yang belum ada = bawaan RobotConfig.h.
// Cara pakai langkah demi langkah: docs/panduan-kalibrasi.md.
#include <Preferences.h>

#include "App.h"

static constexpr uint8_t N = LineFollower::SENSOR_COUNT;
static constexpr uint32_t PRINT_MS = 200;

// ---------------------------------------------------------------- setelan di NVS
static void putFloat(const char* key, float v) {
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  p.putFloat(key, v);
  p.end();
}

static void putInt(const char* key, int v) {
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  p.putInt(key, v);
  p.end();
}

// Arah motor dan encoder: bit 0 motor kiri, 1 motor kanan, 2 encoder kiri, 3 encoder kanan
static void saveInvert() {
  putInt("inv", (robot.motorInverted(false) ? 1 : 0) | (robot.motorInverted(true) ? 2 : 0) |
                    (robot.encoderInverted(false) ? 4 : 0) | (robot.encoderInverted(true) ? 8 : 0));
}

void diagBegin() {
  Preferences p;
  if (!p.begin("lfm_app", true)) return;
  robot.setWheelCal(p.getInt("cpr", robot.encoderCpr()), p.getFloat("roda", robot.wheelDiameterMm()),
                    p.getFloat("jban", robot.wheelTrackMm()));
  robot.setMotorTrim(p.getFloat("trim", 0.0f));
  if (p.isKey("inv")) {
    const int inv = p.getInt("inv", 0);
    robot.setMotorInvert(inv & 1, inv & 2);
    robot.setEncoderInvert(inv & 4, inv & 8);
  }
  robot.setLineThreshold(p.getInt("ambang", robot.lineThreshold()));
  robot.setNoiseFloor(p.getInt("derau", robot.noiseFloor()));
  robot.setLostStopMs(p.getInt("hilang", robot.lostStopMs()));
  robot.setBatteryTrim(p.getFloat("vtrim", robot.batteryTrim()));
  robot.setAutoAdapt(p.getInt("sesuai", 1) != 0);
  robot.setSmoothing(p.getInt("saring", robot.dFilterMs()), p.getInt("zona", robot.deadZone()));
  p.end();
}

static const char* dirText(bool inverted) { return inverted ? "terbalik" : "normal"; }

static void printMotorCal() {
  Out.printf("cpr %d | roda %.2f mm | jarakban %.2f mm | 1 hitungan = %.4f mm\n", robot.encoderCpr(),
             (double)robot.wheelDiameterMm(), (double)robot.wheelTrackMm(), (double)robot.mmPerCount());
  const float t = robot.motorTrim();
  Out.printf("trim %.1f%%%s | motor kiri %s, kanan %s | encoder kiri %s, kanan %s\n", (double)t,
             t > 0.0f ? " (kanan diperlambat)" : t < 0.0f ? " (kiri diperlambat)" : "",
             dirText(robot.motorInverted(false)), dirText(robot.motorInverted(true)),
             dirText(robot.encoderInverted(false)), dirText(robot.encoderInverted(true)));
}

static void printThreshold() {
  Out.printf("ambang %d (mulai dianggap garis) | derau %d (sampai angka ini diabaikan), skala 0-1000, disimpan\n",
             robot.lineThreshold(), robot.noiseFloor());
}

// Angka boleh memakai koma ("36,4"). false + keterangan kalau di luar rentang.
static bool parseNumber(const char* w, float lo, float hi, float& out) {
  char b[16];
  strlcpy(b, w, sizeof(b));
  for (char* q = b; *q; q++)
    if (*q == ',') *q = '.';
  char* end = nullptr;
  const float v = strtof(b, &end);
  if (end == b || *end || !(v >= lo && v <= hi)) {
    Out.printf("\"%s\" tidak dipakai: isi angka %.0f sampai %.0f\n", w, (double)lo, (double)hi);
    return false;
  }
  out = v;
  return true;
}

// ---------------------------------------------------------------- uji kabel encoder + ukur putaran roda
struct WheelTest {
  uint32_t a, b;       // berapa kali pin A / B berganti level
  uint32_t events;     // pergantian yang terlihat
  uint32_t equal;      // di antaranya: sesudah berganti, A sama dengan B
  uint8_t last;
  long start;          // hitungan encoder saat uji dimulai
};
static WheelTest wheel[2];
static bool encTest = false, encPrint = false;
static bool turnTest = false;
static uint32_t lastPrintMs = 0;
static uint8_t shownVerdict[2];

enum EncVerdict : uint8_t { EV_NONE, EV_OK, EV_NO_A, EV_NO_B, EV_SHORT, EV_WEAK };

static long encoderCount(uint8_t w) { return w == 0 ? robot.encoderLeft() : robot.encoderRight(); }

static void resetEncTest() {
  for (uint8_t i = 0; i < 2; i++) {
    wheel[i] = WheelTest();
    wheel[i].last = LineFollower::encoderPins(i);
    wheel[i].start = encoderCount(i);
    shownVerdict[i] = 0xFF;
  }
}

static EncVerdict encVerdict(const WheelTest& w) {
  const bool a = w.a > 4, b = w.b > 4;
  if (!a && !b) return EV_NONE;
  if (!a || w.a * 8 < w.b) return EV_NO_A;
  if (!b || w.b * 8 < w.a) return EV_NO_B;
  // kuadratur sehat: sesudah tiap tepi A dan B bergantian sama / beda (±50%); selalu sama = kedua pin terhubung
  if (w.equal * 10 >= w.events * 9) return EV_SHORT;
  if (w.a * 2 < w.b || w.b * 2 < w.a) return EV_WEAK;
  return EV_OK;
}

static const char* verdictText(uint8_t i, uint8_t v) {
  switch (v) {
    case EV_OK: return "baik";
    case EV_NO_A: return i == 0 ? "kanal A mati (GPIO13): cek solder/via/kabel" : "kanal A mati (GPIO23): cek solder/via/kabel";
    case EV_NO_B: return i == 0 ? "kanal B mati (GPIO14): cek solder/via/kabel" : "kanal B mati (GPIO19): cek solder/via/kabel";
    case EV_SHORT: return "A dan B terhubung (korslet)";
    case EV_WEAK: return "A dan B tidak seimbang: kontak goyang, cek solder/kabel";
    default: return "belum ada pulsa. Kalau roda sudah diputar: cek daya encoder (VCC/GND), kabel, magnet";
  }
}

void encTestInfo(EncTestInfo& out) {
  out.on = encTest;
  for (uint8_t i = 0; i < 2; i++) {
    const uint8_t p = LineFollower::encoderPins(i);
    out.w[i].a = p & 1;
    out.w[i].b = (p >> 1) & 1;
    out.w[i].changesA = wheel[i].a;
    out.w[i].changesB = wheel[i].b;
    out.w[i].count = encTest ? encoderCount(i) - wheel[i].start : 0;
    out.w[i].verdict = encTest ? encVerdict(wheel[i]) : EV_NONE;
    out.w[i].text = encTest ? verdictText(i, out.w[i].verdict) : "";
  }
}

static void printVerdicts(bool always) {
  static const char* const NAMES[] = {"kiri", "kanan"};
  for (uint8_t i = 0; i < 2; i++) {
    const uint8_t v = encVerdict(wheel[i]);
    if (!always && v == shownVerdict[i]) continue;
    shownVerdict[i] = v;
    Out.printf("  encoder %s: %s\n", NAMES[i], verdictText(i, v));
  }
}

static void printTurns(bool last) {
  const long l = robot.encoderLeft(), r = robot.encoderRight();
  Out.printf("kiri %ld hitung = %.2f putaran | kanan %ld hitung = %.2f putaran\n", l,
             (double)l / robot.encoderCpr(), r, (double)r / robot.encoderCpr());
  if (!last) return;
  Out.printf("kalau roda diputar tepat 10 kali: cpr = hitungan / 10 = %ld (kiri), %ld (kanan)\n", (labs(l) + 5) / 10,
             (labs(r) + 5) / 10);
}

static void encTestStop() {
  if (!encTest) return;
  encTest = false;
  if (encPrint) Out.println(F("uji encoder selesai"));
  printVerdicts(true);
}

static void turnTestStop() {
  if (!turnTest) return;
  turnTest = false;
  printTurns(true);
}

// ---------------------------------------------------------------- cek sensor
// Selama beberapa detik robot digeser melintasi garis. Dicari: sensor yang bedanya kecil, dan pasangan "kembar" (dua
// sensor selalu sama) yang berarti satu jalur alamat mux mati, seperti MUX_S2 tanggal 15-17/12.
static constexpr uint8_t MUX_BITS = 4;
static bool checkOn = false;
static uint32_t checkStart = 0, checkMs = 0, checkN = 0;
static uint16_t chkMin[N], chkMax[N];
static uint32_t chkActive[MUX_BITS][N], chkFar[MUX_BITS][N];  // per alamat: salah satu gelap / keduanya berbeda jauh

// Sensor yang dibaca di kanal mux urutan s (0 = kanal I2)
static uint8_t sensorAt(uint8_t s) { return robot.sensorReversed() ? (uint8_t)(N - 1 - s) : s; }

// Pasangan kanal urutan s kalau bit alamat dibalik; 0xFF = tidak ada sensor di sana / sudah dihitung dari sisi lain
static uint8_t muxPartner(uint8_t s, uint8_t bit) {
  const uint8_t ch = (uint8_t)(Pins::MUX_FIRST_CHANNEL + s);
  if (ch & (1u << bit)) return 0xFF;
  const int t = (int)(ch | (1u << bit)) - (int)Pins::MUX_FIRST_CHANNEL;
  return t >= 0 && t < N ? (uint8_t)t : 0xFF;
}

static void checkBegin(uint32_t ms) {
  for (uint8_t i = 0; i < N; i++) {
    chkMin[i] = 4095;
    chkMax[i] = 0;
  }
  memset(chkActive, 0, sizeof(chkActive));
  memset(chkFar, 0, sizeof(chkFar));
  checkN = 0;
  checkMs = ms;
  checkStart = millis();
  checkOn = true;
  Out.printf("cek sensor %lu detik: garis searah robot, geser robot kiri-kanan sampai S1..S12 semua lewat garis...\n",
             (unsigned long)(ms / 1000));
}

static void checkReport() {
  uint8_t weak = 0;
  for (uint8_t i = 0; i < N; i++) {
    const int d = (int)chkMax[i] - chkMin[i];
    if (d < 1000) weak++;
    Out.printf("  S%-2u putih %4u  hitam %4u  beda %4d  %s\n", i + 1, chkMin[i], chkMax[i], d,
               d < Config::MIN_CAL_RANGE ? "TIDAK BERUBAH" : d < 1000 ? "LEMAH" : "OK");
  }
  static const uint8_t IC_PIN[MUX_BITS] = {10, 11, 14, 13};
  bool twins = false;
  for (uint8_t b = 0; b < MUX_BITS; b++) {
    uint8_t count = 0;
    for (uint8_t s = 0; s < N; s++) {
      const uint8_t t = muxPartner(s, b);
      if (t == 0xFF) continue;
      const uint8_t i = sensorAt(s), j = sensorAt(t);
      if (chkMax[i] - chkMin[i] < 1000 || chkMax[j] - chkMin[j] < 1000) continue;
      if (chkActive[b][s] < 20 || chkFar[b][s] > 2 + chkActive[b][s] / 200) continue;
      Out.printf(count ? ", S%u = S%u" : "  KEMBAR: S%u = S%u", i + 1, j + 1);
      count++;
    }
    if (count == 0) continue;
    twins = true;
    Out.printf(". Cek GND kabel sensor (kaki 12 IC mux harus 0 V), lalu jalur MUX_S%u (kaki %u IC mux)\n", b, IC_PIN[b]);
  }
  uint8_t stale = 0;
  if (robot.isCalibrated() && weak == 0) {  // rentang tadi dibandingkan dengan kalibrasi tersimpan
    for (uint8_t i = 0; i < N; i++) {
      const int lo = robot.calibrationMin()[i], hi = robot.calibrationMax()[i], lim = (chkMax[i] - chkMin[i]) / 4;
      if (hi > lo && (abs(lo - (int)chkMin[i]) > lim || abs(hi - (int)chkMax[i]) > lim)) stale++;
    }
  }
  if (weak) Out.printf("  %u sensor bedanya di bawah 1000: pastikan ikut melewati garis, lalu cek jarak ke lantai / solderan\n", weak);
  if (!weak && !twins && stale) Out.printf("  %u sensor sudah beda jauh dari kalibrasi tersimpan: kalibrasi ulang\n", stale);
  Out.println(weak || twins ? F("cek sensor selesai: ADA MASALAH")
              : stale       ? F("cek sensor selesai: sensor baik, kalibrasi basi")
                            : F("cek sensor selesai: semua baik"));
}

static void checkPoll() {
  uint16_t v[N];
  robot.readRaw(v);
  for (uint8_t i = 0; i < N; i++) {
    if (v[i] < chkMin[i]) chkMin[i] = v[i];
    if (v[i] > chkMax[i]) chkMax[i] = v[i];
  }
  for (uint8_t b = 0; b < MUX_BITS; b++) {
    for (uint8_t s = 0; s < N; s++) {
      const uint8_t t = muxPartner(s, b);
      if (t == 0xFF) continue;
      const uint8_t i = sensorAt(s), j = sensorAt(t);
      if (v[i] <= chkMin[i] + 500 && v[j] <= chkMin[j] + 500) continue;
      chkActive[b][s]++;
      if (abs((int)v[i] - (int)v[j]) > 500) chkFar[b][s]++;
    }
  }
  checkN++;
  if (millis() - checkStart < checkMs) return;
  checkOn = false;
  checkReport();
}

// ---------------------------------------------------------------- dipanggil loop() dan stopAll()
void diagPoll() {
  if (mode != MODE_IDLE && mode != MODE_MOTOR) return;
  if (checkOn) checkPoll();
  if (encTest) {
    for (uint8_t i = 0; i < 2; i++) {
      WheelTest& w = wheel[i];
      const uint8_t p = LineFollower::encoderPins(i), ch = p ^ w.last;
      if (!ch) continue;
      w.last = p;
      w.events++;
      if (ch & 1) w.a++;
      if (ch & 2) w.b++;
      if (p == 0 || p == 3) w.equal++;
    }
  }
  if (!(encTest && encPrint) && !turnTest) return;
  if (millis() - lastPrintMs < PRINT_MS) return;
  lastPrintMs = millis();
  if (turnTest) {
    printTurns(false);
    return;
  }
  const uint8_t l = wheel[0].last, r = wheel[1].last;
  Out.printf("kiri A=%u B=%u gantiA=%lu gantiB=%lu hitung=%ld | kanan A=%u B=%u gantiA=%lu gantiB=%lu hitung=%ld\n", l & 1,
             l >> 1, (unsigned long)wheel[0].a, (unsigned long)wheel[0].b, encoderCount(0) - wheel[0].start, r & 1, r >> 1,
             (unsigned long)wheel[1].a, (unsigned long)wheel[1].b, encoderCount(1) - wheel[1].start);
  printVerdicts(false);
}

void diagStop() {
  encTestStop();
  turnTestStop();
  if (checkOn) {
    checkOn = false;
    Out.println(F("cek sensor dibatalkan"));
  }
}

// ---------------------------------------------------------------- perintah
// enc pin [web | off | 0]: uji kabel encoder. web = tanpa cetakan berulang (angkanya dibaca halaman web dari /s?enc=1)
static void cmdEncPin(int argc, char** argv) {
  const char* sub = argc > 2 ? argv[2] : "";
  if (!strcmp(sub, "0")) {
    resetEncTest();
    return;
  }
  const bool web = !strcmp(sub, "web");
  if (!strcmp(sub, "off") || (encTest && !web)) {
    encTestStop();
    return;
  }
  turnTestStop();
  resetEncTest();
  encTest = true;
  encPrint = !web;
  Out.println(F("uji encoder: angkat robot, putar tiap roda pelan dengan tangan (enc pin lagi / stop = selesai)"));
}

static void cmdBalik(int argc, char** argv) {
  const bool right = argc > 2 && !strcmp(argv[2], "kanan");
  const bool isMotor = argc > 1 && !strcmp(argv[1], "motor"), isEnc = argc > 1 && !strcmp(argv[1], "enc");
  if ((!isMotor && !isEnc) || argc < 3 || (!right && strcmp(argv[2], "kiri"))) {
    Out.println(F("balik motor kiri|kanan  atau  balik enc kiri|kanan"));
    return;
  }
  if (mode == MODE_MOTOR) stopAll(nullptr);
  if (isMotor)
    robot.setMotorInvert(robot.motorInverted(false) != !right, robot.motorInverted(true) != right);
  else
    robot.setEncoderInvert(robot.encoderInverted(false) != !right, robot.encoderInverted(true) != right);
  saveInvert();
  printMotorCal();
}

bool diagCommand(int argc, char** argv) {
  const char* c = argv[0];
  float v;
  if (!strcmp(c, "enc") && argc > 1 && !strcmp(argv[1], "pin")) {
    cmdEncPin(argc, argv);
  } else if (!strcmp(c, "ukur") && argc > 1 && !strcmp(argv[1], "roda")) {
    if (turnTest) {
      turnTestStop();
    } else {
      encTestStop();
      robot.resetEncoders();
      turnTest = true;
      Out.println(F("ukur roda: putar satu roda tepat 10 kali, lalu ketik ukur roda lagi"));
    }
  } else if (!strcmp(c, "cek") && argc > 1 && !strcmp(argv[1], "sensor")) {
    if (mode != MODE_IDLE) stopAll(nullptr);
    muxHold = -1;
    checkBegin((uint32_t)constrain(argc > 2 ? atoi(argv[2]) : 8, 3, 60) * 1000UL);
  } else if (!strcmp(c, "motor")) {
    if (argc > 1 && !strcmp(argv[1], "bawaan")) {
      if (mode == MODE_MOTOR) stopAll(nullptr);
      robot.setWheelCal((int)Config::ENCODER_CPR, Config::WHEEL_DIAMETER_MM, Config::WHEEL_TRACK_MM);
      robot.setMotorTrim(0.0f);
      robot.setMotorInvert(Config::MOTOR_L_INVERT, Config::MOTOR_R_INVERT);
      robot.setEncoderInvert(Config::ENC_L_INVERT, Config::ENC_R_INVERT);
      Preferences p;
      if (p.begin("lfm_app", false)) {
        for (const char* k : {"cpr", "roda", "jban", "trim", "inv"})
          if (p.isKey(k)) p.remove(k);
        p.end();
      }
    }
    printMotorCal();
  } else if (!strcmp(c, "cpr")) {
    if (argc > 1 && parseNumber(argv[1], 100, 5000, v)) {
      robot.setWheelCal((int)lroundf(v), robot.wheelDiameterMm(), robot.wheelTrackMm());
      putInt("cpr", robot.encoderCpr());
    }
    printMotorCal();
  } else if (!strcmp(c, "roda")) {
    if (argc > 1 && parseNumber(argv[1], 20, 80, v)) {
      robot.setWheelCal(robot.encoderCpr(), v, robot.wheelTrackMm());
      putFloat("roda", v);
    }
    printMotorCal();
  } else if (!strcmp(c, "jarakban")) {
    if (argc > 1 && parseNumber(argv[1], 50, 200, v)) {
      robot.setWheelCal(robot.encoderCpr(), robot.wheelDiameterMm(), v);
      putFloat("jban", v);
    }
    printMotorCal();
  } else if (!strcmp(c, "trim")) {
    if (argc > 1 && parseNumber(argv[1], -30, 30, v)) {
      robot.setMotorTrim(v);
      putFloat("trim", v);
    }
    printMotorCal();
  } else if (!strcmp(c, "balik")) {
    cmdBalik(argc, argv);
  } else if (!strcmp(c, "ambang")) {
    if (argc > 1 && parseNumber(argv[1], 100, 900, v)) {
      robot.setLineThreshold((int)lroundf(v));
      putInt("ambang", robot.lineThreshold());
      putInt("derau", robot.noiseFloor());
    }
    printThreshold();
  } else if (!strcmp(c, "derau")) {
    if (argc > 1 && parseNumber(argv[1], 0, 850, v)) {
      robot.setNoiseFloor((int)lroundf(v));
      putInt("derau", robot.noiseFloor());
    }
    printThreshold();
  } else if (!strcmp(c, "hilang")) {
    if (argc > 1 && parseNumber(argv[1], 50, 3000, v)) {
      robot.setLostStopMs((int)lroundf(v));
      putInt("hilang", robot.lostStopMs());
    }
    Out.printf("berhenti sesudah garis hilang %u ms\n", robot.lostStopMs());
  } else if (!strcmp(c, "bat") && argc > 1) {  // "bat" saja = baca tegangan (Console.cpp)
    if (parseNumber(argv[1], 5, 9, v)) {
      const float before = robot.batteryVoltage();
      if (robot.calibrateBattery(v)) {
        putFloat("vtrim", robot.batteryTrim());
        Out.printf("baterai: terbaca %.2f V, sekarang %.2f V (koreksi %.3f, disimpan)\n", (double)before,
                   (double)robot.batteryVoltage(), (double)robot.batteryTrim());
      } else {
        Out.printf("tidak dipakai: terbaca %.2f V, beda lebih dari 25%% dari %.2f V\n", (double)before, (double)v);
      }
    }
  } else if (!strcmp(c, "sesuai")) {
    if (argc > 1 && (!strcmp(argv[1], "on") || !strcmp(argv[1], "off"))) {
      robot.setAutoAdapt(argv[1][1] == 'n');
      putInt(c, robot.autoAdapt() ? 1 : 0);
    }
    Out.printf("penyesuaian sensor saat mulai: %s\n", robot.autoAdapt() ? "on" : "off");
  } else if (!strcmp(c, "saring") || !strcmp(c, "zona")) {
    const bool d = c[0] == 's';
    if (argc > 1 && parseNumber(argv[1], 0, d ? 100 : 200, v)) {
      const int n = (int)lroundf(v);
      if (n != (d ? robot.dFilterMs() : robot.deadZone())) putInt(c, n);
      robot.setSmoothing(d ? n : robot.dFilterMs(), d ? robot.deadZone() : n);
    }
    Out.printf("saring D %d ms | zona mati %d (0 = mati)\n", robot.dFilterMs(), robot.deadZone());
  } else {
    return false;
  }
  return true;
}
