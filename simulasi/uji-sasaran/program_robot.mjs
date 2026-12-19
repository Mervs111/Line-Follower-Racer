// program_robot.mjs — membuat 10 program rute grid 4x4 dan program kecepatan untuk diuji di ROBOT (sasaran 2-6), lalu
// mencobanya dulu di simulator. Pakai: python bangun.py, lalu node program_robot.mjs [pwm rute]
import fs from 'node:fs';
await import('../simulator-web/dunia.js');
const L = globalThis.LFM, mod = await WebAssembly.compile(fs.readFileSync(new URL('./build/sim.wasm', import.meta.url)));
const T = (id) => L.TRACKS.find((t) => t.id === id);
const A = ['lurus', 'kiri', 'kanan', 'balik', 'berhenti'], TR = ['simpang', 'kiri', 'kanan', 'dua', 'ujung', 'langsung'];
const ARAH = ['timur', 'utara', 'barat', 'selatan'], dx = [1, 0, -1, 0], dy = [0, 1, 0, -1];
const P = [[0,0,0,3,3],[0,0,1,3,3],[3,0,1,0,3],[0,3,0,3,0],[3,3,2,0,0],[1,0,1,3,2],[0,1,0,3,3],[2,0,2,0,3],[3,1,1,0,2],[0,0,0,2,3]];
const jarak = (r) => r.trail.reduce((s, p, i, a) => (i ? s + Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) : 0), 0);
async function jalan(tr, ras, teks, m) {
  const r = await L.SimRun.create(mod, tr, ras, teks, m);
  if (r.compileError) throw Error(JSON.stringify(r.compileError));
  while (!r.done) r.step(1000);
  return r;
}
const pwm = Number(process.argv[2] || 65);
{
  const tr = T('grid'), ras = L.rasterize(tr, 20);
  let simpang = 0;
  for (const [i, [sx, sy, h, gx, gy]] of P.entries()) {
    const c = await L.SimRun.create(mod, tr, ras, 'berhenti', {}), n = c.x_.sim_plan(4, 4, sx, sy, h, gx, gy);
    const st = new Int32Array(c.x_.memory.buffer, c.x_.sim_async_buf(), 2 * n), b = [];
    for (let k = 0; k < n; k++) b.push(`indeks ${TR[st[2 * k]]} ${A[st[2 * k + 1]]} ${pwm} 80`);
    const teks = `pid 0.07 3.5\n${b.join('\n')}`;
    const mulai = { x: 300 + 300 * sx + 20 * dx[h], y: 300 + 300 * sy + 20 * dy[h], a: (h * Math.PI) / 2 };
    let ok = 0, maks = 0, t = 0;
    for (let s = 1; s <= 5; s++) {
      const r = await jalan({ ...tr, start: mulai, objects: [] }, ras, teks, { seed: s, sensorNoise: 40 });
      const e = Math.hypot(r.x - 300 - 300 * gx, r.y - 300 - 300 * gy);
      if (r.state === 'selesai' && e < 150) ok++;
      maks = Math.max(maks, e); t = r.endTimeS;
    }
    simpang += n;
    console.log(`RUTE ${i + 1} (${sx},${sy}) ${ARAH[h]} -> (${gx},${gy}) simpang ${n} sim ${ok}/5 maks ${maks.toFixed(1)} mm ${t.toFixed(1)} s\n${teks}\n`);
  }
  console.log('jumlah simpang', simpang);
}
console.log('KECEPATAN (lurus, termasuk mulai dari diam sampai program selesai)');
for (const mm of [1400, 2000, 3000]) for (const p of [65, 150, 180, 200, 220, 240]) {
  const panjang = mm + 400, tr = { ...T('uji'), h: panjang + 300, lines: [{ t: 'seg', x1: 600, y1: 150, x2: 600, y2: 150 + panjang }], objects: [] };
  const ras = L.rasterize(tr, 20), t = [], v = [];
  for (let s = 1; s <= 3; s++) {
    const r = await jalan(tr, ras, `pid 0.07 3.5\nikuti ${p} ${mm}\nberhenti`, { seed: s, sensorNoise: 40 });
    t.push(r.endTimeS); v.push(jarak(r) / 1000 / r.endTimeS);
    if (r.state !== 'selesai') console.log('  ', mm, p, r.state, r.result);
  }
  console.log(`${mm} mm PWM ${p}: ${t[0].toFixed(2)} s, ${Math.min(...v).toFixed(3)} m/s`);
}
process.exit(0);
