# Audit laporan Google Doc (16/12/2026)

Dokumen: Google Doc kelompok `1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA` (dibaca 16/12/2026, hanya dibaca, tidak diubah,
karena sedang diisi anggota lain). Dicocokkan dengan repo dan `docs/logbook/logbook-utama.md`.

## A. Isian kuning (28 tempat)

| Bagian | Isian | Yang harus diisi | Siapa / dari mana |
|---|---|---|---|
| Lembar pengesahan | `16` Desember 2026 | Tanggal laporan diserahkan | Kelompok |
| Lembar pengesahan | `[isi NIP]` | NIP Bu Fira Aulia | Tanya dosen / web departemen |
| Tabel 1.2 no. 3 | `[dasar angka dari charter G1]` | Alasan simpangan baku ≤ 5% | Charter G1 (kalau tidak ada: tulis alasan sendiri, mis. selisih waktu antar putaran tidak boleh lebih dari 1 dari 20) |
| Tabel 1.2 no. 4 | `[dasar angka dari charter G1]` | Alasan ≥ 95% | Charter G1 |
| Tabel 1.2 no. 6 | `[cek]` | Cek ulang: kubus 40 mm, batas 30 mm | Guidebook [2] (sisi kubus 4 cm sudah benar) |
| Tabel 2.1 no. 1–8 | `[... mm/m/s/%/ms/V]` (Terukur + Selisih) | Hasil uji di robot, rata-rata ≥ 3 ulangan | Setelah mux diperbaiki dan uji sasaran dijalankan |
| Tabel 2.1 no. 10 | `[jumlah logbook terunggah dari 16]` | Jumlah logbook yang sudah diunggah | Folder logbook Drive |
| Paragraf sesudah Tabel 2.1 + Lampiran E | `[folder data]` | Tautan folder data uji (.csv, foto, video) | Buat folder di Drive |
| Tabel 2.2 Lintasan uji | `[isi status]` | Sudah/belum dibuat lintasan lakban fisik | Kelompok |
| Tabel 2.2 Laporan mingguan | `[isi status]` | Status logbook mingguan | Kelompok |
| 2.2.2 Sistem kendali | `[isi setelah tuning di lintasan]` | Kp, Kd, kecepatan hasil setel | Setelah tuning |
| Tabel 2.17 baris Terbaik | `[... %]` | Persen perbaikan waktu tempuh | Setelah tuning |
| Kesimpulan | `[perbarui setelah pengujian menyeluruh]` | Status akhir sasaran | Setelah uji |
| Lampiran A | `[isi peran]`, `[isi]` (8 sel) | Peran dan tugas utama tiap anggota | Kelompok (pilihan peran di bawah tabel) |
| Lampiran D (SOP) | `[belum diputuskan]` | Cara mulai robot tanpa laptop | Keputusan kelompok (usulan: tombol BOOT GPIO0, firmware belum ada) |
| Lampiran E | `[folder Drive]` | Tautan folder dokumentasi kegiatan | Drive |
| Lampiran G | `[Lampirkan berita acara ...]` | Berita acara G4, demo akhir, serah terima | Setelah acara |

Tidak berwarna kuning tetapi juga masih kosong: Tabel 2.11 kolom PJ (WP2–WP4, WP9, WP11–WP16), Tabel 2.12 realisasi
belanja (semua kolom), Tabel 2.16 (3 ulangan), Tabel 2.17 set 2–3, Lampiran F (uji SOP oleh orang luar kelompok).

## B. Isi yang salah atau sudah tidak sesuai (perlu diubah)

Prioritas tinggi (salah fakta):
1. **1.3.1 Mikrokontroler**: teks menulis **ESP32-S3** dan **sensor jarak VL6180X**. Robot memakai **ESP32 biasa (DevKit
   30 pin)** dan **tidak ada VL6180X**. Judul "ESP32-DevKitC V4" juga perlu dicek: DevKitC V4 = 38 pin, robot 30 pin.
   Ganti isi: ESP32 dual-core 240 MHz, Wi-Fi untuk halaman kontrol, ADC1 untuk sensor dan baterai, PCNT untuk encoder,
   LEDC untuk PWM 20 kHz.
2. **Flowchart Gambar 1.3 + 4 paragraf penjelasannya (bagian 1.1)**: masih OLED + push button + "tombol start".
   Sekarang dari halaman web (Gambar 2.1 sudah benar). Gambar dan teks diganti, atau diberi keterangan "rancangan awal".
3. **Judul tidak sama**: sampul "ROBOT LINE FOLLOWER MIKRO (LFM)", pengesahan "ROBOT LINE TRACER MICRO (LFM X1)".
   Samakan.
4. **Rute terpendek BFS vs Dijkstra**: 1.1 menulis Dijkstra, 2.2.6 menulis BFS. Library robot (`LfRoute.cpp`) =
   **Dijkstra**; simulasi Python (CoppeliaSim/uji 2D) = BFS/Dijkstra. Ubah 2.2.6 jadi Dijkstra; Tabel 2.8 boleh tetap
   "rute terpendek" tanpa nama algoritma, atau tulis "Dijkstra" sesuai 1.1.
5. **SOP kalibrasi (Lampiran D)**: masih "pilih lama 3–30 detik ... semua 12 sensor OK". Sekarang ada tombol
   **Kalibrasi S1–S6 dan S7–S12** (16/12), lama bawaan 10 detik, sensor gagal dimatikan (robot boleh jalan bila S6/S7
   baik dan maks. 2 gagal). Tambah langkah kalibrasi per bagian.

Prioritas sedang (tidak konsisten di dalam laporan):
6. **Penomoran bagian campur**: Bab 2 memakai 2.1, 2.2.1–2.2.9, lalu huruf J–Q. Rujukan "bagian C" (keseimbangan, ada di
   2.2.3), "bagian G" (simulator, ada di 2.2.7), "bagian Q" tidak cocok dengan judul. Pilih satu gaya; ubah rujukannya.
7. **2.2.3 "Perancangan dan perhitungan"** bukan heading (teks biasa), jadi tidak masuk daftar isi. Jadikan Heading 3.
8. **Urutan tabel**: Tabel 2.19 (saringan noise, 2.2.6) muncul sebelum Tabel 2.18 (bagian Q). Tukar nomornya.
9. **Daftar isi** kosong / belum diperbarui: Sisipkan → Daftar isi, atau klik perbarui.
10. **2.2.9 Anggaran**: kalimat terakhir "Realisasi belanja." terpotong. Lengkapi (mis. "Realisasi belanja ada di Tabel 2.12").
11. **Torsi** dihitung dengan massa 0,34 kg, sedangkan Tabel 1.1/2.5/2.13 menulis ±315 g (±335 g berpemberat). Tidak
    salah (lebih aman), tetapi tulis alasannya atau samakan ke 0,335 kg.
12. **Lampu sensor 12 LED putih** (dirancang 16/12): belum masuk Tabel 2.4 anggaran daya (±12 × 9–15 mA = +110–180 mA di
    5 V) dan massa. Tambahkan kalau lampu jadi dipasang.
13. **Kata kunci** "kendali PID", padahal isi = PD. Boleh "kendali PD".
14. **Tabel 1.2** punya kolom ketujuh kosong tanpa judul. Hapus kolomnya.
15. **Tabel 2.15 no. 2**: "BMS 2S ;" ada spasi sebelum titik koma.
16. **Rekomendasi**: "membuat rute arena IARC setelah ukuran arena asli diketahui" → rute arena IARC sudah ada di simulator
    web (16/12, 10/10 lulus, ukuran masih perkiraan dari gambar guidebook). Tulis begitu.
17. **Tabel 2.2 Firmware** uji di robot berhenti di 14/12; tambah 16/12 (kalibrasi 12 sensor dibagi dua, uji kanal mux,
    uji rute simpang 3×, ikut garis 1×).

## C. Sudah benar / sudah ikut keadaan terbaru

Status per 16/12 (BELUM TERBUKTI), temuan kaki 14–15 mux (MUX_S2 ke GND) + Tabel 2.18, saringan noise, PCB sensor THT
rev A (8 via, tanpa PTH), anggaran daya dari datasheet, analisis bahaya, rumusan optimasi pemberat, pin ESP32.
