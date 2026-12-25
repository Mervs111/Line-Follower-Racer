# Katalog data proyek LFM-X1 (bahan laporan dan PPT)

Disusun 21/12/2026 hanya dengan membaca repo `C:\ITS\Line-Follower-Racer`. Tidak ada berkas repo yang diubah. Semua angka
disalin dari berkas yang disebut di kolom sumber; angka yang saya hitung sendiri dari data mentah ditandai **(hitung katalog)**.
Path di bawah relatif terhadap akar repo.

Jenis data:

- **A** = data uji robot asli (diukur di robot / perangkat keras)
- **B** = simulasi (uji 2D Python, CoppeliaSim, simulator web WebAssembly + `simulasi/uji-sasaran/`, Wokwi)
- **C** = perhitungan / rancangan (rumus, datasheet, listing)
- **D** = anggaran / RAB
- **E** = dokumen ukuran / spesifikasi (konstanta firmware, ukuran mekanik, hasil ukur komponen)

Catatan versi firmware (penting untuk menafsirkan data A): data 16–17/12 dan konsol web "semalam" (sebelum 21/12) memakai
**versi Kamis 17/12** (berhenti sesudah garis hilang 1.000 ms ikut garis / 1.500 ms rute, ada bug `millis() | 1`). Data
kotak hitam 21/12 memakai **versi Kamis + tambalan 21/12** (garis hilang 350 ms, kalibrasi terkunci, bug dibetulkan,
`ENC_R_INVERT = false`). Simulator web memakai library firmware yang dikompilasi ke WebAssembly.

---

## 1. Tabel katalog

| Jenis | Tanggal | Berkas | Apa yang diukur / dihitung | Angka kunci | Keandalan |
|---|---|---|---|---|---|
| A | 21/12 | `docs/data-uji/tabel-hasil-uji-21-12.md` | Rangkuman 10 sasaran dari kotak hitam + video | LULUS 7, 9; GAGAL 2, 3, 5; BELUM TERBUKTI 1, 4, 6, 8 | Tinggi: semua angka dari rekaman robot, tidak diubah |
| A | 21/12 | `docs/data-uji/kotak-2026-12-21_1240/` (`daftar.txt`, `ringkasan-jalan.txt`, `status.txt`, `konsol.txt`, `j0001–j0015.csv`, `s0001–s0003.csv/.png`, `semua.txt`, `bahan-kotak-…xlsx`) | Kotak hitam: 15 jalan (25 sampel/s, baterai, posisi, PWM, 12 sensor), konsol, 3 rekam simpang (10 ms) | 14 jalan ikut garis total 216,7 s; 4 berhenti garis hilang 366–419 ms; baterai min 6,981 V | Tinggi (rekaman otomatis robot). CSV diolah agen lain |
| A | 21/12 | `docs/data-uji/kalibrasi-putih-21-12.md` + `sensor-mentah-21-12-a.txt`, `-b.txt` | Bacaan mentah 12 sensor diam di putih, dasar kunci putih 21/12 | simpangan baku 12–19 ADC saat diam; kunci baru S1–S7 | Tinggi (USB, ±12 bacaan/s) |
| A | 21/12 | `sensor-mentah-21-12-c-mux-s2.txt`, `-d-…`, `-e-…`, `-f-…` | Sensor mentah saat MUX_S2 rusak / macet / diabaikan | pasangan S1≈S5, S7≈S11 kembar 80–100% | Tinggi sebagai bukti kerusakan; bukan data kinerja |
| A | 21/12 | `docs/data-uji/konsol-usb-sesudah-upload-21-12.txt` | Konsol USB sesudah upload: info, bat, calshow, program index | baterai 7,83 / 7,81 V | Tinggi |
| A | malam sebelum 21/12 | `docs/data-uji/konsol-web-diterima-21-12.txt` | Konsol web ditempel user: kalibrasi, `jalan`, peringatan baterai | 20 peringatan 6,59–6,79 V; 5× "garis hilang 1 s" | Sedang: jam/tanggal per baris tidak tercatat, awal terpotong |
| A | 21/12 (rekam tak tercatat) | `docs/data-uji/video-arena-21-12.md` | 3 video HP robot di arena Mini Cobot HIMATRB | video 1 ±15,6 s sampai FINISH 1; kecepatan ±0,05–0,1 m/s | Rendah–sedang: tanggal rekam & program video 1/3 tidak diketahui, skala ±30% |
| A | 17/12 | `docs/data-uji/2026-12-17/rekam-sensor-2026-12-16T195456.csv`, `…195517.csv` | Rekaman web 12 sensor + posisi, 33 baris tiap berkas | S6=S2, S11=S7, S12=S8 (beda rata-rata 9–15) | Tinggi sebagai bukti mux; pemakaian senter tidak dicatat |
| A | 17/12 | `docs/logbook/logbook-utama.md` (17/12), `docs/presentasi-akhir/naskah-bicara.md` slide 23, `tanya-jawab.md` | Uji jalan 17/12: finish, simpang, garis hilang (video) | 10/10 finish (5 senter + 5 tanpa); simpang 2/3; 0,10–0,12 s | Sedang: dicatat dari laporan lisan user; waktu & per-jalan tidak dicatat; 0,10–0,12 s **tidak andal** |
| A | 16/12 | `docs/logbook/logbook-utama.md` (16/12) | Uji kanal mux, rute "Uji simpang", kalibrasi geser 30 s | 8/8 pasang kanal kembar; rute 1,04/0,99/0,99 s (simpang palsu 5 ms) | Tinggi untuk diagnosis, bukan kinerja |
| A | 11–20/12 | `docs/logbook/logbook-utama.md` (11/12–20/12) | Ukur komponen: MP1584, R2, charger, ban, encoder, crash Wi-Fi | MP1584 5,8→1,7 V; charger ±9 V; ban Ø dalam 25, lebar 33 mm; crash 10/15 → 0/15 | Sedang (ukur user, dicatat di log) |
| B | 17/12 | `simulasi/uji-sasaran/hasil.json`, `hasil.txt`, kode `uji_sasaran.mjs` | Simulator web, firmware asli: posisi, oval PWM 120–200, 10 rute grid, maju 1500, 2 rute IARC | posisi maks 0,43 mm; oval PWM 200 0,579 m/s sb 0,073%; 53/53 simpang; error maks 3,4 mm | Logika = firmware asli, fisika = model (tanpa slip, baterai tetap) |
| B | 19/12 | `simulasi/uji-sasaran/uji_berhenti.mjs` (hasil di `docs/logbook/logbook-utama.md` 19/12) | Garis hilang & pemutus baterai | 409–427 ms; motor mati 6,4 V | Model; hasil tidak disimpan ke berkas, hanya di log |
| B | 19/12 | `simulasi/uji-sasaran/uji_sesuai.mjs` (hasil di log 19/12) | Penyesuaian sensor otomatis | 0/10 → 10/10; 630 penempatan: 414 disesuaikan / 216 tersimpan | Perubahan cahaya = model |
| B | 16–20/12 | `docs/logbook/logbook-utama.md` (`simulator-web/uji_halus.mjs`, `program_robot.mjs`, dll.) | Penghalus PID, saringan noise, rem cabang, geser lantai, bug millis | 20/60 → 60/60; sentakan 26,6 → 1,4 | Model; hasil hanya di log |
| B | 26/10 | `simulasi/hasil/coppeliasim_slide.json`, `coppeliasim_bfs.json`, `.mp4`, `.png`, `simulasi/README.md` | CoppeliaSim Edu 4.10, fisika Bullet, rute 6 indeks & rute terpendek + 3 kubus | 8,30 s / 12,6 mm; 5,69 s / 11,2 mm | Fisika 3D nyata, tetapi logika Python (`lfm_control.py`), bukan firmware; massa 0,22 kg, roda Ø34, jarak ban 91 |
| B | 26/10 | `simulasi/test_2d.py`, `simulasi/hasil/uji2d_*.png/.mp4`, `simulasi/README.md` | Uji 2D kinematika | rute slide 8,2 s / 9 mm; 0,3–0,7 m/s 25/25 | Paling sederhana (kinematika) |
| B | – | `simulasi/wokwi-firmware/` | Firmware asli di Wokwi + chip tiruan | tidak ada angka hasil | Alat cek, bukan data |
| C | 15–16/12 | `docs/laporan/rincian-perhitungan.md` | Perhitungan lengkap (arsip laporan): kecepatan, torsi, keseimbangan, encoder, sensor, daya, optimasi pemberat | 0,94 m/s; 0,125 kgf·cm; 2,53–4,67 W; 4,3–7,9 jam | Versi terbaru; massa dan PPR masih asumsi |
| C | 27/10 (+catatan 16/12) | `docs/perhitungan-motor.md` | Perhitungan lama (roda Ø34, jarak ban 91) + draf 08/10 | 0,89 m/s; 10,2 N·mm; 3,1–4,1 W; 3,3–6,5 jam; rem 2,8 cm / 0,11 s | Usang sebagian (bagian 6 sudah ditandai lama) |
| C | 17/12 | `docs/presentasi-akhir/naskah-bicara.md`, `tanya-jawab.md` | Angka slide + asal angka | PWM 65 = 25,5% = 1,53 V; PWM 136 teori untuk 0,5 m/s | Hitungan, belum diukur |
| D | 27/10 | `docs/charter.md` bagian 8 | RAB per item + tautan toko | Rp937.390; sisa Rp62.610 | Rencana (harga marketplace 27/10), bukan nota |
| D/A | 21/12 | `docs/charter.md` bagian 6, `docs/data-uji/panduan-uji-sasaran.md` | 10 sasaran terukur + cara uji | sasaran 7 ≤ 1 s (dulu ≤ 500 ms) | Dokumen resmi |
| E | 21/12 | `firmware/lib/LineFollower/src/RobotConfig.h` | Konstanta robot (roda, ban, sensor, PWM, baterai) | roda 36, jarak ban 98, sensor ±41,39 mm | Folder `firmware/` = versi Kamis; beberapa nilai "(UKUR)" belum diukur |
| E | 14/12 | `docs/checklist-uji-data.md` | 27 data yang harus diukur (F, S, R) + 34 uji | nilai sekarang (model/perkiraan) | Daftar isian; kolom hasil kosong di repo |
| E | 14–19/12 | `docs/firmware-uji.md`, `docs/panduan-kalibrasi.md` | Prosedur uji & kalibrasi | – | Prosedur, bukan data |
| E | 01/10–16/12 | `docs/logbook/logbook-utama.md`, `minggu-01…16.md` | Kegiatan harian/mingguan | 13/12 kelima tombol lulus; 14/12 motor kiri terbalik | Catatan kegiatan, sedikit angka |

---

## 2. Jenis A: data uji robot asli

### A1. Kotak hitam 21/12/2026 (data robot paling kuat)

Sumber: `docs/data-uji/kotak-2026-12-21_1240/ringkasan-jalan.txt`, `daftar.txt`, `status.txt`, `konsol.txt`, dirangkum di
`docs/data-uji/tabel-hasil-uji-21-12.md`. Setelan: Kp 0,070, Kd 3,5, PWM jalan 60, rem cabang PWM 55, arena Mini Cobot HIMATRB ITS 2024.
CSV: `csv/robot_kotak_hitam_21_12.csv`, `csv/robot_rute.csv`.

- 15 jalan terekam (j0001 rute, j0002–j0015 ikut garis), kotak 356 KB dari 1408 KB, menyala ke-16.
- **14 jalan ikut garis, total 216,7 s** (rata-rata 15,5 s; jumlah 216,717 s dicek ulang dari `ringkasan-jalan.txt`, hitung katalog).
  10 dihentikan dari web, **4 berhenti otomatis karena garis hilang**.
- **Garis hilang → motor berhenti: 419 / 388 / 366 / 382 ms** (j0003, j0004, j0007, j0014), rata-rata 389 ms, ketelitian ±40 ms (25 sampel/s).
- Simpangan rata-rata |posisi| 3,7–14,0 mm; "garis terlihat" 57–95% sampel.
- Baterai awal 7,375–7,463 V, **terendah 6,981 V (j0014, 3,49 V/sel)**; pemutus 6,4 V belum pernah bekerja.
- Rute & program index (`konsol.txt`): rute contoh 6 indeks **selesai 16,22 s, indeks 6/6**; program index
  (simpang 1 kiri, 2 kanan, 3 berhenti): **13,12 / gagal 5,23 s ("garis tidak ketemu saat belok") / 13,18 / 13,62 / 10,22 s**.
  → 5 selesai dari 6 (83%). Keterulangan 4 program selesai: rata-rata 12,54 s, simpangan baku 1,56 s = **12,4%**.
  "Selesai" = semua indeks dijalankan menurut log; benar tidaknya simpang tempat belok tidak tercatat.
- 3 rekam simpang s0001–s0003: 10 s, 371 / 380 / 373 sampel tiap 10 ms (belum diolah jadi pemicu baru).
- `status.txt`: baterai 7,57 / 7,56 V, `calshow` = kunci 21/12.
- Batasan (dari `tabel-hasil-uji-21-12.md`): pagi–siang 21/12 bacaan sebagian kembar (S1=S5, S7=S11); kotak hitam tidak menyimpan encoder;
  kecepatan & jarak berhenti tidak diukur.

### A2. Video arena (dikirim 21/12, tanggal rekam tidak tercatat)

Sumber: `docs/data-uji/video-arena-21-12.md` (video tidak di repo). Ketelitian waktu ±0,3 s.

| Video | Lama | Hasil | Waktu |
|---|---|---|---|
| 1 | 21,6 s | START 1 → tikungan S → lurus 3 simpang → cabang kiri simpang Y → FINISH 1, **benar** | ±15,6 s (mulai ±4,5, palang ±20,1) |
| 2 | 13,6 s | Path planning belok kiri di simpang 2, **benar** (info user) | lewat simpang 1 ±5,1 s, diam ±12,0 s |
| 3 | 21,9 s | Belok kiri di simpang 1, program tidak diketahui | mulai ±8,5 s, diam ±20 s |

Kecepatan perkiraan **±0,05–0,1 m/s** (skala = panjang robot 206,6 mm, bisa meleset ±30%).

### A3. Sensor mentah & kalibrasi 21/12

Sumber: `docs/data-uji/kalibrasi-putih-21-12.md`, `sensor-mentah-21-12-*.txt`. CSV: `csv/kalibrasi.csv`, `csv/sensor_mentah_ringkas.csv`,
`csv/sensor_kembar_ringkas.csv`.

- Rekaman a: baterai mati (hanya USB), 0–85 s diam: S6–S8 = 4095, lainnya 1450–3370 (berubah ±20–40).
- Rekaman b: **80–120 s robot diam di lantai putih, baterai 7,81 V: tidak ada sensor 4095**; simpangan baku **12–19 ADC** →
  sensor tidak "berfluktuasi", yang berubah letak/cahaya.
- Putih 21/12 (381 bacaan) rata-rata S1–S12: 3110 2763 2715 2801 2589 2220 2450 2821 1921 2737 3161 1996; persentil 99:
  3136 2819 2743 2836 2613 2303 2480 2851 1977 2774 3225 2042.
- **Kunci 21/12 (dipakai paket upload)**: putih 3136 2819 2743 2836 2613 2303 2480 2876 2287 2992 3388 2890, hitam 3900 semua
  (cocok dengan `calshow` di `konsol-usb-sesudah-upload-21-12.txt` dan `status.txt`).
- Hitung katalog (jendela 85–123 s rekaman b, 351 bacaan): rata-rata berbeda ≤ 2 ADC dari tabel resmi; tabel resmi menulis 381 bacaan.
- Kembar (hitung katalog, |beda| ≤ 50 ADC): c (sesudah upload) S1/S5 89,6%, S2/S6 88,5%, S7/S11 87,5%, S8/S12 85,4%; d 89,6 / 91,7 / 85,4 / 80,2%;
  e (macet tetap) 100% keempatnya; f (sesudah `mux off`) 100 / 100 / 19,1 / 100%. Log menulis angka hampir sama (d: 89/92/84/80%; f: S7≈S11 15%).
  Penyebab: jembatan timah kaki 14–15 IC mux (MUX_S2 ke GND), `docs/logbook/logbook-utama.md` 21/12.

### A4. Konsol web malam sebelum 21/12 (versi Kamis)

Sumber: `docs/data-uji/konsol-web-diterima-21-12.txt`, rangkuman `docs/logbook/logbook-utama.md` 21/12. 3 sesi; **20 peringatan baterai lemah 6,59–6,79 V**
(3,30–3,40 V/sel); sesi 1: 10 dari 13 kalibrasi putih gagal "loncat-loncat"; sesi 3: 13× `jalan` → 5 "stop (garis hilang 1 s)", 2 STOP web,
6 masih jalan. Setelan di log: kp 0,070, kd 3,5, spd 60, acc 800, rem cabang PWM 55.

### A5. Uji 17/12 dan 16/12

- 17/12 pagi (`docs/logbook/logbook-utama.md` 17/12; `naskah-bicara.md` slide 23): Kp 0,07 / Kd 3,5 / PWM 65, baterai 7,4 V; **ikut garis sampai finish 5/5 dengan senter
  dan 5/5 tanpa senter**, lintasan 60, 45, 30, 50, 65 cm (urutan tidak dicatat), **waktu tidak dicatat**; **simpang 2 dari 3 benar**;
  garis hilang 0,10 / 0,12 / 0,11 s dari video HP (**tidak andal**: firmware waktu itu 1.000 ms; dugaan bug `millis() | 1`; panduan Uji D melarang memakainya);
  beda hitam−putih kalibrasi dengan senter 1.545–2.574 (`tanya-jawab.md` no. 12; per sensor hanya di Google Doc Tabel 2.25).
- 17/12 rekaman web (`docs/data-uji/2026-12-17/`, 2 × 33 baris): hitung katalog beda rata-rata |S2−S6| 11,8 / 14,2, |S7−S11| 10,9 / 10,1,
  |S8−S12| 8,8 / 14,6 → mux masih rusak; kolom garis=1 di 18/33 dan 23/33 baris; posisi −1000…+1000. CSV: `csv/rekam_sensor_17_12.csv`.
- 16/12 (`docs/logbook/logbook-utama.md` 16/12): uji kanal mux 8/8 pasang beda bit S2 bernilai hampir sama (0/4 498–625 dan 614, 1/5 999/991, 2/6 113/132,
  3/7 108/82, 8/12 2581/2578, 9/13 2402/2406, 10/14 1520/1517, 11/15 1386/1391); rute "Uji simpang" 1,04 / 0,99 / 0,99 s (simpang palsu 5 ms);
  ikut garis 1× berhenti "garis hilang 1 s"; baterai 7,3–7,8 V; kalibrasi geser 30 s ke-12 sensor (beda terkecil 1.924 di S5).

### A6. Ukur perangkat keras (dari log)

Sumber `docs/logbook/logbook-utama.md`, CSV `csv/ukuran_spesifikasi.csv`, `csv/robot_uji_lain.csv`: MP1584 keluaran 5,8 V lalu 1,7 V (trimpot rusak; R6 1–2
18,1 kΩ, 1–3 18,22 kΩ), diganti modul fixed 5 V 15/12; baterai terbaca 6,7 V padahal 8 V karena R2 = 10k (13/12); charger tanpa baterai ±9 V;
BMS yang dibeli 3S (60 × 20 mm), charger 40 × 20 mm; ban silikon lebar 33 mm (dipotong 19), Ø dalam 25 mm; 13/12 kelima tombol lulus;
14/12 putih mentah 621/42/5/47/629/50/64/50/45/2293/75/42, hitam S1–S6 3233–4094; 19/12 encoder kanan 82.848 vs kiri 39.082;
20/12 crash Wi-Fi 10/15 (flash 80 MHz) → 0/15 (40 MHz), siap ±0,8 s, sinyal hotspot 86%.

---

## 3. Jenis B: simulasi

### B1. Simulator web + `simulasi/uji-sasaran/` (library firmware asli di WebAssembly)

Sumber `simulasi/uji-sasaran/hasil.json`, `hasil.txt`, kode `uji_sasaran.mjs`. Fisika model (tanpa slip, baterai tetap) → **bukti pendukung**.

- **Posisi diam (sasaran 1)**: garis digeser −20…+20 mm tiap 5 mm, 3 seed, 27 bacaan: **error maks 0,43 mm, rata 0,19 mm**. CSV `csv/simulasi_posisi.csv`.
- **Oval (sasaran 2–3)**, 10 jalan tiap PWM, `ikuti <pwm> 6000` (panjang oval ±4,9 m menurut log 17/12; t × v ≈ 4,87 m, hitung katalog):

| PWM | PID | Waktu rata (s) | sb (s) | sb (%) | Kecepatan (m/s) |
|---|---|---|---|---|---|
| 120 | 0,07 / 3,5 | 14,902 | 0,0007 | 0,005 | 0,327 |
| 150 | 0,07 / 3,5 | 11,463 | 0,0005 | 0,004 | 0,426 |
| 170 | 0,07 / 3,5 | 9,987 | 0,0003 | 0,003 | 0,489 |
| 200 | **0,09 / 4,5** | 8,427 | 0,0061 | 0,073 | **0,579** |

- **10 rute grid 4 × 4 (sasaran 4–6)**, PWM 120: semua selesai, jumlah simpang = BFS manual, **53 dari 53 simpang**, waktu 5,22–7,19 s,
  **error berhenti rata 2,3 mm, maks 3,4 mm**. CSV `csv/simulasi_rute_bfs.csv`.
- maju 1500 mm: PWM 200 **0,504 m/s** (2,97 s), PWM 230 0,554 m/s (2,69 s).
- Arena IARC: Start merah → lingkaran 10 poin 4,610 s, 0,940 m; → hexagon 50 poin 10,553 s, 2,871 m (sb 0,002 s, 10/10).
- Dari log (hasil tidak disimpan ke berkas): garis hilang **409–427 ms** (PWM 65–255, 3 mode); motor mati di **6,4 V**; penyesuaian otomatis
  0/10 → 10/10; saringan noise 20/60 → 60/60; bug `millis()|1` 21/40 → 40/40; rem cabang melenceng 9,2 → 3,3 mm (PWM 65); penghalus PID
  sentakan 26,6 → 1,4 (PWM 65); geser lantai 24/35 → 29/35; program uji C PWM 65 50/50, maks 2,8 mm, 0,14 m/s. Semua di `csv/simulasi_lain.csv`.

### B2. CoppeliaSim (26/10)

Sumber `simulasi/hasil/coppeliasim_*.json`, `simulasi/README.md`. CoppeliaSim Edu 4.10, Bullet 2.78, dt 5 ms, kecepatan 0,4 m/s, Kp 0,006 (m/s)/mm, Kd 0,0003.

| Skenario | Waktu | Error ke tujuan | Poros terjauh dari garis | Hasil |
|---|---|---|---|---|
| Rute slide 8 (6 indeks: kiri, kanan, kiri, kanan, kiri, berhenti) | **8,30 s** | **12,6 mm** | 12 mm | LULUS |
| Rute terpendek (0,0)→(0,3)→(3,3), halangan (1,0) (2,2) (1,2) | **5,69 s** | **11,2 mm** | 9,5 mm | LULUS |

Waktu tiap indeks di `csv/coppeliasim_indeks.csv`. Catatan: logika Python, bukan firmware; massa 0,22 kg, roda Ø34, jarak ban 91 mm (model lama).

### B3. Uji 2D (26/10) dan Wokwi

`simulasi/README.md`: rute slide 8 **8,2 s, 9 mm dari T**; kecepatan 0,3–0,7 m/s × 5 seed **25/25 lulus**; rute terpendek dengan/tanpa halangan lulus.
Wokwi (`simulasi/wokwi-firmware/`): tidak ada angka hasil.

---

## 4. Jenis C: perhitungan / rancangan

Versi terbaru = `docs/laporan/rincian-perhitungan.md` (roda Ø36, jarak ban 98). Lengkap di `csv/perhitungan.csv`.

- Kecepatan maks teoritis **0,94 m/s** (π·0,036·500/60); 0,5 m/s butuh 265 RPM (53%); beban rated 300 RPM → 0,57 m/s.
- PWM maks = 6,0/Vbat: 8,4 V → 182; 7,4 V → 207; 6,4 V → 239 (dari 255).
- Torsi rancangan per roda (m 0,34 kg, a 1,8 m/s², Crr 0,02 asumsi, SF 2) **12,22 N·mm = 0,125 kgf·cm**; rated 0,20 → 1,6×, stall 0,45 → 3,6×.
- Massa perkiraan **314,5 g / 335,3 g berpemberat** (belum ditimbang); yG −0,6 / 5,2 mm, zG 19,9 mm; hidung terangkat 0 / 2,5 m/s²;
  faktor keamanan 3,2 terhadap batas firmware 0,8 m/s²; optimasi pemberat n = 6 optimum, dipilih 4.
- Encoder: CPR 840 (PPR 7 **asumsi**), 0,135 mm/hitungan, 572 hitungan per belok 90°, 0,16°/hitungan, 7.000 hitungan/s.
- Sensor: satuan posisi 0,041 mm (1000 = 41,39 mm), 2 mm = ±48 satuan, baca 12 sensor ±0,36 ms.
- Daya (datasheet, 16/12): rel 5 V 308–448 mA, **total 2,53–4,67 W**, energi 20 Wh → **4,3–7,9 jam**; minimal 2,1 Ah untuk 3 jam.
- Rangkaian: LED 17,3 mA (rel 5,0 V) / 15,7 mA (rel 4,66 V), ADC baterai 0,76/0,67/0,58 V, resolusi ±8 mV, basis buzzer 2,53 mA.
- Versi lama `docs/perhitungan-motor.md` (27/10): 0,89 m/s, 10,2 N·mm, 3,1–4,1 W, 3,3–6,5 jam, rem dari 0,5 m/s 2,8 cm / 0,11 s, a tanpa selip 4,5 m/s².
- PPT (`naskah-bicara.md` slide 13): PWM 65 = 25,5% = 1,53 V; kompensasi 7,4 V → PWM 52; PWM teori untuk 0,5 m/s = 136.

## 5. Jenis D: anggaran / RAB

`docs/charter.md` bagian 8 (harga marketplace 27/10/2026), lengkap di `csv/rab.csv`: Electrical **Rp862.390** + Mechanical **Rp50.000** +
Lain-lain **Rp25.000** = **Rp937.390**; batas Rp1.000.000, sisa **Rp62.610** (jumlah dicek ulang, hitung katalog). Terbesar: fabrikasi PCB Rp200.000
(perkiraan), 12 QRE1113GR Rp180.000, 2 motor Rp110.000, baterai Rp94.990, ESP32 Rp65.900. Kit pembanding Ichibot Rp1.999.999 → biaya kita 46,9%
(`naskah-bicara.md`). **Nota belanja belum ada di repo**; cetak ulang PCB, BMS 2S pengganti, MP1584 fixed, ban silikon belum masuk RAB
(`panduan-uji-sasaran.md`, bagian tanpa robot).

## 6. Jenis E: ukuran / spesifikasi

`csv/ukuran_spesifikasi.csv`. Dari `RobotConfig.h` (folder `firmware/` = versi Kamis): roda 36 mm, jarak ban 98 mm, PPR 7 (asumsi) × 30 × 4 = 840,
motor maks 942 mm/s, sensor x ±4,25 … ±41,39 mm, y 114,72–126,30 mm di depan poros, garis 20 mm, ambang 500, PWM 20 kHz 8 bit, PID 1 kHz,
percepatan 800 mm/s², pembagi baterai 110/10, peringatan 6,8 V / kosong 6,4 V / penuh 8,4 V. Dimensi rancangan 206,6 × 117,0 × ±37 mm
(`rincian-perhitungan.md` Tabel 2.4). Robot belum ditimbang.

---

## 7. Data terbaik per sasaran (paling meyakinkan dan jujur)

| No | Sasaran (batas) | Data terbaik | Alasan |
|---|---|---|---|
| 1 | Akurasi posisi ≤ 2 mm | **Belum ada data robot → BELUM TERBUKTI.** Pendukung: simulator posisi maks 0,43 mm (`uji-sasaran/hasil.txt`) + hitungan satuan 0,041 mm | Simpangan 3,7–14,0 mm di kotak hitam adalah jarak garis saat berjalan, bukan akurasi baca; jangan dipakai untuk sasaran 1 |
| 2 | Kecepatan ≥ 0,5 m/s | **Video arena ±0,05–0,1 m/s → GAGAL** (`video-arena-21-12.md`) + simulator: PWM 200 oval 0,579 m/s, maju 1500 0,504 m/s | Satu-satunya angka robot; jujur dengan ketelitian ±30%. Simulator menunjukkan PWM yang dibutuhkan (±200), bukan bukti |
| 3 | Keterulangan ≤ 5% | **Kotak hitam: 4 program index 13,12/13,18/13,62/10,22 s → 12,4% → GAGAL** | Waktu dicatat robot sendiri; satu-satunya seri berulang di robot. Posisi start tidak dicatat |
| 4 | Simpang ≥ 95% dari ≥ 40 | **BELUM TERBUKTI**: 21/12 maks 21 simpang (belum dihitung satu per satu); 17/12 2 dari 3. Pendukung simulator 53/53 | Data robot belum cukup jumlahnya |
| 5 | Path planning 10/10 | **Kotak hitam 21/12: 5 selesai dari 6 (83%) → GAGAL**, + video 1–2 benar | Log konsol robot (`konsol.txt` baris 25, 44, 584, 815–820); kegagalan dicatat apa adanya |
| 6 | Error berhenti ≤ 30 mm | **BELUM TERBUKTI** (belum diukur). Pendukung: simulator maks 3,4 mm; CoppeliaSim 12,6 / 11,2 mm | Tidak ada pengukuran di robot |
| 7 | Garis hilang ≤ 1 s | **Kotak hitam 4 jalan: 366–419 ms, rata 389 ms → LULUS** (simulator 409–427 ms cocok) | Data robot otomatis 25 sampel/s, cocok dengan simulator; jauh lebih andal dari video 17/12 (0,10–0,12 s) |
| 8 | Motor mati < 3,2 V/sel | **BELUM TERBUKTI**: baterai terendah 6,98 V; pemutus belum pernah bekerja. Simulator: mati di 6,4 V | Uji E (power supply) belum dilakukan |
| 9 | Biaya ≤ Rp1 juta | **RAB Rp937.390 → LULUS (berdasar rencana)** | Belum ada nota; sebutkan bahwa cetak ulang PCB dll. belum dihitung |
| 10 | Dokumentasi | Logbook (13 dari 16 pekan per 17/12), laporan, panduan, repo | Dinilai dari dokumen |

Untuk slide "robot benar-benar jalan": pakai **Tabel 2 kotak hitam** (14 jalan, 216,7 s) + **rute contoh 6/6 dalam 16,22 s** + video 1.

---

## 8. Daftar CSV yang saya tulis (`swarm\csv\`)

| Berkas | Isi | Jenis |
|---|---|---|
| `sasaran.csv` | 10 sasaran, batas, status 21/12, hasil terbaik, pendukung simulasi | A/D |
| `robot_kotak_hitam_21_12.csv` | 15 jalan kotak hitam (lama, baterai, alasan, garis terlihat, simpangan, ms berhenti) | A |
| `robot_rute.csv` | 6 rute/program index 21/12 + 3 rute uji simpang 16/12 | A |
| `robot_uji_lain.csv` | Uji 16/12, 17/12, video, konsol web, baterai, encoder, crash Wi-Fi | A |
| `kalibrasi.csv` | 9 set kalibrasi/putih per sensor (14/12–21/12) | A |
| `sensor_mentah_ringkas.csv` | Rata/min/maks/sb/p99/jumlah 4095 per sensor tiap berkas sensor-mentah 21/12 (+ jendela diam/putih) | A (hitung katalog) |
| `sensor_kembar_ringkas.csv` | Persen bacaan kembar S1/S5, S2/S6, S7/S11, S8/S12 per berkas (|beda| ≤ 50) | A (hitung katalog) |
| `rekam_sensor_17_12.csv` | Ringkasan 2 rekaman 17/12 per sensor + posisi + beda pasangan kembar | A (hitung katalog) |
| `simulasi_oval.csv` | 40 jalan oval + ringkasan 4 PWM | B |
| `simulasi_rute_bfs.csv` | 10 rute grid (simpang, BFS, waktu, error) | B |
| `simulasi_posisi.csv` | 27 bacaan posisi diam | B |
| `simulasi_lain.csv` | maju 1500, IARC, berhenti, pemutus, sesuai, penghalus, saringan, rem, geser lantai, 2D, Wokwi | B |
| `coppeliasim.csv`, `coppeliasim_indeks.csv` | 2 skenario + waktu tiap indeks | B |
| `perhitungan.csv` | 52 besaran (versi 15–16/12 dan 27/10) | C |
| `rab.csv` | 23 item + subtotal, total, sisa | D |
| `ukuran_spesifikasi.csv` | Konstanta `RobotConfig.h` + ukuran/komponen terukur | E |

Berkas lain di folder itu (`baterai_konsol.csv`, `metrik_jalan.csv`, `sensor_kembar.csv`, `sensor_statistik.csv`, `simpang.csv`) **bukan
buatan saya** (kemungkinan agen yang mengolah CSV kotak hitam).

---

## 9. Keganjilan / angka yang berbeda antar berkas

1. **Sasaran 7**: dulu ≤ 500 ms, sejak 21/12 ≤ 1 s (`charter.md`, `panduan-uji-sasaran.md`). `simulasi/uji-sasaran/uji_berhenti.mjs` masih
   berkomentar "≤ 500 ms" dan memeriksa `maks <= 500`. Batas firmware juga berbeda per versi: versi Kamis 1.000 ms (ikut garis) / 1.500 ms (rute)
   (`naskah-bicara.md` slide 8, `RobotConfig.h` `LOST_FAIL_MS` 1500); paket upload 21/12 350 ms; program LFM-X1 baru 300 ms (dulu 400).
2. **Garis hilang 17/12 0,10–0,12 s** (video) bertentangan dengan batas firmware 1.000 ms → tidak andal (dugaan bug `millis() | 1`). Data 21/12
   366–419 ms yang dipakai.
3. **Massa**: 0,22 kg (CoppeliaSim), ±0,29 / desain 0,30 kg (`perhitungan-motor.md` 27/10), ±314,5 / 335,3 g (`rincian-perhitungan.md` 15/12),
   ±336 / ±357 g berpemberat (dokumentasi spesifikasi LFM X1 konsep v19 13/12; `checklist-uji-data.md` R1 ±336). Naskah memakai 315 dan 335 g. Belum pernah ditimbang.
   Guidebook: 350 g (butir C) vs 500 g (butir A).
4. **Kecepatan**: teori 0,89 m/s (roda 34, charter & 27/10) vs 0,94 m/s (roda 36, 15/12; `MOTOR_MAX_MM_S` 942). Simulasi: CoppeliaSim 0,4 m/s;
   oval PWM 200 0,579 m/s; maju 1500 PWM 200 0,504 m/s; panduan "PWM 200 = 0,53"; model checklist PWM 200 = 623 mm/s; PWM 65 = 0,14 m/s.
   Robot: ±0,05–0,1 m/s. PWM untuk 0,5 m/s: 136 (teori, naskah) vs ±200 (simulator).
5. **PWM jalan robot**: tabel-hasil 21/12 menulis PWM 60 ("PWM jalan rata-rata 46–56"), `video-arena-21-12.md` menulis "PWM 60–65",
   17/12 PWM 65, program index 21/12 PWM 70, simulator rute grid PWM 120, panduan Uji C PWM 65.
6. **Torsi**: ±9 N·mm ≈ 0,09 kg·cm (`charter.md` alasan pemilihan), 10,2 N·mm ≈ 0,10 (27/10), 0,118 kgf·cm (log 11/12), 12,22 N·mm ≈ 0,125 (15/12);
   Tabel 2.22 n = 0 menulis 0,115. Rasio rated 1,9× vs 1,6×.
7. **Daya & lama pakai**: 3,1–4,1 W / 3,3–6,5 jam (27/10) vs 3,1–6,0 jam (11/12, `checklist-uji-data.md` R6) vs 2,53–4,67 W / 4,3–7,9 jam (16/12).
8. **Arus LED**: 17,3 mA (Tabel 2.12, rel 5,0 V) vs 15,7 mA (Tabel 2.13, rel 4,66 V) di berkas yang sama `rincian-perhitungan.md`.
9. **Resistor**: pull-up sensor KiCad 10k, dipasang 12k (07/12), info 19/12 sepuluh sensor 6,8k (S6, S7 12k); `rincian-perhitungan.md` masih 12k.
   `perhitungan-motor.md` bagian 7 masih menulis R4/R5 "12k terpasang" dan tegangan tombol 0,25/0,81/…, padahal R4/R5 10k (13/12) dan
   rincian menulis 0,30/0,93/1,65/2,12/2,63 V.
10. **Geometri roda/robot**: jarak ban 91 (CoppeliaSim & 27/10) → 97 (konsep 03/11) → 98 (sekarang); lebar robot 115 / 117 / 139 / 145 mm di
    berbagai tahap; tinggi ±37 mm (rincian, tanpa OLED) vs 52,4 mm (checklist R2).
11. **RAB tidak mengikuti barang nyata**: masih OLED, 3 push button 12×12 (robot 5 tombol 6×6, OLED + interface dilepas 13/12), roda Ø34
    (dipakai ban silikon Ø36), BMS 2S Rp10.000 (yang dibeli 3S, diganti 2S 8A), MP1584 trimpot (diganti fixed), PCB Rp200.000 perkiraan (cetak ulang
    tanpa PTH belum dihitung). RAB lama: Rp887.000 / Rp902.000 (dokumentasi spesifikasi LFM X1 riwayat) → Rp937.390.
12. **Sasaran 5 vs 4**: 21/12 path planning 5/6 = 83% (kotak hitam) sementara 17/12 simpang 2/3 = 67% (log); beda uji, jangan digabung.
13. **Kalibrasi hitam**: firmware `WHITE_CAL_BLACK_RAW` 3200, user memakai 3700 / 4095, kunci 20–21/12 memakai 3900.
14. **ENC_R_INVERT**: `RobotConfig.h` di folder `firmware/` (versi Kamis) `true`, paket upload 21/12 `false` (hasil tes user 18/12). Jarak/sudut
    encoder di data versi Kamis salah.
15. **Jumlah bacaan putih 21/12**: `kalibrasi-putih-21-12.md` menulis 381 bacaan (85–120 s + 3 s); hitung katalog 85–123 s hanya 351 bacaan
    (rata-rata tetap selisih ≤ 2 ADC).
16. **PID simulator tidak seragam**: oval PWM 200 memakai Kp 0,09 / Kd 4,5, lainnya 0,07 / 3,5; CoppeliaSim memakai satuan lain (Kp 0,006 (m/s)/mm).
17. **Skala posisi**: firmware kita 1000 = 41,39 mm; program LFM-X1 baru 1000 = 44 mm (`dokumentasi spesifikasi LFM X1`, `panduan-uji-program-baru.md`).
18. **Baterai**: konsol web semalam 6,59–6,79 V (peringatan) vs kotak hitam 21/12 6,98–7,46 V; Google Doc Tabel 2.1 baris 8 pernah "3.3 V Lulus"
    (diisi anggota) padahal firmware saat itu hanya peringatan 3,4 V/sel (log 17/12).
19. **Status sasaran**: PPT/naskah 17/12 "1 dari 10 lulus, 8 belum terbukti" vs tabel 21/12 "2 lulus (7, 9), 3 gagal (2, 3, 5), 4 belum terbukti".
    Slide 24 naskah masih versi 17/12.
20. **Sumber Kp/Kd di naskah**: "nilai awal dari simulasi"; `docs/panduan-kalibrasi.md` sempat menyarankan 0,035 / 2,5 (18/12), diralat kembali ke 0,07 / 3,5.
21. **Logbook**: log 17/12 menyebut 13 dari 16 logbook terisi. Cocok: `docs/logbook/minggu-01…03.md` ada, tetapi hanya templat 901 byte yang
    isinya `[[...]]` ("belum ada catatan kegiatan pekan ini").
