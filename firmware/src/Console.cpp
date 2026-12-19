// Console.cpp — perintah teks untuk tes per bagian: dari Serial (115200 baud, akhiri dengan Enter) atau dari kotak
// konsol halaman web (consoleRun). Ketik help. Urutan tes di robot baru: docs/firmware-uji.md.
#include "App.h"
#include "Routes.h"
#include "SerialCommand.h"

LogOut Out;

static SerialCommand serialCmd;
static SerialCommand webCmd;                 // terpisah: baris serial yang sedang diketik tidak tertimpa
static SerialCommand* cmd = &serialCmd;      // pemecah baris yang sedang dijalankan (untuk rest())

enum StreamMode : uint8_t { STREAM_NONE, STREAM_RAW, STREAM_POS, STREAM_ENC, STREAM_BTN };
static StreamMode streamMode = STREAM_NONE;
static const char* const BUTTON_NAMES[] = {"-", "KEMBALI", "ATAS", "OK", "BAWAH", "LANJUT"};

static void toggleStream(StreamMode m) {
  streamMode = (streamMode == m) ? STREAM_NONE : m;
  if (streamMode == STREAM_NONE) Out.println(F("stream berhenti"));
}

static void printStream() {
  uint16_t v[LineFollower::SENSOR_COUNT];
  switch (streamMode) {
    case STREAM_RAW:
      robot.readRaw(v);
      for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) Out.printf("%4u ", v[i]);
      Out.println();
      break;
    case STREAM_POS: {
      robot.readSensors();
      const uint16_t* s = robot.sensorValues();
      for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) Out.printf("%4u ", s[i]);
      Out.printf("| pos %5d %s%s%s\n", robot.position(), robot.branchLeft() ? "<KIRI " : "",
                 robot.branchRight() ? "KANAN> " : "", robot.lineDetected() ? "" : "(hilang)");
      break;
    }
    case STREAM_ENC:
      Out.printf("enc kiri %7ld kanan %7ld | jarak %7.1f mm | sudut %6.1f deg\n", robot.encoderLeft(),
                 robot.encoderRight(), robot.distanceMm(), robot.headingDeg());
      break;
    case STREAM_BTN:
      Out.printf("tombol: %s (%u mV di GPIO34)\n", BUTTON_NAMES[robot.readButton()],
                 (unsigned)analogReadMilliVolts(Pins::BUTTONS));
      break;
    default:
      break;
  }
}

static void printCalibration() {
  const uint16_t* mn = robot.calibrationMin();
  const uint16_t* mx = robot.calibrationMax();
  Out.print(F("min: "));
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) Out.printf("%4u ", mn[i]);
  Out.print(F("\nmax: "));
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) Out.printf("%4u ", mx[i]);
  Out.printf("\nterkalibrasi: %s\n", robot.isCalibrated() ? "ya" : "BELUM");
}

static void printPid() {
  Out.printf("kp %.3f  kd %.1f  spd %d  acc %d mm/s2 (simpan = tulis ke NVS)\n", cfgKp(), cfgKd(), cfgSpeedPwm(),
             cfg.accel);
  if (robot.cornerSlow()) Out.printf("rem cabang: pelan PWM %d\n", robot.cornerSlow());
  else Out.println(F("rem cabang: mati"));
}

static void printHelp() {
  Out.println(F("--- tes dasar"));
  Out.println(F("  info | beep <ms> | bat | komp on|off"));
  Out.println(F("  bat <volt>         samakan bacaan baterai dengan multimeter (disimpan; motor mati di bawah 6,4 V)"));
  Out.println(F("  m <ki> <ka> [ms]   motor -255..255 (+ maju), berhenti sendiri sesudah ms (default 1500, 0 = terus)"));
  Out.println(F("  stop | lepas       rem / lepas motor (juga menghentikan rute dan ikut garis)"));
  Out.println(F("  enc [0]            stream encoder, jarak, sudut; enc 0 = reset"));
  Out.println(F("  enc pin            uji kabel encoder: putar roda dengan tangan, kanal A/B yang mati ketahuan"));
  Out.println(F("  btn                stream tombol board interface (mV di GPIO34)"));
  Out.println(F("  tombol on|off      pakai / abaikan 5 tombol board interface (bawaan off, diingat)"));
  Out.println(F("  sensor balik       balik urutan S1..S12 kalau garis kiri terbaca kanan (diingat)"));
  Out.println(F("  mux <0-15>|off     uji mux: tahan satu kanal + baca (S1 = kanal 2), ukur pin S0..S3"));
  Out.println(F("--- kalibrasi motor (langsung disimpan; langkahnya di docs/panduan-kalibrasi.md)"));
  Out.println(F("  motor [bawaan]     tampilkan semua nilai | kembalikan ke bawaan"));
  Out.println(F("  ukur roda          hitung encoder sambil roda diputar 10 kali, hasilnya angka untuk cpr"));
  Out.println(F("  cpr <n> | roda <mm> | jarakban <mm>   hitungan per putaran, diameter ban, jarak tengah ban"));
  Out.println(F("  trim <persen>      + = motor kanan diperlambat, - = kiri (-30..30)"));
  Out.println(F("  balik motor|enc kiri|kanan   balik arah motor / hitungan encoder"));
  Out.println(F("--- sensor"));
  Out.println(F("  cek sensor [detik] geser robot melintasi garis: beda putih-hitam tiap sensor + sensor kembar"));
  Out.println(F("  ambang <100-900>   mulai angka ini sensor dianggap melihat garis (bawaan 500)"));
  Out.println(F("  derau <0-850>      sampai angka ini diabaikan saat menghitung posisi (bawaan 150)"));
  Out.println(F("  raw                stream 12 nilai mentah S1..S12 (0-4095, gelap = besar)"));
  Out.println(F("  cal [ms] [putar]   kalibrasi (default 10000 ms, 1000-60000; geser tangan; putar = robot berayun)"));
  Out.println(F("  cal putih [ms] [hitam]   robot diam, 12 sensor di atas putih (default 2000 ms, hitam dianggap 3200)"));
  Out.println(F("  cal 1-6 [ms] | cal 7-12 [ms] | cal putih 1-6 [ms] [hitam]   sebagian sensor, hasil sensor lain tetap"));
  Out.println(F("  sesuai on|off      saat mulai, putih dan hitam dibaca ulang selagi robot diam di garis (bawaan on)"));
  Out.println(F("  calshow | muat     tampilkan min/max | muat ulang dari NVS"));
  Out.println(F("  pos                stream nilai 0-1000 + posisi (-1000..1000) + cabang kiri/kanan"));
  Out.println(F("  warna hitam|putih  warna garis"));
  Out.println(F("--- ikut garis"));
  Out.println(F("  kp <v> | kd <v> | spd <pwm>   atur PID dan kecepatan (tanpa angka = tampilkan)"));
  Out.println(F("  acc <mm/s2>        batas percepatan maju supaya hidung tidak terangkat (0 = mati)"));
  Out.println(F("  rem <pwm>|off      mengerem lalu pelan sebesar ini di cabang / sebelum belok (bawaan 70, diingat)"));
  Out.println(F("  saring <ms>        ratakan suku D (bawaan 10, 0 = mati); zona <0-200> = abaikan getaran di tengah (15)"));
  Out.println(F("  hilang <ms>        berhenti sesudah garis hilang selama ini (bawaan 350, disimpan)"));
  Out.println(F("  simpan             simpan kp/kd/spd/acc/warna/rute ke NVS"));
  Out.println(F("  jalan              ikuti garis sampai stop (berhenti sendiri kalau garis hilang)"));
  Out.println(F("--- gerak terukur & path planning (tombol apa pun = batal)"));
  Out.println(F("  maju <mm> [pwm]    maju lurus (encoder), negatif = mundur"));
  Out.println(F("  putar <deg> [pwm]  putar di tempat, + = kiri"));
  Out.println(F("  belok kiri|kanan   putar sampai garis terkunci sensor tengah"));
  Out.println(F("  indeks <pemicu> <aksi> [mm]   satu indeks: pemicu simpang|kiri|kanan|dua|ujung|langsung,"));
  Out.println(F("                     aksi lurus|kiri|kanan|balik|berhenti"));
  Out.println(F("  rute [n]           daftar rute / jalankan rute n; rute pilih n = pilih untuk Mulai (disimpan)"));
  Out.println(F("--- program blok (dari simulator web, simulasi/simulator-web)"));
  Out.println(F("  prog               tampilkan program tersimpan"));
  Out.println(F("  prog baru | prog + <baris> | prog simpan   kirim program baris per baris lalu simpan ke NVS"));
  Out.println(F("  prog jalan | prog hapus                    jalankan (STOP = batal) | hapus"));
  Out.println(F("--- Wi-Fi (nyala bawaan: hotspot LFM-X1, buka http://192.168.4.1; matikan sebelum lomba)"));
  Out.println(F("  wifi [status]      status hotspot + jaringan router, IP, sinyal"));
  Out.println(F("  wifi on | off      nyalakan / matikan, diingat sesudah restart"));
  Out.println(F("  wifi ssid <nama>   (opsional) ikut juga jaringan router 2,4 GHz (boleh berspasi)"));
  Out.println(F("  wifi pass [sandi]  sandi jaringan router (tanpa sandi = jaringan terbuka)"));
  Out.println(F("  wifi scan          cari jaringan di sekitar"));
  Out.println(F("  wifi ota <sandi>   sandi hotspot + OTA (bawaan lfmx1234, 8-32 huruf), berlaku sesudah restart"));
  Out.println(F("  wifi hapus         hapus SSID dan sandi router (hotspot tetap)"));
  Out.println(F("Stream (raw/pos/enc/btn): perintah yang sama sekali lagi = berhenti."));
}

static int8_t findWord(const char* w, const char* const* list, uint8_t n) {
  for (uint8_t i = 0; i < n; i++)
    if (!strcmp(w, list[i])) return (int8_t)i;
  return -1;
}

static void reportBlocking(bool ok) {
  appBusy = false;
  Out.println(ok ? F("selesai") : F("gagal / dibatalkan"));
  robot.routeReset();
}

// Sebelum perintah yang menunggu: robot berhenti, lalu tandai sibuk (web tidak boleh menggerakkan motor).
static void beginBlocking() {
  stopAll(nullptr);
  robot.routeReset();
  appBusy = true;
}

static void handleWifi(int argc, char** argv) {
  const char* sub = argc > 1 ? argv[1] : "status";
  if (!strcmp(sub, "status")) {
    wifiPrintStatus();
  } else if (!strcmp(sub, "on")) {
    wifiSetEnabled(true);
  } else if (!strcmp(sub, "off")) {
    wifiSetEnabled(false);
  } else if (!strcmp(sub, "scan")) {
    wifiScan();
  } else if (!strcmp(sub, "hapus")) {
    wifiForget();
  } else if (!strcmp(sub, "ssid") && argc > 2) {
    wifiSetSsid(cmd->rest(2));  // sisa baris apa adanya: SSID boleh berspasi
  } else if (!strcmp(sub, "pass")) {
    wifiSetPass(cmd->rest(2));  // kosong = jaringan terbuka
  } else if (!strcmp(sub, "ota") && argc > 2) {
    wifiSetOtaPass(cmd->rest(2));
  } else {
    Out.println(F("wifi [status] | on | off | scan | ssid <nama> | pass [sandi] | ota <sandi> | hapus"));
  }
}

// "1-6" -> bit 0..5 (S1..S6). 0 = tulisan salah.
static uint16_t parseSensorRange(const char* w) {
  const char* dash = strchr(w, '-');
  int a = atoi(w), b = dash ? atoi(dash + 1) : 0;
  if (a < 1 || b < a || b > LineFollower::SENSOR_COUNT) return 0;
  return (uint16_t)(((1u << b) - 1) & ~((1u << (a - 1)) - 1));
}

// cal [putih] [a-b] [ms] [putar | hitam]
static void handleCal(int argc, char** argv) {
  int k = 1;
  const bool white = argc > k && !strcmp(argv[k], "putih");  // 15/12: kalibrasi putih
  if (white) k++;
  uint16_t mask = LineFollower::CAL_ALL;
  const char* part = nullptr;
  if (argc > k && strchr(argv[k], '-')) {  // 16/12: sebagian sensor
    part = argv[k];
    mask = parseSensorRange(part);
    if (mask == 0) {
      Out.println(F("rentang sensor salah, contoh: cal 1-6 | cal 7-12 | cal putih 1-6"));
      return;
    }
    k++;
  }
  if (part) Out.printf("sensor S%s saja: ", part);
  if (white) {
    uint16_t ms = (uint16_t)constrain(argc > k ? atoi(argv[k]) : 2000, 500, 10000);
    uint16_t black = (uint16_t)constrain(argc > k + 1 ? atoi(argv[k + 1]) : (int)Config::WHITE_CAL_BLACK_RAW, 600, 4095);
    Out.printf("kalibrasi putih %u ms, robot jangan digeser...\n", (unsigned)ms);
    startWhiteCalibration(ms, black, mask);
    return;
  }
  calDurationMs = (uint16_t)constrain(argc > k ? atoi(argv[k]) : 10000, 1000, 60000);  // 14/12: bawaan 3 -> 10 s
  bool spin = argc > k + 1 && !strcmp(argv[k + 1], "putar");
  Out.printf("kalibrasi %u ms%s...\n", calDurationMs, spin ? " (robot berayun)" : ", geser robot melintasi garis");
  startCalibration(spin, mask);
}

static void handle(int argc, char** argv) {
  const char* c = argv[0];
  if (diagCommand(argc, argv)) return;  // enc pin, ukur roda, cek sensor, cpr, roda, jarakban, trim, balik, ambang, derau, sesuai, saring, zona, hilang, bat <volt>
  if (!strcmp(c, "help") || !strcmp(c, "?")) {
    printHelp();
  } else if (!strcmp(c, "info")) {
    Out.printf("LFM X1 firmware %s, Arduino-ESP32 core %s, kalibrasi %s, baterai %.2f V, tombol %s, OLED %s\n",
               LF_VERSION, LF_CORE3 ? ">= 3" : "2.x", robot.isCalibrated() ? "ada" : "BELUM", robot.batteryVoltage(),
               robot.buttonsEnabled() ? "nyala" : "mati", uiOledPresent() ? "ada" : "tidak ada");
  } else if (!strcmp(c, "beep")) {
    robot.beep(argc > 1 ? atoi(argv[1]) : 100);
  } else if (!strcmp(c, "bat")) {
    uint16_t mv = robot.batteryMillivolts();
    if (mv == 0) Out.println(F("baterai tidak terbaca (hanya USB?)"));
    else Out.printf("baterai %.2f V%s\n", mv / 1000.0f, robot.batteryCut() ? " LEMAH, motor dimatikan" : robot.batteryLow() ? " LEMAH, segera cas" : "");
  } else if (!strcmp(c, "komp") && argc > 1) {
    bool on = strcmp(argv[1], "off") != 0;
    robot.setVoltageCompensation(on);
    Out.printf("kompensasi tegangan %s\n", on ? "nyala" : "mati");
  } else if (!strcmp(c, "m") && argc >= 3) {
    int l = atoi(argv[1]), r = atoi(argv[2]);
    uint32_t ms = argc > 3 ? strtoul(argv[3], nullptr, 10) : 1500;
    startMotorTest(l, r, ms);
    Out.printf("motor kiri %d kanan %d%s\n", l, r, ms ? "" : " (sampai stop)");
  } else if (!strcmp(c, "stop")) {
    stopAll("perintah");
  } else if (!strcmp(c, "lepas")) {
    stopAll(nullptr);
    robot.release();
  } else if (!strcmp(c, "enc")) {
    if (argc > 1 && !strcmp(argv[1], "0")) {
      robot.resetEncoders();
      Out.println(F("encoder direset"));
    } else {
      toggleStream(STREAM_ENC);
    }
  } else if (!strcmp(c, "btn")) {
    toggleStream(STREAM_BTN);
  } else if (!strcmp(c, "raw")) {
    toggleStream(STREAM_RAW);
  } else if (!strcmp(c, "pos")) {
    toggleStream(STREAM_POS);
  } else if (!strcmp(c, "cal")) {
    handleCal(argc, argv);
  } else if (!strcmp(c, "calshow")) {
    printCalibration();
  } else if (!strcmp(c, "muat")) {
    Out.println(robot.loadCalibration() ? F("kalibrasi dimuat") : F("belum ada kalibrasi di NVS"));
  } else if (!strcmp(c, "warna") && argc > 1) {
    cfg.blackLine = strcmp(argv[1], "putih") != 0;
    applySettings();
    Out.println(cfg.blackLine ? F("garis hitam") : F("garis putih"));
  } else if (!strcmp(c, "kp")) {
    if (argc > 1) cfg.kp1000 = (int16_t)constrain(lroundf(atof(argv[1]) * 1000.0f), 0L, 999L);
    applySettings();
    printPid();
  } else if (!strcmp(c, "kd")) {
    if (argc > 1) cfg.kd10 = (int16_t)constrain(lroundf(atof(argv[1]) * 10.0f), 0L, 999L);
    applySettings();
    printPid();
  } else if (!strcmp(c, "spd")) {
    if (argc > 1) cfg.speedPwm = (int16_t)constrain(atoi(argv[1]), 0, 255);
    printPid();
  } else if (!strcmp(c, "acc")) {
    if (argc > 1) cfg.accel = (int16_t)constrain(atoi(argv[1]), 0, 9990);
    applySettings();
    printPid();
  } else if (!strcmp(c, "rem")) {
    if (argc > 1) setCornerSlow(constrain(atoi(argv[1]), 0, 255));  // "off" = 0
    printPid();
  } else if (!strcmp(c, "simpan")) {
    saveSettings();
    Out.println(F("pengaturan disimpan"));
  } else if (!strcmp(c, "jalan")) {
    printPid();
    startFollow();
  } else if (!strcmp(c, "maju") && argc > 1) {
    beginBlocking();
    reportBlocking(robot.forwardMm(argc > 2 ? atoi(argv[2]) : Config::APPROACH_PWM, atoi(argv[1])));
  } else if (!strcmp(c, "putar") && argc > 1) {
    beginBlocking();
    reportBlocking(robot.turnDegrees(argc > 2 ? atoi(argv[2]) : Config::TURN_PWM, atoi(argv[1])));
  } else if (!strcmp(c, "belok") && argc > 1) {
    beginBlocking();
    reportBlocking(robot.turnToLine(!strcmp(argv[1], "kiri"), argc > 2 ? atoi(argv[2]) : Config::TURN_PWM));
  } else if (!strcmp(c, "indeks") && argc >= 3) {
    static const char* const TRIG[] = {"simpang", "kiri", "kanan", "dua", "ujung", "langsung"};
    static const char* const ACT[] = {"lurus", "kiri", "kanan", "balik", "berhenti"};
    int8_t t = findWord(argv[1], TRIG, 6), a = findWord(argv[2], ACT, 5);
    if (t < 0 || a < 0) {
      Out.println(F("pemicu: simpang|kiri|kanan|dua|ujung|langsung, aksi: lurus|kiri|kanan|balik|berhenti"));
      return;
    }
    beginBlocking();
    applySettings();
    bool ok = robot.runIndex((uint8_t)t, (uint8_t)a, cfgSpeedPwm(), argc > 3 ? atoi(argv[3]) : 80);
    robot.stop();
    if (!ok) Out.println(robot.routeMessage());
    reportBlocking(ok);
  } else if (!strcmp(c, "prog")) {
    const char* sub = argc > 1 ? argv[1] : "";
    programCommand(sub, (argc > 2 && !strcmp(sub, "+")) ? cmd->rest(2) : "");
  } else if (!strcmp(c, "wifi")) {
    handleWifi(argc, argv);
  } else if (!strcmp(c, "mux")) {  // uji jalur mux: tahan satu kanal, ukur pin S0..S3 dengan multimeter
    if (argc < 2 || !strcmp(argv[1], "off")) {
      muxHold = -1;
      Out.println(F("uji mux selesai"));
      return;
    }
    int ch = constrain(atoi(argv[1]), 0, 15);
    muxHold = (int8_t)ch;
    uint16_t v = robot.readMuxChannel((uint8_t)ch);
    int sn = ch - (int)Pins::MUX_FIRST_CHANNEL + 1;
    Out.printf("mux kanal %d (S3..S0 = %d%d%d%d) = %u", ch, (ch >> 3) & 1, (ch >> 2) & 1, (ch >> 1) & 1, ch & 1, v);
    if (sn >= 1 && sn <= LineFollower::SENSOR_COUNT) Out.printf(" -> sensor S%d (urutan normal)\n", sn);
    else Out.println(F(" -> kaki mux kosong (mengambang)"));
  } else if (!strcmp(c, "sensor")) {  // urutan sensor: cek di menu Lihat sensor, garis di kiri harus terbaca kiri
    if (argc > 1) {
      bool rev = !strcmp(argv[1], "balik") ? !robot.sensorReversed() : !strcmp(argv[1], "terbalik");
      setSensorOrder(rev, true);
    }
    Out.printf("urutan sensor %s (disimpan; sensor balik|normal|terbalik)\n",
               robot.sensorReversed() ? "TERBALIK (S1 = kanal mux terakhir)" : "normal");
  } else if (!strcmp(c, "tombol")) {
    if (argc > 1) setButtons(strcmp(argv[1], "off") != 0);
    Out.printf("tombol board interface %s (tombol on|off)\n", robot.buttonsEnabled() ? "NYALA" : "MATI");
  } else if (!strcmp(c, "rute")) {
    if (argc < 2) {
      for (uint8_t i = 0; i < ROUTE_COUNT; i++) Out.printf("  %u: %s\n", i + 1, ROUTES[i].name);
      return;
    }
    if (!strcmp(argv[1], "pilih") && argc > 2) {  // pilih rute untuk tombol Mulai tanpa menjalankan (menu web/OLED)
      int n = atoi(argv[2]);
      if (n < 1 || n > ROUTE_COUNT) {
        Out.printf("rute 1..%u\n", (unsigned)ROUTE_COUNT);
        return;
      }
      cfg.route = (uint8_t)(n - 1);
      saveSettings();
      Out.printf("rute dipilih + disimpan: %u. %s\n", (unsigned)n, ROUTES[n - 1].name);
      return;
    }
    int n = atoi(argv[1]);
    if (n >= 1 && n <= ROUTE_COUNT) startRoute((uint8_t)(n - 1));
  } else {
    Out.printf("Perintah tidak dikenal: %s (ketik help)\n", c);
  }
}

void consoleBegin() {}

void consoleRun(const char* line) {
  int argc;
  char** argv;
  if (strncmp(line, "prog + ", 7)) Out.printf("> %s\n", line);  // baris kiriman program tidak digemakan
  if (!webCmd.parse(line, argc, argv)) return;
  cmd = &webCmd;
  handle(argc, argv);
  cmd = &serialCmd;
}

void consolePoll() {
  int argc;
  char** argv;
  if (serialCmd.poll(Serial, argc, argv)) handle(argc, argv);
  static uint32_t lastStream = 0;
  if (streamMode != STREAM_NONE && mode == MODE_IDLE && millis() - lastStream >= 50) {
    lastStream = millis();
    printStream();
  }
}
