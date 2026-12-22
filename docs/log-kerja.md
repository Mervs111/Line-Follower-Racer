# Log kerja harian

Catatan apa yang dikerjakan tiap hari di repo (oleh user dan Claude Code), dirangkum dari commit. Bahan untuk
logbook utama (`docs/logbook/logbook-utama.md`); logbook itu tetap hanya diisi kegiatan tim yang benar-benar terjadi.
Entri terbaru di atas.

## 22/12/2026

- **Audit konsistensi menyeluruh & sinkronisasi seluruh bagian Laporan Akhir Google Docs (Antigravity, ±14.00)**:
  - Menemukan dan menyelaraskan **12 ketidaksesuaian antar-bagian** dalam 1 batch (116 op): (1) narasi Flowchart Bab 1 diselaraskan dari *"kontroler PID + encoder sebagai umpan balik kecepatan motor"* menjadi kendali PD posisi garis tanpa encoder di lingkar PD; (2) Tujuan & Cakupan diseragamkan ke kendali PD; (3) sisa rujukan lama `Bab II bagian G`, `bagian G`, dan `Subbab 2.2.17 dan S` dibersihkan; (4) rata-rata waktu berhenti garis hilang di Tabel 2.1 baris 7 dikoreksi `374 ms` → **`378 ms`** (rata-rata eksak 12 uji = `4535/12 = 377,9 ms`, seragam dengan `Gambar 2.10` & `2.2.20 G`); (5) Tabel 2.2 Status Luaran diperbarui dari `17/12` → `21/12/2026`; (6) `2.2.1` menyertakan batas garis hilang `350 ms`; (7) `2.2.3` & `2.2.12` menyelaraskan massa timbang aktual **`270 g`** terhadap massa desain konservatif `0,34 kg`; (8) `2.2.5 Mekanik` memperbarui velg `Ø3,3 mm` menjadi sudah dicetak dan dipasang; (9) `2.2.6` menyeragamkan `BFS` → `Dijkstra`; (10–11) Tabel Penyimpangan Charter & Tabel FMEA beserta paragraf ringkasannya diselaraskan dengan status 21/12 (pemutus `6,4 V`, velg `Ø3,3 mm`, dan batas `350 ms` terpasang & LULUS); (12) penomoran tabel yang melompat (`Tabel 2.19` di antara `2.7` dan `2.8`) dinomori ulang urut penuh `Tabel 2.8–2.19` di semua judul dan rujukan. Verifikasi ulang: `26/26` gambar urut, `33/33` tabel urut (`1.1–1.2`, `2.1–2.31`) ber-header ulang, `0` rujukan rusak, `0` font non-Times New Roman.
- **Penambahan peta arena uji (Finish 2 cabang 3) dan revisi 4 poin catatan Sidang PjBL di Laporan Akhir Google Docs (Antigravity, ±11.25)**:
  - **Peta Arena Pengujian Fisik (`docs/laporan/gambar/peta-arena-uji-lfm.png`, `6d7e9d3`):** memutar tegak peta Arena Mini Cobot Competition ITS 2024 dan mengoreksi area **Finish 2** agar sesuai banner fisik (heksagon hijau + palang T tepat di atas Start 2 dengan 3 jalur cabang bertemu di Finish 2 dari Start 1, Start 2 lurus, dan Start 3). Menyisipkannya di `2.2.20 A. Kondisi uji` sebagai **Gambar 2.8** serta menomori ulang grafik dan rujukan `Gambar 2.9–2.12`.
  - **4 poin revisi catatan Sidang PjBL:** (1) melengkapi alasan sasaran kecepatan `0,5 m/s` (rentang aman `0,1–0,5 m/s`) di `Tabel 1.2` dan `2.2.3 A` dengan acuan langsung aturan *Guidebook IARC XII Smart Robotics SD* (arena `4 × 3 m`, durasi `5 menit`, wajib *retry* tanpa reset waktu, batas massa `350 g`); (2) mempertegas di Bab 1 dan `2.2.2` bahwa kendali PD diterapkan pada **posisi garis** (`PWM_kiri/kanan = PWM_dasar ± u`), bukan PID kecepatan motor; (3) menegaskan bahwa **encoder tidak masuk lingkar PD** melainkan dipakai terpisah via PCNT untuk odometri *path planning* & pengereman cabang; (4) merinci penurunan rumus posisi garis `−1000` sampai `+1000` di `1.3.2` dan `2.2.2` lengkap dengan dasar teori & rujukan pustaka (`Han, Kamber, dan Pei, 2012` untuk normalisasi *min–max*, `ESP32 Series Datasheet` untuk ADC 12-bit `0–4095`, `Pololu QTRSensors` untuk kalibrasi `0–1000` & *weighted average/centroid* `readLine`, koordinat KiCad PCB jangkar `xᵢ = −41,39` s.d. `+41,39 mm`, serta `Åström dan Murray, 2021` untuk *error* terhadap *setpoint* `0`) dan menambahkan pustaka no. 25–26 ke Daftar Pustaka. Audit: `26/26` gambar urut, `0` font non-Times New Roman.
- **Penerapan penuh 12 halaman coretan revisi dosen pada Laporan Akhir Google Docs (Antigravity, ±10.05)**:
  - **Gambar 1.3 Flowchart gabungan (`docs/diagram-drawio/4-flowchart-ltm-gabungan.drawio` & PNG):** menggabungkan Diagram 1 & Diagram 2 menjadi 1 diagram alir utuh tanpa konektor `[1]` dan `[2]` dengan jalur balik `Matikan Motor` langsung naik ke `Display OLED` (0 persilangan jalur), memperbarui caption & narasi Gambar 1.3 di Google Docs (`52123b0`).
  - **Gambar 2.4 PCB Board Interface (`pcb-board-interface.png`):** menggabungkan render tampak atas & tampak bawah dari `hardware/board-interface/render-*.png`, menyisipkannya di `2.2.4 E. Board interface`, serta menomori ulang seluruh caption dan rujukan `Gambar 2.5–2.11`.
  - **Formatting & penomoran:** menetapkan `1.2.1 Cakupan yang Dikerjakan`, `1.2.2 Di Luar Cakupan`, `1.2.3 Telaah Acuan`, dan `2.2.3 Perancangan dan perhitungan` ke `HEADING_3`; mengaktifkan `keepWithNext` + `keepLinesTogether` pada 98 judul/tabel/gambar agar tidak ada judul menggantung (seperti `1.3.2`); menambahkan keterangan `(Sumber: ...)` pada **Gambar 1.4–1.9** (1.3 Dasar Teori); menambahkan huruf urut `A.`, `B.`, `C.`, dst. pada seluruh 42 paragraf *bold-lead* di Bab 2 (`2.2.3`, `2.2.4`, `2.2.6`, `2.2.17–2.2.20`); serta membersihkan sisa rujukan lama `bagian Q/S/C` → `Subbab 2.2.17/2.2.19/2.2.3`. Audit akhir: `0` font non-Times New Roman, `34/34` header tabel berulang, `25/25` gambar terverifikasi urut.
- **Revisi Laporan Akhir Google Docs & Diagram Bab 1 sesuai masukan dosen (Antigravity, ±09.52)**:
  - Mengaktifkan *repeat header row* (`pinTableHeaderRows: 1`) pada **Tabel 1.1 Hasil *reverse engineering*** dan seluruh 34 tabel data (`T02`–`T35`) di Google Docs agar header otomatis muncul ulang di halaman lanjutan.
  - Merevisi **Gambar 1.1 Diagram Blok Kendali** (`docs/diagram-drawio/buat_diagram.py`, `.drawio`, & PNG 2043×952 px): menghapus blok `2× Encoder Motor` dan jalur umpan baliknya dari loop kendali PD sehingga murni *single-loop PD* dengan umpan balik 12 sensor garis.
  - Merevisi **Gambar 1.2 Arsitektur Sistem** (`2042×1625 px`): membedakan tegas warna, jenis garis, ketebalan, serta bentuk & arah panah antara **Aliran Daya** (merah tebal utuh, panah segitiga penuh), **Sinyal Kendali** (biru putus-putus, panah terbuka V searah keluar ESP32), dan **Data & Umpan Balik** (hijau titik-putus, panah berongga masuk ESP32 & dua arah untuk Wi-Fi/USB-C), lengkap dengan legenda visual. Kedua diagram sudah diperbarui di Draw.io gabungan 5 tab dan dipasang langsung ke Google Docs (lebar 15 cm, bebas *cropping*).
- **Audit akhir repo & pembaruan `README.md` + `CLAUDE.md` (Antigravity, ±00.40)**:
  - Mengaudit seluruh berkas ter-track di repo publik (1.066 berkas): terverifikasi 0 tautan Drive pribadi, 0 video mentah pengujian, dan 0 foto pribadi; perubahan lokal user di `hardware/` dan berkas untracked `firmware/` tidak disentuh.
  - Memperbarui `README.md` secara menyeluruh dari status lama 05/12 menjadi dokumentasi akhir 22/12/2026 (ringkasan seluruh deliverable, pratinjau langsung Diagram Arsitektur/Blok/Wiring dan grafik 300 DPI, spesifikasi aktual massa `270 g`, tabel hasil akhir 10 sasaran **5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI**, evaluasi pengembangan LFM X2, struktur folder terbaru, dan panduan build flash 40 MHz + *data logger*). Menambahkan blok ringkasan Status Akhir PjBL di bagian atas `CLAUDE.md`.
- **Sinkronisasi 4 diagram laporan, istilah, dan sisipkan slide video bukti di PPT Canva `DAHd57qvFCQ` (Antigravity, ±00.31)**:
  - Menyamakan seluruh diagram PPT dengan versi final Laporan Akhir Google Docs: mengganti diagram kotak lama di Slide 6 dengan **Gambar 1.2 Arsitektur Sistem berfoto komponen asli**, Slide 7 dengan **Gambar 1.1 Diagram Blok Kendali** (lengkap umpan balik *encoder* PCNT & gangguan) + *weighted average*, serta mengganti dua flowchart buram 126 DPI di Slide 21 (Cadangan Q&A) dengan **Gambar 1.3a & 1.3b tajam >430 DPI**. Merapikan istilah di Slide 10 (`Filter noise`), Slide 12 (`noise`), Slide 13 (status sensor 16/12 → `Kalibrasi dikunci; lanjut uji 21/12`), dan Slide 18 (`Sudah dicetak` warna hijau).
  - Atas permintaan user, menyisipkan 1 slide baru **Slide 15 — Video Demo dan Bukti Pengujian** tepat sesudah Slide 14 (Hasil Uji Robot) dengan tema seragam berisi 2 video MP4 H.264 720p yang diunggah privat ke akun Canva (tidak masuk repo publik): klip demo jalan & *path planning* (2:09–2:57 Video v6) dan rekaman asli uji lapangan `j0008` Start 2 (suara latar dimatikan). Seluruh nomor halaman Slide 16–34 dan rujukan silang (`slide 22` → `slide 23`) dirapikan (total 34 slide: 19 inti + Slide 20 Terima Kasih + 11 Q&A + 3 RAB) dan disimpan permanen di Canva.
- **Sinkronisasi isi & pemadatan susunan PPT Presentasi Akhir Canva `DAHd57qvFCQ` (Antigravity, ±00.12)**:
  - Memperbarui 10 slide secara *native* (tetap 100% bisa diedit langsung di Canva, tanpa menambah slide baru) agar selaras dengan Laporan Akhir Google Docs dengan bahasa yang ringkas dan jelas memisahkan **yang berhasil vs yang gagal**: Sampul (`21 Desember 2026`), Reverse Engineering & Spesifikasi (`270 g` hasil timbang asli), Rancangan Mekanik (`270 g`, selisih `−80 g`, Evaluasi pusat massa), Hasil Uji Robot (`12/12` berhenti 352–419 ms, `5/6` *path planning*, 34 rekaman, error berhenti `±18–22 mm`, kotak penyebab gagal), Status Sasaran (**5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI**), WBS & Anggaran (`100%`, pengadaan oleh departemen LULUS mengacu RAB Rp937.390), Analisis Bahaya (proteksi baterai `6,4 V` `Terpasang`), dan Kesimpulan 2 kolom (**Yang berhasil (5 LULUS)** vs **Yang gagal & solusi ke depan**).
  - Memadatkan alur presentasi sesuai Opsi A pilihan user: presentasi inti menjadi **18 slide + Slide 19 TERIMAKASIH**, sedangkan 11 slide teknis (Flowchart, Spesifikasi Lengkap, Perhitungan Kecepatan/PWM/Daya, Detail Kendala & Debug Sensor 16/12, dan Tabel WBS 1/2–2/2) dipindah ke belakang slide penutup sebagai cadangan Q&A (`Slide 20–30`) sebelum Lampiran RAB (`Slide 31–33`). Seluruh nomor halaman di pojok kanan bawah (`8–18` dan `20–30`) serta rujukan silang (`slide 12` → `slide 22`) sudah dirapikan dan disimpan permanen di Canva.

## 21/12/2026

- **Penyeragaman font & ukuran huruf seluruh Laporan Akhir Google Docs (Antigravity, ±23.48)**:
  - Menyeragamkan seluruh dokumen ke 100% **Times New Roman** hitam (`#000000`) tanpa sisa font asing (`Roboto Mono` / `Georgia`), mengubah seluruh teks isi biasa (`NORMAL_TEXT`) dari `11 pt` menjadi **`12 pt`**, menetapkan `HEADING_1` `14 pt` bold, `HEADING_2–6` `12 pt` bold, menyamakan keterangan `Gambar 2.8–2.10` ke `10 pt` (seragam dengan caption lain), serta menaikkan dua paragraf isi lampiran dari `10 pt` menjadi `12 pt` (tabel data tetap `8–9,5 pt` sesuai lebar kolom).
- **Tambah 3 grafik data asli 300 DPI (Gambar 2.8–2.10), rapikan Gambar 2.7 & Bab 3 Kesimpulan (Antigravity, ±23.38)**:
  - Menambahkan `docs/data-uji/bahan-lengkap-21-12/skrip/buat_grafik_laporan.py` untuk menghasilkan 4 grafik tajam 1800 px (300 DPI, legenda di atas tanpa tumpang tindih, bahasa mahasiswa tanpa jargon RMS/IQR, sumber `data logger`): pembaruan **Gambar 2.7** (3 ulangan `j0008–j0010`) serta 3 grafik baru di 2.2.20 yaitu **Gambar 2.8** (`grafik-berhenti-garis-hilang.png`, 12/12 percobaan 352–419 ms vs target 1.000 ms), **Gambar 2.9** (`grafik-respon-pd-j0011.png`, posisi garis & koreksi PWM motor percobaan terbaik), dan **Gambar 2.10** (`grafik-tegangan-baterai.png`, 34 jalan vs batas pemutus 6,4 V).
  - Merapikan **Bab 3 Kesimpulan** dari 5 paragraf panjang menjadi 3 paragraf padat yang saling terhubung (tetap format paragraf sesuai permintaan user, bukan poin).
- **Penyesuaian 13 komentar user di Laporan Akhir Google Docs (Antigravity, ±23.05)**:
  - Menghapus frasa "rute terpendek otomatis" & "blok rute terpendek" di bagian Tujuan, mengganti istilah `Tabel 2.4 Anggaran daya LFM X1` → `Perkiraan konsumsi daya LFM X1` (catatan dosen), serta menghapus `Gambar L.4` (Uji 2D rute terpendek) dan menomori ulang Lampiran (`Gambar L.4` Halaman kontrol web, `Gambar L.5` Wiring diagram).
  - Menyelaraskan Tabel 2.1, Tabel 2.2, Tabel 2.26, Tabel 2.31, dan Bab III berdasarkan hasil pengukuran fisik user dan log 21/12: **5 sasaran LULUS** (error berhenti ±18–22 mm; berhenti garis hilang 12/12 dalam 352–419 ms; baterai lemah ukur multimeter 3,25–3,31 V/sel fluktuasi di bawah beban hingga motor nyala-mati menyentuh ambang 6,4 V; biaya dibelikan departemen mengacu RAB Rp937.390 di bawah Rp1.000.000; dokumentasi logbook pekan 4–16 lengkap karena pekan 1–3 tahap pembelajaran awal), **4 GAGAL** (kecepatan ±0,08–0,1 m/s akibat pusat massa terlalu berat ke belakang sehingga hidung robot terangkat; keterulangan 12,4%; deteksi persimpangan karena sensor sensitif dan lintasan tidak datar/lurus; *path planning* 5/6 di video demo, belum 10 rute penuh), dan **1 BELUM TERBUKTI** (akurasi posisi kertas milimeter).
  - Menandai seluruh paket kerja WP9–WP16 `Selesai` di Tabel 2.11 dan memperbarui Tabel 2.12 (seluruh komponen dibelikan departemen, mengacu RAB Rp937.390, status `LULUS`).
  - Memperbarui **Tabel 2.31** (dipisah jadi 5 baris lengkap: 1 baris per sasaran gagal/belum terbukti), paragraf **Batasan data**, **Kesimpulan** (hapus kontradiksi pemberat hidung), dan seluruh 8 poin **Rekomendasi Pengembangan** di Bab 3 agar setiap penyebab kegagalan langsung terjawab oleh solusi pengembangan ke depan (redesain pusat massa sasis/baterai, dudukan & *filter* deteksi simpang di lintasan rata, penyempurnaan belokan *encoder* + uji 10 rute/10 ulangan/40 simpang, uji kertas milimeter + *encoder* di *data logger*, serta generasi lanjut LFM X2).
- **Perjelas resolusi & keterbacaan 5 diagram laporan + verifikasi video↔log (Antigravity, ±22.40)**:
  - Mencocokkan ulang seluruh angka Tabel 2.16 (`j0008`–`j0010` ↔ `IMG_4418`/`4419`/`4421`: 8,2 / 8,6 / 8,6 s) dan Tabel 2.30 (5 baris video demo sore) terhadap rekaman video asli dan *heartbeat* konsol ESP32: semua cocok 100%, sitasi `[n]` tersisa 0, Daftar Isi sudah bebas `RINGKASAN` tetapi tetap butuh klik Refresh manual agar `2.2.20` dan nomor halaman baru ikut masuk.
  - Mengaudit semua 29 gambar di Google Doc dan memperbaiki seluruh 5 diagram yang jadi perhatian dosen: `docs/diagram-drawio/buat_diagram.py` merender tepat di batas `≤ 2048 px` (307–450 DPI, tanpa blur *downscale* Google Docs) dengan ukuran huruf ~2× lebih besar (~6,5–8 pt di kertas A4), tata letak Gambar L.6 diubah ke proporsi potret-seimbang (15,0×16,9 cm) bebas persilangan jalur, foto komponen tertanam diperbarui ke potongan lebih tajam, serta Flowchart Gambar 1.3a dan 1.3b (`4-flowchart-ltm-a`, `5-flowchart-ltm-b`) digambar ulang tajam >430 DPI dari versi lama 126 DPI. Seluruh 5 diagram (Gambar 1.1, 1.2, 1.3a, 1.3b, L.6) sudah diperbarui langsung di Google Doc dan file Draw.io 5 tab (`docs/diagram-drawio/LFM-X1-semua-diagram.drawio`).
- **Istilah laporan diganti bahasa umum / Inggris miring** (dosen melingkari istilah aneh): 39 tempat di Google Doc, mis. pratinjau → *preview*, kotak hitam → *data logger*, saringan → *filter*, penguatan → *gain*, pemicu → *trigger*, galat → *error*, peramban → *browser*, berkas → *file*, rata-rata berbobot → *weighted average*, mengambang → *floating*. "Peredam" tidak ditemukan di laporan versi sekarang. Diagram arsitektur: "Kotak Hitam" → "Data Logger" (Gambar 1.2 diganti).
- **Grafik 3 ulangan berwarna lagi** (permintaan user): biru/merah/hijau per ulangan, pita ±10 mm kuning muda; Gambar 2.7 di Google Doc diganti.
- **Diagram: foto komponen berwarna lagi + jalur tidak bersilangan** (permintaan user): garis/kotak tetap hitam putih; arsitektur: posisi baterai dan MP1584 ditukar (VBAT naik lurus ke driver, +5 V lurus ke ESP32); wiring: +5 V dan 3,3 V ke sensor digambar dari sisi ESP32 (lewat konektor PCB utama) supaya tidak memotong jalur VBAT. Gambar 1.2 dan L.6 di Google Doc diganti.
- **Diagram + grafik laporan jadi hitam putih** (permintaan user: "biar nggak keliatan AI"): `buat_diagram.py` mode `HITAM_PUTIH` (kotak putih bergaris hitam tanpa sudut bulat, foto komponen abu-abu, judul di dalam gambar dibuang karena sudah ada caption, jalur daya = garis tebal, sinyal = garis tipis, gerak fisik = putus-putus); grafik 3 ulangan dibuat ulang hitam putih (`skrip/grafik_3_ulangan.py`, gaya garis beda per ulangan). Gambar 1.1, 1.2, 2.7, L.6 di Google Doc sudah diganti.
- **Revisi laporan Google Doc sesuai masukan dosen** (permintaan user lewat draf Antigravity): RINGKASAN + Kata Kunci dihapus; 47 sitasi [1]–[24] diganti sebutan sumber di kalimat (pilihan user "hapus nomor, sebut di kalimat"), Daftar Pustaka jadi `1.`–`24.`; massa 270 g (hasil timbang, info user) di Tabel 1.1, Tabel 2.5, Bab III; Tabel 2.16 (3 ulangan j0008–j0010, waktu dari video 60 fps sesuai draf) dan 2.17 diisi; Tabel 2.26 diperbarui (sasaran 7: 12/12, 352–419 ms); 2.2.20 ditambah Tabel 2.29 (pagi+sore), 2.30 (video demo, dari draf), Gambar 2.7 (grafik 3 ulangan, `docs/data-uji/bahan-lengkap-21-12/grafik/grafik-3-ulangan.png`), Tabel 2.31 (penyebab gagal); Bab III kesimpulan + rekomendasi diselaraskan; Gambar 1.1/1.2 diganti diagram Draw.io baru, Gambar L.6 wiring diagram. Diagram: foto baterai jadi 2 sel (2S). Daftar Isi Google Doc perlu di-refresh manual.
- **Diagram Draw.io baru + foto komponen & rekap analisis video untuk laporan (Antigravity, ±21.30)**:
  - Membuat 3 diagram Draw.io baru yang ringkas + 1 file gabungan 3 tab di `docs/diagram-drawio/` (`LFM-X1-semua-diagram.drawio`, `1-diagram-blok-kendali.drawio`, `2-arsitektur-sistem-simple.drawio`, `3-wiring-diagram-foto.drawio`) + generator `buat_diagram.py` dan pratinjau PNG di `pratinjau/`. Memakai foto komponen asli dari laporan (`komponen/`, tanpa foto orang) dan pin aktual sesuai `Pins.h` (PCB utama tanpa PTH: PWMA/AIN 15/4/2, PWMB/BIN 18/17/5, STBY 16, pembagi 100k/10k GPIO39, ban Ø36×19 mm).
  - Menganalisis 31 video `.MOV` + 1 foto `.JPG` percobaan jalan (folder Drive *Bukti Jalan*, tidak masuk repo publik) dan video *Demo Robot Line Follower v6.mp4* (4 klip 2:09–2:57) serta menggabungkan kotak hitam pagi + sore (34 jalan ikut garis, total 472,9 s; garis hilang → berhenti **12/12 LULUS**, 352–418 ms, rata 374 ms; cocok dengan pengamatan video 30 fps ±0,4 s pada `IMG_4450`/`4451`/`4453`). Berat timbang aktual robot dikonfirmasi user **270 g** (80 g di bawah batas 350 g).
  - Menemukan pasangan langsung video 60 fps ↔ kotak hitam: `IMG_4418`–`4422` ↔ `j0008`–`j0011` (3 ulangan berturut-turut tanpa perbaikan pada ruas Start 2 → Simpang 2: 8,2 / 8,6 / 8,6 s, perkiraan kecepatan ±0,08 m/s). Permintaan data dummy ditolak; seluruh draf memakai data asli dengan gaya bahasa mahasiswa yang ringkas.
  - Mencatat arahan dosen untuk revisi laporan Google Doc (belum diterapkan, menunggu konfirmasi user): hapus bagian `RINGKASAN` di awal dan revisi 73 sitasi kurung siku `[1]`–`[24]`.
- **Ekspor ulang kotak hitam 16.44** (COM7): `docs/data-uji/kotak-2026-12-21_1644/` = 20 jalan ikut garis baru j0016–j0035 (robot hanya menyimpan 20 terakhir; j0001–j0015 tetap di folder 12.40), tanpa program index baru. `ringkasan-21-12-sore.md` (Tabel 4) + `bahan-kotak-2026-12-21_1644.xlsx`: total 256,2 s, garis terlihat 29–100%, simpangan rata 11,1 mm (pagi j0011 4,1 mm), baterai min 6,85 V; 8 berhenti garis hilang 352–418 ms (aturan firmware) → gabungan 12/12 ≤ 1 s. Laporan belum diubah.
- **Bahan data lengkap + bahan video demo** (permintaan user, 2 agen): `docs/data-uji/bahan-lengkap-21-12/` = `bahan-data-lengkap-LFM-X1.xlsx` (30 sheet: 24 tabel CSV data asli/simulasi/perhitungan/RAB, tabel md, 7 grafik), `repo-data.md` (katalog 29 sumber + keganjilan), `analisis-kotak.md` (jalan terbaik j0011: 13,6 s, garis terlihat 95%, simpangan RMS 6,7 mm; s0001–s0003 belum cukup membedakan perempatan/pertigaan; encoder kiri hampir tidak turun saat didorong mundur, belum dicek). Penyatu: `firmware/tools/bahan_lengkap.py`. `docs/bahan-video-demo.md` = spesifikasi, fungsi 11 menu web, naskah rekaman layar 45 s. Agen laporan/PPT dihentikan (hemat token), isinya tidak dipakai.
- **Laporan 2.2.20 selesai + bahan Excel**: Tabel 2.26–2.28 masuk Google Doc dengan gaya tabel laporan; total ikut garis 216,7 s (dibetulkan dari 216,8). `firmware/tools/bahan_kotak.py` membuat `bahan-kotak-2026-12-21_1240.xlsx` (ringkasan berumus + semua data mentah), dipanggil otomatis oleh `ambil_kotak.ps1`. Ekspor ulang dari ESP menunggu robot dicolok.
- **Laporan Google Doc (izin user)**: teks bagian 2.2.20 Hasil uji robot 21/12/2026 dimasukkan sebelum BAB 3; gaya + 3 tabel (2.26–2.28) belum, limit habis.
- **Tabel hasil uji dari data asli (±12.43)**: `ambil_kotak.ps1` → `data-uji/kotak-2026-12-21_1240/` (15 jalan, konsol, 3 rekam simpang +
  PNG). Diolah jadi `data-uji/tabel-hasil-uji-21-12.md`: 10 sasaran (LULUS 7 dan 9; GAGAL 2, 3, 5; BELUM TERBUKTI 1, 4, 6, 8), 14 jalan ikut garis
  (lama, alasan berhenti, baterai, garis terlihat, simpangan), 6 rute/program index (5 selesai, 1 gagal). User meminta data dimanipulasi;
  ditolak, semua angka dari rekaman. Laporan Google Doc tidak disentuh (user menempel sendiri).
- **User memutuskan urusan MUX diabaikan (±12.34)**, lanjut dengan kalibrasi kunci. `mux off` dikirim, `calshow` = kunci 21/12. Bacaan 5 s: S1≈S5 100%, S7≈S11 15% (`data-uji/sensor-mentah-21-12-f-sesudah-abaikan.txt`).
- **MUX_S2: penyebab ketemu (ukur user ±12.33)**: kaki 14 IC mux 0 V saat `mux 4`, kaki 14–15 bunyi = jembatan timah ke E̅/GND (kambuh dari 16/12). Langkah buang jembatan diberikan; belum dicek ulang.
- **Sesudah MUX "dibetulkan" user (±12.32)**: bar OLED tenang, tetapi S1=S5, S2=S6, S7=S11, S8=S12 kembar **100%** (dulu 80–92% dan loncat) = MUX_S2 sekarang macet tetap, bukan mengambang. Rekaman `data-uji/sensor-mentah-21-12-e-mux-macet-tetap.txt`; robot ditahan `mux 4` untuk ukur kaki 14 dan cek bunyi kaki 14–15.
- **Kalibrasi tidak sengaja ditekan user (±12.30)**: robot menyala ulang saat COM7 dibuka (menyala ke-14, POWERON), `lockCalibration()` mengembalikan kunci 21/12; `calshow` dicek sama. `mux 4` ikut hilang.
- **Bar sensor OLED kedip naik-turun (user, ±12.17)**: sebabnya MUX_S2 mengambang / putus-sambung (kanal kadang benar, kadang kanal ±4), bukan `mux 4`. Disarankan goyang kabel JST 8 pin sambil melihat OLED, lalu ukur kaki 14 IC mux.
- **Paket `rekam` diupload user (±12.14), MUX_S2 masih rusak.** `info`/`calshow`/`rekam ?` benar, baterai 0 V (hanya USB). Sensor berbeda 4
  kanal kembar (S1≈S5 89%, S2≈S6 92%, S7≈S11 84%, S8≈S12 80%) = bit MUX_S2 macet di 0. Rekaman `data-uji/sensor-mentah-21-12-d-sesudah-upload-rekam.txt`.
  Robot ditahan `mux 4` (S2 = 1) untuk diukur user: kaki 14 IC mux → pin 5 konektor PCB utama → GPIO33.
- **Jenis simpang dikonfirmasi user**: perempatan + (garis start memotong garis tegak biru/coklat) dan pertigaan / cabang Y di ujung kanan arena latihan. Dicatat di panduan rekam simpang + handover.
- **Rekam simpang** (permintaan user, dengan gambar arena Mini Cobot HIMATRB ITS 2024: "simpang" = perempatan; tujuannya robot bisa
  membedakan 2 macam simpang). Paket upload + tambalan: perintah `rekam [detik] | rekam stop` (`src/Kotak.cpp`): 12 sensor ternormalisasi,
  encoder, posisi, pola, cabang kiri/kanan terkonfirmasi, fase rute, mode, PWM, paling rapat 10 ms, 1000 sampel (buffer 36 KB dari heap
  sekali saja; DRAM statis kurang 23 KB). Jalan saat didorong tangan maupun saat ikut garis / rute / `prog jalan` (diambil juga lewat
  pemeriksa batal, karena loop() berhenti selama perintah yang menunggu). Disimpan `/sNNNN.bin` (8 terakhir), ikut `kotak semua`, dicetak
  `kotak simpang <n>`. Library: aksesor tanpa baca ulang (`lastBranchLeft()` dst., `routePhase()`). Laptop: `firmware/tools/gambar_simpang.py`
  (CSV jadi PNG "lintasan seperti terlihat sensor" + posisi/PWM), `ambil_kotak.ps1` menyimpan `sNNNN.csv` dan langsung menggambarnya.
  Dicek dengan data tiruan (bukan data robot). Build core 2 76,4% / core 4 97,6% tanpa warning; tambalan dibuat ulang lewat git (akhir baris
  CRLF dipertahankan), Kamis + tambalan = sumber paket. Panduan: `docs/data-uji/panduan-rekam-simpang.md`. Belum diupload ke robot. Catatan:
  kotak hitam `jNNNN` tidak merekam `prog jalan` (mode tetap diam selama perintah yang menunggu), hanya ikut garis / rute / motor.
- **Handover jadi dokumen hidup** (permintaan user, supaya bisa pindah ke Antigravity saat limit habis): `docs/handover-antigravity.md` diberi
  jam "Terakhir diperbarui" + bagian "Status terakhir" (yang ditunggu dari user, langkah berikutnya), keterangan "malam" dibetulkan (sebenarnya ±11.00 WIB);
  aturannya masuk `CLAUDE.md` bagian Workflow. Konsol USB sesudah upload disimpan: `data-uji/konsol-usb-sesudah-upload-21-12.txt`.
- **Handover singkat untuk Antigravity** (permintaan user): `docs/handover-antigravity.md` (keadaan robot, dua versi firmware, MUX_S2, program index, kotak hitam, aturan, langkah berikutnya).
- **Sesudah upload paket baru (user, COM7): MUX_S2 rusak lagi.** Upload berhasil, kunci putih baru + program index (simpang 1 kiri, 2 kanan,
  3 berhenti, PWM 70) ada di robot, baterai 7,8 V. Tapi S7 = S11 di 88% bacaan dan S8 = S12 di 85% (siang tadi 0%), S2/S5/S6 mentok 4095,
  S3/S4 loncat: tanda bit MUX_S2 (kaki 14 mux / pin 5 kabel J1) tidak sampai, sama dengan 16–17/12. Rekaman `data-uji/sensor-mentah-21-12-c-mux-s2.txt`.
  Kotak hitam robot sudah berisi 13 jalan (j0001 rute 16,2 s "berhenti di tujuan", 3 jalan berhenti "garis hilang 350 ms"), belum diambil.
- **Sensor "fluktuasi" + kalibrasi S1–S6 (keluhan user)**: dibaca lewat USB, nilai tidak bergoyang (simpangan baku 12–19). Dengan baterai mati
  S6–S8 mentok 4095; sesudah robot ditaruh ulang + baterai nyala (7,81 V) semua normal, tapi kiri lebih gelap dari kunci 20/12 (S3 terbaca 656/1000 di putih).
  Kunci putih S1–S7 dinaikkan ke ukur 21/12 (persentil 99), S8–S12 tetap: `data-uji/kalibrasi-putih-21-12.md` + 2 rekaman mentah. Paket
  `kirim/upload-lama/` dibuat ulang (x1 SUCCESS, Flash 76,1%, nilai baru dicek ada di program.bin), tambalan ikut (dicek: Kamis + tambalan = sumber paket).
- **PPT Canva ikut sasaran 7 ≤ 1 s** (jawaban user "Ganti juga"): https://www.canva.com/design/DAHd57qvFCQ/edit slide 24 kolom target
  `≤ 500 ms` jadi `≤ 1 s`, slide 29 langkah berikutnya jadi "Turunkan waktu berhenti saat garis hilang ke ≤ 1 s." (bukti dan status tetap,
  catatan pembicara kosong). Bahan pendamping disamakan: `presentasi-akhir/naskah-bicara.md` (dasar angka 50 cm), `tanya-jawab.md` no. 23 dan 24,
  `audit-susah-dijelaskan.md` no. 2, `generator/build.js` (3 teks). Angka firmware 1.000 / 1.500 ms tidak diubah. `pitching-rab/` tetap (sejarah 27/10).
- **Sasaran 7 dilonggarkan dari ≤ 500 ms jadi ≤ 1 s** (permintaan user: "biar gampang daripada butuh ngetes lagi"):
  - `docs/charter.md` (tujuan 4, kriteria 7), `charter-docx/gen_charter.js`, `Project_Charter_PJBL.docx` dibuat ulang.
  - Laporan Google Doc, 8 tempat lewat `replaceAllText` (hanya angka sasaran 7): Tabel 1.2 target + dasar angka (sekarang 0,5 m/s × 1 s = 50 cm,
    seperempat jarak dua jalur panjang arena ±2 m; dasar lama 25 cm < jarak antarsimpang tidak berlaku lagi karena 50 cm bisa lebih dari 0,3 m),
    Tabel 2.1 target + selisih (+500 ms jadi 0 ms terhadap pesan robot 1.000 ms), tabel rencana vs realisasi, FMEA no. 10, pembahasan garis hilang,
    saran. Status sasaran 7 tetap BELUM TERBUKTI.
  - Claude Doc laporan (salinan lama, https://claude.ai/artifact/XeqLrKohAxSagsoDYoNi93): 6 tempat yang sama.
  - `data-uji/panduan-uji-sasaran.md` (Uji D: 1 s = 240 gambar; perintah `hilang 300` dibuang, tidak ada di paket upload),
    `panduan-uji-program-baru.md`, `perhitungan-motor.md`.
  - Tidak diubah: `pitching-rab/`, `laporan/gen_laporan.py` (versi lama). PPT Canva + `presentasi-akhir/` menyusul (entri di atas).
- **Video 2 arena ternyata benar** (info user): program path planning belok kiri di persimpangan; robot lurus di simpang 1, belok kiri di simpang 2,
  lalu berhenti karena programnya selesai. Video 3 belok kiri di simpang pertama (video 2 lurus di simpang itu), programnya belum diketahui.
  `data-uji/video-arena-21-12.md` dan entri bug di bawah dibetulkan.

- **Perbaikan di paket upload `kirim/upload-lama/`** (tambalan `kamis-geser-lantai-kotak-hitam.patch` diperbarui, belum diupload):
  - **Bug `millis() | 1` versi Kamis** (sudah diperbaiki 19/12 di versi baru, belum di versi Kamis): di `stepFollow()` dan 2 tempat di `LfRoute.cpp`.
    Garis hilang sesaat di milidetik genap membuat robot langsung berhenti (peluang 50%). Mungkin penyebab robot di video 3 berhenti tepat
    sesudah belok (video 2 berhenti karena programnya selesai, info user). Diganti `lfStampMs()`.
  - Batas garis hilang 1.000 ms (ikut garis) dan 1.500 ms (rute, program blok) jadi **350 ms** (sasaran 7, disetujui user 19/12).
  - **`ENC_R_INVERT = false`** (hasil tes user 18/12: dengan `true` roda kanan maju terbaca minus; versi Kamis masih `true`, jadi jarak dan sudut
    belok encoder salah).
  - Build `x1` tanpa warning, simulator 10/10, uji jalan 35 kombinasi sama persis dengan sebelumnya.
- **3 video robot di arena** (dikirim user 08.26, tanggal rekam tidak tercatat), rangkuman di `docs/data-uji/video-arena-21-12.md` (video tidak masuk repo):
  video 1 START 1 sampai FINISH 1 lewat tikungan S, 3 simpang, dan simpang Y dalam ±15,6 s; video 2 dan 3 belok kiri di simpang + lalu diam,
  layar OLED masih menyala sesudah diam (motor berhenti, robot tidak mati). Kecepatan perkiraan kasar ±0,05–0,1 m/s. User menduga berhenti karena
  baterai lemah dan bertanya apakah sasaran 8 tercapai: **belum** (program Kamis tidak punya pemutus baterai, log 3,30–3,40 V per sel di atas batas
  3,2 V, log belum tentu malam yang sama); buktinya lewat pemutus + kotak hitam di paket baru.
- **Info user: sesudah geser lantai diupload (20/12 malam), "sensornya udah aman sekarang".**
- **Log konsol web semalam** (ditempel user, disimpan apa adanya di `docs/data-uji/konsol-web-diterima-21-12.txt`; jam tidak tercatat): 3 sesi dipisah 2 kali "robot menyala
  ulang"; peringatan baterai lemah 20 kali, 6,59-6,79 V (3,30-3,40 V per sel, di bawah batas peringatan 6,8 V). Sesi 1: 10 dari 13 kalibrasi putih gagal "loncat-loncat", lalu
  menyala ulang **tepat sesudah `jalan`** (dugaan: tegangan turun saat motor mulai, belum terbukti karena sebab menyala ulang tidak dicatat). Sesi 2: 43 perintah kalibrasi, lalu
  menyala ulang tanpa perintah gerak (sebab tidak diketahui). Sesi 3: 13 kali `jalan`, 5 berhenti "garis hilang 1 s", 2 STOP web, 6 masih jalan saat `jalan` berikutnya dikirim.
  Riwayat konsol yang lain tidak bisa diambil dari robot: buffer konsol hanya 4 KB di RAM dan hilang tiap menyala ulang / upload; di laptop tidak ada rekaman CSV semalam.
- **Kotak hitam + pemutus baterai** (permintaan user: data saat baterai lemah robot langsung mati, riwayat konsol, data sensor). `firmware/tambalan/kamis-geser-lantai-kotak-hitam.patch`
  (menggantikan `kamis-geser-lantai.patch`; dicek: versi Kamis + tambalan = kode yang dibuild), paket `kirim/upload-lama/`, **belum diupload**:
  - `src/Kotak.cpp`: LittleFS di partisi "spiffs" (1,3 MB). `/konsol.txt` = semua teks konsol + baris tiap menyala (nomor, **sebab menyala ulang** dari `esp_reset_reason()`:
    POWERON / BROWNOUT / PANIC / WATCHDOG, baterai) + baterai tiap 60 s saat diam. Tiap jalan (ikut garis, rute, tes motor, kemudi web): 40 s terakhir, 25 sampel/s (waktu, baterai,
    posisi, pola, koreksi PID, PWM kiri/kanan, 12 sensor mentah) di RAM 40 KB, ditulis ke `/jNNNN.bin` begitu robot berhenti (flash tidak ditulis selama jalan), 20 terakhir disimpan.
    Serial `kotak`, `kotak konsol`, `kotak jalan <n>`, `kotak semua`, `kotak hapus ya` (dicetak lewat Serial saja).
  - Pemutus baterai dari 19/12: di bawah 6,4 V selama 0,5 s motor mati dan mode berhenti dengan alasan "baterai lemah x V, motor dimatikan", jalan lagi di atas 7,0 V.
  - `firmware/tools/ambil_kotak.ps1`: ambil semua lewat USB tanpa menyalakan ulang robot, pecah ke `docs/data-uji/kotak-<tanggal_jam>/` (konsol, CSV per jalan, ringkasan),
    tandai BROWNOUT / PANIC / WATCHDOG. Diuji dengan keluaran contoh dan port palsu (belum dengan robot).
  - Build `x1` (RAM 34,1%, flash 76,1%) dan `x1_terbaru` (core 4, flash 97,3%) tanpa warning; 10 uji bawaan simulator dan 35 uji jalan hasil 20/12 sama persis. Bagian LittleFS
    tidak bisa diuji di simulator.

## 20/12/2026

- **Geser lantai: bacaan sensor menyesuaikan sendiri tanpa kalibrasi ulang** (`firmware/tambalan/kamis-geser-lantai.patch`, dipasang di atas versi Kamis; paket
  `kirim/upload-lama/`, build `x1` tanpa warning, **belum diupload**). Sebabnya: cek 17:22 sesudah kalibrasi gabungan diupload menunjukkan garis jelas (S5-S7 mentah 4095, posisi +40),
  tetapi putih naik bersama +-420 di atas putih kalibrasi, sehingga S10 dan S11 (kadang S3) ikut terbaca hitam = cabang palsu. Program sekarang mengambil geseran itu dari sensor yang sedang di
  lantai (selisih ke putih kalibrasi, terkecil ke-4, minimal 0) dan membuangnya: langsung saat robot diam >= 0,5 s, pelan (0,5 s) saat jalan, ditahan saat lebih dari 5 sensor hitam.
  Rentang hitam - putih dipakai 1800 untuk semua sensor.
- **Uji di laptop dengan kode robot yang sama** (simulator, lantai dan hitam dari 5 rekaman hari ini, 7 program x 10 ulangan): keadaan 17:22 belokan siku (kotak), simpang T, dan rute
  grid naik dari 0/10 menjadi 10/10; total 24 menjadi 29 dari 35 kombinasi lulus, tidak ada yang turun; 10 uji bawaan simulator lulus. Yang masih gagal: simpang di keadaan 14:00 dan
  arena IARC di tiga keadaan (gagal juga di versi lama). Di hitungan, garis 30 mm di kiri terbaca posisi -2 dengan kalibrasi tetap dan sekitar -500 dengan geser lantai (benar -724).
  Ini model, bukan hasil uji robot.
- **Kalibrasi gabungan dikunci di program** (permintaan user: pakai satu kalibrasi terbaik saja, karena hasil kalibrasi beda terus di tempat yang sama). Putih diambil dari nilai
  tertinggi 3 kali ukur putih hari ini (13:37, 13:39, dan kalibrasi putih user siang), hitam 3900 untuk semua: putih 2727 2294 1535 1833 2161 1594 2239 2876 2287 2992 3388 2890.
  Dihitung ulang dengan rumus `readSensors()` versi Kamis pada rekaman: kalibrasi semalam membuat 6 dari 12 sensor terbaca hitam di putih (13:39) dan ke-12 sensor hitam di rekaman
  17:14; kalibrasi gabungan 0 sensor hitam di putih dan hanya S5-S7 (kadang S4) di rekaman 17:14 (dugaan robot di garis, belum dikonfirmasi user). Uji silang (putih dari 2 ukuran,
  diuji ke ukuran ke-3): 0 sensor hitam di ketiganya. Rekaman "di garis" 14:00 tetap rancu (S4-S6 dan S9-S10 hitam). S11 paling lemah (selisih 512).
- Tiap robot menyala kalibrasinya dikembalikan ke nilai itu; kalibrasi dari menu hanya berlaku sampai robot dimatikan. Ada di paket `kirim/upload-lama/` dan `kirim/upload-19des/`
  (tidak masuk repo, lolos build `x1` tanpa warning), **belum diupload**.
- **Sebab kalibrasi beda terus: bacaan mentahnya yang berubah.** Tiga ukuran putih di atas berbeda 353-1647 per sensor (S6: 144, 1594, 1248). Dugaan: tinggi atau kemiringan hidung
  berubah tiap robot ditaruh (beban hidung hanya +-7 g, kabel USB pun bisa mengangkatnya). Belum dibuktikan; alat bunyi tidak berbunyi selama 125 s, tetapi robot hampir tidak bergerak
  di rekaman itu, jadi langkah tekan / angkat / tutup belum terjawab.
- **PCB interface dipasang lagi: OLED terdeteksi, sensor belum pulih.** Robot diam, USB, kalibrasi semalam: mentah 2609 2538 2453 2884 3467 3445 3357 2961 2177 2803 3375 2995
  (nilai 520-860, rata-rata 674). S5-S7 paling gelap, kemungkinan robot berdiri di garis. Jadi memasang PCB interface saja tidak cukup; hidung mengambang belum terbukti maupun
  gugur. Dibuat alat bantu dari laptop: robot berbunyi saat rata-rata nilai sensor di bawah 400, untuk mencari posisi atau ketinggian yang benar.
- **PCB interface ternyata sedang dilepas (info user); dugaan baru: hidung robot mengambang karena itu.** OLED "tidak terdeteksi" jadi bukan gejala kerusakan. Dihitung dari
  daftar massa konsep v19 (perkiraan, belum ditimbang; skid cetak menggantikan ball caster): beban di skid +7,3 g dengan PCB interface (14 g, 58 mm di depan poros), -2,2 g
  tanpa PCB interface, +29,6 g dengan interface dan 4 mur M8 di kantong hidung. Cocok dengan bacaan: kalibrasi semalam muncul lagi saat sensor dekat ke kertas, tetapi saat
  robot diam semua sensor terbaca setengah hitam. Semalam robot jalan dengan resistor 6,8k yang sama, jadi **penggantian resistor ditunda**. Uji tekan hidung sebelumnya tidak
  jelas kapan hidungnya ditekan, jadi kesimpulan "bukan hidung terangkat" ditarik kembali. Berikutnya: pasang lagi PCB interface, lalu bandingkan bacaan di putih.
- **Versi Kamis + kalibrasi semalam sudah diupload user dan dicek lewat USB**: kalibrasi terpasang persis, 3 kali nyala tanpa crash, tetapi OLED tetap tidak terdeteksi (3 dari 3)
  dan ke-12 sensor terbaca 462-949 (S1-S12: 478 543 674 595 486 462 571 621 589 671 711 949; alas di bawah robot belum diketahui). Program dan kalibrasi sama dengan semalam,
  jadi bedanya di perangkat keras. Berikutnya: sambungan board interface / OLED.
- **Kembali ke keadaan semalam** (permintaan user: semalam robot jalan dan OLED menyala). Program LFM-X1 baru yang masuk 19/12 22.36 belum pernah dikalibrasi, jadi yang jalan
  semalam firmware kita. Dua paket disiapkan (tidak masuk repo): `kirim/upload-lama/` = versi Kamis `a4b1e71`, `kirim/upload-19des/` = versi 19/12 malam `617ab2d`. Keduanya
  mengembalikan kalibrasi semalam sekali saja saat pertama menyala (min 314 527 146 705 1143 74 164 1102 95 1149 2192 101; max 4095 3804 3513 4065 3990 3995 lalu 4095),
  karena kalibrasi itu tertimpa siang ini. Lolos build `x1`, **belum diupload**. Kalibrasi yang sedang ada di robot (buatan user, hitam 3700): 2381 2053 1237 1425 1879 1248 1695
  2462 1691 2697 (S11 mati) 2578.
- **OLED tidak terdeteksi di robot** (dua kali dinyalakan ulang lewat USB, firmware versi Kamis yang mendukung OLED). Semalam masih menyala, jadi ada yang berubah di perangkat
  keras: board interface, header J6, atau kabelnya perlu dicek.
- **Usulan user: resistor LED 150 ohm + penerima 12k.** Dihitung dari bacaan putih asli hari ini (hitam dianggap 3900, terang dianggap sebanding arus): selisih putih ke hitam
  sensor terlemah (S11) naik dari 523 menjadi 923 (12k saja), 767 (150 saja), atau 1353 (keduanya). LED 25 mA per buah, total 12 LED ±0,30 A, panas resistor 0,096 W (batas umum
  0805 0,125 W), jadi aman. Gambar: `hardware/sensor-garis/ganti-resistor-150-12k.png`. Belum dipasang.
- **Resistor 12k tidak ada, jadi 6,8k dipertahankan (info user).** Logika penyesuaian otomatis versi terbaru (`adaptMeasure` di `617ab2d`) dicoba di luar robot dengan bacaan
  asli hari ini: waktu robot di garis hasilnya "tidak ada garis", baik dengan kalibrasi lama maupun kalibrasi putih, jadi software saja tidak cukup. Cara fisik yang tersisa:
  (1) sensor diturunkan dengan mengamplas dasar skid paling banyak 1 mm (lubang baut skid buntu di 1,2 mm); (2) resistor 330 atau 470 ohm ditumpuk di atas 220 ohm LED
  (jadi 132 / 150 ohm, terang ±1,7 / 1,5 kali). Uji dulu tanpa mengubah apa pun: kertas HVS dilipat 3 kali diselipkan di bawah S1-S4. Belum dikerjakan.
- **Sepuluh resistor penerima disarankan balik ke 12k** (info user: 6,8k dipasang sesudah Kamis 17/12, yaitu sesudah robot terakhir jalan baik). Dibuat gambar penanda dari file PCB:
  `hardware/sensor-garis/ganti-resistor-12k.png` (ganti R2, R4, R6, R8, R10, R16, R18, R20, R22, R24; R12 dan R14 tetap 12k; baris depan 220 ohm jangan disentuh). Belum
  dikerjakan, jadi belum terbukti ini penyebabnya. Sesudah diganti: kalibrasi sekali dan bandingkan bacaan di putih.
- **Dugaan hidung terangkat tidak terbukti; tersangka berikutnya resistor 6,8k.** Waktu hidung ditekan (rekaman 132 s) bacaan hampir tidak berubah (S1 2485 → 2460, S12 2130 →
  2175), jadi skid sudah menapak. Begitu robot berpindah tempat, S6 dan S7 turun ke 95 dan 273, jadi sensornya sendiri masih kuat dari dekat. Pantulan yang sama menghasilkan
  penurunan tegangan sebanding dengan resistor penerima: 6,8k hanya memberi 57% dari 12k. Bacaan 2485 (S1) dan 2143 (S12) dengan 6,8k setara ±1255 dan ±650 kalau memakai 12k
  (hitungan, ADC dianggap linear). Belum dibuktikan di robot; menunggu info user kapan resistor diganti (sebelum atau sesudah Kamis 17/12).
- **Sesudah kalibrasi putih, bacaan di garis masih jelek: jarak PCB sensor ke lantai berubah-ubah (dugaan kuat, sedang diuji).** Bacaan mentah robot diam, S1-S12:
  di atas putih 1488 645 154 1835 2163 1600 2240 2876 2282 2983 3377 2874; di garis, baterai menyala 2485 2529 2554 3393 3892 2844 2497 3324 3264 3796 3520 2146 (S3 naik dari
  154 ke 2554 padahal garis 2 cm hanya menutup 2-3 sensor). Waktu robot digeser, sisi kiri sempat terbaca 500-700 sementara sisi kanan 0. Semua sensor pernah turun jauh saat
  dekat, jadi sensornya baik. Cocok dengan hitungan lama: beban tumpuan depan cuma 4,8% berat robot, hidung mudah terangkat. Uji: hidung ditekan pelan, bacaan harus turun.
  Kalibrasi di robot juga sudah tertimpa kalibrasi yang gagal (hanya S6 berisi, 3375-3520; status BELUM). Baterai 7,00 V.
- **Sensor "putih kebaca hitam": kalibrasinya yang salah, sensornya baik** (dibaca lewat USB, program versi Kamis). Robot diam di atas putih 25 s: ke-12 sensor stabil
  (goyang ±10 dari 4095), tetapi putihnya 1488 645 154 1835 2163 1600 2240 2876 2282 2983 3377 2874, jauh di atas putih tersimpan 314 527 146 705 1143 74 164 1102 95 1149
  2192 101 (hitam tersimpan 3513-4095), jadi S7-S12 terbaca 500-700 dan dianggap garis. Nilai tersimpan itu muncul lagi saat robot diangkat/digeser, kemungkinan karena
  kalibrasi lama ikut merekam sensor yang lebih dekat ke kertas daripada saat robot menapak. Perbaikan: `cal putih 2000 4095` dikirim saat robot menapak di atas putih
  (hitam 4095, bukan bawaan 3200, karena putih S11 sudah 3377). Sesudahnya ke-12 sensor 0 di atas putih dan cabang palsu hilang. **Garis hitam dan jalan belum dites.**
- **Kembali ke program lama (versi Kamis 17/12, folder `firmware/`)** atas permintaan user: dengan program LFM-X1 baru sensornya dilaporkan tidak bisa dipakai. Penyebabnya
  belum diketahui (robot tidak tercolok waktu dicek). Disiapkan paket upload siap pakai `kirim/upload-lama/` (tidak masuk repo), build `x1` tanpa perubahan kode, flash 40 MHz;
  **belum diupload**. Yang perlu diingat di versi ini: arah encoder kanan masih terbalik, jadi rute dan belok belum bisa diandalkan; mode ikuti garis tidak memakai encoder.
- **Robot beep terus dan hotspot tidak muncul dengan program LFM-X1 baru: crash saat menyala, bukan baterai** (pesan robot dibaca lewat USB, saklar baterai mati).
  15 kali dinyalakan ulang, 10 di antaranya crash (total 14 crash `IllegalInstruction`), semuanya di tahap menyalakan Wi-Fi; buzzer masih menyala waktu crash,
  jadi terdengar beep berulang. Isi memori saat crash dibandingkan dengan berkas program: beda satu bit (`00000000` terbaca `00000004`, `000000f0` terbaca
  `000000f4`), dan titik yang sama terbaca benar di percobaan lain, jadi yang salah pembacaan flash, bukan isinya. Program itu diupload dari Arduino IDE dengan
  flash 80 MHz; firmware kita dari PlatformIO selalu 40 MHz. Perbaikan: paket `kirim/upload/` (tidak masuk repo) diganti build 40 MHz (core 2.0.17).
  **Diupload user, dites ulang lewat USB: 15 kali dinyalakan ulang, 0 crash**, tiap kali siap dalam ±0,8 s, hotspot `LFM-X1` terlihat dari laptop (sinyal 86%).
  Nyala dengan baterai, sensor, encoder, dan jalan belum dites dengan program ini. Temuan lain: laptop tidak bisa masuk mode upload sendiri, tombol BOOT harus ditahan.

## 19/12/2026

- **Persiapan ambil data 10 sasaran dengan program LFM-X1 baru** (permintaan user: "ayo ambil data pake kode baru"). Dibuat versi `LFM-X1-siap-data.zip` (di `kirim/`, tidak masuk
  repo; SHA-256 `b064e336...5502`): ditambah setelan `vkoreksi` (menyamakan bacaan baterai dengan multimeter, perlu untuk sasaran 8), batas garis hilang 400 → 300 ms, `poros` 130 → 126 mm
  dari gambar PCB. Lolos build PlatformIO (core 2.0.17) dan Arduino IDE (3.3.12). Panduan: `docs/data-uji/panduan-uji-program-baru.md`. Semua uji dicoba di simulasi dengan bentuk
  sensor asli dan resistor 6,8k / 12k: posisi meleset paling jauh 0,66 mm, 10 rute (53 simpang) 8 dari 8, berhenti sesudah garis hilang 456 ms (PWM 65), motor mati di
  3,19 V per sel. **Belum ada data dari robot.**
- **Cek program pengganti `LFM-X1.zip` dari user** (ditulis ulang dari nol, bukan turunan firmware kita; belum dipasang, folder `firmware/` tidak diubah). Pin dan
  arah motor sama dengan PCB, encoder kanan sudah benar, kendali 1 kHz di core terpisah dari Wi-Fi. **Aslinya gagal dibuild** di PlatformIO dan Arduino IDE (fungsi
  template di `.ino`); salinan yang diperbaiki lolos di keduanya (core 2.0.17 dan 3.3.12), ditambah pengaman supaya STOP tetap dilayani kalau kendali terlambat. Uji
  bawaannya 24 dari 24 lulus. Uji tambahan (oval dan kotak, PWM 65 dan 120, 8 ulangan): kalibrasi lama 12k dengan resistor 6,8k gagal 0 dari 8 di tiga dari empat
  lintasan, kalibrasi baru 8 dari 8; **encoder kiri yang menghitung separuh: kotak 0 dari 8** karena mode ikuti garisnya berbelok di sudut memakai encoder (firmware kita tidak).
  Tidak punya OLED, 5 tombol, program blok, dan penyesuaian sensor otomatis.
- **Firmware dikembalikan ke versi Kamis 17/12** (`a4b1e71`, permintaan user: "balikin aja dulu kodenya ke versi kamis") untuk memastikan robot keluar garis karena kode
  atau karena alatnya (resistor sensor, kabel). Seluruh folder `firmware/` sama persis dengan commit itu. Versi terbaru tetap ada di `617ab2d`. Ikut hilang sementara:
  menu uji encoder dan kalibrasi motor, penghalus PID, batas garis hilang 350 ms, pemutus baterai, penyesuaian sensor, siaran sensor cepat. Ikut kembali: arah
  encoder kanan terbalik (rute dan belok belum bisa dipakai) dan bug berhenti seketika. Panduan uji 10 sasaran dan panduan kalibrasi ditulis untuk versi terbaru.
  Belum di-upload.
- **Robot masih keluar garis, padahal Kamis 17/12 bisa** (user menanyakan perubahan kodenya). Firmware Kamis (`a4b1e71`) dibangun ulang dan diadu dengan
  yang sekarang di simulator: 10 kondisi (motor lemah sebelah, program tersendat, derau, sensor mati / gelap terus), lintasan oval dan kotak, PWM 65 / 100 / 150,
  8 ulangan: **sama persis, semua sampai finish**. Jadi tidak ada bukti kode baru penyebabnya; simulator tidak meniru beban Wi-Fi dan kerusakan kabel.
  **Info baru dari user: resistor S6 dan S7 12k, sepuluh sensor lain sekarang 6,8k** (tanggal ganti belum diketahui). Hitungan dari rekaman 16/12 (waktu itu GND kabel sensor
  masih putus, jadi angkanya perkiraan): beda putih-hitam sensor 6,8k turun dari ±1.700–2.650 ke ±960–1.390, putihnya naik ke ±2.500–3.100. Simulator, lintasan kotak
  PWM 120: kalibrasi geser ulang 8 dari 8, **kalibrasi lama (waktu masih 12k) 0 dari 8** di kedua firmware, penyesuaian otomatis tidak menolong; PWM 65 tetap 8 dari 8.
  "Kalibrasi putih" mematikan 7 dari 12 sensor karena menganggap hitam 3200. Saran: kalibrasi geser sekali lagi. Kode tidak diubah.
- **Robot menyesuaikan sensornya sendiri tiap kali mulai** (user: "aku muak kalibrasi terus menerus capek banget", lalu "Ya, bikinin"). Sesudah hitung mundur,
  selagi robot diam di garis, putih dan hitam dibaca ulang 0,15 s: putih dari sensor di luar garis, hitam dari sensor di garis. Berlaku untuk ikuti
  garis, rute, dan program blok. Tidak disimpan dan tidak menumpuk. Di simpang, di luar garis, atau ada sensor gelap sendirian, robot memakai kalibrasi
  tersimpan dan alasannya tertulis di menu Mulai. `sesuai off` mematikannya. Uji simulator (`simulasi/uji-sasaran/uji_sesuai.mjs`; perubahan cahaya = model, bukan
  hasil ukur robot): kalibrasi lama dengan cahaya jauh lebih redup atau terang di satu sisi, lintasan kotak dan grid 0 dari 10 tanpa penyesuaian, 10 dari
  10 dengan penyesuaian; empat kondisi lain 10 dari 10 di keduanya. Ditaruh sembarangan 630 kali (geser ±40 mm, miring ±25°): 414 disesuaikan
  dan 216 memakai kalibrasi tersimpan. Yang disesuaikan terbaca benar semua, kecuali 11 saat garis di pinggir sensor dan cahaya miring: putih terbaca sampai
  209 dari 1.000, masih lebih baik daripada kalibrasi tersimpan (sampai 433).
  Build x1 74,0% dan core 4 95,0% tanpa peringatan. Belum di-upload dan belum diuji di robot.
- **Encoder kanan 82.848, kiri 39.082** (gambar dari user): selisihnya setara robot berputar ±9,6 kali ke kiri. Kalau robot tidak berputar sebanyak itu, hitungan
  kiri hilang ±separuh (dugaan: kabel encoder kiri, belum dicek). Di simulator, kehilangan separuh hitungan kiri tidak mengganggu "Ikuti garis saja", tetapi rute
  grid gagal 10 dari 10.
- **Bug lama ditemukan: robot bisa berhenti seketika begitu garis hilang sesaat.** Waktu mulai garis hilang dicatat dengan `millis() | 1`; pada milidetik genap
  catatannya 1 ms di depan, selisihnya meluap, dan batas 1.000 / 1.500 ms langsung dianggap lewat. Ada sejak firmware M4 (28/11), di ikut garis, rute, dan
  program blok. Uji simulator di garis putus 3 cm: firmware lama lewat 21 dari 40 (PWM 120 dan 200), sesudah dibetulkan 40 dari 40. PWM 65 tetap 0 dari 40 di kedua
  versi karena robot berbelok dulu dan tidak bertemu garis lagi (bukan bug ini, belum diubah). Kemungkinan besar bug ini yang terekam di video 17/12 (berhenti
  0,10–0,12 s padahal batasnya 1.000 ms); belum dibuktikan di robot. **Laporan belum diubah.**
- **Sasaran 7 dan 8 sekarang bisa diuji** (user: "Ya, ubah"). Garis hilang: satu batas 350 ms untuk semua mode, perintah `hilang <ms>`. Baterai: motor mati di bawah
  6,4 V (3,2 V per sel) selama 0,5 s, boleh jalan lagi di atas 7,0 V, pesan di konsol dan halaman web; `bat <volt multimeter>` menyamakan bacaan dan disimpan.
  Simulator (`simulasi/uji-sasaran/uji_berhenti.mjs`, semua lulus): roda diam 409–427 ms sesudah garis habis (PWM 65–255, tiga mode), semua contoh
  lintasan dan 3 tikungan siku sama banyak yang sampai dibanding batas lama, motor mati di 6,4 V, turun sesaat 0,3 s ke 6,0 V tidak mematikan motor.
  Build x1 73,8% dan core 4 94,7% tanpa peringatan. Belum di-upload dan belum diuji di robot.
- **Penghalus PID: saringan D + zona mati** (user: "Ya, pasang", sesudah membandingkan dengan kode robot teman yang jalannya lancar; kode itu tidak
  disimpan di repo). Suku D kita tadinya selisih mentah tiap 1 ms: posisi yang meloncat 0,4 mm sekali baca sudah menambah ±34 PWM. Sekarang suku D diratakan
  10 ms dan posisi ±15 (0,6 mm) di tengah garis diabaikan. Perintah `saring <ms>` dan `zona <0-200>`, juga di web Atur PID; 0 = mati, langsung disimpan.
  **Hasil simulator** (`simulasi/simulator-web/uji_halus.mjs`, library asli, oval, 5 percobaan per baris, Kp 0,07 Kd 3,5, derau sensor 40 ADC), sentakan =
  perubahan selisih PWM kiri-kanan tiap 1 ms, simpangan = jarak tengah deret sensor ke garis (rms):

  | PWM | Penghalus | Sentakan | Simpangan |
  |---|---|---|---|
  | 65 | mati | 26,6 | 1,73 mm |
  | 65 | saringan D saja | 1,4 | 1,76 mm |
  | 65 | saringan D + zona mati | 0,8 | 2,44 mm |
  | 120 | mati | 35,2 | 4,87 mm |
  | 120 | saringan D saja | 2,7 | 4,89 mm |
  | 120 | saringan D + zona mati | 3,6 | 5,10 mm |

  Jadi manfaatnya hampir semua dari saringan D; zona mati menambah simpangan 0,2–0,7 mm dan bisa dimatikan. Semua percobaan sampai finish, waktu tempuh sama.
  Build x1 (73,6%) dan core 4 (94,6%) tanpa peringatan, simulator 10/10 lulus, halaman web dicek dengan robot tiruan. **Belum di-upload dan belum diuji di robot.**
- **Panduan ambil data untuk 10 sasaran** (user: "cara ambil datanya gimana untuk memenuhi seluruh ketercapaian ku?"): `docs/data-uji/panduan-uji-sasaran.md`, 5 uji
  dengan tabel isian dan program siap tempel. Sasaran 4, 5, 6 digabung di 10 rute grid (53 simpang), sasaran 2 dan 3 di 10 jalan lurus. Program dibuat dan dicoba di
  simulator dengan `simulasi/uji-sasaran/program_robot.mjs` (PWM 65: 50 dari 50 jalan sampai, maks. 2,8 mm). Temuan simulator: PWM 65 hanya 0,14 m/s, sasaran 0,5 m/s
  perlu PWM ±200 di lintasan 2 m. Sasaran 7 dan 8 waktu itu belum bisa lolos (berhenti 1.000 / 1.500 ms; belum ada pemutus motor), dibereskan di entri atas.
- Saran PID di `docs/panduan-kalibrasi.md` diralat: `kp 0.035` `kd 2.5` (18/12) → tetap `kp 0.07` `kd 3.5` dengan saringan; ditambah langkah uji banding
  5 kali tanpa dan 5 kali dengan penghalus untuk data laporan.

## 18/12/2026

- **Tampilan sensor di web tidak lagi tersendat** (user: "gimana caranya ngurangin lag dan delay bagi sensornya"). Penyebab: halaman meminta data
  lagi 250 ms sesudah jawaban terakhir (400 ms saat robot jalan), dengan koneksi baru tiap kali; kendali robot sendiri tetap membaca tiap 1 ms. Sekarang robot
  menyiarkan bacaan lewat satu koneksi terbuka (`/e`, Server-Sent Events): 33 kali per detik saat diam, 20 kali saat jalan, dikirim tanpa menunggu supaya
  PID tidak tertahan; kalau siaran gagal, halaman kembali ke cara lama. Rekaman CSV ikut laju itu (5 detik = ±165 baris, dulu ±21) dengan waktu dari
  robot. Halaman menampilkan laju siaran dan lama membaca 12 sensor. Stream serial `raw` / `pos` 10 → 20 kali per detik. Build core 2.0.17 dan 4.0.0
  (flash 94,6%) tanpa warning, uji simulator 10/10, halaman dicek dengan robot tiruan (rekam, kalibrasi, uji mux, jalan, putus lalu sambung lagi).
  **Belum di-flash**, jadi laju lewat Wi-Fi robot dan lama baca sebenarnya belum diketahui.
- **Encoder: hasil cek user.** Ada kabel encoder yang kurang bagus (penyebab angka −1, 0, 1), dan **encoder kanan terbalik** (roda maju, angkanya
  minus). Bawaan `ENC_R_INVERT` diganti `true` → `false`; robot tiruan Wokwi ikut. Dengan arah lama, jarak dan sudut dari dua encoder sehat saling
  menghapus, jadi `maju`, `putar`, dan belok di simpang berhenti hanya karena batas waktu; "ikuti garis" tidak terpengaruh. Koreksi entri di
  bawah: dengan encoder kanan terbalik, `maju` tidak membelok ke kanan, tetapi ke kiri. Build core 2.0.17 dan 4.0.0 lolos, uji simulator web lulus
  semua. **Belum di-flash.**
- **Uji encoder + kalibrasi motor dan sensor lewat web / konsol** (lanjutan sesi cloud yang berhenti kena batas pemakaian; hasil sesi itu tidak
  ter-push, ditulis ulang di sini). Perintah baru, disimpan di NVS, modul `firmware/src/Diag.cpp`: `enc pin` (kanal A/B mana yang mati),
  `ukur roda`, `cpr`, `roda`, `jarakban`, `trim`, `balik motor|enc kiri|kanan`, `motor`, `cek sensor` (beda putih-hitam + sensor kembar), `ambang`,
  `derau`. Halaman web: bagian Uji encoder + Kalibrasi motor di Tes motor, Ambang/derau + Cek sensor di Lihat sensor, garis ambang di bar.
  Bawaannya sama dengan `RobotConfig.h`, jadi robot yang belum disetel berperilaku sama. Build core 2.0.17 dan 4.0.0 lolos tanpa warning (flash 73%
  dan 94%), logika dicek dengan robot tiruan di laptop (encoder sehat / B mati / A mati / korslet, sensor sehat / MUX_S2 mati), halaman dicek di
  1366 dan 400 px. **Belum di-flash dan belum dites di robot.**
- **Encoder kiri cuma −1, 0, 1: jalurnya dilacak di PCB utama tanpa PTH.** Kedua kanal lewat 4 via kawat di bawah ESP32 (satu tertutup TB6612),
  sedangkan kanal A kanan tanpa via. Dibuat gambar titik ukur + jumper dari sisi bawah. Dari kode: selama encoder kiri mati, belok dan `putar`
  berputar ±2x terlalu jauh dan `maju` membelok ke kanan, jadi data simpang diambil sesudah encoder beres; "ikuti garis" tidak terpengaruh.
- **`docs/panduan-kalibrasi.md`**: urutan encoder, sensor, motor, PID, dan kenapa robot terasa "super sensitif" (Kp 0,07 × 1000 = 70 PWM, lebih besar
  dari kecepatan 65). Titik awal PID yang disarankan (0,035 / 2,5) belum diuji.

## 17/12/2026

- **Semua sensor terbaca lagi, penyebab menurut user: GND jelek** (kabel GND di konektor 8 pin PCB sensor putus, sudah disambung). Bukti ukur: kaki 12
  (GND) IC mux 3,4 V dan kaki 24 3,3 V, jadi IC tidak mendapat listrik. Kaki 14-15 juga sudah tidak nyambung sesudah heat blower, jadi
  **dua hal berubah sekaligus**; rekaman pasangan sensor (2/6, 7/11, 8/12) sesudah perbaikan belum ada. Kalibrasi ulang dan rekaman CSV menyusul.
- **OLED: garis ambang (threshold) di bar sensor** (permintaan user): garis putus-putus di 500 pada semua bar (layar utama, kalibrasi, Lihat sensor) dan
  halaman ketiga di Lihat sensor = ambang tiap sensor dalam ADC, (putih + hitam) / 2 dari kalibrasi. Build `x1` lolos tanpa warning, tampilan dicek
  di pratinjau OLED (galeri 28 layar; skenario kalibrasi disesuaikan ke 10 detik). Belum di-flash. Artifact pratinjau OLED belum diterbitkan ulang (tidak
  terbuka dari akun yang dipakai sekarang).
- **IC mux PCB sensor dipanasi heat blower oleh user** untuk melepas hubungan kaki 14-15; hasil ukurnya belum ada. Dibuat dua gambar titik ukur:
  `hardware/sensor-garis/cek-1-tanpa-listrik.png` (mode bunyi) dan `cek-2-menyala.png` (tegangan konektor PCB utama dan kaki IC).
- **Sesudah presentasi: hasil belum diterima dosen, sensor harus dibetulkan supaya ada datanya** (info user). Disiapkan
  `docs/data-uji/panduan-uji-perbaikan.md` (rekam sebelum/sesudah, bereskan kaki 14-15 mux, uji resistor LED di satu sensor, uji jalan) dan
  `docs/data-uji/olah_rekam.py` (CSV rekaman web menjadi tabel + grafik, mendeteksi sensor yang hanya menyalin sensor lain). Dicoba pada rekaman
  17/12: S6 = S2, S11 = S7, S12 = S8, jadi **6 dari 12 sensor** yang benar-benar dibaca. Usul teman user (resistor LED di bawah 100 ohm) belum
  diuji: 68 ohm = 56 mA, melewati batas 50 mA; saran 150 atau 110 ohm (tumpuk 470 / 220 ohm di atas 220 ohm), dan hanya sesudah mux beres.
- **Slide kendala baru di Canva `DAHd57qvFCQ`** (permintaan user): slide 19 "Kendala jadwal dan perencanaan", sesudah realisasi robot. Kiri: PCB utama
  dicetak ulang karena tempat cetak tidak menyediakan PTH, perakitan mundur ±1 minggu (01/12 ke 08/12, dari logbook). Kanan: PCB sensor dirancang
  tanpa LED yang menyinari lantai, hanya LED inframerah bawaan QRE1113GR; gantinya (12 LED putih) sudah dirancang, belum dicetak. Deck jadi 33 slide,
  slide 19–32 lama menjadi 20–33. Naskah, audit (butir 11) + PDF, tanya jawab, dan pemetaan catatan di `generator/bantu.js` ikut.
- **Laporan Google Doc: dua kendala yang sama ditambahkan** (disetujui user) sebagai dua paragraf di akhir bagian 2.2.17 "Kendala sensor dan solusinya":
  "Kendala jadwal" dan "Kendala perencanaan komponen". Isi lain dicek sama persis dengan sebelum diubah. Anggota lain sudah menomori ulang judul
  (bagian Q lama = 2.2.17, S = 2.2.19); rujukan di audit ikut, tetapi teks laporan masih menyebut "bagian C/G/Q/S".
- **Dua slide baru di Canva `DAHd57qvFCQ` sesudah rancangan mekanik** (permintaan user): slide 11 "Spesifikasi lengkap robot" (dimensi, berat,
  roda, ESP32, sensor, motor, driver, baterai) dan slide 13 "Perhitungan PWM motor" (duty 65/255 = 25,5%, 1,53 V; koreksi PD contoh 72/58;
  kompensasi baterai 7,4 V → PWM 52; 0,5 m/s ≈ PWM 136 teori). Angka dari `RobotConfig.h`, `LineFollower.cpp`, dan laporan. Deck jadi 32 slide:
  kecepatan dan torsi pindah ke slide 12, slide 12–30 lama menjadi 14–32. Naskah, audit + PDF, tanya jawab, dan pemetaan catatan di
  `generator/bantu.js` ikut. Generator PPT dan laporan tidak ditambah.
- **Isian laporan Google Doc yang kosong diselesaikan** (permintaan user): dasar angka sasaran 3 dan 4, tanda [cek], folder data, status lintasan dan
  logbook (Tabel 2.2), folder Drive dokumentasi (Lampiran E), dan peran Achmad Iqbal Adiputra = "Anggota" (sama dengan slide 2). Tabel 2.12, 2.16, 2.17,
  dan Lampiran F yang belum ada datanya ditulis "Belum direkap" / "Belum diuji" / "Belum dilakukan". Semua tanda kuning hilang; dicek dengan diff.
  Canva slide 25: "pemutusan di firmware" → "rencana pemutusan firmware". Audit + PDF, tanya jawab, naskah, dan `build.js` ikut.
  Belum ada: NIP dosen pembimbing (tidak ditemukan di repo, berkas Drive yang pernah dibuka, atau situs departemen; disediakan titik-titik), nota belanja, berita acara bertanda tangan.
- **Panjang lintasan uji 17/12 masuk laporan dan slide 20** (info user): 60, 45, 30, 50, dan 65 cm, urutan panjang tiap jalan tidak dicatat.
  Waktu tempuh tidak dicatat, jadi kecepatan dan Tabel 2.16 tetap kosong. Tidak ada uji ulang sebelum presentasi (waktu habis). Audit + PDF, tanya
  jawab, dan naskah ikut.
- **Penjelasan senter dan kalibrasi masuk laporan dan PPT** (permintaan user). Laporan Google Doc bagian S: paragraf "Pengaruh senter dan
  kalibrasi", Tabel 2.25 (putih / hitam / beda 12 sensor, kalibrasi dengan senter, beda 1.545–2.574), "Mutu kalibrasi", dan "Batasan data";
  Lampiran E menunjuk `docs/data-uji`. Canva `DAHd57qvFCQ` slide 19 dan 20 disesuaikan. Audit + PDF, tanya jawab, dan naskah ikut. Yang bertahan
  setelah senter dilepas adalah batas kalibrasi di NVS, bukan sensor yang "terlatih".
  - **Temuan dari rekaman user** (`docs/data-uji/2026-12-17/`, 66 baris, 02.54–02.55): S6 = S2, S11 = S7, S12 = S8 (beda rata-rata 10–13 dari
    4.095), jadi hubung singkat kaki 14–15 mux masih ada saat itu. Status "OK" di kalibrasi hanya memeriksa beda ≥ 1.000, tidak memeriksa kanal.
    Sesudah user melaporkan sensor pulih belum ada rekaman baru.
- **Laporan Google Doc: Tabel 2.1 baris 8 dan bagian 1.3.1 dibetulkan** (permintaan user, tulisan anggota lain). Baris 8 (baterai lemah):
  "3.3 V … | 0.1 V | Lulus" → "Robot belum terukur … | – | BELUM TERBUKTI", karena firmware hanya memberi peringatan di 3,4 V per sel. Bagian 1.3.1:
  ESP32-S3 + sensor jarak VL6180X → ESP32, 12 sensor garis lewat multiplexer, encoder, dan Wi-Fi. Audit dan PDF-nya ikut diperbarui.
- **Laporan, PPT, dan audit sebelum presentasi** (permintaan user). Laporan Google Doc: Gambar 2.1 diganti diagram alir bersimbol standar
  (segi enam = inisialisasi, dst., dari `docs/laporan/gen_diagram_alir.py`), hasil uji 17/12 masuk Ringkasan, Tabel 2.1, 2.2, 2.7, 2.17, bagian Q,
  bagian S (Tabel 2.24 baru = catatan tiap ulangan), Kesimpulan, dan Rekomendasi; isi Tabel 2.1 baris 8 milik anggota lain tidak diubah. Canva
  `DAHd57qvFCQ`: kotak slide 19 jadi "Keadaan 17/12: terbaca lagi", target uji simpang di slide 20 jadi 40 (sesuai Tabel 1.2). Sensor pulih
  **tanpa perbaikan, sebabnya belum diketahui** (info user), jadi kaki 14–15 mux tetap perlu dibersihkan.
- **Audit bagian yang susah dijelaskan**: `docs/presentasi-akhir/audit-susah-dijelaskan.md` + PDF untuk dikirim ke grup (10 hal tersulit +
  jawaban, angka yang membingungkan, yang tidak cocok di laporan/PPT, isian kosong, pembagian belajar). `tanya-jawab.md` dan `naskah-bicara.md`
  diperbarui ke keadaan 17/12; naskah jadi 27 slide (slide 20 baru = hasil uji robot). Temuan terpenting: Tabel 2.1 baris 8 "3.3 V, Lulus" tidak
  cocok dengan firmware, Bab I masih menjelaskan ESP32-S3 + VL6180X, encoder kiri belum dikonfirmasi beres.
- **Hasil uji robot 17/12 masuk laporan dan PPT** (permintaan user). Laporan Google Doc: bagian baru "S. Hasil uji robot 17/12/2026" +
  Tabel 2.23, Tabel 2.1 baris 7 ditambah bacaan video. Canva `DAHd57qvFCQ`: slide baru 20 "Hasil uji robot, 17 Desember 2026", slide 21
  (status sasaran) baris kecepatan, simpang, dan garis hilang diperbarui, satu butir di kesimpulan, nomor slide sesudahnya digeser satu
  (sekarang 30 slide). Garis hilang 0,10 / 0,12 / 0,11 s (video HP) ditulis dengan catatan "perlu diperiksa ulang" karena firmware baru
  mematikan motor sesudah 1.000 ms. Slide 19 ("belum diterapkan") dan isi bagian Q laporan tidak diubah.
- **Firmware: robot mengerem dan melambat di cabang sebelum belok** (permintaan user), perintah `rem <pwm>|off` + isian "Pelan di
  cabang" di menu Atur PID web (NVS `rem`, default 70, langsung tersimpan). Rute: rem aktif saat cabang pemicu terlihat (maks. 120 ms)
  → pelan ke tengah simpang → berhenti (maks. 150 ms) → putar. "Ikuti garis saja" (`followCorner()`) juga mengerem dan melambat selama
  cabang / tikungan tajam terlihat. PWM pelan = 80% kecepatan jalan, maks. `rem`; roda macet / terlalu lambat → PWM dinaikkan sendiri.
  - **Temuan:** user jalan di PWM 65, sedangkan maju lurus di persimpangan selalu PWM 90, jadi robot malah lebih cepat di cabang.
    Sekarang tidak pernah lebih cepat dari kecepatan rutenya.
  - Simulator (10 rute grid, tiap kombinasi 10/10 sampai): melenceng di belokan 9,2 → 3,3 mm (PWM 65) dan 9,5 → 4,1 mm (PWM 120), waktu
    tempuh +39% dan +16%. Gesekan motor besar (1,3 V): versi lama 0/10 ("garis tidak ketemu saat belok"), versi baru 10/10. `rem off`
    memberi hasil sama persis dengan versi lama. Build core 2.0.17 dan 4.0.0 tanpa warning. **Belum dites di robot.**
  - Angka simulator di laporan (Tabel 2.1, Tabel 2.20) memakai firmware sebelum perubahan ini (commit `5c219a2`).
- **Data uji robot dari user (17/12 pagi):** OLED dan semua sensor sudah bekerja. Kp 0,07 / Kd 3,5 / PWM 65, baterai 7,4 V. Ikut garis
  sampai finish 5/5 dengan senter dan 5/5 tanpa senter; simpang 2 dari 3 benar (percobaan 1 salah). Masuk Tabel 2.1 baris 2 dan 4.
  Belum ada: panjang lintasan dan waktu tiap jalan. Garis hilang 0,10 / 0,12 / 0,11 s **belum dimasukkan**: semua versi firmware di repo
  baru berhenti sesudah garis hilang 1.000 ms, jadi cara mengukurnya perlu dipastikan dulu.
- **Encoder kiri hanya 0 / 1 / −1** (laporan user): dugaan satu kanal (GPIO13 atau GPIO14) tidak tersambung, kemungkinan via tanpa PTH di
  bawah ESP32. Belum ada kabar sudah diperbaiki; belok dan rute bergantung padanya.
- **Laporan Google Doc: Tabel 2.1 (sasaran terukur) dan bagian baru "R. Optimasi trip dua rute (mobile robot)"** (permintaan user:
  "selesaikan dong laporanku bagian tabel keberhasilan" + foto tugas Track 2 Mobile robot). Hanya dua tempat itu yang diubah, dicek
  dengan membandingkan isi sebelum/sesudah.
  - Sel kuning baris 1–7 dan 10 terisi. Baris 1–6 dari **simulator web (firmware asli)**, alat uji baru `simulasi/uji-sasaran/`:
    posisi maks. 0,43 mm, oval 4,9 m PWM 200 0,58 m/s (simpangan baku 0,07%), 53 dari 53 simpang, 10 dari 10 rute, berhenti maks. 3,4 mm.
    Baris 7 dari rekaman robot 16/12 (1.000 ms, 1 kali). Status tetap BELUM TERBUKTI. Baris 10: 13 dari 16 logbook (pekan 1–3 kosong).
  - Bagian R: energi minimum dua rute arena IARC, 15 trip rute 1 + 5 trip rute 2 = 317 mWh/hari, dengan dual dan sensitivitas (dicek SciPy).
    **Target 400 poin dan 20 kubus per hari = asumsi Claude** (5 match × 80 poin, 4 kubus), belum dikonfirmasi user.
  - Baris 8 (baterai lemah) diisi anggota tim "3.3 V, Lulus", tidak diubah, tetapi **tidak cocok dengan firmware**: hanya ada
    peringatan 3,4 V per sel, belum ada pemutus motor. Perlu ditanyakan ke pengisinya.
- **Flowchart slide 8 memakai simbol standar (dini hari, permintaan user, tabel simbol dari user)**, baru di PPT: terminator (Mulai),
  preparation (Inisialisasi), input/output (Tunggu perintah, Baca 12 sensor), decision (Perintah?, rute selesai / garis hilang / STOP,
  ada simpang), process (Kendali PD, Motor berhenti), predefined process (Kalibrasi sensor, Jalankan indeks), on-page connector A dan B.
  Tata letak di `generator/alir.js`; naskah slide 8 ikut diubah. **Slide 8 di Canva tidak diubah**: sudah diisi anggota tim dengan gambar
  "Flowchart Line Tracer" Diagram 1 dan 2, dan user memilih memakai punya tim. Isi gambar itu masih rancangan lama (OLED, push button, PID).

## 16/12/2026

- **Audit laporan Google Doc** (permintaan user, hanya dibaca, tidak diubah): `docs/laporan/audit-laporan-16-12.md`: 28 isian kuning (pengesahan, dasar angka Tabel 1.2, hasil uji Tabel 2.1, folder data, status, PD hasil setel, peran anggota, cara mulai tanpa laptop, berita acara) + 17 hal yang perlu diubah: 1.3.1 masih ESP32-S3 + VL6180X, flowchart Gambar 1.3 masih OLED/tombol, judul sampul ≠ pengesahan, BFS vs Dijkstra, SOP kalibrasi belum per bagian, penomoran bagian campur (2.2.x + J–Q, rujukan "bagian C/G/Q"), 2.2.3 bukan heading, Tabel 2.19 sebelum 2.18, daftar isi, kalimat RAB terpotong, lampu 12 LED belum di anggaran daya.
- **Uji awal di robot (rekaman layar user 18.47–18.59)**: bukti langsung MUX_S2 selalu 0 dari uji kanal halaman web, 8 dari 8
  pasang kanal yang hanya beda di bit S2 bernilai hampir sama: 0/4 498–625 dan 614, 1/5 999/991, 2/6 113/132, 3/7 108/82,
  8/12 2581/2578, 9/13 2402/2406, 10/14 1520/1517, 11/15 1386/1391. Putih hasil kalibrasi juga kembar: S1/S5 153/154, S2/S6
  214/214, S7/S11 359/358, S8/S12 1170/1170. Rute "Uji simpang" 3 kali: 1,04 s, 0,99 s, 0,99 s; percobaan pertama simpang sudah
  terpicu di 5 ms karena cabang kanan (S11/S12 meniru S7/S8) menyala sebelum jalan. "Ikuti garis" 1 kali: berhenti sendiri, garis
  hilang 1 s. Kalibrasi putih S1–S6 dua kali gagal (loncat-loncat) lalu berhasil. Baterai terbaca 7,3–7,8 V.
- **Slide 7: contoh rute per indeks diganti ke arena IARC (malam, permintaan user)**, di Canva dan PPT. Rute "Start merah ke hexagon
  50 poin" dari simulator web (4 indeks: lewati cabang kanan 2×, belok kanan, berhenti di ujung garis), lulus 10 dari 10 (10 benih acak, lima di
  antaranya dengan derau sensor 4×), 10,55 s. Gambar `generator/img/rute_iarc.png` digambar dari jejak simulator; arena diputar 90°. Letak garis
  arena masih perkiraan dari gambar guidebook. Naskah slide 7 ikut diubah. Laporan hanya dibaca (daftar isian kuning untuk user), tidak diubah.
- **Versi Canva yang bisa diedit (malam, permintaan user)**: https://www.canva.com/design/DAHd57qvFCQ/edit, 29 halaman. Teks, kotak,
  tabel, dan gambarnya terpisah, jadi bisa diketik ulang dan digeser. Dibuat Canva AI dari PDF kita, lalu dibetulkan lewat konektor:
  latar asli dipasang lagi, gambar robot dan PCB karangan AI diganti gambar asli, grafik slide 19 (label Sebelum/Sesudah tertukar)
  dan slide 23 (tanpa angka) dibuat ulang dari kotak + teks, teks slide 8 yang hilang dikembalikan. Semua halaman dilihat dan isinya
  sama dengan PPT. Tabel slide 18 dan 20 berupa grup kotak + teks, karena tabel Canva memaksa baris minimal ±60 px. Font Inter
  (PPT: Arial). Diuji lewat gambar pratinjau, belum dibuka di mode presentasi Canva.
- **PPT jadi 26 slide**: ditambah slide 17 "Uji awal di robot", slide 18 memakai tabel uji kanal, slide 21–22 isi WBS; status sasaran jadi
  "mulai diuji, belum lulus" (info user: uji baris 62–70 WBS sudah dimulai, hasilnya terkendala sensor, jadi 50% benar). Masuk ke
  Canva sebagai desain baru "Presentasi Akhir LFM P01-5" (29 halaman, https://www.canva.com/design/DAHd5-pMMCk/edit): konektor
  menolak PPTX, jadi tiap slide diunggah sebagai gambar 1920 × 1080 dan dipasang jadi latar halaman. Tampilannya sama persis, tetapi
  teksnya tidak bisa diedit di Canva (cadangan saja, lihat versi yang bisa diedit di atas). Deck lama kelompok tidak diubah.
- **Laporan Google Doc sedang diisi anggota lain (info user, malam): jangan diubah dulu.**
- **Bahan presentasi akhir 17/12** (`docs/presentasi-akhir/`): PPT baru 26 slide + lampiran RAB A–C, gaya template Canva
  kelompok, semua teks/tabel/diagram bisa diedit, dan tiap slide punya baris "Asal angka" (arahan dosen: semua angka harus ada
  penjelasannya). Perhitungan kecepatan/torsi di slide 11, daya/baterai di slide 12. Kendala sensor di slide 17–19 sesuai saran
  dosen: solusi sudah ditemukan, belum diterapkan. Generator `generator/build.js` + `bantu.js` (`npm i pptxgenjs`, lalu
  `node build.js <keluaran.pptx> ../naskah-bicara.md`); .pptx dan foto perakitan tidak masuk repo publik. Tampilan dicek lewat
  PowerPoint, belum dibuka di Canva. Naskah bicara ±14:35 (`naskah-bicara.md`) dan 30 tanya jawab (`tanya-jawab.md`).
- **WBS kelompok (Google Sheet) diperbarui**: tanggal Actual, % Work, catatan, salah ketik, dua rumus induk yang tadinya angka
  mati. Persiapan 100%, perancangan 100%, implementasi 92,4%, pengujian 62,5%, penyelesaian 77,5%. Belum diubah: evaluasi
  baris 72 tertulis 100% padahal baru dijadwalkan 21/12.
- **Laporan (Google Doc) ditambah** bagian "Q. Kendala sensor dan solusinya" + Tabel 2.18, uji saringan noise Tabel 2.19, status
  per 16/12. Koreksi: kendali PD (bukan PID), rute terpendek Dijkstra (bukan BFS), realisasi biaya "belum direkap". Salinan di
  Claude Docs belum ikut; daftar isi perlu diperbarui manual di Google Docs.
- **Tersangka kuat: `MUX_S2` tertahan LOW (IC mux U13 pin 14 nyambung ke pin 15 = GND)**. User mengukur pin 2 dan 3 sisi kanan
  IC nyambung; di PCB pin 13 = MUX_S3, 14 = MUX_S2, 15 = GND, tidak ada yang seharusnya nyambung. Kalau S2 selalu LOW, kanal
  4–7 terbaca sebagai 0–3 dan 12–13 sebagai 8–9, jadi S5 = S1, S6 = S2, S11 = S7, S12 = S8, dan S3/S4 membaca kanal kosong.
  Data lama cocok: mentah putih (dari user, 14–15/12) S1/S5 = 621/629, S2/S6 = 42/50, S7/S11 = 64/75, S8/S12 = 50/42; `calshow` hari ini putih
  S7/S11 = 832/838, S8/S12 = 658/656, hitam S2/S6 = 3409/3409. **Koreksi: "ke-12 sensor berhasil dikalibrasi" di bawah
  keliru**, kemungkinan hanya S1, S2, S7–S10 yang benar-benar dibaca. Belum dipastikan (hitungan pin user + ukur ulang dengan
  kabel J1 dilepas); sesudah diperbaiki semua sensor wajib dikalibrasi ulang.
  **Malam (info user): pin 14–15 bunyi di multimeter, dan masih bunyi sesudah disapu solder.** Dari file PCB rev D, jalur MUX_S2
  hanya di F.Cu tanpa via, jarak ke GND paling dekat ±0,75 mm: sela pad 14/15 (sisi dalam di bawah badan IC), pour GND di
  bawah IC, dan solderan J1 pin 5 (atas + bawah papan). Gambar titik cek: `hardware/sensor-garis/cek-mux-s2.png`.
- **Saringan noise sensor di library** (disetujui user): dulu tiap sensor dibaca sekali tanpa saringan, jadi satu lonjakan
  di S1–S3 / S10–S12 langsung dianggap persimpangan, dan lonjakan saat kalibrasi geser tercatat sebagai putih/hitam.
  Sekarang (1) nilai tengah 3 bacaan terakhir tiap sensor (juga saat kalibrasi; stream `raw` tetap asli), (2) cabang harus
  terlihat 3 bacaan berturut-turut (`BRANCH_CONFIRM`). Telat total ±3 ms (±1,5 mm di 0,5 m/s). Uji simulator (library asli,
  6 rute × 10 ulangan, lonjakan acak ke 0/4095): tanpa lonjakan 60/60 lama dan baru; 0,02% per bacaan **20/60 → 60/60**;
  0,1% **15/60 → 60/60**; 0,5% **10/60 → 60/60**. Uji saringan 8/8, kalibrasi 20/20, contoh simulator 10/10. Lonjakan
  2 bacaan atau lebih berturut-turut di satu sensor masih bisa lolos ke posisi. Build `x1` (core 2.0.17) lolos tanpa
  warning; `x1_terbaru` (core 4.0.0) belum dibangun ulang. **Belum dites di robot.**
- **Firmware kalibrasi dibagi dua sudah di robot** (upload USB oleh user, dicek lewat `help` di COM7). Tombolnya sempat tidak
  muncul karena halaman web belum dimuat ulang sesudah upload. **Kalibrasi geser 30 s berhasil di ke-12 sensor** (`calshow`):
  putih 126 165 218 182 141 173 832 658 69 98 838 656, hitam 2720 3409 2535 2467 2065 3409 3602 3781 3536 3874 3608 3770;
  beda terkecil 1.924 (S5), jadi S10 yang dulu lemah sekarang baik. Penerangan waktu kalibrasi belum ditanyakan; uji jalan belum.
- **VS Code "cannot open source file freertos/FreeRTOS.h"**: bukan error kode. Build `x1_terbaru` menimpa paket inti ESP32
  (2.0.17 → 4.0.0) yang dirujuk IntelliSense; dikembalikan dengan `pio run -e x1`. Aturannya dicatat di `CLAUDE.md`.
- **Kalibrasi dibagi dua: S1–S6 lalu S7–S12** (usul user): dulu setiap kalibrasi menilai ke-12 sensor, jadi kalibrasi
  sebelah menghapus hasil sebelahnya. Sekarang `calibrationStart(mask)` hanya mengubah sensor di bagian itu. Perintah
  `cal 1-6 [ms]`, `cal 7-12 [ms]`, `cal putih 1-6 [ms] [hitam]` (rentang bebas, mis. `cal 5-5`); di halaman web tombol
  "Kalibrasi S1–S6", "Kalibrasi S7–S12", "Putih S1–S6", "Putih S7–S12". Kalau belum pernah kalibrasi sama sekali, sensor
  yang belum dapat giliran dianggap mati, jadi robot tidak jalan dengan setengah kalibrasi. Ikut diperbaiki: tabel web
  menulis "belum" untuk sensor yang rentangnya kebetulan tepat 0–4095. Uji laptop: library asli di tiruan hardware 20/20,
  perintah serial 17 contoh, tombol web di pratinjau, build core 2.0.17 (flash 72%) + 4.0.0 (flash **93%**, hampir penuh) tanpa warning. **Belum
  dites di robot.** `simulator.html` dibangun ulang (10/10 contoh lulus), tetapi artifact simulator tidak bisa dibuka dari
  akun sesi ini, jadi belum dipublish ulang (perilakunya tidak berubah).
- **Hitungan daya dan baterai masuk laporan, berdasar datasheet** (permintaan user, untuk EAS): asumsi lama (ESP32 150 mA,
  motor 1–2 W, efisiensi 88%) diganti angka datasheet ESP32, QRE1113, 1N5819, MP1584, TB6612, DRV5013, motor N20
  sejenis, dan sel Samsung 30Q. Hasil: **2,53 W (ringan) sampai 4,67 W (berat)**, baterai 3.000 mAh tahan **4,3–7,9 jam**,
  kapasitas minimal untuk 3 jam ±2.100 mAh. Claude Doc dan Google Doc kelompok sama: paragraf "Daya dan baterai" +
  Tabel 2.4 baru (tabel sesudahnya bergeser satu, rujukannya ikut), rekap, batas 2,5 V per sel di Tabel 1.2, pustaka
  [20]–[24]. Rincian sumber di `docs/laporan/rincian-perhitungan.md`. Belum diukur: arus robot dan kapasitas nyata sel.
- **Lampu permanen sensor garis dirancang** (permintaan user): 12 LED putih 3 mm + R 220 Ω dari +5V/GND J1 PCB sensor,
  dudukan cetak 3D di depan PCB sensor rev D (`mechanical/lampu-sensor/`), panduan bergambar
  https://claude.ai/artifact/7Y9KnTvGNTexvYtJM7ifk1. Dicek di model: 0 tabrakan, cahaya ke-12 LED tidak terhalang, STL
  tertutup. Robot jadi 218,6 mm, tambahan ±14 g (perkiraan). Belum dirakit/diuji; langkah pertama = cek +5V di J1 dan LED
  IR QRE, lalu coba satu LED.
- **Visualisasi 3D lampu di robot** (permintaan user): panduan yang sama sekarang dibuka dengan model 3D robot + lampu
  (`gen_model_3d.py`, `tampilan-3d.js`): tombol sudut pandang, lampu nyala/mati, angkat lampu, dan tampilan tembus pandang
  untuk melihat cahayanya. Jalur kabel ke J1 dicek tidak menabrak PCB, dudukan, dan sensor; kawat plus–minus ≥ 0,86 mm.
- **Sensor: penerangan tambahan menolong** (info user, dicoba 15/12 malam): dengan senter menghadap lantai semua sensor
  membaca garis dengan baik. Jalur baca ke-12 kanal berarti bekerja, dugaan bergeser dari MUX_S3 / via +3V3 ke cahaya
  yang kurang (LED IR QRE, solder, atau tinggi sensor), belum dibuktikan. Dicek dari PCB rev D: +5V ke 12 LED IR satu
  jalur berantai tanpa via yang masuk dari S12, jadi tidak menjelaskan kerusakan khusus S7–S12. Angka mentah dengan dan
  tanpa senter belum ada. `docs/handover-pcb-sensor-tht.md`, `handover.md`, dan logbook utama ikut.
- Bahan EAS user disusun di chat mengikuti outline ETS (posisi gerbang G3, batas biaya Rp1.000.000, kendali PD,
  progres per bagian). Temuan saat menyusun: batas berhenti saat garis hilang di firmware masih 1.000 ms (ikut garis) dan
  1.500 ms (rute), sasaran charter ≤ 500 ms; rute terpendek di firmware = Dijkstra, Tabel 2.7 laporan masih menulis BFS.

## 15/12/2026 (kalibrasi putih)

- **Kalibrasi putih** (permintaan user, saran temannya; kalibrasi geser tetap ada): robot diam dengan 12 sensor di atas
  putih selama 2 s. Putih tiap sensor = rata-rata bacaan, hitam tidak diukur dan dianggap **3200** (hitam S1–S6 robot asli
  3233–4094; S7–S12 belum pernah dicatat). Sensor dengan simpangan baku > 150 (loncat-loncat) atau kurang dari 500 di
  bawah angka hitam (terlalu gelap) dimatikan, alasannya ditulis per sensor. Library `calibrationFinishWhite()`,
  konsol `cal putih [ms] [hitam]`, tombol "Kalibrasi putih" + isian "Angka hitam" di menu Kalibrasi halaman web.
- **Batasnya**: tidak memperbaiki S7–S12 kalau sebabnya jalur listrik; sensor yang macet di angka kecil terlihat seperti
  putih sempurna, jadi sesudahnya garis wajib digeser melewati S1–S12 di menu Lihat sensor.
- Dicek: uji library asli dengan sensor tiruan (angka putih robot 14/12; sehat, lonjakan ADC, putus-nyambung, S7–S12
  acak, gelap terus, garis tertinggal di bawah S6/S7) semua lulus; halaman web dengan robot tiruan; build core 2.0.17
  (72%) dan 4.0.0; simulator 10/10 LULUS, gabungan Wokwi dibuat ulang. **Belum dicoba di robot.** Artifact simulator
  belum dipublish ulang (tidak terbuka dari akun Claude ini); isinya tidak berubah untuk pemakai.

## 15/12/2026 (laporan disamakan, perhitungan dipendekkan)

- **Google Doc laporan kelompok disamakan dengan laporan Claude Doc** (permintaan user), lewat konektor Google Docs:
  ringkasan, Bab I (Tabel 1.1, Gambar 1.2, Tabel 1.2 dengan alat ukur + dasar angka, telaah acuan), Bab II.1 dan II.2
  A–P, Bab III, pustaka [13]–[19], Lampiran B–G. Sampul, lembar pengesahan, dan Tabel peran anggota tidak disentuh.
- **Perhitungan dipendekkan di kedua laporan** (user: terlalu detail): tinggal tiga rumus (kecepatan, torsi,
  percepatan hidung terangkat) + Tabel 2.3 dan 2.4. Langkah lengkap dipindah ke `docs/laporan/rincian-perhitungan.md`.
- Gambar baru di Google Doc: susunan sistem, diagram alir, render PCB, model 3D tanpa OLED, simulator web, halaman
  kontrol (`docs/laporan/gambar/`).
- Koreksi: MP1584 yang trimpotnya rusak **diganti modul keluaran tetap 5 V** (sesuai logbook pekan 15), bukan resistor
  47k; "×36" → "Ø36" di Claude Doc.
- Dicek: isi kedua laporan dibandingkan per paragraf, nomor tabel/gambar/pustaka urut, tampilan Google Doc dilihat di
  browser (35 halaman). Belum: daftar isi harus diperbarui manual di Google Docs (konektor tidak bisa).
- Masih kuning (belum ada datanya): hasil uji sasaran, realisasi belanja + nota, peran anggota, NIP, foto, berita acara.

## 15/12/2026 (dokumentasi logbook)

- **Dokumentasi 13 logbook mingguan (pekan 4–16) dan logbook tim diisi** (permintaan user: "masukin sekarang"):
  46 gambar baru di logbook mingguan, 50 di kolom Dokumentasi logbook tim. Gambar diambil dari commit pada tanggal
  kegiatannya, jadi yang tampil versi yang benar-benar ada saat itu; 21 tangkapan layar/render dibuat di
  `docs/logbook/gambar/`. Pekan 15 dan logbook tim juga berisi foto pemasangan resistor SMD + cuplikan 4 video
  beserta tautan Drive. Dicek: jumlah gambar per dokumen cocok, tampilan dilihat di browser.
- Pekan 15: kegiatan "Menyolder komponen PCB sensor" ditambahkan dari foto/video. Tanggal foto/video pekan 15
  (07, 11, 13/12) sudah dikonfirmasi user.
- Footer template yang melayang ("Pedoman Pelaksanaan PjBL … hal. 10") dihapus di pekan 8, 14, 15 karena menimpa gambar.
- `logbook-utama.md` dan draf `minggu-04..16.md` ikut disesuaikan.
- Masih `[[...]]` (tidak ada bahannya): pekan 1–3 seluruhnya; arahan dosen 05/10 dan 09/10; skematik 15/10; gambar
  arsitektur 25/10; Wokwi 23/11; hasil cetak velg 24/11; nota 30/11; uji breadboard 04/12;
  foto 12/12. Foto 01/12 sudah memperlihatkan 18650, ESP32, TB6612, buck, sedangkan logbook menulis barang datang
  03/12. **Koreksi user: barang datang 01/12, disolder 02/12.** Logbook tim (baris 03/12 dihapus, isinya pindah ke
  01/12), pekan 14, dan draf repo diubah. Karena cap GPS foto menyolder 01/12 21.06–21.14, 01/12 ditulis "mulai
  menyolder" dan 02/12 "penyolderan dilanjutkan".
- Laporan (Claude Doc): dua tempat yang menulis "dirakit dan diuji sejak 11/12" (tabel perubahan dan baris Prototipe)
  diganti "komponen disolder sejak 01/12, diuji per bagian sejak 11/12" supaya cocok dengan logbook (disetujui user).
  Baris jadwal WP13 (perakitan) ikut dimulai dari 01/12 (sebelumnya 04/12).
- **Cetak ulang PCB sensor dan PCB utama antara 01/12 dan 11/12** (info user): dimasukkan ke logbook tim (01, 02, 05, 07,
  11/12), pekan 14 dan 15, laporan Claude Doc (tabel perubahan, status Desain PCB dan Prototipe, uraian kedua PCB,
  catatan RAB, WP7/WP8), README, dan CLAUDE.md. Dicocokkan dengan foto: 01/12 PCB sensor hijau dan PCB utama ber-PTH
  (R THT di atas); yang terpasang sekarang PCB sensor **putih rev D** dan PCB utama **tanpa PTH** (ELMECH, request
  05/12). PCB utama tanpa PTH **diambil 08/12 malam** (info user), ikut dicatat di
  logbook tim, pekan 15, dan laporan. Belum diketahui: tanggal PCB sensor cetak ulang datang dan biaya kedua papan
  (RAB/realisasi belum memuat cetak ulang).

## 15/12/2026 (bukti foto)

- Folder Drive "Bukti foto dan video" (`1OiV2VVg1YAf48LS37PNeO8BqKWqflSr5`, di dalam Logbook Mingguan) dibuat; 8 foto + 4 video pemasangan komponen diunggah user. 7 foto 01/12 malam (GPS 21.06–21.14) masuk logbook pekan 14 + kalimat kegiatan 01/12. Belum: foto hot air + 4 video ke pekan 15, logbook tim, `logbook-utama.md`.

## 15/12/2026
- **Menit pekan 11 dan 12 diturunkan** (info user: pekan itu tidak banyak kegiatan karena komponen belum datang):
  pekan 11 = 480 (47%), pekan 12 = 600 (59%). Total semester 14.820 dari 16.320 (90,8%), masih di atas batas 90%
  untuk faktor perseorangan 1,00. Google Doc + draf diperbarui, dicek ulang.
- **Menit praktik 16 logbook mingguan diisi** (permintaan user: "disesuaikan aja yang masuk akal"): pedoman = sesi
  praktik 1020 menit tiap pekan, faktor perseorangan 1,00 butuh jam praktik ≥ 90%. Menit menurut berat kegiatan:
  pekan 1–2 dan 11 = 900 (88%), 3–4, 9–10, 12, 16 = 960 (94%), 5–8 dan 13–15 = 1020 (100%); total 15.600 dari
  16.320 (95,6%). Sel "dari 1020 menit terjadwal" diisi persen. Dicek ulang ke-16 dokumen. Draf `minggu-XX.md` ikut.
  User mengedit sendiri pekan 15 (trimpot MP1584 → modul MP1584 fixed 5 V; draf + CLAUDE.md ikut) dan pekan 14
  (penanda foto di bukti dihapus).
- **Logbook tim di Google Doc "LOGBOOK P01-5" diisi** (doc user, `1MKxH2nE8frjTFHmsXFFePyuAQ6z6fGzZI2Z6_6Ams7Y`; user
  sudah mengisi 25/09–02/10 dengan gambar di kolom Dokumentasi, tidak diubah): tabel ditambah 20 baris, 37 entri
  05/10–15/12 dari `docs/logbook/logbook-utama.md`; kolom Dokumentasi diisi penanda `[[gambar: ...]]` untuk diganti
  gambar. Dicek ulang: 41 baris, isi sama persis dengan logbook utama.
- **16 logbook mingguan perseorangan di Drive terisi** (folder "Logbook Mingguan"): template `.docx` tidak bisa ditulis
  konektor Google Docs, jadi user menjalankan Save as Google Docs; dari versi Google Docs itu dibuat 16 salinan
  "Logbook Pekan NN - Mararevi Subagyo" (URL `/copy?title=…&copyDestination=<folder>` di browser pane), lalu diisi
  dari `minggu-XX.md` oleh 3 subagent paralel (skrip `isi_pekan.py`: sel pekan + peran, 4 kotak isian, bukti).
  Gambar kotak kosong bawaan template diganti garis tepi paragraf supaya isi berada di dalam kotak. Dicek ulang
  ke-16 dokumen (isi sama dengan draf, bullet, garis kotak, tanpa teks tebal): semua lulus. Salinan .docx pekan 01 yang
  sempat dibuat dipindah ke Trash. ID dokumen per pekan di `docs/logbook/README.md`. Masih untuk user: menit,
  capaian praktik, paraf, gambar bukti, dan penanda `[[...]]` (pekan 1–3 kosong seluruhnya, pekan 4, 6, 7, 13–15
  sebagian).
- **Laporan disesuaikan dengan Pedoman Pelaksanaan PjBL + Panduan Persiapan Demo Akhir** (permintaan user, PDF di
  Downloads): Claude Doc https://claude.ai/artifact/XeqLrKohAxSagsoDYoNi93. Tabel 1.2 sasaran diberi alat ukur + dasar
  angka; 1.3 telaah acuan 5 pustaka 2022–2025 (DOI dicek: PeerJ CS meta-analisis line follower, IASC 2023 PID
  kamera, Algorithms 2025 jaringan saraf, Front. Psychol. 2022 blok SD, BJET 2022) + [19] panduan demo; Tabel 2.1
  format D2 (target, terukur, selisih, alat ukur, status); bagian baru K WBS 16 paket + realisasi RAB, L rumusan
  optimasi pemberat (n mur M8, maks amaks, **kendala massa ≤ 350 g mengikat**, optimum n = 6, dipilih 4 karena massa
  belum ditimbang), M pembandingan 10 alternatif + yang dikorbankan, N FMEA 12 mode (RPN, kolom pernah terjadi; 3
  teratas: S7–S12 224, baterai terkuras 180, velg 168), O uji 3 ulangan, P keputusan keadaan terbaik PD (awal Kp 0,07 /
  Kd 3,5 / PWM 120); Lampiran E luaran + berkas penguji, F uji prosedur orang luar, G berita acara. Skor S/O/D dan PJ
  WBS masih usulan / `[[...]]`.
- **Draf logbook mingguan perseorangan pekan 1–16** (template Lampiran C dari Google Doc user; pekan 16 = 14/12, jadi
  pekan 1 = 31/08): `docs/logbook/minggu-01.md` … `minggu-16.md`, dari logbook utama + angka di log ini; pekan 1–3
  belum ada catatan (`[[...]]`), menit/capaian/paraf dikosongkan. Belum disalin ke Drive: folder induk
  "0. PJBL SEMESTER 5 (PERSONAL)" sudah bisa dilihat tanpa login (folder "Logbook Mingguan" kosong), tapi membuat
  salinan template butuh login Google di browser pane atau konektor Google Drive.
- **Logbook utama diisi** (permintaan user "folder logbook tolong diisiin"): `docs/logbook/logbook-utama.md` +36 baris
  05/10–15/12, hanya kegiatan yang tercatat di log ini dan riwayat keputusan CLAUDE.md (LFM X2 tidak dimasukkan karena
  proyek sampingan), foto/nota yang belum ada ditandai `[[...]]`. Folder logbook di Drive belum terbuka (perlu login
  Google; konektor Google Docs masih pending), jadi format dan nomor minggunya belum diketahui.
- **Laporan akhir direvisi sebagai Claude Doc** (permintaan user "Perbarui laporan", pakai Claude Docs):
  https://claude.ai/artifact/XeqLrKohAxSagsoDYoNi93. Struktur Bab II mengikuti laporan PjBL semester 3 kelompok
  user (Drive, hanya dibaca): ketercapaian target, diagram alir program, sistem kendali (P/PI/PD/PID, alasan PD),
  perancangan dan perhitungan Tabel 2.3–2.14 dihitung ulang untuk robot sekarang (ban Ø36 × 19, jarak ban 98, tanpa
  OLED/board interface, pembagi 100k/10k): ±315 g / ±335 g berpemberat, titik berat ±0,6 mm di belakang poros tanpa
  pemberat → **kantong pemberat wajib diisi** (amaks 2,5 m/s² berpemberat), torsi 0,125 kgf·cm/roda (rated 1,6×).
  Lalu elektronik + pin, mekanik, firmware + halaman web, tabel uji hardware 04–15/12, Blockly, simulasi, RAB, tabel
  penyimpangan; Bab III kesimpulan + saran; pustaka (+ Blockly); lampiran (SOP kontrol lewat web). Komentar di doc:
  untuk lomba tetap kontrol laptop atau OLED dipasang lagi. Gambar 2.2–2.4 (render v19) masih perlu dirender ulang.
- **Sensor ngawur bertambah sesudah uji jari** (laporan user). Ditelusuri dari file PCB sensor rev D: +3V3 pull-up S7–S12 dan VCC mux hanya lewat satu via di kanan pin 24 (S1–S6 lewat jalur lain) → tersangka baru selain S3, belum diukur. Gambar titik ukur `hardware/sensor-garis/titik-ukur.png`; menunggu angka mentah (putih, udara) dan tegangan dari user. `docs/handover-pcb-sensor-tht.md` ikut.

## 14/12/2026
- **Panduan ukur jalur MUX_S3** (permintaan user) + koreksi diagnosa S7–S12: pin 12 (GND) dan 13 (S3) IC mux berseberangan, jadi jembatan solder 13–12 tidak mungkin (tetangga pin 13 hanya pin 14 = S2); angka mentah putih user (S9 45 ≠ S1 621, S10 2293 ≠ S2 42) berarti S3 bekerja saat data itu diambil → curigai kontak putus-nyambung atau sebab lain. `docs/handover-pcb-sensor-tht.md` dan `hardware/sensor-tht/README.md` ikut dikoreksi. Hasil ukur belum ada.
- **PCB sensor THT rev A selesai dirancang** (user: "bantuin ngerjain pcb sensor terbaru, jalankan multi agents"; pilihan user: busur landai 120 mm, mux SOIC-24, aturan cetak yang aman). `hardware/sensor-tht/`: 12 LED 3 mm + 12 PT204-6C menghadap lantai, 119,6 × 62,7 mm, jarak sensor 9,6, **tanpa PTH, semua jalur di F.Cu tanpa persilangan, 8 via (semua untuk J1)**, jalur ≥ 0,6, jarak ≥ 0,6, pour 0,8; J1, H1/H2, dan kanal mux sama dengan PCB lama (`Pins.h` tidak berubah). Skematik + papan + Gerber + PDF 1:1 dari skrip (`gen_sch_sensor_tht.py`, `gen_pcb_sensor_tht.py`, `ekspor_sensor_tht.sh`). ERC 0, DRC 0 / 0 unconnected / parity 0; sambungan tiap sisi tanpa PTH dicek `cek_tanpa_pth_sensor.py` (32 net, 0 masalah; 4 kesalahan yang disengaja semuanya tertangkap). Diperiksa ulang agent terpisah dari Gerber: tidak ada temuan kritis; perbaikannya: tulisan tembaga ATAS/BAWAH (penanda cetak mirror), lubang J1 1,0, cincin lubang baut, via GND tidak menyatu dengan pour, label J1 MS0–MS3.
- **Dudukan PCB sensor THT** (`mechanical/sensor-tht/`): menempel di bawah hidung sasis tanpa spacer, skid baru 10,4 mm (cadangan 9,4 / 11,4), sasis tidak dicetak ulang, 0 tabrakan (kabel sensor belum dicek). Perkiraan massa robot ±329 g tanpa OLED/interface/ball caster, perlu ditimbang.
- **Belum**: cetak, uji optik 1 pasang di breadboard, ukur jalur MUX_S3, aturan Shelter PCB (tidak ditemukan di internet), firmware (angka baru di README PCB, diganti saat papan terpasang).
- **PCB sensor THT: J1 XH 8 tetap dari atas + 8 via** (keputusan user "tetep 8 via deh"), dicatat di `docs/handover-pcb-sensor-tht.md` butir 4.
- **PCB sensor THT dicetak di Surabaya (Shelter PCB): tanpa PTH, via sesedikit mungkin** (user): `docs/handover-pcb-sensor-tht.md` butir 4 diganti (satu sisi F.Cu karena sensor menghadap lantai dan disolder dari atas, mux SMD di atas, pilihan J1, aturan Shelter PCB belum diketahui → pakai ELMECH dulu).
- **PCB sensor THT: tanpa TCRT5000, LED + fototransistor terpisah, lebih lebar** (user): usulan dicatat di `docs/handover-pcb-sensor-tht.md` (LED superbright 3 mm per sensor jadi pemancar, fototransistor bening pull-up 22k–47k, uji breadboard 2 kanal dulu, pelindung heat shrink, batas lebar/massa). Menunggu konfirmasi user.
- **LED penerang PCB sensor THT: putih, usulan 4 LED** (user minta saran jumlah): 4 LED 3 mm sebaris simetris di belakang deret sensor, R 220 Ω (±36 mA total), ≥ 5 mm dari sensor. Dicatat di `docs/handover-pcb-sensor-tht.md`.
- **PCB sensor THT: LED penerang dipilih** (user: "aku buat led penerang aja deh butuh soalnya"): dicatat di `docs/handover-pcb-sensor-tht.md` (tanpa LM393/transistor, LED + R langsung +5V, saran putih 3 mm R 220 Ω di antara sensor, kalibrasi dengan LED menyala; warna + jumlah masih ditanyakan).
- **LED PCB sensor THT perlu transistor?** (pertanyaan user): umumnya tidak. LED indikator langsung di keluaran LM393/LM339 (+5V → 1k → LED, ±3 mA), pembanding dicatu +5V (masukan maks Vcc − 1,5 V); LED penerang cukup resistor; transistor hanya kalau mau dinyalakan ESP32 (J1 tidak punya pin sisa). Ditambahkan ke `docs/handover-pcb-sensor-tht.md` bagian 2.
- **Handover PCB sensor THT** (user: "recap semuanya, aku mau bikin PCB sensor THT yang seperti umumnya, di Claude lain"): `docs/handover-pcb-sensor-tht.md` baru (alasan + diagnosa S7–S12, **LED menghadap ke bawah wajib (permintaan user)**, 6 keputusan untuk ditanyakan: jenis sensor THT, jumlah, mux DIP/modul, tempat cetak/PTH, bentuk, tinggi pasang; batasan J1 XH 8 pin, sinyal ≤ 3,3 V, kanal mux, lubang H1/H2, outline, **tinggi TCRT5000 ±7 mm tidak muat di z 4,8 sekarang**; daftar file yang diubah sesudahnya; alat uji di halaman robot). `handover.md` + `CLAUDE.md` menunjuk ke sana.
- **Alat uji sensor di menu Lihat sensor** (user: "gaada fungsi kek rekam + - buat nguji?"): (1) **Rekam**: nilai mentah S1–S12 + posisi tiap ±0,25 s selama 5/10/30/60 s, diunduh sebagai CSV (di browser, tanpa ubah firmware); (2) **Uji kanal mux − / +**: perintah baru **`mux <0-15>|off`** menahan satu kanal mux (library `readMuxChannel()`, kanal tetap terpilih) sehingga pin S0–S3 IC mux bisa diukur multimeter; halaman menampilkan kanal, sensor (S1 = kanal 2), bit S3..S0, dan ADC (`/s` → `mx`, `mv`). Untuk mendiagnosis S7–S12 (jalur MUX_S3). Dicek Playwright dengan robot tiruan (− / + → "kanal 9 = S8 · 1001", rekam 5 s → CSV 21 baris, lebar HP 400, tanpa error); build core 2.0.17 / 4.0.0 (**90%**) tanpa warning, simulator 10/10 LULUS, Wokwi dibuat ulang. Belum dicoba di robot.
- **Sensor S7–S12 (kanan) ngawur** (laporan user, mekanik sudah lengkap). S7–S12 = kanal mux I8–I13, satu-satunya kanal dengan `MUX_S3` = HIGH → tersangka jalur S3. Dicek dari file KiCad: firmware cocok dengan PCB (GPIO32 = U1 pin 6 → J5 pin 4 → J1 pin 4 → U13 pin 13 S3; S7–S12 = U13 pin 23–18), MUX_S3 di PCB utama tanpa PTH satu jalur B.Cu **tanpa via**. Jadi bukan bug pemetaan pin firmware; dugaan: solder kaki D32 header ESP32, J5/J1 pin 4, kabel XH kabel ke-4, atau **jembatan solder U13 pin 13 (S3) ke pin 12 (GND)** di sebelahnya (S3 tertahan LOW → S7/S8 membaca I0/I1 yang mengambang, S9–S12 membaca S1–S4). Langkah cek diberikan ke user (uji jari S1 vs S9, multimeter tanpa daya). Belum ada perubahan kode.
- **Lama kalibrasi bisa dipilih** (user: 3 detik terlalu pendek). Menu Kalibrasi web punya pilihan 3/5/**10 (bawaan)**/15/20/30 detik (diingat browser), tombol mengirim `cal <ms>`; bawaan `cal` tanpa angka dan menu OLED 3 → 10 s, batas 1–60 s. Dicek Playwright (pilih 15 s → `cal 15000`, diingat sesudah reload, tanpa error); build core 2.0.17 / 4.0.0 tanpa warning, Wokwi dibuat ulang. Belum dicoba di robot.
- **Troubleshooting firmware** (permintaan user: "kata teman semua salahnya di firmware"). Temuan + perbaikan: (1) **bug kalibrasi**: dulu satu sensor gagal (beda < 100) = tidak ada yang disimpan ke NVS, `loadCalibration()` menolak seluruh data kalau satu sensor buruk, dan rute/ikut garis menolak jalan ("sensor belum dikalibrasi") → sesudah restart semua kembali ke 0/4095 sehingga hitam abu-abu arena terbaca putih. Sekarang hasil sensor yang baik **selalu disimpan**, sensor yang gagal **dimatikan** (min = max = 0, selalu terbaca 0, status "gagal" di tabel web), robot boleh jalan kalau **S6/S7 baik dan paling banyak 2 sensor mati** (`updateCalState()`); pesan "Kalibrasi GAGAL di S.. (sensor itu tidak dipakai ...)". (2) **`SENSOR_REVERSED` belum pernah dites**: kalau terbalik PID membelok menjauhi garis (tanda PID sendiri benar). Sekarang bisa dibalik tanpa ubah kode: perintah **`sensor balik|normal|terbalik`** (kunci NVS `srev` terpisah dari blob `cfg`), tombol **"Balik urutan sensor"** + petunjuk cek arah di menu Lihat sensor; kalibrasi di NVS selalu menurut urutan kanal mux sehingga tetap cocok sesudah urutan diganti. Build core 2.0.17 (69%) / 4.0.0 (89%) tanpa warning, simulator 10/10 LULUS (dibangun ulang + publish), gabungan Wokwi dibuat ulang. **Belum dicoba di robot.**
- **Lubang as velg diberi rusuk penjepit** (laporan user: velg Ø3,25 / sisi rata 1,1 masih "ngeloss", lubang D tidak pas dan velg jatuh terus). Ukuran lubang sudah bolak-balik (Ø3,1 tidak masuk 24/11, Ø3,4 dan Ø3,25 longgar), jadi cara menjepit diganti: lubang **Ø3,3**, **sisi rata 1,0** (tepat tebal as 2,5), **3 rusuk penjepit** (alas 0,9, ujung 0,3, ujung r 1,40 = jepit 0,1 mm): satu di seberang sisi rata mendorong as ke sisi rata (tidak bisa berputar), dua mendatar di kiri-kanan; rusuk tergerus saat as ditekan sehingga selisih ukuran printer ±0,1 tidak menentukan lagi. Blok uji lubang as: rusuk jepit 0,05 / 0,10 / 0,15 (1 / 2 / 3 takik), velg = lubang 2. `gen_cetak_x1.py` (`d_hole(..., rib)`, `V_BORE`, `BORE_TEST`), STL velg + blok uji dibuat ulang lewat `kicad_tanpa_pcbnew.py` (tertutup, 0 tabrakan; STL lain dikembalikan, beda hanya angka pecahan), lubang dicek dari STL (sisi rata 1,000, ujung rusuk r 1,400). README, viewer, CLAUDE.md ikut. Belum dicetak.
- **Halaman kontrol jadi menu seperti OLED** (user: robot tidak mendeteksi garis hitam maupun putih, pengaturan web kalah dari menu OLED; pilihan A). Bacaan mentah dari user: putih S1–S12 = 621/42/5/47/629/50/64/50/45/**2293**/75/42, hitam 3233–4094 di S1–S6 → sensor sehat, kontras besar, **S10 lemah**; penyebab "tidak mendeteksi" = kalibrasi belum/gagal sebagian. `WebPage.h` ditulis ulang: menu kiri (strip di HP) 1 Mulai, 2 Pilih rute, 3 Kalibrasi, 4 Lihat sensor, 5 Atur PID, 6 Warna garis, 7 Tes motor (4 tes OLED + 4 tes per roda + WASD + encoder), 8 Info, 9 Wi-Fi + Program blok, Konsol; Kalibrasi menampilkan grafik pita min–max + bacaan sekarang dan tabel min/max/beda/status (OK ≥ 1000, lemah, gagal < 100, belum); tombol Mulai mati selama belum kalibrasi. `WebUi.cpp`: `/s?cal=1` → `cmin`/`cmax`, `/i` → `rlen`. Konsol: **`rute pilih <n>`** (disimpan). Dicek Playwright dengan robot tiruan (`web_pratinjau.py`, angka kalibrasi dari data user): 11 halaman terang/gelap tanpa error, lebar HP 400 tanpa geser; build core 2.0.17 (69%) / 4.0.0 (**89%**) tanpa warning, gabungan Wokwi dibuat ulang. `firmware-uji.md` bagian 8, `handover.md`, `CLAUDE.md` ikut. **Belum dicoba di ESP32 asli.**
- **Motor kiri terbalik** (laporan user dari kemudi WASD di halaman robot: tombol S hanya roda kanan yang mundur). Halaman dicek dengan robot tiruan: S mengirim `l=-110&r=-110` (benar); tes konsol user: kanan benar, kiri `m 100 0` mundur dan `m -100 0` maju → kabel motor kiri terbalik, **`MOTOR_L_INVERT = true`** (data F1). Chip Wokwi ikut (roda kiri dibalik seperti robot asli), gabungan Wokwi dibuat ulang, simulator web dibangun ulang (10 contoh LULUS; arah tidak berubah karena hal memakai flag yang sama). Build core 2.0.17 tanpa warning. Spreadsheet checklist F1 = Sudah; `checklist-uji-data.md`, `firmware-uji.md` (tabel konstanta), `handover.md` ikut. Perlu flash ulang lalu cek `m 100 100` dan F2 (arah encoder).
- **Handover untuk sesi Claude berikutnya** (permintaan user "buatkan handover untuk claude yang lainnya catat di github semuanya"): `docs/handover.md` baru (keadaan robot 14/12, tabel link artifact + cara memperbarui dari sesi lain + cara membaca isian checklist, 9 langkah berikutnya, keputusan yang ditunggu: tombol start tanpa laptop dan batas lulus sim vs robot, cara kerja laptop/cloud/simulator, jebakan 13–14/12, kebiasaan user); `CLAUDE.md` menunjuk ke sana. `firmware/tools/cek_build_cloud.sh`: penanda `.lfm-siap` ditulis paling akhir supaya jalan yang terputus dipasang ulang (core 4 sempat gagal `{runtime.tools.ctags.path}/ctags`); dites ulang core 4 BERHASIL tanpa warning (88%). `simulasi/simulator-web/cek_halaman.cjs` (skrip Playwright yang dipakai mengecek halaman simulator) masuk repo, dites: oval finish 11,52 s, hexagon IARC 10,55 s, lebar halaman 1360/400 tanpa geser.
- **Simulator web + Blockly Tahap 1 selesai** (user: "kerjain tahap 1 sekarang biar bisa di aplikasiin ke lfm ku"), online https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY, sumber `simulasi/simulator-web/` (README). **Library firmware asli** dikompilasi zig ke WebAssembly (75 KB) + shim hardware (jam virtual 500 µs, mux/ADC → 12 QRE virtual, LEDC → motor, PCNT → encoder, NVS di memori); fungsi yang menunggu dijeda **Asyncify** (binaryen) tiap bingkai. Fisika JS: motor orde satu + kinematika diferensial, sensor dari raster 1 mm/px. 18 blok Blockly 13.5.1 (rute & garis, gerak, kontrol, suara, pengaturan), blok yang jalan menyala, teks program, contoh, catatan waktu terbaik, model motor/sensor yang bisa diubah (angka UKUR). Lintasan: oval, kotak, grid 4×4, arena IARC (perkiraan), **lintasan uji lakban** (lurus 1650 mm + T 800 mm, untuk membandingkan robot asli). `bangun.py` = compile tanpa warning → asyncify → `uji.mjs` (10 contoh LULUS, mis. rute slide grid 10,80 s / 3,0 mm dari T; uji lakban 3,37 / 5,18 / 6,75 / 2,58 s) → satu berkas `simulator.html`. Dicek Playwright: jalan sampai finish, tanpa error, terang/gelap, lebar HP tanpa geser samping.
- **Interpreter program `LfProgram`** (library, dipakai robot dan simulator; teks per baris: `pid`, `indeks`, `ikuti`, `maju`, `putar`, `belok`, `motor`, `ulangi … akhir`, …) + fungsi library `followMs`, `motorMs`, `waitMs`, `pollAbort`. Robot: perintah `prog baru|+|simpan|jalan|hapus` (`firmware/src/Program.cpp`, NVS `lfm_prog`, maks 2047 huruf, program salah ditolak dan program lama tetap), panel **Program blok** di halaman kontrol (kirim per 200 huruf lewat `/c`), JSON robot memuat `Access-Control-Allow-Origin: *` supaya `simulator.html` yang dibuka dari laptop bisa mengirim langsung. Helper `LfProgram` diberi awalan `prog` (bentrok `findWord` di gabungan Wokwi satu berkas). Dicek: core 2.0.17 (68%) dan 4.0.0 (88%) **tanpa warning** di luar U8g2, gabungan Wokwi lolos. **Belum dicoba di ESP32 asli.**
- **Checklist data + uji** (permintaan user): spreadsheet https://claude.ai/artifact/Buf3U2BRVZcPco8Ak12ip6 (privat): 27 data ukur (F1–F11 firmware, S1–S10 model simulator, R1–R6 lomba/laporan) dengan cara ambil, 34 uji dengan kriteria lulus, sheet **Robot vs simulator** (4 program uji lakban × 3 percobaan, rumus selisih, usulan batas 15% / 30 mm, belum disepakati dosen). Salinan teks `docs/checklist-uji-data.md`; `firmware-uji.md` bagian 9 (`prog`), `rencana-simulator-web.md` status ikut. Terbuka: **cara mulai program tanpa laptop** (board interface dilepas; usulan tombol BOOT GPIO0, belum diputuskan).
- **Rencana simulator web + Blockly** (user: judul menjanjikan platform Blockly; referensi video TikTok "IDLINEBOT SIMULATOR", brief dari user disimpan di `docs/referensi/simulator-web/brief-video-idlinebot.md`). Usulan Claude + pilihan user: simulator menjalankan **library firmware asli di WebAssembly** (shim sensor/encoder/PWM/jam seperti pratinjau OLED), program blok jadi daftar langkah untuk interpreter C++ yang sama di robot dan simulator, panel = halaman kontrol web, tanpa BLE; 3 tahap (MVP simulator + Blockly → editor lintasan + rekap → kirim ke robot Wi-Fi/USB + leaderboard). **Ditunda** sampai robot asli dites (pilihan user). Rencana di `docs/rencana-simulator-web.md`, CLAUDE.md ikut. Belum ada kode.

## 13/12/2026
- **Kontrol robot dari laptop lewat Wi-Fi; OLED + board interface tidak dipakai** (permintaan user sesudah tombol ATAS terbaca terus): Wi-Fi **nyala bawaan** sebagai hotspot robot **"LFM-X1"** (sandi = sandi OTA `lfmx1234`), router opsional (percobaan dibatasi 3×, tidak diulang selama ada laptop di hotspot). Halaman kontrol **http://192.168.4.1** (`firmware/src/WebUi.cpp` server HTTP kecil di atas WiFiServer tanpa String/alokasi, tidak menunggu, dilayani juga saat robot berjalan; `WebPage.h` HTML+JS tanpa CDN): STOP besar (Spasi/Esc), 12 bar sensor + posisi + cabang, kalibrasi, mulai rute / ikut garis dengan hitung mundur 3 s, kemudi manual WASD (berhenti sendiri 0,4 s sesudah perintah terakhir), encoder, PID/kecepatan/percepatan/warna + simpan, konsol (perintah serial yang sama; semua keluaran lewat `Out` di `LogOut.h` = Serial + buffer 4 KB). Library: `setButtonsEnabled()` + `setAbortCheck()` (STOP web membatalkan `maju`/`putar`/`belok`/`indeks`). Tombol board interface mati bawaan (`tombol on|off`, NVS), OLED hanya digambar kalau terdeteksi di I2C. `x1_ota` ke 192.168.4.1. Dicek: core 2.0.17 dan 4.0.0 **tanpa warning** (flash 67% / 88%), server web diuji di PC dengan WiFi tiruan (parser, escape JSON, log berpotong, STOP saat perintah menunggu), halaman diuji Playwright dengan robot tiruan `firmware/tools/web_pratinjau.py` (terang/gelap/HP, tanpa error konsol), gabungan Wokwi + pratinjau OLED dibangun ulang (layar 27 jadi "Wi-Fi hanya hotspot"). `firmware/tools/cek_build_cloud.sh` sekarang dites utuh (core 2 dan 4 BERHASIL). **Belum dicoba di ESP32 asli**; wajib `wifi off` sebelum lomba. Docs: `firmware-uji.md` bag. 7–8, CLAUDE.md.
- **Build Wi-Fi + OTA di laptop (PlatformIO)**: `pio run` env `x1` (core 2.0.17, flash 883 KB / 67,4 %), `x1_ota` (sama) dan `x1_terbaru` (core 4.0.0, 1,16 MB / 88,4 %) **lolos tanpa warning** (x1_terbaru gagal "TypeError NoneType" sekali, lolos diulang). Belum di-flash ke ESP32; pratinjau OLED belum di-publish ulang.
- **Wi-Fi + upload OTA masuk firmware utama** (permintaan user: campur dari program teman `ltm_wifi.ino`): modul baru `firmware/src/WifiOta.cpp` (mode STA ke router/hotspot, SSID/sandi di NVS `lfm_wifi` lewat serial `wifi ssid|pass`, sambung ulang otomatis, ArduinoOTA `lfm-x1.local` sandi bawaan `lfmx1234`, scan tanpa menunggu), tanpa `String`/`delay()`; sambung ulang + OTA hanya saat robot diam. Menu OLED isian ke-9 **Wi-Fi** (status/SSID/IP/sinyal, OK nyala/mati), ikon Wi-Fi di judul, layar UPDATE OTA. Perintah serial `wifi ...` (SSID/sandi boleh berspasi: `SerialCommand::rest()`, baris maks 100). Env `x1_ota` di `platformio.ini`. Wi-Fi mati bawaan, pilihan diingat sesudah restart. **Build dicek di cloud tanpa PlatformIO** (arduino-cli + core dari GitHub): core 2.0.17 dan 4.0.0 **tanpa warning**, flash 855 KB (65%) / 1,13 MB (85%) dari partisi 1,25 MB; gabungan Wokwi (`siapkan.py` + `WifiOta.cpp`) juga lolos. Pratinjau OLED dibangun ulang (27 layar, 5 baru), **belum di-publish ulang** ke artifact. Skrip `firmware/tools/cek_build_cloud.sh` (cara build tadi) belum dites utuh. Belum dicoba di ESP32 asli: urutan tes di `docs/firmware-uji.md` bagian 8.
- **Handover program untuk teman user** (tombolnya tidak terbaca di program teman): Claude Doc https://claude.ai/artifact/VrLsARNgdz8DCwj5Uau4HS berisi tangga resistor 5 tombol di GPIO34 (tabel tegangan + batas mV pull-up 10k), kode Arduino baca tombol + debounce tanpa library, daftar kesalahan umum + sketsa cek mV, tabel pin lain (OLED, buzzer, baterai ×11, TB6612 + STBY, encoder, mux sensor), cara pakai library LFM X1. Kode di dokumen belum dikompilasi (PlatformIO tidak ada di sesi cloud).
- **Ban dipotong 19 mm** (info user, menggantikan anggapan 30 mm di entri bawah): velg `W_T` → **19** (25,6 × 25,6 × 19, 5,0 g, lubang as Ø3,25), robot **117 mm** lebar, jarak tengah ban **98** (`WHEEL_TRACK_MM`, chip Wokwi, firmware-uji). Konsep v19 + STL velg dibuat ulang (tertutup, 0 tabrakan, lubang dicek 3,25 × 2,725): massa **±336 g → di bawah 350 g** (±357 berpemberat, di atas), beban depan 4,8 % / 12,0 %. README, kedua viewer, CLAUDE.md ikut. Build firmware belum (hanya konstanta).
- **Ban silikon dipotong jadi 30 mm** (info user: dipotong menyesuaikan velg 30 mm cetakan kemarin): velg `W_T` 33 → **30** (25,6 × 25,6 × 30, 7,6 g, lubang as Ø3,25 tetap), robot 145 → **139 mm** lebar, jarak tengah ban 112 → **109** (`WHEEL_TRACK_MM`, chip Wokwi, firmware-uji). Konsep v19 + STL velg dibuat ulang (tertutup, 0 tabrakan; STL lain tidak berubah): massa **±354 g** (±375 berpemberat), beban depan 4,6 % / 11,4 %. README mekanik + cetak X1, viewer cetak X1, halaman konsep v19, CLAUDE.md ikut. Build firmware belum (PlatformIO tidak ada di sesi cloud; hanya konstanta berubah).
- **Lubang as velg kebesaran** (laporan user: lubang D velg ban silikon "ngeloss banget"): Ø3,4 / sisi rata 1,2 → **Ø3,25 / sisi rata 1,1** (di antara Ø3,1 yang tidak bisa masuk 24/11 dan Ø3,4 yang longgar). Blok uji lubang as → Ø3,2 / 3,25 / 3,3. STL velg + blok uji dibuat ulang (`kicad_tanpa_pcbnew.py`), lubang dicek dari STL (3,25 × 2,725), tertutup, 0 tabrakan; STL lain tidak berubah (dikembalikan, beda hanya angka pecahan). README, viewer, CLAUDE.md ikut. Belum dicetak ulang.
- **Tombol lulus tes** (info user sesudah upload firmware 110/10 + batas pull-up 10k): kelima tombol board interface terbaca benar, termasuk BAWAH yang sebelumnya tidak terdeteksi. Pembacaan baterai belum dilaporkan.
- **Baterai terbaca 6,7 V padahal 8 V** (laporan user): R2 pembagi di PCB utama ternyata kode **103 = 10k**, bukan 12k; info user: 0805 12k habis untuk pull-up PCB sensor, jadi R4 dan R5 PCB utama juga 10k (sesuai KiCad). Firmware: `VBAT_DIVIDER` 112/12 → **110/10**; batas tombol untuk pull-up 10k (ATAS 0,30 / BAWAH 0,93 / KEMBALI 1,65 / OK 2,12 / LANJUT 2,63 V, lepas ±3,12 V terbaca ADC) → `BTN_EDGE_*` **613 / 1288 / 1886 / 2374 / 2875**. Ikut: sketch belajar-wifi 02/03, chip Wokwi + sketch wokwi-oled, README board interface / PCB utama tanpa PTH / repo, perhitungan-motor, wiring diagram (dibuat ulang), CLAUDE.md. Laporan Google Doc masih menulis 100k/12k (belum diubah). Belum dicoba di robot.

## 12/12/2026
- **Kendali Wi-Fi dari laptop** (user: "gausah lewat hp dulu, coba lewat laptop"): halaman `03_kendali_hp` diberi kendali keyboard (tahan panah/WASD = jalan, lepas/spasi = stop, B = bunyi, -/+ kecepatan, pindah jendela = stop; tombol layar ikut menyala). Dicek di Chromium headless dengan server tiruan: kirim `/motor` tiap 150 ms selama ditahan, `/stop` saat dilepas, tanpa error. README ikut. Sketch belum dicoba di ESP32 asli.
- **Wi-Fi (permintaan user "gimana nyalain wifinya")**: firmware robot belum ber-Wi-Fi; yang ada 3 sketch `firmware/belajar-wifi/`. Tiap folder sketch diberi `platformio.ini` (`src_dir = .`, saring `.pio/`, echo serial) supaya bisa di-upload dari VS Code seperti firmware robot; README ditambah cara PlatformIO, port COM tidak lagi ditulis COM6. Config dicek `pio project config`; build belum (registry PlatformIO diblok di sesi cloud). Buzzer terukur 5 MΩ = aktif, bukan penyebab restart (dugaan sebelumnya gugur); restart di log kemungkinan reset saat serial monitor dibuka.
- **Serial monitor**: `monitor_echo = yes` + filter `send_on_enter` di `platformio.ini` firmware dan uji-oled (ketikan perintah tidak kelihatan sebelumnya); dicek `pio project config`. Log user: ESP32 restart `POWERON_RESET` tepat sesudah "siap" (= saat bunyi awal `beep(80)`), lewat USB, sesudah Q1 kaki 3 disolder dari atas. Dugaan: buzzer menarik arus besar (buzzer pasif/magnetik ±16 Ω ≈ 300 mA, bukan aktif ±30 mA), tegangan USB jatuh. Diminta ukur ohm kaki buzzer. Pesan `Core dump ... check failed` dan `nvs_open failed: NOT_FOUND` wajar (belum ada pengaturan).
- **Trimpot MP1584 rusak** (laporan user: keluaran 5,8 V lalu 1,7 V sesudah disetel, trimpot sekarang berputar bebas 360°). Kode di badan "2 … 4" dibaca 204 = 200 kΩ; cocok dengan ukuran 11/12 (kaki 1–3 18,22 kΩ di papan = 200k paralel jalur ±20k lewat R4 + R5 10k). Dugaan rangkaian: R_atas = R5 10k + R6, R_bawah R4 10k → keluaran 1,6 V (R6 = 0) sampai 17,6 V (dibatasi baterai, ±5,8 V). Saran: R6 dicabut, **resistor tetap 47k di pad 1–3** (±5,36 V; 43–51k masih boleh), pad 2–3 dicek tersambung dulu, uji OUT+ dengan ESP32 dilepas. Belum dicoba user.
- **OLED gelap kalau robot dinyalakan dari baterai** (laporan user; dari USB menyala). Dugaan: ESP32 dan OLED dapat
  daya bersamaan, perintah init `oled.begin()` di `setup()` terkirim sebelum OLED siap; lewat USB tertutup karena
  serial monitor me-reset ESP32 sesudah daya stabil. `Ui.cpp`: OLED di-init ulang sekali 1 s sesudah nyala (tanpa
  menahan loop). Dicek `clang++ -fsyntax-only -Wall -Wextra` dengan shim pratinjau OLED + U8g2 dari GitHub (bersih);
  build PlatformIO belum (tidak ada di sesi cloud). Menunggu tes user.
- **ESP32 tidak nyala tanpa USB (laporan user, baterai terpasang, MP1584 terukur 5,8 V)**: dicek dari PCB utama tanpa PTH,
  +5V dari D1 ke VIN ESP32 lewat **kaki 1 D1 di F.Cu saja** → via (x −21,7; y 61,1) → B.Cu ke pin 15 U1 (README
  tanpa-pth sudah mencatat: D1 kaki 1 dan Q1 kaki 3 wajib disolder dari atas). Wiring diagram belum menyebutnya:
  catatan + cek "cabut USB, VIN ±5 V" ditambahkan di blok daya, Q1 kaki 3 di blok buzzer. Artifact wiring versi 9.
- **Velg dilebarkan 30 → 33 mm** (user: velg cetakan pertama kurang lebar dari ban; lebar ban diukur **33 mm**, listing
  menulis 30). `W_T` 33, serongan tepi dudukan 0,6 → 0,4 mm (dudukan penuh Ø25,6 sepanjang 32,2). Velg 25,6 × 25,6 ×
  33,0, 8,3 g padat. Sisi dalam ban tetap → robot **145 mm** lebar, jarak tengah ban **112** (`WHEEL_TRACK_MM`, chip
  Wokwi `TRACK_MM`, `firmware-uji.md` ikut). Massa ±359 g (±380 berpemberat), beban depan 4,5 % / 11,2 %. STL lain
  tidak berubah (dicek geometri), 0 tabrakan. Konsep v19, viewer cetak X1, README, CLAUDE.md ikut. Firmware belum
  di-build ulang (PlatformIO tidak ada di sesi cloud; hanya angka konstanta).
- **Badan lama tetap dipakai, yang dicetak baru hanya velg** (keputusan user "badannya yang lama aja ... aku print velg
  baru aja"). Dicek: perubahan ban silikon tidak mengubah STL sasis, tutup klem, rangka interface, maupun skid (posisi
  poros terhadap sasis sama, coakan roda tetap); yang berubah hanya velg dan spacer sensor (3,6 → 4,6). Dengan spacer
  lama 3,6 robot miring 0,7° ke depan (poros naik 1 mm, skid tetap di lantai): muka QRE turun 0,3–0,5 mm jadi
  ±2,6–2,8 mm dari lantai, ekor naik ±1,8 mm; tidak masalah, kalibrasi menutup bedanya. Spacer 4,6 opsional.
- **Wiring diagram diperbarui jadi panduan rakit** (permintaan user "untuk wiring diagram tolong buatin"): versi 22/10
  masih panduan gambar skematik KiCad dengan pin TB6612 lama, tombol A/B, R2 33k. Sekarang dibuat generator
  `docs/wiring-diagram-src/gen_wiring.py` (+ `gaya.css`) dari netlist PCB utama tanpa PTH dan board interface rev B,
  dengan nilai terpasang (12k, R2 pembagi 12k, R3 tombol 10k). Isi: gambaran besar + 7 blok (baterai/BMS/charger,
  daya PCB utama, driver + motor, board interface 5 tombol + OLED, buzzer, kabel J5–J1, PCB sensor), tiap blok
  dengan catatan dan cek multimeter/serial, tabel tegangan tombol, tabel kanal mux, tabel pin ESP32. Artifact
  wiring versi 8 (link sama).
- **Ø dalam ban silikon = 25 mm** (diukur user): `T_ID` 24 → 25, dudukan velg Ø25,6 × 30 (ban meregang ±2 %), velg
  7,6 g, siap dicetak (alas 2). Massa **±354 g** (±375 g berpemberat, ban ±17,3 g/buah), masih di atas 350 g; beban
  depan 4,6 % / 11,4 %. Konsep v19, viewer cetak X1, README, CLAUDE.md ikut.
- **Roda diganti ban silikon beli jadi Ø36 × 30** (listing iSeerobot dari user, pilihan user: dipakai selebar penuh,
  bukan dipotong 2 × 15). Velg cetak baru (`gen_cetak_x1.py`): dudukan polos Ø24,6 × 30 tanpa flens, jari-jari Y di
  muka luar (diskalakan), lubang D sama; ban TPU dihapus. **Ø dalam ban tidak tertulis di listing**: dipakai ±24 mm
  dari foto, harus diukur sebelum velg dicetak. Sisi dalam ban tetap → robot 115 → **139 mm** lebar, jarak tengah ban
  97 → 109; poros naik 1 mm (sasis, motor, PCB utama ikut naik, STL sama), sensor tetap ±3,1 mm dari lantai (spacer
  sensor 3,6 → 4,6). Konsep v19 dan viewer cetak X1 ikut (wheel baru, mesh v18 dinaikkan 1 mm kecuali grup sensor).
  Firmware `WHEEL_DIAMETER_MM` 36, `WHEEL_TRACK_MM` 109, `MOTOR_MAX_MM_S` 942 (juga chip Wokwi). **Massa ±356 g
  (±377 g berpemberat), di atas batas 350 g** guidebook butir C (ban silikon ±18,6 g/buah, perkiraan). 0 tabrakan,
  STL tertutup. Baut sensor M3 × 10 kini masuk mur 1,8 dari 2,6 mm.

## 11/12/2026
- **Uji OLED + tombol pertama (user)** pakai `firmware/uji-oled` lewat PCB utama: upload sempat gagal karena esptool
  butuh modul `intelhex` (dipasang ke Python PlatformIO, catatan di `docs/firmware-uji.md` bagian 0). Tombol tidak
  ditekan terbaca 3124 mV (normal, ADC mentok di atas). Sempat dilaporkan 4 tombol terbaca ATAS (penyebab tidak
  dipastikan, tidak muncul lagi); BAWAH tidak terbaca (tetap 3124 mV) padahal R2 3,9k dan R5 39k terukur benar →
  **solderan jelek**, sesudah disolder ulang terbaca. Kode uji tidak diubah.
- **Dinding belakang sasis untuk modul asli** (pilihan user: charger rebah): charger 40 × 20 rebah dengan lubang USB-C
  ke kanan (ceruk 40,4 × 20,6 × 0,8 terbuka ke sisi kanan ekor), BMS 2S 8A strip 41 × 8 × 3 (dari listing, belum
  diukur) di muka dalam di atas lubang kabel 4,5 × 4. Dinding selebar ekor sampai z 34 (dulu menyempit sampai 43,5).
  Robot 206,6 × 115 × 51,4 mm, ±316 g (±337 g berpemberat), beban tumpuan depan 4,5 → 5,1% (hidung terangkat di atas
  1,8 m/s², dulu 1,6). Sasis 43,1 g, 0 tabrakan, STL tertutup. STL dibuat di sesi cloud lewat
  `kicad_tanpa_pcbnew.py` (pembaca `.kicad_pcb` pengganti pcbnew; dicek dulu: ukuran lama menghasilkan STL yang
  sama dengan buatan laptop). README cetak X1 dan mekanik, viewer cetak X1, halaman v19 ikut. Angka laporan
  (Tabel 2.8/2.9, III.C, Gambar 2.1–2.3) belum diubah.
- **BMS diganti BMS 2S 8A** (pilihan user, foto listing): papan strip, B− dan B+ di satu ujung, BM, P−, P+ di ujung
  lain; B+ ke + sel atas, BM ke sambungan tengah, B− ke − sel bawah, charger dan robot di P+/P−. 8 A jauh di atas
  arus puncak robot (±1,5 A: 2 motor ±0,6 A asumsi + elektronik). Dari foto kemungkinan hanya proteksi tanpa
  balancing → cek tegangan tiap sel sesekali. Ukuran belum ada; dinding belakang masih ditahan.
- Charger USB-C dicek user: keluaran BAT–GND tanpa baterai **±9 V** → bukan versi 3S (12,6 V), kemungkinan 2S
  (8,4 V). Angka tanpa beban belum tentu tegangan cas: cek ulang dengan beban 1 kΩ, dan saat cas pertama ukur
  tiap sel (berhenti kalau > 4,2 V) sampai BMS 2S terpasang.
- **BMS dipastikan 3S** dari foto sisi belakang: sablon "12.6V 锂电池保护板 REV 2.0" (papan proteksi baterai lithium
  12,6 V), pad 0 / 4,2 / 8,4 / 12,6 V (4 titik = 3 sel) dan ⊕/⊖ "充电/放电" (P+/P−, cas/buang). Tidak bisa dipakai
  untuk 2 sel → beli BMS 2S (cek: pad 0 / 4,2 / 8,4 V saja, 2 IC pelindung). Ukuran asli modul dari user: BMS
  60 × 20 mm, charger 40 × 20 mm. Dinding belakang sasis belum diubah: ditunggu ukuran BMS 2S pengganti.
- **Cek modul daya dari foto user**: BMS yang dibeli ternyata **3S 20A** (label 4,2 / 8,4 / 12,6 V, 3 IC pelindung),
  tidak bisa dipakai untuk baterai 2S (sel ketiga terbaca 0 V → keluaran diputus) → perlu BMS 2S. User bilang
  dibelinya BMS 2S 20A; belum pasti, menunggu cek listing atau uji keluaran P+/P− dengan 2 sel. Charger USB-C =
  modul boost 5 V → tegangan baterai (LED CR/OK); versi 2S/3S tidak tertulis, harus dicek dengan USB tanpa baterai
  (BAT–GND ±8,4 V). Ukuran kedua modul tidak sama dengan perkiraan dinding belakang sasis (BMS 45 × 16, charger
  20 × 32 mm), menunggu ukuran asli.
- MP1584 sudah terpasang tapi belum disetel: R6 terukur 1–2 18,1 kΩ, 1–3 18,22 kΩ, 2–3 0,2 Ω (kaki 2–3 tersambung);
  perkiraan keluaran ±1–2 V kalau R6 berpasangan dengan R4/R5 10 kΩ, belum pasti → ukur tegangan sebelum ESP32 dipasang.
- **Bagian perancangan dan perhitungan laporan diperluas** (permintaan user: "dibuat serupa dengan historis chat terkait
  arm robot ... ditambahkan perhitungan untuk kelompokku"), gaya mengikuti dokumen "2.2.1 Perancangan dan
  Implementasi Mekanik Robot" di Drive: tabel parameter dengan asal nilai, rumus langkah demi langkah, rekapitulasi, dan
  catatan pendekatan statis. II.2 "A. Perhitungan rancangan" (1 tabel) diganti "A. Perancangan dan perhitungan" dengan 9
  subbagian (konfigurasi, dimensi dan massa, kecepatan dan PWM, torsi, keseimbangan dan batas percepatan, encoder,
  sensor, rangkaian dan daya, rekapitulasi), **12 tabel (2.3–2.14)** dan **3 gambar render konsep v19** (belakang,
  urai, samping; `docs/laporan/gambar/v19-*.png`, dirender Playwright dari viewer v19). Tabel/gambar sesudahnya
  dinomori ulang (Tabel 2.15–2.17, Gambar 2.4–2.6).
- Angka dihitung ulang dengan rancangan terkini: massa 0,34 kg (dengan pemberat), jarak ban 97 mm, resistor 12k, titik
  berat dari model massa konsep v19 (yG 3,2 → 8,7 mm dengan pemberat, amaks 1,6 → 4,3 m/s²). Berubah dari tabel lama:
  torsi rancangan 0,10 → 0,118 kgf·cm per roda, daya 3,1–4,1 → 3,3–4,3 W, lama pakai 3,3–6,5 → 3,1–6,0 jam.
  Asumsi yang tetap ditulis di laporan: massa belum ditimbang, PPR encoder 7 belum dikonfirmasi penjual.
- Google Doc kelompok diisi lewat `docs/laporan/gdocs_perhitungan.py` (baru: `--hapus` membuang bagian A lama +
  menomori ulang, `--sisip K` menyisipkan potongan K dari belakang ke depan), 5 potongan, tiap potongan dicek teksnya;
  tata letak dicek dari ekspor PDF (bagian baru di halaman 9–17 dari 26). .docx dibuat ulang. Daftar Isi Google Doc
  perlu diperbarui user.

## 08/12/2026
- **Laporan akhir diisi langsung ke Google Doc kelompok** (permintaan user; file .docx kelompok di-"Save as Google
  Docs" oleh user karena konektor Docs tidak bisa mengedit file Office): isi `gen_laporan.py` masuk lewat konektor
  Google Docs dalam 7 batch (lampiran, daftar pustaka, Bab III, Bab II, Bab I, ringkasan, pengesahan, sampul), 18
  halaman, 9 tabel, 8 gambar (diambil dari raw.githubusercontent repo). Teks tiap batch dicek ada di dokumen, tata
  letak dicek dari ekspor PDF. Daftar Isi belum diperbarui (harus diklik user di Google Docs).
- `gen_laporan.py` dirombak: isi laporan dipindah ke `isi(T)` dengan adapter `TemplateDocx` (hasil .docx sama persis
  dengan sebelumnya); `gdocs_laporan.py` (baru) membuat permintaan batchUpdate Google Docs dari isi yang sama
  (`--rencana` untuk daftar batch, `--batch K --kini baca.json` untuk satu batch).

## 07/12/2026
- **Resistor SMD 0805 sudah dibeli** (info user): 1k ×10, 100k ×10, 220 Ω ×20, **12k ×20**; 10k dan 33k tidak ada.
  Semua posisi 10k dipasang 12k: pull-up 12 sensor, R4 (pull-down basis buzzer), R5 (pull-up tombol); R2 pembagi
  baterai juga 12k (desain 33k). Skematik/KiCad tidak diubah (PCB sudah dicetak).
- Firmware ikut: `VBAT_DIVIDER` 112/12 (8,4 V → 0,90 V di GPIO39), batas tombol `BTN_EDGE_*` 532 / 1155 / 1740 / 2252 /
  2912 mV (tegangan tombol 0,25 / 0,81 / 1,50 / 1,98 / 2,52 V). Ikut juga: sketch belajar-wifi, chip Wokwi + sketch
  wokwi-oled, README board interface dan PCB utama tanpa PTH, `perhitungan-motor.md` (arus basis buzzer 2,54 mA), CLAUDE.md,
  README, dan draf laporan (dibuat ulang, validasi lolos). Belum dicek `pio run` (PlatformIO tidak ada di container).

## 05/12/2026
- **PCB utama tanpa PTH sudah di-request cetak ke ELMECH PCB** (info user). README utama diperbarui ke status
  05/12: tabel status per bagian (PCB sensor dan board interface sudah dicetak, PCB utama menunggu ELMECH, komponen
  yang sudah ada, tes ESP32 + OLED), daftar pekerjaan berikutnya (sambil menunggu PCB, saat PCB datang, tes, lomba dan
  dokumen PjBL), rancangan singkat, dan struktur repo.
  Info user: 1N5819, buzzer, holder 18650 sudah ada; sisa belanja tinggal resistor SMD 0805.
- **Pembagi baterai R2 33k → 10k** (0805 33k tidak ada, keputusan user): 8,4 V → 0,76 V di GPIO39, resolusi ±8 mV
  baterai. `VBAT_DIVIDER` = 110/10 di `RobotConfig.h`, sketch belajar-wifi, chip Wokwi, sketch wokwi-oled,
  perhitungan, README tanpa-pth. Nilai di KiCad tetap 33k (PCB sudah dikirim cetak). Ambang baterai tidak berubah.
- **Draf laporan akhir PjBL** (permintaan user, template `6 Laporan Project PjBL.docx` dari Drive kelompok):
  `docs/laporan/gen_laporan.py` mengisi `template-laporan-pjbl.docx` → `Laporan-PjBL-P01-Kel5.docx` (18 halaman):
  sampul (Semester Gasal 2026/2027), pengesahan, ringkasan, BAB I (tabel reverse engineering Ichiduino Pro vs LFM X1,
  diagram kendali, sasaran), BAB II (status 10 sasaran: semua BELUM TERBUKTI kecuali biaya LULUS (RAB); luaran;
  perhitungan, PCB, mekanik, firmware, Mind+, simulasi, RAB, penyimpangan), BAB III, 12 pustaka IEEE, lampiran
  (peran, foto, gambar, SOP). Isian yang belum ada datanya ditandai kuning. Temuan: firmware belum memenuhi sasaran
  7 (berhenti 1.000/1.500 ms, target ≤ 500 ms) dan sasaran 8 (baru peringatan 3,4 V/sel, belum ada pemutusan).
- **Board interface tanpa PTH dibatalkan** (info user: board interface lama yang sudah dicetak masih bisa dipakai):
  `hardware/board-interface/` dikembalikan ke versi sebelum `ca999bc` (rev B 20/11, ber-PTH, tangga R3 10k), file revisi
  tanpa PTH (kicad, Gerber, PDF cetak) dipindah ke `arsip/hardware/board-interface-tanpa-pth/`. Dicek: 6 pin J1 lama
  berimpit tepat dengan J6 PCB utama tanpa PTH, 8 lubang tidak berubah. CLAUDE.md + README tanpa-pth ikut.
- **Ketentuan cetak ELMECH PCB** (info user: jalur >= 0,5, lubang >= 0,6, jarak jalur >= 0,35, jarak polygon >= 0,8,
  PDF hitam-putih tanpa mirror, tanpa through hole): kedua papan sudah sesuai kecuali jarak pour 0,7 -> dinaikkan
  ke 0,8 (PCB utama + board interface). Waktu menyiapkan PDF ketemu via ENC_R_B di bawah plastik socket ESP32 (lolos
  audit lama): via pindah, J1 baterai geser 2,5 mm ke kiri, 4 via lain digeser keluar dari tepi plastik header; sisa via
  ML_P 0,55 mm di bawah plastik header TB6612 (lepas spacer header saat merakit). `audit.py` + cek 6/7, DRC 0 error.
  **PDF cetak baru** di `hardware/pcb-utama/tanpa-pth/jadi/pdf-cetak/` dan `hardware/board-interface/pdf-cetak/`,
  Gerber + render diekspor ulang.
- **Semua file kerja user diunggah ke GitHub** (permintaan user, supaya Claude Code di app bisa membaca): folder
  `Gerber PCB X1/`, `GERBER PCB X2/`, `PDF CETAK/`, `PCB X1/` + zip-nya (versi 20–21/11), Gerber board interface
  04/12 dan Gerber LFM X2 di folder proyek, `pcb-utama.step`, `firmware/uji-oled/` (tes OLED 04/12), dan perubahan
  user yang belum di-commit (file KiCad lfm-x2, ltm-main, sensor-garis, `simulasi/lfm_control.py`).
- **Audit ulang** (permintaan user, sesudah perbaikan SW1/H3): PCB utama tanpa PTH `audit.py` tidak ada masalah, DRC
  0 error / 0 unconnected, ERC 0, netlist 32/33 (GND U2 11/16 disengaja), **21/21 sinyal ESP32 di PCB = `Pins.h`**,
  Gerber + bor di `jadi/gerber/` sama dengan papan (diekspor ulang lalu dibandingkan). Board interface DRC 0, Gerber
  `hardware/board-interface/*.gbr` sama dengan papan, pin J1 berimpit tepat dengan J6 PCB utama. Urutan J5 = J1 sensor.
  Ambang tombol firmware cocok dengan tangga R3 10k. Tidak ada file papan yang diubah. Catatan: folder milik user
  `Gerber PCB X1/` dan `PDF CETAK/` masih versi 20–21/11. **PCB sensor sudah dicetak dengan PTH (info user), tidak
  diubah**; temuan J1 sensor (5 kaki hanya di F.Cu) tidak berlaku karena papannya ber-PTH.
- **Audit PCB utama tanpa PTH sebelum cetak** (permintaan user "pastikan semua jalur sudah terverifikasi dan aman",
  `skrip/audit.py` baru): DRC 0 error / 0 unconnected, ERC 0, netlist 32/33 net sama persis (GND beda hanya pad U2
  11/16 yang sengaja dihapus), DRC ulang tanpa aturan kelonggaran: semua 26 "pelanggaran" F.Cu ternyata jalur ke lubang
  tanpa tembaga (terdekat 0,476 mm, aman), tembaga-tembaga ≥ 0,7 mm, tidak ada pad tertutup badan yang disambung di
  F.Cu. Dua temuan diperbaiki:
  - **SW1 belum dibenerin** (masih CK OS102011MA1Q, kaki 2,0 mm): diganti footprint baru **MSK-12D19 3 kaki 2,5 mm**
    (jarak dikonfirmasi user, listing toko juga 2,5 mm), tanpa lubang penahan, pad 1,6 × 2,6 mm, di pustaka `ltm`.
  - Via VBAT 2,17 mm dari pusat lubang H3, tertindih boss sasis r 3,5 / kaki rangka interface: dipindah ke
    (171,25; 120,9). Via tetap 51. Gerber + bor + render `jadi/` diekspor ulang (lubang 143 → 141).
- **Firmware ikut pin TB6612 PCB tanpa PTH** (jawaban user): `Pins.h` PWMA 15, AIN1 4, AIN2 2, PWMB 18, BIN1 17,
  BIN2 5, STBY 16; sketch belajar Wi-Fi 02/03 dan diagram + README Wokwi ikut. Lolos build core 2.0.17 dan 4.0.0.
  PCB utama versi PTH (`hardware/pcb-utama/`) masih pin lama + footprint SW1 lama.
- **PCB utama tanpa PTH selesai dirouting** (`hardware/pcb-utama/tanpa-pth/jadi/`): R1–R5 diganti **SMD 0805 di sisi
  bawah** dekat pin tujuannya (usul user; C1, C2, Q1, D1 tetap THT), cincin F.Cu pad THT tertutup dibuang (jalur F.Cu
  lewat di antara kaki header, 0,45 mm dari tepi lubang), AUX diputus (pin 6 board interface memang kosong). Router
  `x2_cari.py` VIA_COST 8/12/16 → 70/62/56 via, dipakai 16: **DRC 0 error / 0 unconnected, ERC 0, 51 via** sesudah via
  berimpit digabung; netlist dicocokkan pin per pin (32 net sama). Gerber + bor + render di `jadi/`. Skrip baru
  `skrip/r_smd.py`, `npth_cincin.py`, `npth_lubang.py`. Catatan: run pertama salah (pad 5 resistor menumpuk karena
  salinan footprint SWIG), diulang. **Belum**: pin TB6612 versi ini (PWMA 15, AIN1 4, AIN2 2, STBY 16, BIN1 17,
  BIN2 5, PWMB 18) belum dipindah ke `Pins.h`/belajar-wifi/Wokwi; jarak 0,45 mm tembaga-lubang belum dicek ke tempat
  cetak; beli R 0805 100k, 33k, 1k (10k sudah ada di daftar belanja).

## 04/12/2026
- Resistor 8,2k / 18k / 39k sudah didapat (info user): board interface kembali ke **nilai asli** (R3 8,2k, R4 18k, R5 39k);
  batas `BTN_EDGE_*` kembali 615/1210/1805/2375/2965 mV, chip Wokwi dan README board interface ikut.
- Ternyata 8,2k tidak ada: **R3 Kembali = 10k** (1,65 V), lainnya asli; batas DOWN 1290, BACK 1885 mV (celah min 0,47 V).
- **Tes pertama hardware X1 (user)**: ESP32-D0WD-V3 (rev 3.1, COM6, Arduino core 3.3.12) + OLED 0,96" di breadboard
  (SDA 21, SCL 22, 3V3): sketch tes U8g2 jalan, **OLED SSD1306 terbaca di 0x3C** dan tampil. Upload gagal "Wrong boot
  mode" tanpa menahan tombol BOOT (auto-reset tidak jalan); solusi tahan BOOT saat Connecting, atau 10 µF EN-GND.
- **Sasis cetak X1 untuk holder 2× 18650 + charger/BMS + kantong pemberat** (permintaan user "oke ayo selesaikan
  semuanya"; pilihan lewat AskUserQuestion: charger/BMS di dinding belakang, ukuran modul pakai perkiraan dulu, hidung
  terangkat diatasi keduanya). `gen_cetak_x1.py`: ekor sasis ke y −72,2, bibir holder + 2 lubang M3 × 6 kepala benam +
  2 celah strap, rim tepi dibuang di daerah holder (sebelumnya menabrak sudut holder), **dinding belakang** 2,8 mm
  (BMS 45 × 16 × 4 di muka dalam, charger USB-C 20 × 32 × 5,2 di ceruk muka luar, lubang USB-C ke atas, lubang kabel),
  **2 kantong pemberat terbuka** di hidung (dalam 14,5 × 16,1 × 13,5, muat 2 mur M8 per kantong). Sasis 44,9 g padat,
  0 tabrakan, STL tertutup. Viewer cetak X1 dan halaman/README diperbarui.
- **Konsep v19** memakai konstanta + fungsi sasis dari `gen_cetak_x1.py` (satu sumber), memodelkan BMS, charger,
  kabel, dan dinding. Robot 207,6 × 115 × 51,4 mm, ±318 g; beban tumpuan depan ±4,5% (hidung naik > ±1,6 m/s²); dengan
  4 mur M8 ±339 g, ±12%, ±4,3 m/s². Artifact konsep v19 diperbarui.
- **Firmware: batas percepatan maju** `Config::ACCEL_MAX_MM_S2` = 800 mm/s² lewat `driveBase()` di `follow()`, maju
  lurus rute, dan `forwardMm()`; `motor()` langsung tidak dibatasi (blok Mind+ motor). Perintah serial `acc`, ikut
  `simpan` ke NVS (struct Settings berubah → setelan NVS lama kembali ke default sekali). Lolos build core 2.0.17 dan
  4.0.0 tanpa warning (`-Wall -Wextra`), pratinjau OLED dikompilasi ulang (layar sama). `docs/firmware-uji.md` bagian 4
  + tabel konstanta, `docs/panduan-blok.md` ikut. Belum dites di robot.
- Berkas `konsep-v19.patch` (sisa sesi cloud, isinya sudah di commit 25eca9c) dihapus.
- **Revisi tanpa PTH** (tempat cetak di Surabaya tidak bisa PTH, permintaan user): kaki THT yang tertutup badan
  komponen hanya disambung di B.Cu, via 1,8 / 0,8 = kawat solder atas-bawah, via tidak di bawah badan komponen (boleh di
  bawah badan modul). Alat baru `hardware/tools/autoroute/npth_*.py` + `VIA_D/VIA_DRILL/POUR_LAPIS` di `x2_router.py`.
  **Board interface selesai: 0 via**, semua jalur B.Cu, J1 dibalik ke sisi atas (pin tidak bergeser), pour GND hanya
  B.Cu, DRC 0 / parity 0; Gerber + render baru di folder proyek (`Gerber PCB X1/` milik user belum diganti).
  **PCB utama belum berhasil**: lebih dari 10 percobaan router (urutan kendali TB6612 diubah, pad tak terpakai dihapus,
  D1 dipindah, MUX dibalik, via boleh di bawah modul) tetap ±30 tabrakan, karena jarak 0,7 tidak muat di antara kaki
  2,54 mm dan J6 duduk di antara pin MUX ESP32 dan J5. File kerja + analisis + pilihan lanjutan disimpan di
  `hardware/pcb-utama/tanpa-pth/`; firmware tetap memakai pin lama. Catatan: 4 router paralel menghabiskan RAM dan
  pagefile memenuhi disk C: (sembuh sesudah restart).

## 03/12/2026
- **Konsep v19: holder 2× 18650** (komentar user di artifact konsep v18 "aku jadinya pake baterai 18650 dengan
  holder"; `mechanical/konsep-v19/`, artifact v18 diperbarui ke v19). Holder 76 × 42 × 20 mm dimundurkan supaya lepas
  dari ban, ekor skid plate +21 mm: 195 × 115 × 51 mm, ±295 g, beban caster ±11% (risiko hidung terangkat saat
  akselerasi). Sasis cetak X1 belum diubah.
- Barang datang (info user): QRE1113GR ×12, CD74HC4067M, motor N20 ×2, OLED, TB6612, MP1584, 2× 18650,
  modul charger, BMS (kemungkinan). Sisa belanja: R SMD 0805 220/10k, elco 100 µF, 1N5819, S8050, buzzer, JST XH 2/8 pin,
  holder 2× 18650, timah/flux, kabel, baut M2/M3. Catatan: sasis cetak X1 dirancang untuk pack 14500 2S, bukan 2× 18650.

## 02/12/2026
- **PCB sensor X1 rev D: via 72 → 34** (permintaan user "PCB sensor tolong diaudit ulang, via diminimalisir").
  Audit rev C: 24 via wajib (QRE di B.Cu, resistor di F.Cu), 48 sisanya karena lajur S di F.Cu memotong rel
  +5V/+3V3. Pilihan user: R10k dipindah supaya lajur S tidak menyeberang rel; dikerjakan dengan menggeser tiap R10k
  3,3 mm ke belakang sensornya (lebih ringan dari mengumpulkannya di dekat mux, prinsip sama). C1 pindah ke antara U13
  dan J1. QRE, R220, U13, J1, outline tetap. Routing ulang dengan router sendiri (opsi baru `LAPIS` di `x2_cari.py`,
  langkah di `hardware/tools/autoroute/README.md`), ujung kanan U12 dirouting tangan seperti rev C. 475 segmen, 34
  via, DRC 0 error / 0 unconnected / parity 0. Salinan + render di `hardware/sensor-garis/revisi/rev-d/`, gerber +
  drill di folder proyek diekspor ulang. `hardware/Gerber PCB X1/`, zip, `PDF CETAK/`, dan `hardware/PCB X1/` (milik
  user) belum diubah.

## 01/12/2026
- ESP32 X1 terbaca di laptop (COM6, CH340). Daftar tes yang bisa jalan per tahap perakitan (hanya USB, board
  interface + OLED, encoder, TB6612 + baterai) diberikan ke user dari `docs/firmware-uji.md` + skematik PCB utama.
- **Pratinjau layar OLED** (`simulasi/oled-pratinjau/`, karena user belum tahu tampilan layar yang harus disetujui):
  `Ui.cpp` + `Routes.cpp` + `LfRoute.cpp` asli + U8g2 dikompilasi ke WebAssembly (zig) dengan robot tiruan, halaman
  interaktif 5 tombol + galeri 22 layar https://claude.ai/artifact/5214jvQaMXbjTbSZEzdqfG, PNG di `gambar/`.
  Temuan: layar Selesai "Selesai: berhenti di tujuan" terpotong (27 huruf, muat 25).
- **Perbaikan layar Selesai** (`Ui.cpp`, disetujui user): awalan "Selesai:" / "Gagal:" dibuang (judul sudah
  SELESAI / BERHENTI), pesan yang masih kepanjangan pakai font 4x6, baris dinaikkan supaya ekor huruf tidak tertutup
  footer. Lolos build core 2.0.17 dan 4.0.0 tanpa warning; pratinjau OLED versi 2 dipublish.
- **Belajar Wi-Fi dengan Arduino IDE** (`firmware/belajar-wifi/`, permintaan user: mau belajar sambil ngoding di
  Arduino IDE): 3 sketch bertahap dengan pin X1: `01_halo_wifi` (hotspot LFM-X1 + halaman), `02_data_robot` (HP
  menampilkan baterai, tombol, encoder, 12 sensor lewat fetch JSON), `03_kendali_hp` (tes motor/buzzer dari HP,
  pengaman deadman 400 ms, LEDC dibungkus untuk core 2/3). README: setup Arduino IDE, konsep, latihan, aturan lomba
  (Wi-Fi hanya untuk latihan). Lolos `pio ci` core 2.0.17 dan 4.0.0 tanpa warning; belum dicoba di ESP32.

## 30/11/2026
- **Tangga tombol board interface pakai resistor yang ada** (8,2k/18k/39k tidak ada di toko): R3 Kembali 10k (1,65 V),
  R4 OK 33k // 33k = 16,5k ditumpuk paralel (2,05 V), R5 Lanjut 33k (2,53 V); R1 1k, R2 3,9k tetap. Dipilih dari
  semua kombinasi nilai yang ada (celah tegangan terdekat 0,40 V; desain asli 0,51 V; 100k ditolak karena 3,0 V terlalu
  dekat 3,3 V lepas). Batas `BTN_EDGE_*` di `RobotConfig.h` jadi 615/1290/1850/2295/2915 mV, tegangan chip Wokwi dan
  README board interface ikut.
- Belanja offline (toko, info user): resistor THT 10k/1k/100k/33k/3,9k (10 pcs per nilai), kapasitor 100 nF THT ×5 dan
  SMD 0805 ×10, tombol 6×6×5 4 kaki ×10, saklar geser **MSK-12D19 3 kaki** ×3, header female/male 1×40 ×2. Belum dapat:
  resistor SMD 0805 220 Ω/10k (sensor), THT 8,2k/18k/39k (tangga tombol), elco 100 µF, 1N5819, S8050, buzzer, JST XH.
- **SW1 PCB utama X1 (sudah dicetak, info user)**: footprint CK OS102011MA1Q = 3 kaki listrik jarak **2,0 mm** (1 BAT+,
  2 VBAT, 3 tidak tersambung) + 2 lubang penahan; MSK-12D19 kemungkinan 2,5 mm (MSK-12D18 = 2,5 mm di LCSC; belum
  diukur). Dipasang dengan kaki ujung ditekuk ke lubang 1 (kaki 3 boleh dipotong) + lem, atau kabel. Footprint dipilih
  Claude 22/10 tanpa cek barang lokal; **revisi PCB berikutnya: ganti footprint SW1 sesuai MSK-12D19**.

## 28/11/2026
- **Program robot LFM X1 ditulis semua** (permintaan user, deadline ±2 minggu; jawaban user: firmware lengkap + blok
  Mind+, barang belum ada, tulis M0–M5 sekaligus, Mind+ V2). Semua **lolos build tanpa warning** di Arduino-ESP32 core
  2.0.17 (env `x1`) dan 4.0.0 (env `x1_terbaru`); **belum ada yang dites di robot**.
  - M0–M5 (`firmware/`): `Pins.h` + `platformio.ini` ke ESP32 DevKit X1, baca 12 sensor lewat mux, kalibrasi min/max
    ke NVS, posisi −1000..+1000 dari koordinat busur rev B, PID `follow()` 1 kHz, motor TB6612 20 kHz + kompensasi
    tegangan, encoder PCNT, persimpangan/cabang, 5 tombol tangga resistor, buzzer, baterai + peringatan lemah.
  - Path planning per indeks (`LfRoute.cpp`, port `Controller` simulasi): pemicu persimpangan/kiri/kanan/kiri+kanan/
    ujung/langsung, aksi lurus/kiri/kanan/putar balik/berhenti, belok diukur encoder lalu dikunci sensor, maju mm,
    putar derajat, rute terpendek grid (Dijkstra, belok paling sedikit).
  - Program bawaan: menu OLED dari simulasi Wokwi (pilih rute, kalibrasi, lihat sensor, atur PID, tes motor, info),
    perintah serial untuk tes, 5 contoh rute (termasuk rute slide 8 yang lulus CoppeliaSim).
  - `docs/firmware-uji.md`: urutan tes di robot untuk Merv + daftar konstanta yang harus diukur (arah motor/encoder,
    PPR encoder, diameter roda, jarak roda, tegangan baterai, tombol).
  - M6 `mindplus-ext/`: extension **Mind+ V2** 29 blok bahasa Indonesia, format dari builder + dokumentasi resmi
    DFRobot; `build.js` menyalin library dari `firmware/lib`. Build lewat builder ditolak pengaman Claude Code di
    laptop → dijalankan user. Belum dicoba di Mind+.
  - M7: 4 contoh program blok (`mindplus-ext/contoh/`, dibuat dari `func.js` dan dicek kompilasi) + `docs/panduan-blok.md`.
- **Simulasi firmware asli di Wokwi** (`simulasi/wokwi-firmware/`, permintaan user): `siapkan.py` menggabung seluruh
  firmware jadi `firmware.cpp` untuk wokwi.com (lolos kompilasi core 2.0.17 dan 4.0.0), custom chip `robot-lfm`
  meniru tangga resistor tombol, baterai, mux + 12 sensor, TB6612 + motor + encoder PCNT di arena grid 4 × 4 (ada
  layar arena di chip). Belum dicoba di wokwi.com.

## 25/11/2026
- Pertanyaan user soal "bolong-bolong seperti jalur PCB" di sasis X1: itu kantong buntu 1 mm dari atas untuk ekor kaki
  THT PCB utama (PCB hanya 3 mm di atas sasis); dicek dari STL, bawah sasis rata, yang tembus hanya lubang baut,
  kantong mur, dan celah strap. User awalnya memilih dicetak apa adanya, lalu minta **"dibuat kosong aja jadi nggak
  usah ngikut jalur"** → kantong per kaki diganti satu kantong polos simetris (selubung cembung pad PTH + cerminnya
  + 1 mm, lantai tetap 1,0 mm, boss PCB utama tetap). Bawah tetap rata, 0 tabrakan, kaki THT ke dinding kantong
  0,6 → 0,9 mm, sasis 33,6 → 29,8 g. README, viewer, CLAUDE.md ikut.

## 24/11/2026
- **LFM X1: toleransi velg + ban dinaikkan** (hasil cetak pertama user: lubang untuk as motor tidak bisa masuk dan
  terlalu sesak, ban TPU tidak bisa dipasang ke velg). Lubang D velg Ø3,1 / sisi rata 1,05 → **Ø3,4 / sisi rata
  1,2** (kelonggaran nominal 0,05 → 0,2), mulut lubang diserong 0,8 mm. Ban: Ø dalam 27,6 → **28,0** (sama dengan
  dudukan), flens dalam tegak Ø29,6 → landai Ø28,2 / 28,5 / 28,8; regangan saat dipasang 7 % → 2,9 %. Blok uji lubang
  diganti Ø3,3 / 3,4 / 3,5. STL dibuat ulang (semua tertutup, 0 tabrakan), README, viewer, CLAUDE.md ikut.

## 23/11/2026
- **Simulasi Wokwi tampilan OLED + menu + 5 tombol** (`simulasi/wokwi-oled/`, permintaan user): `sketch.ino` (U8g2,
  tanpa `delay()`/`String`), `diagram.json` (ESP32 DevKit C V4 + SSD1306 SDA 21/SCL 22 + 5 tombol GPIO 32/33/25/26/27 +
  potensiometer baterai di GPIO39), `libraries.txt`, langkah di README. Usulan layar: layar utama (baterai, rute,
  kecepatan, kalibrasi, bar 12 sensor), menu 8 item (Mulai, Pilih rute, Kalibrasi, Lihat sensor, Atur PID, Warna garis,
  Tes motor, Info), hitung mundur, berjalan per indeks, selesai. Wokwi tidak bisa mensimulasikan tangga resistor
  (resistor hanya pull-up/down), jadi di simulasi tiap tombol ke GPIO sendiri; kode tangga GPIO34 untuk robot asli
  ada di balik `#define SIMULASI 0`. Belum di-compile (tidak ada toolchain di laptop), dites user di wokwi.com.

## 22/11/2026
- **LFM X1: file 3D badan siap cetak** (permintaan user "siapkan file 3d aku mau print untuk badannya"; jawaban user:
  X1, sasis + dudukan motor/baterai + rangka interface + velg, barang belum dibeli). Printer user = Bambu Lab A1
  (dari profil Bambu Studio). Generator baru `mechanical/cetak-x1/gen_cetak_x1.py` membaca lubang dan kaki THT
  langsung dari KiCad (PCB utama, PCB sensor rev C, board interface rev B) dan membangun 10 STL tertutup rapat tanpa
  support: sasis (skid plate 2 mm + bibir, alur motor + ganjal gearbox, boss PCB utama kepala benam, kantong pack +
  2 celah strap, jendela kaki THT/encoder), tutup klem kanan/kiri (2 × M3 × 16), rangka interface (boss depan
  dipapas di atas tepi ESP32), velg Ø34 × 18 (lubang D 3,1 sedalam 8 mm) + ban TPU, skid sensor + 2 spacer 3,6 mm,
  potongan uji dudukan motor dan blok 3 lubang D. Total 65 g padat. Cek: 0 tabrakan terhadap mesh konsep v18 + KiCad,
  kaki THT ke plastik 0,6 mm, steker J1 sensor ke hidung 1,6 mm.
- Beda dari konsep v18: klem cincin tertutup (motor tidak bisa masuk karena encoder lebih besar) → alur terbuka +
  tutup berbaut; ekor sasis −43 → −47,5 untuk celah strap; tumpuan depan sementara skid cetak di bawah H1/H2 PCB
  sensor karena ball caster RAB belum punya ukuran (menunggu keputusan user).
- Viewer (rakitan, sorot cetak, susunan 3 alas A1) + setelan slicer, baut, urutan rakit:
  https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw. README `mechanical/cetak-x1/`, `mechanical/README.md`, CLAUDE.md.
- **Velg X1 diganti gaya jari-jari Y** (permintaan user: "ganti macam gini ... lebih keren", foto velg forged 5 jari-jari bercabang): 5 batang dari hub bercabang dua ke rim, lengan ramping 1,25 mm di bibir, jendela tembus, 5 lubang baut hias + cekungan tutup tengah; logo merek tidak ditiru. Dibandingkan berdampingan dengan foto sebelum dikirim. Lubang D, flens, ban TPU tetap; 5,4 g padat, STL tertutup, viewer versi 2.
- **Bawah sasis X1 dibuat rata** (permintaan user "sasi bikin bawahnya flat aja gapapa"). Jendela tembus di bawah kaki
  THT PCB utama dan piringan encoder diganti kantong buntu dari atas (lantai 1,0 mm dan 0,6 mm). Muka bawah tinggal
  lubang baut, kantong mur/kepala benam, dan 2 celah strap (dicek dengan potongan STL di z 0,3). Celah: ekor kaki THT
  ke lantai 1,0 mm, PCB encoder (model r 6,2) ke lantai 0,2 mm (dicek di potongan uji dudukan motor). Sasis 33,6 g
  padat, 0 tabrakan, STL tertutup, viewer versi 3.

## 21/11/2026
- **LFM X1: peringatan leher pour GND < 0,5 mm dirapikan** (permintaan user "RAPIKAN"; X2 tidak disentuh). Letak leher
  dicari dari bentuk tembaga GND karena laporan DRC hanya menyebut pojok zone:
  - **PCB utama**: leher F.Cu antara jalur BIN2 dan pad U1.30 (0,47 mm) dan B.Cu antara pad C1 VBAT dan C1 GND
    (0,47 mm) cuma ujung pour buntu, jadi dipotong dengan rule area kecil "potong leher GND". Pour yang hilang 1,2 dan
    0,2 mm².
  - **PCB sensor rev C**: leher B.Cu antara jalur +5V dan via S8 (0,46 mm). Kalau dipotong, pour 8 mm² di baliknya ikut
    hilang, jadi via S8 digeser 0,1 mm ke kanan. Salinan `revisi/rev-c/` ikut.
  - DRC: sensor dan PCB utama 0 error / 0 unconnected, warning tinggal footprint U13 / SW1 (disengaja); parity PCB utama
    masih 10 (nama net, hilang dengan F8). Gerber + drill + PDF cetak kedua papan diekspor ulang, kedua zip dibuat ulang.

## 20/11/2026
- **LFM X1 dirouting ulang untuk aturan cetak baru: jalur min 0,5 mm, clearance 0,7 mm** (info user; permintaan "reroute
  semua pcb untuk lfm X1"). Router sendiri `hardware/tools/autoroute/` (setelan `W_MIN`, `GESER`, `POUR_CLR` baru;
  `x2_benih.py` memindah hasil lama ke ekspor baru). Hasil, semua DRC 0 error / 0 unconnected:
  - **Board interface**: rute ulang penuh, parity 0.
  - **PCB utama**: outline dan tata letak tetap, GND dirouting sebagai jalur (pour saja pecah jadi 7 pulau),
    VBAT/BAT+ 0,8 mm, motor 0,6 mm, pad SW1 kaki 1–3 dipersempit 1,3 mm, pad GND J1 baterai penuh ke pour, satu via GND
    yang bertumpuk dengan lubang U3 dibuang. 644 segmen, 57 via. Parity 10 = nama net otomatis sesudah skematik
    diedit user 19/11 (netlist sama persis), hilang dengan F8.
  - **PCB sensor rev C**: pita busur ditebalkan ke belakang (izin user: bentuk boleh diubah asal tetap jangkar),
    U13/C1/J1 mundur 2,5 mm, 24 resistor ke F.Cu, pad U13 0,5 mm, GND dirouting sebagai jalur (pour saja 16 kelompok),
    pad GND J1 penuh ke pour, H1/H2 "board only". 725 segmen, 72 via, parity 0. Riwayat di `sensor-garis/REVISI.md`.
  - Gerber + drill tiap papan diekspor ulang (folder proyek, `hardware/Gerber PCB X1/<papan>/` + zip; zip lama hanya
    berisi `.gbrjob`), PDF cetak multipage di `hardware/PDF CETAK/` + zip. `docs/aturan-cetak-pcb.md` diberi bagian
    aturan 20/11.

## 17/11/2026
- **LFM X2: tombol BOOT (SW2) pindah ke sisi atas papan utama** (permintaan user), posisi sama (kiri belakang, di luar
  papan antarmuka). IO0/+5V dirouting ulang; GND J5 (jalur balik motor) sempat terkurung jalur VBAT/EN/+3V3, jadi diberi
  jalur tetap 1,0 mm + 2 via ke pour kiri belakang (`x2_vbat_utama.json`). DRC utama 0 error / 0 unconnected / parity
  0, GND 1 kelompok, rakitan tanpa tabrakan baru.
- **LFM X2 ikut aturan SPECTRA pcb** (jawaban chat user ke tempat cetak): lubang min 0,7 / pad 1,2, slot min 1 mm,
  jarak aman 0,3. Semua via keempat papan bor 0,6 → 0,7 (pad 1,3 tetap), slot kaki pelindung USB-C 0,6 → 1,0 (pad
  1,5), pasak USB-C 0,65 → 0,7; aturan DRC di `.kicad_pro`, generator, dan router ikut. DRC keempat papan tetap 0
  error / 0 unconnected / parity 0. Celah pad USB-C 0,2 mm dibiarkan (keputusan user: terima risiko).
- **LFM X2: keempat papan selesai dirouting** (permintaan user 16/11: "PAKE QRE ... ROUTING SEMUA PCB SEKARANG").
  Sensor X2 = 12× QRE1113GR, ESP32 membujur di tengah (antena depan), kabel sensor JST XH 8. Router sendiri
  (`hardware/tools/autoroute/x2_router.py` + `x2_cari.py`). Hasil: **utama, antarmuka, driver, sensor ERC 0, DRC 0
  error / 0 unconnected / parity 0**, GND tiap papan 1 kelompok, `cek_net_x2.py` semua cocok. Utama 601 segmen / 83
  via, antarmuka 155 / 13, driver 306 / 38, sensor 361 / 51.
- Pin X2 disusun ulang untuk routing (BUZ ke IO27, urutan J4 berubah, R17 dihapus; tabel di README X2).
- Papan utama: jalur tetap sebelum router (`x2_vbat_utama.json`: VBAT + GND XT30 1,0 mm; `x2_fanout_utama.json` dari
  `x2_fanout_utama.py`: fanout deret kanan ESP32, lajur MUX ke J3, GND USB-C/R CC/CH340C; `x2_sambungan_utama.json`:
  2 sambungan ratsnest diganti). `ekspor` memakai pulau jalur tetap sebagai ujung sambungan. Tata letak diubah demi
  routing: buck dirapikan, C11 ke belakang U2, R3 dan C14 diputar, MUX_SIG belok di y 64,6, R10/R11 tegak dengan GND
  ke kaki SH USB-C.
- Rakitan X2 dibuat ulang dari papan baru (cek skid ke QRE U6/U7 2,0 mm), viewer dipublikasi ulang
  (https://claude.ai/artifact/NV6wvHKBGvuGv3AQEQm5ZU). Driver J2/J3 siku masih menumpuk motor (saran: B6B tegak).

## 16/11/2026
- **LFM X2: viewer rakitan + usulan bagian cetak 3D** (permintaan user: visualisasi X2 sekaligus bagian yang akan
  dicetak). `mechanical/lfm-x2/gen_rakitan_x2.py` mengekspor keempat papan dari KiCad, menumpuknya di tinggi README
  X2, menambah motor/roda v16, OLED, LiPo contoh, baut, kabel FFC/encoder, dan merancang 3 bagian cetak (belum
  disetujui): **rangka motor** (klem gearbox + tiang 11 mm di telinga, 9,8 g padat), **dudukan baterai** (sekaligus
  tutup klem, strap velcro, 9,5 g), **skid depan** (kubah 4,5 mm, 0,2 g). STL tertutup rapat di `stl/`, tanpa
  support. Cek: bagian cetak tidak menabrak apa pun; temuan lain: J2/J3 driver versi siku (file 09:40) menumpuk
  dengan motor N20 + PCB encoder. Viewer https://claude.ai/artifact/NV6wvHKBGvuGv3AQEQm5ZU (rakitan, urai, alas cetak).
- **LFM X2: papan utama selesai dirouting** (permintaan user: hasil routing user jelek, minta dilanjutkan "se simpel
  dan se safe spacing mungkin"). FreeRouting 2.1 tidak pernah menulis SES di papan ini, jadi dibuat router sendiri
  di `hardware/tools/autoroute/`: `x2_router.py` (python KiCad: fanout USB-C, ekspor, pasang, pour, via jahit, cari
  GND terpisah) + `x2_cari.py` (python sistem: grid 0,1 mm dua layer, A* + PathFinder, bongkar lokal). Jarak ≥ 0,3 mm
  (diutamakan 0,4), pour 0,5 mm; VBAT 1,0, BUCK_SW 0,8, +5V/VBUS 0,6, +3V3/GND 0,5, sinyal 0,3 mm. Hasil: 769 segmen,
  111 via, GND pour dua sisi (SMD penuh, THT thermal) + jalur GND untuk pulau yang terputus. DRC dengan parity:
  **0 error, 0 unconnected, parity 0**; peringatan hanya celah USB-C J2 (30) dan 4 footprint beda pustaka (disengaja).
  Untuk memberi ruang: R10/R11 pindah ke sisi atas, C3/C4, deret 0805 depan ESP32, R15 digeser; rule area
  "Bawah ESP32" + aturan `usb_c_fanout_0,2` dan `thermal_satu_jari`. Render 3D dan peta rakit utama diperbarui;
  README X2, README autoroute, CLAUDE.md ikut. Antarmuka, driver, sensor tetap dirouting user.

## 15/11/2026
- **LFM X2: saklar daya tetap saklar geser** (keputusan user). Opsi tombol tactile ber-LED butuh soft latch lewat
  ESP32 (GPIO27 + dioda, bisa mati otomatis saat LiPo lemah) atau tombol self-lock panel 12 mm; tidak dipakai.
  Papan tidak berubah, hanya dicatat di README X2.
- **LFM X2: konektor LiPo jadi XT30 (keputusan user).** J1 papan utama JST XH → XT30PW-M jantan siku (pack XT30
  betina). Polaritas dari gambar AMASS + konvensi XT (sisi rata = +): pin 1 = GND, pin 2 = BAT+, sama dengan tanda
  +/− footprint KiCad. XT30 di kanan belakang atas, mulut ke baterai 0,55 mm melewati tepi; Q1 digeser ke y 28, D3
  ke y 37, LED1/R9 ke kanan. Garis silk badan ke Fab (tanda +/− tetap), model 3D kotak sendiri
  (`lfm-x2.3dshapes/`, STEP XT30 tidak terpasang). Skematik utama ERC 0, `cek_net_x2.py` cocok, DRC 0 error
  (selain belum dirouting), cek tumpuk tetap segaris. Render, gambar susunan, peta rakit utama diperbarui.
- **LFM X2: sisa proyek rev A dibersihkan + cek harga komponen baru.** Sesudah user menutup proyek lama, KiCad
  menulis ulang `lfm-x2.kicad_pro` + `lfm-x2-backups/` di folder X2 (isi backup = file rev B sekarang, tanpa
  jalur); keduanya dihapus supaya folder tidak terbuka sebagai proyek lama. Cek LCSC: JUSHUO AFA07-S08FCA-00 =
  drawer bottom contact horizontal, sama tipe dengan soket FFC 8 pin Mediatama (Rp12.000), jadi kabel harus
  bolak-balik (Mediatama 20 cm Rp14.000; panjang 5–6 cm perlu ditanyakan). Spacer nilon M3 11 mm Rp1.320. Calon
  LiPo 2S 300–520 mAh (Rp65.000–165.000, kebanyakan XT30, sebagian LiHV) dicatat di README X2; pilihan + konektor
  J1 menunggu user. PT67-21B dan LED IR 3528 tidak muncul di pencarian (link temuan user belum ada). Halaman
  produk Tokopedia tidak bisa dibuka dari laptop (timeout), jadi harga dari cuplikan hasil pencarian.
- **LFM X2 rev B di KiCad: 4 papan siap routing.** Sensor jadi **PT67-21B** (fototransistor Everlight 3528, lensa
  hitam 940 nm; photodioda 3528 tidak ketemu, usul user) + **LED IR 940 nm 3528** temuan user (dipakai ±17 mA lewat
  220 Ω, bukan 100 mA). Footprint baru `PLCC-2_3528_HandSolder` (pad 2,2 × 2,2 untuk solder tangan) dari
  `gen_lib_x2.py`. `gen_sch_x2.py` ditulis ulang untuk 4 proyek (`utama`, `antarmuka`, `driver`, `sensor` di
  `hardware/lfm-x2/`), pin konektor antar-papan didefinisikan sekali; `cek_net_x2.py` juga mengecek ketiga pasang
  konektor. `gen_pcb_x2.py tata` ditulis ulang: outline segitiga / antarmuka sayap tombol / driver bertelinga / sensor
  bulan sabit berleher garpu (busur = PCB sensor rev B), konektor pasangan diputar otomatis sampai pad bertemu pad,
  ESP32 di sisi bawah dengan antena menonjol 3 mm (keepout bawaan footprint diganti area aturan karena menutup
  lubang telinga), plus perintah `peta` (peta rakit PDF). Hasil: ERC 0, DRC 0 error / parity 0 di keempat papan
  (sisa: celah pad USB-C, footprint diputar), pad konektor dan lubang antar-papan segaris. Rev A diarsipkan ke
  `arsip/hardware/lfm-x2-rev-a/`; README, gambar susunan, render, BOM baru. Belum: jalur (user), LiPo, rangka 3D print.
- **LFM X2 dirombak jadi beberapa papan** (jawaban user): 3 papan gaya Ichibot (utama segitiga, antarmuka OLED +
  tombol ditumpuk, driver 4× BTN7971B terpisah), papan sensor baru, baterai di dudukan 3D print. Arahan lanjutan:
  ESP32 dan sebagian besar komponen di **sisi bawah** papan utama (sisi atas untuk konektor), sensor diganti
  **LED + photodioda** (QRE1113 dinilai rawan saat disolder), baterai **LiPo kecil**. Referensi `papan-sensor.png`
  dan `papan-utama-dua-sisi.png` masuk `docs/referensi/ichibot-ultimate-5-max/`, lalu `spesifikasi.png` dan
  `rakitan-atas-lipo.png` (Ichibot memakai LiPo **3S** 400 mAh; lomba membatasi 8,2 V ± 1 V, jadi X2 tetap 2S).
  Usulan photodioda: 3 mm bening THT + LED putih 3 mm (pembanding: photodioda SMD 3528 yang dijual toko Ichibot).
  Keputusan user berikutnya: **12 sensor** (tidak ikut 14 milik Ichibot) dan **OLED 0,96"**. Pertanyaan user
  "photodioda 3528 kok kelihatan seperti LED biasa": kemasannya memang sama (PLCC-2 3528). Di foto toko, jendelanya
  bening dengan chip kotak gelap, sedangkan LED putih berjendela kuning (fosfor). Cara cek sesudah barang datang:
  multimeter mode dioda (photodioda ±0,5 V tanpa menyala, LED putih ±2,6 V/OL dan menyala redup).
  KiCad belum diubah: menunggu pilihan photodioda (3 mm THT atau 3528 SMD) dari user.
- **LFM X2 dimulai** (permintaan user: full SMD, minimalis, mirip Ichibot; disiapkan sampai siap routing, jalur
  digambar user sendiri). Jawaban user: side project paralel di luar RAB (rancangan utama tidak berubah), 1 PCB
  all-in-one, modul ESP32-WROOM-32E + CH340C + USB-C di papan, driver **4× BTN7971B** disolder langsung. Semua di
  `hardware/lfm-x2/`, penjelasan di `README.md` di sana.
  - **Skematik** (`gen_lib_x2.py`, `gen_sch_x2.py`): 132 komponen, 124 net, 5 blok. Daya: saklar beban AO3401A, buck
    MP1584EN 5,31 V, dioda-OR dengan VBUS, AMS1117-3.3. Sensor + mux sama dengan PCB sensor rev B. 5 tombol di tangga
    resistor GPIO34 + START di GPIO35. Pin motor baru: ML 4/16, MR 17/18, DRV_EN 2. ERC 0;
    `cek_net_x2.py`: 398 pin cocok dengan daftar net generator.
  - **Tata letak** (`gen_pcb_x2.py tata`): papan 94,5 × 177,1 mm (112 cm²), dari belakang: alas pack + celah strap,
    2 motor N20 di atas papan, J1/J2/J3, 4 BTN7971B berjajar (tab menghadap konektor motor), OLED diapit 3 + 3 tombol
    dengan buck dan LDO di bawahnya, ESP32 melintang (antena menonjol 5 mm keluar tepi kanan) + CH340C + USB-C, mux,
    busur 12 sensor di sisi bawah. 132 footprint sudah diberi net, 0 jalur. 122 pad busur sensor + mux dicek sama
    posisi dan net-nya dengan rev B. DRC: 0 error, parity 0, 323 sambungan belum dirouting.
  - **Temuan**: (1) USB-C 16 pin punya celah pad 0,2 mm, di bawah batas tempat cetak 0,254 mm, dibiarkan sebagai
    19 peringatan DRC sampai ada jawaban tempat cetak; (2) footprint ESP32-WROOM-32E membawa daerah larangan tembaga
    15 mm di kiri-kanan antena, karena itu modul digeser sampai antenanya di luar papan; (3) 12 via termal bor 0,2 mm
    di pad bawah ESP32 dibuang (bor minimum 0,6 mm).
  - Daftar komponen dengan harga Tokopedia (± Rp618.000 untuk yang sudah ada harganya, belum termasuk cetak PCB,
    baterai, roda). Induktor 15 µH CD75 satuan belum ketemu.
  - 5 screenshot Ichibot Ultimate 5 Max dari user disalin ke `docs/referensi/ichibot-ultimate-5-max/`; satu file
    (`…054037.png`) tidak terbaca (izin baca ditolak).
  - **Perapian sesudah cek ratsnest** (permintaan user "lanjutkan"): pin motor diurutkan ulang (semula ML 18/17,
    MR 16/4) supaya 4 jalur IN tidak bersilangan menuju U6–U9; RST dipindah ke depan Q2 dan BOOT ke sebelahnya
    (net EN 51 → 39 mm); dioda VBUS D3 ke belakang USB; C3 (filter VBAT_SENSE) ke kaki GPIO39; 11 komponen 2 kaki
    dibalik 180°. Total sambungan terpendek 2.950 → 2.883 mm. ERC 0, net cocok, DRC tetap 0 error.
  - Belum diukur: jarak lubang bracket N20, lubang modul OLED, tinggi skid depan. Pilihan yang diambil Claude sendiri
    (saklar beban, 6 tombol, ekor alas baterai, cas di luar robot) didaftar di README untuk dikonfirmasi user.

## 14/11/2026
- **Konsep v18: baterai satu bidang dengan PCB** (permintaan user: baterai jangan bertingkat, boleh lebih lebar, PCB
  jangan diubah). `mechanical/konsep-v18/gen_konsep.py` → `konsep-v18.html`, artifact
  https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm. PCB utama rev B dan board interface rev A digambar dari courtyard
  footprint KiCad. Tiga susunan sebidang dibandingkan dengan v17 (puncak baterai 44 mm):
  - **A pelana (usulan)**: 2 holder 1 sel melintang di skid plate, satu di depan dan satu di belakang motor. Puncak
    baterai 31 mm (puncak ESP32 29,8), titik berat turun 4,7 mm, berat di roda penggerak tetap 68%. Yang dibayar:
    lebar 115 → 120 mm (ban keluar 2,5 mm per sisi, celah holder ke ban 3,5 mm), semua bagian depan maju 7 mm (poros
    → sensor 131 → 138 mm), ekor +18 mm untuk charger + BMS (panjang 163 → 188 mm), inersia putar +23%, kabel motor
    lewat kanal di bawah sel depan, holder 2 sel di RAB diganti 2 holder 1 sel (harga belum dicek).
  - **B ekor**: holder 2 sel rebah di belakang motor. Berat di ball caster tinggal 13%, hidung terangkat pada
    5,0 m/s² (batas selip 5,1), panjang 202 mm.
  - **C tengah**: holder 2 sel rebah di antara motor dan PCB. Bagian depan maju 28 mm (poros → sensor 159 mm), ball
    caster memikul 47%, inersia putar +90%.
  - Dicoret: sel membujur di kiri-kanan PCB (menutup USB ESP32 dan tuas SW1).
  Cek kotak 3D keempat susunan: 0 masalah. Angka titik berat/inersia dari massa perkiraan (`perhitungan-motor.md`
  bagian 4), hanya untuk membandingkan. **Ditolak user** (ketiganya, "jelek, kurang kreatif").
- **Konsep v18 versi 2: pack Li-ion 2S 14500 + strap** (usulan user: pack BLACK CELL 7,4 V, 50 × 30 × 15 mm, 46 g,
  tanpa holder, diikat strap). `gen_konsep.py` ditulis ulang: sekarang menghasilkan **model 3D** (viewer three.js,
  artifact yang sama https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm) + `konsep-v18-model.json`. CadQuery tidak ada
  di laptop, jadi model dirakit dari mesh v16 (`viewer/model.json`: motor, roda dilebarkan ke 18 mm, PCB sensor, ESP32,
  OLED, tombol, modul) yang digeser ke posisi PCB utama rev B / interface rev A, ditambah skid plate, pack, strap,
  kabel, dan PCB yang dibuat skrip. Susunan (pembanding v17: puncak baterai 44 mm, ±294 g):
  - **A ransel (usulan)**: pack rebah melintang tepat di belakang motor (y −41,5…−11,5), satu strap velcro 16 mm lewat
    celah skid plate, bibir 4 mm di 4 sudut. Puncak baterai 27 mm (di bawah puncak ESP32 29,8), panjang 163 → 174 mm,
    lebar tetap 115, massa ±224 g, berat di roda penggerak 66%. PCB dan jarak sensor tidak berubah.
  - **B bak**: sama, pack di bak yang turun 4,5 mm dari skid plate, puncak 22,5 mm (rata motor), celah lantai 4,5 mm.
  - **C tengah**: pack di antara motor dan PCB, bagian depan maju 22 mm (poros → sensor 153 mm), roda penggerak 46%.
  Cek kotak 3D keempat susunan: 0 masalah. Di model, modul charger USB-C + BMS dikeluarkan (cas di luar robot lewat
  kabel balancer); itu masih pertanyaan ke user.
- Catatan pack untuk user: 5.000 mAh tidak realistis untuk 2 sel 14500 seberat 46 g (perkiraan 600–1.000 mAh, ±1–1,5
  jam); pilih varian konektor XH 2 pin untuk J1 dan ukur polaritas dulu (J1 pin 1 = BAT+, pin 2 = GND, tanpa proteksi
  polaritas terbalik); **guidebook hal. 8 butir A.e: baterai maksimal 8,2 V 4.000 mAh**, sedangkan label pack
  5.000 mAh → perlu ditanyakan ke panitia. **Menunggu pilihan user** (susunan, cara cas, harga pack).
- **User memilih susunan A (ransel)** dan minta semua PCB difiksasi serta tombol disimetriskan (tidak suka susunan
  tombol 2 kiri + 3 kanan).
  - **Board interface PCB rev B** (`hardware/tools/gen_pcb_interface.py`, skematik tetap): 39 × 45 mm, simetris, OLED
    di tengah, 5 tombol sebaris di belakangnya dengan jarak 7,62 mm (KEMBALI, ATAS, OK, BAWAH, LANJUT), tangga resistor
    di bawah OLED, 4 lubang M2 ke rangka di (±17; 62) dan (±17; 76,5), 4 lubang M2 spacer OLED di (±11,75; 49 / 72,8),
    J1 tetap tepat di atas J6. Routing `sisa.py` (24 sambungan, GND lewat pour), DRC 0 error / 0 warning /
    0 unconnected / parity 0. Render baru di `hardware/board-interface/`. Jarak lubang OLED (23,5 × 23,8) dari gambar
    umum modul, belum diukur.
  - **Koreksi tinggi tumpukan**: model v16/v17 lupa plastik header pin 2,54 mm di antara socket dan ESP32. Puncak
    kaleng modul ESP32 jadi ±32,3 mm (bukan 29,8), sehingga board interface di z 33 (rev A) akan menyentuhnya lewat
    kaki solder. Board interface dinaikkan ke z 36,1 (socket J6 + header susun 1×6 + header J1); OLED juga dihitung
    dengan plastik headernya, puncak robot 51,4 mm.
  - **Konsep v18 versi 3** (`gen_konsep.py` ditulis ulang untuk satu susunan, artifact yang sama): cara pasang tiap
    PCB digambar, dengan tombol **Urai** (gambar urai + label). PCB sensor: 2 baut M3 + spacer ke hidung skid plate.
    PCB utama: 4 baut M3 × 30 kepala benam dari bawah skid plate lewat boss 3 mm. **Rangka interface** (3D print baru,
    ±6 g): pelat 2,5 mm di bawah tepi board + 4 kaki di 4 baut M3 itu, mur di atas kaki. Board interface: 4 baut M2 ke
    boss rangka, tepi belakang bertumpu di balok rangka. OLED: socket + 4 spacer M2. Angka: 174 × 115 × 51 mm, ±230 g,
    berat di roda penggerak 66%. Cek kotak pembatas: 0 masalah. Halaman dicek di lebar desktop dan 500 px (perbaikan:
    halaman melebar di layar sempit karena tabel).
  - Belum: STEP/STL skid plate dan rangka, RAB (harga pack, charger balance, header susun, baut), keputusan cara cas.

## 04/11/2026
- **Cek PCB utama rev B langsung di KiCad (MCP)**: KiCad lama tidak punya API (dibuka saat pipe API masih dipakai
  KiCad sensor-garis), jadi ditutup (tanpa perubahan) lalu dibuka ulang. Board yang terbuka = rev B (23 footprint,
  304 track, 17 via); DRC live 0 error, 0 unconnected. Warning hanya SW1 (disengaja) + 3 warning pustaka `ltm` yang
  berasal dari cara `run_drc` MCP menyalin board ke folder sementara. Dicatat di `hardware/tools/kicad-mcp/README.md`.
- **Layout PCB utama rev B** (permintaan user "update semua dan buat pcb yang baru"): dibuat dari file karena MCP
  KiCad tidak tersambung. `hardware/tools/gen_pcb_utama_v17.py`: outline trapesium 86,6/62 × 58 mm, 4 lubang M3,
  19 footprint sesuai skematik rev B (path = UUID simbol, jadi F8 tidak membuat ulang), zona tanpa tembaga di bawah
  antena ESP32, silkscreen rapi (label konektor di dalam badan JST XH, teks sisi bawah dicermin). Penempatan: J2/J1/J3
  di belakang, SW1 di tepi kiri (tuas ke kiri), ESP32 melintang di tengah dengan TB6612 + R3/R4/Q1/R5/C2 di bawahnya,
  MP1584 kiri depan, J6 tengah depan, buzzer kanan depan, J5 depan.
- Routing FreeRouting 2.1 (JRE plugin terhapus bersama Temp, dipakai Java 21 dari STM32CubeMX). Ketemu bug FR 2.1:
  SES kadang berisi board lama yang kurang 1–4 net ("Restoring an earlier board"). Penempatan dirapatkan, lalu
  `-mp 8` lengkap: 304 segmen, 17 via, ±1,41 m. Jalur kembar/menggantung dibuang otomatis, GND pour 2 sisi (tebal
  minimum 0,35). **DRC 0 error, 0 unconnected, cocok dengan skematik**; 1 warning SW1 (pad pemasang sengaja
  dikecilkan). DSN/SES di `hardware/pcb-utama/routing/`, render `render-atas.png`/`render-bawah.png`.
- **PCB board interface rev A** (`hardware/tools/gen_pcb_interface.py`): 46 × 36 mm dengan 4 lubang M2 di pojok, OLED
  di tengah, tombol ATAS/BAWAH kiri dan KEMBALI/OK/LANJUT kanan, tangga resistor di bawah OLED. J1 di sisi bawah,
  pin 1–6 tepat di atas J6 PCB utama (dicek dari kedua file). Di-route dengan router A* sendiri
  (`hardware/tools/autoroute/sisa.py`), 2 layer tanpa via, GND pour. DRC 0 error / 0 warning / cocok dengan skematik.
- Masih terbuka: cara pasang board interface + header pin panjang (socket 8,5 mm + header biasa tidak sampai ke
  z 33), sisi bawah ESP32 DevKit (CH340), ukur MP1584 saat datang, Pins.h (BTN GPIO34, AUX GPIO35), RAB (tombol 6×6,
  header), model 3D v17.

## 03/11/2026
- Masukan pitching RAB 27/10 (info user): dosen minta **perhitungan ditambah** dan bertanya **kenapa kecepatan robot
  lambat sekali**. Dana belum turun, belum ada barang yang dibeli (status mux di CLAUDE.md dikoreksi jadi "dipilih").
- Skematik PCB utama: 11 catatan teks dihapus user di Eeschema (29/10, disengaja), revisi skematik "A". Komponen,
  footprint, kabel, dan label tidak berubah (dicek per simbol). Handover: urutan mux dibetulkan jadi I2–I13.
- Hitungan awal opsi kecepatan (model kurva torsi-kecepatan N20, 6 V, massa 0,30 kg; belum masuk
  `perhitungan-motor.md`, belum diputuskan): roda lebih kecil justru **lebih lambat** (Ø25 + 500 RPM = 0,65 m/s).
  N20 1000 RPM (rasio 15:1, badan sama) dengan roda Ø34: maksimum 1,78 m/s, kecepatan dasar PID ±1,25 m/s,
  0 → 1,25 m/s dalam 0,31 s / 21 cm, rem 17 cm, torsi rated ±0,09 kg·cm (asumsi, setengah varian 500 RPM).
  Batas tikungan tetap dari traksi (R 10 cm → 0,77 m/s). Data varian 1000 RPM di listing belum dicek (Tokopedia
  timeout).
- Info user: di CNC Store N20 1000 RPM **tidak ada versi encoder** (hanya 2 kabel +/−). Saran: tetap 500 RPM +
  encoder, karena belok 90°, masuk cabang, dan jarak dorong kubus diukur encoder.
- **Guidebook IARC XII Smart Robotics SD** masuk repo (`docs/GUIDEBOOK SD.pdf`). Koreksi: arena **bukan grid**,
  melainkan bentuk tangga/H 4 × 3 m (2 jalur panjang + 3 jalur melintang, simpang T 90°, objek 10/30/50 poin).
  Batas robot 350 g, Li-ion 8,2 V ± 1 V, program onsite Ardublock. CLAUDE.md diperbaiki; charter, deck, naskah, dan
  arena simulasi (grid 4 × 4 jarak 30 cm) masih memakai anggapan grid.
- Motor diputuskan **tetap N20 500 RPM + encoder**. Opsi chip-down (ESP32-WROOM, MX1508, MP1584EN) dibahas, user
  memilih tetap modul.
- **Konsep v17** (`mechanical/konsep-v17/gen_konsep.py` → `konsep-v17.html`, artifact
  https://claude.ai/artifact/3zbiuQzc9YBamEs8NX5sxH): sasis skid plate 3D print, PCB utama 62 × 58 mm (35,8 cm²) +
  board interface 42 × 42 mm (17,6 cm²; OLED di socket + 5 tombol 6×6 + resistor ladder) ditumpuk di depan baterai,
  total −44% dari PCB utama v16 (95,3 cm²). Cek kotak 3D: 0 tabrakan, jalur USB dan zona antena ESP32 kosong.
  Ball caster pindah ke skid plate di belakang PCB sensor (posisi v16 bertabrakan dengan PCB sensor). Menunggu
  konfirmasi user.
- Konsep v17 versi 2 (komentar user di artifact): tombol dipindah ke kiri-kanan OLED (2 kiri, 3 kanan), board
  interface jadi 46 × 32 mm (14,6 cm²), total −47%. Header J6 digeser ke kanan supaya kakinya tidak di bawah
  OLED/tombol; cek otomatis ditambah untuk itu. 0 masalah.
- Konsep v17 versi 3 (komentar user): skid plate belakang melebar sampai sisi luar ban, ban Ø34 × 18 mm melebar ke
  luar (lebar robot 103 → 115 mm, jarak tengah ban 91 → 97 mm). Kecepatan maksimum tidak berubah (RPM × diameter),
  grip naik. Cek Tokopedia: roda N20 Ø34 umumnya 6,5–7 mm; alternatif velg 3D print + ban TPU, atau roda Ø44 × 17,5 mm
  (CNC Store Bandung; maks 1,15 m/s, torsi desain 0,13 kg·cm). Belum diputuskan.
- Konsep v17 versi 4 (komentar user: bentuk sebelumnya jelek): skid plate jadi trapesium, sisi lurus dari hidung 62 mm
  melebar ke belakang sampai sisi luar ban 115 mm, coakan roda celah 4 mm. Cek baru: PCB utama di dalam skid plate
  (jarak tepi ≥ 1,5 mm, nyatanya ±3 mm). Hidung tidak bisa lebih runcing tanpa memutar ESP32 membujur.
- Pertanyaan user: MP1584 22 × 17 mm cocok footprint (masih "UKUR ULANG"; letak lubang dan polaritas diukur saat
  modul datang). TB6612 cukup 1 modul (2 kanal, PWMA GPIO18 kiri, PWMB GPIO16 kanan); diagram blok kendali
  hanya menggambar 1 panah PWM, diusulkan diperbaiki jadi 2 jalur (menunggu jawaban user).
- **Diagram blok kendali diperbaiki** (masukan dosen: 2 roda = 2 PWM): PID → pembagi kecepatan (kiri = dasar + u,
  kanan = dasar − u) → PWM kiri (GPIO18) ke TB6612 kanal A → motor kiri, PWM kanan (GPIO16) ke kanal B → motor kanan;
  encoder kiri (GPIO13, 14) dan kanan (GPIO23, 19) terpisah. Sumber `docs/diagram-blok-src/Kendali.dc.html` (1920 × 900),
  PNG `docs/diagram-blok-kendali.png`, artifact diagram blok versi 5. Deck pitching masih memakai gambar lama.
- Keputusan user: velg 3D print Ø34 × 18 mm, 5 tombol untuk menu OLED (label ▲ ▼ / ◀ OK ▶ di konsep v17 versi 5),
  TB6612 di bawah ESP32 oke.
- Pertanyaan user: PCB utama trapesium mengikuti skid plate (tidak sampai belakang). Ditambahkan panel opsi di konsep
  v17 (belum dipilih): depan 62, belakang 87, panjang 58 mm, 42,9 cm² (+20% dari persegi 35,8), kotak pembungkus
  50,2 cm² (+40%), total dengan interface 57,6 cm² (−40% dari v16). 4 lubang M3 di sayap, cek otomatis 0 masalah.
- User memilih **trapesium** (komentar artifact): konsep v17 versi 7 memakai trapesium sebagai PCB utama, cek komponen
  di dalam outline (≥ 0,5 mm dari tepi). Koreksi: J2/J3 JST XH 6 pin 17,4 mm (sebelumnya tergambar 14,9 mm = 5 pin);
  J5/J6 mundur 0,5 mm dari tepi depan.
- **Skematik PCB utama rev B** (`gen_sch_utama.py --paksa`): J6 socket 1×6 ke board interface (+3V3, GND, SDA, SCL,
  BTN GPIO34, AUX GPIO35), J4 OLED/SW2/SW3/R6 dihapus, R5 jadi pull-up BTN, C2 100 nF di VBAT_SENSE (rekomendasi
  perhitungan), J2/J3 JST XH 6 pin, Q1 TO-92 Wide. Catatan teks blok 2/4/5 tetap tidak ada (dihapus user 29/10).
  ERC 0, 22 pin ESP32 cocok tabel pin, tidak ada net 1 node. PDF diperbarui.
- **Skematik board interface rev A** (proyek baru `hardware/board-interface/`, `gen_sch_interface.py`): J1 header 1×6,
  J2 socket OLED, SW1–SW5 6×6, tangga R 1k/3,9k/8,2k/18k/39k (0,30–2,63 V), C1 100 nF. ERC 0.
- Layout PCB utama belum: MCP KiCad tidak tersambung (2 jendela KiCad terbuka, PCB Editor tidak terbaca API).
- **Footprint MP1584 diperbarui sesuai foto listing CNC Store** (pertanyaan user): dari 4 pad tunggal jadi 8 lubang,
  2 per terminal. Foto diluruskan (homografi dari 4 pojok badan 22 × 17 mm), lubang terukur di x ±9,3–9,6, jarak
  pasangan 2,6–2,9 mm → dipakai 2,54 (header), y ±4,33 / ±6,87. Overlay di foto pas. `gen_kicad.py` ikut diubah.
  Polaritas +/− tetap dicek di sisi bawah modul saat datang (ada tanda ⊕ dekat pasangan kanan bawah di foto).
- **Footprint MP1584 dikoreksi dari 2 foto lurus user** (sisi bawah berlabel + sisi komponen): polaritas tadi
  **terbalik**. Dilihat dari sisi komponen: IN kiri (sisi SS34), OUT kanan (sisi induktor), − di atas, + di bawah
  (pad kotak = +, cocok dengan tanda ⊖/⊕ di sisi komponen). Jarak pasangan terukur 2,54–2,62 → 2,54; kolom ±9,35;
  y ±4,55 / ±7,09. Silkscreen +/−/IN/OUT ditambahkan. Overlay pad di foto sisi komponen pas. `gen_kicad.py` ikut
  (sekalian membetulkan bug lama: pad MP1584 tertimpa pad modul mux sebelum `write_fp`).

## 27/10/2026
- Spesifikasi motor dari foto listing (CNC Store Bandung, MTR-0239 500 RPM): rated 300 RPM, 170 mA, torsi rated
  0,2 kg·cm (1,9× kebutuhan 0,10), stall 0,45 kg·cm, rasio 30:1; arus stall tertulis 60 mA (salah ketik, ditanyakan).
  Pada beban rated robot masih 0,53 m/s. Perhitungan + tautan charter diperbarui; teks slide "kenapa N20" disiapkan.
- **Perhitungan rancangan diperbarui** (`docs/perhitungan-motor.md`; draf 08/10 jadi lampiran): kecepatan (0,89 m/s,
  281 RPM untuk 0,5 m/s, duty PWM terkompensasi 6,0/V_bat), torsi (10,2 N·mm ≈ 0,10 kg·cm per roda, SF 2), traksi,
  tikungan, rem (2,8 cm / 0,11 s), anggaran massa (±0,29 kg; luas PCB dari file KiCad), encoder (0,16°/hitungan,
  contoh 7 PPR × 1:30), daya (rel 5 V ±370 mA, total 3,1–4,1 W), baterai (3,3–6,5 jam, cas ±3–3,5 jam), rangkaian
  (pembagi 100k/33k, buzzer S8050, LED 15,7 mA). Temuan: +5 V hanya ±4,65 V karena dioda D1 → usul MP1584 5,35 V;
  usul 100 nF di GPIO39. Spesifikasi motor dari listing belum bisa dibuka (Tokopedia diblokir di container).
- **Naskah bicara pitching** `docs/pitching-rab/naskah-bicara.md`: kalimat per slide (16 slide, ±13 menit, 1.342
  kata), usulan pembagian 4 pembicara per blok (pembuka, produk & sasaran, rancangan teknis & simulasi, RAB, penutup),
  daftar persiapan (peran slide 2, gambar CoppeliaSim di slide 11, video offline), angka wajib hafal, dan 13
  antisipasi pertanyaan dengan jawaban dari charter dan hasil simulasi. Slide 11 dibacakan dengan hasil CoppeliaSim
  (8,3 s / 12,6 mm; rute terpendek 5,7 s / 11,2 mm).
- **RAB diperbarui dari spreadsheet kelompok** `RAB PJBL P01.ods` (harga hasil validasi di marketplace online):
  total **Rp937.390** (Electrical Rp862.390 + Mechanical Rp50.000 + Lain-lain timah + flux Rp25.000), sisa
  Rp62.610 dari Rp1.000.000. Perubahan utama: TB6612FNG Rp50.000, baterai 18650 1 paket isi 2 Rp94.990, ESP32
  Rp65.900, OLED Rp36.500, ball caster menggantikan skid nilon, bracket motor dihapus, timah masuk RAB.
- Dicek terhadap rancangan (tautan Tokopedia dibuka satu per satu): baris mux di spreadsheet ternyata modul kakarobot
  Rp35.000 (chip SSOP), jadi tetap IC CD74HC4067M WKH Rp20.000 (keputusan user). Tautan push button (12×12 mm) dan
  konektor motor (JST XH 2,54) tidak cocok dengan footprint PCB utama; user memilih PCB yang menyesuaikan barang.
- Diperbarui: `docs/charter.md` (tabel RAB + tabel tautan toko), `gen_charter.js` + docx, deck pitching (slide 4, 5,
  12, 13, 14, 16, lampiran A–C, grafik, catatan bicara; diubah langsung di XML .pptx karena generator butuh file
  container cloud) + PDF pratinjau, `build.js`, naskah, README, handover, CLAUDE.md.

## 26/10/2026
- Bahan **pitching RAB** (27/10): analisis progres repo, naskah 14 slide + 2 lampiran RAB
  (`docs/pitching-rab/naskah-slide.md`), render PCB sensor rev B dan PCB utama terbaru dari KiCad 10
  (`docs/pitching-rab/gambar/`; `hardware/render/` masih PCB lama). DRC ulang: PCB sensor 0 error, PCB utama 11 error
  (Q1, SW1), keduanya 0 unconnected.
- **Deck pitching RAB** `docs/pitching-rab/LFM_Pitching_RAB_P01-5.pptx` (15 slide + 3 lampiran RAB, + PDF pratinjau):
  gaya template Canva kelompok (latar diambil dari PDF template, teks/tabel/grafik tetap bisa diedit, font Arial).
  Generator `docs/pitching-rab/generator/build.js` (pptxgenjs). Diagram blok dibetulkan: PCB sensor "bentuk jangkar",
  bukan "gaya XLINE" (`docs/diagram-blok.png` + sumber). Peran anggota di slide 2 masih `[isi peran]`.
- Charter docx dibuat ulang (RAB Rp902.000 sama dengan deck; tanggal persetujuan 27 Oktober 2026).
- **Path planning diganti ke pre-defined map by index** (usulan Bu Fira): peta grid 4 × 4 berindeks 1–16 ditentukan di awal,
  aksi per indeks lewat blok + rute terpendek otomatis (BFS). Diperbarui: `docs/charter.md` + docx (tujuan 3 dan 5,
  lingkup, sasaran 5), deck slide 4, 5, 6, 8 + catatan bicara, naskah, CLAUDE.md.
- Koreksi dari screenshot blok Ichiduino di mBlock (user): indeks = **nomor langkah rute** (pemicu pola sensor → aksi →
  ikuti garis), bukan nomor persimpangan 1–16. Charter + docx, deck slide 4, 5, 8, naskah, CLAUDE.md disesuaikan.
- Charter.md "Yang TIDAK dikerjakan": batas 90° hanya untuk rute terpendek otomatis; rencana per indeks bisa di lintasan lain.
- **Batas RAB naik jadi Rp1.000.000** (info user; charter Word user sudah direvisi): RAB Rp902.000 sekarang sisa Rp98.000.
  Diperbarui: charter.md + docx (deskripsi, latar, tujuan 1, sasaran 9, R6, ringkasan anggaran), deck slide 3, 6, 13
  (grafik batas Rp1 juta, "Sisa Rp98.000") + catatan bicara, naskah, CLAUDE.md, README, pedoman ringkas, handover.
- Mux: toko lokal hanya punya SSOP (celah pad ±0,25 mm, tidak lolos aturan cetak 0,254). Dapat **CD74HC4067M SOP-24
  Rp20.000 di WKH Electronic** (Tokopedia; SOP-24 dikonfirmasi penjual), beli 1 tanpa cadangan. PCB sensor tetap.
  RAB **Rp887.000** (elektrikal Rp832.000), sisa Rp113.000: charter.md + docx, deck slide 4, 5, 11, 13, 15 + lampiran
  (subtotal lampiran A dibetulkan jadi Rp456.000), naskah, CLAUDE.md, README, handover.
- Syarat pitching dari dosen: charter + RAB, desain rangkaian & mekanik, simulasi (seperti CoppeliaSim). Checklist
  dibuat; simulasi belum ada sama sekali.
- **Simulasi** `simulasi/`: logika kendali `lfm_control.py` (PID, deteksi persimpangan, path planning per indeks,
  belok diukur encoder, rute terpendek grid) + uji 2D `test_2d.py` (lulus: rute slide 8,2 s / 9 mm dari T, rute
  terpendek dengan halangan, 0,3–0,7 m/s 25/25; video tampak atas `hasil/uji2d_slide.mp4`). CoppeliaSim:
  `build_scene.py` (arena, robot dinamis ukuran asli, 12 vision sensor, mesh rakitan PCB, 2 kamera) dan
  `run_sim.py` (stepping, video + log, mode kinematik cadangan); dicek terhadap tiruan API, belum di CoppeliaSim
  asli (dijalankan Claude lokal, prompt di `docs/handover-claude-lokal.md` bagian 6).
- Deck: slide baru **11 Simulasi** (sesudah Mekanik; deck jadi 16 slide + 3 lampiran): gambar lintasan uji 2D
  (`simulasi/hasil/uji2d_slide.png`), model CoppeliaSim, hasil uji logika diberi label "simulasi 2D". Gambar dan
  angka diganti tangkapan CoppeliaSim setelah dijalankan di laptop. Naskah dinomori ulang (11–15).
- **Simulasi dijalankan di CoppeliaSim asli** (Edu 4.10, laptop, Claude lokal): `build_scene.py` dan `run_sim.py`
  jalan tanpa perbaikan logika, fisika roda asli (Bullet 2.78, dt 5 ms). Rute slide 8 **LULUS** (8,30 s, 12,6 mm
  dari T), rute terpendek `--blocked 1,0 2,2 1,2` **LULUS** (5,69 s, 11,2 mm; lewat tepi kiri lalu atas, 3 kubus
  terlihat). Perbaikan tampilan saja: kamera video dipindah (robot di S dan T dulu terpotong), kamera perekam
  disembunyikan dari jendela, pandangan jendela diarahkan ke arena. Video `simulasi/hasil/coppeliasim_slide.mp4`,
  `coppeliasim_bfs.mp4`, screenshot jendela `coppeliasim_jendela.png` (+ `_bfs`), scene `coppeliasim/lfm_grid.ttt`.

## 25/10/2026
- Daftar perubahan gambar arsitektur sistem untuk kelompok: sensor 12 QRE1113GR + mux, TB6612FNG, motor N20, buck
  MP1584, tambahan tombol, buzzer, sensor tegangan baterai, charger USB-C, saklar, upload USB-C. Database / Log
  Pengujian dan Wi-Fi/HTTP ke platform Blockly tetap (keputusan user).

## 24/10/2026
- **Rakitan PCB LFM** (`mechanical/rakitan-pcb/`): PCB sensor rev B + PCB utama hasil layout diekspor dari KiCad
  (`kicad-cli pcb export glb`, tembaga/pour/silkscreen/komponen) dan digabung di posisi pasangnya dengan bagian mekanik
  v16. Viewer 3D dengan garis ukuran per tampak, alat ukur dua titik, dan tabel ukuran:
  https://claude.ai/artifact/7JpKSCkUepxGQdxK5ZhVpv. Ukuran robot 165,0 × 115,6 × 62,1 mm, PCB utama 100 × 127,
  PCB sensor 94,4 × 51,0 (masuk 13 mm di bawah hidung). Temuan: kaki THT J1 PCB sensor menonjol 1,7 mm ke bawah
  (titik terendah 3,1 mm dari lantai, di bawah muka QRE 3,3 mm), jadi perlu dipotong serata mungkin.
- STEP rakitan kedua PCB (`mechanical/rakitan-pcb/LFM_rakitan_pcb.step`, `gen_rakitan_step.py`): digabung oleh
  KiCad sendiri, sumbu = STEP v16 (nol di lantai), jadi bisa dibuka bersama bagian mekanik di Fusion 360/FreeCAD.
- Data viewer v16 (`mechanical/viewer/model.json`) disimpan di repo supaya `viewer/v16.html` dan skrip rakitan bisa
  dijalankan di laptop (CadQuery tidak terpasang).

## 23/10/2026
- README ditulis ulang untuk anggota kelompok: status tiap bagian, link artifact, dan daftar pekerjaan
  berikutnya (keputusan kelompok, PCB utama sampai siap pesan, pembelian, firmware, dokumen PjBL).

## 22/10/2026
- MCP KiCad (`hardware/tools/kicad-mcp/`): Claude bisa mengedit PCB live di KiCad 9/10; handover ke Claude Code di laptop.
- PCB sensor buatan user masuk repo (rev A), urutan pin J1 dikoreksi sesuai skematik, lalu **rev B** disetujui:
  bentuk jangkar, 12 QRE1113GR jarak 8 mm di busur, lebar 95 mm, DRC 0.
- Bersih-bersih repo: file usang ke `arsip/`, CLAUDE.md dirapikan, `LineFollowerRacer/` di-gitignore.
- RAB: QRE1113GR lokal Rp15.000 × 12 (tanpa cadangan), kabel pita → JST XH 8 pin. Total **Rp902.000** (lewat Rp2.000).
  Charter docx dibuat ulang (Node.js 24 LTS dipasang di laptop).
- Wiring diagram blok 4 dan 6 disamakan (JST XH 8 pin, mux I2–I13), artifact versi 7.
- Model 3D **v16**: PCB sensor rev B dibaca langsung dari KiCad, kabel JST XH, usulan skid nilon di H1/H2, J5 di tepi
  kanan hidung. https://claude.ai/artifact/C6BMXLgUPLJN5Aubm8uyx3
- Proyek awal **PCB utama** `hardware/pcb-utama/` (outline, lubang, gambar bantu penempatan) + langkah menggambar
  skematik di `hardware/pcb-utama/README.md`.
- **Skematik PCB utama** dibuat Claude (permintaan user) lewat `hardware/tools/gen_sch_utama.py`: 5 blok (daya,
  driver motor, layar/tombol/buzzer, ESP32, kabel J5), 21 komponen, ERC 0, netlist 39 net cocok dengan tabel pin
  CLAUDE.md. PDF `hardware/pcb-utama/pcb-utama-skematik.pdf`.
- **Outline PCB utama baru "mobil F1"** (user memilih dari 3 opsi: perisai bulat, controller, mobil F1): sidepod
  lebar, pinggang lengkung, hidung panjang, 100 × 127 mm. J5 pindah ke sidepod kiri, C1 elko ke (−37; 40), kabel
  sensor menyusuri tepi kiri hidung. Model v16 (0 tabrakan), render, artifact v16, dan `pcb-utama.kicad_pcb`
  (DRC 0) diperbarui.
- MCP KiCad disambungkan ulang (path lama di `C:\Users\revis\Documents` → repo `C:\ITS\Line-Follower-Racer`).
- **Layout PCB utama**: 21 footprint ditempatkan sesuai model v16, routing pertama dengan FreeRouting (skrip di
  `hardware/tools/autoroute/`), GND pour F.Cu + B.Cu. DRC 0 unconnected; tersisa 11 error dari footprint pustaka
  Q1 (TO-92 rapat → ganti `TO-92_Inline_Wide`) dan SW1 (pad pemasang 0,25 mm), menunggu user.

## 21/10/2026
- Aturan cetak PCB dari tempat cetak user (jalur 0,3 mm) + template setting KiCad.
- Outline PCB sensor simetris dari layout user (DXF + gambar ukuran).
- Mux jadi IC CD74HC4067 SOIC-24W disolder langsung.
