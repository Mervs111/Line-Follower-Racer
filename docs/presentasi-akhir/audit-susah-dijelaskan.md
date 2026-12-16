# Audit laporan dan PPT: bagian yang susah dijelaskan (17/12/2026)

Dibaca semua anggota sebelum tampil. Bagian A urut dari yang paling mungkin ditanya. Jawaban lengkap per topik ada di `tanya-jawab.md`.

**Tiga aturan:** sebut angka lalu asalnya; hasil simulasi jangan disebut hasil robot; kalau tidak tahu, jawab "belum kami ukur" lalu sebut cara
mengukurnya.

## A. Sepuluh hal yang paling susah dijelaskan

### 1. Sensor rusak 16/12, tiba-tiba bisa 17/12

- **Kenapa susah:** slide 18 bilang hubung singkat, slide 20 bilang semua sensor bekerja, padahal tidak ada perbaikan yang berhasil.
- **Jawab:** "Tadi pagi ke-12 sensor terbaca lagi tanpa kami perbaiki, dan sebabnya belum kami ketahui. Dugaan kami sambungan solder di kaki 14 dan 15
  kadang menempel, kadang lepas, tetapi belum terbukti. Karena bisa kambuh, perbaikannya tetap kami lakukan."
- **Jangan bilang:** "sudah kami perbaiki".
- **Bukti:** slide 18–20, laporan bagian Q dan S.

### 2. Garis hilang 0,11 detik, padahal batas di firmware 1 detik

- **Kenapa susah:** robot tidak mungkin berhenti 0,11 detik kalau programnya menunggu 1 detik. Pada 16/12 pun tercatat 1 detik.
- **Jawab:** "Angka 0,11 detik dibaca dari video HP dan belum cocok dengan batas di firmware, jadi belum kami nyatakan lulus. Ujinya kami ulang, dan batas
  di firmware akan kami turunkan ke 500 milidetik."
- **Jangan bilang:** "sudah lulus, 0,11 di bawah 0,5".
- **Bukti:** slide 20 dan 21, Tabel 2.1 baris 7, Tabel 2.23.

### 3. Kecepatannya berapa? Katanya target 0,5 m/s

- **Kenapa susah:** robot sampai finish 10 dari 10, tetapi panjang lintasan dan waktunya tidak dicatat. PWM 65 juga pelan.
- **Jawab:** "Belum kami ukur. Uji tadi pagi memakai PWM 65 dari 255 supaya aman; di simulator itu sekitar 0,14 m/s, jadi belum mencapai target. Maksimum
  teoritisnya 0,94 m/s, dan PWM akan kami naikkan bertahap."
- **Jangan bilang:** 0,58 m/s sebagai kecepatan robot. Itu simulator dengan PWM 200.
- **Bukti:** slide 11, 20, 21; Tabel 2.1 baris 2. **Cara menutup celahnya:** ukur lintasan dengan meteran, catat waktu 3 jalan.

### 4. Simpang cuma 2 dari 3

- **Kenapa susah:** 67% di bawah target 95%, dan tiga kali uji terlalu sedikit untuk disimpulkan.
- **Jawab:** "Dua dari tiga benar. Satu salah sudah menurunkan 33 poin persen, jadi datanya belum cukup. Target ujinya minimal 40 simpang. Penyebab yang
  salah belum kami ketahui. Firmware sudah ditambah fitur mengerem di cabang, baru diuji di simulator."
- **Jangan bilang:** "fitur rem sudah memperbaiki simpang".
- **Bukti:** Tabel 1.2 baris 4, Tabel 2.24.

### 5. Path planning sudah jalan di robot?

- **Kenapa susah:** ini judul proyeknya, tetapi buktinya baru simulasi. Belok 90 derajat memakai encoder, dan encoder kiri pernah hanya terbaca 0, 1,
  dan −1. Belum ada catatan bahwa itu sudah beres, dan hal ini belum tertulis di laporan.
- **Jawab:** "Belum terbukti di robot. Di CoppeliaSim dua rute lulus, berhenti 11 sampai 13 milimeter dari tujuan. Di robot rutenya menunggu encoder dan
  deteksi simpang beres."
- **Yang harus dicek dulu:** buka Tes motor di halaman web, putar roda kiri dengan tangan, lihat angkanya naik banyak atau tidak.
- **Bukti:** slide 7 dan 15, Tabel 2.1 baris 5, Tabel 2.8.

### 6. Kenapa pakai senter? Jadi perlu lampu atau tidak?

- **Kenapa susah:** hasil dengan dan tanpa senter sama, 5 dari 5, tetapi langkah berikutnya di slide 26 menambahkan LED.
- **Jawab:** "Dari data ini lampu belum terbukti perlu, karena tanpa senter pun robot sampai finish. LED kami siapkan sebagai cadangan, sebab pada 15/12 sensor
  baru membaca dengan baik saat diberi cahaya."
- **Bukti:** Tabel 2.24, `mechanical/lampu-sensor/`.

### 7. OLED: dilepas atau dipakai?

- **Kenapa susah:** laporan dan slide 5, 10, 16 menulis OLED dilepas 13/12, sedangkan slide 20 menulis OLED bekerja.
- **Jawab:** "OLED sudah berfungsi lagi pada 17/12, tetapi kontrol utamanya tetap halaman web."
- **Awas:** tinggi ±37 mm dan massa ±315 g dihitung **tanpa** OLED dan board interface. Kalau keduanya terpasang, perkiraannya 52,4 mm dan ±336 g, dan
  dengan empat pemberat ±357 g, lewat batas lomba 350 g. **Timbang robotnya** kalau ada timbangan.
- **Bukti:** slide 5 dan 10, laporan bagian Mekanik, `mechanical/konsep-v19/`.

### 8. PID, PD, Dijkstra, BFS: yang dipakai yang mana?

- **Kenapa susah:** tujuan dan kata kunci laporan menulis PID, isinya PD. Bab I menulis Dijkstra, Tabel 2.8 menulis BFS.
- **Jawab:** "Kendalinya PD. Suku I sengaja tidak dipakai karena menumpuk saat garis hilang. Rute terpendek di firmware memakai Dijkstra; di simulasi Python
  memakai BFS. Di grid yang semua ruasnya sama panjang, panjang rutenya sama."
- **Bukti:** slide 7, `LfRoute.cpp` fungsi `planGridRoute`.

### 9. Flowchart di slide 8 beda dengan Gambar 2.1 laporan

- **Kenapa susah:** flowchart tim (slide 8, Gambar 1.3) masih memakai tombol, OLED, dan PID. Gambar 2.1 adalah program yang sekarang. Gambar 2.1 juga tidak punya
  simbol Selesai.
- **Jawab:** "Slide 8 adalah rancangan alur awal. Setelah tombol diganti halaman web, alur programnya menjadi Gambar 2.1. Tidak ada Selesai karena program terus
  berulang menunggu perintah sampai saklar dimatikan."
- **Hafalkan simbolnya:** oval = mulai, segi enam = inisialisasi, jajar genjang = masukan/keluaran, persegi = proses, persegi bergaris ganda = subproses, belah ketupat =
  keputusan, lingkaran = penghubung.

### 10. Yang lulus cuma biaya? Itu pun RAB?

- **Kenapa susah:** 1 dari 10 sasaran lulus, dan angkanya rencana. PCB dicetak ulang, BMS diganti, dan ban dibeli setelah RAB dibuat.
- **Jawab:** "Biaya lulus berdasarkan RAB Rp937.390. Belanja sebenarnya masih kami rekap dari nota. Kalau lewat Rp1.000.000, statusnya kami ubah. Sasaran kinerja
  belum kami sebut lulus karena pedoman meminta bukti ukur di robot."
- **Jangan bilang:** "total belanja kami Rp937.390".
- **Bukti:** slide 21 dan 24, Tabel 2.1, Tabel 2.12.

## B. Angka yang sering membuat bingung

| Angka | Jawaban satu kalimat |
|---|---|
| Percepatan 1,8 m/s² (slide 11) dan 0,8 m/s² (slide 25) | 1,8 dipakai untuk memilih motor supaya ada cadangan; 0,8 batas di firmware supaya hidung robot tidak terangkat |
| Daya 4,67 W, lama pakai 4,3 jam | Hitungan dari arus di datasheet, belum diukur di robot |
| Torsi 0,125 kgf·cm | Kebutuhan tiap roda, sudah dikali faktor keamanan 2; motor mampu 0,20 menurut penjual |
| Massa ±315 g | Jumlah perkiraan tiap komponen, belum ditimbang |
| 47% harga kit | RAB bahan dibanding harga jual kit; tenaga kerja tidak termasuk |
| RPN 224 = 7 × 8 × 4 | Nilai S, O, dan D perkiraan kelompok, dipakai untuk menentukan urutan prioritas |
| 60 dari 60 di saringan noise | Simulator, 6 rute × 10 ulangan; belum diuji di robot |
| "LULUS" di hasil simulasi, "BELUM TERBUKTI" di Tabel 2.1 | Lulus simulasi hanya bukti pendukung; sasaran dinilai dari robot |
| 400 poin dan 20 kubus di optimasi trip dua rute (laporan) | Asumsi untuk contoh hitungan, bukan aturan lomba |
| Satu putaran roda 840 hitungan encoder | Memakai asumsi 7 pulsa per putaran motor, belum dicek |

## C. Bagian yang tidak cocok dan masih bisa dibetulkan

Tulisan anggota lain tidak diubah; yang menulis silakan membetulkan sendiri.

| Tempat | Masalah | Saran |
|---|---|---|
| **Tabel 2.1 baris 8** (baterai lemah) | Tertulis "3.3 V, Lulus". Firmware hanya memberi peringatan di 3,4 V per sel, dan 3,3 bukan di bawah 3,2. Slide 21 menulis belum lulus | Paling mudah dipatahkan. Ganti ke BELUM TERBUKTI, atau siapkan catatan ukurnya |
| **Laporan bagian komponen mikrokontroler** (Bab I) | Menjelaskan ESP32-S3 dan sensor jarak VL6180X, padahal robot memakai ESP32 DevKit tanpa sensor jarak | Ganti ke ESP32, hapus VL6180X |
| Laporan Gambar 1.3 dan penjelasannya | Masih memakai tombol dan OLED | Tambah satu kalimat: rancangan alur awal, program sekarang di Gambar 2.1 |
| Slide 25, baterai terkuras | Menulis "pemutusan di firmware", padahal belum ada | Sebut sebagai rencana; yang ada peringatan 6,8 V dan BMS |
| Slide 23, uji coba oleh pengguna 50% | Jadwalnya 21–25/12 dan belum ada hasil uji tertulis | Sepakati satu contoh kegiatan yang sudah dilakukan |
| Slide 14, 29 blok Mind+ | Belum pernah dicoba di aplikasi Mind+ | Katakan apa adanya; tunjukkan simulator web |
| Laporan, kantong pemberat "wajib diisi" | Belum ada catatan 4 mur M8 sudah dipasang | Cek robotnya sebelum tampil |

**Isian laporan yang masih kosong:** NIP dosen, peran dan tugas tiap anggota (Lampiran A), dasar angka sasaran 3 dan 4 (Tabel 1.2), tanda [cek] di baris 6, status
lintasan uji dan laporan mingguan (Tabel 2.2), [folder data] dan [folder Drive], Tabel 2.12 (nota belanja), Tabel 2.16 (tiga jalan berturut-turut), dan berita
acara.

## D. Yang paling berguna dikerjakan sebelum tampil

1. Ukur panjang lintasan, lalu catat waktu tiga jalan berturut-turut. Ini sekaligus mengisi kecepatan dan Tabel 2.16.
2. Cek encoder kiri lewat Tes motor.
3. Rekam video robot sampai finish sebagai cadangan kalau sensornya kambuh saat demo.
4. Betulkan Tabel 2.1 baris 8 dan bagian ESP32-S3.
5. Sepakati peran tiap anggota supaya jawabannya sama dengan slide 2.

## E. Siapa belajar yang mana

| Anggota | Nomor di bagian A (sesuai pembagian slide usulan) |
|---|---|
| Achmad Iqbal Adiputra | 7, 10, dan tabel B baris massa serta 47% |
| Fernandy Raditya Wardhana | 8, 9, 3, dan tabel B baris percepatan serta torsi |
| Adhityanoval Dewa Mahendra | 9, 5, 6, dan tabel B baris daya serta saringan noise |
| Mararevi Subagyo | 1–5 dan 10 |
| **Semua** | **1, 2, dan 3** |
