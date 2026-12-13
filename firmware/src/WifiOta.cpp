// WifiOta.cpp — Wi-Fi robot: hotspot sendiri (AP) untuk kontrol dari laptop, ikut jaringan router (STA, opsional),
// dan upload firmware lewat Wi-Fi (OTA). Bagian STA + OTA diambil dari program teman (ltm_wifi.ino, 13/12/2026) lalu
// disesuaikan dengan aturan firmware ini: tanpa String, tanpa delay(), tidak pernah menunggu di loop().
//
// - Wi-Fi NYALA bawaan (sejak OLED + board interface tidak dipakai, robot dikontrol dari laptop). Nyala / mati
//   lewat serial / konsol web "wifi on|off" atau Menu > Wi-Fi di OLED. Keadaan terakhir diingat di NVS (namespace
//   "lfm_wifi"), jadi MATIKAN SEBELUM LOMBA: robot wajib otonom (guidebook butir B).
// - Hotspot: nama AP_NAME, sandi = sandi OTA (bawaan OTA_DEFAULT_PASS, ganti "wifi ota <sandi>"), robot di
//   http://192.168.4.1 (halaman kontrol WebUi.cpp). Laptop cukup sambung ke hotspot ini, tanpa router.
// - Router (opsional): "wifi ssid <nama>" + "wifi pass <sandi>" (disimpan di NVS, hanya 2,4 GHz). Satu radio: selama
//   mencari router, hotspot ikut tersendat, jadi percobaan dibatasi (STA_MAX_FAILS) dan tidak diulang selama ada
//   laptop tersambung ke hotspot. Kanal hotspot ikut kanal router begitu tersambung (laptop tersambung ulang).
// - Sambung ulang dan OTA hanya dilayani saat robot diam (mode IDLE) supaya PID 1 kHz tidak terganggu, dan robot
//   yang sedang jalan tidak dihentikan oleh upload dari laptop lain.
// - OTA: pio run -e x1_ota -t upload (platformio.ini, alamat 192.168.4.1), atau port jaringan "lfm-x1" di Arduino IDE.
// - Semua ADC robot di ADC1, jadi aman dipakai bersamaan dengan Wi-Fi (ADC2 tidak bisa dipakai saat Wi-Fi nyala).
#include <ArduinoOTA.h>
#include <Preferences.h>
#include <WiFi.h>

#include "App.h"

static const char* const HOSTNAME = "lfm-x1";
static const char* const AP_NAME = "LFM-X1";
static const uint8_t AP_CHANNEL = 6;
static const uint8_t AP_MAX_CLIENTS = 4;
static const char* const OTA_DEFAULT_PASS = "lfmx1234";
static const char* const WIFI_NVS = "lfm_wifi";
static const uint32_t CONNECT_TIMEOUT_MS = 15000;  // batas satu percobaan sambung ke router
static const uint32_t RETRY_MS = 10000;            // jeda sebelum mencoba lagi
static const uint8_t STA_MAX_FAILS = 3;            // router tidak ketemu sekian kali -> berhenti mencoba
static const uint32_t POLL_MS = 250;               // cek status Wi-Fi
static const uint32_t OTA_POLL_MS = 20;            // cek undangan upload OTA

static char ssid[33] = "";
static char pass[65] = "";
static char otaPass[33] = "";
static bool enabled = true;      // pilihan pengguna (diingat di NVS)
static bool radioOn = false;
static bool connecting = false;  // WiFi.begin() sedang berjalan
static bool wasUp = false;       // STA sudah terhubung (untuk deteksi putus)
static bool otaStarted = false;
static bool scanning = false;
static uint8_t staFails = 0;
static uint32_t attemptAt = 0, retryAt = 0;
static int8_t otaLastPct = -1;

// ---------------------------------------------------------------- NVS
static void load() {
  Preferences p;
  if (p.begin(WIFI_NVS, true)) {
    p.getString("ssid", ssid, sizeof(ssid));
    p.getString("pass", pass, sizeof(pass));
    p.getString("ota", otaPass, sizeof(otaPass));
    enabled = p.getBool("aktif", true);  // kunci baru: firmware lama menyimpan "on" (bawaan mati)
    p.end();
  }
  if (strlen(otaPass) < 8) strlcpy(otaPass, OTA_DEFAULT_PASS, sizeof(otaPass));  // sandi hotspot WPA2 min 8
}

static void save() {
  Preferences p;
  if (!p.begin(WIFI_NVS, false)) return;
  p.putString("ssid", ssid);
  p.putString("pass", pass);
  p.putString("ota", otaPass);
  p.putBool("aktif", enabled);
  p.end();
}

// ---------------------------------------------------------------- router (STA)
// Core >= 3 menunggu sampai 100 ms (delay) kalau masih terhubung; timeout 0 = langsung kembali seperti core 2.x.
static void wifiDisconnect(bool radioOff) {
#if LF_CORE3
  WiFi.disconnect(radioOff, false, 0);
#else
  WiFi.disconnect(radioOff);
#endif
}

static void beginConnect() {
  wifiDisconnect(false);  // ESP-IDF menolak config baru selama masih mencoba sambung
  WiFi.begin(ssid, pass[0] ? pass : nullptr);
  connecting = true;
  attemptAt = millis();
}

static void staStart() {
  if (!ssid[0]) return;
  if (!(WiFi.getMode() & WIFI_MODE_STA)) WiFi.mode(WIFI_AP_STA);
  staFails = 0;
  wasUp = false;
  beginConnect();
  Out.printf("Wi-Fi: menyambung ke router \"%s\"...\n", ssid);
}

static void staStop() {
  connecting = false;
  wasUp = false;
  if (WiFi.getMode() & WIFI_MODE_STA) {
    wifiDisconnect(false);
    WiFi.enableSTA(false);
  }
}

// ---------------------------------------------------------------- OTA
static void otaStop() {
  if (!otaStarted) return;
  ArduinoOTA.end();
  otaStarted = false;
}

static void otaBegin() {
  if (otaStarted) return;
  static bool configured = false;
  if (!configured) {
    // nama dan sandi hanya bisa diatur sebelum OTA pertama kali jalan (core 2.x): sandi baru berlaku sesudah restart
    configured = true;
    ArduinoOTA.setHostname(HOSTNAME);
    ArduinoOTA.setPassword(otaPass);
    ArduinoOTA.onStart([]() {
      // menulis flash menahan loop() sampai selesai: motor wajib berhenti dulu
      stopAll("upload OTA");
      otaLastPct = 0;
      Out.println(F("OTA: menerima firmware, robot berhenti"));
      uiOta(0, "Menerima firmware");
    });
    ArduinoOTA.onProgress([](unsigned int done, unsigned int total) {
      int8_t pct = total ? (int8_t)((uint64_t)done * 100 / total) : 0;
      if (pct >= otaLastPct + 5) {  // OLED ±25 ms per gambar: cukup tiap 5%
        otaLastPct = pct;
        uiOta(pct, "Menerima firmware");
      }
    });
    ArduinoOTA.onEnd([]() {
      Out.println(F("OTA: selesai, restart"));
      uiOta(100, "Selesai, restart...");
    });
    ArduinoOTA.onError([](ota_error_t e) {
      static const char* const WHY[] = {"sandi salah", "gagal mulai", "gagal sambung", "gagal terima", "gagal akhir"};
      Out.printf("OTA: gagal, %s (kode %u)\n", (unsigned)e < 5 ? WHY[e] : "?", (unsigned)e);
      uiOta(-1, "OTA gagal");
    });
  }
  ArduinoOTA.begin();
  otaStarted = true;
}

// ---------------------------------------------------------------- radio nyala / mati
static void radioStart() {
  WiFi.persistent(false);        // pengaturan cukup di NVS "lfm_wifi", tidak ditulis ulang ke flash Wi-Fi
  WiFi.setAutoReconnect(false);  // sambung ulang diatur wifiPoll()
  WiFi.setHostname(HOSTNAME);    // harus sebelum WiFi.mode()
  WiFi.mode(ssid[0] ? WIFI_AP_STA : WIFI_AP);
  if (!WiFi.softAP(AP_NAME, otaPass, AP_CHANNEL, 0, AP_MAX_CLIENTS)) Out.println(F("Wi-Fi: hotspot GAGAL dimulai"));
  WiFi.setSleep(false);  // tanpa hemat daya: balasan ke laptop lebih cepat
  radioOn = true;
  char ip[16];
  wifiApIpText(ip, sizeof(ip));
  Out.printf("Wi-Fi: hotspot \"%s\" (sandi %s), buka http://%s di laptop\n", AP_NAME, otaPass, ip);
  otaBegin();
  webStart();
  staStart();
}

static void radioStop() {
  webStop();
  otaStop();
  if (scanning) {
    WiFi.scanDelete();
    scanning = false;
  }
  connecting = false;
  wasUp = false;
  radioOn = false;
  WiFi.softAPdisconnect(true);
  wifiDisconnect(true);
  WiFi.mode(WIFI_OFF);
}

// ---------------------------------------------------------------- scan (tidak menunggu)
static void pollScan() {
  int16_t n = WiFi.scanComplete();
  if (n == WIFI_SCAN_RUNNING) return;
  scanning = false;
  if (n <= 0) Out.println(F("  (tidak ada jaringan / scan gagal)"));
  for (int16_t i = 0; i < n; i++) {
    const wifi_ap_record_t* ap = (const wifi_ap_record_t*)WiFi.getScanInfoByIndex(i);
    if (!ap) continue;
    Out.printf("  %2d) %-32s %4d dBm  %s\n", i + 1, (const char*)ap->ssid, ap->rssi,
               ap->authmode == WIFI_AUTH_OPEN ? "terbuka" : "bersandi");
  }
  WiFi.scanDelete();
  if (!radioOn) WiFi.mode(WIFI_OFF);
  else if (!ssid[0]) WiFi.enableSTA(false);  // scan menyalakan STA; tanpa router cukup hotspot
}

// ---------------------------------------------------------------- antarmuka modul
void wifiBegin() {
  load();
  if (enabled) radioStart();
}

void wifiPoll() {
  if (scanning) pollScan();
  if (!radioOn) return;
  uint32_t now = millis();
  bool idle = (mode == MODE_IDLE && !appBusy);
  static uint32_t lastOta = 0, lastPoll = 0;
  if (otaStarted && idle && now - lastOta >= OTA_POLL_MS) {
    lastOta = now;
    ArduinoOTA.handle();  // saat upload, berhenti di sini sampai selesai (robot sudah berhenti di onStart)
  }
  if (!ssid[0] || now - lastPoll < POLL_MS) return;
  lastPoll = now;

  if (WiFi.status() == WL_CONNECTED) {
    connecting = false;
    staFails = 0;
    if (!wasUp) {
      wasUp = true;
      char ip[16];
      wifiIpText(ip, sizeof(ip));
      Out.printf("Wi-Fi: terhubung ke router \"%s\", IP %s, sinyal %d dBm (halaman: http://%s)\n", ssid, ip,
                 (int)WiFi.RSSI(), ip);
    }
    return;
  }
  if (wasUp) {
    wasUp = false;
    connecting = false;
    retryAt = now - RETRY_MS;  // langsung coba lagi
    Out.println(F("Wi-Fi: putus dari router, menyambung ulang..."));
  }
  if (!idle || scanning) return;  // sambung ulang ditunda sampai robot diam / scan selesai
  if (connecting) {
    if (now - attemptAt > CONNECT_TIMEOUT_MS) {
      wifiDisconnect(false);
      connecting = false;
      retryAt = now;
      if (++staFails >= STA_MAX_FAILS) {
        Out.printf("Wi-Fi: router \"%s\" tidak tersambung %u kali, berhenti mencoba (hotspot tetap jalan). "
                   "Coba lagi: wifi on\n", ssid, staFails);
      } else {
        Out.println(F("Wi-Fi: gagal tersambung ke router (cek SSID/sandi, harus 2,4 GHz), coba lagi 10 s"));
      }
    }
  } else if (staFails < STA_MAX_FAILS && wifiApClients() == 0 && now - retryAt >= RETRY_MS) {
    beginConnect();  // tidak dicoba selama ada laptop di hotspot: mencari router membuat hotspot tersendat
  }
}

bool wifiSetEnabled(bool on) {
  if (on) {
    if (radioOn) {
      if (ssid[0]) staStart();  // sudah nyala: coba router lagi (sesudah berhenti mencoba)
      else Out.println(F("Wi-Fi sudah nyala (hotspot)"));
    } else {
      radioStart();
    }
    enabled = true;
  } else {
    radioStop();
    enabled = false;
    Out.println(F("Wi-Fi: mati"));
  }
  save();
  return true;
}

bool wifiEnabled() { return enabled; }
bool wifiConnected() { return radioOn && ssid[0] && WiFi.status() == WL_CONNECTED; }
const char* wifiSsid() { return ssid; }
const char* wifiHostname() { return HOSTNAME; }
const char* wifiApName() { return AP_NAME; }
uint8_t wifiApClients() { return radioOn ? WiFi.softAPgetStationNum() : 0; }
int wifiRssi() { return wifiConnected() ? WiFi.RSSI() : 0; }

const char* wifiStatusText() {
  if (!radioOn) return "MATI";
  if (wifiConnected()) return "Terhubung";
  if (connecting) return "Menyambung";
  return wasUp ? "Terputus" : "Hotspot";
}

void wifiIpText(char* buf, size_t n) {
  if (!wifiConnected()) {
    snprintf(buf, n, "-");
    return;
  }
  IPAddress ip = WiFi.localIP();
  snprintf(buf, n, "%u.%u.%u.%u", ip[0], ip[1], ip[2], ip[3]);
}

void wifiApIpText(char* buf, size_t n) {
  if (!radioOn) {
    snprintf(buf, n, "-");
    return;
  }
  IPAddress ip = WiFi.softAPIP();
  snprintf(buf, n, "%u.%u.%u.%u", ip[0], ip[1], ip[2], ip[3]);
}

void wifiPrintStatus() {
  if (!radioOn) {
    Out.println(F("Wi-Fi MATI (wifi on = nyalakan)"));
    return;
  }
  char ip[16];
  wifiApIpText(ip, sizeof(ip));
  Out.printf("Hotspot \"%s\" (sandi %s), http://%s, %u perangkat tersambung\n", AP_NAME, otaPass, ip,
             (unsigned)wifiApClients());
  if (!ssid[0]) {
    Out.println(F("Router: tidak dipakai (wifi ssid <nama> untuk ikut jaringan router)"));
    return;
  }
  wifiIpText(ip, sizeof(ip));
  Out.printf("Router \"%s\" (sandi %s): %s, IP %s", ssid, pass[0] ? "tersimpan" : "kosong", wifiStatusText(), ip);
  if (wifiConnected()) Out.printf(", sinyal %d dBm", (int)WiFi.RSSI());
  if (!wifiConnected() && !connecting && staFails >= STA_MAX_FAILS) Out.print(F(", berhenti mencoba (wifi on)"));
  Out.println();
}

void wifiScan() {
  if (scanning) return;
  if (!radioOn) {
    WiFi.mode(WIFI_STA);
  } else if (connecting) {
    wifiDisconnect(false);  // scan ditolak selama mencoba sambung; sambung lagi sesudah scan
    connecting = false;
    retryAt = millis();
  }
  if (WiFi.scanNetworks(true) == WIFI_SCAN_FAILED) {
    Out.println(F("Wi-Fi: scan gagal dimulai"));
    if (!radioOn) WiFi.mode(WIFI_OFF);
    return;
  }
  scanning = true;
  Out.println(F("Wi-Fi: mencari jaringan (hotspot tersendat sebentar)..."));
}

// Ganti SSID / sandi router: disimpan, lalu sambung ulang kalau Wi-Fi sedang nyala.
bool wifiSetSsid(const char* s) {
  size_t n = strlen(s);
  if (n == 0 || n >= sizeof(ssid)) {
    Out.println(F("SSID harus 1-32 huruf"));
    return false;
  }
  strlcpy(ssid, s, sizeof(ssid));
  save();
  Out.printf("Wi-Fi: SSID router \"%s\" disimpan\n", ssid);
  if (radioOn) staStart();
  if (!pass[0]) Out.println(F("Sandi router: wifi pass <sandi>"));
  return true;
}

bool wifiSetPass(const char* s) {
  size_t n = strlen(s);
  if (n != 0 && (n < 8 || n >= sizeof(pass))) {
    Out.println(F("Sandi WPA harus 8-63 huruf (kosong = jaringan terbuka)"));
    return false;
  }
  strlcpy(pass, s, sizeof(pass));
  save();
  Out.println(n ? F("Wi-Fi: sandi router disimpan") : F("Wi-Fi: sandi router dikosongkan (jaringan terbuka)"));
  if (radioOn) staStart();
  return true;
}

bool wifiSetOtaPass(const char* s) {
  size_t n = strlen(s);
  if (n < 8 || n >= sizeof(otaPass)) {
    Out.println(F("Sandi hotspot/OTA harus 8-32 huruf"));
    return false;
  }
  strlcpy(otaPass, s, sizeof(otaPass));
  save();
  Out.println(F("Sandi hotspot + OTA disimpan, berlaku sesudah robot dinyalakan ulang. "
                "Samakan --auth di platformio.ini"));
  return true;
}

void wifiForget() {
  if (radioOn) staStop();
  ssid[0] = pass[0] = '\0';
  save();
  Out.println(F("Wi-Fi: SSID dan sandi router dihapus (hotspot tetap)"));
}
