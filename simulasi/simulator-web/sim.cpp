// sim.cpp — harness simulator web: satu robot LineFollower (library asli) + interpreter program blok (LfProgram,
// sama dengan di robot). JavaScript (dunia.js) menulis teks program ke sim_text(), memanggil sim_compile(), lalu
// sim_run() berulang-ulang: tiap panggilan berjalan sampai batas bingkai (Asyncify menjeda dan melanjutkan).
// Selama program dijeda, JavaScript hanya membaca memori (sim_snapshot), tidak memanggil fungsi lain.
#include <LineFollower.h>
#include <Preferences.h>
#include <string.h>

#include "LfProgram.h"
#include "hal.h"

LineFollower robot;

namespace {
LfProgram prog;
char text[8192];
uint16_t calIn[2 * Config::SENSOR_COUNT];
alignas(16) uint8_t asyncBuf[96 * 1024];

// Keadaan untuk tampilan, diperbarui tiap langkah fisika (dibaca JavaScript lewat memori).
struct Snapshot {
  double timeUs;
  int32_t modeL, dutyL, modeR, dutyR;
  int32_t line;            // baris program yang sedang dijalankan (0 = tidak ada)
  int32_t routeIdx;        // indeks rute di dalam indeks yang sedang jalan
  uint32_t routeMsg;       // alamat teks keterangan rute library
  uint32_t progMsg;        // alamat teks hasil program
  int32_t correction;      // koreksi PID terakhir
  uint16_t values[Config::SENSOR_COUNT];
};
Snapshot snap = {};

// Konstanta robot dari RobotConfig.h untuk JavaScript (dibaca sekali sesudah instance dibuat).
struct ConfigOut {
  float wheelDiameterMm, wheelTrackMm, mmPerCount, lineWidthMm, motorMaxMmS;
  int32_t sensorCount, encoderCpr, followHz;
  float sensorXmm[Config::SENSOR_COUNT];
  float sensorYmm[Config::SENSOR_COUNT];
  int32_t lineThreshold, vbatDividerX100, motorNominalMv;
};
ConfigOut cfgOut = {};
}  // namespace

void simOnTick(int modeL, int dutyL, int modeR, int dutyR) {
  snap.timeUs = (double)halTimeUs();
  snap.modeL = modeL;
  snap.dutyL = dutyL;
  snap.modeR = modeR;
  snap.dutyR = dutyR;
  snap.line = prog.currentLine();
  snap.routeIdx = robot.routeIndex();
  snap.routeMsg = (uint32_t)(uintptr_t)robot.routeMessage();
  snap.progMsg = (uint32_t)(uintptr_t)prog.message();
  snap.correction = robot.lastCorrection();
  memcpy(snap.values, robot.sensorValues(), sizeof(snap.values));
}

extern "C" {

SIM_EXPORT(sim_text) char* sim_text() { return text; }
SIM_EXPORT(sim_text_size) int sim_text_size() { return (int)sizeof(text); }
SIM_EXPORT(sim_cal_in) uint16_t* sim_cal_in() { return calIn; }
SIM_EXPORT(sim_async_buf) uint8_t* sim_async_buf() { return asyncBuf; }
SIM_EXPORT(sim_async_size) int sim_async_size() { return (int)sizeof(asyncBuf); }
SIM_EXPORT(sim_snapshot) Snapshot* sim_snapshot() { return &snap; }
SIM_EXPORT(sim_frame_end) double* sim_frame_end() { return &halFrameEndUs; }

SIM_EXPORT(sim_config) ConfigOut* sim_config() {
  cfgOut.wheelDiameterMm = Config::WHEEL_DIAMETER_MM;
  cfgOut.wheelTrackMm = Config::WHEEL_TRACK_MM;
  cfgOut.mmPerCount = Config::MM_PER_COUNT;
  cfgOut.lineWidthMm = Config::LINE_WIDTH_MM;
  cfgOut.motorMaxMmS = Config::MOTOR_MAX_MM_S;
  cfgOut.sensorCount = Config::SENSOR_COUNT;
  cfgOut.encoderCpr = (int32_t)Config::ENCODER_CPR;
  cfgOut.followHz = Config::FOLLOW_HZ;
  for (int i = 0; i < Config::SENSOR_COUNT; i++) {
    cfgOut.sensorXmm[i] = Config::SENSOR_X_CMM[i] / 100.0f;
    cfgOut.sensorYmm[i] = Config::SENSOR_Y_MM[i];
  }
  cfgOut.lineThreshold = Config::LINE_THRESHOLD;
  cfgOut.vbatDividerX100 = (int32_t)(Config::VBAT_DIVIDER * 100.0f);
  cfgOut.motorNominalMv = Config::MOTOR_NOMINAL_MV;
  return &cfgOut;
}

// Kalibrasi awal (calIn: 12 min lalu 12 max) ditulis ke NVS tiruan sebelum robot.begin() memuatnya. Sama seperti
// robot yang sudah pernah dikalibrasi; blok "kalibrasi" tetap bisa dipakai untuk kalibrasi ulang di lintasan.
SIM_EXPORT(sim_init) void sim_init(int preloadCalibration) {
  if (preloadCalibration) {
    Preferences p;
    p.begin("lfm", false);
    p.putBytes("cmin", calIn, sizeof(uint16_t) * Config::SENSOR_COUNT);
    p.putBytes("cmax", calIn + Config::SENSOR_COUNT, sizeof(uint16_t) * Config::SENSOR_COUNT);
    p.end();
  }
  robot.begin();
  robot.setButtonsEnabled(false);  // tidak ada board interface
}

// Penghalus PID robot (perintah saring / zona), untuk uji banding di uji_halus.mjs. Panggil sesudah sim_init().
SIM_EXPORT(sim_smooth) void sim_smooth(int dMs, int zone) { robot.setSmoothing(dMs, zone); }

SIM_EXPORT(sim_calibrated) int sim_calibrated() { return robot.isCalibrated() ? 1 : 0; }

// 0 = berhasil, selain itu nomor baris yang salah (pesan di sim_error()).
SIM_EXPORT(sim_compile) int sim_compile() {
  text[sizeof(text) - 1] = 0;
  return prog.compile(text) ? 0 : (prog.errorLine() ? prog.errorLine() : 1);
}
SIM_EXPORT(sim_error) const char* sim_error() { return prog.error(); }
SIM_EXPORT(sim_size) int sim_size() { return prog.size(); }
SIM_EXPORT(sim_message) const char* sim_message() { return prog.message(); }

// Jalankan program. Dengan Asyncify fungsi ini "kembali" setiap batas bingkai (JavaScript memeriksa
// asyncify_get_state) lalu dipanggil lagi untuk melanjutkan. Hasil akhir: 1 selesai, 0 gagal.
SIM_EXPORT(sim_run) int sim_run() {
  halInRun = true;
  bool ok = prog.run(robot);
  halInRun = false;
  return ok ? 1 : 0;
}

}  // extern "C"
