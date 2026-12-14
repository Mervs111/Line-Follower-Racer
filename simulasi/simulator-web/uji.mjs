// uji.mjs — uji simulator tanpa browser: jalankan contoh program tiap lintasan dengan library asli (build/sim.wasm)
// dan cek hasilnya. Pakai: node uji.mjs [build/sim.wasm]
import fs from 'node:fs';
import './dunia.js';

const LFM = globalThis.LFM;
const wasmPath = process.argv[2] || new URL('./build/sim.wasm', import.meta.url);
const mod = await WebAssembly.compile(fs.readFileSync(wasmPath));

// hasil yang diharapkan per contoh (nama lintasan / nomor contoh)
const EXPECT = {
  'oval/0': (r) => r.state === 'finish',
  'oval/1': (r) => r.state === 'finish',
  'kotak/0': (r) => r.state === 'finish',
  'grid/0': (r) => r.state === 'selesai' && r.errT < 30,
  'iarc/0': (r) => r.state === 'selesai' && /10 poin \(merah\)/.test(r.obj || ''),
  'iarc/1': (r) => r.state === 'selesai' && /hexagon/.test(r.obj || ''),
  'uji/0': (r, run) => r.state === 'selesai' && Math.abs(run.y - 1250) < 40,
  'uji/1': (r, run) => r.state === 'selesai' && Math.abs(run.y - 1800) < 30,
  'uji/2': (r, run) => r.state === 'selesai' && run.x < 400 && Math.abs(run.y - 1800) < 30,
  'uji/3': (r, run) => r.state === 'selesai' && Math.abs(run.y - 750) < 40,
};

let fail = 0;
for (const tr of LFM.TRACKS) {
  const raster = LFM.rasterize(tr, 20);
  for (const [i, ex] of tr.examples.entries()) {
    const t0 = performance.now();
    const run = await LFM.SimRun.create(mod, tr, raster, ex.text, {});
    if (run.compileError) { console.log(`${tr.id}/${i} kompilasi gagal: ${run.compileError.msg}`); fail++; continue; }
    let frames = 0;
    while (!run.done && frames < 20000) { run.step(16667 * 4); frames++; }
    const o = run.objectAtNose();
    const tgt = (tr.objects || []).find((q) => q.target);
    const r = { state: run.state, obj: o && o.name, errT: tgt ? Math.hypot(run.x - tgt.x, run.y - tgt.y) : NaN };
    const ok = (EXPECT[`${tr.id}/${i}`] || (() => true))(r, run);
    if (!ok) fail++;
    console.log(`${ok ? 'LULUS' : 'GAGAL'} ${tr.id}/${i} "${ex.name}": ${run.state} "${run.result}" t=${(run.endTimeS ?? run.timeUs() / 1e6).toFixed(2)} s` +
      ` pose (${run.x.toFixed(0)}, ${run.y.toFixed(0)}, ${(run.a * 57.3).toFixed(0)} deg)` +
      (tgt ? ` jarak ke T ${r.errT.toFixed(1)} mm` : '') + (o ? ` di ${o.name}` : '') +
      ` [${(performance.now() - t0).toFixed(0)} ms]`);
  }
}
process.exit(fail ? 1 : 0);
