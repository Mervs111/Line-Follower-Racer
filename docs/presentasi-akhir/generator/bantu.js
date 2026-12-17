// Fungsi bantu deck presentasi akhir (gaya template Canva kelompok). Dipakai build.js.
const jalur = require('path'), fs = require('fs'), P = require('pptxgenjs');
const IMG = process.env.LFM_IMG || jalur.join(__dirname, 'img');
const I = f => jalur.join(IMG, f);
const p = new P();
p.layout = 'LAYOUT_WIDE';
p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
p.title = 'Line Follower Micro: Presentasi Akhir PjBL';
p.author = 'Kelompok P01-5';
const K = { W: 'FFFFFF', SO: 'BFD3E6', HI: '9CC7EE', ST: '4A6F92', NA: '1A3152', OK: '7BD3A0', WA: 'FFC36B', BA: 'FF8F8F', LN: '35557A' };
p.defineSlideMaster({
  title: 'ISI', background: { path: I('isi.png') },
  slideNumber: { x: 12.35, y: 7.02, w: 0.6, h: 0.3, fontSize: 11, color: K.W, align: 'right' },
  objects: [
    { text: { text: 'Kelompok P01-5  ·  Line Follower Micro', options: { x: 0.6, y: 0.28, w: 7, h: 0.3, fontSize: 12, color: K.SO, margin: 0 } } },
    { rect: { x: 0.6, y: 0.68, w: 0.05, h: 0.62, fill: { color: K.W } } },
  ],
});
p.defineSlideMaster({ title: 'JUDUL', background: { path: I('judul.png') } });
p.defineSlideMaster({ title: 'TUTUP', background: { path: I('tutup.png') } });

// Catatan pembicara dari naskah-bicara.md (judul "## Slide N")
const no = { n: 0 }, notes = {};
try {
  fs.readFileSync(process.argv[3] || '', 'utf8').split(/^## Slide /m).slice(1).forEach(x => {
    notes[parseInt(x)] = x.split('\n').slice(1).join('\n').replace(/[*_`#|]/g, '').trim();
  });
} catch (e) { /* tanpa catatan */ }
// Nomor di naskah mengikuti Canva: slide 11 (spesifikasi), 13 (PWM), dan 19 (kendala jadwal) hanya ada di sana, jadi nomor deck ini digeser.
const noNaskah = n => n <= 10 ? n : n === 11 ? 12 : n <= 16 ? n + 2 : n + 3;
const note = s => { const t = notes[noNaskah(no.n)]; if (t) s.addNotes(t); };

// Slide isi; src = baris "Asal angka" (arahan dosen: semua angka yang tampil harus ada penjelasannya)
function S(title, src) {
  const s = p.addSlide({ masterName: 'ISI' });
  no.n++;
  s.addText(title, { x: 0.82, y: 0.62, w: 11.9, h: 0.74, fontSize: 30, bold: true, color: K.W, margin: 0, valign: 'middle' });
  if (src) s.addText([{ text: 'Asal angka:  ', options: { bold: true, color: K.HI } }, { text: src, options: { color: K.SO } }],
    { x: 0.6, y: 5.98, w: 12.1, h: 0.62, fontSize: 12.5, margin: 0, valign: 'top' });
  note(s);
  return s;
}
const box = (s, x, y, w, h, c = K.NA) => s.addShape(p.ShapeType.roundRect, { x, y, w, h, fill: { color: c }, line: { color: c, width: 0 }, rectRadius: 0.07 });
function card(s, x, y, w, h, head, body, o = {}) {
  const hh = o.hh || 0.36;
  box(s, x, y, w, h, o.fill);
  s.addText(head, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: hh, fontSize: o.hs || 16, bold: true, color: o.hc || K.HI, margin: 0, valign: 'top' });
  s.addText(body, { x: x + 0.2, y: y + 0.12 + hh + 0.05, w: w - 0.4, h: h - hh - 0.25, fontSize: o.bs || 14, color: K.W, margin: 0, valign: 'top', paraSpaceAfter: 4 });
}
function big(s, x, y, w, h, num, cap, o = {}) {
  box(s, x, y, w, h, o.fill);
  s.addText(num, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: 0.6, fontSize: o.ns || 28, bold: true, color: o.nc || K.HI, margin: 0, valign: 'middle' });
  s.addText(cap, { x: x + 0.2, y: y + 0.74, w: w - 0.4, h: h - 0.82, fontSize: o.bs || 14, color: K.W, margin: 0, valign: 'top' });
}
function size(f) {
  const b = fs.readFileSync(I(f));
  if (f.endsWith('png')) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  let i = 2;
  while (i < b.length) {
    const m = b.readUInt16BE(i);
    if (m >= 0xFFC0 && m <= 0xFFC3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + b.readUInt16BE(i + 2);
  }
}
function img(s, f, x, y, w, h, frame = true, alt = '') {
  const [iw, ih] = size(f), pad = frame ? 0.16 : 0, k = Math.min((w - pad) / iw, (h - pad) / ih), a = iw * k, c = ih * k;
  const X = x + (w - a) / 2, Y = y + (h - c) / 2;
  if (frame) s.addShape(p.ShapeType.roundRect, { x: X - 0.08, y: Y - 0.08, w: a + 0.16, h: c + 0.16, fill: { color: K.W }, line: { color: K.W, width: 0 }, rectRadius: 0.05 });
  s.addImage({ path: I(f), x: X, y: Y, w: a, h: c, altText: alt || f });
}
function table(s, rows, o) {
  const c = rows.map((r, i) => r.map((v, j) => {
    const q = v && v.t !== undefined ? v : { t: String(v) };
    return { text: q.t, options: { bold: !!(i === 0 || q.b || (o.b0 && j === 0)), color: q.c || K.W, fill: { color: i === 0 ? K.ST : (i % 2 ? K.NA : '152A47') }, align: (o.al && o.al[j]) || 'left', valign: 'middle' } };
  }));
  s.addTable(c, { x: o.x, y: o.y, w: o.w, colW: o.cw, rowH: o.rh, fontSize: o.fs || 13, margin: [0.03, 0.09, 0.03, 0.09], border: { type: 'solid', pt: 0.5, color: K.LN }, fontFace: 'Arial' });
}
const bl = a => a.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < a.length - 1 } }));
// Diagram: node = kotak bernama, path = garis siku berpanah di ujung (both: dua arah), lab = tulisan kecil di garis
function node(s, x, y, w, h, t, sub, c = K.NA, shape = 'roundRect', fs1 = 14) {
  const a = [{ text: t, options: { bold: true, fontSize: fs1, breakLine: !!sub } }];
  if (sub) a.push({ text: sub, options: { fontSize: 12 } });
  s.addText(a, { shape: p.ShapeType[shape], ...(shape === 'roundRect' ? { rectRadius: 0.06 } : {}), x, y, w, h, fill: { color: c }, line: { color: K.HI, width: 1 }, color: c === K.OK || c === K.WA ? '0D1C33' : K.W, align: 'center', valign: 'middle', margin: 0 });
}
function path(s, pts, o = {}) {
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i], [x2, y2] = pts[i + 1], balik = x2 < x1 || y2 < y1;
    const akhir = i === pts.length - 2, awal = o.both && i === 0;
    const line = { color: o.c || K.HI, width: 1.75 };
    if (balik ? akhir : awal) line.beginArrowType = 'triangle';
    if (balik ? awal : akhir) line.endArrowType = 'triangle';
    s.addShape(p.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line });
  }
}
const lab = (s, x, y, w, t, c = K.SO) => s.addText(t, { x, y, w, h: 0.28, fontSize: 12, color: c, margin: 0, valign: 'middle' });
module.exports = { p, K, S, box, card, big, img, table, bl, note, no, node, path, lab };
