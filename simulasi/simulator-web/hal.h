// hal.h — penghubung lapisan hardware tiruan (hal.cpp) dengan harness simulator (sim.cpp).
#pragma once
#include <stdint.h>

#define SIM_EXPORT(name) __attribute__((export_name(#name)))
#define SIM_IMPORT(name) __attribute__((import_module("env"), import_name(#name)))

// Jam simulasi (mikrodetik sejak instance dibuat).
uint64_t halTimeUs();
// Dipanggil hal.cpp tiap langkah fisika (500 us), sebelum JavaScript memajukan dunia. mode: 0 lepas, 1 jalan
// (duty bertanda, + = roda maju), 2 rem.
void simOnTick(int modeL, int dutyL, int modeR, int dutyR);

// Diisi sim.cpp: program sedang dijalankan (boleh dijeda) + batas waktu bingkai animasi (us).
extern bool halInRun;
extern double halFrameEndUs;
