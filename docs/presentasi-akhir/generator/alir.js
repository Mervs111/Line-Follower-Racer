// Diagram alir slide 8 memakai simbol standar (tabel simbol dari user, 16/12): terminator, preparation, input/output, decision,
// process, predefined process, on-page connector. Satuan inci. k = jenis simbol, h/s = judul dan keterangan, f = ukuran judul.
const N = [
  { k: 'terminator', x: 0.75, y: 1.69, w: 1.15, h: 0.66, t: 'Mulai', c: 'ST' },
  { k: 'preparation', x: 2.2, y: 1.58, w: 2.9, h: 0.88, t: 'Inisialisasi', s: 'motor mati, kalibrasi dimuat, Wi-Fi nyala' },
  { k: 'io', x: 5.3, y: 1.59, w: 2.6, h: 0.86, t: 'Tunggu perintah', s: 'dari halaman web' },
  { k: 'decision', x: 8.1, y: 1.54, w: 2.1, h: 0.96, t: 'Perintah?', c: 'ST' },
  { k: 'connector', x: 11.08, y: 1.8, w: 0.44, h: 0.44, t: 'A', c: 'OK' },
  { k: 'connector', x: 5.88, y: 2.83, w: 0.44, h: 0.44, t: 'B', c: 'WA' },
  { k: 'predefined', x: 7.85, y: 2.8, w: 2.6, h: 0.64, t: 'Kalibrasi sensor', s: 'batas putih dan hitam' },
  { k: 'connector', x: 0.8, y: 3.98, w: 0.44, h: 0.44, t: 'A', c: 'OK' },
  { k: 'io', x: 1.45, y: 3.78, w: 2.55, h: 0.84, t: 'Baca 12 sensor', s: 'lewat multiplexer' },
  { k: 'decision', x: 4.25, y: 3.56, w: 2.7, h: 1.28, t: 'Rute selesai, garis hilang, atau STOP?', f: 13, c: 'ST', baris: ['Rute selesai,', 'garis hilang,', 'atau STOP?'] },
  { k: 'decision', x: 7.45, y: 3.6, w: 2.3, h: 1.2, t: 'Ada simpang', s: 'di rute?', c: 'ST' },
  { k: 'process', x: 10.25, y: 3.72, w: 2.1, h: 0.96, t: 'Kendali PD', s: 'hitung letak garis, atur\u00a02\u00a0motor' },
  { k: 'process', x: 4.45, y: 5.12, w: 2.3, h: 0.64, t: 'Motor berhenti', s: 'kembali menunggu' },
  { k: 'connector', x: 3.35, y: 5.22, w: 0.44, h: 0.44, t: 'B', c: 'WA' },
  { k: 'predefined', x: 7.3, y: 5.12, w: 2.6, h: 0.64, t: 'Jalankan indeks', s: 'belok, diukur encoder' },
];
const G = [  // garis, panah di titik terakhir
  [[1.9, 2.02], [2.2, 2.02]], [[5.1, 2.02], [5.56, 2.02]], [[7.64, 2.02], [8.1, 2.02]], [[10.2, 2.02], [11.08, 2.02]],
  [[9.15, 2.5], [9.15, 2.8]], [[7.85, 3.12], [7.0, 3.12], [7.0, 2.45]], [[6.1, 2.83], [6.1, 2.45]],
  [[1.24, 4.2], [1.705, 4.2]], [[3.745, 4.2], [4.25, 4.2]], [[6.95, 4.2], [7.45, 4.2]], [[9.75, 4.2], [10.25, 4.2]], [[11.3, 3.72], [11.3, 2.24]],
  [[5.6, 4.84], [5.6, 5.12]], [[4.45, 5.44], [3.79, 5.44]], [[8.6, 4.8], [8.6, 5.12]], [[9.9, 5.44], [11.3, 5.44], [11.3, 4.68]],
];
const L = [  // tulisan di garis: x, y, lebar, teks
  [10.3, 1.7, 0.7, 'mulai'], [9.24, 2.5, 0.95, 'kalibrasi'], [6.93, 3.86, 0.6, 'tidak'], [9.73, 3.86, 0.6, 'tidak'],
  [5.68, 4.83, 0.4, 'ya'], [8.68, 4.82, 0.4, 'ya'], [11.4, 2.85, 1.28, 'ulang tiap 1 ms'],
];
module.exports = { N, G, L };
