// asyncify.mjs — tambahkan Asyncify (binaryen) ke sim_raw.wasm: fungsi impor env.sim_suspend boleh menjeda
// WebAssembly di tengah fungsi yang menunggu (runIndex, forwardMm, ...) lalu dilanjutkan bingkai berikutnya.
// Pakai: node asyncify.mjs <masuk.wasm> <keluar.wasm>
import fs from 'node:fs';
import binaryen from 'binaryen';

const [inp, out] = process.argv.slice(2);
const mod = binaryen.readBinary(fs.readFileSync(inp));
const F = binaryen.Features;  // fitur wasm32 generic zig yang didukung browser umum
mod.setFeatures(F.MVP | F.MutableGlobals | F.SignExt | F.BulkMemory | F.BulkMemoryOpt |
                F.NontrappingFPToInt | F.Multivalue | F.ReferenceTypes | F.CallIndirectOverlong);
binaryen.setOptimizeLevel(2);
binaryen.setShrinkLevel(1);
binaryen.setPassArgument('asyncify-imports', 'env.sim_suspend');
mod.runPasses(['asyncify']);
mod.optimize();
if (!mod.validate()) throw new Error('wasm tidak valid sesudah asyncify');
fs.writeFileSync(out, mod.emitBinary());
console.log(`${out}: ${(fs.statSync(out).size / 1024).toFixed(0)} KB`);
