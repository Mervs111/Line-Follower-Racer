// uji_halus.mjs — membandingkan penghalus PID (saringan D + zona mati) di simulator: library asli, lintasan oval,
// beberapa tingkat derau sensor. Pakai sesudah bangun.py:  node uji_halus.mjs
// Kolom: selesai = putaran yang sampai finish dari jumlah percobaan; simpang = jarak tengah deret sensor ke garis
// (rata-rata kuadrat dan terbesar, mm); sentakan = perubahan selisih PWM kiri-kanan tiap 1 ms (rata-rata kuadrat).
import fs from 'node:fs';
import './dunia.js';

const LFM = globalThis.LFM;
const mod = await WebAssembly.compile(fs.readFileSync(new URL('./build/sim.wasm', import.meta.url)));
const tr = LFM.TRACKS.find((t) => t.id === 'oval');
const raster = LFM.rasterize(tr, 20);
const SEED = [1, 2, 3, 4, 5];
const PID = [['0.07 3.5', 65], ['0.07 3.5', 120], ['0.035 2.5', 65], ['0.07 3.5', 200]];
const HALUS = process.argv[2] ? process.argv.slice(2).map((a) => a.split(',').map(Number)) : [[0, 0], [10, 0], [0, 15], [10, 15]];

// jarak titik ke garis tengah oval (2 ruas lurus y = 200 / 1000, x 600..1800, 2 setengah lingkaran r 400)
function jarak(x, y) {
  if (x < 600) return Math.abs(Math.hypot(x - 600, y - 600) - 400);
  if (x > 1800) return Math.abs(Math.hypot(x - 1800, y - 600) - 400);
  return Math.min(Math.abs(y - 200), Math.abs(y - 1000));
}

async function coba(pid, spd, derau, [ms, zona], seed) {
  const run = await LFM.SimRun.create(mod, tr, raster, `pid ${pid}\nikuti ${spd} 6000\nberhenti`, { sensorNoise: derau, seed });
  run.x_.sim_smooth(ms, zona);
  let last = 0, n = 0, jit = 0, sim = 0, m = 0, maks = 0;
  const tick = run._tick.bind(run);
  run._tick = (mL, dL, mR, dR) => {
    if (run.ticks % 2 === 0) {
      const beda = (mL === 1 ? dL : 0) - (mR === 1 ? dR : 0);
      jit += (beda - last) ** 2; last = beda; n++;
      const e = jarak(run.x + 126 * Math.cos(run.a), run.y + 126 * Math.sin(run.a));
      sim += e * e; m++; if (e > maks) maks = e;
    }
    tick(mL, dL, mR, dR);
  };
  let f = 0;
  while (!run.done && f++ < 20000) run.step(16667 * 4);
  return { ok: run.state === 'finish', t: run.endTimeS, jit: Math.sqrt(jit / n), sim: Math.sqrt(sim / m), maks };
}

console.log('Kp Kd        PWM  derau | saring zona | selesai  waktu  simpang rms/maks (mm)  sentakan (PWM/ms)');
for (const [pid, spd] of PID) for (const derau of [15, 40, 100]) for (const h of HALUS) {
  const r = [];
  for (const s of SEED) r.push(await coba(pid, spd, derau, h, s));
  const rata = (k) => r.reduce((a, x) => a + (x[k] || 0), 0) / r.length;
  console.log(`${pid.padEnd(10)} ${String(spd).padStart(4)} ${String(derau).padStart(6)} | ${String(h[0]).padStart(6)} ${String(h[1]).padStart(4)} |` +
    ` ${r.filter((x) => x.ok).length}/${r.length}  ${rata('t').toFixed(2).padStart(7)}  ${rata('sim').toFixed(2).padStart(7)} / ${Math.max(...r.map((x) => x.maks)).toFixed(2).padEnd(6)}` +
    `  ${rata('jit').toFixed(1).padStart(8)}`);
}
