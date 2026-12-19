// LineFollower.cpp — implementasi library LFM X1. Penjelasan tiap fungsi ada di LineFollower.h.
#include "LineFollower.h"

#include <Preferences.h>
#include <esp_timer.h>

#include "LfEncoders.h"

// Tegangan di pin ADC (mV). Core >= 2.0 memakai kalibrasi eFuse.
static uint32_t readPinMv(uint8_t pin) {
#if LF_HAS_ADC_MV
  return analogReadMilliVolts(pin);
#else
  return (uint32_t)analogRead(pin) * 3300UL / 4095UL;
#endif
}

// ==================================================================== buzzer
// Buzzer dimatikan oleh esp_timer sekali jalan, jadi beep() tidak pernah menahan loop.
static esp_timer_handle_t buzzerTimer = nullptr;

static void buzzerOff(void*) { digitalWrite(Pins::BUZZER, LOW); }

void LineFollower::beep(uint16_t ms) {
  if (ms == 0) return;
  if (buzzerTimer == nullptr) return;  // begin() belum dipanggil
  esp_timer_stop(buzzerTimer);         // bunyi sebelumnya diganti yang baru
  digitalWrite(Pins::BUZZER, HIGH);
  esp_timer_start_once(buzzerTimer, (uint64_t)ms * 1000ULL);
}

// ==================================================================== sensor mentah (mux CD74HC4067)
static inline void muxSelect(uint8_t ch) {
  digitalWrite(Pins::MUX_S0, ch & 0x1);
  digitalWrite(Pins::MUX_S1, (ch >> 1) & 0x1);
  digitalWrite(Pins::MUX_S2, (ch >> 2) & 0x1);
  digitalWrite(Pins::MUX_S3, (ch >> 3) & 0x1);
}

void LineFollower::readRaw(uint16_t out[]) {
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    uint8_t s = sensorReversed_ ? (SENSOR_COUNT - 1 - i) : i;
    muxSelect(Pins::MUX_FIRST_CHANNEL + s);
    delayMicroseconds(Config::MUX_SETTLE_US);  // beberapa us saja, bukan delay() ms
    out[i] = analogRead(Pins::MUX_SIG);
  }
}

uint16_t LineFollower::readMuxChannel(uint8_t ch) {
  muxSelect(ch & 0x0F);
  delayMicroseconds(Config::MUX_SETTLE_US);
  return analogRead(Pins::MUX_SIG);
}

// ==================================================================== kalibrasi (min/max mentah, NVS)
static const char* const NVS_NAMESPACE = "lfm";

void LineFollower::calibrationStart(uint16_t mask) {
  haveRead_ = false;  // saringan mulai dari bacaan baru
  calMask_ = (mask & CAL_ALL) ? (mask & CAL_ALL) : CAL_ALL;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    workMin_[i] = 4095;
    workMax_[i] = 0;
    workSum_[i] = 0;
    workSumSq_[i] = 0;
  }
  workCount_ = 0;
}

static uint16_t median3(uint16_t a, uint16_t b, uint16_t c) {
  if (a > b) {
    const uint16_t t = a;
    a = b;
    b = t;
  }
  return c <= a ? a : (c >= b ? b : c);
}

// Nilai tengah 3 bacaan terakhir: satu lonjakan terbuang tanpa menumpulkan tepi garis (beda dengan rata-rata).
bool LineFollower::sampleSensors() {
  const bool stale = !haveRead_ || (uint32_t)(micros() - lastReadUs_) > Config::SENSOR_STALE_US;
  const uint8_t scans = stale ? 3 : 1;
  const uint32_t t0 = micros();
  for (uint8_t n = scans; n > 0; n--) {
    histPos_ = (uint8_t)((histPos_ + 1) % 3);
    readRaw(hist_[histPos_]);
  }
  scanUs_ = (uint16_t)((micros() - t0) / scans);
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) raw_[i] = median3(hist_[0][i], hist_[1][i], hist_[2][i]);
  lastReadUs_ = micros();
  haveRead_ = true;
  return stale;
}

void LineFollower::calibrationUpdate() {
  // min/max dari bacaan tersaring supaya satu lonjakan tidak tercatat sebagai putih / hitam; jumlah kuadrat dari
  // bacaan asli supaya kalibrasi putih tetap mengenali sensor yang loncat-loncat.
  sampleSensors();
  const uint16_t* now = hist_[histPos_];
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (raw_[i] < workMin_[i]) workMin_[i] = raw_[i];
    if (raw_[i] > workMax_[i]) workMax_[i] = raw_[i];
    workSum_[i] += now[i];
    workSumSq_[i] += (uint32_t)now[i] * now[i];
  }
  workCount_++;
  // tampilan bar tetap hidup selama kalibrasi: normalisasi dengan rentang yang sedang dikumpulkan
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    int32_t range = (int32_t)workMax_[i] - workMin_[i];
    int32_t v = range > 0 ? ((int32_t)raw_[i] - workMin_[i]) * 1000 / range : 0;
    val_[i] = (calMask_ & (1u << i)) ? (uint16_t)constrain(v, 0, 1000) : 0;
  }
}

// Penutup bersama: 16/12 kalibrasi boleh sebagian sensor (calMask_), sensor lain memakai hasil sebelumnya.
bool LineFollower::calibrationEnd(bool any, bool save) {
  if (!haveCal_) {
    // Rentang bawaan 0-4095 terlihat seperti sensor sehat. Tanpa ini robot dianggap siap sesudah setengah kalibrasi.
    for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
      if (calMask_ & (1u << i)) continue;
      calMin_[i] = 0;
      calMax_[i] = 0;
    }
    haveCal_ = true;
  }
  updateCalState();
  if (any && save) saveCalibration();
  haveRead_ = false;  // bacaan berikutnya memakai kalibrasi baru
  return (calBadMask_ & calMask_) == 0;
}

bool LineFollower::calibrationFinish(bool save) {
  // Sensor yang rentangnya cukup memakai hasil baru; yang gagal dimatikan (min = max = 0, selalu terbaca 0) sampai
  // kalibrasi berikutnya. 14/12: dulu satu sensor gagal = tidak ada yang disimpan, sesudah restart semua kembali ke
  // 0/4095, dan robot menolak jalan; sekarang hasil sensor yang baik tetap disimpan.
  bool any = false;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (!(calMask_ & (1u << i))) continue;
    if (workMax_[i] > workMin_[i] && workMax_[i] - workMin_[i] >= Config::MIN_CAL_RANGE) {
      calMin_[i] = workMin_[i];
      calMax_[i] = workMax_[i];
      any = true;
    } else {
      calMin_[i] = 0;
      calMax_[i] = 0;
    }
  }
  calNoisyMask_ &= (uint16_t)~calMask_;
  return calibrationEnd(any, save);
}

// Memakai rata-rata dan simpangan baku, bukan min/max: satu lonjakan ADC tidak menggagalkan sensor yang sehat,
// sedangkan kontak putus-nyambung (sering pindah jauh) tetap ketahuan.
bool LineFollower::calibrationFinishWhite(uint16_t blackRaw, bool save) {
  calNoisyMask_ &= (uint16_t)~calMask_;
  bool any = false;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (!(calMask_ & (1u << i))) continue;
    calMin_[i] = 0;  // 0/0 = sensor mati, sama dengan calibrationFinish()
    calMax_[i] = 0;
    if (workCount_ == 0) continue;
    uint32_t mean = (workSum_[i] + workCount_ / 2) / workCount_;
    uint64_t sq = (uint64_t)workSum_[i] * workSum_[i] / workCount_;
    uint32_t variance = (uint32_t)((workSumSq_[i] - sq) / workCount_);
    if (variance > (uint32_t)Config::WHITE_CAL_MAX_STD * Config::WHITE_CAL_MAX_STD) {
      calNoisyMask_ |= (uint16_t)(1u << i);
      continue;
    }
    if (mean + Config::WHITE_CAL_MIN_RANGE > blackRaw) continue;  // terlalu gelap untuk putih
    calMin_[i] = (uint16_t)mean;
    calMax_[i] = blackRaw;
    any = true;
  }
  return calibrationEnd(any, save);
}

// Sensor rentang < MIN_CAL_RANGE = mati (calBadMask_). Robot boleh jalan kalau sensor tengah (S6, S7) baik dan
// paling banyak 2 sensor mati.
void LineFollower::updateCalState() {
  calBadMask_ = 0;
  uint8_t bad = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (calMax_[i] <= calMin_[i] || calMax_[i] - calMin_[i] < Config::MIN_CAL_RANGE) {
      calBadMask_ |= (uint16_t)(1u << i);
      bad++;
    }
  }
  const uint16_t center = (uint16_t)((1u << (SENSOR_COUNT / 2 - 1)) | (1u << (SENSOR_COUNT / 2)));
  calibrated_ = bad <= 2 && (calBadMask_ & center) == 0;
  useCalibration();
}

void LineFollower::useCalibration() {
  memcpy(useMin_, calMin_, sizeof(useMin_));
  memcpy(useMax_, calMax_, sizeof(useMax_));
}

// ==================================================================== penyesuaian otomatis saat mulai
LineFollower::Adapt LineFollower::adaptStart() {
  useCalibration();
  adaptOdd_ = 0;
  adapt_ = !adaptOn_ ? ADAPT_OFF : !blackLine_ ? ADAPT_WHITE_LINE : !haveCal_ || !calibrated_ ? ADAPT_NO_CAL : adaptMeasure();
  haveRead_ = false;
  return adapt_;
}

LineFollower::Adapt LineFollower::adaptMeasure() {
  const uint16_t part = calMask_;  // laporan kalibrasi terakhir jangan berubah
  calibrationStart();
  const uint32_t t0 = millis();
  while (millis() - t0 < Config::ADAPT_MS) {
    calibrationUpdate();
    yield();
  }
  calMask_ = part;
  if (workCount_ == 0) return ADAPT_UNSTABLE;

  // rata-rata tiap sensor di skala kalibrasi tersimpan (0 = putih lama, 1 = hitam lama, boleh di luar itu)
  float mean[SENSOR_COUNT], v[SENSOR_COUNT];
  uint8_t order[SENSOR_COUNT], n = 0;
  uint16_t live = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (calBadMask_ & (1u << i)) continue;
    mean[i] = (float)workSum_[i] / (float)workCount_;
    const float var = (float)workSumSq_[i] / (float)workCount_ - mean[i] * mean[i];
    if (var > (float)Config::WHITE_CAL_MAX_STD * Config::WHITE_CAL_MAX_STD) {
      adaptOdd_ |= (uint16_t)(1u << i);
      continue;
    }
    v[i] = (mean[i] - calMin_[i]) / (float)(calMax_[i] - calMin_[i]);
    live |= (uint16_t)(1u << i);
    uint8_t k = n++;  // urut naik
    for (; k > 0 && v[order[k - 1]] > v[i]; k--) order[k] = order[k - 1];
    order[k] = i;
  }
  if (n < 8 || __builtin_popcount(adaptOdd_) > 2) return ADAPT_UNSTABLE;
  adaptOdd_ = 0;

  // lompatan terbesar memisahkan lantai (di bawah) dari garis (di atas)
  uint8_t cut = 1;
  for (uint8_t k = 2; k < n; k++)
    if (v[order[k]] - v[order[k - 1]] > v[order[cut]] - v[order[cut - 1]]) cut = k;
  if (v[order[cut]] - v[order[cut - 1]] < Config::ADAPT_MIN_GAP / 1000.0f || n - cut > 5) return ADAPT_NO_LINE;
  uint16_t dark = 0;
  for (uint8_t k = cut; k < n; k++) dark |= (uint16_t)(1u << order[k]);

  // garis = deret gelap terpanjang (sensor mati di antaranya dilewati); garis 20 mm selalu menutupi minimal 2 sensor
  uint16_t line = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    uint16_t run = 0;
    for (; i < SENSOR_COUNT && ((dark & (1u << i)) || !(live & (1u << i))); i++) run |= (uint16_t)(1u << i);
    if ((run & dark) && __builtin_popcount(run) > __builtin_popcount(line)) line = run;
  }
  if (__builtin_popcount(line) < 2 || (dark & ~line)) {
    adaptOdd_ = __builtin_popcount(line) < 2 ? dark : (uint16_t)(dark & ~line);
    return ADAPT_ODD;
  }

  // lantai: di luar garis dan bukan tetangganya (tetangga bisa kena tepi garis)
  const uint16_t floorMask = (uint16_t)(live & ~(line | line << 1 | line >> 1));
  if (__builtin_popcount(floorMask) < 4) return ADAPT_NO_LINE;
  float white[SENSOR_COUNT];
  for (int8_t i = 0; i < SENSOR_COUNT; i++) {
    int8_t l = i, r = i;
    while (l >= 0 && !(floorMask & (1u << l))) l--;
    while (r < SENSOR_COUNT && !(floorMask & (1u << r))) r++;
    if (l == r) white[i] = v[i];
    else if (l < 0) white[i] = v[r];
    else if (r >= SENSOR_COUNT) white[i] = v[l];
    else white[i] = v[l] + (v[r] - v[l]) * (float)(i - l) / (float)(r - l);
  }

  // beda hitam-putih sekarang dibanding kalibrasi: rata-rata sensor yang sepenuhnya di garis
  float most = 0.0f, sum = 0.0f;
  uint8_t full = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++)
    if ((dark & (1u << i)) && v[i] - white[i] > most) most = v[i] - white[i];
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (!(dark & (1u << i)) || v[i] - white[i] < 0.8f * most) continue;
    sum += v[i] - white[i];
    full++;
  }
  const float contrast = sum / (float)full;

  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (calBadMask_ & (1u << i)) continue;
    const float range = (float)(calMax_[i] - calMin_[i]);
    const float w = constrain((float)calMin_[i] + white[i] * range, 0.0f, 4000.0f);
    float b = w + contrast * range;
    if (b > 4095.0f) b = 4095.0f;
    useMin_[i] = (uint16_t)w;
    useMax_[i] = (uint16_t)b;
  }
  return ADAPT_OK;
}

void LineFollower::reverseCal() {
  for (uint8_t i = 0, j = SENSOR_COUNT - 1; i < j; i++, j--) {
    uint16_t t = calMin_[i];
    calMin_[i] = calMin_[j];
    calMin_[j] = t;
    t = calMax_[i];
    calMax_[i] = calMax_[j];
    calMax_[j] = t;
  }
}

void LineFollower::setSensorReversed(bool reversed) {
  if (reversed == sensorReversed_) return;
  sensorReversed_ = reversed;
  reverseCal();
  updateCalState();
  haveRead_ = false;
}

bool LineFollower::calibrate(uint16_t durationMs, bool spin) {
  calibrationStart();
  uint32_t t0 = millis();
  for (;;) {
    uint32_t t = millis() - t0;
    if (t >= durationMs) break;
    if (spin) {
      // ayun: kanan 1 bagian, kiri 2 bagian, kanan 1 bagian -> kembali ke arah awal tiap siklus
      uint32_t phase = (t / Config::CAL_SWING_MS) % 4;
      int dir = (phase == 0 || phase == 3) ? 1 : -1;
      motor(dir * Config::CAL_SPIN_PWM, -dir * Config::CAL_SPIN_PWM);
    }
    calibrationUpdate();
    yield();
  }
  if (spin) stop();
  return calibrationFinish(true);
}

// NVS menyimpan kalibrasi menurut urutan kanal mux (seperti urutan tidak dibalik), supaya tetap cocok kalau urutan
// sensor diganti sesudahnya.
bool LineFollower::saveCalibration() {
  Preferences prefs;
  if (!prefs.begin(NVS_NAMESPACE, false)) return false;
  if (sensorReversed_) reverseCal();
  size_t a = prefs.putBytes("cmin", calMin_, sizeof(calMin_));
  size_t b = prefs.putBytes("cmax", calMax_, sizeof(calMax_));
  if (sensorReversed_) reverseCal();
  prefs.end();
  return a == sizeof(calMin_) && b == sizeof(calMax_);
}

bool LineFollower::loadCalibration() {
  Preferences prefs;
  if (!prefs.begin(NVS_NAMESPACE, true)) return false;  // namespace belum ada = belum pernah kalibrasi
  uint16_t mn[SENSOR_COUNT], mx[SENSOR_COUNT];
  bool ok = prefs.getBytesLength("cmin") == sizeof(mn) && prefs.getBytesLength("cmax") == sizeof(mx) &&
            prefs.getBytes("cmin", mn, sizeof(mn)) == sizeof(mn) && prefs.getBytes("cmax", mx, sizeof(mx)) == sizeof(mx);
  prefs.end();
  if (!ok) return false;
  // 14/12: sensor yang datanya buruk tidak lagi membuat seluruh kalibrasi ditolak (sensor itu saja yang mati)
  memcpy(calMin_, mn, sizeof(mn));
  memcpy(calMax_, mx, sizeof(mx));
  if (sensorReversed_) reverseCal();
  haveCal_ = true;
  updateCalState();
  haveRead_ = false;
  return calibrated_;
}

// ==================================================================== garis & posisi
void LineFollower::setLineColor(bool blackOnWhite) {
  blackLine_ = blackOnWhite;
  haveRead_ = false;
}

static constexpr uint16_t ARM_LEFT_MASK = 0x0007;   // S1..S3
static constexpr uint16_t ARM_RIGHT_MASK = 0x0E00;  // S10..S12

void LineFollower::readSensors() {
  const bool refilled = sampleSensors();

  int32_t num = 0;  // jumlah nilai x posisi x (0,01 mm)
  int32_t den = 0;
  uint16_t pattern = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    int32_t range = (int32_t)useMax_[i] - useMin_[i];
    int32_t v = range > 0 ? ((int32_t)raw_[i] - useMin_[i]) * 1000 / range : 0;
    v = constrain(v, 0, 1000);
    if (!blackLine_) v = 1000 - v;  // garis putih: yang terang jadi 1000
    if (calBadMask_ & (1u << i)) v = 0;  // sensor mati (gagal kalibrasi): tidak ikut posisi / pola
    val_[i] = (uint16_t)v;
    if (v >= threshold_) pattern |= (uint16_t)(1u << i);
    if (v > noiseFloor_) {
      num += v * Config::SENSOR_X_CMM[i];
      den += v;
    }
  }
  pattern_ = pattern;

  // Cabang: harus terlihat BRANCH_CONFIRM bacaan berturut-turut. Sesudah jeda lama, 3 bacaan baru tadi sudah cukup.
  const bool arm[2] = {(pattern & ARM_LEFT_MASK) != 0, (pattern & ARM_RIGHT_MASK) != 0};
  for (uint8_t s = 0; s < 2; s++) {
    if (!arm[s]) armCount_[s] = 0;
    else if (refilled) armCount_[s] = Config::BRANCH_CONFIRM;
    else if (armCount_[s] < Config::BRANCH_CONFIRM) armCount_[s]++;
  }
  branchL_ = armCount_[0] >= Config::BRANCH_CONFIRM;
  branchR_ = armCount_[1] >= Config::BRANCH_CONFIRM;

  if (den < Config::LOST_SUM) {
    lineSeen_ = false;
    position_ = lastSeenPos_ >= 0 ? 1000 : -1000;
  } else {
    const int32_t xOuter = Config::SENSOR_X_CMM[SENSOR_COUNT - 1];
    int32_t p = (num / den) * 1000 / xOuter;
    position_ = (int)constrain(p, -1000, 1000);
    lastSeenPos_ = position_;
    lineSeen_ = true;
  }
}

void LineFollower::refreshSensors() {
  if (!haveRead_ || (uint32_t)(micros() - lastReadUs_) >= Config::SENSOR_CACHE_US) readSensors();
}

uint16_t LineFollower::sensorValue(uint8_t n) {
  if (n < 1 || n > SENSOR_COUNT) return 0;
  refreshSensors();
  return val_[n - 1];
}

uint16_t LineFollower::sensorPattern() {
  refreshSensors();
  return pattern_;
}

int LineFollower::position() {
  refreshSensors();
  return position_;
}

bool LineFollower::lineDetected() {
  refreshSensors();
  return lineSeen_;
}

uint8_t LineFollower::sensorsOnLine() {
  refreshSensors();
  return (uint8_t)__builtin_popcount(pattern_);
}

// ==================================================================== persimpangan
bool LineFollower::branchLeft() {
  refreshSensors();
  return branchL_;
}

bool LineFollower::branchRight() {
  refreshSensors();
  return branchR_;
}

bool LineFollower::junction() {
  refreshSensors();
  return branchL_ || branchR_;
}

// ==================================================================== encoder
long LineFollower::encoderLeft() {
  int32_t l, r;
  LfEncoders::read(l, r);
  return l;
}

long LineFollower::encoderRight() {
  int32_t l, r;
  LfEncoders::read(l, r);
  return r;
}

void LineFollower::resetEncoders() { LfEncoders::reset(); }

void LineFollower::setWheelCal(int cpr, float diameterMm, float trackMm) {
  if (cpr >= 100 && cpr <= 5000) cpr_ = cpr;
  if (diameterMm >= 20.0f && diameterMm <= 80.0f) wheelMm_ = diameterMm;
  if (trackMm >= 50.0f && trackMm <= 200.0f) trackMm_ = trackMm;
  mmPerCount_ = 3.14159265f * wheelMm_ / (float)cpr_;
}

void LineFollower::setEncoderInvert(bool left, bool right) {
  encInvL_ = left;
  encInvR_ = right;
  LfEncoders::setInvert(left, right);
  LfEncoders::reset();
}

uint8_t LineFollower::encoderPins(bool right) { return LfEncoders::pinLevels(right ? 1 : 0); }

float LineFollower::distanceMm() {
  int32_t l, r;
  LfEncoders::read(l, r);
  return (float)(l + r) * 0.5f * mmPerCount_;
}

float LineFollower::headingDeg() {
  int32_t l, r;
  LfEncoders::read(l, r);
  return (float)(r - l) * mmPerCount_ / trackMm_ * 57.29578f;
}

// ==================================================================== tombol (tangga resistor)
uint8_t LineFollower::readButton() {
  if (!btnEnabled_) return BTN_NONE;
  uint32_t mv = readPinMv(Pins::BUTTONS);
  if (mv < Config::BTN_EDGE_UP_MV) return BTN_UP;
  if (mv < Config::BTN_EDGE_DOWN_MV) return BTN_DOWN;
  if (mv < Config::BTN_EDGE_BACK_MV) return BTN_BACK;
  if (mv < Config::BTN_EDGE_OK_MV) return BTN_OK;
  if (mv < Config::BTN_EDGE_NEXT_MV) return BTN_NEXT;
  return BTN_NONE;
}

void LineFollower::updateButtons() {
  uint8_t raw = readButton();
  uint32_t now = millis();
  if (raw != btnRaw_) {
    btnRaw_ = raw;
    btnChangedMs_ = now;
  } else if (raw != btnStable_ && now - btnChangedMs_ >= Config::BTN_DEBOUNCE_MS) {
    btnStable_ = raw;
    if (raw != BTN_NONE) btnClickPending_ = raw;
  }
}

bool LineFollower::buttonPressed(uint8_t id) {
  updateButtons();
  return id != BTN_NONE && btnStable_ == id;
}

uint8_t LineFollower::buttonClicked() {
  updateButtons();
  uint8_t c = btnClickPending_;
  btnClickPending_ = BTN_NONE;
  return c;
}

// ==================================================================== baterai
void LineFollower::updateBattery(bool force) {
  uint32_t now = millis();
  if (!force && vbatHave_ && now - vbatReadMs_ < 20) return;
  vbatReadMs_ = now;
  uint32_t mv = (uint32_t)((float)readPinMv(Pins::VBAT_SENSE) * Config::VBAT_DIVIDER * vbatTrim_);
  if (mv < Config::VBAT_PRESENT_MV) {
    vbatMv_ = 0;  // tidak ada baterai (hanya USB)
  } else if (!vbatHave_ || vbatMv_ == 0) {
    vbatMv_ = (uint16_t)mv;
  } else {
    vbatMv_ = (uint16_t)(((uint32_t)vbatMv_ * 7 + mv) / 8);  // rata-rata bergerak
  }
  vbatHave_ = true;

  // pemutus motor; 0 (tidak terbaca) tidak mengubah apa pun
  if (vbatMv_ >= Config::VBAT_CUT_RESET_MV) vbatCut_ = false;
  if (vbatMv_ == 0 || vbatMv_ >= Config::VBAT_CUT_MV) vbatLowMs_ = 0;
  else if (vbatLowMs_ == 0) vbatLowMs_ = now ? now : 1;
  else if (now - vbatLowMs_ >= Config::VBAT_CUT_HOLD_MS) vbatCut_ = true;
}

bool LineFollower::batteryCut() {
  updateBattery();
  return vbatCut_;
}

bool LineFollower::calibrateBattery(float volt) {
  const uint16_t mv = batteryMillivolts();
  if (mv == 0) return false;
  const float k = vbatTrim_ * volt * 1000.0f / (float)mv;
  if (!(k >= 0.75f && k <= 1.25f)) return false;
  vbatTrim_ = k;
  vbatHave_ = false;  // rata-rata mulai lagi dengan koreksi baru
  vbatLowMs_ = 0;
  return true;
}

uint16_t LineFollower::batteryMillivolts() {
  updateBattery();
  return vbatMv_;
}

float LineFollower::batteryVoltage() { return batteryMillivolts() / 1000.0f; }

bool LineFollower::batteryLow() {
  uint16_t mv = batteryMillivolts();
  return mv != 0 && mv < Config::VBAT_LOW_MV;
}

// ==================================================================== motor (TB6612FNG)
// PWM LEDC 20 kHz 8 bit. Core 3.x memakai nomor pin, core 2.x memakai nomor kanal.
static constexpr uint8_t PWM_CH_LEFT = 0;
static constexpr uint8_t PWM_CH_RIGHT = 1;

static void pwmInit(uint8_t pin, uint8_t ch) {
#if LF_CORE3
  (void)ch;
  ledcAttach(pin, Config::PWM_FREQ_HZ, Config::PWM_BITS);
#else
  ledcSetup(ch, Config::PWM_FREQ_HZ, Config::PWM_BITS);
  ledcAttachPin(pin, ch);
#endif
}

static void pwmWrite(uint8_t pin, uint8_t ch, uint32_t duty) {
#if LF_CORE3
  (void)ch;
  ledcWrite(pin, duty);
#else
  (void)pin;
  ledcWrite(ch, duty);
#endif
}

// Satu kanal TB6612: IN1/IN2 menentukan arah, PWM besarnya. v == 0 -> IN1 = IN2 = HIGH = rem.
static void driveChannel(uint8_t in1, uint8_t in2, uint8_t pwmPin, uint8_t ch, int v) {
  if (v > 0) {
    digitalWrite(in1, HIGH);
    digitalWrite(in2, LOW);
  } else if (v < 0) {
    digitalWrite(in1, LOW);
    digitalWrite(in2, HIGH);
  } else {
    digitalWrite(in1, HIGH);
    digitalWrite(in2, HIGH);
  }
  pwmWrite(pwmPin, ch, (uint32_t)abs(v));
}

void LineFollower::driveRaw(int left, int right) {
  if (motInvL_) left = -left;
  if (motInvR_) right = -right;
  left = constrain(left, -255, 255);
  right = constrain(right, -255, 255);
  if (trim_ > 0.0f) right = (int)lroundf((float)right * (1.0f - trim_ / 100.0f));  // sesudah dibatasi 255
  if (trim_ < 0.0f) left = (int)lroundf((float)left * (1.0f + trim_ / 100.0f));
  driveChannel(Pins::MOTOR_AIN1, Pins::MOTOR_AIN2, Pins::MOTOR_PWMA, PWM_CH_LEFT, left);
  driveChannel(Pins::MOTOR_BIN1, Pins::MOTOR_BIN2, Pins::MOTOR_PWMB, PWM_CH_RIGHT, right);
  if (!motorsEnabled_) {
    digitalWrite(Pins::MOTOR_STBY, HIGH);
    motorsEnabled_ = true;
  }
}

// Pengaman runIndex(): sesudah satu indeks selesai robot tetap jalan supaya indeks berikutnya menyambung. Kalau
// program tidak memanggil motor()/runIndex() lagi dalam 300 ms (mis. lupa aksi berhenti), timer ini mengerem.
static esp_timer_handle_t chainTimer = nullptr;
static volatile bool chainBraked = false;  // pengaman sudah mengerem: batas percepatan mulai lagi dari 0

static void chainWatchdogFire(void*) {
  driveChannel(Pins::MOTOR_AIN1, Pins::MOTOR_AIN2, Pins::MOTOR_PWMA, PWM_CH_LEFT, 0);
  driveChannel(Pins::MOTOR_BIN1, Pins::MOTOR_BIN2, Pins::MOTOR_PWMB, PWM_CH_RIGHT, 0);
  chainBraked = true;
}

void LineFollower::armChainWatchdog() {
  if (chainTimer == nullptr) return;
  esp_timer_stop(chainTimer);
  esp_timer_start_once(chainTimer, 300000ULL);
  chainWdArmed_ = true;
}

void LineFollower::disarmChainWatchdog() {
  if (!chainWdArmed_) return;
  chainWdArmed_ = false;
  esp_timer_stop(chainTimer);
}

void LineFollower::motor(int left, int right) {
  disarmChainWatchdog();
  updateBattery();
  if (vbatCut_) left = right = 0;  // baterai lemah: hanya boleh mengerem
  lastLeft_ = constrain(left, -255, 255);
  lastRight_ = constrain(right, -255, 255);
  basePwm_ = (float)(lastLeft_ + lastRight_) * 0.5f;
  baseUs_ = micros();
  chainBraked = false;
  int l = lastLeft_, r = lastRight_;
  if (voltageComp_ && vbatMv_ >= Config::COMP_MIN_VBAT_MV) {  // hanya USB / baterai tidak terbaca: tanpa kompensasi
    l = (int)((int32_t)l * Config::MOTOR_NOMINAL_MV / vbatMv_);
    r = (int)((int32_t)r * Config::MOTOR_NOMINAL_MV / vbatMv_);
  }
  driveRaw(l, r);
}

void LineFollower::stop() { motor(0, 0); }

// Batas percepatan maju: rata-rata kiri-kanan (base) naik paling cepat accelMmS2_ dari rata-rata yang terakhir
// diperintah motor(); turun langsung. Selisih kiri-kanan (corr) tidak dibatasi. Pemanggil (follow, maju lurus) jalan
// ±1 kHz; jeda lebih dari 20 ms (mis. layar OLED) dihitung 20 ms supaya tidak melompat.
void LineFollower::driveBase(int base, int corr) {
  if (chainBraked) basePwm_ = 0.0f;
  float b = (float)base;
  if (accelMmS2_ > 0.0f && b > basePwm_) {
    float dt = (float)(uint32_t)(micros() - baseUs_) * 1e-6f;
    if (dt > 0.02f) dt = 0.02f;
    float next = basePwm_ + accelMmS2_ * (255.0f / Config::MOTOR_MAX_MM_S) * dt;
    if (next < b) b = next;
  }
  int bi = (int)lroundf(b);
  motor(bi + corr, bi - corr);
  basePwm_ = b;  // simpan pecahannya: kenaikan tiap 1 ms (±0,2 PWM) tidak hilang karena pembulatan
}

void LineFollower::release() {
  driveChannel(Pins::MOTOR_AIN1, Pins::MOTOR_AIN2, Pins::MOTOR_PWMA, PWM_CH_LEFT, 0);
  driveChannel(Pins::MOTOR_BIN1, Pins::MOTOR_BIN2, Pins::MOTOR_PWMB, PWM_CH_RIGHT, 0);
  digitalWrite(Pins::MOTOR_STBY, LOW);
  motorsEnabled_ = false;
  lastLeft_ = lastRight_ = 0;
  basePwm_ = 0.0f;
}

// ==================================================================== PID ikut garis
void LineFollower::follow(int speed, float kp, float kd) {
  const uint32_t period = 1000000UL / Config::FOLLOW_HZ;
  uint32_t now = micros();
  uint32_t since = now - lastFollowUs_;
  // Laju tetap: terlalu cepat -> langsung kembali. Jadwal maju tepat 1 periode tiap langkah (bukan "now"), dan
  // panggilan sampai 1/8 periode lebih awal diterima, supaya pemanggil yang juga berjalan 1 kHz (routeUpdate)
  // tidak membuat PID melompati satu siklus karena selisih beberapa mikrodetik.
  if (followStarted_ && since < period - period / 8) return;
  bool fresh = !followStarted_ || since > 20 * period;  // baru mulai / lama tidak dipanggil: suku D nol

  lastFollowUs_ = (fresh || since > 2 * period) ? now : lastFollowUs_ + period;
  refreshSensors();  // bacaan < 0,5 ms dipakai ulang (routeUpdate sudah membaca di siklus yang sama)
  int err = position_;
  err = err > deadZone_ ? err - deadZone_ : (err < -deadZone_ ? err + deadZone_ : 0);
  // saringan D orde satu; dFilterMs_ 0 = selisih mentah
  if (fresh) dFilt_ = 0.0f;
  else dFilt_ += ((float)(err - prevError_) - dFilt_) / (1.0f + (float)dFilterMs_ * (Config::FOLLOW_HZ / 1000.0f));
  prevError_ = err;
  followStarted_ = true;

  float u = kp * (float)err + kd * dFilt_;
  int corr = (int)constrain(u, -510.0f, 510.0f);
  lastCorrection_ = corr;
  driveBase(speed, corr);  // garis di kanan (err > 0) -> roda kiri lebih cepat -> belok kanan
}

// ==================================================================== melambat di cabang
float LineFollower::wheelSpeed() {
  uint32_t now = micros(), dt = now - spUs_;
  if (dt >= 10000) {
    int32_t l, r;
    LfEncoders::read(l, r);
    int32_t dl = abs(l - spL_), dr = abs(r - spR_);
    // roda tercepat, bukan rata-rata: satu encoder rusak tidak membuat robot dikira sudah pelan
    spMmS_ = dt < 100000 ? (float)(dl > dr ? dl : dr) * mmPerCount_ * 1e6f / (float)dt : -1.0f;
    spL_ = l;
    spR_ = r;
    spUs_ = now;
  }
  return spMmS_;
}

void LineFollower::cornerBegin(int cruise) {
  cruisePwm_ = cruise;
  slowPwm_ = cruise * 4 / 5;  // robot yang sudah jalan pelan tetap melambat di cabang
  if (slowPwm_ > cornerPwm_) slowPwm_ = cornerPwm_;
  cornerOn_ = braking_ = true;
  stalled_ = false;
  brakeMs_ = millis();
  wheelSpeed();
}

int LineFollower::cornerBase() {
  uint32_t now = millis();
  float v = wheelSpeed();
  if (braking_) {
    float target = (float)slowPwm_ * (Config::MOTOR_MAX_MM_S / 255.0f);
    uint32_t el = now - brakeMs_;
    if (el < 15 || (el < Config::BRAKE_MAX_MS && (v < 0.0f || v > target))) return 0;
    braking_ = false;
    movedMs_ = now;
    basePwm_ = (float)slowPwm_;  // langsung PWM pelan: batas percepatan tidak memulai lagi dari nol
    baseUs_ = micros();
  }
  if (v < 0.0f || v > slowPwm_ * (Config::MOTOR_MAX_MM_S / 255.0f) * Config::STALL_RATIO) movedMs_ = now;
  if (now - movedMs_ >= Config::STALL_MS) stalled_ = true;
  if (!stalled_) return slowPwm_;
  return cruisePwm_ < Config::APPROACH_PWM ? cruisePwm_ : Config::APPROACH_PWM;  // macet: PWM yang terbukti jalan
}

void LineFollower::followCorner(int speed, float kp, float kd) {
  if (cornerPwm_ == 0) {
    cornerOn_ = false;
    follow(speed, kp, kd);
    return;
  }
  // memakai hasil bacaan follow() sebelumnya (±1 ms lalu), jadi hitungan BRANCH_CONFIRM tidak berubah
  uint32_t now = millis();
  if (branchL_ || branchR_ || !lineSeen_) {
    if (!cornerOn_) cornerBegin(speed);
    cornerMs_ = now;
  } else if (cornerOn_ && now - cornerMs_ >= Config::CORNER_HOLD_MS) {
    cornerOn_ = false;
  }
  follow(cornerOn_ ? cornerBase() : speed, kp, kd);
}

// ==================================================================== begin
void LineFollower::begin() {
  // Motor mati dulu: STBY LOW, arah LOW, PWM 0
  pinMode(Pins::MOTOR_STBY, OUTPUT);
  digitalWrite(Pins::MOTOR_STBY, LOW);
  motorsEnabled_ = false;
  const uint8_t dirPins[] = {Pins::MOTOR_AIN1, Pins::MOTOR_AIN2, Pins::MOTOR_BIN1, Pins::MOTOR_BIN2};
  for (uint8_t p : dirPins) {
    pinMode(p, OUTPUT);
    digitalWrite(p, LOW);
  }
  pwmInit(Pins::MOTOR_PWMA, PWM_CH_LEFT);
  pwmInit(Pins::MOTOR_PWMB, PWM_CH_RIGHT);
  pwmWrite(Pins::MOTOR_PWMA, PWM_CH_LEFT, 0);
  pwmWrite(Pins::MOTOR_PWMB, PWM_CH_RIGHT, 0);

  // Mux + ADC1 (atenuasi 11 dB: rentang sampai ±3,1 V)
  const uint8_t muxPins[] = {Pins::MUX_S0, Pins::MUX_S1, Pins::MUX_S2, Pins::MUX_S3};
  for (uint8_t p : muxPins) {
    pinMode(p, OUTPUT);
    digitalWrite(p, LOW);
  }
  analogReadResolution(12);
  analogSetPinAttenuation(Pins::MUX_SIG, ADC_11db);
  analogSetPinAttenuation(Pins::VBAT_SENSE, ADC_11db);
  analogSetPinAttenuation(Pins::BUTTONS, ADC_11db);

  // Kalibrasi bawaan sebelum ada data: rentang ADC penuh. Lalu coba muat hasil kalibrasi terakhir dari NVS.
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    calMin_[i] = 0;
    calMax_[i] = 4095;
  }
  useCalibration();
  haveCal_ = false;
  calibrated_ = false;
  loadCalibration();

  // Buzzer
  pinMode(Pins::BUZZER, OUTPUT);
  digitalWrite(Pins::BUZZER, LOW);
  if (buzzerTimer == nullptr) {
    esp_timer_create_args_t args = {};
    args.callback = &buzzerOff;
    args.name = "lf_buzzer";
    esp_timer_create(&args, &buzzerTimer);
  }

  if (chainTimer == nullptr) {
    esp_timer_create_args_t args = {};
    args.callback = &chainWatchdogFire;
    args.name = "lf_chain";
    esp_timer_create(&args, &chainTimer);
  }

  // Encoder (PCNT) dan baterai
  LfEncoders::begin();
  updateBattery(true);
}
