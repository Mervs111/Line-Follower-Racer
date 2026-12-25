# Logbook mingguan perseorangan: pekan 6

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 6 (05/10–11/10/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 1020 dari 1020 (100%), capaian: Pemilihan ESP32, penghapusan IMU, konsep mekanik v10/v11, layout PCB awal; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 05/10: menerima arahan dosen pembimbing: robot line tracer dengan path planning, anggaran maksimal Rp900.000, dan reverse engineering produk contoh (Ichibot).
- 08/10: memilih mikrokontroler ESP32 biasa (bukan ESP32-S3) karena harga; membagi rancangan PCB menjadi versi modul untuk PjBL dan versi semi-terintegrasi sebagai pengembangan.
- 09/10: asistensi dengan dosen: IMU MPU6050 dihapus; belok 90° di persimpangan memakai selisih encoder lalu dikunci ke garis oleh sensor.
- 11/10: membuat rancangan mekanik bentuk jangkar (v10/v11) dan layout PCB pertama.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Batas anggaran proyek Rp900.000 (arahan dosen 05/10).
- Perbandingan harga mikrokontroler: ESP32 DevKit Rp65.900 dibandingkan ESP32-S3 di atas Rp130.000 (hemat > Rp64.000).

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- Harga ESP32-S3 membebani anggaran: diganti ESP32 biasa (konsekuensinya hanya ADC1 yang dipakai).
- Tanpa IMU, sudut belok harus diukur dari encoder: ditangani dengan belok berbasis selisih encoder yang dikunci kembali ke garis oleh sensor.

## Rencana pekan berikutnya

- Merancang PCB utama dan PCB sensor.

## Bukti dokumentasi gambar

- Catatan arahan dosen pembimbing (05/10 dan 09/10) dirangkum pada logbook utama.
- Catatan keputusan di repositori, model 3D v11.
- Gambar di Google Doc: [catatan keputusan 08/10](gambar/2026-10-08-catatan-keputusan.png), model 3D v11, layout PCB pertama.
