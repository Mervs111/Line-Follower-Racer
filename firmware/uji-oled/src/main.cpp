// Uji OLED LFM X1: tes pertama layar OLED 0,96" I2C, dan 5 tombol board interface kalau sudah tersambung.
// Program terpisah dari firmware robot: tidak menyentuh motor, sensor, buzzer, atau NVS.
//
// Yang dicek:
//   1. Scan I2C di SDA 21 / SCL 22: alamat OLED (0x3C atau 0x3D) tercetak di serial.
//   2. Layar: bingkai di tepi layar (keempat sisi harus utuh), teks, 12 batang bergerak, fps.
//      Kalau tepi kanan ada titik acak / gambar bergeser 2 piksel, layarnya SH1106: ketik "sh".
//   3. Tombol (GPIO34, tangga resistor): nama tombol + tegangan tampil di layar dan serial.
//
// Perintah serial (ketik lalu Enter): scan, ssd, sh, kontras <0-255>, putar, help
#include <Arduino.h>
#include <U8g2lib.h>
#include <Wire.h>

#include "Pins.h"
#include "RobotConfig.h"

namespace {

U8G2_SSD1306_128X64_NONAME_F_HW_I2C oledSsd(U8G2_R0, U8X8_PIN_NONE, Pins::I2C_SCL, Pins::I2C_SDA);
U8G2_SH1106_128X64_NONAME_F_HW_I2C oledSh(U8G2_R0, U8X8_PIN_NONE, Pins::I2C_SCL, Pins::I2C_SDA);
U8G2* oled = nullptr;  // nullptr = OLED belum ketemu
bool useSh1106 = false;
bool flipped = false;
uint8_t oledAddr = 0;
uint32_t lastScanMs = 0;

uint32_t fpsWindowMs = 0;
uint16_t framesInWindow = 0;
uint16_t fps = 0;

constexpr uint8_t BTN_COUNT = 5;
constexpr uint8_t BTN_NONE = BTN_COUNT;
const char* const BTN_NAMES[] = {"ATAS", "BAWAH", "KEMBALI", "OK", "LANJUT", "-"};
uint8_t btnStable = BTN_NONE, btnRaw = BTN_NONE;
uint32_t btnRawSinceMs = 0, btnLastReadMs = 0, btnMv = 0;

char cmd[32];
uint8_t cmdLen = 0;
char text[24];

// ---------------------------------------------------------------- I2C + OLED
uint8_t scanI2c() {
  Serial.printf("Scan I2C (SDA %u, SCL %u): ", Pins::I2C_SDA, Pins::I2C_SCL);
  uint8_t found = 0, oledAt = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("0x%02X ", a);
      found++;
      if (a == 0x3C || a == 0x3D) oledAt = a;
    }
  }
  if (found == 0) Serial.print(F("tidak ada perangkat"));
  Serial.println();
  return oledAt;
}

void startOled() {
  oled = useSh1106 ? static_cast<U8G2*>(&oledSh) : static_cast<U8G2*>(&oledSsd);
  oled->setI2CAddress(oledAddr << 1);
  oled->setBusClock(400000);
  oled->begin();
  oled->setFlipMode(flipped ? 1 : 0);
  Serial.printf("OLED %s di 0x%02X dinyalakan\n", useSh1106 ? "SH1106" : "SSD1306", oledAddr);
}

void rescan() {
  oledAddr = scanI2c();
  if (oledAddr != 0) {
    startOled();
  } else {
    oled = nullptr;
    Serial.println(F("OLED tidak ketemu: cek VCC ke 3V3, GND, SDA ke GPIO21, SCL ke GPIO22 (scan ulang tiap 2 s)"));
  }
}

void drawScreen(uint32_t now) {
  oled->clearBuffer();
  oled->drawFrame(0, 0, 128, 64);  // keempat sisi harus terlihat utuh
  oled->setFont(u8g2_font_6x10_tf);
  oled->drawStr(4, 11, "LFM X1   uji OLED");
  snprintf(text, sizeof text, "%s 0x%02X %3ufps", useSh1106 ? "SH1106" : "SSD1306", oledAddr, fps);
  oled->drawStr(4, 22, text);
  snprintf(text, sizeof text, "%-7s %4lumV", BTN_NAMES[btnStable], (unsigned long)btnMv);
  oled->drawStr(4, 33, text);

  // 12 batang (seperti bar sensor di menu robot), gelombang segitiga berjalan
  for (uint8_t i = 0; i < 12; i++) {
    uint8_t t = (uint8_t)((now / 8 + i * 16) % 64);
    uint8_t tri = t < 32 ? t : (uint8_t)(63 - t);  // 0..31
    uint8_t h = (uint8_t)(1 + tri * 24 / 31);       // 1..25
    oled->drawBox(5 + i * 10, 61 - h, 8, h);
  }
}

// ---------------------------------------------------------------- tombol (sama dengan LineFollower::readButton)
uint8_t decodeButton(uint32_t mv) {
  if (mv < Config::BTN_EDGE_UP_MV) return 0;
  if (mv < Config::BTN_EDGE_DOWN_MV) return 1;
  if (mv < Config::BTN_EDGE_BACK_MV) return 2;
  if (mv < Config::BTN_EDGE_OK_MV) return 3;
  if (mv < Config::BTN_EDGE_NEXT_MV) return 4;
  return BTN_NONE;
}

void updateButtons(uint32_t now) {
  if (now - btnLastReadMs < 5) return;
  btnLastReadMs = now;
  btnMv = analogReadMilliVolts(Pins::BUTTONS);
  uint8_t b = decodeButton(btnMv);
  if (b != btnRaw) {
    btnRaw = b;
    btnRawSinceMs = now;
    return;
  }
  if (b != btnStable && now - btnRawSinceMs >= Config::BTN_DEBOUNCE_MS) {
    btnStable = b;
    Serial.printf("Tombol %s (%lu mV)\n", BTN_NAMES[b], (unsigned long)btnMv);
  }
}

// ---------------------------------------------------------------- serial
void printHelp() {
  Serial.println(F("Perintah: scan | ssd | sh (layar SH1106) | kontras <0-255> | putar (balik 180 derajat) | help"));
}

void handleCommand(const char* s) {
  if (strcmp(s, "scan") == 0) {
    rescan();
  } else if (strcmp(s, "ssd") == 0 || strcmp(s, "sh") == 0) {
    useSh1106 = (s[1] == 'h');
    if (oledAddr != 0) startOled();
  } else if (strncmp(s, "kontras", 7) == 0) {
    int v = constrain(atoi(s + 7), 0, 255);
    if (oled != nullptr) oled->setContrast((uint8_t)v);
    Serial.printf("Kontras %d\n", v);
  } else if (strcmp(s, "putar") == 0) {
    flipped = !flipped;
    if (oled != nullptr) oled->setFlipMode(flipped ? 1 : 0);
    Serial.println(flipped ? F("Layar diputar 180 derajat") : F("Layar normal"));
  } else if (s[0] != '\0') {
    printHelp();
  }
}

void readSerial() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r' || c == '\n') {
      cmd[cmdLen] = '\0';
      handleCommand(cmd);
      cmdLen = 0;
    } else if (cmdLen < sizeof cmd - 1) {
      cmd[cmdLen++] = c;
    }
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);
  Wire.begin(Pins::I2C_SDA, Pins::I2C_SCL);
  Wire.setTimeOut(20);  // kalau SDA/SCL terhubung singkat ke GND, scan tetap cepat selesai
  analogSetPinAttenuation(Pins::BUTTONS, ADC_11db);
  Serial.println();
  Serial.println(F("=== LFM X1: uji OLED ==="));
  printHelp();
  rescan();
  lastScanMs = millis();
}

void loop() {
  uint32_t now = millis();
  readSerial();
  updateButtons(now);

  if (oled == nullptr) {
    if (now - lastScanMs >= 2000) {
      lastScanMs = now;
      rescan();
    }
    return;
  }

  drawScreen(now);
  oled->sendBuffer();
  framesInWindow++;
  if (now - fpsWindowMs >= 1000) {
    fps = framesInWindow;
    framesInWindow = 0;
    fpsWindowMs = now;
  }
}
