// uji_berhenti.mjs — sasaran 7 (berhenti <= 500 ms sesudah garis hilang) dan 8 (motor mati di bawah 3,2 V per sel) di
// simulator: library asli, fisika model. Pakai: python bangun.py, lalu node uji_berhenti.mjs
import fs from 'node:fs';
await import('../simulator-web/dunia.js');
const L = globalThis.LFM, mod = await WebAssembly.compile(fs.readFileSync(new URL('./build/sim.wasm', import.meta.url)));
const T = (id) => L.TRACKS.find((t) => t.id === id);
let gagal = 0;
const cek = (ok, teks) => { if (!ok) gagal++; console.log(ok ? 'LULUS' : 'GAGAL', teks); };
const diam = (r) => Math.abs(r.v[0]) < 5 && Math.abs(r.v[1]) < 5;

// ---- sasaran 7: garis lurus yang ujungnya putus; waktu dari PERTAMA kali tidak ada sensor di atas garis sampai kedua roda
// < 5 mm/s (hitungan tidak diulang walau robot berputar dan menemukan garisnya lagi)
{
  const tr = { ...T('uji'), h: 3600, lines: [{ t: 'seg', x1: 600, y1: 150, x2: 600, y2: 2400 }], objects: [] }, ras = L.rasterize(tr, 20);
  for (const [nama, teks] of [['ikuti', (p) => `ikuti ${p} 9000`], ['ikuti_ms', (p) => `ikuti_ms ${p} 60000`], ['rute', (p) => `indeks simpang berhenti ${p} 0`]])
    for (const ms of [1500, 350]) for (const p of [65, 120, 200, 255]) {
      const w = [];
      for (let s = 1; s <= 5; s++) {
        const r = await L.SimRun.create(mod, tr, ras, `pid 0.07 3.5\n${teks(p)}\nberhenti`, { seed: s, sensorNoise: 40 });
        r.x_.sim_lost(ms);
        r._judge = () => {};  // tanpa aturan arena, yang menghentikan hanya program robot
        let hilang = 0, henti = 0;
        const tick = r._tick.bind(r);
        r._tick = (...a) => {
          tick(...a);
          let ada = false;
          for (let k = 0; k < 12 && !ada; k++) ada = r.sensorDark(k) > 0.02;
          const t = r.ticks * 0.5;  // ms; jam program berhenti begitu program selesai, hitungan fisika tidak
          if (!ada && !hilang) hilang = t;
          if (hilang && !henti && diam(r)) henti = t;
          if (hilang && henti && !diam(r)) henti = 0;
        };
        for (let f = 0; !r.done && f < 30000; f++) r.step(2000);
        for (let k = 0; k < 600 && !(hilang && henti); k++) r._tick(2, 0, 2, 0);  // program selesai = rem, tunggu roda diam
        if (!hilang || !henti) { cek(false, `${nama} PWM ${p}: hilang ${hilang} henti ${henti} ${r.state} ${r.result}`); continue; }
        w.push(henti - hilang);
      }
      const maks = Math.max(...w);
      const t = `${nama} PWM ${p}, batas ${ms} ms: diam ${Math.min(...w).toFixed(0)}-${maks.toFixed(0)} ms sesudah garis hilang`;
      if (ms === 350) cek(maks <= 500 && Math.min(...w) >= 340, t); else console.log('  lama', t);
    }
}
// ---- apakah batas pendek membuat robot berhenti padahal garisnya masih bisa ditemukan lagi?
for (const id of ['oval', 'kotak', 'grid', 'iarc']) {
  const tr = T(id), ras = L.rasterize(tr, 20);
  for (const [i, ex] of tr.examples.entries()) {
    const hasil = {};
    for (const ms of [1500, 350]) {
      hasil[ms] = 0;
      for (const p of [65, 120, 200]) for (let s = 1; s <= 3; s++) {
        const teks = ex.text.replace(/^(ikuti \d+|ikuti) ?.*$/gm, (b) => b.replace(/^ikuti \d+/, `ikuti ${p}`)).replace(/^(indeks \S+ \S+) \d+/gm, `$1 ${p}`);
        const r = await L.SimRun.create(mod, tr, ras, teks, { seed: s, sensorNoise: 40 });
        r.x_.sim_lost(ms);
        let f = 0;
        while (!r.done && f++ < 200000) r.step(4000);
        if (r.state === 'finish' || r.state === 'selesai') hasil[ms]++;
      }
    }
    cek(hasil[350] >= hasil[1500], `${id}/${i} "${ex.name}" PWM 65/120/200: sampai ${hasil[1500]}/9 (1500 ms), ${hasil[350]}/9 (350 ms)`);
  }
}
// ---- tikungan siku tanpa cabang (garis L): robot melewati sudut, garis hilang sebentar, lalu berputar mencarinya
{
  const tr = { ...T('uji'), w: 3000, h: 3000, objects: [], start: { x: 600, y: 350, a: Math.PI / 2 },
    lines: [[600, 150, 600, 1200], [600, 1200, 1700, 1200], [1700, 1200, 1700, 2300], [1700, 2300, 600, 2300]].map(([x1, y1, x2, y2]) => ({ t: 'seg', x1, y1, x2, y2 })) };
  const ras = L.rasterize(tr, 20);
  for (const p of [65, 90, 120, 160, 200]) {
    const ok = {};
    let lama = 0;
    for (const ms of [1500, 500, 400, 350, 300, 250]) {
      ok[ms] = 0;
      for (let s = 1; s <= 5; s++) {
        const r = await L.SimRun.create(mod, tr, ras, `pid 0.07 3.5\nikuti_ms ${p} 60000`, { seed: s, sensorNoise: 40 });
        r.x_.sim_lost(ms); r._judge = () => {};
        let t0 = 0, sampai = false;
        const tick = r._tick.bind(r);
        r._tick = (...a) => {
          tick(...a);
          if (sampai) return;
          let ada = false;
          for (let k = 0; k < 12 && !ada; k++) ada = r.sensorDark(k) > 0.02;
          if (ada) { if (t0 && ms === 1500) lama = Math.max(lama, r.ticks * 0.5 - t0); t0 = 0; } else if (!t0) t0 = r.ticks * 0.5;
          if (r.y > 2200 && r.x < 1000) sampai = true;
        };
        for (let f = 0; !r.done && !sampai && f < 30000; f++) r.step(5000);
        if (sampai) ok[ms]++;
      }
    }
    cek(ok[350] >= ok[1500], `3 tikungan siku PWM ${p}: garis hilang terlama ${lama.toFixed(0)} ms, lolos ` + Object.entries(ok).reverse().map(([k, v]) => `${v}/5 (${k} ms)`).join(', '));
  }
}
// ---- garis putus 3 cm: kehilangan sesaat tidak boleh langsung menghentikan robot (sebelum 19/12 hanya 21 dari 40 yang lewat,
// karena millis() | 1 meluap di milidetik genap). PWM 65 tidak diuji: robot berbelok dulu dan tidak bertemu garis lagi.
{
  const tr = { ...T('uji'), h: 3600, objects: [], lines: [[150, 1000], [1030, 2600]].map(([y1, y2]) => ({ t: 'seg', x1: 600, y1, x2: 600, y2 })) };
  const ras = L.rasterize(tr, 20);
  for (const p of [120, 200]) {
    let ok = 0;
    for (let s = 1; s <= 40; s++) {
      const r = await L.SimRun.create(mod, tr, ras, `pid 0.07 3.5\nikuti_ms ${p} 60000`, { seed: s, sensorNoise: 40 });
      r._judge = () => {}; r.y = 250 + s * 0.7;
      for (let k = 0; !r.done && r.y < 1500 && k < 9000; k++) r.step(5000);
      if (r.y >= 1500) ok++;
    }
    cek(ok === 40, `garis putus 3 cm, PWM ${p}: lewat ${ok}/40`);
  }
}
// ---- sasaran 8: tegangan diturunkan 0,1 V tiap detik selama motor berputar
const tr = { ...T('uji'), objects: [] }, ras = L.rasterize(tr, 20);
async function turun(prog, trim, bacaan) {
  const r = await L.SimRun.create(mod, tr, ras, prog, { vbat: 8.0 });
  r.m.vbat = 8.0 * bacaan;
  r.x_.sim_trim(trim);
  let asli = 8.0, mati = 0;
  const tick = r._tick.bind(r);
  r._tick = (mL, dL, mR, dR) => {
    const jalan = (mL === 1 && dL) || (mR === 1 && dR);
    if (!jalan && r.ticks > 2000 && !mati) mati = asli;
    tick(mL, dL, mR, dR);
    asli = 8.0 - Math.floor(r.timeUs() / 1e6) * 0.1;
    r.m.vbat = asli * bacaan;
    r.x = 600; r.y = 900; r.a = Math.PI / 2;  // roda diangkat
  };
  while (!r.done) r.step(5000);
  return { mati: mati || asli, pesan: r.result, r };  // program langsung selesai begitu motor dimatikan
}
for (const [nama, prog] of [['motor terus', 'motor 100 100 60000'], ['ikuti garis', 'ikuti_ms 120 60000'], ['rute', 'indeks ujung berhenti 120 0']]) {
  const h = await turun(prog, 1, 1);
  cek(h.mati < 6.45 && h.mati >= 6.25 && /baterai/.test(h.pesan), `${nama}: motor mati di ${h.mati.toFixed(1)} V, pesan "${h.pesan}"`);
}
for (const [b, t] of [[0.95, 1], [0.95, 1 / 0.95], [1.05, 1], [1.05, 1 / 1.05]]) {
  const h = await turun('motor 100 100 60000', t, b);
  const k = t !== 1;
  const s = `ADC meleset ${((b - 1) * 100).toFixed(0)}% ${k ? 'sesudah bat <volt>' : 'tanpa koreksi'}: mati di ${h.mati.toFixed(1)} V`;
  if (k) cek(h.mati < 6.45 && h.mati >= 6.25, s); else console.log('  info ', s);
}
{  // turun sesaat 300 ms tidak mematikan motor
  const r = await L.SimRun.create(mod, tr, ras, 'motor 100 100 5000', { vbat: 7.4 });
  const tick = r._tick.bind(r);
  r._tick = (...a) => { tick(...a); const t = r.timeUs() / 1e6; r.m.vbat = t > 2 && t < 2.3 ? 6.0 : 7.4; r.x = 600; r.y = 900; };
  while (!r.done) r.step(5000);
  cek(r.state === 'selesai', `turun ke 6,0 V selama 0,3 s: ${r.state}`);
}
{  // sesudah mati: 6,7 V belum boleh jalan, 7,2 V boleh
  const h = await turun('motor 100 100 60000', 1, 1), r = h.r;
  for (const [v, mau] of [[6.7, 'gagal'], [7.2, 'selesai']]) {
    const tick = Object.getPrototypeOf(r)._tick.bind(r);
    r._tick = (...a) => { tick(...a); r.m.vbat = v; r.x = 600; r.y = 900; };
    r.m.vbat = v;
    const b = new TextEncoder().encode('tunggu 1500\nmotor 100 100 500');
    const buf = new Uint8Array(r.x_.memory.buffer, r.x_.sim_text(), r.x_.sim_text_size());
    buf.set(b); buf[b.length] = 0;
    r.x_.sim_compile();
    // ulang beberapa kali: di robot loop() terus membaca baterai, di simulator waktu hanya jalan selama program
    for (let k = 0; k < 60; k++) {
      r.done = false; r.suspended = false; r.rewinding = false;
      while (!r.done) r.step(5000);
    }
    cek(r.state === mau, `naik lagi ke ${v} V: program ${r.state} "${r.result}"`);
  }
}
console.log(gagal ? `${gagal} GAGAL` : 'semua lulus');
process.exit(gagal ? 1 : 0);
