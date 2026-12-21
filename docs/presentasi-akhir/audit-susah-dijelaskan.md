# Audit laporan dan PPT: bagian yang susah dijelaskan (17/12/2026)

Dibaca semua anggota sebelum tampil. Bagian A urut dari yang paling mungkin ditanya. Jawaban lengkap per topik ada di `tanya-jawab.md`.

**Tiga aturan:** sebut angka lalu asalnya; hasil simulasi jangan disebut hasil robot; kalau tidak tahu, jawab "belum kami ukur" lalu sebut cara
mengukurnya.

## A. Sepuluh hal yang paling susah dijelaskan

### 1. Sensor rusak 16/12, tiba-tiba bisa 17/12

- **Kenapa susah:** slide 21 bilang hubung singkat, slide 23 bilang robot sampai finish 10 dari 10, padahal tidak ada perbaikan solder yang berhasil.
- **Jawab:** "Ke-12 sensor lolos kalibrasi dan robot sampai finish 10 dari 10. Tetapi di rekaman pukul 02.54, nilai S6, S11, dan S12 masih kembar dengan
  S2, S7, dan S8, jadi hubung singkat di kaki 14 dan 15 belum bisa kami nyatakan hilang. Perbaikannya tetap kami lakukan."
- **Jangan bilang:** "sudah kami perbaiki" atau "12 sensor sudah normal".
- **Bukti:** slide 21–23, laporan bagian 2.2.17 dan 2.2.19 (paragraf "Batasan data"), rekaman di `docs/data-uji/2026-12-17/`.

### 2. Garis hilang 0,11 detik, padahal batas di firmware 1 detik

- **Kenapa susah:** robot tidak mungkin berhenti 0,11 detik kalau programnya menunggu 1 detik. Pada 16/12 pun tercatat 1 detik.
- **Jawab:** "Angka 0,11 detik dibaca dari video HP dan belum cocok dengan batas di firmware, jadi belum kami nyatakan lulus. Ujinya kami ulang, dan batas
  di firmware akan kami turunkan supaya di bawah sasaran 1 detik."
- **Jangan bilang:** "sudah lulus, 0,11 di bawah 1 detik".
- **Bukti:** slide 23 dan 24, Tabel 2.1 baris 7, Tabel 2.23.

### 3. Kecepatannya berapa, dan lintasannya sepanjang apa?

- **Kenapa susah:** robot sampai finish 10 dari 10, tetapi lintasannya cuma 30–65 cm dan waktunya tidak dicatat. PWM 65 juga pelan.
- **Jawab:** "Belum kami ukur. Uji tadi pagi memakai PWM 65 dari 255 supaya aman; di simulator itu sekitar 0,14 m/s, jadi belum mencapai target. Maksimum
  teoritisnya 0,94 m/s, dan PWM akan kami naikkan bertahap."
- **Kalau ditanya panjang lintasan:** "Masih pendek: 60, 45, 30, 50, dan 65 sentimeter. Ini uji awal untuk membuktikan robot mengikuti garis. Uji di
  lintasan panjang langkah berikutnya."
- **Jangan bilang:** 0,58 m/s sebagai kecepatan robot (itu simulator dengan PWM 200), atau "10 dari 10" tanpa siap ditanya panjangnya.
- **Bukti:** slide 12, 23, 24; Tabel 2.1 baris 2. **Cara menutup celahnya:** uji ulang di satu lintasan yang lebih panjang dan catat waktunya.

### 4. Simpang cuma 2 dari 3

- **Kenapa susah:** 67% di bawah target 95%, dan tiga kali uji terlalu sedikit untuk disimpulkan.
- **Jawab:** "Dua dari tiga benar. Satu salah sudah menurunkan 33 poin persen, jadi datanya belum cukup. Target ujinya minimal 40 simpang. Penyebab yang
  salah belum pasti; kemungkinannya S11 dan S12 meniru S7 dan S8, jadi robot mengira ada cabang di kanan. Firmware sudah ditambah fitur mengerem di cabang, baru diuji di simulator."
- **Jangan bilang:** "fitur rem sudah memperbaiki simpang".
- **Bukti:** Tabel 1.2 baris 4, Tabel 2.24.

### 5. Path planning sudah jalan di robot?

- **Kenapa susah:** ini judul proyeknya, tetapi buktinya baru simulasi. Belok 90 derajat memakai encoder, dan encoder kiri pernah hanya terbaca 0, 1,
  dan −1. Belum ada catatan bahwa itu sudah beres, dan hal ini belum tertulis di laporan.
- **Jawab:** "Belum terbukti di robot. Di CoppeliaSim dua rute lulus, berhenti 11 sampai 13 milimeter dari tujuan. Di robot rutenya menunggu encoder dan
  deteksi simpang beres."
- **Yang harus dicek dulu:** buka Tes motor di halaman web, putar roda kiri dengan tangan, lihat angkanya naik banyak atau tidak.
- **Bukti:** slide 7 dan 17, Tabel 2.1 baris 5, Tabel 2.8.

### 6. Kenapa pakai senter, lalu kenapa tanpa senter juga bisa?

- **Kenapa susah:** hasilnya sama, 5 dari 5 dan 5 dari 5, jadi gampang ditanya "terus senternya buat apa?".
- **Jawab:** "Sebelumnya, tanpa senter, sensor sulit membedakan garis dan robot sering keluar jalur. Jadi kalibrasinya kami lakukan dengan senter. Batas
  putih dan hitam tiap sensor tersimpan di robot, jadi setelah senter dilepas robot tetap memakai batas itu. Kalau kalibrasinya jelek, batasnya salah dan
  pembacaan garis ikut jelek."
- **Jangan bilang:** "sensornya jadi terlatih" atau "sensornya terbiasa". Sensor IR tidak punya memori. Yang tersimpan adalah angka kalibrasinya.
- **Angka:** beda hitam dikurangi putih 1.545 (S5) sampai 2.574 (S9), batas OK di firmware 1.000.
- **Kalau ditanya "jadi lampu wajib?":** "Belum terbukti. Kalibrasi tanpa senter belum kami bandingkan. LED kami siapkan sebagai cadangan."
- **Bukti:** Tabel 2.24 dan 2.25, slide 23, `mechanical/lampu-sensor/`.

### 7. OLED: dilepas atau dipakai?

- **Kenapa susah:** laporan dan slide 5, 10, 18 menulis OLED dilepas 13/12, sedangkan laporan bagian 2.2.19 menulis OLED bekerja.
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
- **Bukti:** slide 24 dan 27, Tabel 2.1, Tabel 2.12.

### 11. PCB sensor tanpa LED penerang, padahal QRE1113 punya LED (slide 19)

- **Kenapa susah:** QRE1113GR sudah berisi LED inframerah, jadi gampang ditanya "salahnya di mana?". Slide 21 juga menyebut penyebab lain, yaitu hubung singkat.
- **Jawab:** "LED inframerahnya ada dan selalu menyala, tetapi di robot kami belum cukup: garis baru terbaca jelas setelah disinari senter. Salahnya di
  perencanaan, karena kami tidak menguji satu sensor dulu sebelum mencetak PCB. Hubung singkat di kaki multiplexer itu masalah lain."
- **Kalau ditanya "mundurnya berapa lama?":** "Sekitar satu minggu. PCB pertama mulai kami solder 1 Desember, PCB utama pengganti kami ambil 8 Desember."
- **Jangan bilang:** "QRE1113 tidak punya LED" atau "LED putihnya sudah dipasang".
- **Bukti:** slide 19, 21, 22; laporan bagian 2.2.17 (dua paragraf terakhir); logbook pekan 14 dan 15; `hardware/sensor-tht/`.

## B. Angka yang sering membuat bingung

| Angka | Jawaban satu kalimat |
|---|---|
| Baterai lemah 3,2 V dan 3,4 V per sel | 3,2 adalah target motor mati, belum diuji; 3,4 (6,8 V total) adalah peringatan yang sudah ada di firmware |
| Percepatan 1,8 m/s² (slide 12) dan 0,8 m/s² (slide 28) | 1,8 dipakai untuk memilih motor supaya ada cadangan; 0,8 batas di firmware supaya hidung robot tidak terangkat |
| Daya 4,67 W, lama pakai 4,3 jam | Hitungan dari arus di datasheet, belum diukur di robot |
| PWM 65 = 25,5% = ±1,53 V (slide 13) | 65 ÷ 255 × 6 V; hitungan, belum diukur. Angka 100 di contoh koreksi belok hanya contoh, bukan hasil ukur |
| Torsi 0,125 kgf·cm | Kebutuhan tiap roda, sudah dikali faktor keamanan 2; motor mampu 0,20 menurut penjual |
| Massa ±315 g | Jumlah perkiraan tiap komponen, belum ditimbang |
| 47% harga kit | RAB bahan dibanding harga jual kit; tenaga kerja tidak termasuk |
| RPN 224 = 7 × 8 × 4 | Nilai S, O, dan D perkiraan kelompok, dipakai untuk menentukan urutan prioritas |
| 60 dari 60 di saringan noise | Simulator, 6 rute × 10 ulangan; belum diuji di robot |
| "LULUS" di hasil simulasi, "BELUM TERBUKTI" di Tabel 2.1 | Lulus simulasi hanya bukti pendukung; sasaran dinilai dari robot |
| 400 poin dan 20 kubus di optimasi trip dua rute (laporan) | Asumsi untuk contoh hitungan, bukan aturan lomba |
| Satu putaran roda 840 hitungan encoder | Memakai asumsi 7 pulsa per putaran motor, belum dicek |

## C. Bagian yang tidak cocok dan masih bisa dibetulkan

Sudah dibetulkan di laporan atas persetujuan Mararevi: Tabel 2.1 baris 8 (baterai lemah) sekarang BELUM TERBUKTI, dan bagian 1.3.1 menjelaskan ESP32 biasa tanpa
sensor jarak. Kalau angka 3,3 V yang dulu tertulis di baris 8 memang hasil ukur, simpan catatannya untuk ditunjukkan.

| Tempat | Masalah | Saran |
|---|---|---|
| Laporan Gambar 1.3 dan penjelasannya | Masih memakai tombol dan OLED | Tambah satu kalimat: rancangan alur awal, program sekarang di Gambar 2.1 |
| Slide 26, uji coba oleh pengguna 50% | Jadwalnya 21–25/12 dan belum ada hasil uji tertulis | Sepakati satu contoh kegiatan yang sudah dilakukan |
| Slide 16, 29 blok Mind+ | Belum pernah dicoba di aplikasi Mind+ | Katakan apa adanya; tunjukkan simulator web |
| Laporan, kantong pemberat "wajib diisi" | Belum ada catatan 4 mur M8 sudah dipasang | Cek robotnya sebelum tampil |

Slide 28 juga sudah dibetulkan: baris baterai terkuras sekarang menulis "rencana pemutusan firmware".

**Isian laporan:** semua tanda kuning sudah hilang (17/12). Yang masih menunggu kelompok: NIP dosen pembimbing (disediakan titik-titik), realisasi belanja dari
nota (Tabel 2.12 tertulis "Belum direkap"), dan berita acara yang sudah ditandatangani. Tabel 2.16 dan uji SOP oleh orang luar tertulis apa adanya: belum
dilakukan.

## D. Yang paling berguna dikerjakan sebelum tampil

1. Hafalkan jawaban nomor 1, 3, dan 6. Uji ulang robot sudah tidak sempat, jadi kecepatan dan Tabel 2.16 tetap "Belum diuji".
2. Kalau robot sempat dinyalakan, cek encoder kiri lewat Tes motor.
3. Kalau sempat, rekam video robot sampai finish sebagai cadangan kalau sensornya kambuh saat demo.
4. Achmad Iqbal Adiputra tertulis "Anggota" di slide 2 dan Lampiran A. Siapkan satu kalimat tentang bagian yang dikerjakan, karena bisa ditanya.

## E. Siapa belajar yang mana

| Anggota | Nomor di bagian A (sesuai pembagian slide usulan) |
|---|---|
| Achmad Iqbal Adiputra | 7, 10, dan tabel B baris massa serta 47% |
| Fernandy Raditya Wardhana | 8, 9, 3, dan tabel B baris percepatan, torsi, serta PWM |
| Adhityanoval Dewa Mahendra | 9, 5, 6, dan tabel B baris daya serta saringan noise |
| Mararevi Subagyo | 1–5 dan 10 |
| **Semua** | **1, 2, dan 3** |
