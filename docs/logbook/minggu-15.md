# Logbook mingguan perseorangan: pekan 15

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 15 (07/12–13/12/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 1020 dari 1020 (100%), capaian: Perakitan PCB sensor rev D & PCB utama tanpa PTH, uji daya/tombol, kontrol web Wi-Fi; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 07/12: membeli resistor SMD 0805 (1k, 100k, 220 Ω, 12k).
- Menyolder komponen ke PCB sensor hasil cetak ulang (rev D: resistor SMD, QRE1113GR, multiplexer).
- 08/12: mengisi laporan akhir ke Google Doc kelompok; malamnya mengambil PCB utama hasil cetak ulang (tanpa PTH) dari ELMECH PCB.
- 11/12: uji OLED dan tombol pertama lewat PCB utama hasil cetak ulang (tanpa PTH; tombol BAWAH disolder ulang); memeriksa modul daya: BMS ternyata 3S, diganti BMS 2S 8A; memasang MP1584; menyesuaikan dinding belakang sasis; memperluas bagian perhitungan laporan.
- 12/12: ESP32 tidak menyala dari baterai, kaki D1 dan Q1 disolder dari sisi atas; trimpot MP1584 rusak saat disetel; roda diganti ban silikon Ø36 dengan velg cetak baru; memperbarui wiring diagram menjadi panduan rakit.
- 13/12: menyesuaikan firmware karena pembacaan baterai salah; kelima tombol lulus uji; ban dipotong 19 mm dan velg dicetak 19 mm; menambah Wi-Fi + upload OTA; OLED dan board interface dilepas, robot dikontrol dari halaman web.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Charger USB-C tanpa baterai: keluaran ±9 V (bukan versi 3S).
- MP1584: keluaran 5,8 V lalu 1,7 V setelah disetel; trimpot terukur 18,22 kΩ di papan (kode 204 = 200 kΩ).
- Baterai terbaca 6,7 V padahal 8 V karena R2 pembagi terpasang 10 kΩ, bukan 12 kΩ.
- Ban silikon: lebar 33 mm, Ø dalam 25 mm; setelah dipotong lebar 19 mm, robot 117 mm, jarak tengah ban 98 mm.
- Firmware dengan Wi-Fi: flash 883 KB (67,4%), lolos tanpa warning.

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- BMS yang dibeli ternyata 3S: diganti BMS 2S 8A.
- Trimpot MP1584 rusak (berputar bebas): diganti dengan mp1584 fixed output 5V
- ESP32 tidak menyala dari baterai karena kaki tertutup badan tidak tersambung (PCB tanpa PTH): disolder dari sisi atas.
- Tombol ATAS terbaca ditekan terus: OLED dan board interface dilepas, kontrol dipindah ke halaman web lewat Wi-Fi.

## Rencana pekan berikutnya

- Menguji motor dan sensor, kalibrasi, lalu uji jalan di lintasan.

## Bukti dokumentasi gambar

- Foto pemasangan komponen PCB sensor
- Google Doc laporan, video uji OLED dan tombol, wiring diagram, video robot.
- Gambar di Google Doc: foto pemasangan resistor SMD, cuplikan 4 video (PCB sensor, uji OLED dan tombol, menu OLED, robot menyala dari baterai) beserta tautannya, [wiring diagram](gambar/2026-12-12-wiring.png), gambar urai robot.
