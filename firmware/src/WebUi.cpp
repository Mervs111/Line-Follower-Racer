// WebUi.cpp — halaman kontrol robot di browser laptop: http://192.168.4.1 sesudah laptop tersambung ke hotspot
// "LFM-X1" (WifiOta.cpp), atau IP robot di jaringan router. Menggantikan OLED + 5 tombol board interface.
//
// Isi halaman (WebPage.h): STOP besar (Spasi / Esc), 12 bar sensor + posisi garis, kalibrasi, mulai rute / ikuti
// garis (hitung mundur 3 s), kemudi manual W A S D, encoder, PID + kecepatan + simpan, konsol perintah (sama dengan
// perintah serial, keluaran Serial ikut tampil).
//
// Server HTTP kecil di atas WiFiServer, sengaja tanpa library WebServer: tanpa String, tanpa alokasi dinamis, dan
// tidak pernah menunggu. Satu permintaan dilayani per panggilan webPoll() (tiap 2 ms saat diam, tiap 10 ms saat
// robot berjalan supaya PID 1 kHz hampir tidak terganggu). Server tetap dilayani saat robot berjalan supaya STOP
// selalu bisa, juga di dalam perintah yang menunggu (maju, putar, belok, indeks) lewat robot.setAbortCheck().
//
// Alamat (semua GET, jawaban JSON kecuali halaman):
//   /           halaman kontrol
//   /i          versi, nama hotspot, daftar rute
//   /s?n=&raw=&cal=&enc=  status robot + log sejak posisi n (raw=1: 12 nilai mentah, hanya saat diam; cal=1: min/max
//               kalibrasi; enc=1: uji encoder + kalibrasi motor)
//   /e          siaran bacaan sensor (Server-Sent Events): koneksi tetap terbuka, robot mengirim sendiri tiap 30 ms
//               (50 ms saat berjalan). Bar sensor dan rekaman CSV memakai ini, jadi tidak menunggu /s.
//   /c?q=       antrekan perintah konsol (beberapa baris dipisah \n), dijalankan di loop() sesudah jawaban dikirim
//   /d?l=&r=    kemudi manual PWM -255..255; berhenti sendiri 400 ms sesudah perintah terakhir
//   /x          STOP sekarang (juga membatalkan perintah yang menunggu dan antrean perintah)
// Program blok dari simulator dikirim lewat /c: "prog baru", lalu "prog + <baris>" (beberapa per permintaan), lalu
// "prog simpan" (Program.cpp).
#include <WiFi.h>
#include <errno.h>
#include <lwip/sockets.h>
#include <stdarg.h>

#include "App.h"
#include "Routes.h"
#include "WebPage.h"

namespace webui {

constexpr uint16_t PORT = 80;
constexpr uint16_t REQ_LINE_MAX = 512;   // baris pertama permintaan "GET /c?q=... HTTP/1.1"
constexpr uint32_t REQ_TIMEOUT_MS = 1500;
constexpr uint32_t POLL_IDLE_MS = 2;
constexpr uint32_t POLL_MOVING_MS = 10;
constexpr size_t RESP_MAX = 3072;
constexpr size_t CMD_MAX = 256;

WiFiServer server(PORT);
WiFiClient client;
bool running = false;
bool haveClient = false;
char reqLine[REQ_LINE_MAX];
uint16_t reqLen = 0;
bool lineDone = false;
uint8_t endMatch = 0;  // jumlah huruf "\r\n\r\n" yang sudah cocok (akhir header)
uint32_t reqStart = 0;
char resp[RESP_MAX];
size_t respLen = 0;
char pendingCmd[CMD_MAX];  // perintah dari /c, baris dipisah '\n'
bool stopReq = false;      // STOP ditekan selama perintah yang menunggu
uint32_t stopCount = 0;

// Siaran sensor /e: paling banyak 2 halaman sekaligus (laptop + HP), yang ketiga kembali memakai /s.
constexpr uint8_t LIVE_MAX = 2;
constexpr uint32_t LIVE_IDLE_MS = 30;
constexpr uint32_t LIVE_MOVING_MS = 50;
constexpr uint32_t LIVE_STUCK_MS = 3000;  // selama ini tidak bisa mengirim = halaman sudah pergi
struct LiveClient {
  WiFiClient c;
  bool on = false;
  uint32_t lastOk = 0;
};
LiveClient live[LIVE_MAX];

// ---------------------------------------------------------------- penyusun jawaban
void add(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
void add(const char* fmt, ...) {
  if (respLen >= RESP_MAX - 1) return;
  va_list ap;
  va_start(ap, fmt);
  int n = vsnprintf(resp + respLen, RESP_MAX - respLen, fmt, ap);
  va_end(ap);
  if (n > 0) respLen = (respLen + (size_t)n < RESP_MAX - 1) ? respLen + (size_t)n : RESP_MAX - 1;
}

// Satu huruf di dalam string JSON (escape seperlunya). false kalau buffer hampir penuh.
bool addEsc(char c) {
  if (respLen + 8 >= RESP_MAX) return false;
  switch (c) {
    case '"': resp[respLen++] = '\\'; resp[respLen++] = '"'; break;
    case '\\': resp[respLen++] = '\\'; resp[respLen++] = '\\'; break;
    case '\n': resp[respLen++] = '\\'; resp[respLen++] = 'n'; break;
    case '\t': resp[respLen++] = '\\'; resp[respLen++] = 't'; break;
    default:
      if ((uint8_t)c >= 0x20) resp[respLen++] = c;  // \r dan huruf kendali lain dibuang
  }
  resp[respLen] = '\0';
  return true;
}

void addStr(const char* s) {
  add("\"");
  while (*s && addEsc(*s)) s++;
  add("\"");
}

void sendHead(int code, const char* type, size_t len) {
  char h[256];
  const char* why = code == 200 ? "OK" : code == 204 ? "No Content" : code == 404 ? "Not Found" : "Bad Request";
  // JSON boleh dibaca halaman lain (simulator web yang dibuka dari berkas di laptop, tombol "Kirim ke robot").
  // Tidak menambah celah: GET tanpa header ini pun sudah sampai ke robot, header hanya mengizinkan membaca jawaban.
  bool json = !strcmp(type, "application/json");
  int n = snprintf(h, sizeof(h),
                   "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %u\r\nCache-Control: no-store\r\n"
                   "%sConnection: close\r\n\r\n",
                   code, why, type, (unsigned)len, json ? "Access-Control-Allow-Origin: *\r\n" : "");
  client.write((const uint8_t*)h, (size_t)n);
}

void sendJson() {
  sendHead(200, "application/json", respLen);
  client.write((const uint8_t*)resp, respLen);
}

void sendOk(bool ok, const char* err = nullptr) {
  respLen = 0;
  add("{\"ok\":%d", ok ? 1 : 0);
  if (err) {
    add(",\"err\":");
    addStr(err);
  }
  add("}");
  sendJson();
}

// ---------------------------------------------------------------- parameter URL
int hexVal(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  return -1;
}

// Cari name=nilai di query (a=1&b=2), nilai di-decode (%XX, +) ke out. false kalau tidak ada.
bool getParam(const char* q, const char* name, char* out, size_t n) {
  size_t nl = strlen(name);
  while (*q) {
    if (!strncmp(q, name, nl) && q[nl] == '=') {
      q += nl + 1;
      size_t k = 0;
      while (*q && *q != '&' && k + 1 < n) {
        char c = *q++;
        if (c == '+') {
          c = ' ';
        } else if (c == '%' && hexVal(q[0]) >= 0 && hexVal(q[1]) >= 0) {
          c = (char)(hexVal(q[0]) * 16 + hexVal(q[1]));
          q += 2;
        }
        out[k++] = c;
      }
      out[k] = '\0';
      return true;
    }
    const char* amp = strchr(q, '&');
    if (!amp) break;
    q = amp + 1;
  }
  return false;
}

long getLong(const char* q, const char* name, long def) {
  char v[16];
  return getParam(q, name, v, sizeof(v)) ? strtol(v, nullptr, 10) : def;
}

// ---------------------------------------------------------------- isi jawaban
bool robotMoving() { return mode == MODE_ROUTE || mode == MODE_FOLLOW || appBusy; }

const char* modeCode() {
  if (appBusy) return "busy";
  switch (mode) {
    case MODE_FOLLOW: return "follow";
    case MODE_ROUTE: return "route";
    case MODE_CALIB: return "calib";
    case MODE_MOTOR: return "motor";
    default: return "idle";
  }
}

void doStop(const char* why) {
  stopAll(why);
  pendingCmd[0] = '\0';
  stopCount++;
  if (appBusy) stopReq = true;
}

void handleInfo() {
  respLen = 0;
  add("{\"v\":\"%s\",\"host\":", LF_VERSION);
  addStr(wifiHostname());
  add(",\"ap\":");
  addStr(wifiApName());
  add(",\"routes\":[");
  for (uint8_t i = 0; i < ROUTE_COUNT; i++) {
    if (i) add(",");
    addStr(ROUTES[i].name);
  }
  add("],\"rlen\":[");  // jumlah indeks tiap rute (menu Pilih rute)
  for (uint8_t i = 0; i < ROUTE_COUNT; i++) add(i ? ",%u" : "%u", (unsigned)ROUTES[i].count);
  add("]}");
  sendJson();
}

void handleStatus(const char* q) {
  bool moving = robotMoving();
  uint32_t now = millis();
  respLen = 0;
  add("{\"m\":\"%s\",\"up\":%lu,\"bat\":%u,\"low\":%d,\"cal\":%d", modeCode(), (unsigned long)now,
      (unsigned)robot.batteryMillivolts(), robot.batteryCut() ? 2 : robot.batteryLow() ? 1 : 0, robot.isCalibrated() ? 1 : 0);
  if (mode == MODE_CALIB)
    add(",\"ct\":%lu,\"cd\":%u,\"cw\":%d", (unsigned long)(now - calStartMs), (unsigned)calDurationMs, calWhite ? 1 : 0);

  // sensor: position() membaca ulang kalau bacaan terakhir > 0,5 ms (saat berjalan biasanya baru dari PID). Saat
  // kalibrasi tidak dibaca ulang: bar diisi calibrationUpdate() dengan rentang yang sedang dikumpulkan.
  bool calib = (mode == MODE_CALIB);
  int pos = calib ? 0 : robot.position();
  bool line = !calib && robot.lineDetected();
  bool bl = !calib && robot.branchLeft(), br = !calib && robot.branchRight();
  const uint16_t* s = robot.sensorValues();
  add(",\"s\":[");
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) add(i ? ",%u" : "%u", (unsigned)s[i]);
  add("],\"pos\":%d,\"line\":%d,\"bl\":%d,\"br\":%d", pos, line ? 1 : 0, bl ? 1 : 0, br ? 1 : 0);
  if (!moving && !calib && getLong(q, "raw", 0)) {
    uint16_t r[LineFollower::SENSOR_COUNT];
    robot.readRaw(r);
    add(",\"r\":[");
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) add(i ? ",%u" : "%u", (unsigned)r[i]);
    add("]");
  }
  if (muxHold >= 0 && !moving && !calib) {  // uji mux: kanal yang ditahan dibaca ulang (dan tetap terpilih)
    add(",\"mx\":%d,\"mv\":%u", muxHold, (unsigned)robot.readMuxChannel((uint8_t)muxHold));
  }
  if (getLong(q, "cal", 0)) {  // menu Kalibrasi: min/max mentah tersimpan per sensor
    const uint16_t* mn = robot.calibrationMin();
    const uint16_t* mx = robot.calibrationMax();
    add(",\"cmin\":[");
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) add(i ? ",%u" : "%u", (unsigned)mn[i]);
    add("],\"cmax\":[");
    for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) add(i ? ",%u" : "%u", (unsigned)mx[i]);
    add("]");
  }
  if (robot.adaptResult() != LineFollower::ADAPT_NONE) {  // hasil penyesuaian sensor saat mulai terakhir
    add(",\"ad\":%d,\"adt\":", robot.adaptResult() == LineFollower::ADAPT_OK ? 1 : 0);
    addStr(adaptText());
  }
  add(",\"el\":%ld,\"er\":%ld,\"mm\":%.1f,\"deg\":%.1f", robot.encoderLeft(), robot.encoderRight(),
      (double)robot.distanceMm(), (double)robot.headingDeg());
  if (getLong(q, "enc", 0)) {  // menu Tes motor
    EncTestInfo e;
    encTestInfo(e);
    add(",\"et\":{\"on\":%d,\"w\":[", e.on ? 1 : 0);
    for (uint8_t i = 0; i < 2; i++) {
      add("%s{\"n\":%ld,\"a\":%u,\"b\":%u,\"ga\":%lu,\"gb\":%lu,\"v\":%u,\"t\":", i ? "," : "", e.w[i].count,
          (unsigned)e.w[i].a, (unsigned)e.w[i].b, (unsigned long)e.w[i].changesA, (unsigned long)e.w[i].changesB,
          (unsigned)e.w[i].verdict);
      addStr(e.w[i].text);
      add("}");
    }
    add("]},\"mc\":{\"cpr\":%d,\"d\":%.2f,\"tr\":%.2f,\"tm\":%.1f,\"k\":%.4f,\"inv\":[%d,%d,%d,%d]}", robot.encoderCpr(),
        (double)robot.wheelDiameterMm(), (double)robot.wheelTrackMm(), (double)robot.motorTrim(),
        (double)robot.mmPerCount(), robot.motorInverted(false) ? 1 : 0, robot.motorInverted(true) ? 1 : 0,
        robot.encoderInverted(false) ? 1 : 0, robot.encoderInverted(true) ? 1 : 0);
  }
  add(",\"th\":%d,\"nf\":%d,\"sar\":%d,\"zon\":%d", robot.lineThreshold(), robot.noiseFloor(), robot.dFilterMs(),
      robot.deadZone());
  add(",\"kp\":%.3f,\"kd\":%.1f,\"spd\":%d,\"acc\":%d,\"rem\":%d,\"blk\":%d,\"rt\":%u", (double)cfgKp(), (double)cfgKd(),
      cfgSpeedPwm(), (int)cfg.accel, robot.cornerSlow(), cfg.blackLine ? 1 : 0, (unsigned)cfg.route);
  if (mode == MODE_ROUTE)
    add(",\"ri\":%u,\"rn\":%u,\"rms\":%lu", (unsigned)robot.routeIndex(), (unsigned)robot.routeCount(),
        (unsigned long)(now - runStartMs));
  if (runMessage[0]) {
    add(",\"res\":{\"t\":%lu,\"i\":%u,\"n\":%u,\"msg\":", (unsigned long)runTimeMs, (unsigned)runIndexReached,
        (unsigned)robot.routeCount());
    addStr(runMessage);
    add("}");
  }
  char ip[16], apIp[16];
  wifiIpText(ip, sizeof(ip));
  wifiApIpText(apIp, sizeof(apIp));
  add(",\"wf\":{\"st\":");
  addStr(wifiStatusText());
  add(",\"ap\":");
  addStr(wifiApName());
  add(",\"apip\":\"%s\",\"apn\":%u,\"ssid\":", apIp, (unsigned)wifiApClients());
  addStr(wifiSsid());
  add(",\"ip\":\"%s\",\"rssi\":%d}", ip, wifiRssi());
  add(",\"btn\":%d,\"oled\":%d", robot.buttonsEnabled() ? 1 : 0, uiOledPresent() ? 1 : 0);
  if (!moving) add(",\"bmv\":%u", (unsigned)analogReadMilliVolts(Pins::BUTTONS));

  // log: dari posisi n (halaman) sampai habis atau buffer jawaban penuh
  uint32_t total = Out.total(), oldest = Out.oldest();
  long n = getLong(q, "n", -1);
  uint32_t from;
  bool restarted = false;
  if (n < 0) {
    from = oldest;
  } else if ((uint32_t)n > total) {  // robot menyala ulang sesudah halaman dibuka
    from = oldest;
    restarted = true;
  } else {
    from = (uint32_t)n < oldest ? oldest : (uint32_t)n;
  }
  if (restarted) add(",\"rst\":1");
  add(",\"lg\":\"");
  uint32_t p = from;
  while (p < total && respLen + 48 < RESP_MAX && addEsc(Out.at(p))) p++;
  add("\",\"ln\":%lu,\"more\":%d}", (unsigned long)p, p < total ? 1 : 0);
  sendJson();
}

// ---------------------------------------------------------------- siaran sensor (/e)
void handleLive() {
  for (LiveClient& l : live) {
    if (l.on) continue;
    static const char HEAD[] =
        "HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nCache-Control: no-store\r\n\r\nretry: 500\n\n";
    client.write((const uint8_t*)HEAD, sizeof(HEAD) - 1);
    l.c = client;
    client = WiFiClient();  // soket pindah tangan; jangan stop(): di core 4 itu menutup soket yang sama
    haveClient = false;
    l.on = true;
    l.lastOk = millis();
    return;
  }
  sendHead(204, "text/plain", 0);  // 204 = browser tidak mencoba lagi
}

// data:<12 mentah>,<12 nilai 0-1000>,<posisi>,<1 garis + 2 cabang kiri + 4 cabang kanan>,<ms>,<us per baca>
int liveFrame(char* b, const LineFollower::SensorFrame& f, uint32_t ms, uint16_t scanUs) {
  char* p = b;
  auto put = [&p](long v, char end) {
    char t[12];
    uint8_t n = 0;
    unsigned long u = v < 0 ? (unsigned long)-v : (unsigned long)v;
    if (v < 0) *p++ = '-';
    do t[n++] = (char)('0' + u % 10);
    while (u /= 10);
    while (n) *p++ = t[--n];
    *p++ = end;
  };
  memcpy(p, "data:", 5);
  p += 5;
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) put(f.raw[i], ',');
  for (uint8_t i = 0; i < LineFollower::SENSOR_COUNT; i++) put(f.val[i], ',');
  put(f.pos, ',');
  put((f.line ? 1 : 0) | (f.left ? 2 : 0) | (f.right ? 4 : 0), ',');
  put((long)(ms & 0x7FFFFFFF), ',');
  put(scanUs, '\n');
  *p++ = '\n';
  return (int)(p - b);
}

// Dikirim tanpa menunggu (MSG_DONTWAIT): kalau antrean Wi-Fi penuh, bacaan itu dilewati dan PID tidak tertahan.
void livePoll() {
  bool any = false;
  for (const LiveClient& l : live) any |= l.on;
  if (!any) return;
  static uint32_t last = 0;
  const uint32_t now = millis();
  const bool moving = robotMoving();
  if (now - last < (moving ? LIVE_MOVING_MS : LIVE_IDLE_MS)) return;
  last = now;
  if (muxHold >= 0 && !moving) {  // uji mux: kanal harus tetap diam supaya bisa diukur, halaman memakai /s
    for (LiveClient& l : live) l.lastOk = now;
    return;
  }
  // Saat berjalan cukup bacaan PID yang terakhir; saat kalibrasi bacaan calibrationUpdate().
  if (mode != MODE_CALIB && (!moving || robot.sensorAgeUs() > 20000)) robot.position();
  LineFollower::SensorFrame f = robot.lastFrame();
  if (mode == MODE_CALIB) {
    f.pos = 0;
    f.line = f.left = f.right = false;
  }
  char b[192];
  const int n = liveFrame(b, f, now, robot.scanUs());
  for (LiveClient& l : live) {
    if (!l.on) continue;
    const int r = send(l.c.fd(), b, (size_t)n, MSG_DONTWAIT);
    if (r == n) {
      l.lastOk = now;
    } else if (r >= 0 || (errno != EAGAIN && errno != EWOULDBLOCK) || now - l.lastOk > LIVE_STUCK_MS) {
      l.c.stop();  // halaman ditutup / terkirim sebagian; browser menyambung lagi sendiri
      l.on = false;
    }
  }
}

void liveStop() {
  for (LiveClient& l : live) {
    if (l.on) l.c.stop();
    l.on = false;
  }
}

void handleCommand(const char* q) {
  char line[CMD_MAX];
  if (!getParam(q, "q", line, sizeof(line)) || !line[0]) {
    sendOk(false, "perintah kosong");
    return;
  }
  if (!strcmp(line, "stop")) {  // juga saat perintah lain sedang menunggu
    sendOk(true);
    doStop("web");
    return;
  }
  if (pendingCmd[0]) {
    sendOk(false, "sibuk");
    return;
  }
  strlcpy(pendingCmd, line, sizeof(pendingCmd));
  sendOk(true);
}

void handleDrive(const char* q) {
  int l = (int)constrain(getLong(q, "l", 0), -255L, 255L);
  int r = (int)constrain(getLong(q, "r", 0), -255L, 255L);
  sendOk(manualDrive(l, r), nullptr);
}

void handleRequest() {
  // "GET /path?query HTTP/1.1"
  char* path = strchr(reqLine, ' ');
  if (strncmp(reqLine, "GET ", 4) || !path) {
    sendHead(400, "text/plain", 0);
    return;
  }
  path++;
  char* sp = strchr(path, ' ');
  if (sp) *sp = '\0';
  char* q = strchr(path, '?');
  if (q) *q++ = '\0';
  else q = path + strlen(path);

  if (!strcmp(path, "/x")) {
    doStop("web");
    sendOk(true);
  } else if (!strcmp(path, "/s")) {
    handleStatus(q);
  } else if (!strcmp(path, "/e")) {
    handleLive();
  } else if (!strcmp(path, "/d")) {
    handleDrive(q);
  } else if (!strcmp(path, "/c")) {
    handleCommand(q);
  } else if (!strcmp(path, "/")) {
    sendHead(200, "text/html; charset=utf-8", sizeof(WEB_PAGE) - 1);
    client.write((const uint8_t*)WEB_PAGE, sizeof(WEB_PAGE) - 1);  // ±25 KB: menunggu terkirim, hanya saat buka
  } else if (!strcmp(path, "/i")) {
    handleInfo();
  } else if (!strcmp(path, "/favicon.ico")) {
    sendHead(204, "text/plain", 0);
  } else {
    sendHead(404, "text/plain", 0);
  }
}

// ---------------------------------------------------------------- koneksi
void closeClient() {
  client.stop();
  haveClient = false;
}

// Baca huruf yang sudah datang. true kalau header permintaan lengkap.
bool readRequest() {
  static const char END[] = "\r\n\r\n";
  while (client.available() > 0) {
    int c = client.read();
    if (c < 0) break;
    if (!lineDone) {
      if (c == '\r' || c == '\n') lineDone = true;
      else if (reqLen < REQ_LINE_MAX - 1) reqLine[reqLen++] = (char)c;
      reqLine[reqLen] = '\0';
    }
    endMatch = (c == END[endMatch]) ? endMatch + 1 : (c == '\r' ? 1 : 0);
    if (endMatch == 4) return true;
  }
  return false;
}

// Layani paling banyak satu permintaan. Tidak menunggu: permintaan yang belum lengkap diteruskan panggilan berikutnya.
void serve() {
  if (!haveClient) {
    client = server.accept();
    if (!client) return;
    haveClient = true;
    reqLen = 0;
    reqLine[0] = '\0';
    lineDone = false;
    endMatch = 0;
    reqStart = millis();
    client.setNoDelay(true);
  }
  if (!readRequest()) {
    if (!client.connected() || millis() - reqStart > REQ_TIMEOUT_MS) closeClient();
    return;
  }
  handleRequest();
  if (haveClient) closeClient();  // /e: koneksinya diteruskan ke siaran
}

// Jalankan antrean perintah dari /c (boleh berisi perintah yang menunggu, mis. "maju 300").
void runPending() {
  char buf[CMD_MAX];
  strlcpy(buf, pendingCmd, sizeof(buf));
  pendingCmd[0] = '\0';
  uint32_t stops = stopCount;
  char* save = nullptr;
  for (char* line = strtok_r(buf, "\n", &save); line; line = strtok_r(nullptr, "\n", &save)) {
    if (stopCount != stops) break;  // STOP ditekan di tengah: sisa baris dibuang
    if (*line) consoleRun(line);
  }
}

}  // namespace webui

void webStart() {
  if (webui::running) return;
  webui::server.begin();
  webui::server.setNoDelay(true);
  webui::running = true;
}

void webStop() {
  if (!webui::running) return;
  if (webui::haveClient) webui::closeClient();
  webui::liveStop();
  webui::server.end();
  webui::running = false;
  webui::pendingCmd[0] = '\0';
}

void webPoll() {
  using namespace webui;
  if (!running) return;
  livePoll();
  static uint32_t last = 0;
  uint32_t now = millis();
  bool moving = (mode == MODE_ROUTE || mode == MODE_FOLLOW);
  if (now - last < (moving ? POLL_MOVING_MS : POLL_IDLE_MS)) return;
  last = now;
  serve();
  if (pendingCmd[0] && !haveClient) runPending();
}

bool webAbortCheck() {
  using namespace webui;
  if (!running) return false;
  serve();  // dipanggil library tiap ±10 ms selama perintah yang menunggu
  livePoll();
  bool s = stopReq;
  stopReq = false;
  return s;
}
