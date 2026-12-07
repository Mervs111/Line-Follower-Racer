// Langkah 2: HP menampilkan data robot yang terus diperbarui (baterai, tombol, encoder, 12 sensor).
//
// Yang dipelajari:
//   - Dua alamat: "/" mengirim halaman (sekali), "/data" mengirim angka dalam format JSON (berkali-kali).
//   - JavaScript fetch() di halaman meminta "/data" tiap 200 ms lalu mengubah angka di layar tanpa memuat ulang.
//   - analogReadMilliVolts(): baca tegangan pin ADC dalam mV (sudah dikoreksi kalibrasi pabrik ESP32).
//   - Mux CD74HC4067: 4 pin pilih (S0..S3) menentukan sensor mana yang tersambung ke satu pin ADC.
//   - attachInterrupt(): menghitung pulsa encoder tanpa harus terus dicek di loop().
//
// Yang bisa dites dengan robot sekarang:
//   - Board interface terpasang: tekan tombol, nama tombol + mV muncul di HP.
//   - Motor + encoder dicolok: putar roda dengan tangan, angka encoder berubah.
//   - Baterai + saklar ON: tegangan muncul (hanya USB = "USB").
//   - PCB sensor belum ada: 12 bar sensor berisi angka acak, itu wajar.
// Pin sama dengan firmware/lib/LineFollower/src/Pins.h.

#include <WebServer.h>
#include <WiFi.h>

const char* WIFI_NAME = "LFM-X1";
const char* WIFI_PASSWORD = "lfmx1234";

// ---- pin (sama dengan Pins.h)
const uint8_t PIN_MUX_SIG = 36;
const uint8_t PIN_MUX_SEL[4] = {26, 25, 33, 32};  // S0, S1, S2, S3
const uint8_t MUX_FIRST_CHANNEL = 2;              // sensor S1 ada di kanal I2, S12 di I13
const uint8_t PIN_VBAT = 39;
const uint8_t PIN_BUTTONS = 34;
const uint8_t PIN_ENC_L_A = 13, PIN_ENC_L_B = 14;
const uint8_t PIN_ENC_R_A = 23, PIN_ENC_R_B = 19;
const uint8_t PIN_MOTOR_STBY = 16;

WebServer server(80);

// ---- encoder: dihitung di interrupt. volatile = nilainya bisa berubah sewaktu-waktu oleh interrupt.
volatile int32_t encLeft = 0, encRight = 0;

// ARDUINO_ISR_ATTR = tanda fungsi interrupt dari core ESP32 (kalau perlu, fungsi ditaruh di RAM supaya cepat).
// Fungsi interrupt harus singkat: tidak boleh Serial.print, delay, atau menunggu.
// Tiap kaki A naik: kalau kaki B sedang HIGH, roda berputar ke satu arah, kalau LOW ke arah sebaliknya.
void ARDUINO_ISR_ATTR onEncLeft() { encLeft += digitalRead(PIN_ENC_L_B) ? -1 : 1; }
void ARDUINO_ISR_ATTR onEncRight() { encRight += digitalRead(PIN_ENC_R_B) ? -1 : 1; }

// ---- baca sensor lewat mux
uint16_t readSensor(uint8_t n) {  // n = 0..11 untuk S1..S12
  uint8_t channel = MUX_FIRST_CHANNEL + n;
  for (uint8_t bit = 0; bit < 4; bit++) digitalWrite(PIN_MUX_SEL[bit], (channel >> bit) & 1);
  delayMicroseconds(4);  // tunggu mux stabil (beberapa mikrodetik saja)
  return analogRead(PIN_MUX_SIG);  // 0..4095
}

// ---- baterai: pembagi 100k / 12k, jadi tegangan baterai = tegangan pin x 112 / 12
uint32_t readBatteryMv() {
  uint32_t mv = analogReadMilliVolts(PIN_VBAT) * 112UL / 12UL;
  return mv < 4000 ? 0 : mv;  // di bawah 4 V dianggap tidak ada baterai (hanya USB)
}

// ---- tombol: tangga resistor, tiap tombol memberi tegangan berbeda di GPIO34 (batas dari RobotConfig.h)
const char* buttonName(uint32_t mv) {
  if (mv < 532) return "ATAS";
  if (mv < 1155) return "BAWAH";
  if (mv < 1740) return "KEMBALI";
  if (mv < 2252) return "OK";
  if (mv < 2912) return "LANJUT";
  return "-";
}

const char PAGE[] = R"rawliteral(<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LFM X1 data</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 0; padding: 16px; background: #101412; color: #e3eae5; }
  h1 { font-size: 20px; margin: 0 0 4px; color: #e3924d; }
  #status { font-size: 13px; color: #97a59d; margin: 0 0 12px; }
  .card { background: #182019; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
  .row { display: flex; justify-content: space-between; padding: 5px 0; }
  .num { font-family: ui-monospace, monospace; font-size: 18px; }
  #bars { display: flex; gap: 4px; align-items: flex-end; height: 140px; margin-top: 8px; }
  #bars div { flex: 1; background: #e3924d; border-radius: 2px 2px 0 0; min-height: 2px; }
  #labels { display: flex; gap: 4px; font: 11px ui-monospace, monospace; color: #97a59d; }
  #labels span { flex: 1; text-align: center; }
</style>
</head>
<body>
  <h1>LFM X1 data robot</h1>
  <p id="status">menghubungkan...</p>
  <div class="card">
    <div class="row"><span>Baterai</span><span class="num" id="bat">-</span></div>
    <div class="row"><span>Tombol</span><span class="num" id="btn">-</span></div>
    <div class="row"><span>Encoder kiri / kanan</span><span class="num" id="enc">-</span></div>
    <div class="row"><span>Menyala</span><span class="num" id="up">-</span></div>
  </div>
  <div class="card">
    <div>Sensor mentah S1 sampai S12 (0 sampai 4095, gelap = tinggi)</div>
    <div id="bars"></div>
    <div id="labels"></div>
  </div>
<script>
  const bars = document.getElementById("bars");
  const labels = document.getElementById("labels");
  for (let i = 1; i <= 12; i++) {
    bars.appendChild(document.createElement("div"));
    const s = document.createElement("span");
    s.textContent = i;
    labels.appendChild(s);
  }
  const show = (id, text) => { document.getElementById(id).textContent = text; };

  // Minta /data, tampilkan, tunggu 200 ms, ulangi. Kalau gagal (HP keluar dari Wi-Fi), coba lagi.
  async function update() {
    try {
      const response = await fetch("/data");
      const d = await response.json();
      show("bat", d.bat_mv ? (d.bat_mv / 1000).toFixed(2) + " V" : "USB");
      show("btn", d.btn + "  (" + d.btn_mv + " mV)");
      show("enc", d.enc_l + " / " + d.enc_r);
      show("up", d.up_s + " s");
      d.sensor.forEach((v, i) => { bars.children[i].style.height = (v / 4095 * 100) + "%"; });
      show("status", "tersambung");
    } catch (e) {
      show("status", "terputus, mencoba lagi...");
    }
    setTimeout(update, 200);
  }
  update();
</script>
</body>
</html>
)rawliteral";

void handleRoot() { server.send(200, "text/html", PAGE); }

// JSON = teks berformat {"nama": nilai, ...} yang mudah dibaca JavaScript.
void handleData() {
  static char json[400];
  uint32_t btnMv = analogReadMilliVolts(PIN_BUTTONS);
  int n = snprintf(json, sizeof(json),
                   "{\"bat_mv\":%lu,\"btn_mv\":%lu,\"btn\":\"%s\",\"enc_l\":%ld,\"enc_r\":%ld,\"up_s\":%lu,\"sensor\":[",
                   (unsigned long)readBatteryMv(), (unsigned long)btnMv, buttonName(btnMv), (long)encLeft,
                   (long)encRight, (unsigned long)(millis() / 1000));
  for (uint8_t i = 0; i < 12; i++) n += snprintf(json + n, sizeof(json) - n, "%s%u", i ? "," : "", readSensor(i));
  snprintf(json + n, sizeof(json) - n, "]}");
  server.send(200, "application/json", json);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_MOTOR_STBY, OUTPUT);
  digitalWrite(PIN_MOTOR_STBY, LOW);  // motor tetap mati di langkah ini

  for (uint8_t bit = 0; bit < 4; bit++) pinMode(PIN_MUX_SEL[bit], OUTPUT);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);  // rentang ADC sampai ±3,1 V

  pinMode(PIN_ENC_L_A, INPUT_PULLUP);
  pinMode(PIN_ENC_L_B, INPUT_PULLUP);
  pinMode(PIN_ENC_R_A, INPUT_PULLUP);
  pinMode(PIN_ENC_R_B, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_L_A), onEncLeft, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_R_A), onEncRight, RISING);

  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_NAME, WIFI_PASSWORD);
  server.on("/", handleRoot);
  server.on("/data", handleData);
  server.begin();

  Serial.printf("\nHotspot %s siap, buka http://%s\n", WIFI_NAME, WiFi.softAPIP().toString().c_str());
}

void loop() { server.handleClient(); }
