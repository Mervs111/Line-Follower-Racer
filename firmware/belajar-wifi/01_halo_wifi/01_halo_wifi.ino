// Langkah 1: ESP32 jadi hotspot Wi-Fi dan mengirim halaman web pertama.
//
// Yang dipelajari:
//   - WiFi.softAP()        ESP32 membuat jaringan Wi-Fi sendiri (mode AP), tidak perlu router.
//   - WebServer            ESP32 menjawab browser yang membuka http://192.168.4.1
//   - server.on(alamat, f) alamat mana dijawab fungsi mana ("/" = halaman utama).
//   - server.handleClient() wajib dipanggil terus di loop(). Jangan ada delay() panjang di loop,
//                          nanti browser menunggu lama.
//
// Cara mencoba:
//   1. Arduino IDE: Tools > Board > esp32 > ESP32 Dev Module, Tools > Port > COM6. Klik Upload.
//   2. Buka Serial Monitor, 115200 baud. Tekan tombol EN di ESP32 kalau belum ada tulisan.
//   3. Di HP: Wi-Fi > LFM-X1, kata sandi lfmx1234. Buka browser, ketik 192.168.4.1
//   4. Muat ulang halaman: angka detik dan jumlah kunjungan bertambah.

#include <WebServer.h>
#include <WiFi.h>

const char* WIFI_NAME = "LFM-X1";
const char* WIFI_PASSWORD = "lfmx1234";  // minimal 8 huruf, kalau kurang hotspot gagal dibuat

WebServer server(80);  // 80 = port HTTP biasa, jadi di browser tidak perlu menulis :80
uint32_t visits = 0;

// Halaman HTML disimpan sebagai teks biasa. R"rawliteral( ... )rawliteral" = teks mentah: tanda " dan baris baru
// boleh ditulis apa adanya. %lu adalah tempat angka yang diisi snprintf() di bawah, jadi di halaman ini tanda
// persen lain tidak boleh dipakai (kalau perlu tulis %%).
const char PAGE[] = R"rawliteral(<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LFM X1</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 0; padding: 24px; background: #101412; color: #e3eae5; }
  h1 { color: #e3924d; }
  b { font-size: 28px; }
</style>
</head>
<body>
  <h1>Halo dari LFM X1!</h1>
  <p>Halaman ini dikirim oleh ESP32 di robot.</p>
  <p>ESP32 sudah menyala <b>%lu</b> detik.</p>
  <p>Halaman ini sudah dibuka <b>%lu</b> kali.</p>
</body>
</html>
)rawliteral";

// Dipanggil server setiap browser membuka "/"
void handleRoot() {
  visits++;
  static char html[1200];  // static: tidak dibuat ulang di stack tiap kali
  snprintf(html, sizeof(html), PAGE, (unsigned long)(millis() / 1000), (unsigned long)visits);
  server.send(200, "text/html", html);  // 200 = "OK"
}

// Dipanggil kalau alamatnya tidak dikenal, mis. 192.168.4.1/abc
void handleNotFound() { server.send(404, "text/plain", "Halaman tidak ada"); }

void setup() {
  Serial.begin(115200);

  // Matikan motor dulu: STBY TB6612 (GPIO2) LOW = driver tidur. Sama seperti firmware robot.
  pinMode(2, OUTPUT);
  digitalWrite(2, LOW);

  WiFi.mode(WIFI_AP);
  if (!WiFi.softAP(WIFI_NAME, WIFI_PASSWORD)) {
    Serial.println("Hotspot GAGAL dibuat (kata sandi minimal 8 huruf?)");
    return;
  }

  server.on("/", handleRoot);
  server.onNotFound(handleNotFound);
  server.begin();

  Serial.println();
  Serial.printf("Hotspot siap: %s / %s\n", WIFI_NAME, WIFI_PASSWORD);
  Serial.print("Buka di browser HP: http://");
  Serial.println(WiFi.softAPIP());  // biasanya 192.168.4.1
}

void loop() {
  server.handleClient();  // periksa apakah ada browser yang meminta halaman, lalu jawab
}
