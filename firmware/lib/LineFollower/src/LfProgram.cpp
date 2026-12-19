// LfProgram.cpp — penerjemah + interpreter program blok. Daftar perintah di LfProgram.h.
#include "LfProgram.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char* const PROG_TRIG_WORDS[] = {"simpang", "kiri", "kanan", "dua", "ujung", "langsung"};
static const char* const PROG_ACT_WORDS[] = {"lurus", "kiri", "kanan", "balik", "berhenti"};

static int8_t progFindWord(const char* w, const char* const* list, uint8_t n) {
  for (uint8_t i = 0; i < n; i++)
    if (!strcmp(w, list[i])) return (int8_t)i;
  return -1;
}

// Angka bulat dalam batas; false kalau bukan angka atau di luar batas.
static bool progParseInt(const char* s, long lo, long hi, int32_t& out) {
  if (s == nullptr || *s == 0) return false;
  char* end = nullptr;
  long v = strtol(s, &end, 10);
  if (end == s || *end != 0 || v < lo || v > hi) return false;
  out = (int32_t)v;
  return true;
}

// Angka pecahan (titik atau koma desimal) dikali scale lalu dibulatkan.
static bool progParseScaled(const char* s, float lo, float hi, float scale, int32_t& out) {
  if (s == nullptr || *s == 0) return false;
  char buf[24];
  strncpy(buf, s, sizeof(buf) - 1);
  buf[sizeof(buf) - 1] = 0;
  for (char* p = buf; *p; p++)
    if (*p == ',') *p = '.';
  char* end = nullptr;
  float v = strtof(buf, &end);
  if (end == buf || *end != 0 || v < lo || v > hi) return false;
  out = (int32_t)lroundf(v * scale);
  return true;
}

bool LfProgram::fail(uint16_t line, const char* msg) {
  errLine_ = line;
  snprintf(err_, sizeof(err_), "baris %u: %s", line, msg);
  n_ = 0;
  return false;
}

void LfProgram::clear() {
  n_ = 0;
  errLine_ = 0;
  err_[0] = 0;
  curLine_ = 0;
}

bool LfProgram::compile(const char* text) {
  clear();
  uint16_t stack[MAX_DEPTH];
  uint8_t depth = 0;
  uint16_t lineNo = 0;
  const char* p = text ? text : "";

  while (*p) {
    // ambil satu baris
    lineNo++;
    const char* eol = strchr(p, '\n');
    size_t len = eol ? (size_t)(eol - p) : strlen(p);
    if (len >= MAX_LINE) return fail(lineNo, "baris terlalu panjang");
    char buf[MAX_LINE];
    memcpy(buf, p, len);
    buf[len] = 0;
    p = eol ? eol + 1 : p + len;

    // pecah jadi kata (spasi / tab / \r), komentar # dibuang
    char* hash = strchr(buf, '#');
    if (hash) *hash = 0;
    char* argv[8];
    uint8_t argc = 0;
    for (char* t = buf; *t && argc < 8;) {
      while (*t == ' ' || *t == '\t' || *t == '\r') *t++ = 0;
      if (!*t) break;
      argv[argc++] = t;
      while (*t && *t != ' ' && *t != '\t' && *t != '\r') t++;
    }
    if (argc == 0) continue;
    if (n_ >= MAX_INSTR) return fail(lineNo, "program terlalu panjang");

    Instr in = {};
    in.line = lineNo;
    const char* c = argv[0];
    auto need = [&](uint8_t k) { return argc == k + 1; };
    bool ok = true;

    if (!strcmp(c, "pid")) {
      in.op = OP_PID;  // a = Kp x 10000, b = Kd x 1000
      ok = need(2) && progParseScaled(argv[1], 0.0f, 10.0f, 10000.0f, in.a) &&
           progParseScaled(argv[2], 0.0f, 100.0f, 1000.0f, in.b);
    } else if (!strcmp(c, "warna")) {
      in.op = OP_COLOR;  // a = 1 garis putih
      ok = need(1) && (!strcmp(argv[1], "hitam") || !strcmp(argv[1], "putih"));
      in.a = ok && !strcmp(argv[1], "putih");
    } else if (!strcmp(c, "akselerasi")) {
      in.op = OP_ACCEL;
      ok = need(1) && progParseInt(argv[1], 0, 9990, in.a);
    } else if (!strcmp(c, "kalibrasi")) {
      in.op = OP_CALIBRATE;
      ok = need(1) && progParseInt(argv[1], 100, 10000, in.a);
    } else if (!strcmp(c, "indeks")) {
      in.op = OP_INDEX;
      int8_t t = argc > 1 ? progFindWord(argv[1], PROG_TRIG_WORDS, 6) : -1;
      int8_t a = argc > 2 ? progFindWord(argv[2], PROG_ACT_WORDS, 5) : -1;
      if (need(4) && (t < 0 || a < 0))
        return fail(lineNo, "pemicu simpang|kiri|kanan|dua|ujung|langsung, aksi lurus|kiri|kanan|balik|berhenti");
      in.a = t;
      in.b = a;
      ok = need(4) && progParseInt(argv[3], 0, 255, in.c) && progParseInt(argv[4], 0, 20000, in.d);
    } else if (!strcmp(c, "ikuti")) {
      in.op = OP_FOLLOW_MM;
      ok = need(2) && progParseInt(argv[1], 0, 255, in.a) && progParseInt(argv[2], 0, 20000, in.b);
    } else if (!strcmp(c, "ikuti_ms")) {
      in.op = OP_FOLLOW_MS;
      ok = need(2) && progParseInt(argv[1], 0, 255, in.a) && progParseInt(argv[2], 0, 600000, in.b);
    } else if (!strcmp(c, "maju")) {
      in.op = OP_FORWARD;
      ok = need(2) && progParseInt(argv[1], -20000, 20000, in.a) && progParseInt(argv[2], 0, 255, in.b);
    } else if (!strcmp(c, "putar")) {
      in.op = OP_TURN;
      ok = need(2) && progParseInt(argv[1], -3600, 3600, in.a) && progParseInt(argv[2], 0, 255, in.b);
    } else if (!strcmp(c, "belok")) {
      in.op = OP_TURN_LINE;  // a = 1 kiri
      ok = need(2) && (!strcmp(argv[1], "kiri") || !strcmp(argv[1], "kanan")) &&
           progParseInt(argv[2], 0, 255, in.b);
      in.a = ok && !strcmp(argv[1], "kiri");
    } else if (!strcmp(c, "motor")) {
      in.op = OP_MOTOR;
      ok = need(3) && progParseInt(argv[1], -255, 255, in.a) && progParseInt(argv[2], -255, 255, in.b) &&
           progParseInt(argv[3], 0, 600000, in.c);
    } else if (!strcmp(c, "berhenti")) {
      in.op = OP_STOP;
      ok = need(0);
    } else if (!strcmp(c, "bunyi")) {
      in.op = OP_BEEP;
      ok = need(1) && progParseInt(argv[1], 0, 10000, in.a);
    } else if (!strcmp(c, "tunggu")) {
      in.op = OP_WAIT;
      ok = need(1) && progParseInt(argv[1], 0, 600000, in.a);
    } else if (!strcmp(c, "ulangi")) {
      in.op = OP_REPEAT;  // a = jumlah, -1 = selamanya; b = indeks "akhir" pasangannya (diisi saat akhir)
      if (argc == 1 || (argc == 2 && !strcmp(argv[1], "selamanya"))) {
        in.a = -1;
      } else {
        ok = need(1) && progParseInt(argv[1], 0, 100000, in.a);
      }
      if (ok) {
        if (depth >= MAX_DEPTH) return fail(lineNo, "ulangi bertingkat terlalu dalam");
        stack[depth++] = n_;
      }
    } else if (!strcmp(c, "akhir")) {
      in.op = OP_END;  // a = indeks "ulangi" pasangannya
      ok = need(0);
      if (ok) {
        if (depth == 0) return fail(lineNo, "akhir tanpa ulangi");
        in.a = stack[--depth];
        code_[in.a].b = n_;
      }
    } else {
      return fail(lineNo, "perintah tidak dikenal");
    }
    if (!ok) return fail(lineNo, "jumlah / nilai angka salah");
    code_[n_++] = in;
  }
  if (depth > 0) return fail(code_[stack[depth - 1]].line, "ulangi tanpa akhir");
  return true;
}

bool LfProgram::run(LineFollower& r) {
  r.routeReset();
  r.adaptStart();  // robot masih diam di titik awal; kalau tidak di atas garis, kalibrasi tersimpan yang dipakai
  msg_ = "";
  bool white = !r.lineIsBlack();
  int32_t left[MAX_DEPTH];  // sisa putaran tiap ulangi yang sedang jalan (-1 = selamanya)
  uint8_t depth = 0;
  bool ok = true;
  uint16_t pc = 0;

  while (ok && pc < n_) {
    const Instr& in = code_[pc];
    curLine_ = in.line;
    uint16_t next = pc + 1;
    switch (in.op) {
      case OP_PID:
        r.setPID(in.a / 10000.0f, in.b / 1000.0f);
        break;
      case OP_COLOR:
        white = in.a != 0;
        r.setLineColor(!white);
        break;
      case OP_ACCEL:
        r.setAccelLimit((float)in.a);
        break;
      case OP_CALIBRATE:
        r.stop();
        ok = r.calibrate((uint16_t)in.a, true);
        if (!ok) msg_ = "Gagal: kalibrasi (ada sensor yang tidak melihat garis)";
        break;
      case OP_INDEX:
        ok = r.runIndex((uint8_t)in.a, (uint8_t)in.b, in.c, in.d, white);
        break;
      case OP_FOLLOW_MM:
        ok = r.runIndex(TRIG_DIRECT, ACT_FORWARD, in.a, in.b, white);
        break;
      case OP_FOLLOW_MS:
        ok = r.followMs(in.a, (uint32_t)in.b);
        break;
      case OP_FORWARD:
        ok = r.forwardMm(in.b, in.a);
        break;
      case OP_TURN:
        ok = r.turnDegrees(in.b, in.a);
        break;
      case OP_TURN_LINE:
        ok = r.turnToLine(in.a != 0, in.b);
        if (!ok && !r.pollAbort()) msg_ = "Gagal: garis tidak ketemu saat belok";
        break;
      case OP_MOTOR:
        ok = r.motorMs(in.a, in.b, (uint32_t)in.c);
        break;
      case OP_STOP:
        r.stop();
        r.routeReset();  // indeks sesudahnya mulai rute baru
        break;
      case OP_BEEP:
        r.beep((uint16_t)in.a);
        break;
      case OP_WAIT:
        ok = r.waitMs((uint32_t)in.a);
        break;
      case OP_REPEAT:
        if (in.a == 0) {
          next = in.b + 1;  // 0 kali: lompati isinya
        } else {
          left[depth++] = in.a;
        }
        break;
      case OP_END: {
        int32_t& k = left[depth - 1];
        if (k > 0) k--;
        if (k != 0) {
          next = in.a + 1;  // ulangi lagi
          if (r.pollAbort()) ok = false;
          yield();  // perulangan tanpa perintah menunggu tetap memberi waktu ke sistem
        } else {
          depth--;
        }
        break;
      }
    }
    pc = next;
  }

  r.stop();
  curLine_ = 0;
  if (ok) {
    msg_ = "Selesai";
  } else if (!msg_[0]) {
    const char* m = r.routeMessage();
    msg_ = (m && m[0]) ? m : "Gagal";
  }
  return ok;
}
