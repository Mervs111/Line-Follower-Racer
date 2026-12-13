// SerialCommand.h — pembaca perintah baris dari Serial tanpa String dan tanpa alokasi dinamis.
// Satu baris (diakhiri Enter) dipecah per spasi menjadi argv[0..argc-1].
#pragma once

#include <Arduino.h>

class SerialCommand {
 public:
  static constexpr uint8_t MAX_LINE = 100;  // muat "wifi pass " + kata sandi WPA 63 huruf
  static constexpr uint8_t MAX_ARGS = 8;

  // Baca karakter yang tersedia. Return true kalau satu baris lengkap siap; argc/argv menunjuk ke buffer internal
  // yang berlaku sampai poll() berikutnya.
  bool poll(Stream& s, int& argc, char**& argv) {
    while (s.available() > 0) {
      char c = (char)s.read();
      if (c == '\r' || c == '\n') {
        if (len_ == 0) continue;  // baris kosong / pasangan \r\n
        line_[len_] = '\0';
        end_ = len_;
        len_ = 0;
        argc = argc_ = split();
        argv = args_;
        return argc > 0;
      }
      if (len_ < MAX_LINE - 1) line_[len_++] = c;
    }
    return false;
  }

  // Pecah satu baris teks dari sumber lain (mis. halaman web) seperti baris serial. Teks disalin ke buffer
  // internal (dipotong di MAX_LINE - 1). Return true kalau ada kata.
  bool parse(const char* s, int& argc, char**& argv) {
    strlcpy(line_, s, sizeof(line_));
    end_ = (uint8_t)strlen(line_);
    argc = argc_ = split();
    argv = args_;
    return argc > 0;
  }

  // Sisa baris mulai kata ke-k apa adanya (spasi di tengah ikut, spasi di ujung dibuang), untuk SSID / kata sandi
  // yang boleh berspasi. Mengubah buffer: argv[k] dan sesudahnya jangan dipakai lagi sesudah memanggil ini.
  const char* rest(int k) {
    if (k >= argc_) return "";
    char* start = args_[k];
    char* end = line_ + end_;
    for (char* p = start; p < end; p++)
      if (*p == '\0') *p = ' ';  // strtok_r mengganti satu pemisah sesudah tiap kata dengan '\0'
    while (end > start && (end[-1] == ' ' || end[-1] == '\t')) *--end = '\0';
    return start;
  }

 private:
  int split() {
    int n = 0;
    char* save = nullptr;
    for (char* tok = strtok_r(line_, " \t", &save); tok && n < MAX_ARGS; tok = strtok_r(nullptr, " \t", &save)) {
      args_[n++] = tok;
    }
    return n;
  }

  char line_[MAX_LINE];
  char* args_[MAX_ARGS];
  uint8_t len_ = 0;
  uint8_t end_ = 0;  // panjang baris terakhir
  int argc_ = 0;
};
