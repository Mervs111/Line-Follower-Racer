// dunia.js — dunia simulasi LFM X1: lintasan, fisika robot 2 roda, model 12 sensor QRE1113, encoder, dan pembungkus
// WebAssembly (library LineFollower asli + interpreter program blok). Dipakai halaman simulator dan uji Node
// (uji.mjs), jadi tidak bergantung pada DOM. Satuan: mm, detik, sudut radian (0 = timur, berlawanan jarum jam).
(function (global) {
  'use strict';

  // ------------------------------------------------------------------ model (nilai bertanda UKUR: ganti dari tes robot)
  const MODEL_DEFAULT = {
    vbat: 7.6,            // V, baterai 2S setengah penuh (firmware mengompensasi ke setara 6 V)
    vMaxMmS: 820,         // kecepatan roda di 6 V dengan beban robot (UKUR: tes kecepatan vs PWM). Tanpa beban 942
    vDead: 0.6,           // V, di bawah ini roda belum berputar (UKUR: PWM terkecil yang menggerakkan robot)
    tauMs: 40,            // konstanta waktu motor (UKUR: waktu dari diam sampai 63% kecepatan akhir)
    tauBrakeMs: 15,       // rem TB6612 (short brake)
    tauCoastMs: 150,      // roda lepas (STBY LOW)
    gainR: 1.0,           // kecepatan roda kanan / kiri pada PWM sama (UKUR: beda motor)
    sensorWhite: 300,     // ADC mentah di lantai putih (UKUR: calshow, nilai min)
    sensorBlack: 3300,    // ADC mentah di garis hitam (UKUR: calshow, nilai max)
    sensorSpread: 0.06,   // variasi antar sensor (pecahan)
    sensorNoise: 15,      // derau ADC (simpangan baku)
    sensorRadiusMm: 2.0,  // jari-jari daerah baca sensor di lantai
    seed: 1,
  };

  const TICK_S = 0.0005;  // sama dengan TICK_US di hal.cpp
  const MATCH_LIMIT_S = 300;  // 5 menit per match (guidebook)

  // ------------------------------------------------------------------ bantu
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function gauss(rnd) {
    const u = Math.max(rnd(), 1e-9), v = rnd();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

  // ------------------------------------------------------------------ lintasan
  // Garis = ruas lurus (seg) atau busur (arc), lebar Config::LINE_WIDTH_MM (20 mm), ujung siku. Objek (lingkaran,
  // hexagon) menutup garis di bawahnya (dicetak di atas garis, dianggap terang oleh sensor IR).
  const seg = (x1, y1, x2, y2) => ({ t: 'seg', x1, y1, x2, y2 });
  const arc = (cx, cy, r, a0, a1) => ({ t: 'arc', cx, cy, r, a0, a1 });

  function oval() {
    const r = 400, y0 = 200, y1 = 1000, xa = 600, xb = 1800;
    return {
      id: 'oval', name: 'Oval (latihan PID)', w: 2400, h: 1200,
      lines: [seg(xa, y0, xb, y0), arc(xb, 600, r, -Math.PI / 2, Math.PI / 2), seg(xb, y1, xa, y1),
        arc(xa, 600, r, Math.PI / 2, 1.5 * Math.PI)],
      start: { x: 780, y: y0, a: 0 },
      checkpoints: [{ x: 2200, y: 600, r: 200 }, { x: 1200, y: 1000, r: 200 }, { x: 200, y: 600, r: 200 }],
      finish: { x: 1000, y: y0, r: 60, label: 'START / FINISH' },
      note: 'Satu putaran ±4,9 m. Finish dihitung saat depan robot (sensor) kembali ke garis finish.',
      examples: [
        { name: 'Ikuti garis 1 putaran', text: 'pid 0.07 3.5\nikuti 150 6000\nberhenti' },
        { name: 'Lebih cepat', text: 'pid 0.09 4.5\nakselerasi 800\nikuti 200 6000\nberhenti' },
      ],
    };
  }

  function kotak() {
    const a = 300, b = 1300;
    return {
      id: 'kotak', name: 'Kotak (belok 90°)', w: 1600, h: 1600,
      lines: [seg(a, a, b, a), seg(b, a, b, b), seg(b, b, a, b), seg(a, b, a, a)],
      start: { x: 550, y: a, a: 0 },
      checkpoints: [{ x: b, y: 800, r: 200 }, { x: 800, y: b, r: 200 }, { x: a, y: 800, r: 200 }],
      finish: { x: 800, y: a, r: 60, label: 'START / FINISH' },
      note: 'Sudut 90° tanpa lengkung: dilewati dengan langkah rute "jika ada cabang kiri, belok kiri".',
      examples: [
        { name: 'Belok kiri di tiap sudut', text: 'pid 0.07 3.5\nulangi 4\n  indeks kiri kiri 120 80\nakhir\nikuti 120 400\nberhenti' },
      ],
    };
  }

  function grid() {
    const o = 300, s = 300, lines = [];
    for (let j = 0; j < 4; j++) lines.push(seg(o, o + s * j, o + 3 * s, o + s * j));
    for (let i = 0; i < 4; i++) lines.push(seg(o + s * i, o, o + s * i, o + 3 * s));
    return {
      id: 'grid', name: 'Grid 4×4 (uji CoppeliaSim)', w: 1500, h: 1500,
      lines, start: { x: o + 20, y: o, a: 0 },
      objects: [{ shape: 'label', x: o - 60, y: o - 60, text: 'S' },
        { shape: 'circle', x: o + 3 * s, y: o + 3 * s, r: 40, color: '#d64545', name: 'tujuan T (3,3)', points: 0, target: true, ink: false }],
      grid: { ox: o, oy: o, step: s, cols: 4, rows: 4 },
      note: 'Arena uji 2D/CoppeliaSim 26/10 (simpul 30 cm). Rute slide 8 di CoppeliaSim: 8,30 s, 12,6 mm dari T.',
      examples: [
        { name: 'Rute slide 8 (S ke T)', text: 'pid 0.07 3.5\nindeks kiri kiri 120 80\nindeks simpang kanan 120 80\nindeks simpang kiri 120 80\nindeks simpang kanan 120 80\nindeks simpang kiri 120 80\nindeks simpang berhenti 120 80' },
      ],
    };
  }

  // Arena IARC XII SD (guidebook bag. 10): 3 x 4 m, garis 2 cm, bentuk H/tangga. Ukuran di dalamnya diukur dari
  // gambar guidebook (tidak tertulis), jadi PERKIRAAN: lajur kiri/kanan x 481 / 2528, lintasan melintang y 1200 /
  // 2062 / 2830, cabang zona tim y 431 / 792 (bawah) dan 3222 / 3559 (atas).
  function iarc() {
    const L = 481, R = 2528, lines = [], objects = [];
    lines.push(seg(L, 40, L, 3960), seg(R, 40, R, 3960));
    for (const y of [1200, 2062, 2830]) lines.push(seg(L, y, R, y));
    const zone = (lane, y, cx, color, team) => {
      lines.push(seg(lane, y, cx, y));
      objects.push({ shape: 'circle', x: cx, y, r: 116, color, name: `lingkaran 10 poin (${team})`, points: 10 });
    };
    zone(L, 431, 216, '#d62b2b', 'merah'); zone(L, 792, 796, '#d62b2b', 'merah');
    zone(L, 3222, 166, '#2a1aa8', 'biru'); zone(L, 3559, 754, '#2a1aa8', 'biru');
    zone(R, 3222, 2238, '#13b35a', 'hijau'); zone(R, 3559, 2769, '#13b35a', 'hijau');
    zone(R, 431, 2255, '#f2cc3c', 'kuning'); zone(R, 792, 2852, '#f2cc3c', 'kuning');
    objects.push({ shape: 'circle', x: 1505, y: 2830, r: 175, color: '#3bb7f0', name: 'lingkaran biru 30 poin (atas)', points: 30 });
    objects.push({ shape: 'circle', x: 1505, y: 1200, r: 175, color: '#3bb7f0', name: 'lingkaran biru 30 poin (bawah)', points: 30 });
    objects.push({ shape: 'hexagon', x: 1505, y: 2062, r: 207, color: '#ffe21a', name: 'hexagon 50 poin', points: 50 });
    const box = (x, y, w, h, color) => objects.push({ shape: 'zone', x, y, w, h, color });
    box(15, 2850, 960, 1135, '#2a1aa8'); box(2060, 2850, 960, 1135, '#13b35a');
    box(15, 15, 960, 1135, '#d62b2b'); box(2060, 15, 960, 1135, '#f2cc3c');
    for (const [x, y, c] of [[L, 3960, '#2a1aa8'], [R, 3960, '#13b35a'], [L, 40, '#d62b2b'], [R, 40, '#f2cc3c']])
      objects.push({ shape: 'start', x, y, color: c });
    return {
      id: 'iarc', name: 'Arena IARC XII (perkiraan)', w: 3000, h: 4000,
      lines, objects, start: { x: L, y: 110, a: Math.PI / 2 },
      note: 'Ukuran diukur dari gambar guidebook (tidak tertulis): perkiraan. Lingkaran dan hexagon dianggap terang ' +
        'oleh sensor (garis terputus di sana); cek di arena asli.',
      examples: [
        { name: 'Start merah ke lingkaran 10 poin', text: 'pid 0.07 3.5\nindeks kanan kanan 120 80\nindeks ujung berhenti 120 0\nmaju 150 120\nbunyi 300' },
        { name: 'Start merah ke hexagon 50 poin', text: 'pid 0.07 3.5\nindeks kanan lurus 120 80\nindeks kanan lurus 120 80\nindeks kanan kanan 120 80\nindeks ujung berhenti 120 0\nmaju 200 120\nbunyi 300' },
      ],
    };
  }

  // Lintasan uji dari lakban hitam (±19-20 mm) di lantai terang, mudah dibuat sama persis di lab: garis lurus 1,65 m
  // ke simpang T (lengan 400 mm kiri dan kanan). Dipakai untuk membandingkan robot asli dengan simulator
  // (docs/checklist-uji-data.md). Start: poros roda 100 mm dari ujung bawah garis, menghadap simpang.
  function uji() {
    const x = 600, y0 = 150, yT = 1800;
    return {
      id: 'uji', name: 'Lintasan uji lakban (lurus + T)', w: 1200, h: 2000,
      lines: [seg(x, y0, x, yT), seg(x - 400, yT, x + 400, yT)],
      start: { x, y: y0 + 100, a: Math.PI / 2 },
      objects: [{ shape: 'label', x: x + 40, y: y0 + 60, text: 'start' }],
      note: 'Buat di lantai/banner: lakban hitam lurus 1650 mm, di ujungnya lakban melintang 800 mm (simpang T). ' +
        'Robot start dengan poros roda 100 mm dari ujung bawah. Jalankan contoh yang sama di robot lalu bandingkan.',
      examples: [
        { name: 'Ikuti garis 1 m lalu berhenti', text: 'pid 0.07 3.5\nikuti 120 1000\nberhenti' },
        { name: 'Sampai simpang T lalu berhenti', text: 'pid 0.07 3.5\nindeks simpang berhenti 120 0' },
        { name: 'Belok kiri di T, ikuti 250 mm', text: 'pid 0.07 3.5\nindeks simpang kiri 120 250\nberhenti' },
        { name: 'Maju 500 mm lalu putar 180°', text: 'maju 500 120\nputar 180 90' },
      ],
    };
  }

  const TRACKS = [oval(), kotak(), grid(), iarc(), uji()];

  // ------------------------------------------------------------------ raster sensor (1 px = 1 mm, 0..255 gelap)
  function rasterize(track, lineW) {
    const W = track.w, H = track.h, img = new Uint8Array(W * H), hw = lineW / 2;
    const put = (x, y, c) => {
      const i = y * W + x, v = Math.round(c * 255);
      if (v > img[i]) img[i] = v;
    };
    for (const p of track.lines) {
      if (p.t === 'seg') {
        const dx = p.x2 - p.x1, dy = p.y2 - p.y1, len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len;
        const x0 = Math.max(0, Math.floor(Math.min(p.x1, p.x2) - hw - 2)), x1 = Math.min(W - 1, Math.ceil(Math.max(p.x1, p.x2) + hw + 2));
        const y0 = Math.max(0, Math.floor(Math.min(p.y1, p.y2) - hw - 2)), y1 = Math.min(H - 1, Math.ceil(Math.max(p.y1, p.y2) + hw + 2));
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const qx = x + 0.5 - p.x1, qy = y + 0.5 - p.y1, u = qx * ux + qy * uy, v = Math.abs(-qx * uy + qy * ux);
          const cu = clamp(hw + 0.5 - Math.max(-u, u - len), 0, 1), cv = clamp(hw + 0.5 - v, 0, 1);  // ujung siku
          if (cu > 0 && cv > 0) put(x, y, Math.min(cu, cv));
        }
      } else {
        const x0 = Math.max(0, Math.floor(p.cx - p.r - hw - 2)), x1 = Math.min(W - 1, Math.ceil(p.cx + p.r + hw + 2));
        const y0 = Math.max(0, Math.floor(p.cy - p.r - hw - 2)), y1 = Math.min(H - 1, Math.ceil(p.cy + p.r + hw + 2));
        const span = p.a1 - p.a0;
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const qx = x + 0.5 - p.cx, qy = y + 0.5 - p.cy;
          let a = Math.atan2(qy, qx) - p.a0;
          a = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
          if (a > span + 0.02) continue;
          const c = clamp(hw + 0.5 - Math.abs(Math.hypot(qx, qy) - p.r), 0, 1);
          if (c > 0) put(x, y, c);
        }
      }
    }
    // objek berwarna menutup garis
    for (const o of track.objects || []) {
      if (o.shape !== 'circle' && o.shape !== 'hexagon') continue;
      if (o.ink === false) continue;
      const r = o.r, x0 = Math.max(0, Math.floor(o.x - r)), x1 = Math.min(W - 1, Math.ceil(o.x + r));
      const y0 = Math.max(0, Math.floor(o.y - r)), y1 = Math.min(H - 1, Math.ceil(o.y + r));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++)
        if (insideObject(o, x + 0.5, y + 0.5)) img[y * W + x] = 0;
    }
    return { w: W, h: H, img };
  }

  function insideObject(o, x, y) {
    const dx = x - o.x, dy = y - o.y;
    if (o.shape === 'circle') return dx * dx + dy * dy <= o.r * o.r;
    if (o.shape === 'hexagon') {  // titik sudut kiri-kanan (seperti gambar guidebook)
      const ax = Math.abs(dx), ay = Math.abs(dy), h = o.r * Math.sqrt(3) / 2;
      return ay <= h && ax <= o.r - ay / Math.sqrt(3);
    }
    return false;
  }

  function darknessAt(r, x, y) {  // bilinear
    const fx = x - 0.5, fy = y - 0.5, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
    const g = (i, j) => (i < 0 || j < 0 || i >= r.w || j >= r.h ? 0 : r.img[j * r.w + i]);
    return ((g(ix, iy) * (1 - tx) + g(ix + 1, iy) * tx) * (1 - ty) + (g(ix, iy + 1) * (1 - tx) + g(ix + 1, iy + 1) * tx) * ty) / 255;
  }

  // jarak titik ke garis terdekat (mm), untuk deteksi keluar jalur
  function distToLines(track, x, y) {
    let best = Infinity;
    for (const p of track.lines) {
      let d;
      if (p.t === 'seg') {
        const dx = p.x2 - p.x1, dy = p.y2 - p.y1, L2 = dx * dx + dy * dy;
        const t = clamp(((x - p.x1) * dx + (y - p.y1) * dy) / L2, 0, 1);
        d = Math.hypot(x - p.x1 - t * dx, y - p.y1 - t * dy);
      } else {
        let a = Math.atan2(y - p.cy, x - p.cx) - p.a0;
        a = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
        if (a <= p.a1 - p.a0) d = Math.abs(Math.hypot(x - p.cx, y - p.cy) - p.r);
        else {
          const e0 = [p.cx + p.r * Math.cos(p.a0), p.cy + p.r * Math.sin(p.a0)], e1 = [p.cx + p.r * Math.cos(p.a1), p.cy + p.r * Math.sin(p.a1)];
          d = Math.min(Math.hypot(x - e0[0], y - e0[1]), Math.hypot(x - e1[0], y - e1[1]));
        }
      }
      if (d < best) best = d;
    }
    return best;
  }

  // ------------------------------------------------------------------ robot simulasi (satu run)
  // susunan struct Snapshot di sim.cpp
  const SNAP = { time: 0, modeL: 8, dutyL: 12, modeR: 16, dutyR: 20, line: 24, routeIdx: 28, routeMsg: 32, progMsg: 36,
    corr: 40, values: 44 };

  class SimRun {
    // Buat lewat SimRun.create(): instance WebAssembly baru tiap run (semua keadaan library mulai dari nol).
    static async create(wasmModule, track, raster, programText, model, opts = {}) {
      const run = new SimRun(track, raster, model, opts);
      const imports = {
        env: {
          hw_tick: (mL, dL, mR, dR) => run._tick(mL, dL, mR, dR),
          hw_sensor: (i) => run._sensor(i),
          hw_enc: (s) => run.count[s],
          hw_vbat_mv: () => Math.round(run.m.vbat * 1000),
          hw_buzzer: (on) => { run.buzzer = !!on; if (opts.onBuzzer) opts.onBuzzer(!!on); },
          sim_suspend: () => run._suspend(),
        },
      };
      const inst = await WebAssembly.instantiate(wasmModule, imports);
      run._attach(inst.exports, programText);
      return run;
    }

    constructor(track, raster, model, opts) {
      this.track = track;
      this.raster = raster;
      this.m = Object.assign({}, MODEL_DEFAULT, model || {});
      this.opts = opts;
      this.rnd = mulberry32(this.m.seed >>> 0 || 1);
      this.x = track.start.x; this.y = track.start.y; this.a = track.start.a;
      this.v = [0, 0]; this.dist = [0, 0]; this.count = [0, 0];
      this.ticks = 0; this.buzzer = false;
      this.trail = [[this.x, this.y]];
      this.cp = 0; this.finishedAt = null; this.state = 'siap'; this.result = '';
      this.offSince = null;
      const n = 12;
      this.white = []; this.black = [];
      for (let i = 0; i < n; i++) {
        const k = 1 + this.m.sensorSpread * (2 * this.rnd() - 1), k2 = 1 + this.m.sensorSpread * (2 * this.rnd() - 1);
        this.white.push(this.m.sensorWhite * k);
        this.black.push(Math.min(4000, this.m.sensorBlack * k2));
      }
      this._cacheTick = -1; this._cache = new Float64Array(12);
    }

    _attach(x, programText) {
      this.x_ = x;
      x._initialize();
      const cp = x.sim_config(), dv = new DataView(x.memory.buffer);
      const f = (o) => dv.getFloat32(cp + o, true), i32 = (o) => dv.getInt32(cp + o, true);
      this.cfg = {
        wheelD: f(0), track: f(4), mmPerCount: f(8), lineW: f(12), motorMaxMmS: f(16),
        sensorCount: i32(20), cpr: i32(24), followHz: i32(28), sx: [], sy: [],
      };
      for (let k = 0; k < 12; k++) { this.cfg.sx.push(f(32 + 4 * k)); this.cfg.sy.push(f(80 + 4 * k)); }
      // kalibrasi awal = rentang lantai putih .. garis hitam tiap sensor (seperti robot yang sudah dikalibrasi)
      const cal = new Uint16Array(x.memory.buffer, x.sim_cal_in(), 24);
      for (let k = 0; k < 12; k++) { cal[k] = Math.round(this.white[k] + 20); cal[12 + k] = Math.round(this.black[k] - 20); }
      x.sim_init(this.opts.noPreload ? 0 : 1);
      // tulis + terjemahkan program
      const bytes = new TextEncoder().encode(programText);
      const size = x.sim_text_size();
      if (bytes.length >= size) { this.compileError = { line: 0, msg: 'program terlalu panjang' }; return; }
      const buf = new Uint8Array(x.memory.buffer, x.sim_text(), size);
      buf.set(bytes); buf[bytes.length] = 0;
      const errLine = x.sim_compile();
      this.compileError = errLine ? { line: errLine, msg: this._cstr(x.sim_error()) } : null;
      this.asyncPtr = x.sim_async_buf(); this.asyncSize = x.sim_async_size();
      this.snapPtr = x.sim_snapshot(); this.frameEndPtr = x.sim_frame_end();
      this.suspended = false; this.rewinding = false; this.done = false;
    }

    _cstr(p) {
      if (!p) return '';
      const mem = new Uint8Array(this.x_.memory.buffer);
      let e = p;
      while (mem[e]) e++;
      return new TextDecoder().decode(mem.subarray(p, e));
    }

    // ---- fisika (dipanggil WebAssembly tiap 500 us)
    _tick(mL, dL, mR, dR) {
      const m = this.m, dt = TICK_S, modes = [mL, mR], duty = [dL, dR];
      for (let s = 0; s < 2; s++) {
        let v = this.v[s];
        if (modes[s] === 1) {
          const V = (duty[s] / 255) * m.vbat, a = Math.abs(V);
          const gain = s === 1 ? m.gainR : 1;
          const target = a <= m.vDead ? 0 : Math.sign(V) * ((a - m.vDead) / (6 - m.vDead)) * m.vMaxMmS * gain;
          v += (target - v) * Math.min(1, dt / (m.tauMs / 1000));
        } else {
          v += (0 - v) * Math.min(1, dt / ((modes[s] === 2 ? m.tauBrakeMs : m.tauCoastMs) / 1000));
        }
        this.v[s] = v;
        this.dist[s] += v * dt;
        this.count[s] = Math.floor(this.dist[s] / this.cfg.mmPerCount);
      }
      const vc = (this.v[0] + this.v[1]) / 2, w = (this.v[1] - this.v[0]) / this.cfg.track;
      const am = this.a + (w * dt) / 2;
      this.x += vc * Math.cos(am) * dt;
      this.y += vc * Math.sin(am) * dt;
      this.a += w * dt;
      this.ticks++;
      if (this.ticks % 40 === 0) this.trail.push([this.x, this.y]);
    }

    sensorPos(k) {
      const c = Math.cos(this.a), s = Math.sin(this.a), fy = this.cfg.sy[k], fx = this.cfg.sx[k];
      return [this.x + fy * c + fx * s, this.y + fy * s - fx * c];  // kanan robot = (sin a, -cos a)
    }

    // darkness 0..1 di bawah sensor k (rata-rata daerah baca)
    sensorDark(k) {
      if (this._cacheTick !== this.ticks) { this._cacheTick = this.ticks; this._cache.fill(-1); }
      if (this._cache[k] >= 0) return this._cache[k];
      const [px, py] = this.sensorPos(k), r = this.m.sensorRadiusMm;
      let sum = darknessAt(this.raster, px, py) * 2, n = 2;
      for (let q = 0; q < 6; q++) {
        const t = (q * Math.PI) / 3;
        sum += darknessAt(this.raster, px + r * Math.cos(t), py + r * Math.sin(t)); n++;
      }
      return (this._cache[k] = sum / n);
    }

    _sensor(k) {
      const d = this.sensorDark(k);
      const raw = this.white[k] + (this.black[k] - this.white[k]) * d + this.m.sensorNoise * gauss(this.rnd);
      return clamp(Math.round(raw), 0, 4095);
    }

    // ---- Asyncify
    _suspend() {
      const x = this.x_;
      if (this.rewinding) { x.asyncify_stop_rewind(); this.rewinding = false; return; }
      const u32 = new Uint32Array(x.memory.buffer);
      u32[this.asyncPtr >> 2] = this.asyncPtr + 8;
      u32[(this.asyncPtr >> 2) + 1] = this.asyncPtr + this.asyncSize;
      x.asyncify_start_unwind(this.asyncPtr);
    }

    // Jalankan sampai jam simulasi maju budgetUs. Return keadaan: 'jalan', 'selesai', 'gagal', 'finish', ...
    step(budgetUs) {
      if (this.done || this.compileError) return this.state;
      const x = this.x_;
      const fe = new Float64Array(x.memory.buffer, this.frameEndPtr, 1);
      fe[0] = this.timeUs() + budgetUs;
      if (this.suspended) { x.asyncify_start_rewind(this.asyncPtr); this.rewinding = true; }
      this.state = 'jalan';
      const r = x.sim_run();
      if (x.asyncify_get_state() === 1) {
        x.asyncify_stop_unwind();
        this.suspended = true;
      } else {
        this.suspended = false;
        this._end(r ? 'selesai' : 'gagal', this._cstr(x.sim_message()));
        return this.state;
      }
      this._judge();
      return this.state;
    }

    _end(state, msg) {
      this.done = true;
      this.state = state;
      this.result = msg;
      this.endTimeS = this.timeUs() / 1e6;
    }

    // aturan arena: finish, keluar arena / jalur, batas waktu
    _judge() {
      const t = this.timeUs() / 1e6, tr = this.track;
      const nose = this.nose();
      if (tr.checkpoints && this.cp < tr.checkpoints.length) {
        const c = tr.checkpoints[this.cp];
        if (Math.hypot(nose[0] - c.x, nose[1] - c.y) <= c.r) this.cp++;
      } else if (tr.finish && Math.hypot(nose[0] - tr.finish.x, nose[1] - tr.finish.y) <= tr.finish.r) {
        this._end('finish', 'FINISH');
        this.finishedAt = t;
        return;
      }
      if (this.x < -60 || this.y < -60 || this.x > tr.w + 60 || this.y > tr.h + 60) {
        this._end('keluar', 'Keluar arena');
        return;
      }
      const off = distToLines(tr, nose[0], nose[1]) > 150 && distToLines(tr, this.x, this.y) > 150;
      if (off) {
        if (this.offSince === null) this.offSince = t;
        else if (t - this.offSince > 1.0) { this._end('keluar', 'Keluar jalur (di lomba: retry dari start)'); return; }
      } else this.offSince = null;
      if (t >= MATCH_LIMIT_S) this._end('waktu', 'Waktu habis (5 menit)');
    }

    nose() {  // titik tengah barisan sensor
      const c = Math.cos(this.a), s = Math.sin(this.a), fy = 126;
      return [this.x + fy * c, this.y + fy * s];
    }

    snap() {
      const dv = new DataView(this.x_.memory.buffer), p = this.snapPtr;
      const o = {
        timeUs: dv.getFloat64(p + SNAP.time, true),
        modeL: dv.getInt32(p + SNAP.modeL, true), dutyL: dv.getInt32(p + SNAP.dutyL, true),
        modeR: dv.getInt32(p + SNAP.modeR, true), dutyR: dv.getInt32(p + SNAP.dutyR, true),
        line: dv.getInt32(p + SNAP.line, true), routeIdx: dv.getInt32(p + SNAP.routeIdx, true),
        routeMsg: dv.getUint32(p + SNAP.routeMsg, true), progMsg: dv.getUint32(p + SNAP.progMsg, true),
        corr: dv.getInt32(p + SNAP.corr, true), values: [],
      };
      for (let k = 0; k < 12; k++) o.values.push(dv.getUint16(p + SNAP.values + 2 * k, true));
      return o;
    }

    timeUs() { return new DataView(this.x_.memory.buffer).getFloat64(this.snapPtr + SNAP.time, true); }
    routeMessage() { return this._cstr(this.snap().routeMsg); }

    // objek arena di bawah depan robot (untuk laporan hasil)
    objectAtNose() {
      const [nx, ny] = this.nose();
      for (const o of this.track.objects || []) {
        if (o.shape !== 'circle' && o.shape !== 'hexagon') continue;
        if (o.target ? Math.hypot(this.x - o.x, this.y - o.y) <= Math.max(o.r, 60) : insideObject(o, nx, ny)) return o;
      }
      return null;
    }
  }

  // ------------------------------------------------------------------ program teks <-> keterangan
  const TRIG_TEXT = { simpang: 'ada persimpangan', kiri: 'ada cabang kiri', kanan: 'ada cabang kanan', dua: 'ada cabang kiri & kanan', ujung: 'garis habis', langsung: 'langsung' };
  const ACT_TEXT = { lurus: 'lurus', kiri: 'belok kiri', kanan: 'belok kanan', balik: 'putar balik', berhenti: 'berhenti' };

  const api = { MODEL_DEFAULT, TRACKS, MATCH_LIMIT_S, rasterize, darknessAt, distToLines, insideObject, SimRun, TRIG_TEXT, ACT_TEXT };
  global.LFM = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
