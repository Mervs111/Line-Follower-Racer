# Logbook mingguan perseorangan: pekan 16

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan. `[[...]]` = data yang belum ada.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / |
| Pekan ke | 16 (14/12–20/12/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 960 dari 1020 (94%), capaian dan paraf diisi sendiri dan pembimbing.

## Apa yang saya kerjakan pekan ini

- 14/12: menguji motor (motor kiri terbalik, diperbaiki di firmware) dan bacaan sensor (S7–S12 tidak stabil); memperbaiki bug kalibrasi; membuat halaman kontrol berbentuk menu dan alat rekam sensor; membuat simulator web + Blockly tahap 1 dan checklist data/uji; merancang PCB sensor THT rev A beserta dudukannya.
- 15/12: uji sentuh jari pada PCB sensor (bacaan tidak stabil bertambah), menyiapkan titik ukur +3V3 dan MUX_S3; merevisi laporan akhir sesuai kondisi robot dan pedoman PjBL.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Bacaan mentah sensor di permukaan putih S1–S12: 621/42/5/47/629/50/64/50/45/2293/75/42; di garis hitam S1–S6: 3.233–4.094 (skala ADC 0–4.095). S10 lemah.
- Checklist: 27 data ukur dan 34 uji.
- Perhitungan ulang: massa ±315 g (±335 g dengan pemberat), batas percepatan 2,5 m/s² dengan pemberat, torsi 0,125 kgf·cm per roda.

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- Sensor S7–S12 membaca tidak stabil: dugaan jalur MUX_S3 atau via +3V3 tunggal; titik ukur disiapkan dan PCB sensor THT dirancang sebagai cadangan.
- Velg masih lepas dari as: lubang diberi rusuk penjepit.
- Motor kiri berputar terbalik: dibalik di firmware.

## Rencana pekan berikutnya

- Mengukur tegangan +3V3 dan MUX_S3 lalu memperbaiki sensor, kalibrasi, uji jalan tiga ulangan berturut-turut, dan mengisi hasil uji di laporan.

## Bukti dokumentasi gambar

- Simulator web, checklist uji, gambar titik ukur, draf laporan.
- Gambar di Google Doc: [simulator web](gambar/2026-12-14-simulator-web.png), [checklist uji](gambar/2026-12-14-checklist.png), PCB sensor THT rev A, titik ukur PCB sensor.
