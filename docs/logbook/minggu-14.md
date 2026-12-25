# Logbook mingguan perseorangan: pekan 14

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 14 (30/11–06/12/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 1020 dari 1020 (100%), capaian: Belanja & penyolderan awal, uji ESP32/OLED, cetak ulang PCB utama tanpa PTH; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 30/11: belanja komponen offline (resistor THT, kapasitor 100 nF, tombol 6×6, saklar MSK-12D19, header).
- 01/12: menerima barang: QRE1113GR ×12, CD74HC4067M, motor N20, OLED, TB6612, MP1584, 2× 18650, modul charger; ESP32 terbaca di laptop; membuat pratinjau tampilan menu OLED dari firmware asli; malamnya di lab mulai memasang dan menyolder komponen PCB cetakan pertama (PCB sensor, board interface, PCB utama dengan socket ESP32 dan modul TB6612).
- 02/12: PCB sensor rev D untuk cetak ulang (jumlah via dikurangi); konsep v19 memakai holder 2× 18650; melanjutkan penyolderan komponen PCB.
- 04/12: tes hardware pertama (ESP32 dan OLED di breadboard berhasil); sasis diperbarui untuk holder 18650, charger, BMS, dan kantong pemberat; PCB direvisi tanpa PTH.
- 05/12: PCB utama tanpa PTH selesai dan diaudit, lalu mengirim request cetak ulang ke ELMECH PCB sebagai pengganti PCB utama ber-PTH; menyusun draf laporan akhir.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- PCB sensor rev D: via berkurang dari 72 menjadi 34, DRC 0.
- PCB utama tanpa PTH: DRC 0 error, ERC 0, 51 via.
- Robot 207,6 × 115 × 51,4 mm, ±318 g; beban tumpuan depan ±4,5% sehingga hidung terangkat di atas ±1,6 m/s²; dengan 4 mur M8 di kantong pemberat ±339 g, beban depan ±12%.
- Batas percepatan firmware 800 mm/s².
- Tangga tombol dari resistor yang ada: celah tegangan antar tombol minimal 0,40 V.

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- Resistor 8,2k/18k/39k tidak ada di toko: tangga tombol disusun dari kombinasi nilai yang ada.
- Tempat cetak di Surabaya tidak bisa PTH: PCB utama didesain ulang tanpa PTH (via kawat, kaki tertutup badan di B.Cu) dan dicetak ulang.
- Footprint saklar SW1 berjarak kaki 2,0 mm, padahal MSK-12D19 2,5 mm: footprint diganti.

## Rencana pekan berikutnya

- Merakit PCB sensor dan PCB utama hasil cetak ulang, lalu menguji modul daya.

## Bukti dokumentasi gambar

- Pratinjau OLED, render PCB sensor rev D, Gerber dan PDF cetak.
- Foto pemasangan komponen di lab, 01/12/2026 malam (7 foto, folder Drive "Bukti foto dan video").
- Gambar lain di Google Doc: [pratinjau OLED](gambar/2026-12-01-pratinjau-oled.png), PCB sensor rev D (2 sisi), [sasis holder 18650](gambar/2026-12-04-sasis-holder-18650.png), PCB utama tanpa PTH.
