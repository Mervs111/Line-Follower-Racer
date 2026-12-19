// main.cpp — program robot LFM X1: halaman kontrol di laptop lewat Wi-Fi (WebUi.cpp + WifiOta.cpp, hotspot
// "LFM-X1", http://192.168.4.1), perintah serial untuk tes (Console.cpp), rute path planning per indeks (Routes.cpp),
// menu OLED + 5 tombol (Ui.cpp, hanya kalau OLED terpasang; tombol mati bawaan). Logika robot ada di library
// LineFollower.
//
// loop() tidak pernah menunggu: tiap putaran mengerjakan satu langkah mode aktif (rute, ikut garis, kalibrasi,
// tes motor), lalu serial, menu, Wi-Fi, dan web. Layar OLED (±25 ms per kirim lewat I2C) tidak digambar saat robot
// berjalan supaya PID tetap 1 kHz.
#include <Arduino.h>
#include <Preferences.h>

#include "App.h"
#include "Routes.h"

LineFollower robot;
Settings cfg;
AppMode mode = MODE_IDLE;
bool appBusy = false;

uint32_t runStartMs = 0, runTimeMs = 0;
uint8_t runIndexReached = 0;
const char* runMessage = "";
bool calSpin = false;
bool calWhite = false;
static uint16_t calBlackRaw = Config::WHITE_CAL_BLACK_RAW;
uint32_t calStartMs = 0;
uint16_t calDurationMs = 10000;
int8_t muxHold = -1;

static LfStep routeBuf[MAX_STEPS];
static uint8_t routeLen = 0;
static uint32_t motorUntil = 0;  // 0 = tes motor jalan terus sampai stop
static bool motorQuiet = false;  // kemudi manual web: tidak mencetak "motor berhenti" tiap tombol dilepas
static const uint32_t MANUAL_DEADMAN_MS = 400;
static uint32_t lostSince = 0;

// ---------------------------------------------------------------- pengaturan
float cfgKp() { return cfg.kp1000 / 1000.0f; }
float cfgKd() { return cfg.kd10 / 10.0f; }
int cfgSpeedPwm() { return cfg.speedPwm; }

void saveSettings() {
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  p.putBytes("cfg", &cfg, sizeof(cfg));
  p.end();
}

static void loadSettings() {
  Preferences p;
  if (p.begin("lfm_app", true)) {
    Settings s;
    if (p.getBytesLength("cfg") == sizeof(s) && p.getBytes("cfg", &s, sizeof(s)) == sizeof(s)) cfg = s;
    p.end();
  }
  if (cfg.route >= ROUTE_COUNT) cfg.route = 0;
  cfg.kp1000 = constrain(cfg.kp1000, 0, 999);
  cfg.kd10 = constrain(cfg.kd10, 0, 999);
  cfg.speedPwm = constrain(cfg.speedPwm, 0, 255);
  cfg.accel = constrain(cfg.accel, 0, 9990);
}

// Tombol board interface: kunci "btn" terpisah dari blob "cfg" supaya pengaturan lama tetap terbaca.
static bool loadButtonsSetting() {
  Preferences p;
  bool on = false;
  if (p.begin("lfm_app", true)) {
    on = p.getBool("btn", false);
    p.end();
  }
  return on;
}

// Urutan sensor (S1 <-> S12), kunci "srev" terpisah dari blob "cfg" (14/12)
void setSensorOrder(bool reversed, bool save) {
  robot.setSensorReversed(reversed);
  if (!save) return;
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  p.putBool("srev", reversed);
  p.end();
}

// Melambat di cabang (17/12), kunci "rem" terpisah dari blob "cfg"
void setCornerSlow(int pwm) {
  robot.setCornerSlow(pwm);
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  if (p.getUChar("rem", 0xFF) != robot.cornerSlow() || !p.isKey("rem")) p.putUChar("rem", (uint8_t)robot.cornerSlow());
  p.end();
}

static void loadCornerSlow() {
  Preferences p;
  if (!p.begin("lfm_app", true)) return;
  if (p.isKey("rem")) robot.setCornerSlow(p.getUChar("rem", Config::CORNER_PWM));
  p.end();
}

static void loadSensorOrder() {
  Preferences p;
  if (!p.begin("lfm_app", true)) return;
  bool has = p.isKey("srev");
  bool rev = p.getBool("srev", false);
  p.end();
  if (has) robot.setSensorReversed(rev);
}

void setButtons(bool on) {
  robot.setButtonsEnabled(on);
  Preferences p;
  if (!p.begin("lfm_app", false)) return;
  p.putBool("btn", on);
  p.end();
}

void applySettings() {
  robot.setLineColor(cfg.blackLine);
  robot.setPID(cfgKp(), cfgKd());
  robot.setAccelLimit(cfg.accel);
}

// ---------------------------------------------------------------- mulai / berhenti
static const char* const TRIG_NAMES[] = {"persimpangan", "cabang kiri", "cabang kanan", "kiri+kanan", "ujung garis",
                                         "langsung"};
static const char* const ACT_NAMES[] = {"lurus", "belok kiri", "belok kanan", "putar balik", "berhenti"};

const char* adaptText() {
  static char b[112];
  const LineFollower::Adapt a = robot.adaptResult();
  if (a == LineFollower::ADAPT_ODD || a == LineFollower::ADAPT_UNSTABLE) {
    size_t n = 0;
    b[0] = '\0';
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++)
      if (robot.adaptOddMask() & (1u << i)) n += (size_t)snprintf(b + n, sizeof(b) - n, "S%u ", i + 1);
    strlcat(b, a == LineFollower::ADAPT_ODD ? "gelap di luar garis: cek lantai, bayangan, atau sensornya"
                                            : "bacaannya goyang: robot harus diam, atau cek kabelnya", sizeof(b));
    return b;
  }
  switch (a) {
    case LineFollower::ADAPT_OK: return "sudah disesuaikan dengan lantai dan cahaya sekarang";
    case LineFollower::ADAPT_OFF: return "penyesuaian dimatikan (sesuai on)";
    case LineFollower::ADAPT_WHITE_LINE: return "garis putih: memakai kalibrasi tersimpan";
    case LineFollower::ADAPT_NO_CAL: return "belum dikalibrasi: pakai Kalibrasi putih sekali dulu";
    case LineFollower::ADAPT_NO_LINE: return "garis kurang jelas, memakai kalibrasi tersimpan: taruh robot lurus di garis, bukan di simpang";
    default: return "";
  }
}

// Robot masih diam di garis: baca ulang putih dan hitam (±0,15 s) sebelum jalan.
static void adaptSensors() {
  robot.adaptStart();
  Out.printf("Sensor: %s\n", adaptText());
}

bool startRoute(uint8_t routeNo) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  if (!robot.isCalibrated()) {
    Out.println(F("Rute tidak dimulai: sensor belum dikalibrasi"));
    return false;
  }
  routeLen = buildRoute(routeNo, (uint8_t)cfgSpeedPwm(), routeBuf, MAX_STEPS);
  if (routeLen == 0) {
    Out.println(F("Rute tidak dimulai: rute kosong / tidak ada jalan"));
    return false;
  }
  applySettings();
  robot.setRouteBeep(true);
  Out.printf("Rute %u \"%s\", %u indeks:\n", routeNo + 1, ROUTES[routeNo].name, routeLen);
  for (uint8_t i = 0; i < routeLen; i++) {
    const LfStep& s = routeBuf[i];
    Out.printf("  %2u: jika %s lakukan %s, lalu ikuti garis %s kec %u sejauh %u mm\n", i + 1,
               TRIG_NAMES[s.trigger], ACT_NAMES[s.action], s.whiteLine ? "putih" : "hitam", s.speed, s.followMm);
  }
  adaptSensors();
  robot.routeBegin(routeBuf, routeLen);
  mode = MODE_ROUTE;
  runStartMs = millis();
  runIndexReached = 0;
  runMessage = "";
  return true;
}

bool startFollow() {
  if (mode != MODE_IDLE) stopAll(nullptr);
  if (!robot.isCalibrated()) Out.println(F("PERINGATAN: belum kalibrasi"));
  applySettings();
  adaptSensors();
  robot.resetFollow();
  lostSince = 0;
  mode = MODE_FOLLOW;
  return true;
}

void startCalibration(bool spin, uint16_t mask) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  calSpin = spin;
  calWhite = false;
  calStartMs = millis();
  robot.calibrationStart(mask);
  robot.beep(60);
  mode = MODE_CALIB;
}

void startWhiteCalibration(uint16_t ms, uint16_t blackRaw, uint16_t mask) {
  startCalibration(false, mask);
  calWhite = true;
  calDurationMs = ms;
  calBlackRaw = blackRaw;
}

// "S1-S6 " kalau hanya sebagian sensor yang dikalibrasi, kosong kalau semua. Halaman web membaca teks ini.
static void printCalPart() {
  const uint16_t mask = robot.calibrationMask();
  if (mask == LineFollower::CAL_ALL) return;
  uint8_t first = 0, last = LineFollower::SENSOR_COUNT - 1;
  while (!(mask & (1u << first))) first++;
  while (!(mask & (1u << last))) last--;
  Out.printf("S%u-S%u ", first + 1, last + 1);
}

// Penutup laporan kalibrasi sebagian: sensor bagian lain yang belum dikalibrasi / gagal, dan apakah robot bisa jalan.
static void printCalRest() {
  const uint16_t rest = (uint16_t)(robot.calibrationBadMask() & ~robot.calibrationMask());
  if (rest) {
    Out.print(F(" Bagian lain belum/gagal:"));
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++)
      if (rest & (1u << i)) Out.printf(" S%u", i + 1);
    Out.print(F("."));
  }
  Out.println(robot.isCalibrated() ? F(" Robot bisa jalan.") : F(" Robot belum bisa jalan."));
}

// Alasan gagal per sensor, lalu apakah robot tetap bisa jalan.
static void finishWhiteCalibration() {
  bool ok = robot.calibrationFinishWhite(calBlackRaw, true);
  const uint16_t mask = robot.calibrationMask();
  const bool part = mask != LineFollower::CAL_ALL;
  mode = MODE_IDLE;
  robot.beep(ok ? 60 : 400);
  Out.print(F("Kalibrasi putih "));
  printCalPart();
  if (ok) {
    Out.printf("berhasil, disimpan ke NVS (hitam dianggap %u)", (unsigned)calBlackRaw);
    if (part) {
      Out.print(F("."));
      printCalRest();
    } else {
      Out.println();
    }
    return;
  }
  Out.print(F("GAGAL di"));
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) {
    uint16_t bit = (uint16_t)(1u << i);
    if (robot.calibrationBadMask() & mask & bit)
      Out.printf(" S%u (%s)", i + 1, (robot.calibrationNoisyMask() & bit) ? "loncat-loncat" : "terlalu gelap");
  }
  if (part) {
    Out.print(F("."));
    printCalRest();
    return;
  }
  Out.println(robot.isCalibrated() ? F(": sensor itu tidak dipakai, robot tetap bisa jalan.")
                                   : F(": robot belum bisa jalan."));
}

void finishCalibration() {
  if (calWhite) {
    finishWhiteCalibration();
    return;
  }
  if (calSpin) robot.stop();
  bool ok = robot.calibrationFinish(true);
  const uint16_t mask = robot.calibrationMask();
  const bool part = mask != LineFollower::CAL_ALL;
  mode = MODE_IDLE;
  robot.beep(ok ? 60 : 400);
  Out.print(F("Kalibrasi "));
  printCalPart();
  if (ok) {
    Out.print(F("berhasil, disimpan ke NVS"));
    if (part) {
      Out.print(F("."));
      printCalRest();
    } else {
      Out.println();
    }
  } else {
    Out.print(F("GAGAL di"));
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++)
      if (robot.calibrationBadMask() & mask & (1u << i)) Out.printf(" S%u", i + 1);
    if (part) {
      Out.print(F("."));
      printCalRest();
    } else if (robot.isCalibrated())
      Out.println(F(" (sensor itu tidak dipakai; hasil sensor lain disimpan, robot tetap bisa jalan)."));
    else
      Out.println(F(" (sensor tengah S6/S7 gagal atau lebih dari 2 sensor: robot belum bisa jalan)."));
  }
}

void startMotorTest(int left, int right, uint32_t ms) {
  if (mode != MODE_IDLE) stopAll(nullptr);
  robot.motor(left, right);
  motorUntil = ms ? (millis() + ms) | 1 : 0;
  motorQuiet = false;
  mode = MODE_MOTOR;
}

bool manualDrive(int left, int right) {
  if (appBusy || (mode != MODE_IDLE && mode != MODE_MOTOR)) return false;
  if (left == 0 && right == 0) {
    if (mode == MODE_MOTOR) stopAll(nullptr);
    return true;
  }
  robot.motor(left, right);  // tanpa stop() dulu: perintah berikutnya tiap ±100 ms tidak boleh mengerem sesaat
  motorUntil = (millis() + MANUAL_DEADMAN_MS) | 1;
  motorQuiet = true;
  mode = MODE_MOTOR;
  return true;
}

void stopAll(const char* why) {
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
  if (why) {
    diagStop();
    Out.printf("stop (%s)\n", why);
  }
}

// ---------------------------------------------------------------- langkah tiap mode
static void stepRoute() {
  static uint8_t lastIdx = 0;
  LfRouteState s = robot.routeUpdate();
  if (robot.routeIndex() != lastIdx) {
    lastIdx = robot.routeIndex();
    Out.printf("[%5lu ms] indeks %u\n", (unsigned long)(millis() - runStartMs), lastIdx);
  }
  if (s == ROUTE_RUNNING) return;
  lastIdx = 0;
  mode = MODE_IDLE;
  runTimeMs = millis() - runStartMs;
  runIndexReached = (s == ROUTE_DONE) ? robot.routeCount() : robot.routeIndex() - 1;
  runMessage = robot.routeMessage();
  robot.beep(s == ROUTE_DONE ? 250 : 700);
  Out.printf("%s, %lu.%02lu s, indeks %u/%u\n", runMessage, (unsigned long)(runTimeMs / 1000),
             (unsigned long)(runTimeMs % 1000 / 10), runIndexReached, robot.routeCount());
  uiRouteFinished();
}

static void stepFollow() {
  robot.followCorner(cfgSpeedPwm(), cfgKp(), cfgKd());
  if (robot.lineDetected()) {
    lostSince = 0;
  } else if (lostSince == 0) {
    lostSince = lfStampMs();
  } else if (millis() - lostSince >= robot.lostStopMs()) {
    stopAll("garis hilang");
    robot.beep(300);
  }
}

static void stepCalibration() {
  uint32_t t = millis() - calStartMs;
  if (calSpin) {
    // ayun kanan 1 bagian, kiri 2 bagian, kanan 1 bagian (sama dengan LineFollower::calibrate)
    uint32_t phase = (t / Config::CAL_SWING_MS) % 4;
    int dir = (phase == 0 || phase == 3) ? 1 : -1;
    robot.motor(dir * Config::CAL_SPIN_PWM, -dir * Config::CAL_SPIN_PWM);
  }
  robot.calibrationUpdate();
  if (t >= calDurationMs) finishCalibration();
}

static void stepMotor() {
  if (motorUntil && (int32_t)(millis() - motorUntil) >= 0) {
    robot.stop();
    mode = MODE_IDLE;
    if (!motorQuiet) Out.println(F("motor berhenti (waktu habis)"));
  }
}

// ---------------------------------------------------------------- setup & loop
void setup() {
  Serial.begin(115200);
  robot.begin();  // juga memuat kalibrasi dari NVS
  loadSettings();
  applySettings();
  loadSensorOrder();
  loadCornerSlow();
  robot.setButtonsEnabled(loadButtonsSetting());
  diagBegin();  // ukuran roda, trim, arah motor/encoder, ambang sensor
  robot.setAbortCheck(webAbortCheck);  // STOP di halaman web membatalkan maju/putar/belok/indeks
  uiBegin();
  consoleBegin();
  programBegin();
  wifiBegin();  // sesudah uiBegin(): layar OTA memakai OLED
  robot.beep(80);
  Out.printf("\nLFM X1 firmware %s siap. Kalibrasi: %s. Tombol: %s. Ketik help.\n", LF_VERSION,
             robot.isCalibrated() ? "ada" : "BELUM", robot.buttonsEnabled() ? "nyala" : "mati");
}

// Baterai di bawah 3,2 V per sel: library mematikan motor (rute dan fungsi yang menunggu gagal sendiri), di sini mode yang
// berjalan terus dihentikan dan pesannya dicetak sekali.
static void pollBatteryCut() {
  static bool shown = false;
  const bool cut = robot.batteryCut();
  if (cut && (mode == MODE_FOLLOW || mode == MODE_MOTOR)) stopAll("baterai lemah");
  if (cut == shown) return;
  shown = cut;
  if (!cut) {
    Out.println(F("baterai cukup lagi, motor boleh jalan"));
    return;
  }
  robot.beep(700);
  Out.printf("BATERAI LEMAH %.2f V: motor dimatikan sampai di atas %.1f V. Multimeter beda? ketik bat <volt>\n",
             (double)robot.batteryVoltage(), Config::VBAT_CUT_RESET_MV / 1000.0);
}

void loop() {
  consolePoll();
  pollBatteryCut();
  switch (mode) {
    case MODE_ROUTE: stepRoute(); break;
    case MODE_FOLLOW: stepFollow(); break;
    case MODE_CALIB: stepCalibration(); break;
    case MODE_MOTOR: stepMotor(); break;
    default: break;
  }
  diagPoll();
  uiUpdate();
  wifiPoll();
  webPoll();

  // Peringatan baterai lemah saat diam: bunyi tiap 10 s
  static uint32_t lastBatWarn = 0;
  if (mode == MODE_IDLE && millis() - lastBatWarn >= 10000) {
    lastBatWarn = millis();
    if (robot.batteryLow()) {
      robot.beep(150);
      Out.printf("PERINGATAN: baterai lemah %.2f V\n", robot.batteryVoltage());
    }
  }
}
