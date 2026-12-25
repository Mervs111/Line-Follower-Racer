# Logbook mingguan perseorangan: pekan 8

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 8 (19/10–25/10/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 1020 dari 1020 (100%), capaian: Penetapan 12 QRE1113GR & PCB jangkar rev B, arsitektur sistem, model v16, RAB; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 20/10: mengganti sensor menjadi 12 QRE1113GR dengan PCB sensor gaya XLINE (v15); MCP23017 dihapus.
- 21/10: memilih multiplexer IC SOIC-24W sesuai aturan cetak PCB; membuat diagram blok sistem.
- 22/10: PCB sensor rev B (bentuk jangkar) disetujui; membuat PCB utama baru (outline "mobil F1", skematik, layout, routing pertama); model mekanik v16; menyusun RAB.
- 23/10: menulis ulang README proyek untuk anggota kelompok (status tiap bagian dan daftar pekerjaan).
- 24/10: merakit model 3D kedua PCB dengan mekanik v16.
- 25/10: memperbarui gambar arsitektur sistem (sensor, driver, motor, buck, jalur Wi-Fi ke platform Blockly).

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Aturan cetak PCB: jalur minimal 0,3 mm.
- PCB sensor rev B: 12 QRE1113GR berjarak 8 mm di busur, lebar 95 mm, DRC 0.
- PCB utama 100 × 127 mm; routing pertama 0 unconnected, tersisa 11 error dari footprint Q1 dan SW1.
- Ukuran rakitan robot 165,0 × 115,6 × 62,1 mm.
- Kaki THT J1 PCB sensor menonjol 1,7 mm ke bawah: titik terendah 3,1 mm dari lantai, lebih rendah dari muka QRE 3,3 mm.
- RAB Rp902.000.

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- Multiplexer SSOP tidak lolos aturan cetak: dipilih kemasan SOIC-24W.
- Kaki J1 menonjol di bawah muka sensor: dicatat agar dipotong serata mungkin saat merakit.
- 11 error DRC dari footprint Q1 (TO-92 rapat) dan SW1: diusulkan ganti footprint.

## Rencana pekan berikutnya

- Pitching RAB ke dosen dan simulasi robot.

## Bukti dokumentasi gambar

- Diagram blok, render PCB, model v16, README repositori, viewer rakitan PCB, gambar arsitektur sistem.
- Gambar di Google Doc: diagram blok 21/10, PCB sensor rev B, model v16, [README 23/10](gambar/2026-10-23-readme.png), [rakitan PCB 24/10](gambar/2026-10-24-rakitan-pcb.png).
