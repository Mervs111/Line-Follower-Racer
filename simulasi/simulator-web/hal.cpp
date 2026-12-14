// hal.cpp — hardware tiruan untuk library LineFollower di simulator web. Pin, ADC, PWM LEDC, encoder PCNT, timer,
// dan NVS ditiru di sini; keadaan fisik (posisi robot, kecepatan roda, nilai sensor) dihitung JavaScript (dunia.js)
// lewat fungsi impor hw_*. Waktu = jam simulasi: ADC, delayMicroseconds, yield, millis/micros memajukannya. Saat
// program berjalan dan jam melewati batas bingkai animasi, sim_suspend() menjeda WebAssembly (Asyncify) supaya
// browser bisa menggambar; bingkai berikutnya melanjutkan tepat dari titik itu.
#include <Arduino.h>
#include <Preferences.h>
#include <driver/pcnt.h>
#include <esp_timer.h>

#include "Pins.h"
#include "RobotConfig.h"
#include "hal.h"

extern "C" {
SIM_IMPORT(hw_tick) void hw_tick(int modeL, int dutyL, int modeR, int dutyR);
SIM_IMPORT(hw_sensor) int hw_sensor(int index);  // index posisi 0..11 (kiri -> kanan), nilai ADC 0..4095
SIM_IMPORT(hw_enc) int hw_enc(int side);         // hitungan x4 roda (0 kiri, 1 kanan), + = roda maju
SIM_IMPORT(hw_vbat_mv) int hw_vbat_mv();
SIM_IMPORT(hw_buzzer) void hw_buzzer(int on);
SIM_IMPORT(sim_suspend) void sim_suspend();
}

bool halInRun = false;
double halFrameEndUs = 0;

namespace {
constexpr uint32_t TICK_US = 500;
uint64_t nowUs = 0;
uint64_t nextTickUs = TICK_US;
uint8_t pinLevel[40] = {};
uint32_t ledcDuty[8] = {};

struct Timer {
  esp_timer_cb_t cb;
  void* arg;
  uint64_t due, period;
  bool used, active;
};
Timer timers[8] = {};

void motorState(uint8_t in1, uint8_t in2, uint8_t ch, bool invert, int& mode, int& duty) {
  mode = 0;
  duty = 0;
  if (!pinLevel[Pins::MOTOR_STBY]) return;  // STBY LOW: roda lepas
  bool a = pinLevel[in1], b = pinLevel[in2];
  if (a && b) {
    mode = 2;  // short brake
    return;
  }
  if (!a && !b) return;  // lepas
  int d = (int)ledcDuty[ch];
  if (b) d = -d;
  mode = 1;
  duty = invert ? -d : d;  // motor terpasang terbalik: arah fisik roda dibalik
}

void fireTimers() {
  for (Timer& t : timers) {
    if (!t.used || !t.active || t.due > nowUs) continue;
    if (t.period) {
      while (t.due <= nowUs) t.due += t.period;
    } else {
      t.active = false;
    }
    t.cb(t.arg);
  }
}

void advance(uint32_t us) {
  nowUs += us;
  while (nowUs >= nextTickUs) {
    int mL, dL, mR, dR;
    motorState(Pins::MOTOR_AIN1, Pins::MOTOR_AIN2, 0, Config::MOTOR_L_INVERT, mL, dL);
    motorState(Pins::MOTOR_BIN1, Pins::MOTOR_BIN2, 1, Config::MOTOR_R_INVERT, mR, dR);
    simOnTick(mL, dL, mR, dR);
    hw_tick(mL, dL, mR, dR);
    nextTickUs += TICK_US;
  }
  fireTimers();
  if (halInRun && (double)nowUs >= halFrameEndUs) sim_suspend();
}

uint16_t muxChannel() {
  return (uint16_t)(pinLevel[Pins::MUX_S0] | pinLevel[Pins::MUX_S1] << 1 | pinLevel[Pins::MUX_S2] << 2 |
                    pinLevel[Pins::MUX_S3] << 3);
}

int sensorAdc() {
  int s = (int)muxChannel() - Pins::MUX_FIRST_CHANNEL;
  if (s < 0 || s >= Config::SENSOR_COUNT) return 0;  // I0, I1, I14, I15 tidak tersambung
  // kabel fisik: kanal I(2+s) ke sensor posisi s; kalau PCB terbalik (SENSOR_REVERSED) ke posisi 11 - s
  int pos = Config::SENSOR_REVERSED ? Config::SENSOR_COUNT - 1 - s : s;
  return hw_sensor(pos);
}

int32_t pcntOffset[2] = {};
int32_t pcntRaw(int unit) {
  int32_t fwd = hw_enc(unit);
  bool inv = unit == 0 ? Config::ENC_L_INVERT : Config::ENC_R_INVERT;
  return inv ? -fwd : fwd;  // encoder terpasang cermin: hitungan fisik berlawanan
}
}  // namespace

uint64_t halTimeUs() { return nowUs; }

// ---------------------------------------------------------------- Arduino
uint32_t micros() {
  advance(1);
  return (uint32_t)nowUs;
}
uint32_t millis() {
  advance(1);
  return (uint32_t)(nowUs / 1000);
}
void delayMicroseconds(uint32_t us) { advance(us); }
void delay(uint32_t ms) { advance(ms * 1000); }
void yield() { advance(20); }

void pinMode(uint8_t, uint8_t) {}
void digitalWrite(uint8_t pin, uint8_t value) {
  if (pin >= 40) return;
  pinLevel[pin] = value ? 1 : 0;
  if (pin == Pins::BUZZER) hw_buzzer(value ? 1 : 0);
}
int digitalRead(uint8_t pin) { return pin < 40 ? pinLevel[pin] : 0; }

uint32_t analogReadMilliVolts(uint8_t pin) {
  advance(10);
  if (pin == Pins::MUX_SIG) return (uint32_t)sensorAdc() * 3300u / 4095u;
  if (pin == Pins::VBAT_SENSE) return (uint32_t)((float)hw_vbat_mv() / Config::VBAT_DIVIDER);
  if (pin == Pins::BUTTONS) return 3120;  // pull-up 10k, tidak ada tombol ditekan (board interface dilepas)
  return 0;
}
uint16_t analogRead(uint8_t pin) {
  if (pin == Pins::MUX_SIG) {
    advance(10);
    return (uint16_t)sensorAdc();
  }
  uint32_t mv = analogReadMilliVolts(pin);
  return (uint16_t)(mv >= 3100 ? 4095 : mv * 4095u / 3100u);
}
void analogReadResolution(uint8_t) {}
void analogSetPinAttenuation(uint8_t, adc_attenuation_t) {}

uint32_t ledcSetup(uint8_t, uint32_t freq, uint8_t) { return freq; }
void ledcAttachPin(uint8_t, uint8_t) {}
void ledcWrite(uint8_t ch, uint32_t duty) {
  if (ch < 8) ledcDuty[ch] = duty;
}

// ---------------------------------------------------------------- esp_timer
esp_err_t esp_timer_create(const esp_timer_create_args_t* args, esp_timer_handle_t* out) {
  for (Timer& t : timers) {
    if (t.used) continue;
    t = {args->callback, args->arg, 0, 0, true, false};
    *out = reinterpret_cast<esp_timer_handle_t>(&t);
    return ESP_OK;
  }
  return ESP_FAIL;
}
esp_err_t esp_timer_start_once(esp_timer_handle_t h, uint64_t us) {
  Timer* t = reinterpret_cast<Timer*>(h);
  t->due = nowUs + us;
  t->period = 0;
  t->active = true;
  return ESP_OK;
}
esp_err_t esp_timer_start_periodic(esp_timer_handle_t h, uint64_t us) {
  Timer* t = reinterpret_cast<Timer*>(h);
  t->due = nowUs + us;
  t->period = us;
  t->active = true;
  return ESP_OK;
}
esp_err_t esp_timer_stop(esp_timer_handle_t h) {
  reinterpret_cast<Timer*>(h)->active = false;
  return ESP_OK;
}
int64_t esp_timer_get_time() { return (int64_t)nowUs; }

// ---------------------------------------------------------------- PCNT (API lama)
esp_err_t pcnt_unit_config(const pcnt_config_t*) { return ESP_OK; }
esp_err_t pcnt_set_filter_value(pcnt_unit_t, uint16_t) { return ESP_OK; }
esp_err_t pcnt_filter_enable(pcnt_unit_t) { return ESP_OK; }
esp_err_t pcnt_counter_pause(pcnt_unit_t) { return ESP_OK; }
esp_err_t pcnt_counter_resume(pcnt_unit_t) { return ESP_OK; }
esp_err_t pcnt_counter_clear(pcnt_unit_t u) {
  pcntOffset[u] = pcntRaw(u);
  return ESP_OK;
}
esp_err_t pcnt_get_counter_value(pcnt_unit_t u, int16_t* v) {
  *v = (int16_t)((pcntRaw(u) - pcntOffset[u]) % 30000);  // penghitung 16 bit kembali ke 0 di batas +-30000
  return ESP_OK;
}

// ---------------------------------------------------------------- Preferences (NVS)
namespace {
struct NvsEntry {
  char ns[16], key[16];
  uint8_t data[64];
  uint16_t len;
  bool used;
};
NvsEntry nvs[16] = {};
NvsEntry* nvsFind(const char* ns, const char* key) {
  for (NvsEntry& e : nvs)
    if (e.used && !strcmp(e.ns, ns) && !strcmp(e.key, key)) return &e;
  return nullptr;
}
}  // namespace

bool Preferences::begin(const char* ns, bool readOnly) {
  strncpy(ns_, ns, sizeof(ns_) - 1);
  ro_ = readOnly;
  if (readOnly) {  // seperti NVS asli: namespace yang belum pernah ditulis tidak bisa dibuka baca-saja
    bool any = false;
    for (NvsEntry& e : nvs) any |= e.used && !strcmp(e.ns, ns_);
    if (!any) return false;
  }
  open_ = true;
  return true;
}
size_t Preferences::putBytes(const char* key, const void* value, size_t len) {
  if (!open_ || ro_ || len > sizeof(NvsEntry::data)) return 0;
  NvsEntry* e = nvsFind(ns_, key);
  if (!e) {
    for (NvsEntry& f : nvs)
      if (!f.used) {
        e = &f;
        break;
      }
    if (!e) return 0;
    *e = {};
    strncpy(e->ns, ns_, sizeof(e->ns) - 1);
    strncpy(e->key, key, sizeof(e->key) - 1);
    e->used = true;
  }
  memcpy(e->data, value, len);
  e->len = (uint16_t)len;
  return len;
}
size_t Preferences::getBytes(const char* key, void* buf, size_t maxLen) {
  NvsEntry* e = open_ ? nvsFind(ns_, key) : nullptr;
  if (!e || e->len > maxLen) return 0;
  memcpy(buf, e->data, e->len);
  return e->len;
}
size_t Preferences::getBytesLength(const char* key) {
  NvsEntry* e = open_ ? nvsFind(ns_, key) : nullptr;
  return e ? e->len : 0;
}
