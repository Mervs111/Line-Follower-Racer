# Antisipasi tanya jawab presentasi akhir LFM X1 (17/12/2026)

Cara menjawab: sebut angkanya dulu, lalu asalnya, lalu tunjukkan berkasnya. Kalau datanya belum ada, katakan "belum kami
ukur" dan sebutkan cara ukurnya. Jangan melempar jawaban ke anggota lain: di panduan demo, menyerahkan jawaban ke anggota
lain hanya mendapat skor 1 dari 4 (unsur D4).

**Hal yang paling susah dijelaskan, lengkap dengan jawaban pendeknya, ada di `audit-susah-dijelaskan.md`; baca itu dulu.**

"Tabel" dan "Gambar" merujuk ke laporan akhir. Path dihitung dari akar repo.

## Sebelas angka yang wajib dihafal semua anggota

| No | Angka | Asalnya |
|---|---|---|
| 1 | **12 sensor, jarak 8 mm**, garis 20 mm | 20 / 8 = 2,5, jadi 2–3 sensor selalu di atas garis |
| 2 | **1 ms** per siklus kendali (1.000 kali per detik), Kp 0,07 dan Kd 3,5 | Laju ditetapkan di firmware; Kp dan Kd nilai awal dari simulasi, dipakai pada uji robot 17/12 (10 dari 10 sampai finish) |
| 3 | **0,94 m/s** kecepatan maksimum teoritis, sasaran ≥ 0,5 m/s | π × 0,036 × 500 / 60; untuk 0,5 m/s cukup 265 RPM (53%) |
| 4 | **0,125 kgf·cm** torsi yang dibutuhkan per roda, motor 0,20 (**1,6 kali**) | Massa 0,34 kg, percepatan 1,8 m/s², faktor keamanan 2 |
| 5 | **2,53–4,67 W** daya total | Arus tiap komponen dari datasheet, buck 85% |
| 6 | **3.000 mAh → 4,3–7,9 jam**, minimal 2,1 Ah | 7,4 V × 3 Ah × 0,9 = 20 Wh, dibagi daya |
| 7 | **Rp937.390**, batas Rp1.000.000, sisa **Rp62.610** | 862.390 + 50.000 + 25.000 (RAB 27/10/2026) |
| 8 | Simulasi **8,30 s / 12,6 mm** dan **5,69 s / 11,2 mm**, batas 30 mm | CoppeliaSim, 26/10/2026 |
| 9 | 16/12: kaki **14 (MUX_S2) dan 15 (GND)** terhubung singkat, **6 dari 12** sensor terbaca. 17/12: **12 dari 12** lolos kalibrasi, tetapi S6, S11, S12 masih kembar dengan S2, S7, S8 di rekaman 02.54 | Multimeter + angka berpasangan, misalnya S1/S5 = 621/629; rekaman 17/12 di `docs/data-uji/` (66 baris, beda rata-rata paling besar 13 dari 4.095) |
| 10 | **1 dari 10** sasaran lulus (biaya); risiko tertinggi **224** | Tabel 2.1; 7 × 8 × 4 |
| 11 | Uji robot 17/12: **10 dari 10** jalan sampai finish, simpang **2 dari 3** (67%) | Tabel 2.23 dan 2.24: 5 jalan dengan senter + 5 tanpa senter, Kp 0,07, Kd 3,5, PWM 65, lintasan 30–65 cm |
| 12 | Kalibrasi dengan senter: beda hitam − putih **1.545–2.574**, batas OK **1.000** | Tabel 2.25, dari halaman kalibrasi robot |

## Laporan dan keadaan terbaru: jangan sampai berbeda jawaban

Laporan sudah diperbarui per 17/12. Dua bagian di bawah ini sengaja menceritakan keadaan yang berbeda tanggal.

| Di laporan | Cara menjelaskannya |
|---|---|
| Bagian Q: hanya 6 dari 12 sensor terbaca | Itu keadaan 16/12. Bagian S adalah keadaan 17/12 |
| Bagian S: 12 sensor dan OLED bekerja | Artinya lolos kalibrasi dan robot bisa jalan. Rekaman 02.54 masih menunjukkan nilai kembar, jadi hubung singkatnya tetap akan dibersihkan |
| Kendali PID di tujuan dan kata kunci | Yang dipakai PD: suku integral tidak dipakai (Bab II) |
| Rute terpendek disebut Dijkstra dan BFS | Firmware memakai Dijkstra; di grid yang ruasnya sama panjang, panjang rutenya sama dengan BFS |
| Biaya Rp937.390 LULUS | Itu angka RAB. Realisasi dari nota belum direkap (Tabel 2.12 tertulis "Belum direkap") |

## A. Kendala sensor

### 1. Robotnya sudah bisa jalan di lintasan?

Sudah. Pada 17 Desember pagi robot sampai finish 10 dari 10 jalan, lima dengan senter dan lima tanpa senter, memakai Kp 0,07, Kd 3,5, dan
PWM 65. Yang belum memenuhi target adalah persimpangan, baru 2 dari 3 yang benar. Lintasannya masih pendek,
60, 45, 30, 50, dan 65 cm, dan kecepatannya belum bisa kami sebut karena waktunya tidak dicatat. Sehari sebelumnya hanya 6 dari 12 sensor yang terbaca, jadi hasil 16 Desember memang belum bagus.

**Berkas bukti:** Tabel 2.23 dan 2.24, `docs/logbook/logbook-utama.md` (16 dan 17/12/2026).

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

**Berkas bukti:** `docs/logbook/logbook-utama.md` (16/12/2026), Tabel 2.6 (S1–S12 = kanal I2–I13), `firmware/lib/LineFollower/src/Pins.h`.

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

**Berkas bukti:** `docs/logbook/logbook-utama.md` (14–16/12/2026), Tabel 2.7.

### 5. Katanya sensor rusak, kok sekarang bisa? Solusinya sudah diterapkan?

Perbaikan soldernya belum diterapkan. Pada 17 Desember ke-12 sensor lolos kalibrasi dan robot sampai finish 10 dari 10 jalan. Tetapi di rekaman
pukul 02.54 nilai S6, S11, dan S12 masih kembar dengan S2, S7, dan S8, jadi hubung singkat di kaki 14 dan 15 belum bisa kami nyatakan hilang.
Robot tetap bisa mengikuti garis karena S2 dan S7–S10 masih membaca kanalnya sendiri, tetapi simpang bisa salah terbaca. Rencananya: bersihkan sisi
dalam kaki, dan kalau masih terhubung, kaki 14 diangkat dan disambung langsung ke konektor pin 5, lalu 12 sensor dikalibrasi ulang. Cadangannya
PCB sensor THT rev A, sudah dirancang dengan DRC 0 error, tetapi belum dicetak.

**Berkas bukti:** `docs/data-uji/2026-12-17/`, `hardware/sensor-tht/README.md`, `docs/logbook/logbook-utama.md` (16 dan 17/12/2026), laporan bagian 2.2.17 dan 2.2.19.

### 5a. Senternya buat apa, kalau tanpa senter juga bisa?

Senter dipakai saat kalibrasi. Sebelumnya, tanpa senter, sensor sulit membedakan garis dan robot sering keluar jalur. Dengan senter, beda putih dan
hitam tiap sensor 1.545 sampai 2.574, di atas batas OK 1.000. Batas putih dan hitam itu tersimpan di memori robot, jadi setelah senter dilepas robot
tetap memakainya dan sampai finish 5 dari 5. Kalau kalibrasinya jelek, batasnya salah dan pembacaan garis ikut jelek, jadi kalibrasi diulang tiap
ganti lintasan atau cahaya. Kalibrasi tanpa senter belum kami bandingkan, jadi lampu belum terbukti wajib.

**Jangan bilang** "sensornya jadi terlatih": sensor IR tidak punya memori, yang tersimpan adalah angka kalibrasinya.

**Berkas bukti:** Tabel 2.24 dan 2.25.

## B. Kendali dan algoritma

### 6. Kenapa PD, bukan PID?

Suku integral terus menumpuk saat garis hilang, sehingga robot berbelok berlebihan setelah garis ketemu lagi. Untuk mengikuti garis,
P mengembalikan robot ke tengah dan D meredam ayunannya. Yang kami korbankan, galat tunak kecil tidak dihilangkan. Rumusnya
u = Kp · e + Kd · (e − e sebelumnya), dihitung tiap 1 ms.

**Berkas bukti:** Bab II bagian B, Tabel 2.14, `firmware/lib/LineFollower/src/LineFollower.cpp`.

### 7. Nilai Kp 0,07 dan Kd 3,5 dari mana? Sudah paling baik?

Itu nilai awal dari simulasi, yang kami ubah ke satuan firmware. Di simulasi Kp 0,006 meter per detik per milimeter; dikali 0,041 mm per
satuan posisi dan 300 PWM per meter per detik, hasilnya sekitar 0,074, dibulatkan 0,07. Pada uji 17 Desember nilai ini
sudah membawa robot sampai finish 10 dari 10 jalan dengan PWM 65. Nilai terbaik belum ada, karena nilai lain belum kami bandingkan: Kp
dinaikkan sampai robot berayun, lalu Kd dinaikkan sampai ayunannya teredam.

**Berkas bukti:** `firmware/lib/LineFollower/src/LineFollower.h`, `simulasi/README.md`, Tabel 2.17 (baris 2).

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

**Berkas bukti:** `docs/logbook/logbook-utama.md` (16/12/2026), `firmware/lib/LineFollower/src/LineFollower.cpp` (`median3`), `RobotConfig.h` (`BRANCH_CONFIRM`).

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
rutenya penuh belokan 90 derajat, dan logika yang sama lulus sampai 0,7 m/s di uji 2D. Pada uji robot 17 Desember kami memakai PWM 65 dari
255 supaya aman; di simulator itu ±0,14 m/s, jadi target 0,5 m/s belum dicapai dan PWM-nya harus dinaikkan bertahap. Kecepatan nyata belum
kami ukur.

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

Satu dari sepuluh, yaitu biaya, dan itu berdasarkan RAB. Delapan sasaran kinerja belum terbukti: ujinya sudah
dimulai dan robot sudah sampai finish 10 dari 10 jalan, tetapi kecepatan dan akurasinya belum terukur, dan simpangnya baru 2 dari 3 yang benar. Dokumentasi masih dilengkapi. Dua hal di firmware juga harus diubah dulu: berhenti saat
garis hilang di mode rute masih 1.500 ms, di atas sasaran ≤ 1 s, dan motor belum diputus di bawah 3,2 V per sel.

**Berkas bukti:** Tabel 2.1, Tabel 2.10, `docs/checklist-uji-data.md` (27 data, 34 uji).

### 24. Kenapa angka sasarannya sebesar itu?

Akurasi 2 mm adalah 10% lebar garis 20 mm dan seperempat jarak sensor 8 mm. Kecepatan 0,5 m/s adalah ±53% dari kecepatan maksimum, supaya ada
cadangan untuk koreksi. Berhenti ≤ 1 s berarti pada 0,5 m/s robot maju paling jauh 50 cm, seperempat jarak dua jalur panjang arena (±2 m). Sasaran ini dulu 500 ms, dilonggarkan jadi 1 s pada 21/12. Batas 30 mm dipilih karena
lebih kecil dari kubus lomba 40 mm. Dasar angka keterulangan 5% dan deteksi simpang 95% belum kami tulis di laporan.

**Berkas bukti:** Tabel 1.2 (kolom dasar angka), `docs/charter.md` bagian 6.

### 25. Realisasi biayanya berapa?

Rencananya Rp937.390, dengan sisa Rp62.610 dari batas satu juta. Realisasinya belum selesai kami rekap dari nota, jadi angkanya belum bisa kami
sebut. Setelah RAB disusun ada perubahan: PCB sensor dan PCB utama dicetak ulang, BMS 3S diganti 2S, dan ban silikon dibeli jadi. Kalau total
notanya lewat satu juta, status sasaran biaya akan kami ubah.

**Berkas bukti:** Tabel 2.9, Tabel 2.12 (kolom realisasi "Belum direkap"), `docs/charter.md` bagian 8. Nota: **[bawa; belum ada di repo]**.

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
| Tunjukkan satu keadaan yang gagal, dan sebabnya | Nomor 2 sampai 5; kegagalan lain: velg longgar, ESP32 tidak menyala dari baterai (Tabel 2.7) |
| Batas ruang kerja, dan bedanya dengan merancang arsitektur IoT | Rute terpendek berlaku di grid bersudut 90 derajat, di firmware paling besar 8 × 8 simpul. Di sisi IoT, robot memancarkan Wi-Fi dan menyajikan halaman web sendiri, tanpa server luar; saat lomba Wi-Fi wajib dimatikan |

## Latihan silang (unsur D4)

Penguji menunjuk satu anggota secara acak. Tiap orang menguasai bloknya sendiri **dan** satu blok anggota lain, dengan angkanya.

| Anggota | Blok sendiri (usulan) | Nomor yang dilatih juga |
|---|---|---|
| Achmad Iqbal Adiputra | Slide 1–6 | 1–5, 18, 19 |
| Fernandy Raditya Wardhana | Slide 7–13 | 1–5, 21, 22, 25 |
| Adhityanoval Dewa Mahendra | Slide 14–18 | 1–5, 6, 8, 17 |
| Mararevi Subagyo | Slide 19–30 | 14, 18, 22, 30 |

## Data yang belum ada: jawab "belum diukur", jangan menebak

- Akurasi posisi, kecepatan, keterulangan waktu, path planning, dan titik berhenti di robot, serta Tabel 2.16.
- Penyebab sensor dan OLED pulih pada 17/12, dan penyebab simpang pertama salah.
- Hambatan kaki 14–15 dalam ohm, dan titik pasti hubung singkatnya.
- Bacaan sensor dalam berkas `.csv`; angka sensor sekarang hanya tercatat di `docs/logbook/logbook-utama.md`.
- Nilai Kp dan Kd terbaik; yang ada baru nilai awal yang dipakai pada uji 17/12 (Tabel 2.17).
- Massa robot hasil timbang, arus nyata, kapasitas asli sel, dan pulsa encoder per putaran.
- Realisasi belanja per nota, termasuk cetak ulang dua PCB.
- Peran tiap anggota, tanggal target perbaikan sensor, dan apakah pemberat serta BMS 2S sudah terpasang.
- Uji coba ke siswa dan uji prosedur oleh orang di luar kelompok (Lampiran F laporan).
