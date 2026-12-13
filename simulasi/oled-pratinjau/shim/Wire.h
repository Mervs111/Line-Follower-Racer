// Wire.h tiruan: OLED di pratinjau tidak lewat I2C, gambar diambil langsung dari buffer U8g2.
#pragma once

#include <stdint.h>

struct TwoWire {
  void begin(int, int) {}
  void setClock(uint32_t) {}
  void beginTransmission(uint8_t) {}
  uint8_t endTransmission() { return 0; }  // 0 = OLED menjawab (terpasang)
};
extern TwoWire Wire;
