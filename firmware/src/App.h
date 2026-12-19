// App.h — keadaan bersama program robot (halaman web lewat Wi-Fi, perintah serial, menu OLED kalau terpasang).
#pragma once

#include <Arduino.h>
#include <LineFollower.h>

#include "LogOut.h"

extern LineFollower robot;

// Pengaturan yang disimpan di NVS (namespace "lfm_app")
struct Settings {
  uint8_t route = 0;       // rute terpilih (0..ROUTE_COUNT-1)
  int16_t kp1000 = 70;     // Kp x 1000 (0,070)
  int16_t kd10 = 35;       // Kd x 10 (3,5)
  int16_t speedPwm = 120;  // kecepatan dasar ikut garis (PWM 0..255, setara 6 V = 255)
  bool blackLine = true;   // garis hitam di lantai putih
  int16_t accel = (int16_t)Config::ACCEL_MAX_MM_S2;  // batas percepatan maju mm/s² (0 = mati), lihat RobotConfig.h
};
extern Settings cfg;

float cfgKp();
float cfgKd();
int cfgSpeedPwm();
void saveSettings();
void applySettings();  // warna garis + PID ke library

// Mode kerja. Hanya satu yang jalan; loop() memanggil langkahnya terus tanpa delay().
enum AppMode : uint8_t { MODE_IDLE, MODE_FOLLOW, MODE_ROUTE, MODE_CALIB, MODE_MOTOR };
extern AppMode mode;
extern int8_t muxHold;  // uji mux: kanal 0..15 ditahan (perintah mux), -1 = mati

// Mulai / hentikan. Semua mengembalikan false kalau tidak bisa dimulai (alasannya di Serial).
bool startRoute(uint8_t routeNo);  // 0-based
bool startFollow();
// mask = sensor yang dikalibrasi; sensor lain tetap memakai hasil sebelumnya (kalibrasi dibagi dua, 16/12)
void startCalibration(bool spin, uint16_t mask = LineFollower::CAL_ALL);
void startWhiteCalibration(uint16_t ms, uint16_t blackRaw, uint16_t mask = LineFollower::CAL_ALL);  // robot diam di putih
void finishCalibration();
void startMotorTest(int left, int right, uint32_t ms);
// Kemudi manual dari halaman web: motor jalan sampai MANUAL_DEADMAN_MS sesudah perintah terakhir (koneksi putus =
// berhenti sendiri). Diabaikan kalau robot sedang menjalankan hal lain. left = right = 0 -> berhenti.
bool manualDrive(int left, int right);
void stopAll(const char* why);
// true selama perintah yang menunggu (maju, putar, belok, indeks) berjalan di dalam consoleRun / perintah serial.
extern bool appBusy;
// Tombol board interface (disimpan di NVS "lfm_app" kunci "btn", bawaan MATI sejak kontrol pindah ke laptop).
void setButtons(bool on);
void setSensorOrder(bool reversed, bool save);
void setCornerSlow(int pwm);  // PWM pelan di cabang, 0 = mati; langsung disimpan

// Info rute terakhir untuk layar hasil
extern uint32_t runStartMs, runTimeMs;
extern uint8_t runIndexReached;
extern const char* runMessage;
extern bool calSpin;
extern bool calWhite;  // kalibrasi yang sedang berjalan = kalibrasi putih
extern uint32_t calStartMs;
extern uint16_t calDurationMs;

// Modul
void consoleBegin();
void consolePoll();
void consoleRun(const char* line);  // jalankan satu baris perintah (sama dengan serial), dipakai halaman web
// Program blok (Program.cpp): teks dari simulator web, disimpan di NVS "lfm_prog", dijalankan LfProgram.
void programBegin();
const char* adaptText();  // hasil penyesuaian sensor saat mulai (main.cpp), kosong kalau belum pernah mulai
void programCommand(const char* sub, const char* rest);  // perintah konsol "prog <sub> <rest>"
// Uji + kalibrasi motor, encoder, dan setelan sensor (Diag.cpp)
void diagBegin();  // setup(): muat setelan dari NVS
void diagPoll();   // loop(): pencacah uji encoder, ukur roda, cek sensor
void diagStop();   // STOP: hentikan uji yang sedang berjalan
bool diagCommand(int argc, char** argv);  // false = bukan perintah modul ini
struct EncTestInfo {
  bool on;
  struct {
    long count;
    uint32_t changesA, changesB;
    uint8_t a, b;
    uint8_t verdict;  // 0 belum ada pulsa, 1 baik, lainnya bermasalah
    const char* text;
  } w[2];
};
void encTestInfo(EncTestInfo& out);  // untuk halaman web
void uiBegin();
void uiUpdate();         // tombol + gambar layar (tidak menggambar saat robot berjalan)
void uiRouteFinished();  // dipanggil saat rute selesai / gagal / dihentikan
void uiOta(int pct, const char* msg);  // layar upload OTA (langsung dikirim); pct < 0 = pesan singkat (gagal)
bool uiOledPresent();                  // OLED terdeteksi di I2C (dicek saat nyala)

// Wi-Fi (WifiOta.cpp): hotspot sendiri (AP) "LFM-X1" selalu ada saat Wi-Fi nyala, ditambah ikut jaringan router
// (STA) kalau SSID diisi. Upload OTA lewat keduanya. NYALA bawaan; nyala/mati dari serial / web "wifi on|off".
void wifiBegin();  // setup(): muat pengaturan dari NVS, nyalakan kalau terakhir nyala
void wifiPoll();   // loop(): sambung ulang + OTA saat robot diam, tidak pernah menunggu
bool wifiSetEnabled(bool on);
bool wifiEnabled();
bool wifiConnected();          // STA terhubung ke router
const char* wifiStatusText();  // "MATI", "Hotspot", "Menyambung", "Terhubung", "Terputus"
const char* wifiSsid();        // SSID router, "" kalau belum diisi
const char* wifiHostname();
const char* wifiApName();      // nama hotspot robot
uint8_t wifiApClients();       // jumlah laptop/HP yang tersambung ke hotspot
int wifiRssi();                          // dBm, 0 kalau belum terhubung
void wifiIpText(char* buf, size_t n);    // IP di jaringan router, "-" kalau belum terhubung
void wifiApIpText(char* buf, size_t n);  // IP robot di hotspotnya (192.168.4.1), "-" kalau Wi-Fi mati
void wifiPrintStatus();
void wifiScan();                         // hasil dicetak beberapa detik kemudian
bool wifiSetSsid(const char* s);
bool wifiSetPass(const char* s);
bool wifiSetOtaPass(const char* s);      // sandi hotspot + upload OTA
void wifiForget();

// Halaman kontrol di http://192.168.4.1 (WebUi.cpp), jalan selama Wi-Fi nyala.
void webStart();  // dipanggil WifiOta saat radio nyala
void webStop();   // dipanggil WifiOta saat radio mati
void webPoll();   // loop(): layani browser (juga saat robot berjalan, supaya STOP selalu bisa)
bool webAbortCheck();  // untuk robot.setAbortCheck(): melayani browser selama perintah menunggu, true = STOP ditekan
