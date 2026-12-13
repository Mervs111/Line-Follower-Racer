// LogOut.h — keluaran teks program: ke Serial DAN ke buffer cincin 4 KB yang dibaca konsol halaman web (WebUi.cpp).
// Pakai Out.print / Out.println / Out.printf di tempat Serial.print*, supaya yang dicetak juga muncul di laptop
// lewat Wi-Fi. Tanpa alokasi dinamis: buffer tetap, yang lama tertimpa.
#pragma once

#include <Arduino.h>

class LogOut : public Print {
 public:
  static constexpr uint32_t SIZE = 4096;  // pangkat 2

  size_t write(uint8_t c) override {
    Serial.write(c);
    ring_[total_++ & (SIZE - 1)] = (char)c;
    return 1;
  }

  size_t write(const uint8_t* buf, size_t n) override {
    Serial.write(buf, n);
    for (size_t i = 0; i < n; i++) ring_[total_++ & (SIZE - 1)] = (char)buf[i];
    return n;
  }

  // Jumlah huruf yang pernah ditulis (posisi akhir log).
  uint32_t total() const { return total_; }

  // Huruf ke-pos (pos < total, belum tertimpa: pos >= oldest()).
  char at(uint32_t pos) const { return ring_[pos & (SIZE - 1)]; }
  uint32_t oldest() const { return total_ > SIZE ? total_ - SIZE : 0; }

 private:
  char ring_[SIZE];
  uint32_t total_ = 0;
};

extern LogOut Out;
