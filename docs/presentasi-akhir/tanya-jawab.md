# Antisipasi tanya jawab presentasi akhir LFM X1 (17/12/2026)

Cara menjawab: sebut angkanya dulu, lalu asalnya, lalu tunjukkan berkasnya. Kalau datanya belum ada, katakan "belum kami
ukur" dan sebutkan cara ukurnya. Jangan melempar jawaban ke anggota lain: di panduan demo, menyerahkan jawaban ke anggota
lain hanya mendapat skor 1 dari 4 (unsur D4).

"Tabel" dan "Gambar" merujuk ke laporan akhir. Path dihitung dari akar repo.

## Sepuluh angka yang wajib dihafal semua anggota

| No | Angka | Asalnya |
|---|---|---|
| 1 | **12 sensor, jarak 8 mm**, garis 20 mm | 20 / 8 = 2,5, jadi 2–3 sensor selalu di atas garis |
| 2 | **1 ms** per siklus kendali (1.000 kali per detik), Kp 0,07 dan Kd 3,5 | Laju ditetapkan di firmware; Kp dan Kd nilai awal dari simulasi, belum disetel di lintasan |
| 3 | **0,94 m/s** kecepatan maksimum teoritis, sasaran ≥ 0,5 m/s | π × 0,036 × 500 / 60; untuk 0,5 m/s cukup 265 RPM (53%) |
| 4 | **0,125 kgf·cm** torsi yang dibutuhkan per roda, motor 0,20 (**1,6 kali**) | Massa 0,34 kg, percepatan 1,8 m/s², faktor keamanan 2 |
| 5 | **2,53–4,67 W** daya total | Arus tiap komponen dari datasheet, buck 85% |
| 6 | **3.000 mAh → 4,3–7,9 jam**, minimal 2,1 Ah | 7,4 V × 3 Ah × 0,9 = 20 Wh, dibagi daya |
| 7 | **Rp937.390**, batas Rp1.000.000, sisa **Rp62.610** | 862.390 + 50.000 + 25.000 (RAB 27/10/2026) |
| 8 | Simulasi **8,30 s / 12,6 mm** dan **5,69 s / 11,2 mm**, batas 30 mm | CoppeliaSim, 26/10/2026 |
| 9 | Kaki **14 (MUX_S2) dan 15 (GND)** terhubung singkat, **6 dari 12** sensor yang terbaca | Multimeter + angka berpasangan, misalnya S1/S5 = 621/629 |
| 10 | **1 dari 10** sasaran lulus (biaya); risiko tertinggi **224** | Tabel 2.1; 7 × 8 × 4 |

## Laporan dan keadaan terbaru: jangan sampai berbeda jawaban

Laporan ditulis per 15/12. Kalau penguji membaca bagian ini, pakai kolom kanan.

| Tertulis di laporan | Yang benar sekarang |
|---|---|
| S7–S12 bermasalah, dugaan MUX_S3 atau via +3V3 (Tabel 2.7, 2.15) | Penyebabnya MUX_S2 (kaki 14) terhubung singkat ke GND (kaki 15), ditemukan 16/12 |
| S1–S6 bekerja (Ringkasan) | S5 dan S6 sebenarnya salinan S1 dan S2; S3 dan S4 membaca kanal kosong |
| Kendali PID (Ringkasan) | Yang dipakai PD: suku integral tidak dipakai (Bab II bagian B) |
| Rute terpendek dengan BFS | Di firmware memakai Dijkstra; di grid panjang rutenya sama dengan BFS |
| Realisasi Rp937.390 (Tabel 2.1) | Itu angka RAB. Realisasi dari nota belum direkap (Tabel 2.12 masih kosong) |
| Saringan noise belum ditulis | Ditambahkan 16/12, baru diuji di simulator |

## A. Kendala sensor

### 1. Kenapa robotnya belum bisa jalan di lintasan?

Karena dari 12 sensor, hanya 6 yang benar-benar terbaca: S1, S2, S7, S8, S9, dan S10. S5 dan S6 menyalin S1 dan S2, S11 dan S12
menyalin S7 dan S8, lalu S3 dan S4 membaca kanal kosong. Posisi garis yang dihitung jadi salah, jadi hasil
uji lintasan yang sudah kami mulai belum bagus dan harus diulang.
Motor dan halaman kontrolnya sudah berfungsi, robot sudah bisa dikemudikan dari laptop.

**Berkas bukti:** `docs/log-kerja.md` (16/12/2026), `hardware/sensor-garis/cek-mux-s2.png`, Tabel 2.7.

### 2. Bagaimana kalian yakin penyebabnya hubung singkat, bukan sensor yang rusak?

Ada tiga bukti yang cocok. Pertama, uji kanal dari halaman web (16/12 pukul 18.49): delapan pasang kanal yang hanya berbeda di bit S2
semuanya bernilai hampir sama, misalnya kanal 8 dan 12 (2581 dan 2578), 9 dan 13 (2402 dan 2406). Kanal 14 dan 15 yang kosong pun
membaca nilai S9 dan S10 (1520/1517 dan 1386/1391). Kedua, angkanya juga berpasangan di permukaan putih: S1/S5 621/629, S2/S6 42/50,
S7/S11 832/838, dan S8/S12 658/656, dari skala 0–4.095. Pola itu persis seperti kalau bit S2 selalu nol. Ketiga, multimeter berbunyi di antara kaki 14
dan 15, padahal di rancangan keduanya tidak tersambung. Nilai hambatannya dalam ohm belum kami catat.

Kalau diminta menjelaskan polanya di papan tulis:

| Sensor | Kanal yang diminta (S3 S2 S1 S0) | Kalau S2 selalu 0 | Yang terbaca |
|---|---|---|---|
| S3, S4 | I4 (0100), I5 (0101) | I0, I1 | kosong |
| S5, S6 | I6 (0110), I7 (0111) | I2, I3 | S1, S2 |
| S11, S12 | I12 (1100), I13 (1101) | I8, I9 | S7, S8 |
| S1, S2, S7–S10 | I2, I3, I8–I11 | tetap | sensornya sendiri |

**Berkas bukti:** `docs/log-kerja.md` (16/12/2026), Tabel 2.6 (S1–S12 = kanal I2–I13), `firmware/lib/LineFollower/src/Pins.h`.

### 3. Kenapa hubung singkat itu bisa terjadi?

Dugaan kami dari penyolderan, bukan dari rancangan. Jarak antarkaki IC 1,27 mm dan lebar pad 0,5 mm, jadi selanya hanya 0,77 mm dan
mudah dijembatani solder, termasuk di sisi dalam yang tidak terlihat. Di KiCad pemeriksaan DRC hasilnya 0 error. Titik pastinya
belum kami temukan; yang dicurigai sisi dalam kaki, sisi luar kaki, dan solderan konektor pin 5. Pengukuran ulang dengan
kabel konektor dilepas juga belum tercatat.

**Berkas bukti:** `hardware/sensor-garis/cek-mux-s2.png` (tiga titik cek), `hardware/sensor-garis/REVISI.md` (pad dan DRC).

### 4. Kenapa baru ketahuan sekarang? Di laporan kalian menulis S7–S12.

Karena sensor yang salah tetap memberi angka yang terlihat wajar, hanya saja itu angka sensor lain. Kalibrasinya pun tampak berhasil di
12 sensor, jadi kami sempat mengejar dugaan yang salah, yaitu jalur MUX_S3. Baru pada 16 Desember angkanya kami bandingkan
berpasangan dan kami ukur dengan multimeter. Pelajarannya, kontinuitas antarkaki IC harus dicek tepat setelah menyolder, sebelum
robot dirakit.

**Berkas bukti:** `docs/log-kerja.md` (14–16/12/2026), Tabel 2.7.

### 5. Solusinya sudah ketemu, kenapa belum diterapkan? Kapan selesai?

Penyebabnya baru ditemukan 16 Desember, sehari sebelum presentasi. Pembersihan solder pertama sudah dicoba, tetapi multimeter
masih berbunyi. Berikutnya sisi dalam kaki dibersihkan; kalau gagal, kaki 14 diangkat dan disambung langsung ke konektor pin 5, lalu
12 sensor dikalibrasi ulang. Cadangannya PCB sensor THT rev A yang sudah dirancang dengan DRC 0 error, tetapi belum dicetak.
Tanggal selesai: **[belum ditetapkan, sepakati sebelum tampil]**.

**Berkas bukti:** `hardware/sensor-tht/README.md`, `docs/log-kerja.md` (16/12/2026).

## B. Kendali dan algoritma

### 6. Kenapa PD, bukan PID?

Suku integral terus menumpuk saat garis hilang, sehingga robot berbelok berlebihan setelah garis ketemu lagi. Untuk mengikuti garis,
P mengembalikan robot ke tengah dan D meredam ayunannya. Yang kami korbankan, galat tunak kecil tidak dihilangkan. Rumusnya
u = Kp · e + Kd · (e − e sebelumnya), dihitung tiap 1 ms.

**Berkas bukti:** Bab II bagian B, Tabel 2.14, `firmware/lib/LineFollower/src/LineFollower.cpp`.

### 7. Nilai Kp 0,07 dan Kd 3,5 dari mana? Sudah paling baik?

Itu nilai awal dari simulasi, yang kami ubah ke satuan firmware. Di simulasi Kp 0,006 meter per detik per milimeter; dikali 0,041 mm per
satuan posisi dan 300 PWM per meter per detik, hasilnya sekitar 0,074, dibulatkan 0,07. Nilai terbaik belum ada, karena harus disetel di
lintasan: Kp dinaikkan sampai robot berayun, lalu Kd dinaikkan sampai ayunannya teredam.

**Berkas bukti:** `firmware/lib/LineFollower/src/LineFollower.h`, `simulasi/README.md`, Tabel 2.17 (set hasil setel masih kosong).

### 8. Kenapa path planning-nya pakai peta yang ditentukan di awal, bukan pemetaan otonom?

Itu usulan dosen pembimbing pada 26 Oktober, karena pemetaan otonom terlalu lama dikerjakan. Rutenya ditulis sebagai urutan indeks: tunggu
pola persimpangan, lakukan aksi, lalu ikuti garis. Di arena lomba bentuk lintasannya sudah diketahui, jadi robot tidak perlu menjelajah.
Yang dikorbankan, kalau lintasannya berubah, rutenya harus ditulis ulang.

**Berkas bukti:** `docs/charter.md` bagian 4, Bab I.1 dan I.2, `simulasi/lfm_control.py`.

### 9. Rute terpendeknya pakai algoritma apa?

Di firmware kami memakai Dijkstra. Semua ruas di grid sama panjang, jadi panjang rutenya sama dengan BFS yang ditulis di laporan. Kalau
ada dua rute yang sama panjang, robot memilih yang beloknya paling sedikit, karena tiap belok kami beri biaya tambahan kecil. Simpul yang
terhalang bisa ditandai supaya dihindari.

**Berkas bukti:** `firmware/lib/LineFollower/src/LfRoute.cpp` (fungsi `planGridRoute`), `simulasi/hasil/coppeliasim_bfs.json`.

### 10. Tanpa IMU, bagaimana robot belok 90 derajat?

Dihitung dari encoder, sesuai arahan dosen 9 Oktober. Satu putaran roda 840 hitungan, jadi belok 90 derajat kira-kira 572 hitungan, atau
0,16 derajat per hitungan. Setelah robot berputar minimal 60 derajat, sensor tengah mengunci garis, supaya selip roda terkoreksi. Angka 840
memakai asumsi 7 pulsa per putaran motor, dan belum kami ukur di robot.

**Berkas bukti:** `docs/laporan/rincian-perhitungan.md` butir 6, `firmware/lib/LineFollower/src/RobotConfig.h` (`TURN_MIN_DEG`).

### 11. Bagaimana kalian mengatasi gangguan (noise) sensor?

Ada dua lapis. Nilai tiap sensor diambil dari nilai tengah tiga bacaan terakhir, dan persimpangan baru diakui setelah terlihat tiga bacaan
berturut-turut. Di simulator dengan lonjakan buatan 0,02% per bacaan, kelulusannya naik dari 20/60 menjadi 60/60. Akibatnya robot terlambat
±3 ms, atau ±1,5 mm pada 0,5 m/s. Ini belum diuji di robot, dan lonjakan dua bacaan berturut-turut masih bisa lolos.

**Berkas bukti:** `docs/log-kerja.md` (16/12/2026), `firmware/lib/LineFollower/src/LineFollower.cpp` (`median3`), `RobotConfig.h` (`BRANCH_CONFIRM`).

## C. Elektronik

### 12. Kenapa ESP32, bukan Arduino seperti kitnya?

ESP32 berjalan di 240 MHz dengan dua inti, dan Wi-Fi-nya sudah ada di dalam, untuk halaman kontrol dan pengiriman program. Harganya
Rp65.900, sedangkan ESP32-S3 di atas Rp130.000. Yang dikorbankan, ADC2 tidak bisa dipakai bersama Wi-Fi, jadi sensor dan baterai hanya
memakai ADC1.

**Berkas bukti:** Tabel 1.1, Tabel 2.14, `docs/charter.md` bagian 8.

### 13. Kenapa sensornya lewat multiplexer, tidak langsung ke ESP32?

Karena 12 sensor cukup memakai 5 pin: 1 pin baca dan 4 pin pemilih kanal. Membaca 12 sensor butuh ±0,36 ms, jadi masih muat dalam siklus
1 ms. IC-nya Rp20.000, sedangkan modul jadi Rp35.000. Yang dikorbankan, satu IC menjadi titik gagal tunggal, dan itulah yang kami alami
sekarang.

**Berkas bukti:** Tabel 2.14, Tabel 2.6, `docs/laporan/rincian-perhitungan.md` Tabel 2.11.

### 14. Kenapa memilih QRE1113, bukan TCRT5000?

LED inframerah dan fototransistornya sudah satu kemasan, hanya 2,9 × 3,6 mm, jadi bisa dipasang rapat 8 mm dan dekat lantai. Dengan garis 20 mm,
selalu ada 2–3 sensor yang melihat garis. Yang dikorbankan, sensor SMD sulit disolder dan diperbaiki dengan tangan, dan harganya Rp15.000 per
buah sehingga kami beli tanpa cadangan.

**Berkas bukti:** Tabel 2.14, `docs/charter.md` bagian 8, `hardware/sensor-garis/sensor-garis.kicad_pcb`.

### 15. Apa itu PCB tanpa PTH, dan apa akibatnya?

PTH adalah lubang yang dindingnya berlapis tembaga, jadi sisi atas dan bawah otomatis tersambung. Tempat cetak kami tidak menyediakannya,
jadi di PCB utama 51 via dibuat dari kawat yang disolder di dua sisi. Akibatnya pernah kami alami: ESP32 tidak menyala dari baterai sampai
kaki 1 dioda D1 dan kaki 3 transistor Q1 disolder dari sisi atas.

**Berkas bukti:** `hardware/pcb-utama/tanpa-pth/README.md`, Tabel 2.7 (12/12/2026), Tabel 2.10.

## D. Perhitungan

### 16. Kenapa robotnya lambat?

Sasaran kami minimal 0,5 m/s, dan batas teoritis motornya 0,94 m/s. Kami memilih motor 500 RPM karena versi itu punya encoder; versi
1000 RPM di toko yang sama tidak punya, padahal encoder kami perlukan untuk belok tanpa IMU. Di simulasi robot dijalankan 0,4 m/s karena
rutenya penuh belokan 90 derajat, dan logika yang sama lulus sampai 0,7 m/s di uji 2D. Kecepatan nyata belum kami ukur.

**Berkas bukti:** Tabel 2.5, Tabel 2.14, `simulasi/README.md`.

### 17. Coba jelaskan hitungan torsinya.

Gaya dorongnya 0,34 kg × (1,8 + 0,02 × 9,81) = 0,679 N. Dikali jari-jari roda 18 mm, hasilnya 12,2 N·mm untuk dua roda, jadi 6,1 N·mm per
roda. Dikali faktor keamanan 2, menjadi 12,2 N·mm atau 0,125 kgf·cm. Motornya 0,20 kgf·cm, jadi 1,6 kali kebutuhan.

**Berkas bukti:** Bab II bagian C, `docs/laporan/rincian-perhitungan.md` Tabel 2.6 dan 2.7. Asumsi: hambatan gulir 0,02; torsi motor dari penjual.

### 18. Total dayanya berapa watt, dan dari mana?

Antara 2,53 W saat ringan dan 4,67 W saat berat. Rel 5 V memakai 308–448 mA: LED sensor 189 mA, ESP32 100–240 mA, encoder 14 mA, dan logika
5 mA. Dibagi efisiensi buck 85%, jadi 1,81–2,63 W, lalu ditambah dua motor 0,72–2,04 W. Angkanya dari datasheet dan data penjual; arus nyata di
robot belum kami ukur.

**Berkas bukti:** Tabel 2.4, `docs/laporan/rincian-perhitungan.md` Tabel 2.13 (sumber tiap angka).

### 19. Kenapa kapasitas baterainya 3.000 mAh?

Sasaran kami robot berjalan sekitar 3 jam pada beban berat. Kebutuhannya 4,67 W × 3 jam dibagi (7,4 V × 0,9), yaitu minimal 2,1 Ah. Dengan
3.000 mAh cadangannya 1,4 kali, dan masih di bawah batas lomba 4.000 mAh. Dua sel dirangkai seri, jadi tegangannya 7,4 V tetapi
kapasitasnya tetap 3.000. Kapasitas asli sel belum diukur; kalau ternyata 2.000, robot tahan ±2,8 jam.

**Berkas bukti:** Bab II bagian C, Tabel 2.5, `docs/GUIDEBOOK SD.pdf`.

### 20. Apa rumusan optimasinya, dan kendala mana yang mengikat?

Kami mencari jumlah mur pemberat di hidung, n, yang membuat batas percepatan sebesar mungkin sebelum hidung terangkat. Kendala yang
mengikat adalah massa maksimal 350 g. Optimumnya n = 6 dengan massa 345,7 g, karena n = 7 sudah 350,9 g. Kami memilih n = 4, yaitu 335,3 g dan
2,54 m/s², karena massa komponen masih perkiraan dan kami butuh cadangan.

**Berkas bukti:** Tabel 2.13, `docs/laporan/rincian-perhitungan.md` bagian L. Robot belum ditimbang, dan pemasangan mur pemberat perlu dicek.

## E. Simulasi dan pemrograman blok

### 21. Seberapa bisa dipercaya simulasinya?

Simulasi kami pakai untuk membuktikan logika, bukan kinerja robot. Di CoppeliaSim dua rute lulus, berhenti 12,6 dan 11,2 mm dari tujuan,
dan di uji 2D lulus 25 dari 25. Batasannya, modelnya dibuat 26 Oktober: roda 34 mm, jarak ban 91 mm, dan massa ±0,22 kg, sedangkan robot
sekarang 36 mm, 98 mm, dan ±0,335 kg. Karena itu sasaran kinerja tetap kami tulis belum terbukti.

**Berkas bukti:** Tabel 2.8, `simulasi/README.md`, `simulasi/hasil/coppeliasim_slide.json` dan `.mp4`.

### 22. Kenapa ada dua jalur blok? Sudah dicoba ke siswa?

Mind+ berisi 29 blok yang diterjemahkan ke C++, jadi programnya dikompilasi langsung untuk ESP32. Simulator web berisi 18 blok, supaya siswa
bisa mencoba dulu tanpa robot, dengan library robot yang sama. Yang dikorbankan, ada dua jalur yang harus dirawat. Hasil uji ke siswa belum
ada, dan blok Mind+ belum dicoba di aplikasinya.

**Berkas bukti:** `docs/panduan-blok.md`, `mindplus-ext/lfm-x1/`, `simulasi/simulator-web/simulator.html`, Tabel 2.2.

## F. Sasaran, biaya, dan pembandingan

### 23. Berapa sasaran yang tercapai?

Satu dari sepuluh, yaitu biaya, dan itu berdasarkan RAB. Delapan sasaran kinerja belum terbukti: ujinya sudah dimulai, tetapi
hasilnya belum bagus karena sensor salah baca, jadi harus diulang setelah diperbaiki. Dokumentasi masih dilengkapi. Dua hal di firmware juga harus diubah dulu: berhenti saat
garis hilang masih 1.000–1.500 ms dari sasaran 500 ms, dan motor belum diputus di bawah 3,2 V per sel.

**Berkas bukti:** Tabel 2.1, Tabel 2.10, `docs/checklist-uji-data.md` (27 data, 34 uji).

### 24. Kenapa angka sasarannya sebesar itu?

Akurasi 2 mm adalah 10% lebar garis 20 mm dan seperempat jarak sensor 8 mm. Kecepatan 0,5 m/s adalah ±53% dari kecepatan maksimum, supaya ada
cadangan untuk koreksi. Berhenti 500 ms berarti robot maju paling jauh 25 cm, lebih pendek dari jarak antarsimpang. Batas 30 mm dipilih karena
lebih kecil dari kubus lomba 40 mm. Dasar angka keterulangan 5% dan deteksi simpang 95% belum kami tulis di laporan.

**Berkas bukti:** Tabel 1.2 (kolom dasar angka), `docs/charter.md` bagian 6.

### 25. Realisasi biayanya berapa?

Rencananya Rp937.390, dengan sisa Rp62.610 dari batas satu juta. Realisasinya belum selesai kami rekap dari nota, jadi angkanya belum bisa kami
sebut. Setelah RAB disusun ada perubahan: PCB sensor dan PCB utama dicetak ulang, BMS 3S diganti 2S, dan ban silikon dibeli jadi. Kalau total
notanya lewat satu juta, status sasaran biaya akan kami ubah.

**Berkas bukti:** Tabel 2.9, Tabel 2.12 (kolom realisasi masih kosong), `docs/charter.md` bagian 8. Nota: **[bawa; belum ada di repo]**.

### 26. Apa bedanya dengan kit Ichiduino Pro?

Biaya bahannya Rp937.390, sekitar 47% dari harga jual kit Rp1.999.999, dan itu belum termasuk ongkos kerja kami. Jumlah sensornya sama, 12. Yang
berbeda, aksi robot kami diukur dengan encoder, programnya bisa dicoba dulu di simulator, dan baterainya 3.000 mAh dari 400 mAh. Kitnya hanya
pembanding; kecepatan dan ketahanan baterai kit belum kami ukur.

**Berkas bukti:** Tabel 1.1, `docs/pedoman-ringkas.md` (spesifikasi kit).

### 27. Rancangan mana yang kalian tolak, dan apa yang dikorbankan?

Contohnya motor 1000 RPM. Kecepatannya bisa ±1,9 m/s, tetapi tidak punya encoder, jadi kami tolak dan kami mengorbankan kecepatan demi belok
yang terukur. Contoh kedua, driver L298N kami tolak demi TB6612 yang lebih efisien dan kecil, dengan mengorbankan arus maksimum. Semuanya ada
sepuluh keputusan yang kami bandingkan.

**Berkas bukti:** Tabel 2.14.

## G. Bahaya dan keselamatan

### 28. Risiko tertingginya apa, dan pencegahannya sudah terpasang?

Yang tertinggi sensor, 7 × 8 × 4 = 224. Lalu baterai terkuras 9 × 4 × 5 = 180, dan velg lepas 6 × 7 × 4 = 168. Pencegahannya baru sebagian:
sensor yang gagal kalibrasi dimatikan dan peringatan baterai di 6,8 V sudah ada di firmware, sedangkan pemutusan motor di bawah 3,2 V per sel dan
velg dengan rusuk penjepit belum terpasang. Skornya usulan kami, dan sebab risiko pertama harus diperbarui menjadi hubung singkat MUX_S2.

**Berkas bukti:** Tabel 2.15, `mechanical/cetak-x1/README.md`, `firmware/lib/LineFollower/src/RobotConfig.h` (`VBAT_LOW_MV`). Terpasangnya BMS 2S: **[cek di robot]**.

### 29. Apa batas kerja aman robot ini?

Percepatannya kami batasi 0,8 m/s² di firmware, sedangkan hidung mulai terangkat di 2,5 m/s² kalau empat pemberat terpasang. Motor berhenti kalau
garis hilang 1.000–1.500 ms, atau kalau STOP ditekan. Tegangan motor 6 V dijaga dengan membatasi PWM, yaitu 71% saat baterai penuh 8,4 V. Saat
ESP32 baru menyala, driver motor dalam keadaan mati. Semua batas ini dari rancangan, dan pengujiannya di robot belum selesai.

**Berkas bukti:** `firmware/lib/LineFollower/src/RobotConfig.h`, `docs/laporan/rincian-perhitungan.md` Tabel 2.5 dan 2.9, Tabel 2.15.

## H. Menjalankan berkas

### 30. Boleh kami jalankan sendiri? Coba ubah satu titik rutenya.

Boleh. `simulator.html` cukup diklik dua kali, pilih contoh, lalu tekan Jalankan. Untuk uji 2D, dari folder `simulasi` jalankan
`py test_2d.py`; hasilnya 8,18 s dan berhenti 8,9 mm dari tujuan, sama dengan Tabel 2.8 setelah dibulatkan. Kalau tujuannya diubah dari (3,3) ke
(3,2), waktunya turun dari 5,63 s menjadi 4,80 s, karena rutenya satu ruas lebih pendek.

| Perintah (dari folder `simulasi`) | Hasil saat dicek 16/12/2026 |
|---|---|
| `py test_2d.py` | 8,18 s, 8,9 mm |
| `py test_2d.py --scenario bfs` | 5,63 s, 7,9 mm |
| `py test_2d.py --scenario bfs --goal 3,2` | 4,80 s, 2,9 mm |
| `py test_2d.py --speed 0.7` | 6,92 s, 7,1 mm |

**Berkas bukti:** `simulasi/README.md`, `simulasi/simulator-web/README.md`. Sekali di awal: `py -m pip install -r requirements.txt`. CoppeliaSim
harus dipasang dulu, jadi di tempat cukup putar videonya. Uji perintah ini di laptop anggota lain sebelum tampil (unsur D3).

## Pertanyaan perseorangan di berita acara (pedoman, Lampiran F)

Tiap anggota menjawab sendiri dengan berkas terbuka. Contoh pertanyaannya ditulis untuk lengan robot; ini padanannya di robot kita.

| Pertanyaan pedoman | Jawaban kita |
|---|---|
| Di titik mana kecepatan paling tinggi pada rekaman, dan mengapa? | Di ruas lurus: ±0,4 m/s, puncaknya 0,41 m/s di sekitar detik 7,8, di ruas terakhir menuju tujuan, karena di situ robot tidak sedang belok. Dihitung dari posisi tiap 0,05 s di `simulasi/hasil/coppeliasim_slide.json` (simulasi, bukan robot asli) |
| Ubah satu titik lintasan, jalankan ulang, apa yang berubah? | Nomor 30 |
| Dari rancangan yang dibandingkan, mana yang ditolak dan apa yang dikorbankan? | Nomor 27 |
| Tunjukkan satu keadaan yang gagal, dan sebabnya | Nomor 1 sampai 4; kegagalan lain: velg longgar, ESP32 tidak menyala dari baterai (Tabel 2.7) |
| Batas ruang kerja, dan bedanya dengan merancang arsitektur IoT | Rute terpendek berlaku di grid bersudut 90 derajat, di firmware paling besar 8 × 8 simpul. Di sisi IoT, robot memancarkan Wi-Fi dan menyajikan halaman web sendiri, tanpa server luar; saat lomba Wi-Fi wajib dimatikan |

## Latihan silang (unsur D4)

Penguji menunjuk satu anggota secara acak. Tiap orang menguasai bloknya sendiri **dan** satu blok anggota lain, dengan angkanya.

| Anggota | Blok sendiri (usulan) | Nomor yang dilatih juga |
|---|---|---|
| Achmad Iqbal Adiputra | Slide 1–6 | 1–5, 18, 19 |
| Fernandy Raditya Wardhana | Slide 7–11 | 1–5, 21, 22, 25 |
| Adhityanoval Dewa Mahendra | Slide 12–16 | 1–5, 6, 8, 17 |
| Mararevi Subagyo | Slide 17–26 | 14, 18, 22, 30 |

## Data yang belum ada: jawab "belum diukur", jangan menebak

- Semua hasil uji sasaran 1–8 di robot, dan tiga ulangan berturut-turut (Tabel 2.16).
- Hambatan kaki 14–15 dalam ohm, dan titik pasti hubung singkatnya.
- Bacaan sensor dalam berkas `.csv`; angka sensor sekarang hanya tercatat di `docs/log-kerja.md`.
- Nilai Kp dan Kd hasil penyetelan (Tabel 2.17).
- Massa robot hasil timbang, arus nyata, kapasitas asli sel, dan pulsa encoder per putaran.
- Realisasi belanja per nota, termasuk cetak ulang dua PCB.
- Peran tiap anggota, tanggal target perbaikan sensor, dan apakah pemberat serta BMS 2S sudah terpasang.
- Uji coba ke siswa dan uji prosedur oleh orang di luar kelompok (Lampiran F laporan).
