// Wire.h tiruan: OLED di pratinjau tidak lewat I2C, gambar diambil langsung dari buffer U8g2.
#pragma once

#include <stdint.h>

struct TwoWire {
  void begin(int, int) {}
  void setClock(uint32_t) {}
};
extern TwoWire Wire;
