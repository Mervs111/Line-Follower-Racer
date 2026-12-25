# Logbook mingguan perseorangan: pekan 10

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 10 (02/11–08/11/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 960 dari 1020 (94%), capaian: Perombakan konsep v17, layout PCB utama trapesium rev B & board interface rev A; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 03/11: memutuskan motor tetap N20 500 RPM + encoder; merombak desain (konsep v17): PCB utama ringkas berbentuk trapesium, sasis skid plate cetak 3D, board interface terpisah; memperbaiki diagram blok kendali menjadi 2 jalur PWM; membuat skematik PCB utama rev B dan board interface rev A.
- 04/11: membuat layout PCB utama rev B dan PCB board interface rev A.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Opsi kecepatan: roda Ø25 + 500 RPM justru lebih lambat (0,65 m/s); N20 1000 RPM + roda Ø34 maksimum 1,78 m/s.
- PCB utama trapesium 62/87 × 58 mm (42,9 cm²); total dengan board interface 57,6 cm² (−40% dari v16).
- Layout PCB utama rev B dan board interface rev A: DRC 0 error, 0 unconnected.

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- N20 1000 RPM di toko tidak punya versi encoder, padahal belok dan jarak diukur encoder: tetap 500 RPM + encoder.
- Roda N20 Ø34 di toko hanya selebar 6,5–7 mm: dipilih velg cetak 3D + ban TPU Ø34 × 18 mm.

## Rencana pekan berikutnya

- Menata baterai dan tumpukan board interface.

## Bukti dokumentasi gambar

- Model konsep v17, diagram blok kendali, render PCB.
- Gambar di Google Doc: [konsep v17](gambar/2026-11-03-konsep-v17.png), diagram blok kendali, render PCB utama rev B dan board interface rev A.
