// Langkah 3: HP atau laptop mengirim perintah ke robot (tes motor dan buzzer), robot mengirim balik baterai +
// encoder. Laptop: sambung ke Wi-Fi LFM-X1, buka 192.168.4.1, kendalikan dengan keyboard (panah / WASD ditahan).
//
// Yang dipelajari:
//   - Parameter di alamat: /motor?l=120&r=-120 lalu dibaca dengan server.arg("l").
//   - PWM motor dengan LEDC 20 kHz 8 bit. API LEDC berbeda di core ESP32 2.x dan 3.x, jadi dibungkus #if
//     (aturan firmware robot: harus jalan di kedua versi).
//   - Pengaman "deadman": selama tombol di HP ditahan, halaman mengirim /motor tiap 150 ms. Kalau ESP32 tidak
//     menerima perintah selama 400 ms (tombol dilepas, HP keluar dari Wi-Fi, layar HP mati), motor berhenti
//     sendiri.
//   - Pewaktu tanpa delay(): simpan waktu berhenti (millis() + lama), cek di loop().
//
// PENTING
//   - Angkat robot dulu (roda tidak menyentuh lantai) untuk tes pertama.
//   - Motor hanya berputar kalau baterai terpasang dan saklar ON (TB6612 VM dari baterai). USB saja cukup untuk
//     ESP32, tidak cukup untuk motor.
//   - Menurut guidebook IARC, robot harus autonomous saat lomba: kendali lewat HP hanya untuk tes dan latihan.
//
// Cek arah (sama dengan docs/firmware-uji.md bagian 2 dan 5):
//   - MAJU: kedua roda harus berputar maju. Kalau ada yang mundur, ubah INVERT_LEFT / INVERT_RIGHT di bawah
//     (dan nanti MOTOR_L_INVERT / MOTOR_R_INVERT di RobotConfig.h).
//   - Saat MAJU kedua angka encoder harus naik. Kalau turun, catat; di firmware itu ENC_L_INVERT / ENC_R_INVERT.

#include <WebServer.h>
#include <WiFi.h>

const char* WIFI_NAME = "LFM-X1";
const char* WIFI_PASSWORD = "lfmx1234";

// ---- pin (sama dengan Pins.h). Kanal A TB6612 = motor kiri (J2), kanal B = motor kanan (J3).
const uint8_t PIN_PWMA = 15, PIN_AIN1 = 4, PIN_AIN2 = 2;
const uint8_t PIN_PWMB = 18, PIN_BIN1 = 17, PIN_BIN2 = 5;
const uint8_t PIN_STBY = 16;
const uint8_t PIN_BUZZER = 12;
const uint8_t PIN_VBAT = 39;
const uint8_t PIN_ENC_L_A = 13, PIN_ENC_L_B = 14;
const uint8_t PIN_ENC_R_A = 23, PIN_ENC_R_B = 19;

const bool INVERT_LEFT = false;   // sama dengan MOTOR_L_INVERT
const bool INVERT_RIGHT = false;  // sama dengan MOTOR_R_INVERT
const uint32_t PWM_FREQ = 20000;  // 20 kHz: di atas batas dengar, motor tidak berdenging
const uint8_t PWM_BITS = 8;       // duty 0..255
const uint32_t DEADMAN_MS = 400;

WebServer server(80);
volatile int32_t encLeft = 0, encRight = 0;
uint32_t motorStopAt = 0;  // 0 = motor diam
uint32_t buzzerOffAt = 0;  // 0 = buzzer diam

void ARDUINO_ISR_ATTR onEncLeft() { encLeft += digitalRead(PIN_ENC_L_B) ? -1 : 1; }
void ARDUINO_ISR_ATTR onEncRight() { encRight += digitalRead(PIN_ENC_R_B) ? -1 : 1; }

// ---- PWM: core 3.x memakai nomor pin, core 2.x memakai nomor kanal LEDC
void pwmSetup(uint8_t pin, uint8_t channel) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)channel;
  ledcAttach(pin, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(channel, PWM_FREQ, PWM_BITS);
  ledcAttachPin(pin, channel);
#endif
}

void pwmWrite(uint8_t pin, uint8_t channel, uint32_t duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)channel;
  ledcWrite(pin, duty);
#else
  (void)pin;
  ledcWrite(channel, duty);
#endif
}

// Satu kanal TB6612: + = maju, - = mundur, 0 = rem (IN1 dan IN2 HIGH)
void driveChannel(uint8_t in1, uint8_t in2, uint8_t pwmPin, uint8_t channel, int speed) {
  digitalWrite(in1, speed >= 0 ? HIGH : LOW);
  digitalWrite(in2, speed <= 0 ? HIGH : LOW);
  pwmWrite(pwmPin, channel, (uint32_t)abs(speed));
}

void motor(int left, int right) {
  if (INVERT_LEFT) left = -left;
  if (INVERT_RIGHT) right = -right;
  left = constrain(left, -255, 255);
  right = constrain(right, -255, 255);
  driveChannel(PIN_AIN1, PIN_AIN2, PIN_PWMA, 0, left);
  driveChannel(PIN_BIN1, PIN_BIN2, PIN_PWMB, 1, right);
  digitalWrite(PIN_STBY, HIGH);  // bangunkan driver
}

void motorStop() {
  motor(0, 0);  // rem
  motorStopAt = 0;
}

uint32_t readBatteryMv() {
  uint32_t mv = analogReadMilliVolts(PIN_VBAT) * 110UL / 10UL;  // pembagi 100k / 10k
  return mv < 4000 ? 0 : mv;
}

const char PAGE[] = R"rawliteral(<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LFM X1 kendali</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 0; padding: 16px; background: #101412; color: #e3eae5;
         -webkit-user-select: none; user-select: none; }
  h1 { font-size: 20px; margin: 0 0 4px; color: #e3924d; }
  .warn { font-size: 13px; color: #f2c08f; margin: 0 0 4px; }
  .keys { font-size: 13px; color: #9fb0a6; margin: 0 0 12px; }
  .card { background: #182019; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
  .row { display: flex; justify-content: space-between; padding: 4px 0; }
  .num { font-family: ui-monospace, monospace; font-size: 17px; }
  .pad { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; max-width: 320px; margin: 0 auto; }
  button { font: 600 16px system-ui, sans-serif; padding: 18px 8px; border: 0; border-radius: 8px;
           background: #2a3430; color: #e3eae5; touch-action: none; }
  button:active, button.on { background: #e3924d; color: #101412; }
  .stop { grid-column: 1 / 4; background: #8a2b22; }
  input[type=range] { width: 100%; accent-color: #e3924d; }
</style>
</head>
<body>
  <h1>LFM X1 kendali</h1>
  <p class="warn">Angkat robot dulu. Tahan tombol arah, lepas = berhenti.</p>
  <p class="keys">Laptop: tahan panah / WASD, spasi = stop, B = bunyi, - / + = kecepatan.</p>
  <div class="card">
    <div class="row"><span>Baterai</span><span class="num" id="bat">-</span></div>
    <div class="row"><span>Encoder kiri / kanan</span><span class="num" id="enc">-</span></div>
    <div class="row"><span>Motor</span><span class="num" id="mot">-</span></div>
  </div>
  <div class="card">
    <div class="row"><span>Kecepatan (PWM)</span><span class="num" id="spdv">100</span></div>
    <input type="range" id="spd" min="40" max="255" value="100">
  </div>
  <div class="pad">
    <span></span><button data-l="1" data-r="1">MAJU</button><span></span>
    <button data-l="-1" data-r="1">KIRI</button>
    <button id="beep">BUNYI</button>
    <button data-l="1" data-r="-1">KANAN</button>
    <span></span><button data-l="-1" data-r="-1">MUNDUR</button><span></span>
    <button class="stop" id="stop">STOP</button>
  </div>
<script>
  const spd = document.getElementById("spd");
  spd.oninput = () => { document.getElementById("spdv").textContent = spd.value; };
  let timer = null;

  function start(l, r) {
    stopSending();
    const send = () => fetch("/motor?l=" + l * spd.value + "&r=" + r * spd.value).catch(() => {});
    send();
    timer = setInterval(send, 150);  // terus kirim selama ditahan (pengaman deadman di ESP32)
  }
  function stopSending() { if (timer) { clearInterval(timer); timer = null; } }
  function stop() { stopSending(); fetch("/stop").catch(() => {}); }

  for (const b of document.querySelectorAll("button[data-l]")) {
    b.addEventListener("pointerdown", (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); start(+b.dataset.l, +b.dataset.r); });
    b.addEventListener("pointerup", stop);
    b.addEventListener("pointercancel", stop);
  }
  document.getElementById("stop").onclick = stop;
  const beep = () => fetch("/beep?ms=300").catch(() => {});
  document.getElementById("beep").onclick = beep;
  document.addEventListener("visibilitychange", () => { if (document.hidden) stop(); });

  // Keyboard laptop: tahan tombol arah = jalan, lepas = berhenti (pengaman deadman sama dengan tombol layar).
  // Tombol yang ditahan mengirim keydown berulang (e.repeat): diabaikan, karena start() sudah mengirim tiap 150 ms.
  const KEYS = { ArrowUp: [1, 1], w: [1, 1], ArrowDown: [-1, -1], s: [-1, -1],
                 ArrowLeft: [-1, 1], a: [-1, 1], ArrowRight: [1, -1], d: [1, -1] };
  let held = null;
  const keyName = (e) => (e.key.length === 1 ? e.key.toLowerCase() : e.key);
  function mark(dir) {
    for (const b of document.querySelectorAll("button[data-l]"))
      b.classList.toggle("on", !!dir && +b.dataset.l === dir[0] && +b.dataset.r === dir[1]);
  }
  function release() { held = null; mark(null); stop(); }
  function setSpeed(v) { spd.value = Math.min(255, Math.max(40, v)); spd.oninput(); }
  document.addEventListener("keydown", (e) => {
    const k = keyName(e);
    if (k === " ") { e.preventDefault(); release(); return; }
    if (k === "b") { if (!e.repeat) beep(); return; }
    if (k === "-") { setSpeed(+spd.value - 10); return; }
    if (k === "+" || k === "=") { setSpeed(+spd.value + 10); return; }
    const dir = KEYS[k];
    if (!dir) return;
    e.preventDefault();  // panah tidak menggeser slider / halaman
    if (e.repeat || held === k) return;
    held = k;
    mark(dir);
    start(dir[0], dir[1]);
  });
  document.addEventListener("keyup", (e) => { if (keyName(e) === held) release(); });
  window.addEventListener("blur", release);  // pindah jendela saat menahan tombol = berhenti

  async function update() {
    try {
      const d = await (await fetch("/data")).json();
      document.getElementById("bat").textContent = d.bat_mv ? (d.bat_mv / 1000).toFixed(2) + " V" : "USB (motor tidak bisa jalan)";
      document.getElementById("enc").textContent = d.enc_l + " / " + d.enc_r;
      document.getElementById("mot").textContent = d.run ? "jalan" : "diam";
    } catch (e) {}
    setTimeout(update, 250);
  }
  update();
</script>
</body>
</html>
)rawliteral";

void handleRoot() { server.send(200, "text/html", PAGE); }

// /motor?l=..&r=..  : jalankan motor, berhenti sendiri kalau perintah berikutnya tidak datang dalam DEADMAN_MS
void handleMotor() {
  int left = server.arg("l").toInt();
  int right = server.arg("r").toInt();
  motor(left, right);
  motorStopAt = millis() + DEADMAN_MS;
  server.send(200, "text/plain", "ok");
}

void handleStop() {
  motorStop();
  server.send(200, "text/plain", "ok");
}

// /beep?ms=300 : buzzer bunyi sekian ms (maks 2 s)
void handleBeep() {
  uint32_t ms = constrain(server.arg("ms").toInt(), 10, 2000);
  digitalWrite(PIN_BUZZER, HIGH);
  buzzerOffAt = millis() + ms;
  server.send(200, "text/plain", "ok");
}

void handleData() {
  static char json[160];
  snprintf(json, sizeof(json), "{\"bat_mv\":%lu,\"enc_l\":%ld,\"enc_r\":%ld,\"run\":%d}",
           (unsigned long)readBatteryMv(), (long)encLeft, (long)encRight, motorStopAt != 0);
  server.send(200, "application/json", json);
}

void setup() {
  Serial.begin(115200);

  // Driver motor: tidur dulu, arah LOW, PWM 0
  pinMode(PIN_STBY, OUTPUT);
  digitalWrite(PIN_STBY, LOW);
  const uint8_t dirPins[] = {PIN_AIN1, PIN_AIN2, PIN_BIN1, PIN_BIN2};
  for (uint8_t p : dirPins) {
    pinMode(p, OUTPUT);
    digitalWrite(p, LOW);
  }
  pwmSetup(PIN_PWMA, 0);
  pwmSetup(PIN_PWMB, 1);
  pwmWrite(PIN_PWMA, 0, 0);
  pwmWrite(PIN_PWMB, 1, 0);

  pinMode(PIN_BUZZER, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);
  analogSetAttenuation(ADC_11db);

  pinMode(PIN_ENC_L_A, INPUT_PULLUP);
  pinMode(PIN_ENC_L_B, INPUT_PULLUP);
  pinMode(PIN_ENC_R_A, INPUT_PULLUP);
  pinMode(PIN_ENC_R_B, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_L_A), onEncLeft, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_R_A), onEncRight, RISING);

  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_NAME, WIFI_PASSWORD);
  server.on("/", handleRoot);
  server.on("/motor", handleMotor);
  server.on("/stop", handleStop);
  server.on("/beep", handleBeep);
  server.on("/data", handleData);
  server.begin();

  Serial.printf("\nHotspot %s siap, buka http://%s\n", WIFI_NAME, WiFi.softAPIP().toString().c_str());
}

void loop() {
  server.handleClient();

  // Pewaktu tanpa delay(): bandingkan dengan selisih supaya tetap benar saat millis() kembali ke 0 (49 hari)
  uint32_t now = millis();
  if (motorStopAt && (int32_t)(now - motorStopAt) >= 0) motorStop();
  if (buzzerOffAt && (int32_t)(now - buzzerOffAt) >= 0) {
    digitalWrite(PIN_BUZZER, LOW);
    buzzerOffAt = 0;
  }
}
