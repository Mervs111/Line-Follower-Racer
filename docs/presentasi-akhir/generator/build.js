// Deck presentasi akhir PjBL P01-5 (17/12/2026): node build.js <keluaran.pptx> <naskah-bicara.md>
const { p, K, S, box, card, big, img, table, bl, note, no, node, path, lab } = require('./bantu.js');
const { W, SO, HI, ST, OK, WA, BA } = K;
// Kemajuan tiap tahap WBS (kolom % Work baris induk, 16/12/2026)
const WBS = JSON.parse(process.env.LFM_WBS || '[["Persiapan",1],["Perancangan",1],["Implementasi",0.924],["Pengujian",0.625],["Penyelesaian",0.775]]');
let s;

// 1
s = p.addSlide({ masterName: 'JUDUL' }); no.n++; note(s);
s.addText('LINE\nFOLLOWER\nMICRO', { x: 1.42, y: 2.02, w: 6.9, h: 2.65, fontSize: 62, bold: true, color: W, margin: 0, valign: 'top', lineSpacingMultiple: 0.82 });
s.addText('Line tracer edukasi berbasis ESP32 dengan path planning dan pemrograman blok', { x: 1.42, y: 4.72, w: 6.6, h: 0.68, fontSize: 18, color: W, margin: 0, valign: 'top' });
s.addText('Presentasi Akhir PjBL  ·  Kelompok P01-5  ·  17 Desember 2026', { x: 4.3, y: 6.78, w: 8.6, h: 0.4, fontSize: 14, color: W, margin: 0, align: 'right', bold: true });

// 2
s = S('TIM KAMI');
[['MS', 'Mararevi Subagyo', '2040241036', 'Project Manager', 'Firmware dan kendali, PCB, mekanik'],
 ['FR', 'Fernandy Raditya Wardhana', '2040241007', 'Anggota', 'Arsitektur sistem, wiring diagram, path planning, perakitan'],
 ['AI', 'Achmad Iqbal Adiputra', '2040241121', 'Anggota', 'Studi literatur, RAB, pengadaan, analisis data'],
 ['AD', 'Adhityanoval Dewa Mahendra', '2040241085', 'Anggota', 'Flowchart sistem, platform pemrograman blok']].forEach((t, i) => {
  const x = 0.6 + i * 3.06;
  box(s, x, 1.75, 2.88, 3.5);
  s.addShape(p.ShapeType.ellipse, { x: x + 0.2, y: 1.95, w: 0.82, h: 0.82, fill: { color: ST } });
  s.addText(t[0], { x: x + 0.2, y: 1.95, w: 0.82, h: 0.82, fontSize: 18, bold: true, color: W, align: 'center', valign: 'middle', margin: 0 });
  s.addText([{ text: t[1], options: { bold: true, fontSize: 17, breakLine: true } }, { text: 'NRP ' + t[2], options: { fontSize: 13, color: HI, breakLine: true } },
    { text: t[3], options: { fontSize: 14, bold: true, breakLine: true } }, { text: t[4], options: { fontSize: 14, color: SO } }],
    { x: x + 0.2, y: 2.92, w: 2.5, h: 2.2, color: W, margin: 0, valign: 'top', paraSpaceAfter: 5 });
});
s.addText('Dosen pembimbing: Fira Aulia, S.Tr.T, M.Tr.T', { x: 0.6, y: 5.5, w: 9, h: 0.36, fontSize: 16, color: W, margin: 0 });

// 3
s = S('LATAR BELAKANG', 'Rp1.999.999 dan Rp825.000 adalah harga di toko Ichibot. Rp1.000.000 adalah batas dari dosen pembimbing, naik dari Rp900.000 pada 26/10/2026.');
big(s, 0.6, 1.7, 3.9, 1.28, '± Rp2 juta', 'harga satu kit Ichiduino Pro (Rp1.999.999)');
big(s, 0.6, 3.1, 3.9, 1.28, 'Rp825.000', 'harga unit kontrolnya saja');
big(s, 0.6, 4.5, 3.9, 1.28, '≤ Rp1 juta', 'batas anggaran robot buatan kami', { nc: OK });
card(s, 4.75, 1.7, 7.95, 1.95, 'Masalahnya', bl(['Kit yang ada dirancang untuk kompetisi: cepat, mahal, dan baterainya kecil.', 'Harganya kurang terjangkau untuk media belajar siswa sekolah.']), { bs: 17, hs: 19, hh: 0.42 });
card(s, 4.75, 3.8, 7.95, 1.98, 'Arahan dosen pembimbing', bl(['Reverse engineering produk contoh, lalu rancang ulang dari nol.', 'Minimal bisa mengikuti garis otomatis dan punya path planning.']), { bs: 17, hs: 19, hh: 0.42 });

// 4
s = S('SOLUSI DAN TUJUAN', '47% = Rp937.390 ÷ Rp1.999.999. 1.000 kali per detik = siklus kendali 1 ms di firmware. 29 blok = jumlah blok di extension Mind+.');
s.addText([{ text: 'Rp937.390', options: { fontSize: 40, bold: true, color: HI, breakLine: true } }, { text: 'total RAB, 47% dari harga kit pembanding', options: { fontSize: 16 } }], { x: 0.6, y: 1.58, w: 4.4, h: 1.2, color: W, margin: 0, valign: 'top' });
s.addText('Robot line tracer edukasi yang dirancang dari nol: elektronik, PCB, badan cetak 3D, firmware, sampai blok pemrogramannya.', { x: 0.6, y: 2.9, w: 4.1, h: 1.15, fontSize: 15, color: W, margin: 0, valign: 'top' });
card(s, 0.6, 4.2, 4.15, 1.58, 'Tiga lapis perangkat lunak', '1. Library C++ berisi semua logika\n2. Satu blok = satu fungsi library\n3. Extension Mind+ dan simulator web', { bs: 14, hs: 16 });
[['Mengikuti garis', '12 sensor dan kendali PD yang dihitung 1.000 kali per detik.'], ['Path planning', 'Rute ditulis per indeks: kenali pola garis, lakukan aksi, lanjut ke indeks berikutnya.'],
 ['Pemrograman blok', '29 blok berbahasa Indonesia di Mind+, ditambah simulator di browser.'], ['Aman', 'BMS pada baterai, peringatan baterai lemah, dan motor berhenti sendiri saat garis hilang.']]
  .forEach((t, i) => card(s, 5.0 + (i % 2) * 3.9, 1.62 + Math.floor(i / 2) * 2.12, 3.75, 2.04, t[0], t[1], { fill: ST, hc: W, hs: 18, bs: 16, hh: 0.42 }));

// 5
s = S('REVERSE ENGINEERING: KIT VS ROBOT KAMI', 'Kolom kit dari halaman produk Ichibot. Dimensi robot kami dari model 3D, massanya jumlah perkiraan tiap komponen dan belum ditimbang.');
table(s, [['Bagian', 'Ichiduino Pro', 'Line Follower Micro', 'Alasan'],
 ['Pengendali', 'ATmega2560', 'ESP32 240 MHz, Wi-Fi', 'Lebih cepat, lebih murah, siap Wi-Fi'],
 ['Sensor garis', '12 sensor optik', '12× QRE1113GR + multiplexer', 'Jumlah tetap, hanya perlu 5 pin ESP32'],
 ['Motor', 'DC 12 V 1200 RPM', '2× N20 6 V 500 RPM + encoder', 'Encoder membuat belok 90° bisa diukur'],
 ['Baterai', 'LiPo 2S 400 mAh', '2× 18650 3.000 mAh + BMS', 'Tahan lebih lama, ada pelindung'],
 ['Antarmuka', 'OLED 0,96"', 'Halaman web lewat Wi-Fi robot', 'Tampilan dan penyetelan lebih lengkap'],
 ['Pemrograman', 'mBlock, Arduino IDE', '29 blok Mind+, simulator web, C++', 'Blok untuk siswa, C++ untuk lanjutan'],
 ['Dimensi', '12,5 × 14,3 × 5,5 cm', '20,7 × 11,7 × 3,7 cm, ± 315 g', 'Batas lomba 25 × 20 × 10 cm dan 350 g'],
 ['Harga', '± Rp1.999.999', 'Rp937.390', '47% harga kit']], { x: 0.6, y: 1.6, w: 12.1, cw: [1.6, 2.6, 3.8, 4.1], rh: 0.46, fs: 14, b0: true });

// 6
s = S('ARSITEKTUR SISTEM', '5 pin = 1 pin baca (ADC) + 4 pin pemilih kanal. 6,4–8,4 V = 2 sel × 3,2 V (hampir kosong) sampai 2 sel × 4,2 V (penuh).');
box(s, 0.6, 1.5, 7.5, 4.4, '12263F');
path(s, [[4.2, 2.4], [4.2, 2.95]], { both: true }); lab(s, 4.28, 2.5, 1.7, 'Wi-Fi dari robot');
path(s, [[2.65, 3.4], [2.95, 3.4]]); path(s, [[5.5, 3.4], [5.85, 3.4]]);
path(s, [[6.8, 3.85], [6.8, 4.2]]); path(s, [[5.85, 4.55], [5.1, 4.55], [5.1, 3.85]]); lab(s, 5.12, 4.25, 0.8, 'encoder');
path(s, [[3.3, 3.85], [3.3, 4.55], [2.65, 4.55]]);
path(s, [[3.2, 5.42], [3.45, 5.42]], { c: WA }); path(s, [[4.2, 5.1], [4.2, 3.85]], { c: OK }); lab(s, 4.26, 4.7, 0.5, '5 V', OK);
path(s, [[2.0, 5.74], [2.0, 5.83], [7.92, 5.83], [7.92, 3.4], [7.75, 3.4]], { c: WA }); lab(s, 5.95, 5.5, 1.9, '6,4–8,4 V ke motor', WA);
node(s, 2.95, 1.65, 2.55, 0.75, 'Laptop', 'halaman kontrol web', ST);
node(s, 0.75, 2.95, 1.9, 0.9, 'PCB sensor', '12 sensor + multiplexer');
node(s, 2.95, 2.95, 2.55, 0.9, 'ESP32', 'kendali PD, rute per indeks', ST);
node(s, 5.85, 2.95, 1.9, 0.9, 'Driver motor', 'TB6612FNG');
node(s, 5.85, 4.2, 1.9, 0.7, '2 motor N20', '+ encoder');
node(s, 0.75, 4.2, 1.9, 0.7, 'Buzzer', 'tanda bunyi');
node(s, 0.75, 5.1, 2.45, 0.64, 'Baterai 2× 18650', '+ BMS 2S');
node(s, 3.45, 5.1, 2.0, 0.64, 'Penurun 5 V', 'MP1584');
[['12 sensor, 5 pin', 'Multiplexer membaca sensor bergantian, jadi ESP32 cukup memakai 5 pin.'], ['Daya dua jalur', 'Motor langsung dari baterai. ESP32 dan sensor lewat penurun tegangan 5 V.'],
 ['Kontrol lewat laptop', 'Robot memancarkan Wi-Fi sendiri. Laptop membuka halaman kontrol tanpa instalasi.']].forEach((t, i) => card(s, 8.3, 1.5 + i * 1.5, 4.4, 1.4, t[0], t[1], { bs: 15 }));

// 7
s = S('KENDALI PD DAN PATH PLANNING', 'Kp dan Kd adalah nilai awal di firmware, disetel ulang di lintasan. Posisi −1000 sampai +1000 = rata-rata berbobot 12 sensor, 0 = tepat di tengah. Poin dan bentuk arena dari guidebook IARC, letak garisnya diukur dari gambar. Jejak robot dari simulator web.');
box(s, 0.6, 1.5, 7.55, 2.75, '12263F');
path(s, [[2.1, 2.1], [2.4, 2.1]]); path(s, [[2.85, 2.1], [3.15, 2.1]]); lab(s, 2.82, 1.78, 0.3, 'e'); path(s, [[4.4, 2.1], [4.7, 2.1]]); lab(s, 4.42, 1.78, 0.3, 'u'); path(s, [[6.2, 2.1], [6.5, 2.1]]);
path(s, [[7.25, 2.5], [7.25, 3.25]]); path(s, [[6.5, 3.65], [5.6, 3.65]]); path(s, [[3.15, 3.65], [2.62, 3.65], [2.62, 2.33]]); lab(s, 0.75, 3.35, 1.8, 'letak garis sekarang');
node(s, 0.75, 1.7, 1.35, 0.8, 'Target', 'garis di tengah');
node(s, 2.4, 1.87, 0.45, 0.45, '−', '', ST, 'ellipse');
node(s, 3.15, 1.7, 1.25, 0.8, 'Kendali PD', 'tiap 1 ms', ST);
node(s, 4.7, 1.7, 1.5, 0.8, 'Kecepatan', 'roda kiri, kanan');
node(s, 6.5, 1.7, 1.5, 0.8, '2 motor', 'lewat driver');
node(s, 6.5, 3.25, 1.5, 0.8, 'Robot', 'bergerak');
node(s, 3.15, 3.25, 2.45, 0.8, '12 sensor garis', 'rata-rata berbobot');
card(s, 0.6, 4.35, 7.55, 1.5, 'u = Kp × e + Kd × (e − e sebelumnya)', [{ text: 'e = letak garis dari tengah robot. Kp = 0,07 menarik robot ke garis, Kd = 3,5 meredam goyangan.', options: { breakLine: true } }, { text: 'Suku I tidak dipakai karena nilainya menumpuk saat garis hilang.' }], { hs: 18, bs: 14 });
img(s, 'rute_iarc.png', 8.4, 1.5, 4.3, 2.75, true, 'Rute per indeks di arena IARC, dari simulator web');
card(s, 8.4, 4.35, 4.3, 1.5, 'Rute per indeks di arena IARC', '1 dan 2: lewati cabang kanan. 3: belok kanan. 4: garis habis, berhenti di hexagon 50 poin. Belok diukur encoder.', { bs: 14 });

// 8
s = S('DIAGRAM ALIR PROGRAM', '1 ms = siklus tetap di firmware. 1.000 ms = batas garis hilang di firmware saat ini (1.500 ms saat menjalankan rute). Targetnya 500 ms, jadi masih perlu diturunkan.');
box(s, 0.6, 1.5, 12.1, 4.4, '12263F');
path(s, [[2.1, 2.1], [2.5, 2.1]]); path(s, [[5.9, 2.1], [6.4, 2.1]]); path(s, [[9.1, 2.1], [9.75, 2.1]]); lab(s, 9.14, 1.78, 0.65, 'mulai');
path(s, [[7.0, 2.5], [7.0, 2.8], [4.2, 2.8], [4.2, 3.15]], { both: true }); lab(s, 4.9, 2.5, 1.9, 'perintah kalibrasi');
path(s, [[11.1, 2.5], [11.1, 2.9]]); path(s, [[9.75, 3.5], [9.1, 3.5]]); lab(s, 9.3, 3.18, 0.4, 'ya'); path(s, [[8.3, 3.1], [8.3, 2.5]]);
path(s, [[11.1, 4.1], [11.1, 4.45]]); lab(s, 11.16, 4.12, 0.7, 'tidak'); path(s, [[9.75, 5.0], [9.1, 5.0]]); lab(s, 9.3, 4.68, 0.4, 'ya'); path(s, [[6.4, 5.0], [5.9, 5.0]]);
path(s, [[11.1, 5.55], [11.1, 5.75], [4.2, 5.75], [4.2, 5.4]]); lab(s, 10.4, 5.47, 0.65, 'tidak'); path(s, [[2.5, 5.0], [1.65, 5.0]]);
node(s, 0.8, 1.75, 1.3, 0.7, 'Mulai', '', ST, 'ellipse');
node(s, 2.5, 1.7, 3.4, 0.8, 'Inisialisasi', 'motor mati, muat kalibrasi, nyalakan Wi-Fi');
node(s, 6.4, 1.7, 2.7, 0.8, 'Tunggu perintah', 'dari halaman web');
node(s, 9.75, 1.7, 2.7, 0.8, 'Baca 12 sensor', 'hitung letak garis', ST);
node(s, 12.02, 1.55, 0.42, 0.42, 'A', '', OK, 'ellipse');
node(s, 2.5, 3.15, 3.4, 0.75, 'Kalibrasi sensor', 'simpan batas putih dan hitam');
node(s, 6.4, 3.1, 2.7, 0.8, 'Motor berhenti', 'kembali menunggu');
node(s, 9.75, 2.9, 2.7, 1.2, 'Garis hilang 1.000 ms', 'atau STOP?', ST, 'diamond');
node(s, 9.75, 4.45, 2.7, 1.1, 'Ada simpang', 'di rute?', ST, 'diamond');
node(s, 6.4, 4.6, 2.7, 0.8, 'Jalankan indeks', 'belok atau maju, diukur encoder');
node(s, 2.5, 4.6, 3.4, 0.8, 'Kendali PD', 'atur kecepatan motor kiri dan kanan', ST);
node(s, 1.2, 4.78, 0.45, 0.45, 'A', '', OK, 'ellipse'); lab(s, 0.72, 5.28, 1.6, 'ulang tiap 1 ms');

// 9
s = S('RANCANGAN PCB', 'Ukuran, jumlah via, dan hasil DRC dibaca dari file KiCad. Lebar garis 20 mm dari guidebook lomba. 20 mm ÷ 8 mm = 2,5, jadi 2–3 sensor mengenai garis.');
box(s, 0.6, 1.6, 5.95, 2.55, '2A4668'); box(s, 6.75, 1.6, 5.95, 2.55, '2A4668');
img(s, 'sensorb.png', 0.75, 1.7, 5.65, 2.35, false); img(s, 'utama.png', 6.9, 1.7, 5.65, 2.35, false);
card(s, 0.6, 4.28, 5.95, 1.6, 'PCB sensor (revisi D)', bl(['12 sensor berjarak 8 mm, jadi garis 20 mm selalu terbaca 2–3 sensor.', 'Via dikurangi dari 72 menjadi 34 supaya lebih mudah dicetak.']), { bs: 14.5 });
card(s, 6.75, 4.28, 5.95, 1.6, 'PCB utama, 86,6 × 58 mm', bl(['Dicetak tanpa lubang berlapis, jadi 51 via disambung memakai kawat.', 'Hasil cek aturan desain (DRC): 0 error, 0 jalur terputus.']), { bs: 14.5 });

// 10
s = S('RANCANGAN MEKANIK', 'Dimensi dari model 3D, massa dari penjumlahan komponen (belum ditimbang), batas dari guidebook IARC 2026. Pemberat 4 mur × 5,2 g =\u00a0±\u00a021\u00a0g.');
img(s, 'robot.png', 0.6, 1.55, 5.6, 4.3);
table(s, [['Besaran', 'Robot', 'Batas lomba'], ['Panjang', '206,6 mm', '250 mm'], ['Lebar', '117 mm', '200 mm'], ['Tinggi', '± 37 mm', '100 mm'], ['Massa tanpa pemberat', '± 315 g', '350 g'], ['Massa dengan pemberat', '± 335 g', '350 g']],
  { x: 6.45, y: 1.55, w: 6.25, cw: [2.75, 1.75, 1.75], rh: 0.4, fs: 15, b0: true });
card(s, 6.45, 4.12, 3.05, 1.75, 'Badan cetak 3D', 'Sasis, dudukan motor, dan velg dicetak sendiri. Ban silikon Ø36 mm, lebar 19 mm.', { bs: 14 });
card(s, 9.65, 4.12, 3.05, 1.75, 'Pemberat hidung', 'Baterai ada di belakang roda, jadi hidung perlu 4 mur M8 supaya tidak terangkat.', { bs: 14 });

// 11
s = S('PERHITUNGAN KECEPATAN DAN TORSI', '500 RPM dan 0,20 kgf·cm = data penjual motor. Crr 0,02 = perkiraan hambatan gulir ban. 1,8 m/s² = percepatan rancangan. g = 9,81 m/s².');
box(s, 0.6, 1.55, 5.95, 4.32);
s.addText('Kecepatan maksimum', { x: 0.82, y: 1.66, w: 5.5, h: 0.34, fontSize: 18, bold: true, color: HI, margin: 0 });
s.addText([{ text: 'v = π × D × n ÷ 60', options: { breakLine: true } }, { text: 'v = 3,14 × 0,036 × 500 ÷ 60', options: { breakLine: true, color: SO } }, { text: 'v ≈ 0,94 m/s', options: { bold: true, color: OK, fontSize: 24 } }], { x: 0.82, y: 2.04, w: 5.5, h: 1.3, fontSize: 18, color: W, margin: 0, valign: 'top' });
table(s, [['Simbol', 'Arti', 'Nilai'], ['D', 'Diameter ban', '0,036 m (36 mm)'], ['n', 'Putaran motor tanpa beban', '500 RPM'], ['÷ 60', 'Mengubah menit ke detik', '60 detik']], { x: 0.82, y: 3.42, w: 5.5, cw: [0.9, 2.7, 1.9], rh: 0.35, fs: 13 });
s.addText('Target 0,5 m/s cukup dengan 265 RPM, yaitu 53% dari 500 RPM. Sisanya cadangan untuk koreksi belok.', { x: 0.82, y: 4.98, w: 5.5, h: 0.8, fontSize: 15, color: W, margin: 0, valign: 'top' });
box(s, 6.75, 1.55, 5.95, 4.32);
s.addText('Torsi tiap roda', { x: 6.97, y: 1.66, w: 5.5, h: 0.34, fontSize: 18, bold: true, color: HI, margin: 0 });
s.addText([{ text: 'τ = SF × m × (a + Crr × g) × r ÷ 2', options: { breakLine: true } }, { text: 'τ = 2 × 0,34 × (1,8 + 0,02 × 9,81) × 0,018 ÷ 2', options: { breakLine: true, color: SO, fontSize: 16 } }, { text: 'τ ≈ 12,2 N·mm ≈ 0,125 kgf·cm', options: { bold: true, color: OK, fontSize: 22 } }], { x: 6.97, y: 2.04, w: 5.6, h: 1.3, fontSize: 18, color: W, margin: 0, valign: 'top' });
table(s, [['Simbol', 'Arti', 'Nilai'], ['SF', 'Faktor keamanan', '2'], ['m', 'Massa robot, dibulatkan ke atas', '0,34 kg'], ['a', 'Percepatan rancangan', '1,8 m/s²'], ['r', 'Jari-jari ban (36 mm ÷ 2)', '0,018 m'], ['÷ 2', 'Dibagi dua roda', '2 motor']], { x: 6.97, y: 3.42, w: 5.5, cw: [0.9, 3.1, 1.5], rh: 0.3, fs: 13 });
s.addText('Motor mampu 0,20 kgf·cm, yaitu 1,6 kali kebutuhan.', { x: 6.97, y: 5.34, w: 5.5, h: 0.42, fontSize: 15, color: W, margin: 0, valign: 'top' });

// 12
s = S('PERHITUNGAN DAYA DAN BATERAI', 'Arus dari datasheet (QRE1113GR, ESP32, TB6612FNG, dan komponen sejenis untuk encoder dan motor), belum diukur di robot. 0,85 = efisiensi penurun tegangan MP1584.');
table(s, [['Beban', 'Cara menghitung', 'Ringan', 'Berat'],
 ['12 LED inframerah', '(4,66 − 1,2) V ÷ 220 Ω = 15,7 mA, lalu × 12', '189 mA', '189 mA'], ['ESP32 + Wi-Fi', 'Menerima 100 mA, mengirim 240 mA', '100 mA', '240 mA'], ['2 encoder', '4 sensor × 3,5 mA', '14 mA', '14 mA'],
 ['Pull-up dan logika', '12 × 3,3 V ÷ 12 kΩ, ditambah 1,8 mA', '5 mA', '5 mA'], [{ t: 'Arus jalur 5 V', b: 1 }, 'Jumlah empat baris di atas', { t: '308 mA', b: 1 }, { t: '448 mA', b: 1 }],
 ['Daya jalur 5 V', '5 V × arus ÷ 0,85', '1,81 W', '2,63 W'], ['2 motor', '2 × 6 V × 60 mA, atau 170 mA saat berbeban', '0,72 W', '2,04 W'],
 [{ t: 'Daya total', b: 1, c: OK }, 'Daya jalur 5 V + daya motor', { t: '2,53 W', b: 1, c: OK }, { t: '4,67 W', b: 1, c: OK }]],
 { x: 0.6, y: 1.55, w: 7.75, cw: [1.75, 3.95, 1.02, 1.03], rh: 0.465, fs: 13, al: ['left', 'left', 'right', 'right'] });
card(s, 8.6, 1.55, 4.1, 1.36, '1. Energi baterai', [{ text: '7,4 V × 3 Ah × 0,9 ≈ 20 Wh', options: { bold: true, breakLine: true, fontSize: 17 } }, { text: 'Dipakai 90%, sisanya supaya sel awet.' }], { bs: 13.5 });
card(s, 8.6, 3.03, 4.1, 1.36, '2. Lama pakai', [{ text: '20 ÷ 4,67 ≈ 4,3 jam (berat)', options: { bold: true, breakLine: true, fontSize: 17 } }, { text: '20 ÷ 2,53 ≈ 7,9 jam (ringan)', options: { bold: true, fontSize: 17 } }]);
card(s, 8.6, 4.51, 4.1, 1.36, '3. Kenapa 3.000 mAh', [{ text: '4,67 × 3 ÷ (7,4 × 0,9) ≈ 2,1 Ah', options: { bold: true, breakLine: true, fontSize: 17 } }, { text: 'Minimal untuk 3 jam. Cadangan 1,4 kali.' }], { bs: 13.5 });

// 13
s = S('FIRMWARE DAN HALAMAN KONTROL WEB', 'Semua nilai dari kode firmware. 20 kHz dipilih karena di batas atas pendengaran manusia. ± 3 ms = 3 bacaan × 1 ms per bacaan.');
img(s, 'web.png', 0.6, 1.5, 4.5, 4.4);
[['Kendali tiap 1 ms', 'Baca sensor, hitung PD, atur motor. PWM motor 20 kHz supaya tidak berdengung.'], ['Kalibrasi per sensor', 'Batas putih dan hitam disimpan tiap sensor. Bisa dibagi dua: S1–S6, lalu S7–S12.'],
 ['Saringan noise (baru 16/12)', 'Nilai tengah 3 bacaan, dan simpang harus terlihat 3 kali berturut-turut. Tundanya ± 3 ms.'], ['Semua lewat browser', 'Lihat sensor, atur PD, tes motor, pilih rute, dan STOP, dari laptop tanpa instalasi.']]
  .forEach((t, i) => card(s, 5.4, 1.52 + i * 1.1, 7.3, 1.0, t[0], t[1], { bs: 14, hs: 16, hh: 0.3 }));

// 14
s = S('PEMROGRAMAN BLOK DAN SIMULATOR WEB', '29 dan 18 = jumlah blok yang dibuat di tiap platform, dihitung dari kodenya. Extension belum dicoba di aplikasi Mind+.');
img(s, 'sim.png', 0.6, 1.5, 7.6, 4.35);
big(s, 8.45, 1.55, 4.25, 1.38, '29 blok', 'extension Mind+, diubah jadi C++ lalu dikompilasi untuk robot');
big(s, 8.45, 3.03, 4.25, 1.38, '18 blok', 'simulator web Blockly, jalan di browser tanpa instalasi');
card(s, 8.45, 4.51, 4.25, 1.36, 'Kode robot yang sama', 'Simulator memakai library yang sama dengan robot. Coba dulu di layar, baru ke robot.', { bs: 14 });

// 15
s = S('HASIL SIMULASI', 'Waktu dan jarak dari log simulator. 25 = 5 kecepatan (0,3–0,7 m/s) × 5 variasi derau. Batas 30 mm lebih kecil dari sisi kubus lomba 40 mm.');
img(s, 'coppelia.png', 0.6, 1.5, 5.3, 4.35);
table(s, [['Skenario', 'Simulator', 'Waktu', 'Jarak ke tujuan'], ['Rute per indeks', 'Uji 2D', '8,2 s', '9 mm'], ['Rute per indeks', 'CoppeliaSim', '8,30 s', '12,6 mm'], ['Rute terpendek, ada halangan', 'CoppeliaSim', '5,69 s', '11,2 mm']],
  { x: 6.15, y: 1.6, w: 6.55, cw: [2.65, 1.4, 0.95, 1.55], rh: 0.48, fs: 14 });
big(s, 6.15, 3.85, 3.2, 2.0, '25 dari 25', 'uji 2D lulus pada 5 kecepatan dan 5 variasi derau sensor', { nc: OK, bs: 15 });
big(s, 9.5, 3.85, 3.2, 2.0, '≤ 30 mm', 'batas jarak berhenti dari tujuan; ketiga hasil di atas memenuhi', { nc: OK, bs: 15 });

// 16
s = S('REALISASI ROBOT DAN UJI PER BAGIAN', '6,7 V dari pembacaan robot, 8 V dari multimeter. 110/10 = (100 kΩ + 10 kΩ) ÷ 10 kΩ, nilai resistor pembagi tegangan yang terpasang.');
img(s, 'foto_robot.jpg', 0.6, 1.5, 2.95, 4.35);
table(s, [['Tanggal', 'Bagian', 'Temuan', 'Tindak lanjut'], ['04/12', 'ESP32, OLED', 'Menyala dan terbaca', 'Selesai'], ['12/12', 'Catu daya', 'Robot tidak menyala tanpa USB', 'D1 dan Q1 disolder ulang, modul 5 V diganti'],
 ['13/12', 'Baterai', 'Terbaca 6,7 V, sebenarnya 8 V', 'Pembagi di firmware diubah jadi 110/10'], ['13/12', 'Tombol', 'Satu tombol terbaca terus', 'Diganti halaman kontrol web'], ['14/12', 'Motor', 'Motor kiri berputar terbalik', 'Arah dibalik di firmware'],
 ['16/12', 'Sensor', 'Beberapa sensor bernilai kembar', { t: 'Penyebab ditemukan, perbaikan menyusul', c: WA, b: 1 }]], { x: 3.8, y: 1.55, w: 8.9, cw: [0.95, 1.45, 3.1, 3.4], rh: 0.55, fs: 14 });
s.addText('Foto saat perakitan, sebelum OLED dilepas pada 13/12.', { x: 3.8, y: 5.56, w: 8.9, h: 0.28, fontSize: 12, italic: true, color: SO, margin: 0 });

// 17
s = S('UJI AWAL DI ROBOT, 16 DESEMBER 2026', 'Waktu dan nilai sensor dari rekaman layar halaman web robot, 16/12 pukul 18.47–18.59. Nilai 0–1000 = sesudah kalibrasi (0 putih, 1000 hitam). 32 mm = 4 jarak sensor × 8 mm.');
img(s, 'ujisensor.png', 0.6, 1.5, 7.2, 2.1);
table(s, [['Yang diuji', 'Hasil', 'Nilai'], ['Kalibrasi putih 12 sensor', 'Berhasil setelah diulang', { t: 'Bekerja', c: OK, b: 1 }], ['Garis hilang', 'Robot berhenti sendiri setelah 1 detik', { t: 'Bekerja', c: OK, b: 1 }], ['Rute uji simpang, 3 kali', 'Selesai 1,04 s, 0,99 s, dan 0,99 s', { t: 'Terlalu cepat', c: WA, b: 1 }], ['Deteksi simpang', 'Terbaca 5 ms setelah mulai', { t: 'Simpang palsu', c: WA, b: 1 }]],
  { x: 0.6, y: 3.78, w: 7.2, cw: [2.5, 3.1, 1.6], rh: 0.41, fs: 14, b0: true });
card(s, 8.05, 1.52, 4.65, 2.1, 'S11 meniru S7', 'S7 dan S11 sama-sama 1000, padahal S9 dan S10 di antaranya 0. Jarak keduanya 32 mm, sedangkan lebar garis hanya 20 mm.', { bs: 15, hs: 17, hc: WA });
card(s, 8.05, 3.78, 4.65, 2.08, 'Akibatnya', 'S11 ada di ujung kanan, jadi robot mengira ada cabang kanan. Rute langsung selesai sebelum robot sampai di simpang.', { bs: 15, hs: 17, hc: WA });

// 18
s = S('KENDALA SENSOR: PENYEBAB', 'Nilai = angka mentah ADC ESP32, skala 0–4095 (12 bit), dari uji kanal di halaman web, 16/12 pukul 18.49. Kanal kosong angkanya naik turun. Hubung singkat dicek memakai multimeter.');
img(s, 'korslet.png', 0.6, 1.5, 4.75, 4.35);
table(s, [['Pasangan kanal', 'Sensor', 'Nilai terbaca'], ['0 dan 4', 'kosong, S3', '592 dan 614'], ['1 dan 5', 'kosong, S4', '999 dan 991'], ['2 dan 6', 'S1, S5', '113 dan 132'], ['3 dan 7', 'S2, S6', '108 dan 82'], ['8 dan 12', 'S7, S11', '2581 dan 2578'], ['9 dan 13', 'S8, S12', '2402 dan 2406'], ['10 dan 14', 'S9, kosong', '1520 dan 1517'], ['11 dan 15', 'S10, kosong', '1386 dan 1391']],
  { x: 5.6, y: 1.5, w: 7.1, cw: [2.2, 2.5, 2.4], rh: 0.305, fs: 14, b0: true });
card(s, 5.6, 4.37, 7.1, 1.5, 'Kaki 14 (MUX_S2) terhubung ke kaki 15 (GND)', 'Tiap pasang hanya berbeda di bit S2, yang bernilai 4. Delapan pasang nilainya hampir sama, jadi bit itu selalu nol. Hanya 6 dari 12 sensor yang terbaca di kanalnya sendiri.', { bs: 14.5, hc: WA, hh: 0.32 });

// 19
s = S('SOLUSI SENSOR: SUDAH ADA, BELUM DITERAPKAN', '60 = 6 rute × 10 ulangan di simulator web. 0,02% = peluang satu bacaan sensor diberi lonjakan palsu ke nilai terendah atau tertinggi.');
card(s, 0.6, 1.55, 5.95, 2.08, '1. Perbaikan utama', bl(['Pisahkan kaki 14 dan 15, atau angkat kaki 14 dan sambung langsung ke konektor.', 'Ukur sampai tidak terhubung, lalu kalibrasi ulang 12 sensor.', 'Pembersihan solder pertama sudah dicoba, masih terhubung.']), { bs: 14.5, hs: 17 });
card(s, 0.6, 3.75, 5.95, 2.12, '2. Cadangan kalau IC atau papannya rusak', 'PCB sensor baru sudah dirancang, belum dicetak. Memakai LED putih dan fototransistor yang mudah disolder.', { bs: 14.5, hs: 17 });
img(s, 'tht.png', 2.1, 4.82, 2.95, 1.0, false);
box(s, 6.75, 1.55, 5.95, 2.95);
s.addText('3. Saringan noise (firmware, lulus di simulator)', { x: 6.95, y: 1.66, w: 5.6, h: 0.34, fontSize: 16, bold: true, color: HI, margin: 0 });
{
  const lab = ['Tanpa lonjakan', '0,02%', '0,1%', '0,5%'];
  s.addChart(p.charts.BAR, [{ name: 'Sebelum', labels: lab, values: [60, 20, 15, 10] }, { name: 'Sesudah', labels: lab, values: [60, 60, 60, 60] }],
    { x: 6.85, y: 2.0, w: 5.75, h: 2.45, barDir: 'col', barGapWidthPct: 45, chartColors: ['6386A6', '7BD3A0'], showLegend: true, legendPos: 't', legendColor: W, legendFontSize: 12, showTitle: false, showValue: true, dataLabelColor: W, dataLabelFontSize: 12, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0', catAxisLabelColor: W, catAxisLabelFontSize: 12, valAxisHidden: true, valAxisMaxVal: 72, valAxisMinVal: 0, valGridLine: { style: 'none' }, catGridLine: { style: 'none' } });
}
card(s, 6.75, 4.6, 5.95, 1.27, 'Kenapa belum diterapkan', 'Penyebabnya baru ditemukan 16/12, sehari sebelum presentasi. Uji di lintasan dilanjutkan setelah sensor diperbaiki.', { bs: 14.5, hc: WA, fill: '3A2F22', hh: 0.3 });

// 20
s = S('STATUS SASARAN', 'Target dari Project Charter. −Rp62.610 = Rp937.390 − Rp1.000.000. Uji di robot diulang setelah sensor diperbaiki; simulasi hanya bukti pendukung.');
const B = { t: 'Mulai diuji, belum lulus', c: WA, b: 1 };
table(s, [['Sasaran', 'Target', 'Bukti sampai sekarang', 'Status'], ['Akurasi posisi garis', '≤ 2 mm', 'Hasil awal belum bagus karena kendala sensor', B], ['Kecepatan rata-rata', '≥ 0,5 m/s', 'Hitungan maks. 0,94 m/s; uji 2D stabil 0,3–0,7 m/s', B],
 ['Keterulangan waktu', 'Simpangan ≤ 5%', 'Perlu 10 putaran setelah sensor diperbaiki', B], ['Deteksi persimpangan', '≥ 95%', 'Uji awal: simpang palsu 5 ms setelah mulai', B], ['Path planning', '10 dari 10', 'CoppeliaSim 2 dari 2, uji 2D 25 dari 25', B],
 ['Ketepatan berhenti', '≤ 30 mm', 'CoppeliaSim 12,6 mm dan 11,2 mm', B], ['Berhenti saat garis hilang', '≤ 500 ms', 'Uji awal: berhenti otomatis pada 1.000 ms', B], ['Baterai lemah', '< 3,2 V per sel', 'Peringatan 3,4 V per sel, pemutusan oleh BMS', B],
 ['Total biaya', '≤ Rp1.000.000', 'RAB Rp937.390, selisih −Rp62.610', { t: 'Tercapai (RAB)', c: OK, b: 1 }],
 ['Dokumentasi', 'Lengkap', 'Laporan, logbook, dan manual masih dilengkapi', { t: 'Berjalan', c: WA, b: 1 }]], { x: 0.6, y: 1.52, w: 12.1, cw: [2.75, 1.75, 5.0, 2.6], rh: 0.392, fs: 14, b0: true });

// 21, 22: WBS (Google Sheet kelompok, 16/12/2026)
const wb = (judul, rows, src, rh, fs) => {
  s = S(judul, src);
  table(s, [['No', 'Pekerjaan', 'Penanggung jawab', 'Jadwal', 'Kemajuan'], ...rows.map(r => r.length === 5 && r[0].length === 1 ? r.map((v, i) => ({ t: v, b: 1, c: i === 4 && v === '100%' ? OK : HI })) : r)],
    { x: 0.6, y: 1.5, w: 12.1, cw: [0.7, 5.6, 2.6, 1.8, 1.4], rh, fs, al: ['left', 'left', 'left', 'center', 'right'] });
};
wb('WORK BREAKDOWN STRUCTURE (1/2)', [['1', 'Persiapan', '', '21/09–20/11', '100%'], ['1.1', 'Studi literatur', 'Semua anggota', '21/09–16/10', '100%'], ['1.2', 'Pembuatan proposal (charter, WBS, RAB, pitching)', 'Semua anggota', '28/09–20/11', '100%'], ['1.3', 'Reverse engineering kit Ichiduino Pro', 'Mararevi', '05/10–23/10', '100%'],
 ['2', 'Perancangan sistem', '', '26/10–20/11', '100%'], ['2.1', 'Arsitektur sistem', 'Fernandy', '26/10–06/11', '100%'], ['2.2', 'Blok diagram', 'Mararevi', '26/10–06/11', '100%'], ['2.3', 'Flowchart cara kerja sistem', 'Adhityanoval', '26/10–06/11', '100%'], ['2.4', 'Wiring diagram', 'Fernandy', '26/10–06/11', '100%'],
 ['2.5', 'Algoritma kontrol dan path planning', 'Mararevi', '02/11–13/11', '100%'], ['2.6', 'Simulasi path planning', 'Fernandy, Mararevi', '09/11–20/11', '100%'], ['2.7', 'Perancangan PCB', 'Mararevi', '02/11–20/11', '100%'], ['2.8', 'Perancangan mekanik', 'Mararevi', '02/11–20/11', '100%']],
 'Semua dari WBS kelompok per 16/12/2026. Jadwal = tanggal mulai sampai target selesai. Kemajuan = rata-rata sub-pekerjaannya.', 0.312, 13);
wb('WORK BREAKDOWN STRUCTURE (2/2)', [['3', 'Implementasi', '', '16/11–11/12', '92%'], ['3.1', 'Pengadaan komponen', 'Semua anggota', '16/11–27/11', '100%'], ['3.2', 'Uji motor, sensor, dan catu daya', 'Fernandy, Mararevi', '16/11–27/11', '93%'], ['3.3', 'Firmware ESP32', 'Fernandy, Mararevi', '16/11–11/12', '82%'], ['3.4', 'Platform pemrograman blok', 'Adhityanoval', '23/11–11/12', '95%'], ['3.5', 'Perakitan PCB dan integrasi sistem', 'Fernandy, Mararevi', '30/11–11/12', '92%'],
 ['4', 'Pengujian', '', '07/12–25/12', '63%'], ['4.1', 'Uji 8 sasaran kinerja (dimulai, terkendala sensor)', 'Fernandy, Mararevi', '07/12–25/12', '50%'], ['4.2', 'Pengambilan dan analisis data', 'Semua anggota', '07/12–25/12', '50%'], ['4.3', 'Uji coba oleh pengguna', 'Fernandy, Mararevi', '21/12–25/12', '50%'],
 ['5', 'Penyelesaian', '', '21/12–15/01', '78%'], ['5.1', 'Laporan, manual, dan arsip desain', 'Semua anggota', '21/12–01/01', '78%'], ['5.2', 'Persiapan presentasi akhir', 'Semua anggota', '28/12–08/01', '80%'], ['5.3', 'Evaluasi dan presentasi akhir', 'Semua anggota', '04/01–15/01', '75%']],
 'Semua dari WBS kelompok per 16/12/2026. Kemajuan = rata-rata sub-pekerjaannya, contoh 3.5: (100 + 100 + 100 + 80 + 80) ÷ 5 = 92%.', 0.292, 13);

// 23
s = S('ANGGARAN DAN JADWAL', 'RAB dari harga toko online, dicek 27/10/2026. Persen = rata-rata isian pekerjaan tiap tahap di WBS per 16/12/2026. Uji sasaran sudah dimulai, tetapi hasilnya terkendala sensor.');
table(s, [['Kelompok', 'Isi', 'RAB'], ['Elektrikal', 'ESP32, 12 sensor, driver, motor, baterai, PCB', 'Rp862.390'], ['Mekanik', 'Roda, baut, spacer, tumpuan depan', 'Rp50.000'], ['Lain-lain', 'Timah solder dan flux', 'Rp25.000'],
 [{ t: 'Total', c: OK }, 'Jumlah tiga baris di atas', { t: 'Rp937.390', b: 1, c: OK }], ['Sisa', 'Rp1.000.000 − Rp937.390', 'Rp62.610']], { x: 0.6, y: 1.6, w: 6.2, cw: [1.3, 3.5, 1.4], rh: 0.46, fs: 14, b0: true, al: ['left', 'left', 'right'] });
card(s, 0.6, 4.55, 6.2, 1.32, 'Belanja sebenarnya masih direkap', 'Ada yang berubah setelah RAB: cetak ulang PCB, BMS diganti, dan ban silikon. Nota sedang dikumpulkan.', { bs: 14.5 });
box(s, 7.0, 1.6, 5.7, 4.27);
s.addText('Kemajuan tiap tahap (WBS)', { x: 7.2, y: 1.7, w: 5.3, h: 0.34, fontSize: 16, bold: true, color: HI, margin: 0 });
s.addChart(p.charts.BAR, [{ name: 'Selesai', labels: WBS.map(x => x[0]).reverse(), values: WBS.map(x => x[1]).reverse() }],
  { x: 7.05, y: 2.05, w: 5.55, h: 3.72, barDir: 'bar', barGapWidthPct: 45, chartColors: ['7FB2DE'], showTitle: false, showLegend: false, showValue: true, dataLabelFormatCode: '0%', dataLabelColor: W, dataLabelFontSize: 14, catAxisLabelColor: W, catAxisLabelFontSize: 14, valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1.15, valGridLine: { style: 'none' }, catGridLine: { style: 'none' } });

// 24
s = S('ANALISIS BAHAYA', 'S, O, dan D masing-masing dinilai 1–10 (10 = paling buruk), masih usulan kelompok. RPN = S × O × D, makin besar makin didahulukan.');
table(s, [['Bahaya', 'S', 'O', 'D', 'RPN', 'Pencegahan', 'Keadaan'], ['Sensor membaca salah', '7', '8', '4', { t: '224', b: 1, c: BA }, 'Pisahkan kaki 14–15, kalibrasi ulang, PCB cadangan', { t: 'Belum diterapkan', c: WA }],
 ['Baterai terkuras berlebih', '9', '4', '5', { t: '180', b: 1, c: BA }, 'BMS 2S, peringatan 6,8 V, pemutusan di firmware', { t: 'Sebagian', c: WA }], ['Velg lepas dari as motor', '6', '7', '4', { t: '168', b: 1, c: BA }, 'Lubang as 3,3 mm dengan 3 rusuk penjepit', { t: 'Belum dicetak', c: WA }],
 ['Hidung robot terangkat', '5', '6', '5', { t: '150', b: 1 }, 'Percepatan dibatasi 0,8 m/s², 4 mur pemberat', { t: 'Sebagian', c: WA }], ['Hubung singkat baterai', '10', '3', '4', { t: '120', b: 1 }, 'Tanda polaritas, saklar daya, proteksi BMS', { t: 'Sebagian', c: WA }]],
 { x: 0.6, y: 1.6, w: 12.1, cw: [2.75, 0.5, 0.5, 0.5, 0.8, 5.05, 2.0], rh: 0.5, fs: 14.5, b0: true, al: ['left', 'center', 'center', 'center', 'center', 'left', 'left'] });
s.addText([{ text: 'S', options: { bold: true, color: HI } }, { text: ' = seberapa parah akibatnya      ' }, { text: 'O', options: { bold: true, color: HI } }, { text: ' = seberapa sering terjadi      ' }, { text: 'D', options: { bold: true, color: HI } }, { text: ' = seberapa sulit diketahui', options: { breakLine: true } },
 { text: 'Contoh: sensor membaca salah = 7 × 8 × 4 = 224, jadi didahulukan. Kejadian ini memang muncul saat pengerjaan.' }], { x: 0.6, y: 4.85, w: 12.1, h: 0.95, fontSize: 16, color: W, margin: 0, valign: 'top', paraSpaceAfter: 6 });

// 25
s = S('KESIMPULAN DAN LANGKAH BERIKUTNYA', 'Rp937.390 dari RAB, 47% dari harga kit, 0,94 m/s dan 4,3 jam dari perhitungan, 11,2–12,6 mm dari simulasi CoppeliaSim.');
card(s, 0.6, 1.55, 5.95, 4.32, 'Yang sudah tercapai', bl(['Robot dirancang dari nol dengan RAB Rp937.390, 47% harga kit.', 'Ketiga PCB sudah dicetak dan robot sudah dirakit.', 'Firmware, halaman kontrol web, 29 blok, dan simulator web selesai ditulis.', 'Hitungan memenuhi target: maks. 0,94 m/s, baterai minimal 4,3 jam.', 'Path planning lulus di simulasi, berhenti 11,2–12,6 mm dari tujuan.']), { bs: 17, hs: 20, hc: OK, hh: 0.45 });
card(s, 6.75, 1.55, 5.95, 4.32, 'Langkah berikutnya', bl(['Hilangkan hubung singkat di multiplexer, lalu kalibrasi ulang 12 sensor.', 'Jalan tiga kali berturut-turut di lintasan tanpa perbaikan.', 'Ulangi uji kecepatan, akurasi, dan ketepatan berhenti.', 'Turunkan waktu berhenti saat garis hilang menjadi 500 ms.', 'Siapkan rute arena untuk lomba IARC, 9–10 Januari 2027.']), { bs: 17, hs: 20, hc: WA, hh: 0.45 });

// 26
s = p.addSlide({ masterName: 'TUTUP' }); no.n++; note(s);
s.addShape(p.ShapeType.rect, { x: 1.3, y: 1.9, w: 0.06, h: 2.35, fill: { color: W } });
s.addText('TERIMA\nKASIH', { x: 1.6, y: 1.8, w: 7, h: 2.55, fontSize: 80, bold: true, color: W, margin: 0, valign: 'middle', lineSpacingMultiple: 0.85 });
s.addText('Kami siap menjawab pertanyaan.', { x: 1.6, y: 4.4, w: 7, h: 0.45, fontSize: 20, color: SO, margin: 0 });

// Lampiran RAB (harga 27/10/2026, sama dengan deck pitching)
const el = [['ESP32 DevKit CH340 Type-C', 'Rp65.900', '1', 'Rp65.900'], ['OLED 0,96" I2C', 'Rp36.500', '1', 'Rp36.500'], ['Sensor QRE1113GR SMD', 'Rp15.000', '12', 'Rp180.000'], ['IC multiplexer CD74HC4067M', 'Rp20.000', '1', 'Rp20.000'], ['Driver motor TB6612FNG', 'Rp50.000', '1', 'Rp50.000'],
 ['Motor N20 6 V 500 RPM + encoder', 'Rp55.000', '2', 'Rp110.000'], ['Push button', 'Rp1.000', '3', 'Rp3.000'], ['Resistor SMD 0805', 'Rp100', '30', 'Rp3.000'], ['Buzzer aktif', 'Rp3.000', '1', 'Rp3.000'], ['Baterai 18650 3.000 mAh (isi 2)', 'Rp94.990', '1 paket', 'Rp94.990'],
 ['Holder 2× 18650', 'Rp8.000', '1', 'Rp8.000'], ['Modul BMS 2S', 'Rp10.000', '1', 'Rp10.000'], ['Modul charger 2S USB-C', 'Rp25.000', '1', 'Rp25.000'], ['Buck converter 5 V (MP1584)', 'Rp10.000', '1', 'Rp10.000'], ['Saklar on/off', 'Rp3.000', '1', 'Rp3.000'],
 ['Konektor JST XH 6 pin', 'Rp5.000', '2 set', 'Rp10.000'], ['Konektor JST XH 8 pin + kabel', 'Rp5.000', '1 set', 'Rp5.000'], ['Fabrikasi PCB 2 papan + ongkir', 'Rp200.000', '1 paket', 'Rp200.000'], ['Komponen pendukung', 'Rp25.000', '1 paket', 'Rp25.000']];
const me = [['Roda N20', 'Rp25.000', '1 pasang', 'Rp25.000'], ['Ball caster', 'Rp10.000', '1', 'Rp10.000'], ['Baut, mur, spacer', 'Rp15.000', '1 paket', 'Rp15.000'], ['Timah solder + flux', 'Rp25.000', '1 paket', 'Rp25.000']];
const rp = v => parseInt(v.replace(/\D/g, ''), 10), fm = v => 'Rp' + String(v).replace(/\B(?=(\d{3})+$)/g, '.'), st = a => fm(a.reduce((q, r) => q + rp(r[3]), 0));
const rab = (t, rows, sum, src) => {
  s = S(t, src);
  table(s, [['Barang', 'Harga satuan', 'Jumlah', 'Total'], ...rows, [{ t: sum[0], b: 1, c: OK }, '', '', { t: sum[1], b: 1, c: OK }]], { x: 0.6, y: 1.52, w: 12.1, cw: [6.1, 2.1, 1.6, 2.3], rh: 0.36, fs: 14, al: ['left', 'right', 'center', 'right'] });
};
const asal = 'Harga dari toko online, dicek 27/10/2026. Total = harga satuan × jumlah.';
rab('LAMPIRAN A: RAB ELEKTRIKAL (1/2)', el.slice(0, 10), ['Subtotal halaman ini', st(el.slice(0, 10))], asal);
rab('LAMPIRAN B: RAB ELEKTRIKAL (2/2)', el.slice(10), ['Total elektrikal (lampiran A + B)', st(el)], asal);
rab('LAMPIRAN C: RAB MEKANIK DAN REKAP', me, ['Total mekanik + lain-lain', st(me)], 'Rp862.390 + Rp75.000 = Rp937.390. Sisa dari batas Rp1.000.000 adalah Rp62.610.');
[['Elektrikal', st(el)], ['Mekanik + lain-lain', st(me)], ['Total RAB', st([...el, ...me])]].forEach((t, i) => big(s, 0.6 + i * 4.1, 4.2, 3.9, 1.3, t[1], t[0], { bs: 16, nc: i === 2 ? OK : HI }));

p.writeFile({ fileName: process.argv[2] }).then(() => console.log('slide', no.n, st([...el, ...me])));
