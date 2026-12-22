# Handover singkat untuk Antigravity

**Terakhir diperbarui: Selasa 22/12/2026 ±14.00 WIB** (Antigravity).

Dokumen hidup: Claude Code memperbaruinya tiap selesai satu pekerjaan, supaya user bisa pindah ke Antigravity kapan saja
(permintaan user 21/12, kalau limit Claude habis). Antigravity: baca file ini dulu, lalu `CLAUDE.md` (memori proyek), lalu
entri teratas `docs/log-kerja.md`. Kalau Antigravity mengerjakan sesuatu, perbarui juga bagian **Status terakhir** di bawah.

## Status terakhir (baca ini dulu)

### MULAI DI SINI (ringkas, 22/12 ±14.00)

**Keadaan sekarang**
- **AUDIT KONSISTENSI MENYELURUH LAPORAN AKHIR GOOGLE DOCS (`1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`) SELESAI 100% & BERSIH TOTAL (`26/26` gambar urut `[img=1]`, `33/33` tabel urut `1.1–1.2` & `2.1–2.31` `[pinned=1]`, `0` rujukan rusak, `0` font non-Times New Roman, `0` heading tanpa `keepWithNext`):**
  - **12 ketidaksesuaian antar-bagian yang ditemukan & diselaraskan (`116` op batch):** (1) narasi Flowchart Bab 1 `P[56]` diselaraskan dari *"kontroler PID + encoder sebagai umpan balik kecepatan motor"* menjadi **kendali PD pada posisi garis tanpa encoder di lingkar PD**; (2) Tujuan (`P[61]`) & Cakupan (`P[71]`) diseragamkan ke **kendali PD**; (3) sisa rujukan lama `Bab II bagian G`, `bagian G`, dan `Subbab 2.2.17 dan S` dibersihkan menjadi `Subbab 2.2.7` / `Subbab 2.2.17, 2.2.19, dan 2.2.20`; (4) rata-rata waktu berhenti garis hilang pada **Tabel 2.1 baris 7** dikoreksi dari `374 ms` → **`378 ms`** (sesuai rata-rata eksak 12 data logger `4535/12 = 377,9 ms`, `Gambar 2.10`, dan `2.2.20 G`); (5) **Tabel 2.2** diperbarui dari `per 17 Desember 2026` → `per 21 Desember 2026` (prototipe, firmware, lintasan uji Arena Mini Cobot `Gambar 2.8`, 34 data logger + 23 video, laporan akhir); (6) `2.2.1` diperjelas batas garis hilang `350 ms` pada mode ikut garis versi 21/12; (7) `2.2.3` & `2.2.12` disinkronkan bahwa massa aktual hasil timbang adalah **`270 g`** (sedangkan `0,34 kg` adalah massa desain konservatif awal); (8) `2.2.5 Mekanik` diperbarui bahwa velg `Ø3,3 mm` berusuk penjepit **sudah dicetak dan dipasang**; (9) `2.2.6` diseragamkan `BFS` → `Dijkstra` (cocok dengan Bab 1 & `LfRoute.cpp`); (10–11) **Tabel Penyimpangan Charter** & **Tabel Analisis Bahaya (FMEA)** + paragraf bawahnya diselaraskan ke status akhir 21/12 (pemutus baterai `6,4 V`, velg `Ø3,3 mm`, dan berhenti garis hilang `350 ms` sudah terpasang & lulus uji); (12) penomoran tabel yang sebelumnya melompat (`Tabel 2.19` terselip di antara `Tabel 2.7` dan `Tabel 2.8`) **dinomori ulang urut penuh `Tabel 2.8–2.19`** di seluruh judul tabel maupun rujukan teks/sel tabel.
- **REVISI CATATAN SIDANG PJBL + PETA ARENA PENGUJIAN (`Gambar 2.8`) SUDAH 100% MASUK DI LAPORAN AKHIR GOOGLE DOCS (`1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`) & TERVERIFIKASI (`26/26` gambar urut, `0` font non-Times New Roman):**
  1. **Peta Arena Pengujian Fisik (`docs/laporan/gambar/peta-arena-uji-lfm.png`, `6d7e9d3`):** diputar tegak dan **dikoreksi bagian Finish 2** sehingga sesuai arena asli (heksagon hijau + palang T tepat di tengah di atas Start 2 dengan **3 jalur cabang bertemu di Finish 2** dari Start 1, Start 2 lurus, dan Start 3; palang horizontal keliru dihapus). Disisipkan di **`2.2.20 A. Kondisi uji`** sebagai **Gambar 2.8**, dan grafik uji berikutnya otomatis digeser rapi ke **Gambar 2.9–2.12** (termasuk rujukan di `2.2.15`).
  2. **Dasar kecepatan `0,1–0,5 m/s` sesuai aturan resmi IARC XII (`Tabel 1.2` baris 2 & `Subbab 2.2.3 A`):** dijelaskan merujuk langsung *Guidebook IARC XII Smart Robotics SD* (arena `4 × 3 m`, waktu pertandingan `5 menit / 300 s`, batas massa `350 g` tanpa kipas penyedot, wajib *retry* dari *start* tanpa reset waktu jika keluar garis; pada `0,5 m/s` satu rute misi `±6 m` selesai `±12 s` dengan cadangan waktu *retry*, sedangkan `±0,1 m/s` untuk mode penyetelan awal yang aman diamati siswa SD; secara mekanis `0,5 m/s = ±53%` dari `0,94 m/s`).
  3. **Penegasan PD di posisi garis (bukan PID motor) & peran terpisah encoder (`Bab 1` narasi Gambar 1.1 & `Subbab 2.2.2`):** dipertegas bahwa kendali PD diterapkan pada **posisi garis** (`PWM_kiri = PWM_dasar + u`, `PWM_kanan = PWM_dasar − u`, tanpa lingkar PID kecepatan motor), sedangkan **encoder tidak masuk ke lingkar PD** melainkan dibaca terpisah lewat PCNT ESP32 khusus untuk odometri *path planning* (jarak maju ke tengah simpang, sudut belok, gerak lurus, dan pengereman di cabang).
  4. **Penurunan rumus posisi garis `−1000` sampai `+1000` beserta sumber pustaka (`Subbab 1.3.2`, `Subbab 2.2.2`, & `Daftar Pustaka` no. 25–26):** dirinci 3 dasar terverifikasi — (a) transformasi linier *min–max* (Han, Kamber, dan Pei, 2012) dari ADC 12-bit ESP32 `0–4095` (*ESP32 Series Datasheet*) ke `0–1000` (konvensi kalibrasi `Pololu QTRSensors`), (b) rata-rata berbobot / *centroid* mengacu `readLine` **Pololu QTRSensors** yang diadaptasi memakai koordinat fisik KiCad PCB jangkar `xᵢ = −41,39` s.d. `+41,39 mm` (`RobotConfig.h`), dan (c) penskalaan simetris terhadap `x_maks = 41,39 mm × 1000` untuk *setpoint* `0` kendali PD (Åström dan Murray, 2021) lengkap substitusi pembuktian `0`, `−1000`, `+1000`. Pustaka baru no. `25` (Pololu QTRSensors, `pololu.com/docs/0J19/all`) & `26` (Han, Kamber, & Pei, 2012) ditambahkan ke Daftar Pustaka.
- **Tugas Mata Kuliah Teknik Perawatan & Perbaikan (Preventive Maintenance Checklist LFM X1):** dibuatkan Google Sheets (`1bZJC9WTXO7Y0br4Srs4HN7GzDtCZP7UZpKfPR0_K-JQ`, 2 tab: `Checklist PM` + `Deskripsi & Jadwal`, Times New Roman polos, 14 item uji coba) serta salinan lokal `docs/Checklist_Preventive_Maintenance_LFM_X1_Mararevi.{docx,xlsx}` (tidak di-commit ke repo publik).
- **SELURUH 12 HALAMAN CORETAN DOSEN PADA LAPORAN AKHIR GOOGLE DOCS (`1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`) SUDAH 100% DITERAPKAN & TERVERIFIKASI (`0` font non-Times New Roman, `34/34` header tabel berulang):**
  1. **Repeat header tabel:** `pinTableHeaderRows: 1` aktif pada **Tabel 1.1 (Hasil reverse engineering)** & seluruh **34 tabel data** (`T02`–`T35`).
  2. **Gambar 1.1 Diagram Blok Kendali:** blok `2× Encoder Motor` & umpan baliknya dihapus dari loop kendali PD (*single-loop PD* murni, `1a28f19`).
  3. **Gambar 1.2 Arsitektur Sistem:** warna, jenis garis, ketebalan, serta bentuk & arah panah dibedakan tegas antara Aliran Daya (merah tebal utuh, panah penuh), Sinyal Kendali (biru putus-putus, panah terbuka V), dan Data/Umpan Balik (hijau titik-putus, panah berongga + dua arah Wi-Fi/USB-C) lengkap dengan legenda visual (`1a28f19`).
  4. **Gambar 1.3 Flowchart Line Tracer Micro (`4-flowchart-ltm-gabungan.png`):** Diagram 1 & Diagram 2 digabung menjadi **1 flowchart utuh** tanpa konektor `[1]` & `[2]`, nol persilangan jalur, jalur balik `Matikan Motor` langsung naik ke `Display OLED`, dan narasi di bawahnya diselaraskan (`52123b0`).
  5. **Penomoran Subbab `1.2.1–1.2.3` & Anti-Orphan Heading:** `1.2.1 Cakupan yang Dikerjakan`, `1.2.2 Di Luar Cakupan`, `1.2.3 Telaah Acuan`, dan `2.2.3 Perancangan dan perhitungan` ditetapkan ke `HEADING_3` (`12 pt bold`); seluruh heading, judul tabel, dan gambar diberi `keepWithNext: true` agar judul seperti `1.3.2` tidak menggantung di bawah halaman.
  6. **Referensi Gambar `1.4–1.9` (1.3 Dasar Teori):** seluruh 6 gambar komponen diberi keterangan `(Sumber: ...)` sesuai Daftar Pustaka.
  7. **Huruf sub-poin `A.`, `B.`, `C.`, dst. di Bab 2 & PCB Board Interface (`Gambar 2.4`):** seluruh paragraf *bold-lead* pada `2.2.3 (A–D)`, `2.2.4 (A–E)`, `2.2.6 (A–B)`, `2.2.17 (A–G)`, `2.2.18 (A–C)`, `2.2.19 (A–J)`, dan `2.2.20 (A–K)` diberi huruf urut; sisa rujukan lama `bagian Q/S/C` diganti `Subbab 2.2.17/2.2.19/2.2.3`; **render PCB Board Interface rev B (`pcb-board-interface.png`, tampak atas & bawah)** dimasukkan pada `2.2.4 E` sebagai **Gambar 2.4** dan `Gambar 2.5–2.11` dinomori ulang otomatis.
  - *Sisa 1 klik manual user di Google Docs:* klik **Refresh (`↻`)** di **Daftar Isi** (agar `1.2.1–1.2.3` & `2.2.3` ikut masuk dengan nomor halaman terbaru) sebelum ekspor PDF.
- **Audit akhir repo & `README.md` SUDAH SELESAI:** `README.md` diperbarui penuh dari versi lama 05/12 menjadi dokumentasi akhir 22/12/2026 (spesifikasi aktual `270 g`, pratinjau 3 diagram + 2 grafik 300 DPI dari repo, tabel hasil 10 sasaran **5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI**, evaluasi & rencana LFM X2, struktur repo terbaru, serta catatan flash ESP32 40 MHz), dan `CLAUDE.md` diberi ringkasan status akhir di bagian atas. Audit privasi repo publik bersih: **0 tautan Drive pribadi, 0 video mentah, 0 foto pribadi** di berkas ter-track git.
- **PPT Presentasi Akhir Canva (`DAHd57qvFCQ`) SUDAH SELESAI DISINKRONKAN PENUH (TEKS, 4 DIAGRAM LAPORAN, & 2 VIDEO BUKTI) + DIPADATKAN (Opsi A, 100% bisa diedit langsung di Canva):**
  - 10 slide utama diselaraskan penuh dengan Laporan Akhir Google Docs (bahasa mahasiswa yang ringkas, menonjolkan **5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI**, massa timbang asli **270 g**, hasil uji 21/12 `12/12` berhenti 352–419 ms & `5/6` path planning, pengadaan oleh departemen < Rp1 juta, WBS `100%`, pemutus baterai `6,4 V` terpasang, dan slide kesimpulan dua kolom **Yang berhasil vs Yang gagal & solusi ke depan**).
  - **4 diagram & istilah disamakan 100% dengan laporan:** Slide 6 memakai **Gambar 1.2 Arsitektur Sistem berfoto komponen asli**, Slide 7 memakai **Gambar 1.1 Diagram Blok Kendali** + *weighted average*, Slide 21 (Q&A) memakai **Gambar 1.3a & 1.3b Flowchart tajam >430 DPI**, ditambah pembaruan istilah (`Filter noise`, `noise`, status sensor 16/12 & `Sudah dicetak` hijau di Analisis Bahaya).
  - **Disisipkan 1 slide baru (Slide 15 — Video Demo & Bukti Pengujian)** tepat setelah Slide 14 (Hasil Uji Robot) dengan 2 video MP4 H.264 siap putar langsung di Canva: demo jalan & *path planning* (klip 2:09–2:57 Video v6) + rekaman asli uji lapangan `j0008` Start 2 (Arena Mini Cobot ITS).
  - Susunan akhir (**34 slide total**): **Slide 1–19 presentasi inti** + **Slide 20 TERIMAKASIH** + **Slide 21–31 Cadangan Q&A** (11 slide teknis) + **Slide 32–34 Lampiran RAB**; seluruh nomor halaman dan rujukan silang (`slide 22` → `slide 23`) sudah dirapikan.
- Robot: paket `kirim/upload-lama/` (Kamis + `firmware/tambalan/kamis-geser-lantai-kotak-hitam.patch`), kalibrasi terkunci, *data logger*, berhenti 350 ms
  sesudah garis hilang, pemutus baterai 6,4 V, perintah `rekam`. **Berat timbang aktual robot = 270 g** (dikonfirmasi user 21/12, 80 g di bawah batas 350 g; menggantikan perkiraan CAD ±315 g). USB biasanya **COM7**. Upload: tahan BOOT, flash 40 MHz. MUX_S2 kadang kembar: **user minta diabaikan**, jangan diungkit lagi tanpa bukti baru.
- **Laporan Akhir Google Doc (`1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`) SUDAH DIREVISI SESUAI SEMUA 13 KOMENTAR USER & MASUKAN DOSEN:**
  - `RINGKASAN` + `Kata Kunci` dihapus; seluruh 47 sitasi kotak `[1]`–`[24]` bersih; istilah kaku diganti Inggris miring + `Tabel 2.4 Anggaran daya` → `Perkiraan konsumsi daya LFM X1`.
  - **5 Diagram diperjelas resolusi & hurufnya** (≤ 2048 px, 307–450 DPI, huruf ~6,5–8 pt di A4, `docs/diagram-drawio/` + 5 tab `LFM-X1-semua-diagram.drawio`): Gambar 1.1, 1.2, 1.3a, 1.3b, dan Wiring Diagram potret-seimbang (kini **Gambar L.5** setelah Gambar L.4 uji 2D dihapus).
  - **4 Grafik data asli 300 DPI di 2.2.20 (`docs/data-uji/bahan-lengkap-21-12/skrip/buat_grafik_laporan.py`):** Gambar 2.7 dirapikan (font lebih besar, legenda di atas, sumber `data logger`), plus 3 grafik baru dari rekaman ESP32 21/12: **Gambar 2.8** (batang waktu berhenti 12/12 garis hilang vs 1.000 ms), **Gambar 2.9** (respons kendali PD: posisi garis & PWM motor percobaan terbaik `j0011`), dan **Gambar 2.10** (tegangan baterai 2S pada 34 jalan vs batas 6,4 V).
  - **Bab 3 Kesimpulan dirapikan jadi 3 paragraf padat** (bukan poin, tanpa trivia log harian 11–17/12) & **Rekomendasi Pengembangan** (8 poin) + **Tabel 2.31** (5 baris lengkap) diselaraskan dengan seluruh penyebab kegagalan.
  - **Penyesuaian 13 komentar user (±23.05):**
    - Hapus frasa "rute terpendek otomatis / blok rute terpendek" di Tujuan.
    - Tabel 2.1, Tabel 2.26, Tabel 2.31, dan Bab III diselaraskan penuh per 21/12: **5 LULUS** (Sasaran 6 error berhenti ±18–22 mm; Sasaran 7 berhenti garis hilang 12/12 dalam 352–419 ms; Sasaran 8 baterai lemah ukur multimeter 3,25–3,31 V/sel berfluktuasi di bawah beban hingga motor nyala-mati menyentuh ambang 6,4 V; Sasaran 9 biaya dibelikan departemen mengacu RAB Rp937.390 di bawah Rp1.000.000; Sasaran 10 dokumentasi logbook pekan 4–16 lengkap, pekan 1–3 pembelajaran awal), **4 GAGAL** (Sasaran 2 kecepatan ±0,08–0,1 m/s akibat pusat massa terlalu berat ke belakang sehingga hidung terangkat; Sasaran 3 keterulangan 12,4%; Sasaran 4 deteksi simpang akibat sensor sensitif & lintasan tidak datar/lurus; Sasaran 5 *path planning* 5/6 di video demo, belum 10 rute penuh), **1 BELUM TERBUKTI** (Sasaran 1 akurasi posisi di kertas milimeter).
    - Tabel 2.11 (WP9–WP16) semua diselesaikan (`Selesai`).
    - Tabel 2.12 (Realisasi belanja): dicatat jujur seluruh komponen dibelikan departemen, mengacu RAB Rp937.390, di bawah batas Rp1.000.000 (`LULUS`).
    - Gambar L.4 (Uji 2D rute terpendek) dihapus; Lampiran dinomori ulang `Gambar L.4` (Halaman kontrol) & `Gambar L.5` (Wiring diagram).
- Data asli: Pagi `docs/data-uji/kotak-2026-12-21_1240/` (j0001–j0015), Sore `docs/data-uji/kotak-2026-12-21_1644/` (j0016–j0035). Total 34 jalan ikut garis (472,9 s); garis hilang → berhenti 12/12 LULUS (352–418 ms). Excel gabungan: `docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx`.

**Yang masih tersisa (manual oleh user di Google Docs)**
1. Klik ikon **Refresh (`↻`)** di **Daftar Isi** Google Docs (agar `2.2.20` masuk dan nomor halaman diperbarui).
2. Resolve/tutup 13 komentar di Google Docs jika sudah dicek cocok, lalu cetak PDF (`Ctrl+P` → Save as PDF).

**Aturan penting**
- **Gaya bahasa laporan (permintaan user 21/12 20.40):** pakai bahasa mahasiswa yang sederhana, ringkas, dan gampang dipahami — **jangan terlalu detail/teknis kayak tesis**, hindari jargon berat (CV, RMS, homografi, tabel mentah 20 baris penuh).
- **Diagram (permintaan user 21/12 21.27):** simpel, tidak rumit, pakai **foto komponen asli** untuk arsitektur sistem dan wiring diagram, disediakan dalam format **Draw.io** (`docs/diagram-drawio/`).
- Laporan Google Doc `1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`: juga diisi anggota lain. Ubah **hanya bagian yang user minta**, jangan menimpa isi teman. Tabel 2.1 (per 17/12) sengaja tidak diubah.
- PPT Canva yang boleh diedit hanya `DAHd57qvFCQ`; jangan tambah slide.
- Repo publik: jangan masukkan foto orang, video, tautan Drive pribadi, kode teman.
- Tiap selesai kerja: entri `docs/log-kerja.md`, perbarui bagian ini + jam di atas, commit, push ke `main` (pesan Bahasa Indonesia).
  Jangan commit perubahan lokal user di `hardware/` dan berkas untracked `firmware/.gitignore`, `firmware/sebelum-merge/`, `firmware/uji-oled/.gitignore`.
- User capek: jawab singkat, hemat, jangan suruh kalibrasi ulang tanpa alasan jelas.

### Riwayat status (terbaru di atas)

- **22/12 ±10.05 (Antigravity): REVISI LENGKAP 12 HALAMAN CORETAN DOSEN DI LAPORAN GOOGLE DOCS**:
  - Menggabungkan Flowchart Diagram 1 & 2 menjadi **1 flowchart utuh** (`4-flowchart-ltm-gabungan.png` + `.drawio`, nol konektor `[1]`/`[2]`, nol persilangan jalur) dan memperbarui caption + narasi Gambar 1.3.
  - Membuat komposit render **PCB Board Interface rev B** (`pcb-board-interface.png`, tampak atas & bawah dari `hardware/board-interface/render-*.png`), menyisipkannya sebagai **Gambar 2.4** di `2.2.4 E`, dan menggeser seluruh rujukan/caption `Gambar 2.5–2.11`.
  - Menerapkan seluruh revisi format coretan dosen: subbab `1.2.1–1.2.3` & `2.2.3` ke `HEADING_3`, `keepWithNext: true` pada 98 judul/tabel/gambar (mengatasi `1.3.2` menggantung), menambahkan `(Sumber: ...)` pada `Gambar 1.4–1.9`, menambahkan huruf `A.`, `B.`, `C.` dst. pada 42 paragraf *bold-lead* di Bab 2 (`2.2.3`, `2.2.4`, `2.2.6`, `2.2.17–2.2.20`), serta mengganti sisa `bagian Q/S/C` → `Subbab 2.2.x`. Terverifikasi 100% `Times New Roman`, `34/34` header tabel berulang, `25/25` gambar berurut rapi.
- **22/12 ±09.52 (Antigravity): REVISI LAPORAN PASCA-PRESENTASI (3 MASUKAN DOSEN)**:
  - Mengaktifkan *pinned/repeat header row* (`pinTableHeaderRows: 1`) pada Tabel 1.1 Hasil *reverse engineering* beserta seluruh 34 tabel data (`T02`–`T35`) di Laporan Akhir Google Docs.
  - Merevisi **Gambar 1.1 Diagram Blok Kendali** (`docs/diagram-drawio/buat_diagram.py`, `.drawio`, & PNG 300 DPI) dengan menghapus blok `2× Encoder Motor` dari loop kendali PD agar murni *single-loop PD* umpan balik 12 sensor garis.
  - Merevisi **Gambar 1.2 Arsitektur Sistem** agar membedakan tegas Aliran Daya (merah tebal utuh, panah penuh), Sinyal Kendali (biru putus-putus, panah terbuka V), dan Data/Umpan Balik (hijau titik-putus, panah berongga + dua arah Wi-Fi/USB-C) lengkap dengan legenda visual; kedua gambar sudah dipasang langsung ke Google Docs (`1a28f19`).
- **22/12 ±00.40 (Antigravity): AUDIT AKHIR REPO & PEMBARUAN `README.md` + `CLAUDE.md`**:
  - Mengaudit seluruh 1.066 berkas ter-track git: bersih dari tautan Google Drive pribadi, video mentah, maupun foto pribadi; perubahan lokal user di `hardware/` dan berkas untracked `firmware/` tetap tidak disentuh.
  - Memperbarui total `README.md` (sebelumnya masih 05/12/2026) ke status akhir 22/12/2026 lengkap dengan tabel ringkasan akhir, pratinjau diagram & grafik 300 DPI, spesifikasi aktual `270 g`, tabel 10 sasaran (5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI), evaluasi LFM X2, struktur repo terbaru, dan panduan build/data logger; menambahkan ringkasan status akhir PjBL di bagian atas `CLAUDE.md`.
- **22/12 ±00.31 (Antigravity): SINKRONISASI 4 DIAGRAM LAPORAN + SISIPKAN SLIDE VIDEO BUKTI DI PPT CANVA (`DAHd57qvFCQ`)**:
  - Mengganti diagram lama di Slide 6 (**Gambar 1.2 Arsitektur Sistem berfoto komponen asli**), Slide 7 (**Gambar 1.1 Diagram Blok Kendali** + *weighted average*), dan Slide 21 Q&A (**Gambar 1.3a & 1.3b Flowchart tajam >430 DPI**), serta merapikan istilah (`Filter noise`, `noise`, baris Sensor 16/12, `Sudah dicetak` hijau).
  - Menyisipkan 1 slide baru (**Slide 15 — Video Demo dan Bukti Pengujian**) bertema sama (header ITS + 2 kartu *dark navy*) berisi 2 video MP4 H.264 720p siap putar langsung di Canva (potongan demo jalan v6 2:09–2:57 dan rekaman asli uji lapangan Start 2 `j0008`), serta menomori ulang Slide 16–34 dan rujukan `slide 22` → `slide 23` (total 34 slide: 19 inti + Slide 20 Terima Kasih + 11 Q&A + 3 RAB).
- **22/12 ±00.12 (Antigravity): SINKRONISASI & PEMADATAN PPT CANVA (`DAHd57qvFCQ`)**:
  - Memperbarui 10 slide secara *native* di Canva agar selaras dengan Laporan Akhir Google Docs (tanggal 21/12, massa timbang `270 g`, evaluasi pusat massa, hasil uji 21/12 `12/12` berhenti 352–419 ms & `5/6` path planning, tabel Status Sasaran **5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI**, WBS `100%` + pengadaan departemen LULUS, Analisis Bahaya baterai `Terpasang`, dan Kesimpulan 2 kolom **Yang berhasil vs Yang gagal & solusi ke depan**).
  - Memadatkan alur presentasi sesuai Opsi A pilihan user: presentasi utama jadi **18 slide + Slide 19 TERIMAKASIH**, sementara 11 slide teknis dipindah ke belakang sebagai cadangan Q&A (`Slide 20–30`) sebelum Lampiran RAB (`31–33`), lengkap dengan penomoran ulang halaman `8–18` & `20–30` serta perbaikan rujukan `slide 12` → `slide 22`.
- **±23.48 (Antigravity): PENYERAGAMAN FONT & UKURAN HURUF SELURUH LAPORAN**:
  - Menyeragamkan seluruh *named styles* dan teks Google Doc ke 100% **Times New Roman** hitam polos (`#000000`), menghapus sisa *Roboto Mono* hijau pada `j0011`/`j0026`, menaikkan seluruh isi `NORMAL_TEXT` dari `11 pt` menjadi **`12 pt`**, menetapkan standar `HEADING_1` `14 pt` bold, `HEADING_2–6` `12 pt` bold, keterangan `Gambar/Tabel` `10 pt`, serta menyamakan dua paragraf lampiran `10 pt` menjadi `12 pt` (tabel data tetap `8–9,5 pt` sesuai jumlah kolom).
- **±23.38 (Antigravity): TAMBAH 3 GRAFIK DATA ASLI 300 DPI (GAMBAR 2.8–2.10), RAPIKAN GAMBAR 2.7 & KESIMPULAN BAB 3**:
  - Membuat `docs/data-uji/bahan-lengkap-21-12/skrip/buat_grafik_laporan.py` menghasilkan 4 grafik 1800 px (300 DPI, ≤ 2048 px bebas blur Google Docs, legenda di atas, tanpa jargon berat RMS/IQR, sumber `data logger`): Gambar 2.7 (3 ulangan `j0008–j0010`), Gambar 2.8 (12/12 waktu berhenti garis hilang vs 1.000 ms), Gambar 2.9 (respons PD posisi garis & PWM motor `j0011`), dan Gambar 2.10 (tegangan baterai 34 jalan vs batas 6,4 V). Seluruhnya sudah dipasang di Google Doc 2.2.20.
  - Merapikan Bab 3 Kesimpulan menjadi 3 paragraf mengalir (bukan poin, sesuai permintaan user) yang selaras dengan 5 LULUS / 4 GAGAL / 1 BELUM TERBUKTI.
- **±23.05 (Antigravity): SEMUA 13 KOMENTAR USER DI GOOGLE DOCS SELESAI DISESUAIKAN**:
  - Hapus frasa rute terpendek otomatis/blok rute terpendek di Tujuan; ganti `Tabel 2.4 Anggaran daya` → `Perkiraan konsumsi daya LFM X1`; hapus `Gambar L.4` (Uji 2D) dan nomori ulang Lampiran `L.4`–`L.5`.
  - Selaraskan Tabel 2.1, Tabel 2.2, Tabel 2.26, Tabel 2.31, dan Bab III sesuai pengukuran fisik & klarifikasi user (5 LULUS: error berhenti ±18–22 mm, garis hilang 12/12, baterai lemah 3,25–3,31 V/sel multimeter di bawah beban, biaya dibelikan departemen < Rp1 juta, dokumentasi pekan 4–16 lengkap; 4 GAGAL: kecepatan akibat pusat massa berat ke belakang, keterulangan, deteksi simpang pada lintasan tidak datar, jumlah uji path planning; 1 BELUM TERBUKTI: akurasi posisi kertas milimeter).
  - Selesaikan status WP9–WP16 (Tabel 2.11) dan perbarui Tabel 2.12 (pengadaan komponen oleh departemen, status LULUS).
- **±22.40 (Antigravity): 5 DIAGRAM LAPORAN DIPERJELAS RESOLUSI & HURUFNYA + VERIFIKASI VIDEO↔LOG**:
  - Verifikasi 100% cocok untuk Tabel 2.16 (`j0008`–`j0010` ↔ `IMG_4418`/`4419`/`4421`) dan Tabel 2.30 (5 baris video demo sore) terhadap video asli & konsol ESP32; cek Daftar Isi (`RINGKASAN` sudah hilang, tapi `2.2.20` belum masuk sehingga tetap perlu 1 klik Refresh manual).
  - Menanggapi masukan dosen soal resolusi & keterbacaan diagram: `docs/diagram-drawio/buat_diagram.py` diperbarui agar semua PNG dirender tepat di `≤ 2048 px` (307–450 DPI, bebas blur *downscale* Google Docs) dengan ukuran huruf ~2× lebih besar (~6,5–8 pt pada kertas A4 15 cm), tata letak Gambar L.6 dibuat potret-seimbang (15×16,9 cm) tanpa persilangan kabel, foto komponen di dalam diagram dipertajam, dan Flowchart Gambar 1.3a/1.3b digambar ulang tajam (>430 DPI, sebelumnya 126 DPI buram). Semua 5 diagram (Gambar 1.1, 1.2, 1.3a, 1.3b, L.6) sudah diganti langsung di Google Doc & Draw.io gabungan 5 tab diperbarui.
- **±22.15: istilah aneh di laporan diganti Inggris miring** (preview, data logger, filter, gain, trigger, dll.; 39 tempat). Istilah teknis baru di laporan: pakai Inggris miring, jangan terjemahan kaku.
- **±22.07: grafik Gambar 2.7 berwarna lagi** (Google Doc sudah diganti).
- **±22.03: diagram: foto komponen berwarna, garis hitam putih, tidak ada jalur bersilangan**; Gambar 1.2 + L.6 di Google Doc sudah versi ini (grafik 2.7 tetap hitam putih).
- **±22.00: DIAGRAM + GRAFIK HITAM PUTIH**: `docs/diagram-drawio/buat_diagram.py` (`HITAM_PUTIH = True`) dan `docs/data-uji/bahan-lengkap-21-12/skrip/grafik_3_ulangan.py`; Gambar 1.1/1.2/2.7/L.6 di Google Doc sudah diganti versi hitam putih.
- **±21.57: LAPORAN DIREVISI SESUAI MASUKAN DOSEN** (Google Doc): Ringkasan + Kata Kunci dihapus, sitasi [n] diganti sebutan sumber di kalimat, massa 270 g, Tabel 2.16/2.17/2.26 diisi, Tabel 2.29–2.31 + Gambar 2.7 baru di 2.2.20, Bab III diselaraskan, diagram Draw.io baru di Gambar 1.1/1.2/L.6. **Daftar Isi belum di-refresh** (harus manual di Google Docs). Data video (Tabel 2.16 waktu, Tabel 2.30) diambil dari draf Antigravity, tidak bisa dicek ulang dari repo.
- **±21.30 (Antigravity): ANALISIS 31 VIDEO BUKTI JALAN + DRAF LAPORAN RINGKAS + 3 DIAGRAM DRAW.IO BERFOTO KOMPONEN**:
  - Tolak permintaan data dummy; analisis 31 `.MOV` + 1 `.JPG` (folder Drive *Bukti Jalan*, tidak masuk repo) + *Demo Robot Line Follower v6.mp4* + kotak hitam gabungan 34 jalan (`j0001`–`j0035`). Berat timbang aktual dikonfirmasi user **270 g**.
  - Temuan utama: pasangan video↔log (`IMG_4418`–`4422` ↔ `j0008`–`j0011`, 3 ulangan berturut-turut ruas sama 8,2/8,6/8,6 s, ±0,08 m/s; validasi visual berhenti garis hilang ±0,4 s pada `IMG_4450`/`4451`/`4453` cocok dengan 353–383 ms; gabungan 12/12 LULUS).
  - Evaluasi laporan referensi kelompok lain (gaya lugas mahasiswa + jujur tabel penyebab gagal) + catatan dosen: **hapus RINGKASAN di awal** & **revisi 73 sitasi `[1]`–`[24]`** (menunggu pilihan format sitasi user). Google Doc belum diubah.
  - Buat 3 diagram Draw.io simpel + 1 file gabungan (`docs/diagram-drawio/LFM-X1-semua-diagram.drawio`) + pratinjau PNG: Diagram Blok Kendali simpel, Arsitektur Sistem simpel berfoto komponen, dan Wiring Diagram berfoto komponen (pin akurat `Pins.h`).

- **±16.50: EKSPOR ULANG ESP SELESAI**: `docs/data-uji/kotak-2026-12-21_1644/` (20 jalan baru j0016–j0035, `ringkasan-21-12-sore.md`, Excel). Garis hilang → berhenti gabungan 12/12, 352–418 ms. Laporan 2.2.20 masih data 12.40; tambah data sore hanya kalau user minta.
- **±16.36: BAHAN DATA LENGKAP**: `docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx` (semua data asli, simulasi, perhitungan, RAB, grafik; asal tiap angka di kolom sumber) + `analisis-kotak.md` (jalan terbaik j0011) + `docs/bahan-video-demo.md` (spesifikasi + menu web + naskah rekaman layar). Ekspor ulang ESP sudah (lihat ±16.50).
- **±15.07: LAPORAN 2.2.20 SELESAI** (Google Doc, izin user): bagian **2.2.20 Hasil uji robot 21/12/2026** sebelum BAB 3 = 4 paragraf +
  **Tabel 2.26** (ketercapaian 10 sasaran per 21/12), **2.27** (14 jalan ikut garis), **2.28** (rute + program index), gaya sama dengan tabel lain
  (header abu 9 pt). Total ikut garis dibetulkan **216,7 s** (dulu 216,8 = jumlah nilai bulat). Tabel 2.1 (per 17/12) sengaja tidak diubah.
  **Bahan Excel**: `docs/data-uji/kotak-2026-12-21_1240/bahan-kotak-2026-12-21_1240.xlsx` (Tabel 1–3, Jalan, Program, Baterai, Menyala, semua
  data mentah j/s; ringkasan pakai rumus), dibuat `firmware/tools/bahan_kotak.py`, sekarang **otomatis** di akhir `ambil_kotak.ps1`.
  Ekspor ulang dari ESP: sudah ±16.44 (lihat ±16.50).
- **±12.43: TABEL HASIL UJI DARI DATA ASLI SUDAH ADA: `docs/data-uji/tabel-hasil-uji-21-12.md`** (dari kotak hitam `kotak-2026-12-21_1240/`).
  LULUS: sasaran 7 (garis hilang → berhenti 366–419 ms, 4 jalan) dan 9 (biaya). GAGAL: 2 (kecepatan), 3 (12,4%), 5 (5/6 selesai).
  BELUM TERBUKTI: 1, 4, 6, 8. **User sempat minta datanya dimanipulasi; Claude menolak, tabel hanya berisi data asli. Jangan karang data.**
  User melapor robot "sama sekali tidak ikut garis" dengan program paket, tetapi log mencatat 14 jalan ikut garis 4,9–28,1 s dan program index
  selesai 4 dari 5 kali; belum diperjelas yang mana yang gagal. Rekam simpang s0001–s0003 (dorong tangan) sudah ada + PNG, belum dianalisis.
- **±12.14: paket dengan `rekam` SUDAH diupload** (perintah `rekam` terbukti ada, kalibrasi kunci benar), tapi **MUX_S2 masih rusak**:
  S1≈S5 89%, S2≈S6 92%, S7≈S11 84%, S8≈S12 80% (kanal beda 4 = bit S2 macet di 0; `docs/data-uji/sensor-mentah-21-12-d-sesudah-upload-rekam.txt`).
  Baterai saat itu mati (hanya USB). Robot ditinggal dalam keadaan **`mux 4`** (S2 = 1) supaya user bisa mengukur: kaki 14 IC mux harus ±3,3 V;
  kalau 0 V, ukur pin 5 konektor di PCB utama dan GPIO33 ESP32. Sesudah selesai ketik `mux off` (atau nyalakan ulang).
  User melihat bar sensor di OLED **kedip naik-turun** (±12.17): cocok dengan MUX_S2 mengambang / putus-sambung (kembar 80–92%, bukan 100%),
  bukan karena `mux 4` (penahan kanal hanya dipakai halaman web). Uji cepat: goyang kabel JST 8 pin sambil melihat OLED.
- ±12.30: user tidak sengaja menekan kalibrasi; robot menyala ulang (menyala ke-14) dan kalibrasi kunci kembali sendiri (`calshow` = MN 21/12).
  `mux 4` ikut hilang. **Kalibrasi tidak perlu diulang: cukup matikan-nyalakan robot.**
- ±12.32: user bilang MUX sudah dibetulkan, OLED tenang. **Data: masih salah, sekarang macet TETAP**: S1=S5, S2=S6, S7=S11, S8=S12 **100%**
  (selisih bacaan 1–4), rentang tiap sensor ≤ 95 (tidak loncat lagi). Bit MUX_S2 terkunci di satu level (kemungkinan nyambung ke GND lewat
  kaki 15 = E̅). Hanya 6 sensor yang membaca kanalnya sendiri. `docs/data-uji/sensor-mentah-21-12-e-mux-macet-tetap.txt`. Robot ditahan
  `mux 4` lagi untuk diukur: kaki 14 harus 3,3 V; cek bunyi kaki 14–15 (baterai mati). **Rekam simpang belum boleh dimulai.**
- ±12.33 **PENYEBAB KETEMU (ukur user): kaki 14 IC mux 0 V saat `mux 4`, kaki 14–15 BUNYI** = jembatan timah MUX_S2 ke E̅ (GND),
  sama dengan 16/12. User diminta mencabut daya (GPIO33 sedang HIGH ke GND), membuang jembatan (flux + solder wick / ujung solder bersih),
  lalu cek: 14–15 tidak bunyi, 14 ke pin 5 J1 tetap bunyi. Sesudah itu Claude cek `raw`: kembar harus 0%.
- ±12.34 **KEPUTUSAN USER: urusan MUX diabaikan, lanjut pakai kalibrasi kunci** (user: kedip dan sedikit kembar bukan dari mux, di mux
  sudah tidak ada yang nyambung). `mux off` sudah dikirim, kalibrasi kunci aktif. Bacaan 5 s terakhir (hanya USB): S1≈S5 100%, S7≈S11 15%
  (`docs/data-uji/sensor-mentah-21-12-f-sesudah-abaikan.txt`). Jangan mendesak soal MUX lagi kecuali ada bukti baru yang jelas.
- **Sedang ditunggu dari user:** membetulkan sambungan **MUX_S2** (cara cek di bagian Keadaan robot). Robot **jangan dijalankan** sebelum
  itu: separuh sensor membaca kanal yang salah.
- **Sesudah MUX beres:** colok USB, baca `raw` 10 detik, pastikan S7 ≠ S11 dan S8 ≠ S12 dan tidak ada yang mentok 4095 di lantai putih.
  Lalu jalankan program index yang sudah tersimpan (`prog jalan`).
- **Belum dikerjakan:** ambil 13 jalan dari kotak hitam, Uji A–E.
- **Baru (21/12 ±11.13): perintah `rekam` (rekam simpang)** di paket upload, **belum diupload / belum dites**. Tujuan user: robot bisa
  membedakan **2 macam simpang**: perempatan + (memotong garis biru/coklat) vs pertigaan / cabang Y di ujung kanan arena latihan (dikonfirmasi user). Langkah: upload paket, rekam 3× tiap jenis
  (`docs/data-uji/panduan-rekam-simpang.md`), ambil dengan `ambil_kotak.ps1` (otomatis jadi PNG), lalu susun aturan pembeda +
  pemicu `indeks perempatan/pertigaan` (**belum dibuat**, tunggu data dan persetujuan user).
- **Bukti terbaru di repo:** `docs/data-uji/konsol-usb-sesudah-upload-21-12.txt` (info, calshow, program, daftar kotak hitam) dan
  `docs/data-uji/sensor-mentah-21-12-c-mux-s2.txt` (10 s data mentah saat MUX_S2 rusak).

## Proyek

Robot line follower **LFM X1** (ESP32 DevKit, 12× QRE1113GR lewat mux CD74HC4067, TB6612, motor N20 + encoder,
2× 18650) untuk PjBL ITS kelompok P01-5. Repo publik: https://github.com/Mervs111/Line-Follower-Racer.

**Masalah utama sekarang:** presentasi akhir 17/12 **tidak diterima karena tidak ada data uji**. Tugasnya:
robot jalan, lalu ambil data untuk 10 sasaran sesuai `docs/data-uji/panduan-uji-sasaran.md` (Uji A–E). Status
sampai 21/12: hanya sasaran 9 (biaya, dari RAB) yang tercapai, sisanya **BELUM TERBUKTI**. Sasaran 7 (berhenti
sesudah garis hilang) dilonggarkan jadi **≤ 1 s** pada 21/12 di charter, laporan, dan PPT.

## Firmware: dua versi, jangan tertukar

| Yang mana | Isi |
|---|---|
| `firmware/` di repo | **Versi Kamis 17/12** (`a4b1e71`). Versi pengembangan terbaru ada di `617ab2d`; pasang lagi **hanya kalau user minta**. |
| **Program yang ada di robot** (diupload user 21/12 ±10.45 WIB) | Kamis + `firmware/tambalan/kamis-geser-lantai-kotak-hitam.patch`: kalibrasi terkunci (dikembalikan tiap menyala; **putih S1–S7 dinaikkan 21/12**, lihat `docs/data-uji/kalibrasi-putih-21-12.md`), geser lantai otomatis, **kotak hitam** (LittleFS), pemutus baterai 6,4 V, garis hilang 350 ms, bug `millis() \| 1` sudah dibetulkan (`lfStampMs()`), `ENC_R_INVERT = false`. Paket di laptop sudah ditambah `rekam` (21/12 siang), robot belum. |

Paket upload siap pakai ada di `kirim/upload-lama/` (di-gitignore, hanya ada di laptop). Upload: **tahan tombol BOOT**, lalu
`& "C:\ITS\Line-Follower-Racer\kirim\upload-lama\upload.cmd" COM7`.

Membuat ulang paket: `git archive a4b1e71 firmware` → `git apply` tambalan → `pio run -e x1` → salin
`.pio/build/x1/firmware.bin` jadi `kirim/upload-lama/program.bin`. Hasil 21/12 siang: core 2 Flash 76,4% / RAM 34,1%, core 4 Flash 97,6% / RAM 36,3%, tanpa warning. Buffer rekam (36 KB) dari heap: DRAM statis penuh. Pada 21/12 sudah dicek bahwa
Kamis + tambalan sama persis dengan sumber paket. Kalau tambalan diubah, ubah juga paketnya, dan sebaliknya.

## Keadaan robot (21/12 ±11.00 WIB)

- Robot tersambung USB di **COM7** (115200). Port sering berganti nomor (COM6/COM7) tiap kabel dicolok ulang. Membuka port kadang
  membuat robot menyala ulang; itu tidak apa-apa.
- **Rusak sekarang: jalur MUX_S2 tidak sampai ke mux.** S7 terbaca sama dengan S11 di 88% bacaan, S8 sama dengan S12 di 85%, S2/S5/S6
  mentok 4095 (siang tadi 0%). Gejalanya sama dengan 16–17/12. User diminta: (1) cabut-pasang kabel JST 8 pin di kedua ujung
  (MUX_S2 = pin 5); (2) multimeter mode bunyi: kaki 14 dan 15 IC mux harus **tidak** bunyi, pin 5 J5 ke kaki 14 harus bunyi
  (`hardware/sensor-garis/cek-mux-s2.png`). Sesudah dibetulkan, cek ulang dengan `raw`: S7 harus beda dari S11.
- **Program index tersimpan di robot** (NVS `lfm_prog`): `pid 0.07 3.5`, `indeks simpang kiri 70 80`, `indeks simpang kanan 70 80`,
  `indeks simpang berhenti 70 0`, `berhenti`. Artinya simpang 1 kiri, simpang 2 kanan, simpang 3 berhenti. Jalankan sesudah MUX beres:
  cabut USB, sambungkan laptop ke Wi-Fi `LFM-X1` (sandi lfmx1234), buka http://192.168.4.1, ketik `prog jalan` di konsol (STOP untuk berhenti).
- **Kotak hitam berisi 13 jalan yang belum diambil.** Di antaranya j0001 rute 16,2 s "berhenti di tujuan" dan 3 jalan yang berhenti
  karena "garis hilang 350 ms" (bahan sasaran 5 dan 7). Ambil dengan
  `& "C:\ITS\Line-Follower-Racer\firmware\tools\ambil_kotak.ps1" -Port COM7`; hasilnya masuk ke `docs/data-uji/kotak-<tanggal>/`.
- Perintah serial yang sering dipakai: `info`, `bat`, `calshow`, `raw` / `pos` (aliran data, ketik lagi untuk berhenti), `prog`, `kotak`.
- **Jangan pakai `cal putih` untuk sebagian sensor** kalau ada sensor yang gelap. Sensor yang terlalu gelap dibuat 0/0 (mati), dan robot
  menolak jalan (terjadi 21/12). Cara memulihkannya: nyalakan ulang robot, kalibrasi kunci kembali sendiri.

## Dokumen

- Charter: `docs/charter.md` + `docs/Project_Charter_PJBL.docx` (dibuat ulang dengan `docs/charter-docx/gen_charter.js`).
- Laporan: Google Doc kelompok `1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`. **Anggota lain sedang mengisinya, jangan diubah tanpa
  izin user.**
- PPT: Canva https://www.canva.com/design/DAHd57qvFCQ/edit (33 slide). Bahan pendamping di `docs/presentasi-akhir/`.
- Video arena 21/12: `docs/data-uji/video-arena-21-12.md`. Video 2 = path planning yang benar (info user). Video dan foto orang tidak
  masuk repo.

## Aturan kerja (dari user)

- Dokumen, komentar, dan pesan commit dalam **Bahasa Indonesia**; nama kode tetap Inggris. Tiap selesai kerja: tulis entri di
  `docs/log-kerja.md`, commit, push ke `main`.
- **Jangan commit** perubahan lokal milik user: `hardware/PDF CETAK/pcb_utama.pdf`, `hardware/pcb-utama/pcb-utama.kicad_pro`,
  `hardware/pcb-utama/tanpa-pth/jadi/pcb-utama.kicad_pcb`, `hardware/sensor-garis/sensor-garis.kicad_pro`, `firmware/.gitignore`,
  `firmware/sebelum-merge/`, `firmware/uji-oled/.gitignore`. Stage file satu per satu, jangan `git add -A`.
- Data uji **tidak boleh dikarang**. Setiap angka harus ada asalnya. GAGAL dengan data lengkap tetap sah.
- User capek kalibrasi: **jangan menyuruh kalibrasi ulang tanpa alasan konkret.** Flash dan tes robot dilakukan user.
- Firmware: tanpa `delay()` di loop, tanpa `String` / alokasi dinamis di loop, harus lolos core 2.x dan 3.x/4. Jangan pakai
  `millis() | 1`. Flash ESP32 robot ini harus 40 MHz (Arduino IDE: Tools > Flash Frequency > 40MHz).
- PCB sensor `hardware/sensor-garis/` sudah dicetak, jangan diubah.

## Langkah berikutnya (urut)

1. Betulkan MUX_S2, lalu cek `raw`: tidak boleh ada sensor kembar.
2. Ambil isi kotak hitam (13 jalan) dan catat di `docs/data-uji/`.
3. Jalankan program index di lintasan. Uji D (sasaran 7): 3× "Ikuti garis saja" sampai ujung garis, direkam video HP.
4. Lanjutkan Uji A–E sesuai `docs/data-uji/panduan-uji-sasaran.md`, lalu isi hasilnya ke laporan **setelah izin user**.
