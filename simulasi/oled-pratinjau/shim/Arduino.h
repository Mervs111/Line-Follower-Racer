// Arduino.h tiruan untuk pratinjau OLED (dikompilasi ke WebAssembly, bukan ke ESP32).
// Hanya yang dipakai Ui.cpp, Routes.cpp, LfRoute.cpp, dan U8g2.
#pragma once

#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ESP_ARDUINO_VERSION_MAJOR 2  // sama dengan env x1 (core 2.0.17): layar Info menulis "core 2"

#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT 0
#define PROGMEM
#define F(s) (s)

typedef uint8_t byte;
typedef bool boolean;

#define constrain(amt, low, high) ((amt) < (low) ? (low) : ((amt) > (high) ? (high) : (amt)))

template <class A, class B>
inline auto min(const A& a, const B& b) -> decltype(a < b ? a : b) {
  return (b < a) ? b : a;
}
template <class A, class B>
inline auto max(const A& a, const B& b) -> decltype(a < b ? a : b) {
  return (a < b) ? b : a;
}

uint32_t millis();
uint32_t micros();
inline void pinMode(uint8_t, uint8_t) {}
inline void digitalWrite(uint8_t, uint8_t) {}
inline void delay(uint32_t) {}
inline void yield() {}

struct SerialShim {
  void begin(unsigned long) {}
  template <class... T>
  int printf(const char*, T...) {
    return 0;
  }
  template <class T>
  size_t print(T) {
    return 0;
  }
  template <class T>
  size_t println(T) {
    return 0;
  }
  size_t println() { return 0; }
  size_t write(uint8_t) { return 1; }  // dipakai LogOut.h
  size_t write(const uint8_t*, size_t n) { return n; }
};
extern SerialShim Serial;

#include "Print.h"
