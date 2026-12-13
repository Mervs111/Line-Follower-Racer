// WifiOta.cpp — Wi-Fi mode STA (robot ikut jaringan router / hotspot HP) + upload firmware lewat Wi-Fi (OTA).
// Diambil dari program teman (ltm_wifi.ino, 13/12/2026) lalu disesuaikan dengan aturan firmware ini: tanpa String,
// tanpa delay(), tidak pernah menunggu di loop().
//
// - Wi-Fi MATI bawaan. Nyala / mati dari menu OLED (Menu > Wi-Fi > OK) atau serial "wifi on|off". Keadaan terakhir
//   diingat di NVS (namespace "lfm_wifi"), jadi matikan sebelum lomba: robot wajib otonom (guidebook butir B).
// - SSID dan kata sandi diisi lewat serial (wifi ssid <nama>, wifi pass <sandi>), disimpan di NVS, tidak di kode.
//   ESP32 hanya bisa jaringan 2,4 GHz.
// - Putus -> menyambung ulang sendiri. Sambung ulang dan OTA hanya dilayani saat robot diam (mode IDLE) supaya PID
//   1 kHz tidak terganggu, dan robot yang sedang jalan tidak dihentikan oleh upload dari laptop lain.
// - OTA: nama perangkat "lfm-x1" (lfm-x1.local), sandi bawaan OTA_DEFAULT_PASS, ganti dengan "wifi ota <sandi>".
//   Upload: pio run -e x1_ota -t upload (platformio.ini), atau port jaringan "lfm-x1" di Arduino IDE.
// - Semua ADC robot di ADC1, jadi aman dipakai bersamaan dengan Wi-Fi (ADC2 tidak bisa dipakai saat Wi-Fi nyala).
#include <ArduinoOTA.h>
#include <Preferences.h>
#include <WiFi.h>

#include "App.h"

static const char* const HOSTNAME = "lfm-x1";
static const char* const OTA_DEFAULT_PASS = "lfmx1234";
static const char* const WIFI_NVS = "lfm_wifi";
static const uint32_t CONNECT_TIMEOUT_MS = 15000;  // batas satu percobaan sambung
static const uint32_t RETRY_MS = 10000;            // jeda sebelum mencoba lagi
static const uint32_t POLL_MS = 250;               // cek status Wi-Fi
static const uint32_t OTA_POLL_MS = 20;            // cek undangan upload OTA

static char ssid[33] = "";
static char pass[65] = "";
static char otaPass[33] = "";
static bool enabled = false;     // pilihan pengguna (diingat di NVS)
static bool connecting = false;  // WiFi.begin() sedang berjalan
static bool wasUp = false;       // sudah terhubung (untuk deteksi putus)
static bool otaStarted = false;
static bool scanning = false;
static uint32_t attemptAt = 0, retryAt = 0;
static int8_t otaLastPct = -1;

// ---------------------------------------------------------------- NVS
static void load() {
  Preferences p;
  if (p.begin(WIFI_NVS, true)) {
    p.getString("ssid", ssid, sizeof(ssid));
    p.getString("pass", pass, sizeof(pass));
    p.getString("ota", otaPass, sizeof(otaPass));
    enabled = p.getBool("on", false);
    p.end();
  }
  if (!otaPass[0]) strlcpy(otaPass, OTA_DEFAULT_PASS, sizeof(otaPass));
}

static void save() {
  Preferences p;
  if (!p.begin(WIFI_NVS, false)) return;
  p.putString("ssid", ssid);
  p.putString("pass", pass);
  p.putString("ota", otaPass);
  p.putBool("on", enabled);
  p.end();
}

// ---------------------------------------------------------------- sambung / putus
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

static void otaStop() {
  if (!otaStarted) return;
  ArduinoOTA.end();
  otaStarted = false;
}

static bool radioStart() {
  if (!ssid[0]) {
    Serial.println(F("Wi-Fi: SSID belum diisi. Ketik: wifi ssid <nama>"));
    return false;
  }
  WiFi.persistent(false);        // SSID/sandi cukup di NVS "lfm_wifi", tidak ditulis ulang ke flash Wi-Fi
  WiFi.setAutoReconnect(false);  // sambung ulang diatur wifiPoll()
  WiFi.setHostname(HOSTNAME);    // harus sebelum WiFi.mode()
  WiFi.mode(WIFI_STA);
  wasUp = false;
  beginConnect();
  Serial.printf("Wi-Fi: menyambung ke \"%s\"...\n", ssid);
  return true;
}

static void radioStop() {
  otaStop();
  if (scanning) {
    WiFi.scanDelete();
    scanning = false;
  }
  connecting = false;
  wasUp = false;
  wifiDisconnect(true);
  WiFi.mode(WIFI_OFF);
}

// ---------------------------------------------------------------- OTA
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
      Serial.println(F("OTA: menerima firmware, robot berhenti"));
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
      Serial.println(F("OTA: selesai, restart"));
      uiOta(100, "Selesai, restart...");
    });
    ArduinoOTA.onError([](ota_error_t e) {
      static const char* const WHY[] = {"sandi salah", "gagal mulai", "gagal sambung", "gagal terima", "gagal akhir"};
      Serial.printf("OTA: gagal, %s (kode %u)\n", (unsigned)e < 5 ? WHY[e] : "?", (unsigned)e);
      uiOta(-1, "OTA gagal");
    });
  }
  ArduinoOTA.begin();
  otaStarted = true;
}

// ---------------------------------------------------------------- scan (tidak menunggu)
static void pollScan() {
  int16_t n = WiFi.scanComplete();
  if (n == WIFI_SCAN_RUNNING) return;
  scanning = false;
  if (n <= 0) Serial.println(F("  (tidak ada jaringan / scan gagal)"));
  for (int16_t i = 0; i < n; i++) {
    const wifi_ap_record_t* ap = (const wifi_ap_record_t*)WiFi.getScanInfoByIndex(i);
    if (!ap) continue;
    Serial.printf("  %2d) %-32s %4d dBm  %s\n", i + 1, (const char*)ap->ssid, ap->rssi,
                  ap->authmode == WIFI_AUTH_OPEN ? "terbuka" : "bersandi");
  }
  WiFi.scanDelete();
  if (!enabled) WiFi.mode(WIFI_OFF);
}

// ---------------------------------------------------------------- antarmuka modul
void wifiBegin() {
  load();
  if (enabled && !radioStart()) enabled = false;
}

void wifiPoll() {
  uint32_t now = millis();
  bool idle = (mode == MODE_IDLE);
  static uint32_t lastOta = 0, lastPoll = 0;
  if (otaStarted && idle && now - lastOta >= OTA_POLL_MS) {
    lastOta = now;
    ArduinoOTA.handle();  // saat upload, berhenti di sini sampai selesai (robot sudah berhenti di onStart)
  }
  if (scanning) pollScan();
  if (!enabled || now - lastPoll < POLL_MS) return;
  lastPoll = now;

  if (WiFi.status() == WL_CONNECTED) {
    connecting = false;
    if (!wasUp) {
      wasUp = true;
      char ip[16];
      wifiIpText(ip, sizeof(ip));
      Serial.printf("Wi-Fi: terhubung ke \"%s\", IP %s, sinyal %d dBm. OTA: %s.local\n", ssid, ip, (int)WiFi.RSSI(),
                    HOSTNAME);
      otaBegin();
    }
    return;
  }
  if (wasUp) {
    wasUp = false;
    connecting = false;
    retryAt = now - RETRY_MS;  // langsung coba lagi
    Serial.println(F("Wi-Fi: putus, menyambung ulang..."));
  }
  if (!idle || scanning) return;  // sambung ulang ditunda sampai robot diam / scan selesai
  if (connecting) {
    if (now - attemptAt > CONNECT_TIMEOUT_MS) {
      wifiDisconnect(false);
      connecting = false;
      retryAt = now;
      Serial.println(F("Wi-Fi: gagal tersambung (cek SSID/sandi, harus 2,4 GHz), coba lagi 10 s"));
    }
  } else if (now - retryAt >= RETRY_MS) {
    beginConnect();
  }
}

bool wifiSetEnabled(bool on) {
  if (on) {
    if (!radioStart()) return false;
    enabled = true;
  } else {
    radioStop();
    enabled = false;
    Serial.println(F("Wi-Fi: mati"));
  }
  save();
  return true;
}

bool wifiEnabled() { return enabled; }
bool wifiConnected() { return enabled && WiFi.status() == WL_CONNECTED; }
const char* wifiSsid() { return ssid; }
const char* wifiHostname() { return HOSTNAME; }
int wifiRssi() { return wifiConnected() ? WiFi.RSSI() : 0; }

const char* wifiStatusText() {
  if (!enabled) return "MATI";
  if (WiFi.status() == WL_CONNECTED) return "Terhubung";
  return connecting ? "Menyambung" : "Terputus";
}

void wifiIpText(char* buf, size_t n) {
  if (!wifiConnected()) {
    snprintf(buf, n, "-");
    return;
  }
  IPAddress ip = WiFi.localIP();
  snprintf(buf, n, "%u.%u.%u.%u", ip[0], ip[1], ip[2], ip[3]);
}

void wifiPrintStatus() {
  char ip[16];
  wifiIpText(ip, sizeof(ip));
  Serial.printf("Wi-Fi %s, SSID %s, sandi %s, IP %s", wifiStatusText(), ssid[0] ? ssid : "(belum diisi)",
                pass[0] ? "(tersimpan)" : "(kosong)", ip);
  if (wifiConnected()) Serial.printf(", sinyal %d dBm, OTA %s.local", (int)WiFi.RSSI(), HOSTNAME);
  Serial.println();
}

void wifiScan() {
  if (scanning) return;
  if (!enabled) {
    WiFi.mode(WIFI_STA);
  } else if (connecting) {
    wifiDisconnect(false);  // scan ditolak selama mencoba sambung; sambung lagi sesudah scan
    connecting = false;
    retryAt = millis();
  }
  if (WiFi.scanNetworks(true) == WIFI_SCAN_FAILED) {
    Serial.println(F("Wi-Fi: scan gagal dimulai"));
    if (!enabled) WiFi.mode(WIFI_OFF);
    return;
  }
  scanning = true;
  Serial.println(F("Wi-Fi: mencari jaringan..."));
}

// Ganti SSID / sandi: disimpan, lalu sambung ulang kalau Wi-Fi sedang nyala.
bool wifiSetSsid(const char* s) {
  size_t n = strlen(s);
  if (n == 0 || n >= sizeof(ssid)) {
    Serial.println(F("SSID harus 1-32 huruf"));
    return false;
  }
  strlcpy(ssid, s, sizeof(ssid));
  save();
  Serial.printf("Wi-Fi: SSID \"%s\" disimpan\n", ssid);
  if (enabled) radioStart();
  else Serial.println(F("Lanjut: wifi pass <sandi>, lalu wifi on"));
  return true;
}

bool wifiSetPass(const char* s) {
  size_t n = strlen(s);
  if (n != 0 && (n < 8 || n >= sizeof(pass))) {
    Serial.println(F("Sandi WPA harus 8-63 huruf (kosong = jaringan terbuka)"));
    return false;
  }
  strlcpy(pass, s, sizeof(pass));
  save();
  Serial.println(n ? F("Wi-Fi: sandi disimpan") : F("Wi-Fi: sandi dikosongkan (jaringan terbuka)"));
  if (enabled) radioStart();
  return true;
}

bool wifiSetOtaPass(const char* s) {
  size_t n = strlen(s);
  if (n < 8 || n >= sizeof(otaPass)) {
    Serial.println(F("Sandi OTA harus 8-32 huruf"));
    return false;
  }
  strlcpy(otaPass, s, sizeof(otaPass));
  save();
  Serial.println(F("Sandi OTA disimpan, berlaku sesudah robot dinyalakan ulang. Samakan --auth di platformio.ini"));
  return true;
}

void wifiForget() {
  radioStop();
  enabled = false;
  ssid[0] = pass[0] = '\0';
  save();
  Serial.println(F("Wi-Fi: SSID dan sandi dihapus, Wi-Fi mati"));
}
