# Logbook Pengerjaan Tim (logbook utama)

Catatan harian yang berjalan. Format tabel: **Tanggal | Rincian Kegiatan | Dokumentasi**.
Laporan mingguan (lihat `README.md`) dirangkum dari entri-entri di sini.

| Tanggal | Rincian Kegiatan | Dokumentasi |
|---|---|---|
| 25/09/2026 | Bimbingan komunal dengan dosen pembimbing. Dosen menjelaskan alur pengerjaan PjBL secara keseluruhan beserta gate (tahapan pemeriksaan) yang harus dilewati sebelum lanjut ke tahap berikutnya. Setiap gate wajib diasistensikan kepada dosen pembimbing. | Screenshot rapat online |
| 01/10/2026 | Asistensi lembar telaah bersama dosen pembimbing. Masukan: sasaran "robot tidak keluar garis" kurang berhubungan dengan risiko sensor, karena keluar jalur bisa juga disebabkan program. Sasaran direvisi menjadi akurasi sensor ≤ 2 mm yang diuji terpisah dari kendali. | Foto lembar telaah (draf) |
| 02/10/2026 | Lembar telaah hasil revisi disetujui dan ditandatangani dosen pembimbing. | Scan lembar telaah bertanda tangan |
| 05/10/2026 | Arahan dosen pembimbing: robot line tracer mengikuti garis dengan path planning, anggaran maksimal Rp900.000, dan reverse engineering produk contoh (Ichibot). | [[foto/catatan]] |
| 08/10/2026 | Pemilihan mikrokontroler: ESP32-S3 diganti ESP32 biasa karena harga. Pembagian dua jalur PCB: versi modul untuk PjBL dan versi semi-terintegrasi sebagai pengembangan. | Catatan keputusan di repositori |
| 09/10/2026 | Asistensi dengan dosen: IMU MPU6050 dihapus; belok 90° di persimpangan memakai selisih encoder lalu dikunci ke garis oleh sensor. | [[foto/catatan]] |
| 11/10/2026 | Rancangan mekanik bentuk jangkar (v10/v11) dan layout PCB pertama. | Model 3D v11 |
| 13/10/2026 | PCB utama v2 (komponen lebih sedikit, silkscreen per blok untuk edukasi); rancangan sensor 16 ITR20001 + multiplexer. | Render PCB v2 |
| 15/10/2026 | Sensor diganti 12 TCRT5000 dengan LED IR selalu menyala; skematik sensor digambar sendiri. | Skematik |
| 16–18/10/2026 | Rancangan mekanik v13 meniru susunan Ichiduino Pro, ESP32 diletakkan di atas. | Model 3D v13 |
| 20/10/2026 | Sensor diganti 12 QRE1113GR dan PCB sensor gaya XLINE (v15); MCP23017 dihapus. | Model 3D v15 |
| 21/10/2026 | Multiplexer dipilih IC SOIC-24W sesuai aturan cetak PCB (jalur min. 0,3 mm). Diagram blok sistem dibuat. | Diagram blok |
| 22/10/2026 | PCB sensor rev B (bentuk jangkar) disetujui. PCB utama baru: outline "mobil F1", skematik, layout dan routing pertama. Model mekanik v16. RAB Rp902.000. | Render PCB, model v16 |
| 23/10/2026 | README proyek ditulis ulang untuk anggota kelompok: status tiap bagian dan daftar pekerjaan. | README repositori |
| 24/10/2026 | Rakitan 3D kedua PCB dengan mekanik v16 (viewer dengan alat ukur + STEP). | Viewer rakitan PCB |
| 25/10/2026 | Gambar arsitektur sistem diperbarui (sensor, driver, motor, buck, jalur Wi-Fi ke platform Blockly). | Gambar arsitektur sistem |
| 26/10/2026 | Persiapan pitching RAB: deck 16 slide + lampiran RAB, charter diperbarui. Path planning ditetapkan pre-defined map by index (usulan Bu Fira). Batas RAB naik menjadi Rp1.000.000. Multiplexer CD74HC4067M dibeli. Simulasi CoppeliaSim: rute contoh dan rute terpendek lulus. | Deck pitching, video dan screenshot simulasi |
| 27/10/2026 | Pitching RAB ke dosen. RAB diperbarui dari harga hasil validasi marketplace (Rp937.390). Perhitungan rancangan motor diperbarui. Masukan dosen: perhitungan ditambah, kecepatan robot dinilai terlalu lambat. | Deck pitching, dokumen perhitungan |
| 03/11/2026 | Motor tetap N20 500 RPM + encoder. Rombak desain: PCB utama ringkas berbentuk trapesium, sasis skid plate cetak 3D, board interface terpisah (konsep v17). Diagram blok kendali diperbaiki menjadi 2 jalur PWM. Skematik PCB utama rev B dan board interface rev A. | Model konsep v17, diagram blok kendali |
| 04/11/2026 | Layout PCB utama rev B dan PCB board interface rev A. | Render PCB |
| 14/11/2026 | Konsep v18: baterai 2S rebah di belakang motor diikat strap (susunan A dipilih). Board interface rev B dengan tombol simetris. | Model konsep v18 |
| 20–21/11/2026 | Ketiga PCB dirouting ulang untuk aturan cetak baru (jalur min. 0,5 mm, clearance 0,7 mm); Gerber dan PDF cetak dibuat. | Gerber dan PDF cetak |
| 22/11/2026 | File 3D badan robot siap cetak untuk Bambu Lab A1: sasis, dudukan motor, tutup klem, velg, skid. | Viewer cetak X1 |
| 23/11/2026 | Simulasi tampilan OLED, menu, dan 5 tombol di Wokwi. | Proyek Wokwi |
| 24/11/2026 | Cetak pertama velg dan ban: lubang as motor terlalu sesak, toleransi diperbesar. | [[foto hasil cetak]] |
| 25/11/2026 | Kantong kaki THT di sasis dijadikan satu kantong polos simetris. | Model cetak X1 |
| 28/11/2026 | Firmware M0–M7 ditulis (sensor, kalibrasi, PID, persimpangan, path planning, menu OLED) beserta extension Mind+ 29 blok; firmware disimulasikan di Wokwi. Semua lolos kompilasi. | Repositori firmware |
| 30/11/2026 | Belanja komponen offline: resistor THT, kapasitor 100 nF, tombol 6×6, saklar MSK-12D19, header. | [[foto/nota]] |
| 01/12/2026 | ESP32 terbaca di laptop; pratinjau tampilan menu OLED dibuat dari firmware asli. | Pratinjau OLED |
| 02/12/2026 | PCB sensor rev D: via dikurangi dari 72 menjadi 34. Konsep v19 memakai holder 2× 18650. | Render PCB sensor rev D |
| 03/12/2026 | Barang datang: QRE1113GR ×12, CD74HC4067M, motor N20, OLED, TB6612, MP1584, 2× 18650, modul charger. | [[foto barang]] |
| 04/12/2026 | Tes hardware pertama: ESP32 dan OLED di breadboard berhasil. Sasis cetak diperbarui untuk holder 18650, charger, BMS, dan kantong pemberat. PCB direvisi tanpa PTH (tempat cetak Surabaya). | [[foto uji]] |
| 05/12/2026 | PCB utama tanpa PTH selesai dan diaudit, lalu request cetak ke ELMECH PCB. Draf laporan akhir disusun. | Gerber, PDF cetak |
| 07/12/2026 | Resistor SMD 0805 dibeli (1k, 100k, 220 Ω, 12k). | [[foto/nota]] |
| 08/12/2026 | Laporan akhir diisi ke Google Doc kelompok. | Google Doc laporan |
| 11/12/2026 | Uji OLED dan tombol pertama lewat PCB utama (tombol BAWAH disolder ulang). Pengecekan modul daya: BMS ternyata 3S, diganti BMS 2S 8A; MP1584 dipasang. Dinding belakang sasis disesuaikan dengan modul asli. Bagian perhitungan laporan diperluas. | [[foto uji]] |
| 12/12/2026 | ESP32 tidak menyala dari baterai: kaki D1 dan Q1 disolder dari sisi atas. Trimpot MP1584 rusak saat disetel. Roda diganti ban silikon Ø36 dengan velg cetak baru. Wiring diagram diperbarui menjadi panduan rakit. | Wiring diagram, [[foto]] |
| 13/12/2026 | Pembacaan baterai salah karena R2 10k, firmware disesuaikan; kelima tombol lulus uji. Ban dipotong 19 mm, velg 19 mm. Wi-Fi + upload OTA masuk firmware; OLED dan board interface dilepas, robot dikontrol dari halaman web. | [[foto]] |
| 14/12/2026 | Uji motor (motor kiri terbalik, diperbaiki di firmware) dan bacaan sensor (S7–S12 tidak stabil). Bug kalibrasi diperbaiki, halaman kontrol dibuat berbentuk menu, alat rekam sensor ditambahkan. Simulator web + Blockly tahap 1 dan checklist data/uji dibuat. Rancangan PCB sensor THT rev A + dudukannya. | Simulator web, checklist uji |
| 15/12/2026 | Uji sentuh jari pada PCB sensor: bacaan tidak stabil bertambah; titik ukur +3V3 dan MUX_S3 disiapkan. Laporan akhir direvisi sesuai kondisi robot terbaru. | Gambar titik ukur, draf laporan |
