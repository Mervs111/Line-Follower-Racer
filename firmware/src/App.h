// App.h — keadaan bersama program robot (menu OLED + perintah serial).
#pragma once

#include <Arduino.h>
#include <LineFollower.h>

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

// Mulai / hentikan. Semua mengembalikan false kalau tidak bisa dimulai (alasannya di Serial).
bool startRoute(uint8_t routeNo);  // 0-based
bool startFollow();
void startCalibration(bool spin);
void finishCalibration();
void startMotorTest(int left, int right, uint32_t ms);
void stopAll(const char* why);

// Info rute terakhir untuk layar hasil
extern uint32_t runStartMs, runTimeMs;
extern uint8_t runIndexReached;
extern const char* runMessage;
extern bool calSpin;
extern uint32_t calStartMs;
extern uint16_t calDurationMs;

// Modul
void consoleBegin();
void consolePoll();
void uiBegin();
void uiUpdate();         // tombol + gambar layar (tidak menggambar saat robot berjalan)
void uiRouteFinished();  // dipanggil saat rute selesai / gagal / dihentikan
void uiOta(int pct, const char* msg);  // layar upload OTA (langsung dikirim); pct < 0 = pesan singkat (gagal)

// Wi-Fi STA + upload OTA (WifiOta.cpp). Mati bawaan; nyala/mati dari menu OLED atau serial "wifi".
void wifiBegin();  // setup(): muat SSID/sandi dari NVS, nyalakan kalau terakhir nyala
void wifiPoll();   // loop(): sambung ulang + OTA saat robot diam, tidak pernah menunggu
bool wifiSetEnabled(bool on);  // false kalau SSID belum diisi
bool wifiEnabled();
bool wifiConnected();
const char* wifiStatusText();  // "MATI", "Menyambung", "Terhubung", "Terputus"
const char* wifiSsid();        // "" kalau belum diisi
const char* wifiHostname();
int wifiRssi();                          // dBm, 0 kalau belum terhubung
void wifiIpText(char* buf, size_t n);    // "-" kalau belum terhubung
void wifiPrintStatus();
void wifiScan();                         // hasil dicetak ke Serial beberapa detik kemudian
bool wifiSetSsid(const char* s);
bool wifiSetPass(const char* s);
bool wifiSetOtaPass(const char* s);
void wifiForget();
