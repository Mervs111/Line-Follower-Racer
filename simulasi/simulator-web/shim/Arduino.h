// Arduino.h tiruan untuk simulator web: library LineFollower asli dikompilasi ke WebAssembly. Semua fungsi
// hardware (GPIO, ADC, LEDC, waktu) diarahkan ke hal.cpp, yang menghubungkannya ke dunia simulasi di JavaScript.
// Waktu = jam simulasi (bukan jam dinding): tiap pembacaan ADC, delayMicroseconds, dan yield() memajukannya.
#pragma once

#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ESP_ARDUINO_VERSION_MAJOR 2  // sama dengan env x1 (core 2.0.17): LEDC + PCNT API lama

#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define F(s) (s)
#define PROGMEM

typedef uint8_t byte;
typedef bool boolean;

#define constrain(amt, low, high) ((amt) < (low) ? (low) : ((amt) > (high) ? (high) : (amt)))

typedef enum { ADC_0db, ADC_2_5db, ADC_6db, ADC_11db } adc_attenuation_t;

// FreeRTOS: simulator berjalan satu utas, kunci tidak perlu
typedef int portMUX_TYPE;
#define portMUX_INITIALIZER_UNLOCKED 0
#define portENTER_CRITICAL(m) ((void)(m))
#define portEXIT_CRITICAL(m) ((void)(m))

uint32_t millis();
uint32_t micros();
void delayMicroseconds(uint32_t us);
void delay(uint32_t ms);
void yield();

void pinMode(uint8_t pin, uint8_t mode);
void digitalWrite(uint8_t pin, uint8_t value);
int digitalRead(uint8_t pin);
uint16_t analogRead(uint8_t pin);
uint32_t analogReadMilliVolts(uint8_t pin);
void analogReadResolution(uint8_t bits);
void analogSetPinAttenuation(uint8_t pin, adc_attenuation_t att);

uint32_t ledcSetup(uint8_t ch, uint32_t freq, uint8_t bits);
void ledcAttachPin(uint8_t pin, uint8_t ch);
void ledcWrite(uint8_t ch, uint32_t duty);
