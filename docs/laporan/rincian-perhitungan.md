# Rincian perhitungan rancangan LFM X1 (arsip)

Bagian C laporan akhir sebelum diringkas 15/12/2026 (permintaan user: perhitungan di laporan terlalu rinci). Angka memakai
kondisi robot per 15/12/2026. Nomor tabel di sini adalah nomor lama. Laporan hanya memuat ringkasannya.

Perancangan LFM X1 bertujuan menghasilkan robot yang mampu mengikuti garis hitam selebar 2 cm, mengenali persimpangan, dan menjalankan rute per indeks dengan kecepatan rata-rata minimal 0,5 m/s, dengan biaya dan cara perakitan yang tetap terjangkau. Nilai rancangan mempertimbangkan batas robot pada guidebook IARC tingkat SD [2], sasaran terukur pada Project Charter, batas anggaran Rp1.000.000, serta keterbatasan proses manufaktur (PCB tanpa plated through hole dan cetak 3D). Hasil perhitungan dipakai langsung sebagai konstanta firmware. Semua angka di bagian ini sudah memakai kondisi robot per 15/12/2026: ban silikon Ø36 × 19 mm, jarak tengah ban 98 mm, tanpa OLED dan board interface, dan nilai resistor yang terpasang. Nilai yang masih berupa asumsi disebutkan pada tiap tabel.

1. Konfigurasi robot. LFM X1 memakai penggerak diferensial: dua roda di kiri dan kanan digerakkan motor masing-masing, sedangkan bagian depan bertumpu pada satu titik tumpu. Robot membelok dengan membedakan kecepatan roda kiri dan kanan. Seluruh PCB dan baterai dipasang pada satu sasis skid plate cetak 3D yang dekat dengan lantai (Tabel 2.3).

Tabel 2.3 Konfigurasi dan fungsi subsistem robot

| Subsistem | Komponen | Fungsi |
|---|---|---|
| Penggerak | 2 motor N20 6 V 500 RPM dengan encoder; ban silikon Ø36 mm dipotong lebar 19 mm pada velg cetak 3D | Menggerakkan robot, membelok dengan selisih kecepatan kiri–kanan, mengukur jarak dan sudut |
| Tumpuan depan | Skid cetak 3D di bawah PCB sensor (ball caster belum dipasang) [[cek]] | Titik tumpu ketiga dan penjaga jarak sensor ke lantai |
| Sensor garis | 12 QRE1113GR pada PCB sensor berbentuk jangkar, multiplexer CD74HC4067M | Membaca posisi garis dan pola persimpangan |
| Pengendali | ESP32 DevKit | Kendali PD 1 kHz, pembacaan encoder, rute, halaman kontrol web |
| Driver motor | TB6612FNG | Mengatur arah dan kecepatan dua motor dengan PWM 20 kHz |
| Catu daya | 2 sel Li-ion 18650 seri (2S), BMS 2S, charger USB-C, buck converter MP1584 | 6,4–8,4 V untuk motor, 5 V untuk sensor dan logika |
| Antarmuka | Halaman web lewat hotspot Wi-Fi robot, buzzer | Kalibrasi, penyetelan PID, tampilan sensor, informasi baterai, mulai/berhenti |
| Badan | Sasis skid plate, dudukan motor, dinding belakang, dan velg cetak 3D (PLA/PETG) | Dudukan PCB, motor, dan baterai |

Gambar 2.2–2.4 pada laporan Google Doc (render model 3D konsep v19 tampak belakang, urai, dan samping) masih menampilkan OLED, board interface, dan ban lama, sehingga perlu dirender ulang. [[render ulang]]

2. Dimensi dan massa. Ukuran dan massa robot diperiksa terhadap batas guidebook [2]. Dimensi diambil dari model 3D, sedangkan massa dijumlahkan dari perkiraan massa setiap komponen (rincian pada Tabel 2.8).

Tabel 2.4 Pemeriksaan dimensi dan massa terhadap batas lomba

| Parameter | Rancangan | Batas guidebook | Sisa |
|---|---|---|---|
| Panjang | 206,6 mm | 250 mm | 43,4 mm |
| Lebar (sisi luar ban) | 117,0 mm | 200 mm | 83,0 mm |
| Tinggi (tanpa OLED) | ±37 mm | 100 mm | ±63 mm |
| Massa, kantong pemberat kosong | ±315 g | 350 g | ±35 g |
| Massa, kantong pemberat berisi 4 mur M8 | ±335 g | 350 g | ±15 g |

Seluruh dimensi di bawah batas. Dengan dilepasnya OLED dan board interface (±14 g), robot berpemberat kini juga berada di bawah 350 g. Perhitungan menganggap rangka interface cetak 3D masih terpasang dan ball caster diganti skid cetak. Massa sebenarnya [[isi hasil timbang]].

3. Kecepatan dan tegangan motor. Kecepatan maksimum teoritis dihitung dari putaran motor tanpa beban (n) dan diameter roda (D):

```latex
v = \frac{\pi D n}{60} = \frac{\pi \cdot 0{,}036 \cdot 500}{60} \approx 0{,}94\ \text{m/s}
```

Untuk sasaran 0,5 m/s, roda cukup berputar n = 0,5 · 60 / (π · 0,036) ≈ 265 RPM, yaitu 53% dari putaran tanpa beban. Pada beban rated (300 RPM menurut listing) kecepatan masih 0,57 m/s. Motor 6 V dipasok baterai 2S yang tegangannya 6,4–8,4 V, sehingga duty PWM maksimum dibatasi PWMmaks = 6,0 / Vbat berdasarkan tegangan baterai yang dibaca ADC (Tabel 2.5).

Tabel 2.5 Batas duty PWM motor terhadap tegangan baterai

| Kondisi baterai | Vbat | PWMmaks = 6,0 / Vbat | Nilai PWM 8 bit |
|---|---|---|---|
| Penuh (4,2 V per sel) | 8,4 V | 71,4% | 182 / 255 |
| Nominal (3,7 V per sel) | 7,4 V | 81,1% | 207 / 255 |
| Batas bawah (3,2 V per sel) | 6,4 V | 93,8% | 239 / 255 |

4. Kebutuhan torsi motor. Perhitungan torsi memastikan motor mampu mempercepat robot dari diam sampai mendekati kecepatan maksimum. Massa yang dipakai adalah massa terbesar, yaitu dengan pemberat, dibulatkan ke atas.

Tabel 2.6 Parameter perhitungan torsi motor

| Parameter | Simbol | Nilai |
|---|---|---|
| Massa robot dengan pemberat (335 g, dibulatkan) | m | 0,34 kg |
| Jari-jari roda (36 / 2) | r | 18 mm |
| Percepatan rancangan: 0 → 0,9 m/s dalam 0,5 s | a | 1,8 m/s² |
| Koefisien hambatan gulir ban di banner (asumsi) | Crr | 0,02 |
| Percepatan gravitasi | g | 9,81 m/s² |
| Faktor keamanan | SF | 2 |
| Torsi rated N20 500 RPM (listing) | τrated | 0,20 kgf·cm |
| Torsi stall N20 500 RPM (listing) | τstall | 0,45 kgf·cm |

Tabel 2.7 Perhitungan torsi kebutuhan per roda

| Besaran | Rumus | Hasil |
|---|---|---|
| Gaya percepatan | Fa = m · a = 0,34 · 1,8 | 0,612 N |
| Hambatan gulir | Frr = Crr · m · g = 0,02 · 0,34 · 9,81 | 0,067 N |
| Gaya dorong total | F = Fa + Frr | 0,679 N |
| Torsi total di kedua roda | τ = F · r = 0,679 · 18 | 12,22 N·mm |
| Torsi per roda | τ / 2 | 6,11 N·mm |
| Torsi rancangan per roda | SF · τ / 2 = 2 · 6,11 | 12,22 N·mm ≈ 0,125 kgf·cm |

Torsi rated motor 0,20 kgf·cm adalah 1,6 kali torsi rancangan yang sudah memuat faktor keamanan 2, dan torsi stall 0,45 kgf·cm adalah 3,6 kalinya. Motor N20 500 RPM memenuhi kebutuhan torsi. Roda Ø36 sedikit menaikkan kebutuhan torsi dibanding roda Ø34 pada rancangan awal (0,118 kgf·cm).

5. Keseimbangan dan batas percepatan. Baterai diletakkan di belakang poros roda, sedangkan PCB dan sensor berada di depan poros. Saat berakselerasi, gaya inersia pada titik berat cenderung mengangkat hidung robot. Hidung mulai terangkat bila momen gaya inersia terhadap titik kontak roda melebihi momen berat robot:

```latex
m\, a\, z_G > m\, g\, y_G \quad\Rightarrow\quad a_{maks} = \frac{g\, y_G}{z_G}
```

yG adalah jarak titik berat di depan poros roda dan zG tinggi titik berat dari lantai, dihitung dengan yG = Σ(m · y) / Σm dan zG = Σ(m · z) / Σm (Tabel 2.8). Massa setiap komponen masih perkiraan dan belum ditimbang.

Tabel 2.8 Massa dan letak titik berat kelompok komponen (tanpa OLED dan board interface)

| Kelompok komponen | m (g) | y (mm) | z (mm) | m · y (g·mm) | m · z (g·mm) |
|---|---|---|---|---|---|
| Baterai 2 × 18650, holder, strap, baut holder | 109,0 | −41,0 | 23,4 | −4.469,0 | 2.554,0 |
| Charger USB-C, BMS 2S, kabel baterai | 13,0 | −62,9 | 25,7 | −817,2 | 333,5 |
| 2 motor N20 dengan encoder, 2 velg dan ban silikon | 55,8 | 0,0 | 18,0 | 0,0 | 1.003,5 |
| Sasis cetak 3D (skid plate, dudukan motor, dinding belakang, kantong pemberat, rangka interface, skid) | 60,3 | 10,7 | 15,6 | 642,2 | 938,6 |
| PCB utama, ESP32, TB6612FNG, MP1584, konektor | 48,5 | 50,6 | 22,0 | 2.454,8 | 1.066,8 |
| PCB sensor dan komponennya | 10,0 | 110,0 | 5,6 | 1.100,0 | 56,0 |
| Baut, mur, spacer, kabel | 18,0 | 50,6 | 17,7 | 910,0 | 318,0 |
| Jumlah tanpa pemberat | 314,5 | yG = −0,6 | zG = 19,9 | −179,2 | 6.270,4 |
| Pemberat 4 mur M8 | 20,8 | 91,8 | 19,5 | 1.908,4 | 405,6 |
| Jumlah dengan pemberat | 335,3 | yG = 5,2 | zG = 19,9 | 1.729,2 | 6.676,0 |

Keterangan: y diukur dari poros roda, positif ke depan; z diukur dari lantai.

Tanpa pemberat, titik berat berada ±0,6 mm di belakang poros roda. Selisih ini lebih kecil daripada ketelitian perkiraan massa, tetapi artinya tumpuan depan hampir tidak menekan lantai dan hidung dapat terangkat begitu robot berakselerasi. Pada rancangan awal kondisi ini masih tertolong oleh OLED dan board interface di depan poros. Karena itu kantong pemberat sekarang wajib diisi 4 mur M8, dan firmware tetap membatasi percepatan 0,8 m/s² (konstanta ACCEL_MAX_MM_S2). Hasilnya pada Tabel 2.9, dengan beban tumpuan depan = yG / 85,6 mm (letak skid).

Tabel 2.9 Hasil perhitungan keseimbangan robot

| Kondisi | Massa | yG | zG | Beban tumpuan depan | amaks | Faktor keamanan (amaks / 0,8) |
|---|---|---|---|---|---|---|
| Kantong pemberat kosong | ±315 g | −0,6 mm | 19,9 mm | ±0% | ±0 m/s² | Tidak memenuhi |
| Berisi 4 mur M8 | ±335 g | 5,2 mm | 19,9 mm | 6,0% | 2,5 m/s² | 3,2 |

Pemberat terpasang atau belum pada robot sekarang [[cek]]. Cara memeriksanya: letakkan robot di meja, lalu tekan ekornya sedikit. Bila hidung langsung terangkat dan tidak kembali, pemberat diperlukan.

6. Encoder dan belok 90°. Sesuai arahan dosen, robot tidak memakai IMU. Belok 90° di persimpangan diukur dari putaran roda oleh encoder, lalu dikunci kembali ke garis oleh sensor.

Tabel 2.10 Perhitungan resolusi encoder

| Parameter | Simbol | Nilai |
|---|---|---|
| Pulsa encoder per putaran poros motor (asumsi, menunggu konfirmasi penjual) | PPR | 7 |
| Rasio gearbox (listing) | i | 30 : 1 |
| Hitungan per putaran roda, kuadratur ×4 (7 · 30 · 4) | CPR | 840 |
| Jarak per hitungan (π · 36 / 840) | Δs | 0,135 mm |
| Jarak antar tengah ban | b | 98 mm |
| Busur tiap roda saat putar di tempat 90° ((π / 2) · (98 / 2)) | s90 | 77,0 mm |
| Hitungan encoder per belok 90° (77,0 / 0,135) | N90 | 572 |
| Resolusi sudut belok (90 / 572) | – | 0,16° per hitungan |
| Laju hitungan pada 500 RPM (500 / 60 · 840) | – | 7.000 per detik per roda |

Resolusi 0,16° jauh lebih halus daripada kebutuhan belok pada simpang T 90°. Laju 7.000 hitungan per detik dibaca oleh penghitung pulsa perangkat keras ESP32 (PCNT), sehingga tidak membebani prosesor.

7. Sensor garis dan posisi garis. Dua belas sensor disusun di sepanjang busur PCB sensor dengan jarak 8 mm. Setiap nilai sensor dinormalisasi menjadi vi = 0–1000 berdasarkan kalibrasi, lalu posisi garis dihitung sebagai rata-rata berbobot koordinat x sensor (xi), diskalakan terhadap koordinat sensor terluar (x12):

```latex
p = 1000 \cdot \frac{\sum v_i\, x_i / \sum v_i}{x_{12}}
```

Tabel 2.11 Parameter geometri dan pembacaan sensor garis

| Parameter | Simbol | Nilai |
|---|---|---|
| Jumlah sensor | N | 12 |
| Jarak antar sensor di sepanjang busur | – | 8 mm |
| Koordinat x sensor 1–6 (sensor 7–12 simetris, bertanda positif) | xi | −41,39; −35,26; −28,01; −20,19; −12,22; −4,25 mm |
| Lebar jangkauan baca (2 · 41,39) | – | 82,8 mm |
| Jarak sensor di depan poros roda | – | 114,7–126,3 mm |
| Lebar garis (guidebook) | – | 20 mm |
| Sensor yang melihat garis sekaligus (20 / 8) | – | 2–3 sensor |
| Satuan posisi (41,39 / 1000) | – | 0,041 mm |
| Sasaran akurasi 2 mm dalam satuan posisi (2 / 0,041) | – | ±48 |
| Waktu baca 12 sensor lewat multiplexer (12 · ±30 µs) | – | ±0,36 ms |
| Jarak tempuh per siklus kendali 1 ms pada 0,5 m/s | – | 0,5 mm |

Karena garis 20 mm selalu menutupi 2–3 sensor, rata-rata berbobot dapat menentukan posisi di antara dua sensor. Pembacaan 12 sensor (±0,36 ms) juga muat dalam satu siklus kendali 1 ms.

8. Rangkaian dan daya. (Sejak 15/12/2026 modulnya MP1584 keluaran tetap 5,0 V, sehingga rel +5 V setelah D1 ±4,66 V dan arus LED sensor 15,7 mA. Anggaran daya di Tabel 2.13 sudah memakai nilai baru, sedangkan Tabel 2.12 masih nilai rancangan lama.) Keluaran buck converter MP1584 dirancang 5,35 V supaya rel +5 V setelah dioda pelindung D1 (turun ±0,35 V) bernilai ±5,0 V. Trimpot MP1584 rusak saat disetel (12/12/2026) dan direncanakan diganti resistor tetap 47 kΩ (±5,36 V); tegangan keluaran sekarang [[isi hasil ukur]]. Perhitungan pada Tabel 2.12 memakai nilai resistor yang terpasang: pull-up 12 sensor 12 kΩ, sedangkan pembagi baterai, pull-down buzzer, dan pull-up tombol di PCB utama 10 kΩ (dicek 13/12/2026).

Tabel 2.12 Perhitungan komponen rangkaian

| Bagian | Perhitungan | Hasil |
|---|---|---|
| Arus LED IR sensor (R 220 Ω, VF ±1,2 V [4]) | I = (5,0 − 1,2) / 220 | 17,3 mA per sensor (maks. 50 mA); 207 mA untuk 12 sensor |
| Daya resistor LED (0805, 125 mW) | P = I² · R = 0,0173² · 220 | 66 mW |
| Pull-up fototransistor (12 kΩ) | I = 3,3 / 12.000 | 0,28 mA per sensor |
| Pembagi tegangan baterai (100 kΩ / 10 kΩ) | VADC = Vbat · 10 / 110 | 8,4 V → 0,76 V; 7,4 V → 0,67 V; 6,4 V → 0,58 V |
| Resolusi baca tegangan baterai | 3,1 V / 4095 / (10 / 110) | ±8 mV per langkah ADC |
| Tangga resistor 5 tombol (pull-up 10 kΩ; Rk = 1k, 3k9, 10k, 18k, 39k), tidak dipakai sejak 13/12 | V = 3,3 · Rk / (10k + Rk) | 0,30 / 0,93 / 1,65 / 2,12 / 2,63 V |
| Arus basis buzzer (R 1 kΩ, pull-down 10 kΩ, S8050) | IB = (3,3 − 0,7) / 1k − 0,7 / 10k | 2,53 mA, cukup untuk arus kolektor ±215 mA (hFE ≥ 85) |

Tabel 2.13 Anggaran daya (dihitung ulang 16/12/2026 dari datasheet; di laporan = Tabel 2.4)

| Beban | Dasar angka | Ringan | Berat |
|---|---|---|---|
| 12 LED IR QRE1113GR | (4,66 − 1,2) V / 220 Ω = 15,7 mA per LED | 189 mA | 189 mA |
| ESP32 dengan Wi-Fi menyala | Menerima 100 mA, mengirim 240 mA | 100 mA | 240 mA |
| 2 encoder (4 sensor Hall) | Maks. 3,5 mA per sensor, sejenis DRV5013 | 14 mA | 14 mA |
| 12 pull-up 12 kΩ dan logika TB6612 | 3,3 V / 12 kΩ per sensor; 1,8 mA | 5 mA | 5 mA |
| Jumlah arus rel 5 V | Penjumlahan empat baris di atas | 308 mA | 448 mA |
| Daya rel 5 V dari baterai | 5 V · I / 0,85 | 1,81 W | 2,63 W |
| 2 motor N20 | 2 · 6 V · 60 mA tanpa beban; 2 · 6 V · 170 mA rated | 0,72 W | 2,04 W |
| **Daya total** | Daya rel 5 V + daya motor | **2,53 W** | **4,67 W** |

Sumber angka (PDF-nya dibaca 16/12/2026):

| Angka | Sumber |
|---|---|
| VF LED IR 1,2 V (tipikal, 20 mA), maks. 50 mA | onsemi QRE1113, Rev. 9 |
| Penerimaan Wi-Fi 95–100 mA; pengiriman 802.11b 240 mA, 11g 190 mA, 11n 180 mA | Espressif ESP32 Series v5.3, Tabel 5-4 |
| VF dioda D1 0,34 V (maks., 0,1 A), jadi rel = 5,0 − 0,34 = 4,66 V | onsemi 1N5819, Rev. 11 |
| Efisiensi ±86% pada 0,3–0,5 A (grafik, VIN 12 V, VOUT 3,3 V, 500 kHz); dipakai 85% | MPS MP1584, Rev. 1.0, hal. 1 |
| Arus sensor Hall maks. 3,5 mA | TI DRV5013, SLIS150N (IC di encoder motor kita tidak diketahui) |
| Arus logika TB6612 maks. 1,8 mA (VCC 3 V) | Toshiba TB6612FNG |
| Arus motor tanpa beban 60 mA | Lembar motor BJ-N20-12-1000 (versi 12 V, 1:30), motor sejenis |
| Arus motor rated 170 mA | Listing penjual (bukan datasheet) |
| Kapasitas diuji pada 0,2C (600 mA), batas buang 2,5 V per sel | Samsung INR18650-30Q, sel sejenis (merek sel kita lain) |

Yang masih asumsi: pemakaian 90% isi baterai sampai ±3,2 V per sel. Yang belum dihitung karena kecil: arus diam regulator
dan LED indikator papan ESP32, rugi TB6612 (±0,03 W), dan buzzer yang hanya sesekali.

Energi 7,4 V · 3 Ah · 0,9 ≈ 20 Wh (dua sel seri: tegangan dijumlahkan, kapasitas tetap 3.000 mAh). Lama pakai t = E / P:

```latex
t = \frac{20}{4{,}67} \approx 4{,}3\ \text{jam (berat)} \quad\text{sampai}\quad t = \frac{20}{2{,}53} \approx 7{,}9\ \text{jam (ringan)}
```

Kapasitas minimal untuk ±3 jam pada beban berat: 4,67 · 3 / (7,4 · 0,9) ≈ 2,1 Ah, jadi 3.000 mAh bercadangan 1,4 kali dan
masih di bawah batas 4.000 mAh guidebook. Bila kapasitas nyata sel hanya 2.000 mAh, lama pakai beban berat ±2,8 jam.
Bila lampu sensor (12 LED putih, ±85 mA) dipasang, daya berat menjadi ±5,2 W dan lama pakainya ±3,9 jam.

Pengisian dengan adaptor 5 V 2 A (10 W, efisiensi charger 85%, asumsi) memberi arus ±1,0 A ke baterai 8,4 V, sehingga baterai penuh dalam ±3–3,5 jam.

9. Rekapitulasi hasil perhitungan.

Tabel 2.14 Rekapitulasi hasil perhitungan rancangan

| Besaran | Hasil | Sasaran / batas | Keterangan |
|---|---|---|---|
| Kecepatan maksimum teoritis | 0,94 m/s | ≥ 0,5 m/s | Memenuhi |
| Torsi rancangan per roda (SF 2) | 0,125 kgf·cm | Rated 0,20 kgf·cm | Memenuhi (1,6×) |
| Dimensi p × l × t | 206,6 × 117 × ±37 mm | 250 × 200 × 100 mm | Memenuhi |
| Massa | ±315 g (±335 g berpemberat) | 350 g | Memenuhi (perkiraan) |
| Percepatan hidung terangkat | ±0 m/s² (2,5 m/s² berpemberat) | Batas firmware 0,8 m/s² | Memenuhi hanya dengan pemberat |
| Resolusi sudut belok | 0,16° per hitungan | Belok 90° | Memenuhi (PPR asumsi) |
| Satuan posisi garis | 0,041 mm | Akurasi ≤ 2 mm | Memenuhi |
| Waktu baca 12 sensor | ±0,36 ms | Siklus kendali 1 ms | Memenuhi |
| Arus LED sensor | 17,3 mA | Maks. 50 mA | Memenuhi |
| Daya total | 2,53–4,67 W | – | – |
| Lama pakai berjalan terus | ±4,3–7,9 jam (3.000 mAh) | ±3 jam (Project Charter) | Memenuhi |

Perhitungan di atas merupakan pendekatan statis dan kuasi-statis: massa komponen belum ditimbang, PPR encoder belum dikonfirmasi penjual, koefisien hambatan gulir diperkirakan, arus beban dihitung dari datasheet dan belum diukur, serta gesekan gearbox, slip ban, dan perubahan arah belum diperhitungkan. Diameter roda, jarak antar ban, PPR encoder, koreksi pembacaan ADC, dan batas percepatan akan diukur ulang di robot, lalu nilainya diperbarui pada konstanta firmware.

## L. Rumusan optimasi

Persoalan optimasi yang benar-benar mengikat pekerjaan kelompok muncul setelah OLED dan board interface dilepas: robot menjadi kurang stabil (Tabel 2.9), sedangkan massanya dibatasi aturan lomba. Rumusannya:

- Peubah keputusan: n, jumlah mur M8 di kantong pemberat hidung (bilangan bulat 0–8), masing-masing 5,2 g pada y = 91,75 mm dan z = 19,5 mm, sehingga massa pemberat mb = 5,2 · n gram.
- Fungsi tujuan: memaksimalkan batas percepatan sebelum hidung terangkat, amaks(n) = g · yG(n) / zG(n) (bagian C.5).
- Kendala: (1) massa total M = 314,5 + mb ≤ 350 g [2]; (2) amaks ≥ 0,8 m/s² (batas percepatan firmware); (3) torsi rancangan per roda ≤ torsi rated 0,20 kgf·cm (Tabel 2.7); (4) biaya ≤ sisa RAB Rp62.610.

```latex
\max_{n}\; a_{maks}(n) = \frac{g\, y_G(n)}{z_G(n)}, \qquad y_G(n) = \frac{-179{,}2 + 91{,}75\, m_b}{314{,}5 + m_b}\ \text{mm}, \qquad m_b = 5{,}2\, n\ \text{g}
```

Tabel 2.22 Hasil perhitungan rumusan optimasi pemberat

| n | mb (g) | M (g) | yG (mm) | amaks (m/s²) | Torsi per roda (kgf·cm) | Kendala 1 (≤ 350 g) | Kendala 2 (≥ 0,8 m/s²) |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 314,5 | −0,57 | −0,28 | 0,115 | Memenuhi | Tidak |
| 1 | 5,2 | 319,7 | 0,93 | 0,46 | 0,117 | Memenuhi | Tidak |
| 2 | 10,4 | 324,9 | 2,39 | 1,17 | 0,119 | Memenuhi | Memenuhi |
| 4 | 20,8 | 335,3 | 5,16 | 2,54 | 0,123 | Memenuhi | Memenuhi |
| 6 | 31,2 | 345,7 | 7,76 | 3,83 | 0,127 | Memenuhi (sisa 4,3 g) | Memenuhi |
| 7 | 36,4 | 350,9 | 9,01 | 4,44 | 0,129 | Tidak | Memenuhi |

amaks naik terus seiring n, sehingga optimum berada tepat di batas kendala massa: n = 6. Kendala massa adalah kendala yang aktif (mengikat), sedangkan kendala torsi tidak mengikat (0,127 < 0,20 kgf·cm). Karena massa komponen masih perkiraan dan belum ditimbang, kelompok memilih n = 4 (M = 335,3 g, cadangan 14,7 g atau ±4%), yang tetap memberi faktor keamanan 3,2 terhadap batas 0,8 m/s². Setelah robot ditimbang, nilai n dihitung ulang dengan nmaks = (350 − M tanpa pemberat) / 5,2, dibulatkan ke bawah.

Kendala biaya dan aturan cetak juga mengikat pemilihan komponen. Multiplexer dipilih dengan meminimalkan harga dengan kendala jarak kaki ≥ 1,27 mm (aturan cetak PCB): IC SSOP yang tersedia di toko lokal berjarak kaki 0,65 mm sehingga tidak lolos, modul jadi Rp35.000, dan IC SOIC-24 Rp20.000 terpilih. Kendala anggaran (semula Rp900.000) membuat 12 QRE1113GR dibeli tanpa cadangan.
