// Program.cpp — program blok di robot: teks program dari simulator web (blok Blockly -> teks) dikirim lewat halaman
// kontrol / perintah serial, disimpan di NVS, lalu dijalankan interpreter LfProgram (library, sama dengan simulator).
//
// Perintah konsol (serial dan kotak konsol / panel "Program blok" halaman web):
//   prog                 tampilkan program tersimpan
//   prog baru            kosongkan penampung (awal kiriman)
//   prog + <baris>       tambah satu baris ke penampung
//   prog simpan          terjemahkan penampung; kalau benar simpan ke NVS (kalau salah: nomor baris + pesan)
//   prog jalan           jalankan program tersimpan (menunggu; STOP di halaman web / tombol = batal)
//   prog hapus           hapus program di NVS
#include <Preferences.h>

#include <LfProgram.h>

#include "App.h"

namespace {
constexpr size_t PROG_MAX = 2048;    // batas teks di NVS (simulator memperingatkan kalau lebih)
char progText[PROG_MAX];             // program tersimpan
char staging[PROG_MAX];              // kiriman yang sedang disusun (prog baru / prog +)
size_t stagingLen = 0;
bool stagingOverflow = false;
LfProgram program;
bool compiled = false;

void printProgram() {
  if (!progText[0]) {
    Out.println(F("belum ada program (kirim dari simulator: tombol Kirim ke robot / panel Program blok)"));
    return;
  }
  Out.printf("program tersimpan (%u huruf):\n", (unsigned)strlen(progText));
  const char* p = progText;
  uint16_t no = 1;
  while (*p) {
    const char* e = strchr(p, '\n');
    size_t n = e ? (size_t)(e - p) : strlen(p);
    Out.printf("%3u  %.*s\n", no++, (int)n, p);
    p += n + (e ? 1 : 0);
  }
}

bool compileStored() {
  compiled = program.compile(progText);
  if (!compiled) Out.printf("program salah di baris %u: %s\n", program.errorLine(), program.error());
  return compiled;
}
}  // namespace

void programBegin() {
  Preferences p;
  progText[0] = '\0';
  if (p.begin("lfm_prog", true)) {
    p.getString("t", progText, sizeof(progText));
    p.end();
  }
  compiled = false;
}

void programCommand(const char* sub, const char* rest) {
  if (!sub[0]) {
    printProgram();
  } else if (!strcmp(sub, "baru")) {
    stagingLen = 0;
    staging[0] = '\0';
    stagingOverflow = false;
    Out.println(F("prog: penampung kosong"));
  } else if (!strcmp(sub, "+")) {
    size_t n = strlen(rest);
    if (stagingLen + n + 2 > sizeof(staging)) {
      stagingOverflow = true;
      return;
    }
    memcpy(staging + stagingLen, rest, n);
    stagingLen += n;
    staging[stagingLen++] = '\n';
    staging[stagingLen] = '\0';
  } else if (!strcmp(sub, "simpan")) {
    if (stagingOverflow) {
      Out.printf("program terlalu panjang (maks %u huruf), tidak disimpan\n", (unsigned)(PROG_MAX - 1));
      return;
    }
    if (!program.compile(staging)) {
      compiled = false;
      Out.printf("program salah di baris %u: %s (tidak disimpan)\n", program.errorLine(), program.error());
      return;
    }
    strlcpy(progText, staging, sizeof(progText));
    compiled = true;
    Preferences p;
    if (p.begin("lfm_prog", false)) {
      p.putString("t", progText);
      p.end();
    }
    Out.printf("program disimpan: %u perintah, %u huruf\n", program.size(), (unsigned)strlen(progText));
  } else if (!strcmp(sub, "jalan")) {
    if (!progText[0]) {
      Out.println(F("belum ada program"));
      return;
    }
    if (!compiled && !compileStored()) return;
    if (!robot.isCalibrated()) Out.println(F("PERINGATAN: sensor belum dikalibrasi (cal), kecuali program mulai dengan kalibrasi"));
    stopAll(nullptr);
    robot.routeReset();
    appBusy = true;
    applySettings();  // warna garis + PID tersimpan sebagai titik awal; program boleh mengganti
    uint32_t t0 = millis();
    bool ok = program.run(robot);
    appBusy = false;
    robot.stop();
    Out.printf("program %s dalam %.2f s: %s\n", ok ? "selesai" : "berhenti", (millis() - t0) / 1000.0f,
               program.message());
    Out.printf("Sensor: %s\n", adaptText());
    robot.routeReset();
    applySettings();  // kembalikan PID / warna / akselerasi tersimpan
  } else if (!strcmp(sub, "hapus")) {
    progText[0] = '\0';
    compiled = false;
    program.clear();
    Preferences p;
    if (p.begin("lfm_prog", false)) {
      p.remove("t");
      p.end();
    }
    Out.println(F("program dihapus"));
  } else {
    Out.println(F("prog | prog baru | prog + <baris> | prog simpan | prog jalan | prog hapus"));
  }
}
