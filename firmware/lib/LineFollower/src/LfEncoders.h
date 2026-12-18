// LfEncoders.h — pembacaan encoder kuadratur kedua motor lewat PCNT (penghitung pulsa hardware ESP32).
// Bagian dalam library LineFollower; dari program pakai LineFollower::encoderLeft()/encoderRight().
#pragma once

#include <stdint.h>

namespace LfEncoders {

// Siapkan 2 unit PCNT (x4: kedua tepi A dan B) + timer 200 Hz yang mengumpulkan hitungan ke 32 bit.
bool begin();
// Hitungan sejak begin()/reset(), sudah memperhitungkan arah di RobotConfig.h (+ = maju).
void read(int32_t& left, int32_t& right);
void reset();
// Balik arah hitungan tiap encoder (bawaan Config::ENC_L_INVERT / ENC_R_INVERT).
void setInvert(bool left, bool right);
// Level pin sekarang: bit 0 = A, bit 1 = B (wheel 0 = kiri, 1 = kanan), untuk uji kabel encoder. Hanya membaca, jadi
// pengaturan PCNT tidak berubah.
uint8_t pinLevels(uint8_t wheel);

}  // namespace LfEncoders
