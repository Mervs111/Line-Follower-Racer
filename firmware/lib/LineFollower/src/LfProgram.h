// LfProgram.h — interpreter program blok LFM X1. Program = teks, satu perintah per baris, dibuat dari blok di
// simulator web (simulasi/simulator-web) atau diketik sendiri. Interpreter yang sama jalan di robot (perintah
// "prog" di konsol serial / halaman web) dan di simulator (library ini dikompilasi ke WebAssembly), jadi program
// yang lulus di simulator dijalankan robot dengan kode yang sama.
//
// Perintah (angka bulat kecuali pid; pwm 0..255 setara 6 V di motor):
//   pid <kp> <kd>                     Kp/Kd ikut garis (titik awal 0.07 3.5)
//   warna hitam|putih                 warna garis untuk perintah sesudahnya
//   akselerasi <mm/s2>                batas percepatan maju (0 = mati)
//   kalibrasi <ms>                    kalibrasi sensor, robot berayun sendiri di atas garis
//   indeks <pemicu> <aksi> <pwm> <mm> satu langkah rute: pemicu simpang|kiri|kanan|dua|ujung|langsung,
//                                     aksi lurus|kiri|kanan|balik|berhenti, lalu ikuti garis pwm sejauh mm
//   ikuti <pwm> <mm>                  ikuti garis sejauh mm (encoder)
//   ikuti_ms <pwm> <ms>               ikuti garis selama ms
//   maju <mm> <pwm>                   maju lurus (negatif = mundur)
//   putar <derajat> <pwm>             putar di tempat (+ = kiri)
//   belok kiri|kanan <pwm>            putar sampai sensor tengah menemukan garis
//   motor <kiri> <kanan> <ms>         motor -255..255 selama ms lalu rem
//   berhenti                          rem
//   bunyi <ms>                        buzzer (tidak menunggu)
//   tunggu <ms>                       rem lalu diam
//   ulangi <n> ... akhir              ulangi n kali; "ulangi selamanya" (atau tanpa angka) = terus
// Baris kosong dan baris berawalan # diabaikan. Program selesai -> robot direm.
// Tanpa String dan tanpa alokasi dinamis: program diterjemahkan ke tabel tetap (maks MAX_INSTR perintah).
#pragma once

#include "LineFollower.h"

class LfProgram {
 public:
  static constexpr uint16_t MAX_INSTR = 200;
  static constexpr uint8_t MAX_DEPTH = 8;   // ulangi bertingkat
  static constexpr uint8_t MAX_LINE = 96;   // panjang satu baris

  // Terjemahkan teks (baris dipisah '\n'). false = ada kesalahan: error() + errorLine(); program lama dibuang.
  bool compile(const char* text);
  void clear();
  uint16_t size() const { return n_; }
  const char* error() const { return err_; }
  uint16_t errorLine() const { return errLine_; }

  // Jalankan sampai selesai (menunggu, seperti blok Mind+). Tombol / pembatal tambahan library = batal.
  // true = selesai, false = gagal / dibatalkan (lihat message()).
  bool run(LineFollower& robot);
  // Baris sumber yang sedang dijalankan (1 = baris pertama teks), 0 = tidak sedang jalan.
  uint16_t currentLine() const { return curLine_; }
  const char* message() const { return msg_; }

 private:
  enum Op : uint8_t {
    OP_PID, OP_COLOR, OP_ACCEL, OP_CALIBRATE, OP_INDEX, OP_FOLLOW_MM, OP_FOLLOW_MS, OP_FORWARD, OP_TURN,
    OP_TURN_LINE, OP_MOTOR, OP_STOP, OP_BEEP, OP_WAIT, OP_REPEAT, OP_END
  };
  struct Instr {
    uint8_t op;
    uint16_t line;
    int32_t a, b, c, d;
  };
  bool fail(uint16_t line, const char* msg);

  Instr code_[MAX_INSTR];
  uint16_t n_ = 0;
  uint16_t errLine_ = 0;
  uint16_t curLine_ = 0;
  char err_[64] = "";
  const char* msg_ = "";
};
