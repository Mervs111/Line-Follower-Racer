// pratinjau.cpp — robot tiruan supaya menu OLED asli (firmware/src/Ui.cpp + Routes.cpp + LfRoute.cpp, tanpa
// diubah) jalan di browser sebagai WebAssembly. Yang tiruan: sensor (garis 2 cm di bawah busur 12 QRE rev B),
// baterai, tombol, encoder, buzzer, jalannya rute (tiap indeks dianggap selesai dalam 1,4 s), dan Wi-Fi
// (WifiOta.cpp diganti tiruan: nyala = hotspot LFM-X1; dengan SSID router "Menyambung" 1,5 s -> "Terhubung").
// Logika mode di bawah disalin dari firmware/src/main.cpp; kalau main.cpp berubah, samakan di sini.
#include <Arduino.h>
#include <U8g2lib.h>
#include <Wire.h>

#define private public  // robot tiruan perlu mengisi keadaan internal LineFollower (hanya di berkas ini)
#include <LineFollower.h>
#undef private

#include "App.h"
#include "Routes.h"

SerialShim Serial;
TwoWire Wire;

// ---------------------------------------------------------------- waktu + keadaan tiruan
static uint32_t g_now = 0;
uint32_t millis() { return g_now; }
uint32_t micros() { return g_now * 1000u; }

static uint16_t simBatteryMv = 0;  // 0 = hanya USB
static int32_t simLineX10 = 0;     // posisi tengah garis dari tengah robot, 0,1 mm (+ = kanan)
static bool simLinePresent = true;
static uint8_t simButton = BTN_NONE;
static bool simCalFail = false;    // kalibrasi berikutnya gagal di S4 dan S9
static bool simRouteFail = false;  // rute berikutnya gagal "garis hilang" di indeks 2
static uint32_t beepUntil = 0;
static bool simWifiOn = false;
static uint32_t simWifiOnAt = 0;
static const char* simSsid = "Lab Robotika";
static float encL = 0, encR = 0;
static uint32_t rng = 12345;

// ---------------------------------------------------------------- U8g2 tanpa I2C
static u8g2_t* g_u8g2 = nullptr;

extern "C" uint8_t u8x8_byte_arduino_hw_i2c(u8x8_t* u8x8, uint8_t, uint8_t, void*) {
  g_u8g2 = (u8g2_t*)u8x8;  // u8x8_t adalah anggota pertama u8g2_t
  return 1;
}
extern "C" uint8_t u8x8_gpio_and_delay_arduino(u8x8_t*, uint8_t, uint8_t, void*) { return 1; }
void u8x8_SetPin_HW_I2C(u8x8_t*, uint8_t, uint8_t, uint8_t) {}  // aslinya di U8x8lib.cpp (butuh Wire)

// ---------------------------------------------------------------- LineFollower tiruan
static uint16_t simRaw(uint8_t i) {
  // QRE1113 melihat bercak ±3 mm: nilai = bagian bercak yang jatuh di garis hitam 20 mm
  float x = Config::SENSOR_X_CMM[i] / 100.0f, c = simLineX10 / 10.0f;
  float cover = 0;
  if (simLinePresent) {
    const float s = 3.0f, half = Config::LINE_WIDTH_MM / 2;
    cover = 0.5f * (erff((x - (c - half)) / (s * 1.4142f)) - erff((x - (c + half)) / (s * 1.4142f)));
  }
  rng = rng * 1103515245u + 12345u;
  int noise = (int)((rng >> 16) % 41) - 20;
  int raw = 260 + (int)(cover * 2840.0f) + noise;  // putih ±260, hitam ±3100 (perkiraan)
  return (uint16_t)constrain(raw, 0, 4095);
}

void LineFollower::readRaw(uint16_t out[]) {
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) out[i] = simRaw(i);
}

// Sama dengan LineFollower::readSensors() asli, hanya sumber bacaan mentah yang tiruan.
void LineFollower::readSensors() {
  readRaw(raw_);
  lastReadUs_ = micros();
  haveRead_ = true;
  int32_t num = 0, den = 0;
  uint16_t pattern = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    int32_t range = (int32_t)calMax_[i] - calMin_[i];
    int32_t v = range > 0 ? ((int32_t)raw_[i] - calMin_[i]) * 1000 / range : 0;
    v = constrain(v, 0, 1000);
    if (!blackLine_) v = 1000 - v;
    val_[i] = (uint16_t)v;
    if (v >= Config::LINE_THRESHOLD) pattern |= (uint16_t)(1u << i);
    if (v > Config::NOISE_FLOOR) {
      num += v * Config::SENSOR_X_CMM[i];
      den += v;
    }
  }
  pattern_ = pattern;
  if (den < Config::LOST_SUM) {
    lineSeen_ = false;
    position_ = lastSeenPos_ >= 0 ? 1000 : -1000;
  } else {
    int32_t p = (num / den) * 1000 / Config::SENSOR_X_CMM[SENSOR_COUNT - 1];
    position_ = (int)constrain(p, -1000, 1000);
    lastSeenPos_ = position_;
    lineSeen_ = true;
  }
}
void LineFollower::refreshSensors() {
  if (!haveRead_ || (uint32_t)(micros() - lastReadUs_) >= Config::SENSOR_CACHE_US) readSensors();
}
int LineFollower::position() {
  refreshSensors();
  return position_;
}
bool LineFollower::lineDetected() {
  refreshSensors();
  return lineSeen_;
}
bool LineFollower::branchLeft() {
  refreshSensors();
  return (pattern_ & 0x0007) != 0;
}
bool LineFollower::branchRight() {
  refreshSensors();
  return (pattern_ & 0x0E00) != 0;
}
bool LineFollower::junction() { return branchLeft() || branchRight(); }

void LineFollower::calibrationStart(uint16_t) {  // pratinjau: selalu ke-12 sensor
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    workMin_[i] = 4095;
    workMax_[i] = 0;
  }
}
void LineFollower::calibrationUpdate() {
  readRaw(raw_);
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (simCalFail && (i == 3 || i == 8)) raw_[i] = 900;  // sensor rusak / tertutup: bacaan tidak berubah
    if (raw_[i] < workMin_[i]) workMin_[i] = raw_[i];
    if (raw_[i] > workMax_[i]) workMax_[i] = raw_[i];
  }
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    int32_t range = (int32_t)workMax_[i] - workMin_[i];
    int32_t v = range > 0 ? ((int32_t)raw_[i] - workMin_[i]) * 1000 / range : 0;
    val_[i] = (uint16_t)constrain(v, 0, 1000);
  }
}
bool LineFollower::calibrationFinish(bool) {
  calBadMask_ = 0;
  for (uint8_t i = 0; i < SENSOR_COUNT; i++) {
    if (workMax_[i] > workMin_[i] && workMax_[i] - workMin_[i] >= Config::MIN_CAL_RANGE) {
      calMin_[i] = workMin_[i];
      calMax_[i] = workMax_[i];
    } else {
      calBadMask_ |= (uint16_t)(1u << i);
    }
  }
  calibrated_ = (calBadMask_ == 0);
  haveRead_ = false;
  return calibrated_;
}
void LineFollower::setLineColor(bool blackOnWhite) {
  blackLine_ = blackOnWhite;
  haveRead_ = false;
}

void LineFollower::motor(int left, int right) {
  lastLeft_ = constrain(left, -255, 255);
  lastRight_ = constrain(right, -255, 255);
}
void LineFollower::stop() { lastLeft_ = lastRight_ = 0; }
void LineFollower::driveBase(int base, int corr) { motor(base + corr, base - corr); }
void LineFollower::release() { stop(); }
long LineFollower::encoderLeft() { return (long)encL; }
long LineFollower::encoderRight() { return (long)encR; }
void LineFollower::resetEncoders() { encL = encR = 0; }
float LineFollower::distanceMm() { return (encL + encR) / 2 * Config::MM_PER_COUNT; }
float LineFollower::headingDeg() { return 0; }
void LineFollower::follow(int, float, float) {}
void LineFollower::beep(uint16_t ms) { beepUntil = g_now + ms; }
uint8_t LineFollower::readButton() { return simButton; }
uint16_t LineFollower::batteryMillivolts() { return simBatteryMv; }
float LineFollower::batteryVoltage() { return simBatteryMv / 1000.0f; }
bool LineFollower::batteryLow() { return simBatteryMv != 0 && simBatteryMv < Config::VBAT_LOW_MV; }
void LineFollower::armChainWatchdog() {}
void LineFollower::disarmChainWatchdog() {}

// LfRoute.cpp memanggil fungsi encoder PCNT; di pratinjau tidak pernah sampai ke sana (rute tidak di-update).
#include "LfEncoders.h"
namespace LfEncoders {
bool begin() { return true; }
void read(int32_t& left, int32_t& right) {
  left = (int32_t)encL;
  right = (int32_t)encR;
}
void reset() { encL = encR = 0; }
}  // namespace LfEncoders

// ---------------------------------------------------------------- disalin dari firmware/src/main.cpp
LineFollower robot;
Settings cfg;
AppMode mode = MODE_IDLE;

uint32_t runStartMs = 0, runTimeMs = 0;
uint8_t runIndexReached = 0;
const char* runMessage = "";
bool calSpin = false;
uint32_t calStartMs = 0;
uint16_t calDurationMs = 3000;

static LfStep routeBuf[MAX_STEPS];
static uint8_t routeLen = 0;
static uint32_t motorUntil = 0;
static uint32_t stepStartMs = 0;
static const uint32_t SIM_STEP_MS = 1400;  // tiruan: lama tiap indeks

float cfgKp() { return cfg.kp1000 / 1000.0f; }
float cfgKd() { return cfg.kd10 / 10.0f; }
int cfgSpeedPwm() { return cfg.speedPwm; }
void saveSettings() {}  // NVS tidak ada di browser: pengaturan hanya disimpan selama halaman terbuka
void applySettings() {
  robot.setLineColor(cfg.blackLine);
  robot.setPID(cfgKp(), cfgKd());
}

bool startRoute(uint8_t routeNo) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  if (!robot.isCalibrated()) return false;
  routeLen = buildRoute(routeNo, (uint8_t)cfgSpeedPwm(), routeBuf, MAX_STEPS);
  if (routeLen == 0) return false;
  applySettings();
  robot.setRouteBeep(true);
  robot.routeBegin(routeBuf, routeLen);
  mode = MODE_ROUTE;
  runStartMs = millis();
  stepStartMs = millis();
  runIndexReached = 0;
  runMessage = "";
  return true;
}

bool startFollow() { return false; }  // hanya lewat perintah serial "jalan", tidak ada di menu

void startCalibration(bool spin, uint16_t) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  calSpin = spin;
  calStartMs = millis();
  robot.calibrationStart();
  robot.beep(60);
  mode = MODE_CALIB;
}

void finishCalibration() {
  if (calSpin) robot.stop();
  bool ok = robot.calibrationFinish(true);
  mode = MODE_IDLE;
  robot.beep(ok ? 60 : 400);
}

void startMotorTest(int left, int right, uint32_t ms) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  robot.motor(left, right);
  motorUntil = ms ? (millis() + ms) | 1 : 0;
  mode = MODE_MOTOR;
}

void stopAll(const char*) {
  AppMode was = mode;
  mode = MODE_IDLE;
  if (was == MODE_ROUTE) {
    robot.routeStop();
    runTimeMs = millis() - runStartMs;
    runIndexReached = robot.routeIndex() - 1;
    runMessage = "Dihentikan";
    uiRouteFinished();
  }
  robot.stop();
}

// ---------------------------------------------------------------- Wi-Fi tiruan (pengganti WifiOta.cpp)
bool wifiSetEnabled(bool on) {
  simWifiOn = on;
  simWifiOnAt = g_now;
  return true;
}
bool wifiEnabled() { return simWifiOn; }
bool wifiConnected() { return simWifiOn && simSsid[0] && g_now - simWifiOnAt >= 1500; }
const char* wifiStatusText() {
  if (!simWifiOn) return "MATI";
  if (wifiConnected()) return "Terhubung";
  return simSsid[0] ? "Menyambung" : "Hotspot";
}
const char* wifiSsid() { return simSsid; }
const char* wifiHostname() { return "lfm-x1"; }
const char* wifiApName() { return "LFM-X1"; }
uint8_t wifiApClients() { return simWifiOn ? 1 : 0; }
void wifiApIpText(char* buf, size_t n) { snprintf(buf, n, "%s", simWifiOn ? "192.168.4.1" : "-"); }
int wifiRssi() { return wifiConnected() ? -58 : 0; }
void wifiIpText(char* buf, size_t n) { snprintf(buf, n, "%s", wifiConnected() ? "192.168.1.23" : "-"); }

// Tiruan routeUpdate(): tiap indeks selesai sesudah SIM_STEP_MS, garis di bawah robot bergoyang sedikit.
static void stepRoute() {
  uint32_t t = millis() - stepStartMs;
  simLineX10 = (int32_t)(40.0f * sinf((millis() - runStartMs) / 180.0f));
  if (robot.routeState_ == ROUTE_RUNNING && t >= SIM_STEP_MS) {
    stepStartMs = millis();
    if (simRouteFail && robot.routeIdx_ == 1) {
      robot.routeFail("Gagal: garis hilang");
    } else if (robot.routeIdx_ + 1 >= robot.routeCount_) {
      const LfStep& last = routeBuf[robot.routeIdx_];
      robot.routeState_ = ROUTE_DONE;
      robot.routeMsg_ = (last.action == ACT_STOP) ? "Selesai: berhenti di tujuan" : "Selesai";
      robot.stop();
    } else {
      robot.routeIdx_++;
      robot.beep(30);
    }
  }
  LfRouteState s = robot.routeState_;
  if (s == ROUTE_RUNNING) return;
  simLineX10 = 0;
  mode = MODE_IDLE;
  runTimeMs = millis() - runStartMs;
  runIndexReached = (s == ROUTE_DONE) ? robot.routeCount() : robot.routeIndex() - 1;
  runMessage = robot.routeMessage();
  robot.beep(s == ROUTE_DONE ? 250 : 700);
  uiRouteFinished();
}

static void stepCalibration() {
  uint32_t t = millis() - calStartMs;
  // robot digeser / berayun melintasi garis: garis bergerak kiri-kanan di bawah sensor
  simLineX10 = (int32_t)(600.0f * sinf(t / 1000.0f * 2 * 3.14159f / (calSpin ? 0.6f : 1.5f)));
  if (calSpin) {
    uint32_t phase = (t / Config::CAL_SWING_MS) % 4;
    int dir = (phase == 0 || phase == 3) ? 1 : -1;
    robot.motor(dir * Config::CAL_SPIN_PWM, -dir * Config::CAL_SPIN_PWM);
  }
  robot.calibrationUpdate();
  if (t >= calDurationMs) {
    finishCalibration();
    simLineX10 = 0;
  }
}

static void stepMotor() {
  if (motorUntil && (int32_t)(millis() - motorUntil) >= 0) {
    robot.stop();
    mode = MODE_IDLE;
  }
}

// ---------------------------------------------------------------- antarmuka ke JavaScript
enum : int {
  K_BATTERY_MV = 0,   // set/get
  K_LINE_X10 = 1,     // set/get
  K_LINE_PRESENT = 2, // set
  K_BUTTON = 3,       // set
  K_CALIBRATED = 4,   // set: 1 = anggap sudah kalibrasi, 0 = hapus; get
  K_CAL_FAIL = 5,     // set
  K_ROUTE_FAIL = 6,   // set
  K_BEEP = 7,         // get: buzzer sedang bunyi
  K_MODE = 8,         // get
  K_MOTOR_L = 9,      // get
  K_MOTOR_R = 10,     // get
  K_WIFI_SSID = 11,   // set: 0 = SSID belum diisi (Wi-Fi ikut mati), 1 = "Lab Robotika"
  K_OTA = 12,         // set: gambar layar upload OTA pada persen ini (sekali, layar biasa kembali di langkah berikut)
};

static uint32_t lastStepMs = 0;

extern "C" {

__attribute__((export_name("sim_init"))) void sim_init() {
  g_now = 0;
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) {
    robot.calMin_[i] = 0;
    robot.calMax_[i] = 4095;
  }
  robot.calibrated_ = false;
  applySettings();
  uiBegin();
  robot.beep(80);
}

// Satu putaran loop() pada waktu nowMs (dipanggil JavaScript tiap 5 ms waktu simulasi).
__attribute__((export_name("sim_step"))) void sim_step(uint32_t nowMs) {
  uint32_t dt = nowMs - lastStepMs;
  lastStepMs = nowMs;
  g_now = nowMs;
  // encoder mengikuti PWM motor (±840 hitungan per putaran roda, ±8 putaran/s pada PWM 255)
  encL += (float)robot.lastLeft_ * (float)dt * 0.026f;
  encR += (float)robot.lastRight_ * (float)dt * 0.026f;
  switch (mode) {
    case MODE_ROUTE: stepRoute(); break;
    case MODE_CALIB: stepCalibration(); break;
    case MODE_MOTOR: stepMotor(); break;
    default: break;
  }
  uiUpdate();
  // peringatan baterai lemah saat diam (sama dengan loop() di main.cpp)
  static uint32_t lastBatWarn = 0;
  if (mode == MODE_IDLE && millis() - lastBatWarn >= 10000) {
    lastBatWarn = millis();
    if (robot.batteryLow()) robot.beep(150);
  }
}

__attribute__((export_name("sim_buffer"))) uint8_t* sim_buffer() { return g_u8g2 ? g_u8g2->tile_buf_ptr : nullptr; }

__attribute__((export_name("sim_set"))) void sim_set(int key, int value) {
  switch (key) {
    case K_BATTERY_MV: simBatteryMv = (uint16_t)value; break;
    case K_LINE_X10: simLineX10 = value; break;
    case K_LINE_PRESENT: simLinePresent = value != 0; break;
    case K_BUTTON: simButton = (uint8_t)value; break;
    case K_CALIBRATED:
      for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) {
        robot.calMin_[i] = value ? 250 : 0;
        robot.calMax_[i] = value ? 3120 : 4095;
      }
      robot.calibrated_ = value != 0;
      robot.calBadMask_ = 0;
      robot.haveRead_ = false;
      break;
    case K_CAL_FAIL: simCalFail = value != 0; break;
    case K_ROUTE_FAIL: simRouteFail = value != 0; break;
    case K_WIFI_SSID:
      simSsid = value ? "Lab Robotika" : "";
      break;
    case K_OTA: uiOta(value, "Menerima firmware"); break;
  }
}

__attribute__((export_name("sim_get"))) int sim_get(int key) {
  switch (key) {
    case K_BATTERY_MV: return simBatteryMv;
    case K_LINE_X10: return simLineX10;
    case K_CALIBRATED: return robot.isCalibrated();
    case K_BEEP: return (int32_t)(beepUntil - g_now) > 0;
    case K_MODE: return mode;
    case K_MOTOR_L: return robot.lastLeft_;
    case K_MOTOR_R: return robot.lastRight_;
  }
  return 0;
}

}  // extern "C"
