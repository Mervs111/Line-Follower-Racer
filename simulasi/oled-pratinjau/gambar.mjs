// gambar.mjs — jalankan menu OLED asli (build/oled.wasm) mengikuti skenario.json (urutan tombol yang sama dengan
// galeri di halaman), simpan tiap layar sebagai PNG di gambar/ (128 x 64 diperbesar 4x). Untuk mengecek hasil
// bangun.py, untuk dokumen, dan sebagai galeri halaman (build/galeri.json).
//   node simulasi/oled-pratinjau/gambar.mjs
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(HERE, "gambar");
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT);

const wasi = new Proxy({}, { get: () => () => 0 });  // reaktor tidak memakai I/O WASI
const { instance } = await WebAssembly.instantiate(fs.readFileSync(path.join(HERE, "build", "oled.wasm")), {
  wasi_snapshot_preview1: wasi,
});
const x = instance.exports;
x._initialize();
x.sim_init();

const KEY = { BAT: 0, GARIS: 1, ADA_GARIS: 2, KAL: 4, KAL_GAGAL: 5, RUTE_GAGAL: 6, WIFI_SSID: 11, OTA: 12 };
const BTN = { KEMBALI: 1, ATAS: 2, OK: 3, BAWAH: 4, LANJUT: 5 };
let now = 0;
const step = (ms) => {
  for (const end = now + ms; now < end; ) x.sim_step((now += 5));
};

const crc32 = (buf) => {
  let c = ~0;
  for (const b of buf) {
    c ^= b;
    for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1));
  }
  return ~c >>> 0;
};
const chunk = (type, data) => {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const td = Buffer.concat([Buffer.from(type), data]);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(td));
  return Buffer.concat([len, td, crc]);
};
const S = 4;
const png = (fb) => {
  const W = 128 * S, H = 64 * S;
  const raw = Buffer.alloc((W * 3 + 1) * H);
  for (let y = 0; y < H; y++) {
    for (let xx = 0; xx < W; xx++) {
      const px = (xx / S) | 0, py = (y / S) | 0;
      const on = (fb[(py >> 3) * 128 + px] >> (py & 7)) & 1;
      raw.set(on ? [235, 245, 255] : [12, 14, 20], y * (W * 3 + 1) + 1 + xx * 3);
    }
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(W, 0);
  ihdr.writeUInt32BE(H, 4);
  ihdr.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr),
    chunk("IDAT", zlib.deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
};

let n = 0;
const galeri = [];
for (const op of JSON.parse(fs.readFileSync(path.join(HERE, "skenario.json"), "utf8"))) {
  if (op.jalan) step(op.jalan);
  if (op.atur) x.sim_set(KEY[op.atur], op.nilai);
  if (op.tekan) {
    for (let i = 0; i < (op.kali || 1); i++) {
      x.sim_set(3, BTN[op.tekan]);
      step(60);
      x.sim_set(3, 0);
      step(60);
    }
  }
  if (op.fase) step(((op.fase[1] - (now % op.fase[0])) + op.fase[0]) % op.fase[0] || op.fase[0]);
  if (op.gambar) {
    const file = `${String(++n).padStart(2, "0")}-${op.gambar}.png`;
    const fb = new Uint8Array(x.memory.buffer, x.sim_buffer(), 1024);
    fs.writeFileSync(path.join(OUT, file), png(fb));
    galeri.push({ judul: op.judul, ket: op.ket, fb: Buffer.from(fb).toString("base64") });
    console.log(file);
  }
}
// galeri untuk halaman (disisipkan bangun.py), supaya galeri tetap tampil walau browser menolak WebAssembly
fs.writeFileSync(path.join(HERE, "build", "galeri.json"), JSON.stringify(galeri));
