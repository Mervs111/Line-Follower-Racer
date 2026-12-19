// Uji penyesuaian otomatis saat mulai (adaptStart): kalibrasi disimpan di satu cahaya, robot jalan di cahaya lain.
// Pakai: python bangun.py, lalu node uji_sesuai.mjs. Perubahan cahaya di bawah adalah model (angka mentah), bukan hasil ukur robot.
import fs from 'node:fs';
const D = new URL('.', import.meta.url);
await import(new URL('../simulator-web/dunia.js', D));
const L = globalThis.LFM, mod = await WebAssembly.compile(fs.readFileSync(new URL('build/sim.wasm', D)));
const KODE = ['belum', 'OK', 'mati', 'garis putih', 'belum kalibrasi', 'goyang', 'garis tidak jelas', 'gelap di luar garis'];
let gagal = 0;
const cek = (ok, t) => { console.log((ok ? 'LULUS ' : 'GAGAL ') + t); if (!ok) gagal++; };

const semua = (f) => (r) => { for (let i = 0; i < 12; i++) [r.white[i], r.black[i]] = f(r.white[i], r.black[i], i); };
const CAHAYA = {
  'sama dengan saat kalibrasi': () => {},
  'lebih terang (senter)': semua((w, b) => [w * 0.4, b * 0.6]),
  'lebih redup': semua((w, b) => [w + 900, Math.min(4050, b + 400)]),
  'jauh lebih redup': semua((w, b) => [w + 1700, Math.min(4050, b + 600)]),
  'terang di satu sisi': semua((w, b, i) => [w + 110 * i, b + 40 * i]),
  'hitam tersimpan terlalu tinggi': semua((w, b) => [w, b * 0.55]),
};
async function jalan(id, no, ubah, adapt, seed) {
  const tr = L.TRACKS.find((t) => t.id === id), ras = L.rasterize(tr, 20);
  const r = await L.SimRun.create(mod, tr, ras, tr.examples[no].text, { seed, sensorNoise: 40 });
  r.x_.sim_adapt(adapt); ubah(r);
  let f = 0; while (!r.done && f++ < 12000) r.step(5000);
  const t = (tr.objects || []).find((q) => q.target);
  const ok = id === 'grid' ? r.state === 'selesai' && Math.hypot(r.x - t.x, r.y - t.y) < 60 : r.state === 'finish';
  const a = r.x_.sim_adapted();
  return { ok, kode: KODE[a & 255], odd: a >> 8, r };
}
for (const [nama, ubah] of Object.entries(CAHAYA)) for (const id of ['oval', 'kotak', 'grid']) {
  const n = [0, 0], kode = {};
  for (let s = 1; s <= 10; s++) for (const a of [0, 1]) {
    const h = await jalan(id, 0, ubah, a, s);
    if (h.ok) n[a]++;
    if (a) kode[h.kode] = (kode[h.kode] || 0) + 1;
  }
  cek(n[1] === 10, `${nama}, ${id}: tanpa ${n[0]}/10, dengan penyesuaian ${n[1]}/10 ${JSON.stringify(kode)}`);
}
// ---- robot ditaruh sembarangan: geser -40..40 mm, miring -25..25 derajat, di garis lurus, di simpang, dan di luar garis.
// Kalau hasilnya OK, putih murni wajib terbaca < 150 (tidak ikut posisi) dan hitam murni > 600 (ambang 500) di tiap sensor.
// Pengecualian: garis lebih dari 24 mm dari tengah deret sensor. Di situ satu sisi tidak punya lantai untuk diukur, jadi syaratnya: tidak lebih buruk
// daripada kalibrasi tersimpan.
async function taruh(nama, x, y, a, ubah, rusak, seed, tanpa) {
  const tr = { ...L.TRACKS.find((t) => t.id === 'uji') }, ras = raster ||= L.rasterize(tr, 20);
  const r = await L.SimRun.create(mod, tr, ras, 'berhenti', { seed, sensorNoise: 40 });
  r._judge = () => {}; ubah(r); r.x = x; r.y = y; r.a = a;
  const asli = r._sensor.bind(r); let muka = null;
  r._sensor = (k) => (muka ? muka[k] + 40 * (r.rnd() - 0.5) : rusak ? rusak(k, asli) : asli(k));
  if (tanpa) r.x_.sim_adapt(0);
  const a8 = r.x_.sim_adaptnow(), hasil = { kode: KODE[a8 & 255], odd: a8 >> 8, putih: 0, hitam: 1000 };
  if ((a8 & 255) !== 1 && !tanpa) return hasil;
  for (const w of [true, false]) {
    muka = w ? r.white : r.black;
    for (let n = 0; n < 4; n++) for (let i = 0; i < 12; i++) {
      const v = r.x_.sim_val(i);
      if (n < 3 || (rusak && rusak.mati === i)) continue;
      if (w) hasil.putih = Math.max(hasil.putih, v); else hasil.hitam = Math.min(hasil.hitam, v);
    }
  }
  return hasil;
}
let raster = null;
for (const [nama, ubah] of Object.entries(CAHAYA)) {
  const kode = {}, tepi = []; let putih = 0, hitam = 1000, buruk = 0, n = 0;
  for (let d = -40; d <= 40; d += 4) for (const m of [-25, -10, 0, 10, 25]) {
    const h = await taruh(nama, 600 + d, 900, Math.PI / 2 + m * Math.PI / 180, ubah, null, ++n);
    kode[h.kode] = (kode[h.kode] || 0) + 1;
    putih = Math.max(putih, h.putih); hitam = Math.min(hitam, h.hitam);
    if (h.putih < 150 && h.hitam > 600) continue;
    const t = await taruh(nama, 600 + d, 900, Math.PI / 2 + m * Math.PI / 180, ubah, null, n, true);
    tepi.push(`${d}/${m}: putih ${t.putih} -> ${h.putih}, hitam ${t.hitam} -> ${h.hitam}`);
    const q = m * Math.PI / 180, geser = Math.abs(d - 126 * Math.sin(q)) / Math.cos(q);  // di sensor, 126 mm di depan poros roda
    if (geser <= 24 || h.putih > t.putih || h.hitam < Math.min(600, t.hitam)) buruk++;
  }
  if (tepi.length) console.log('  di pinggir (geser mm / miring, tanpa -> dengan): ' + tepi.join(' | '));
  cek(!buruk, `${nama}, ditaruh sembarangan ${n}x: putih maks ${putih}, hitam min ${hitam}, salah ${buruk} ${JSON.stringify(kode)}`);
}
{
  const lurus = Math.PI / 2, biasa = () => {}, T = L.TRACKS.find((t) => t.id === 'uji');
  const seb = {}; let buruk = 0, n = 0;
  for (let y = 1560; y <= 1800; y += 4) {  // mendekati simpang T (garis melintang y 1800)
    const h = await taruh('', 600, y, lurus, CAHAYA['lebih redup'], null, ++n);
    seb[h.kode] = (seb[h.kode] || 0) + 1; if (h.putih >= 150 || h.hitam <= 600) buruk++;
  }
  cek(!buruk, `di sekitar simpang T ${n}x: salah ${buruk} ${JSON.stringify(seb)}`);
  let h = await taruh('', 900, 900, lurus, biasa, null, 1); cek(h.kode !== 'OK', `di luar garis: ${h.kode}`);
  h = await taruh('', 600, 900, lurus, biasa, (k, f) => (k === 0 ? 3300 : f(k)), 1); cek(h.odd === 1, `S1 gelap terus: ${h.kode}, sensor ${h.odd}`);
  h = await taruh('', 900, 900, lurus, biasa, (k, f) => (k === 0 ? 3300 : f(k)), 1); cek(h.kode !== 'OK', `S1 gelap, tanpa garis: ${h.kode}`);
  const mati2 = Object.assign((k, f) => (k === 2 ? 0 : f(k)), { mati: 2 });
  h = await taruh('', 600, 900, lurus, biasa, mati2, 1); cek(h.kode === 'OK' && h.putih < 150 && h.hitam > 600, `S3 macet di 0: ${h.kode}, putih ${h.putih}, hitam ${h.hitam}`);
  let g = 0; const goyang = Object.assign((k, f) => (k === 9 ? (g = (g * 5 + 3) % 4096) : f(k)), { mati: 9 });
  h = await taruh('', 600, 900, lurus, biasa, goyang, 1); cek(h.kode === 'OK' && h.putih < 150 && h.hitam > 600, `S10 loncat-loncat: ${h.kode}, putih ${h.putih}, hitam ${h.hitam}`);
  h = await taruh('', 600, 900, lurus, biasa, () => (g = (g * 5 + 3) % 4096), 1); cek(h.kode === 'goyang', `semua loncat-loncat: ${h.kode}`);
}
console.log(gagal ? gagal + ' gagal' : 'semua lulus');
process.exitCode = gagal ? 1 : 0;
