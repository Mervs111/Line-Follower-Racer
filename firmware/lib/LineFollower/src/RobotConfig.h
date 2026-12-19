// RobotConfig.h — konstanta mekanik, arah, dan ambang robot LFM X1.
// Nilai bertanda (UKUR) masih dari rancangan/perkiraan: cek di robot jadi lalu ubah di sini saja.
#pragma once

#include <stdint.h>

namespace Config {

// ---------------------------------------------------------------- mekanik
constexpr float WHEEL_DIAMETER_MM = 36.0f;  // ban silikon O36 dipotong lebar 19 (13/12) di velg cetak (UKUR sesudah ban dipasang)
constexpr float WHEEL_TRACK_MM = 98.0f;     // jarak tengah ban kiri-kanan, ban 19 mm di sisi dalam x 39,5 (UKUR)
constexpr uint16_t ENCODER_PPR = 7;         // pulsa per putaran poros motor (asumsi, tanya penjual / UKUR)
constexpr uint16_t GEAR_RATIO = 30;         // N20 500 RPM, listing MTR-0239
constexpr uint32_t ENCODER_CPR = (uint32_t)ENCODER_PPR * GEAR_RATIO * 4;  // hitungan per putaran roda (x4) = 840
constexpr float MM_PER_COUNT = 3.14159265f * WHEEL_DIAMETER_MM / ENCODER_CPR;
constexpr float MOTOR_MAX_MM_S = 942.0f;    // 500 RPM di roda O36 tanpa beban; dipakai untuk batas waktu cadangan

// ---------------------------------------------------------------- arah (cek dengan perintah serial)
// "m 100 100" harus membuat kedua roda maju; kalau ada yang mundur, balik flag motornya.
constexpr bool MOTOR_L_INVERT = true;          // 14/12 diuji user: "m 100 0" membuat roda kiri mundur
constexpr bool MOTOR_R_INVERT = false;
// Sesudah motor benar, "enc" saat maju harus naik di kedua roda; kalau turun, balik flag encodernya.
constexpr bool ENC_L_INVERT = false;
constexpr bool ENC_R_INVERT = false;        // 18/12 diuji user: dengan true, roda kanan maju terbaca minus
// "raw" sambil menggeser garis dari kiri ke kanan: S1 harus bereaksi duluan. Kalau terbalik, set true.
constexpr bool SENSOR_REVERSED = false;

// ---------------------------------------------------------------- sensor (PCB sensor rev B/C)
constexpr uint8_t SENSOR_COUNT = 12;
// x tiap sensor dari garis tengah robot (0,01 mm, + = kanan), S1..S12 kiri -> kanan.
constexpr int16_t SENSOR_X_CMM[SENSOR_COUNT] = {-4139, -3526, -2801, -2019, -1222, -425,
                                                425,   1222,  2019,  2801,  3526,  4139};
// y tiap sensor di depan poros roda (mm), dari koordinat KiCad PCB sensor (Y = 180,55 - y robot).
constexpr float SENSOR_Y_MM[SENSOR_COUNT] = {114.72f, 119.86f, 123.24f, 124.91f, 125.60f, 126.30f,
                                             126.30f, 125.60f, 124.91f, 123.24f, 119.86f, 114.72f};
constexpr float LINE_WIDTH_MM = 20.0f;      // garis hitam 2 cm (guidebook IARC XII)

constexpr uint8_t MUX_SETTLE_US = 4;        // jeda sesudah ganti kanal mux sebelum ADC dibaca
constexpr uint16_t SENSOR_CACHE_US = 500;   // bacaan sensor dipakai ulang kalau umurnya di bawah ini
constexpr uint16_t LINE_THRESHOLD = 500;    // nilai ternormalisasi (0-1000) yang dianggap "lihat garis"
constexpr uint16_t NOISE_FLOOR = 150;       // nilai di bawah ini tidak ikut rata-rata posisi
constexpr uint16_t LOST_SUM = 300;          // jumlah nilai di atas NOISE_FLOOR di bawah ini = garis hilang
// Penyaring noise (16/12): tiap sensor memakai nilai tengah 3 bacaan terakhir (satu lonjakan terbuang, telat 1 bacaan),
// dan cabang kiri/kanan baru diakui sesudah terlihat sekian bacaan berturut-turut (1 bacaan = 1 ms di follow()/rute).
constexpr uint8_t BRANCH_CONFIRM = 3;
constexpr uint32_t SENSOR_STALE_US = 5000;  // bacaan lebih tua dari ini tidak dipakai menyaring: baca 3x baru
constexpr uint16_t MIN_CAL_RANGE = 100;     // selisih max-min mentah minimal supaya sensor dianggap terkalibrasi
// Kalibrasi putih (robot diam di atas putih, 15/12): nilai hitam tidak diukur, jadi dipakai angka ini. Hitam S1..S6
// robot asli terbaca 3233-4094 (14/12); S7..S12 dan hitam arena belum diukur. (UKUR)
constexpr uint16_t WHITE_CAL_BLACK_RAW = 3200;
constexpr uint16_t WHITE_CAL_MIN_RANGE = 500;  // putih lebih dekat dari ini ke nilai hitam = sensor terlalu gelap
constexpr uint16_t WHITE_CAL_MAX_STD = 150;    // simpangan baku saat robot diam di atas ini = sensor loncat-loncat
// Penyesuaian otomatis saat mulai (19/12): robot diam di atas garis, putih dan hitam dibaca ulang selama ini. Dipakai kalau
// 1-5 sensor berdampingan jelas lebih gelap (beda >= ADAPT_MIN_GAP, skala 0-1000 kalibrasi tersimpan) dari sisanya.
constexpr uint16_t ADAPT_MS = 150;             // 15 periode kedip lampu 100 Hz
constexpr uint16_t ADAPT_MIN_GAP = 250;
constexpr uint8_t CAL_SPIN_PWM = 70;        // kecepatan ayun saat kalibrasi otomatis
constexpr uint16_t CAL_SWING_MS = 150;      // lama tiap seperempat ayunan (kanan, kiri, kiri, kanan) (UKUR)

// ---------------------------------------------------------------- motor
constexpr uint32_t PWM_FREQ_HZ = 20000;     // aturan firmware: 20 kHz, 8 bit
constexpr uint8_t PWM_BITS = 8;
constexpr uint16_t MOTOR_NOMINAL_MV = 6000; // motor N20 6 V: PWM dikompensasi 6,0 V / V_baterai
constexpr uint16_t COMP_MIN_VBAT_MV = 5000; // di bawah ini (mis. hanya USB) kompensasi dimatikan

// ---------------------------------------------------------------- kendali
constexpr uint16_t FOLLOW_HZ = 1000;        // laju PID follow()
// Penghalus PID (19/12), 0 = mati. Tanpa saringan, posisi yang meloncat 0,4 mm sekali baca sudah menambah 34 PWM (Kd 3,5).
constexpr uint8_t D_FILTER_MS = 10;         // suku D diratakan dengan konstanta waktu ini
constexpr uint8_t DEAD_ZONE = 15;           // posisi sampai +-15 (0,6 mm) dianggap tepat di tengah
// Batas percepatan maju (mm/s², 0 = mati). Holder 2x18650 + charger + BMS di ekor (konsep v19): perkiraan beban di
// tumpuan depan tinggal ±4,5% dan hidung (dengan sensor) terangkat kalau robot dipercepat di atas ±1,6 m/s². follow(),
// maju lurus di rute, dan forwardMm() menaikkan PWM dasar paling cepat sebesar ini; rem, belok/putar di tempat, dan
// motor() langsung tidak dibatasi. Kantong pemberat hidung diisi 4 mur M8 (±21 g): batas teori naik ke ±4,3 m/s².
// (UKUR: naikkan lewat serial "acc" sampai hidung mulai terangkat saat start, lalu turunkan 20%.)
constexpr float ACCEL_MAX_MM_S2 = 800.0f;

// ---------------------------------------------------------------- path planning (dari simulasi/lfm_control.py)
constexpr uint8_t APPROACH_PWM = 90;        // maju lurus melewati / menuju tengah persimpangan
constexpr uint8_t TURN_PWM = 90;            // putar di tempat saat belok
constexpr float CHECK_MM = 30.0f;           // jendela pengumpulan cabang kiri/kanan sesudah cabang pertama terlihat
constexpr float CROSS_MM = 50.0f;           // dari cabang pertama terlihat sampai sensor lewat garis melintang
constexpr float APPROACH_OFFSET_MM = 0.0f;  // koreksi titik belok (+ = belok lebih jauh) (UKUR)
constexpr float SKIP_IGNORE_MM = 30.0f;     // sesudah melewati persimpangan yang bukan pemicu
constexpr float END_CONFIRM_MM = 20.0f;     // garis harus hilang sejauh ini dulu untuk pemicu "ujung garis"
constexpr float TURN_MIN_DEG = 60.0f;       // belok: sensor tengah baru boleh mengunci sesudah sudut ini
constexpr float UTURN_MIN_DEG = 150.0f;
constexpr float TURN_MAX_DEG = 200.0f;      // lebih dari ini garis dianggap tidak ketemu
constexpr float UTURN_MAX_DEG = 300.0f;
// Garis hilang selama ini saat ikut garis / rute = berhenti (19/12, dulu 1000 / 1500). Sasaran laporan <= 500 ms sampai
// robot diam, sisanya untuk mengerem. Serial / web "hilang <ms>"; naikkan kalau rute harus melewati garis yang terputus.
constexpr uint16_t LOST_STOP_MS = 350;
// Melambat di cabang / tikungan tajam (17/12, permintaan user): rem aktif sampai kecepatan CORNER_PWM, jalan pelan, dan
// di rute berhenti dulu sebelum berputar. Diatur lewat serial / web "rem <pwm>|off" (0 = mati, perilaku lama).
constexpr uint8_t CORNER_PWM = 70;          // PWM pelan paling besar; robot yang jalan pelan memakai 80% kecepatannya
constexpr uint8_t TURN_MIN_PWM = 70;        // putar di tempat paling pelan (kecepatan rute 70..90 = PWM putar)
constexpr uint16_t BRAKE_MAX_MS = 120;      // rem aktif paling lama sebelum jalan pelan
constexpr uint16_t SETTLE_MAX_MS = 150;     // tunggu berhenti paling lama sebelum berputar
constexpr float SETTLE_MM_S = 30.0f;        // di bawah ini roda dianggap sudah berhenti
constexpr uint16_t CORNER_HOLD_MS = 250;    // ikut garis: tetap pelan selama ini sesudah cabang tidak terlihat lagi
constexpr uint16_t STALL_MS = 120;          // roda macet / terlalu lambat selama ini -> PWM dinaikkan
constexpr float STALL_RATIO = 0.35f;        // terlalu lambat = di bawah 35% kecepatan teori PWM itu
constexpr float HEADING_KP = 4.0f;          // forwardMm(): koreksi PWM per derajat beda arah

// ---------------------------------------------------------------- baterai (Li-ion 2S)
constexpr float VBAT_DIVIDER = 110.0f / 10.0f;  // R1 100k / R2 10k (terpasang kode 103, dicek user 13/12; KiCad 33k)
constexpr uint16_t VBAT_LOW_MV = 6800;          // 3,4 V per sel: peringatan
// Pemutus motor (19/12): di bawah VBAT_CUT_MV selama VBAT_CUT_HOLD_MS motor mati, dan baru boleh jalan lagi di atas
// VBAT_CUT_RESET_MV (tegangan naik sendiri begitu motor berhenti, tanpa jarak ini motor akan mati-nyala terus).
constexpr uint16_t VBAT_CUT_MV = 6400;          // 3,2 V per sel (sasaran laporan)
constexpr uint16_t VBAT_CUT_RESET_MV = 7000;    // 3,5 V per sel
constexpr uint16_t VBAT_CUT_HOLD_MS = 500;      // turun sesaat waktu motor mulai berputar tidak dihitung
constexpr uint16_t VBAT_FULL_MV = 8400;
constexpr uint16_t VBAT_EMPTY_MV = 6400;
constexpr uint16_t VBAT_PRESENT_MV = 4000;      // di bawah ini dianggap baterai tidak terpasang
constexpr float VBAT_TRIM = 1.0f;               // koreksi pembacaan ADC, bawaan; disetel dengan "bat <volt multimeter>"

// ---------------------------------------------------------------- tombol (tegangan BTN, pull-up R5 10k)
// Pull-up R5 di PCB utama 10k sesuai KiCad (13/12: 0805 12k habis untuk pull-up PCB sensor). Board interface:
// ATAS R1 1k = 0,30 V, BAWAH R2 3k9 = 0,93 V, KEMBALI R3 10k = 1,65 V (desain 8k2; 8k2 tidak ada, 04/12),
// OK R4 18k = 2,12 V, LANJUT R5 39k = 2,63 V, lepas ±3,12 V (batas baca ADC 11 dB). Batas = titik tengah.
constexpr uint16_t BTN_EDGE_UP_MV = 613;
constexpr uint16_t BTN_EDGE_DOWN_MV = 1288;
constexpr uint16_t BTN_EDGE_BACK_MV = 1886;
constexpr uint16_t BTN_EDGE_OK_MV = 2374;
constexpr uint16_t BTN_EDGE_NEXT_MV = 2875;
constexpr uint16_t BTN_DEBOUNCE_MS = 20;

}  // namespace Config
