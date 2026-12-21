# Analisis kotak hitam LFM-X1, 21/12/2026

Dibuat dari `docs/data-uji/kotak-2026-12-21_1240/` (15 rekaman jalan `jNNNN.csv`, 3 rekam simpang `sNNNN.csv`, `konsol.txt`,
`ringkasan-jalan.txt`) serta `docs/data-uji/2026-12-17/rekam-sensor-*.csv` dan `docs/data-uji/sensor-mentah-21-12-*.txt`.
Skrip: `skrip/analisis.py` (hitung, CSV, grafik) dan `skrip/tulis_md.py` (dokumen ini; tabel diambil langsung dari CSV).
Tidak ada angka yang diisi tangan. File di repo tidak diubah.

## 0. Ringkasan

- **Jalan terbaik: j0011** (terbaik dari 6 calon; 14 jalan ikut garis + 1 rute = 15 rekaman, semua tetap ditampilkan di
  tabel). 13,6 s, garis terlihat **95%**, simpangan rata **4,1 mm**, RMS
  **6,7 mm**, ruas terpanjang garis terus terlihat **12,9 s**, hanya 1
  kali kehilangan garis (dan itu di akhir). j0011 juara di ketiga kriteria sekaligus, jadi pilihannya tidak bergantung pada cara
  menimbang. **Catatan jujur:** jalan ini berakhir buruk: pada 12,56 s semua 12 sensor hitam (pola FFF, simpang),
  robot lalu membelok ke kanan, garis lepas (5 dari 12 sampel sesudahnya pola 000), dan jalan dihentikan
  dari web pada 13,6 s.
- **Rekam simpang s0001–s0003 belum cukup untuk membedakan perempatan dan pertigaan**: jenis simpang tiap rekaman tidak dicatat,
  robot didorong maju-mundur 5–6 kali per rekaman, encoder kiri hampir hanya naik (jarak tidak bisa dipercaya), tidak pernah 12 sensor
  hitam serentak (maks 8), dan 2–15% sampel berpola "berlubang". Yang terlihat: s0001 lebar dan simetris (kedua lengan hitam
  bersamaan di tiap lintasan), s0003 berat ke kanan (lengan kanan 57,1% sampel, kiri
  6,2%). Itu dugaan untuk diuji, bukan aturan.
- Angka Tabel 2 di `tabel-hasil-uji-21-12.md` **terhitung ulang sama persis** (garis terlihat, simpangan rata, baterai, garis hilang →
  berhenti 419/388/366/382 ms). Tambahan dari analisis ini: 8 dari 15 jalan punya bacaan sensor kembar (MUX_S2, masalah
  yang sudah diketahui) di > 5% sampel, sehingga angka jalan-jalan itu kurang bisa dipercaya (bagian 5).

## 1. Cara hitung

- **Sampel dipakai** = sampel saat motor jalan (`pwm_kiri` atau `pwm_kanan` ≠ 0). Rekaman 25 sampel/s (40 ms).
- **Garis terlihat** = persen sampel yang `pola` ≠ 000 (≥ 1 sensor ≥ 500 dari 1000). Sama dengan Tabel 2 resmi.
- **Garis ada menurut firmware** = kebalikan dari "hilang": `pola` = 000 **dan** `posisi` = ±1000. Firmware (`LineFollower.cpp`) memaku
  posisi ke ±1000 kalau jumlah nilai sensor > 150 kurang dari 300 (`LOST_SUM`). Di rekam simpang yang punya kolom `garis`, aturan ini
  cocok 100% dengan kolom itu (dicek di ketiga rekaman). Firmware bisa "melihat" garis tipis walau tidak ada sensor ≥ 500, jadi angkanya
  lebih tinggi dari "garis terlihat".
- **Simpangan** = `posisi` × 41,39 / 1000 mm (jarak garis dari tengah robot menurut sensor, + = kanan), hanya sampel garis terlihat.
  Rata = rata-rata |simpangan| (sama dengan Tabel 2); bias = rata-rata bertanda; RMS = akar rata-rata kuadrat; P95 = persentil 95
  |simpangan|; maks = |simpangan| terbesar. Posisi dibatasi ±1000 (= ±41,4 mm), jadi maks 41,4 mm berarti "sampai sensor terluar".
  Ini simpangan menurut sensor, **bukan** simpangan lintasan robot di lantai.
- **PWM rata** = rata-rata (kiri + kanan)/2 bertanda; "ada roda PWM < 0" = persen sampel dengan salah satu roda diputar mundur oleh PID.
- **Ruas terpanjang** = ruas sampel berurutan yang garisnya terlihat, lama = t akhir − t awal + 40 ms. **Kehilangan** = jumlah ruas
  sampel tanpa garis di tengah sampel motor jalan (1 sampel = 40 ms sudah dihitung).
- **Garis hilang → berhenti** = lama jalan (dari `ringkasan-jalan.txt`) − waktu sampel terakhir yang melihat garis; ketelitian ±40 ms.
- **Kembar MUX** = persen sampel yang ≥ 2 dari 4 pasangan (S1/S5, S2/S6, S7/S11, S8/S12) bedanya ≤ 20 ADC (pasangan yang keduanya
  ≥ 4090 tidak dihitung). Pasangan ini sama dengan `olah_rekam.py`. Masalahnya sudah diketahui; di sini hanya dipakai untuk menandai jalan
  yang datanya tercemar.
- **Pola ≥ 8 sensor** = ruas sampel dengan ≥ 8 sensor ≥ 500 (tanda simpang atau daerah hitam lebar), daftar lengkap di
  `csv/kotak_pola_lebar.csv`.

## 2. Metrik tiap jalan

★ = jalan terbaik. Baterai dari `ringkasan-jalan.txt` (minimum dari CSV sama persis di 15 jalan).

| Jalan | Mode | Lama (s) | Berhenti karena | Garis terlihat (pola ≠ 0) | Garis ada menurut firmware | Simpangan rata (mm) | Bias (mm) | RMS (mm) | P95 (mm) | Maks (mm) | PWM rata | Ada roda PWM < 0 | Baterai awal → min (V) | Kembar MUX |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j0001 | rute | 16,2 | Selesai: berhenti di tujuan | 63% | 79% | 9,5 | 2,4 | 13,2 | 28,0 | 41,4 | 53 | 24% | 7,43 → 7,04 | 31% |
| j0002 | ikut garis | 23,0 | web | 82% | 96% | 7,0 | 2,3 | 9,5 | 19,0 | 39,4 | 54 | 10% | 7,44 → 7,23 | 1% |
| j0003 | ikut garis | 16,9 | garis hilang | 74% | 90% | 8,2 | 3,9 | 10,8 | 20,1 | 35,2 | 54 | 21% | 7,40 → 7,27 | 35% |
| j0004 | ikut garis | 4,9 | garis hilang | 63% | 83% | 14,0 | -4,0 | 16,0 | 23,7 | 27,7 | 56 | 30% | 7,45 → 7,26 | 65% |
| j0005 | ikut garis | 28,1 | web | 67% | 93% | 9,7 | 4,7 | 11,8 | 21,3 | 35,2 | 53 | 16% | 7,45 → 7,18 | 33% |
| j0006 | ikut garis | 14,8 | web | 72% | 90% | 7,4 | 1,4 | 10,1 | 21,2 | 40,4 | 52 | 20% | 7,41 → 7,23 | 54% |
| j0007 | ikut garis | 18,8 | garis hilang | 88% | 95% | 5,7 | 1,4 | 8,7 | 16,2 | 41,4 | 54 | 12% | 7,42 → 7,30 | 9% |
| j0008 | ikut garis | 15,6 | web | 82% | 91% | 5,3 | 1,3 | 8,5 | 15,8 | 40,0 | 50 | 18% | 7,45 → 7,22 | 0% |
| j0009 | ikut garis | 18,7 | web | 82% | 95% | 5,7 | 2,2 | 8,2 | 17,1 | 39,8 | 50 | 18% | 7,42 → 7,25 | 0% |
| j0010 | ikut garis | 15,8 | web | 91% | 98% | 6,1 | 2,3 | 8,9 | 19,8 | 38,8 | 53 | 7% | 7,42 → 7,25 | 0% |
| j0011 **★** | ikut garis | 13,6 | web | 95% | 97% | 4,1 | 0,7 | 6,7 | 10,3 | 38,5 | 53 | 10% | 7,46 → 7,30 | 0% |
| j0012 | ikut garis | 16,4 | web | 57% | 84% | 8,8 | 1,4 | 12,0 | 22,9 | 35,2 | 48 | 27% | 7,46 → 7,26 | 59% |
| j0013 | ikut garis | 8,5 | web | 63% | 89% | 3,7 | 1,0 | 7,0 | 19,2 | 35,2 | 46 | 19% | 7,38 → 7,23 | 34% |
| j0014 | ikut garis | 15,3 | garis hilang | 85% | 95% | 6,6 | 1,3 | 9,1 | 17,5 | 41,4 | 49 | 24% | 7,38 → 6,98 | 0% |
| j0015 | ikut garis | 6,4 | web | 92% | 99% | 7,4 | -3,7 | 9,8 | 19,1 | 27,2 | 53 | 20% | 7,38 → 7,14 | 0% |

| Jalan | Ruas terpanjang garis terlihat (s) | Ruas terpanjang menurut firmware (s) | Kehilangan (pola 000) | Kehilangan menurut firmware | … yang ≥ 120 ms | Hilang terlama di tengah jalan (ms) | Garis hilang → berhenti (ms), cara Tabel 2 | … menurut firmware | Sisi garis terakhir | Pola ≥ 8 sensor (kejadian) | … sampai 12 sensor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| j0001 | 1,76 | 2,24 | 33 | 33 | 8 | 521 | – | – | – | 8 | 1 |
| j0002 | 7,72 | 7,88 | 21 | 12 | 3 | 161 | – | – | – | 2 | 2 |
| j0003 | 2,00 | 2,84 | 30 | 17 | 4 | 361 | 419 | 372 | kanan | 1 | 0 |
| j0004 | 0,76 | 1,64 | 11 | 7 | 2 | 360 | 388 | 388 | kanan | 0 | 0 |
| j0005 | 4,92 | 5,12 | 31 | 18 | 7 | 439 | – | – | – | 3 | 0 |
| j0006 | 2,52 | 4,16 | 19 | 17 | 6 | 200 | – | – | – | 6 | 0 |
| j0007 | 5,16 | 12,96 | 12 | 7 | 3 | 320 | 366 | 366 | kanan | 8 | 4 |
| j0008 | 8,52 | 8,88 | 9 | 14 | 6 | 200 | – | – | – | 8 | 2 |
| j0009 | 8,52 | 14,44 | 13 | 16 | 1 | 120 | – | – | – | 5 | 1 |
| j0010 | 9,72 | 9,76 | 11 | 4 | 1 | 120 | – | – | – | 5 | 1 |
| j0011 **★** | 12,90 | 12,90 | 1 | 4 | 1 | 120 | – | – | – | 8 | 3 |
| j0012 | 1,20 | 1,98 | 36 | 25 | 6 | 360 | – | – | – | 3 | 1 |
| j0013 | 3,89 | 3,89 | 12 | 15 | 1 | 240 | – | – | – | 1 | 1 |
| j0014 | 3,64 | 4,44 | 24 | 10 | 1 | 360 | 382 | 382 | kiri | 4 | 2 |
| j0015 | 2,46 | 3,68 | 6 | 1 | 0 | 40 | – | – | – | 6 | 1 |

Ringkasan: 14 jalan ikut garis, total 216,7 s; 10 dihentikan dari web,
4 berhenti sendiri karena garis hilang, 1 rute selesai. Garis hilang → berhenti
366–419 ms (cara Tabel 2) atau
366–388 ms (menurut firmware), semua ≤ 1 s.
Baterai terendah 6,98 V di j0014 = 3,49 V/sel. Catatan konsol berkala (tanpa bacaan 0,00 V yang
berarti hanya USB): 7,31–7,71 V.

## 3. Jalan terbaik

**Kriteria** (ditulis sebelum melihat peringkat): calon = mode ikut garis, lama ≥ 10 s (jalan pendek terlalu mudah terlihat bagus), dan
kembar MUX ≤ 5% (bacaan sensor bersih). Lalu tiap calon diberi peringkat untuk (1) garis terlihat tertinggi, (2) simpangan RMS terendah,
(3) ruas terpanjang garis terus terlihat; skor = jumlah peringkat, terkecil menang.

| Peringkat | Jalan | Garis terlihat | Peringkat | RMS (mm) | Peringkat | Ruas terpanjang (s) | Peringkat | Skor (jumlah peringkat) |
|---|---|---|---|---|---|---|---|---|
| 1 | j0011 | 95,0% | 1 | 6,70 | 1 | 12,90 | 1 | 3 |
| 2 | j0010 | 91,3% | 2 | 8,86 | 4 | 9,72 | 2 | 8 |
| 3 | j0008 | 81,8% | 4 | 8,51 | 3 | 8,52 | 3 | 10 |
| 4 | j0009 | 81,5% | 6 | 8,25 | 2 | 8,52 | 3 | 11 |
| 5 | j0014 | 85,1% | 3 | 9,09 | 5 | 3,64 | 6 | 14 |
| 6 | j0002 | 81,7% | 5 | 9,47 | 6 | 7,72 | 5 | 16 |

**j0011 terbaik dari 6 calon** dan juga juara tiap kriteria di antara **semua** 14 jalan ikut garis tanpa syarat apa pun
(garis terlihat tertinggi, RMS terendah, ruas terpanjang). Jalan terlama = j0005 (28,1 s) tetapi garis terlihat hanya
67% dan kembar MUX 33%.

Yang perlu diketahui tentang j0011: dihentikan dari web, bukan berhenti sendiri. Selama 12,5 s pertama simpangan tidak pernah lebih dari 16,1 mm
(lihat `grafik/kotak_g1_posisi_jalan_terbaik.png`); robot melewati 3 daerah 12 sensor hitam (6,32 s, 9,88 s, 12,56 s) dan sesudah 2 yang
pertama garis tetap di tengah (|simpangan| rata 0,48 s sesudahnya 2,3 dan 3,0 mm). Pada yang ketiga robot berbelok ke kanan (PWM 255/−255), garis lepas, lalu dihentikan. Dengan PWM rata
53 dari 255 dan 10% sampel ada roda yang diputar mundur, jalan ini tetap pelan dan banyak
koreksi; "terbaik" artinya paling rapi di antara data hari itu, bukan sudah memenuhi sasaran.

Paling buruk: j0004 (4,9 s, simpangan rata 14,0 mm, kembar MUX 65%) dan
j0012 (garis terlihat 57%, 36 kali kehilangan, kembar MUX
59%).

## 4. Rekam simpang s0001–s0003

Ketiganya dibuat pada menyala ke-15 dengan `rekam 10` tiga kali berturut-turut tanpa `prog jalan` di antaranya (`konsol.txt`), mode 0,
PWM 0: **didorong tangan, motor mati**. Jenis simpang tiap rekaman **tidak tercatat** di repo (panduan meminta dicatat di kertas/video).

| Besaran | s0001 | s0002 | s0003 |
|---|---|---|---|
| Sampel / lama | 371 / 10,0 s | 380 / 10,0 s | 373 / 10,0 s |
| Mode, PWM maks | 0 (diam), 0 | 0 (diam), 0 | 0 (diam), 0 |
| Encoder kanan: maju / mundur (mm) | 208,7 / 156,7 | 341,3 / 262,5 | 263,4 / 346,3 |
| Encoder kanan: ganti arah | 5 | 6 | 5 |
| Encoder kiri: naik / turun (hitungan) | 1036 / 16 | 1942 / 8 | 1840 / 12 |
| `jarak_mm` awal → akhir | 373,1 → 467,7 | 738,1 → 907,7 | 1241,0 → 1322,6 |
| Sensor ≥ 500 serentak, maks (pola) | 8 (1FE) | 7 (7F0) | 7 (63E) |
| Sampel ≥ 6 / ≥ 8 / 12 sensor | 41 / 28 / 0 | 5 / 0 / 0 | 20 / 0 / 0 |
| Blok hitam bersambung terlebar (mm, tengah ke tengah sensor) | 56,0 (3FC) | 47,5 (7F0) | 40,4 (1F8) |
| Sensor hitam terluar kiri–kanan, maks (mm) | 82,8 | 82,8 | 76,7 |
| Cabang kiri diakui (sampel, %) | 85 (22,9%) | 40 (10,5%) | 23 (6,2%) |
| Cabang kanan diakui (sampel, %) | 67 (18,1%) | 78 (20,5%) | 213 (57,1%) |
| Kiri dan kanan bersamaan (sampel) | 35 | 13 | 23 |
| Garis hilang menurut firmware | 20,5% | 8,4% | 0,8% |
| Pola berlubang 1-0-1 (sampel, %) | 42 (11,3%) | 8 (2,1%) | 55 (14,7%) |
| Sensor yang jadi lubang | S3:1 S4:21 S7:2 S8:18 S9:16 S11:3 | S6:2 S7:1 S9:5 | S4:7 S6:14 S7:8 S9:12 S11:19 |
| Median nilai S6/S7 tertinggi saat garis ada | 472 | 584 | 678 |
| Pasangan kembar MUX_S2 (S2=S6 / S7=S11 / S8=S12) | 5,6 / 3,5 / 3,3% | 1,6 / 0,0 / 0,0% | 0,4 / 0,0 / 1,5% |

Per lintasan (dipisah di titik balik encoder kanan, histeresis 10 hitungan = 1,3 mm; lintasan < 5 mm dibuang):

| Rekaman | Lintasan | Arah | Waktu (s) | Encoder kanan (mm) | Sensor hitam maks | Sampel lengan kiri | Sampel lengan kanan | Sampel kedua lengan | Garis hilang (sampel) |
|---|---|---|---|---|---|---|---|---|---|
| s0001 | 1 | maju | 2,22–3,53 | 86,2 | 8 | 14 | 11 | 4 | 10 |
| s0001 | 2 | mundur | 3,53–5,26 | -67,3 | 8 | 24 | 30 | 11 | 5 |
| s0001 | 3 | maju | 5,26–7,20 | 49,7 | 8 | 19 | 10 | 9 | 38 |
| s0001 | 4 | mundur | 7,20–8,31 | -75,3 | 8 | 14 | 7 | 6 | 6 |
| s0001 | 5 | maju | 8,31–9,48 | 72,8 | 8 | 14 | 9 | 6 | 10 |
| s0001 | 6 | mundur | 9,48–9,99 | -14,1 | 2 | 0 | 2 | 0 | 10 |
| s0002 | 1 | maju | 1,60–2,71 | 53,5 | 5 | 2 | 8 | 2 | 6 |
| s0002 | 2 | mundur | 2,71–3,94 | -66,2 | 7 | 9 | 13 | 3 | 8 |
| s0002 | 3 | maju | 3,94–5,69 | 70,0 | 5 | 23 | 13 | 6 | 12 |
| s0002 | 4 | mundur | 5,69–7,69 | -79,3 | 5 | 4 | 32 | 2 | 0 |
| s0002 | 5 | maju | 7,69–8,48 | 96,5 | 3 | 1 | 4 | 0 | 2 |
| s0002 | 6 | mundur | 8,48–9,28 | -116,3 | 5 | 0 | 6 | 0 | 0 |
| s0002 | 7 | maju | 9,28–10,00 | 120,6 | 3 | 2 | 2 | 0 | 4 |
| s0003 | 1 | maju | 1,31–2,21 | 54,0 | 4 | 3 | 22 | 3 | 3 |
| s0003 | 2 | mundur | 2,21–3,47 | -127,2 | 6 | 5 | 24 | 5 | 0 |
| s0003 | 3 | maju | 3,47–4,80 | 109,5 | 6 | 3 | 25 | 3 | 0 |
| s0003 | 4 | mundur | 4,80–6,62 | -107,0 | 7 | 4 | 35 | 4 | 0 |
| s0003 | 5 | maju | 6,62–8,26 | 99,8 | 6 | 4 | 33 | 4 | 0 |
| s0003 | 6 | mundur | 8,26–10,00 | -112,0 | 7 | 4 | 33 | 4 | 0 |

**Apa yang terekam**

- **s0001**: 5 lintasan penuh; di **tiap** lintasan 8 sensor hitam serentak (pola 1FE = S2–S9 atau 3FC = S3–S10) dan kedua lengan
  (S1–S3 dan S10–S12) hitam bersamaan 4–11 sampel. Urutannya cocok dengan garis melintang di bawah busur sensor: tengah dulu (busur
  tengah 11,6 mm lebih depan dari ujung), lalu ujung kiri + kanan dengan garis tengah tipis (pola C07, 8C1). Garis tengahnya lemah:
  median nilai S6/S7 tertinggi saat garis ada 472 (di bawah ambang 500), dan
  20,5% sampel dianggap garis hilang.
- **s0002**: maks 7 sensor (7F0 = S5–S11), kedua lengan bersamaan hanya 13 sampel (lintasan 1–4), lengan kanan 78 sampel vs kiri 40.
  Paling tidak jelas dari ketiganya.
- **s0003**: robot diam 1,3 s pertama dengan S9–S11 sudah hitam. Di **tiap** lintasan lengan kanan jauh lebih sering hitam
  (22–35 sampel) daripada kiri (3–5 sampel); maks 7 sensor; tidak ada pita melintang yang menutup kedua sisi seperti s0001.
- Di ketiga rekaman firmware mengakui cabang kiri **dan** kanan bersamaan (35 / 13 / 23 sampel), jadi pemicu "persimpangan" yang
  sekarang akan menyala di ketiganya. Di rekaman ini sampel "cabang diakui" hampir sama persis dengan sampel yang lengannya hitam (≥ 99,7%
  sampel cocok), jadi konfirmasi 3 bacaan tidak menyaring apa-apa saat didorong tangan.

**Cukupkah untuk membedakan perempatan (+) dan pertigaan/cabang Y? Belum.**

1. Tidak ada label: tidak diketahui rekaman mana yang perempatan dan mana yang pertigaan. Polanya bisa diduga (s0001 seperti garis
   melintang, s0003 seperti cabang ke kanan), tetapi dugaan tidak bisa dipakai untuk menguji aturan.
2. Jumlahnya 3, panduan meminta 3 per jenis (6), masing-masing satu lintasan lurus.
3. Didorong maju-mundur 5–6 kali, jadi satu simpang terekam berkali-kali dari dua arah dengan kecepatan tangan yang berubah.
4. **`jarak_mm` tidak bisa dipakai**: encoder kiri naik 1036/1942/1840
   hitungan tetapi hanya turun 16/8/12
   walau robot jelas didorong mundur (encoder kanan turun 1164/1950/2572).
   Besarnya ±0,4× gerak roda kanan. Dugaan: encoder kiri hanya membaca satu kanal (tanpa arah), gejala mirip 18/12. **Belum dicek di
   robot.** Karena itu lebar pita dalam mm sepanjang arah jalan dan "apakah garis tengah berlanjut sesudah pita" tidak bisa diukur;
   sumbu jarak di analisis ini memakai encoder kanan saja.
5. Tidak pernah 12 sensor hitam serentak (maks 8), padahal di rekaman jalan j ada 19 kejadian 12 sensor hitam (pola FFF, mis.
   j0011 6,32 s). Sebabnya belum diketahui (posisi dorongan, hidung terangkat, atau simpang yang berbeda).
6. Pola berlubang (satu sensor putih diapit dua sensor hitam) 11,3% / 2,1% /
   14,7% sampel. Garis 2 cm dengan jarak sensor ±8 mm tidak bisa membuat pola ini; sensor yang
   jadi lubang berganti-ganti (S4, S8, S9, S6, S11), bukan satu sensor rusak. Pasangan kembar MUX_S2 di rekaman ini hanya 0–6%.

**Yang perlu untuk rekaman berikutnya:** 3× perempatan + 3× pertigaan, **satu arah saja** (dorong maju sekali), catat nomor sNNNN +
jenisnya, cek dulu encoder kiri turun saat roda diputar mundur (`enc` di konsol). Alternatif yang sudah ada: rekaman jalan j memuat
68 kejadian pola ≥ 8 sensor (38 di jalan yang datanya bersih), tapi juga tanpa label jenis simpang dan tanpa encoder.

## 5. Rekaman sensor 17/12 dan sensor mentah 21/12

Nilai mentah ADC 0–4095 (putih kecil, hitam besar). Statistik per sensor di `csv/kotak_sensor_statistik.csv`.

**Pasangan kembar (MUX_S2, sudah diketahui, bukan temuan baru)**: persen bacaan yang selisih pasangannya ≤ 20 ADC.

| Berkas | S1=S5 | S2=S6 | S7=S11 | S8=S12 |
|---|---|---|---|---|
| sensor-mentah-21-12-a.txt | 1% | 1% | 0% | 1% |
| sensor-mentah-21-12-b.txt | 0% | 0% | 0% | 0% |
| sensor-mentah-21-12-c-mux-s2.txt | 72% | 73% | 68% | 80% |
| sensor-mentah-21-12-d-sesudah-upload-rekam.txt | 74% | 86% | 78% | 72% |
| sensor-mentah-21-12-e-mux-macet-tetap.txt | 92% | 99% | 100% | 100% |
| sensor-mentah-21-12-f-sesudah-abaikan.txt | 89% | 100% | 11% | 100% |

Rekaman 17/12 (halaman web, 33 baris tiap berkas, ±0,3 s per baris): rata-rata selisih S2/S6, S7/S11, S8/S12 hanya 9–15 ADC
(kembar), S1/S5 525–564 ADC (tidak). Cocok dengan catatan `olah_rekam.py` ("rekaman 17/12 yang kembar: 10–13").

Di rekaman jalan j, kembar MUX > 5% ada di j0001, j0003, j0004, j0005, j0006, j0007, j0012, j0013 (9–65%);
bersih (≤ 1,4%) di j0002, j0008, j0009, j0010, j0011, j0014, j0015. Ini menjawab sebagian "Batasan data" Tabel hasil uji (waktu kejadian kembar relatif
terhadap jalan tidak diketahui): sekarang terlihat jalan mana yang terdampak.

**rekam-sensor-2026-12-16T195456.csv** (halaman web 17/12 dini hari, mentah ADC, n = 33)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 1697 | 2230 | 1815 | 1932 | 1612 | 2231 | 2699 | 2870 | 2090 | 2420 | 2696 | 2871 |
| Min | 1092 | 1664 | 1178 | 1435 | 1123 | 1644 | 1805 | 2130 | 1439 | 1968 | 1829 | 2154 |
| Maks | 3051 | 4095 | 3243 | 3241 | 2821 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 |
| Simp. baku | 664 | 882 | 639 | 577 | 539 | 884 | 1006 | 842 | 882 | 562 | 1009 | 842 |
| % = 4095 | 0 | 15 | 0 | 0 | 0 | 15 | 30 | 30 | 9 | 6 | 30 | 30 |

**rekam-sensor-2026-12-16T195517.csv** (halaman web 17/12 dini hari, mentah ADC, n = 33)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 1538 | 2323 | 1842 | 1943 | 1622 | 2325 | 2404 | 2579 | 2012 | 2535 | 2399 | 2577 |
| Min | 1067 | 1671 | 1298 | 1423 | 1112 | 1662 | 1815 | 2160 | 1457 | 1980 | 1828 | 2143 |
| Maks | 3071 | 4095 | 3102 | 3062 | 2638 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 |
| Simp. baku | 571 | 880 | 598 | 538 | 504 | 883 | 888 | 679 | 852 | 778 | 891 | 684 |
| % = 4095 | 0 | 9 | 0 | 0 | 0 | 9 | 21 | 12 | 12 | 18 | 21 | 12 |

**sensor-mentah-21-12-a.txt** (baterai mati, 0-85 s diam lalu dipegang/disenter (kalibrasi-putih-21-12.md), n = 1485)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3300 | 2970 | 2977 | 3154 | 2978 | 3654 | 3980 | 3982 | 2700 | 2817 | 3067 | 1773 |
| Min | 792 | 951 | 1600 | 2211 | 2709 | 1891 | 1727 | 1603 | 171 | 1502 | 2440 | 288 |
| Maks | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 |
| Simp. baku | 340 | 408 | 279 | 166 | 117 | 325 | 409 | 422 | 309 | 184 | 163 | 344 |
| % = 4095 | 1 | 1 | 1 | 1 | 1 | 1 | 92 | 92 | 1 | 1 | 2 | 1 |

**sensor-mentah-21-12-b.txt** (0-78 s diutak-atik, 80-120 s diam di putih baterai 7,81 V (kalibrasi-putih-21-12.md), n = 1185)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 2577 | 2726 | 2370 | 3057 | 3184 | 2922 | 2574 | 2649 | 2080 | 2734 | 3121 | 1921 |
| Min | 317 | 373 | 114 | 710 | 1082 | 80 | 145 | 831 | 112 | 1052 | 2095 | 118 |
| Maks | 4095 | 4095 | 4095 | 4095 | 4095 | 4095 | 3521 | 3891 | 3645 | 3961 | 4056 | 3856 |
| Simp. baku | 1037 | 439 | 994 | 777 | 728 | 1016 | 522 | 578 | 414 | 292 | 239 | 774 |
| % = 4095 | 0 | 0 | 0 | 0 | 34 | 34 | 0 | 0 | 0 | 0 | 0 | 0 |

**sensor-mentah-21-12-b.txt [85-123 s]** (segmen putih untuk cek silang kalibrasi-putih-21-12.md, n = 351)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3111 | 2764 | 2717 | 2802 | 2590 | 2220 | 2450 | 2822 | 1921 | 2737 | 3160 | 1995 |
| Min | 2955 | 2651 | 2686 | 2688 | 2422 | 2122 | 2348 | 2727 | 1863 | 2626 | 3036 | 1934 |
| Maks | 3184 | 2961 | 2784 | 2874 | 2737 | 2320 | 2549 | 3093 | 2177 | 2848 | 3280 | 2233 |
| Simp. baku | 14 | 17 | 13 | 15 | 18 | 16 | 12 | 19 | 18 | 14 | 16 | 18 |
| % = 4095 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**sensor-mentah-21-12-c-mux-s2.txt** (sesudah upload paket baru, MUX_S2 rusak (log-kerja 21/12), n = 96)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3437 | 3488 | 2898 | 2844 | 3565 | 3651 | 3452 | 2820 | 2972 | 2832 | 3382 | 2665 |
| Min | 2835 | 2658 | 2454 | 2377 | 2837 | 2658 | 3105 | 2528 | 2798 | 2673 | 3117 | 2529 |
| Maks | 4095 | 4095 | 3568 | 3403 | 4095 | 4095 | 4095 | 4095 | 3761 | 3467 | 4095 | 4095 |
| Simp. baku | 618 | 703 | 469 | 446 | 614 | 659 | 382 | 592 | 255 | 217 | 325 | 388 |
| % = 4095 | 47 | 57 | 0 | 0 | 57 | 69 | 26 | 18 | 0 | 0 | 17 | 6 |

**sensor-mentah-21-12-d-sesudah-upload-rekam.txt** (sesudah upload paket rekam, MUX_S2 masih rusak (log-kerja 21/12), n = 96)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3016 | 3126 | 2326 | 2319 | 3187 | 3279 | 3223 | 2348 | 2784 | 2677 | 3056 | 1809 |
| Min | 1948 | 1951 | 1686 | 1665 | 1948 | 1953 | 2354 | 673 | 2019 | 1985 | 2345 | 670 |
| Maks | 4095 | 4095 | 3470 | 3275 | 4095 | 4095 | 4095 | 4095 | 3556 | 3409 | 4095 | 4095 |
| Simp. baku | 859 | 1008 | 517 | 423 | 861 | 981 | 732 | 1454 | 589 | 530 | 664 | 1208 |
| % = 4095 | 20 | 42 | 0 | 0 | 21 | 50 | 38 | 40 | 0 | 0 | 26 | 21 |

**sensor-mentah-21-12-e-mux-macet-tetap.txt** (MUX_S2 macet tetap (log-kerja 21/12), n = 95)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3525 | 3173 | 2844 | 2474 | 3523 | 3173 | 3604 | 3108 | 2951 | 2524 | 3603 | 3107 |
| Min | 3488 | 3154 | 2815 | 2428 | 3502 | 3152 | 3571 | 3044 | 2924 | 2467 | 3569 | 3041 |
| Maks | 3555 | 3197 | 2864 | 2489 | 3545 | 3190 | 3626 | 3138 | 2963 | 2544 | 3632 | 3136 |
| Simp. baku | 14 | 8 | 7 | 8 | 7 | 7 | 10 | 14 | 8 | 10 | 9 | 14 |
| % = 4095 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**sensor-mentah-21-12-f-sesudah-abaikan.txt** (sesudah user memutuskan MUX diabaikan (log-kerja 21/12), n = 47)

|  | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | S11 | S12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rata | 3528 | 3174 | 2828 | 2434 | 3528 | 3173 | 3843 | 3106 | 2884 | 2440 | 3605 | 3107 |
| Min | 3505 | 3162 | 2819 | 2417 | 3516 | 3162 | 3448 | 3094 | 2772 | 2348 | 3598 | 3094 |
| Maks | 3546 | 3184 | 2835 | 2444 | 3542 | 3181 | 4095 | 3116 | 2932 | 2486 | 3617 | 3118 |
| Simp. baku | 10 | 5 | 4 | 5 | 5 | 5 | 201 | 5 | 42 | 35 | 5 | 4 |
| % = 4095 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 |

Cek silang: segmen putih `sensor-mentah-21-12-b.txt` 85–123 s memberi rata-rata S1–S12 3111 / 2764 / 2717 / 2802 / 2590 / 2220 / 2450 /
2822 / 1921 / 2737 / 3160 / 1995, selisih ≤ 2 dari tabel `kalibrasi-putih-21-12.md` (berkas itu memakai 85–120 s + 3 s, 381 bacaan;
di sini 351 bacaan yang kolom waktunya 85–123 s). Simpangan baku saat diam di putih 12–19 ADC, sama dengan dokumen itu.

## 6. Grafik

| Berkas | Isi |
|---|---|
| `grafik/kotak_g1_posisi_jalan_terbaik.png` | j0011: simpangan (mm) dan PWM kiri/kanan terhadap waktu; titik oranye = sampel pola 000 |
| `grafik/kotak_g2_histogram_simpangan.png` | Sebaran simpangan bertanda 14 jalan ikut garis digabung vs j0011 (persen sampel) |
| `grafik/kotak_g2b_simpangan_per_jalan.png` | Kotak-garis \|simpangan\| per jalan + titik RMS |
| `grafik/kotak_g3_baterai.png` | Kiri: tegangan selama tiap jalan; kanan: catatan konsol tiap ±60 s per kali menyala |
| `grafik/kotak_g4_simpang_s0001.png` … `s0003.png` | 12 sensor ternormalisasi, encoder kanan dan kiri, jumlah sensor hitam terhadap waktu |

## 7. File CSV

| Berkas | Isi |
|---|---|
| `csv/metrik_jalan.csv` | Semua metrik per jalan (termasuk kolom peringkat dan `terbaik`) |
| `csv/simpang.csv` | Ringkasan tiap rekam simpang |
| `csv/kotak_simpang_lintasan.csv` | Rekam simpang per lintasan maju/mundur |
| `csv/kotak_pola_lebar.csv` | Tiap kejadian ≥ 8 sensor hitam di rekaman jalan (waktu, pola, keadaan 0,48 s sesudahnya) |
| `csv/kotak_baterai_konsol.csv` | Catatan baterai berkala dari konsol (0,00 V = hanya USB) |
| `csv/kotak_sensor_statistik.csv`, `csv/kotak_sensor_kembar.csv` | Statistik per sensor dan pasangan kembar rekaman 17/12 dan 21/12 |

## 8. Keterbatasan data

- Kotak hitam jalan tidak menyimpan encoder: kecepatan, jarak, dan titik berhenti tidak bisa dihitung dari jNNNN.
- Simpangan = posisi garis di bawah busur sensor, dibatasi ±41,4 mm, bukan galat lintasan. Untuk sampel tanpa garis tidak ada simpangan.
- Jalan j0001–j0013 direkam pada menyala ke-1 dengan program sebelum paket kunci putih 21/12 diupload (`log-kerja.md` 21/12), j0014–j0015
  pada menyala ke-13; `pola` dan `posisi` dipakai apa adanya dari firmware saat itu, tidak dihitung ulang dari nilai mentah.
- 8 dari 15 jalan tercemar bacaan kembar MUX_S2; angkanya tetap ditampilkan, tapi tidak dipakai memilih jalan terbaik.
- Lintasan arena dan simpang yang dilewati tiap jalan tidak dicatat; "pola ≥ 8 sensor" bisa simpang, garis start, atau daerah hitam lain.
- `prog jalan` (program index) tidak direkam kotak hitam (catatan `log-kerja.md` 21/12), jadi hanya ada hasilnya di konsol.
- Rekam simpang: lihat butir 1–6 di bagian 4.
