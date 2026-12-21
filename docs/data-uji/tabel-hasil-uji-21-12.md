# Tabel hasil uji untuk laporan (data asli 21/12/2026)

Semua angka diambil dari kotak hitam robot (`kotak-2026-12-21_1240/`: `konsol.txt`, `ringkasan-jalan.txt`, `jNNNN.csv`) dan dari catatan
video `video-arena-21-12.md`. Tidak ada angka yang dikarang atau diubah. Program robot: versi Kamis 17/12 + tambalan 21/12 (kalibrasi
terkunci, kotak hitam, garis hilang 350 ms). Arena: Arena Mini Cobot HIMATRB ITS 2024. Kp 0,070, Kd 3,5, PWM jalan 60, rem cabang PWM 55.

Status mengikuti pedoman: **LULUS**, **GAGAL** (data lengkap tapi tidak mencapai target), atau **BELUM TERBUKTI** (data belum cukup).

## Tabel 1. Ketercapaian 10 sasaran

| No | Sasaran | Target | Hasil (data asli) | Status |
|---|---|---|---|---|
| 1 | Akurasi posisi | ≤ 2 mm | Uji geser garis di kertas milimeter belum dilakukan | BELUM TERBUKTI |
| 2 | Kecepatan rata-rata | ≥ 0,5 m/s | ±0,05–0,1 m/s, diperkirakan dari video 1–2 (skala = panjang robot, meleset ±30%); PWM jalan rata-rata 46–56 dari 255 | GAGAL |
| 3 | Keterulangan waktu | simpangan baku ≤ 5% | 4× program index yang sama: 13,12 / 13,18 / 13,62 / 10,22 s, rata-rata 12,54 s, simpangan baku 1,56 s = **12,4%**. Posisi start tidak dicatat | GAGAL |
| 4 | Deteksi simpang | ≥ 95% dari ≥ 40 simpang | Paling banyak 21 simpang dilewati (5 program index × 3 + rute contoh 6 indeks, Tabel 3), di bawah syarat 40, belum dihitung satu per satu | BELUM TERBUKTI |
| 5 | Path planning | 10 dari 10 | 6 percobaan (1 rute contoh + 5 program index): **5 selesai, 1 gagal** ("garis tidak ketemu saat belok") = 83%. Belokan di simpang yang benar hanya terlihat di video 1–2 | GAGAL |
| 6 | Error berhenti | ≤ 30 mm | Jarak titik berhenti belum diukur | BELUM TERBUKTI |
| 7 | Berhenti sesudah garis hilang | ≤ 1 s | 4 jalan: **366–419 ms**, rata-rata 389 ms (Tabel 2, ketelitian ±40 ms) | **LULUS** |
| 8 | Motor mati saat baterai lemah | < 3,2 V per sel | Baterai terendah selama jalan 6,98 V (3,49 V/sel), pemutus belum pernah bekerja | BELUM TERBUKTI |
| 9 | Biaya | ≤ Rp1.000.000 | RAB Rp937.390 | **LULUS** |
| 10 | Dokumentasi | lengkap | Logbook, laporan, panduan, repo GitHub | dinilai dari dokumen |

## Tabel 2. Rekaman ikut garis (kotak hitam, 25 sampel per detik)

"Garis terlihat" = persen sampel saat motor jalan yang punya ≥ 1 sensor di atas ambang 500. "Simpangan rata-rata" = rata-rata |posisi
garis| × 41,39 mm / 1000 (jarak garis dari tengah robot menurut sensor). "Garis hilang → berhenti" = dari sampel terakhir yang melihat garis
sampai motor berhenti.

| Jalan | Lama (s) | Berhenti karena | Baterai awal → terendah (V) | Garis terlihat | Simpangan rata-rata (mm) | Garis hilang → berhenti (ms) |
|---|---|---|---|---|---|---|
| j0002 | 23,0 | dihentikan dari web | 7,44 → 7,23 | 82% | 7,0 | – |
| j0003 | 16,9 | garis hilang | 7,40 → 7,27 | 74% | 8,2 | 419 |
| j0004 | 4,9 | garis hilang | 7,45 → 7,26 | 63% | 14,0 | 388 |
| j0005 | 28,1 | dihentikan dari web | 7,45 → 7,18 | 67% | 9,7 | – |
| j0006 | 14,8 | dihentikan dari web | 7,41 → 7,23 | 72% | 7,4 | – |
| j0007 | 18,8 | garis hilang | 7,42 → 7,30 | 88% | 5,7 | 366 |
| j0008 | 15,6 | dihentikan dari web | 7,45 → 7,22 | 82% | 5,3 | – |
| j0009 | 18,7 | dihentikan dari web | 7,42 → 7,25 | 82% | 5,7 | – |
| j0010 | 15,8 | dihentikan dari web | 7,42 → 7,25 | 91% | 6,1 | – |
| j0011 | 13,6 | dihentikan dari web | 7,46 → 7,30 | 95% | 4,1 | – |
| j0012 | 16,4 | dihentikan dari web | 7,46 → 7,26 | 57% | 8,8 | – |
| j0013 | 8,5 | dihentikan dari web | 7,38 → 7,23 | 63% | 3,7 | – |
| j0014 | 15,3 | garis hilang | 7,38 → 6,98 | 85% | 6,6 | 382 |
| j0015 | 6,4 | dihentikan dari web | 7,38 → 7,14 | 92% | 7,4 | – |

Ringkasan: 14 jalan ikut garis, total 216,7 s (rata-rata 15,5 s per jalan). 10 dihentikan sendiri dari web, 4 berhenti otomatis karena
garis hilang. Simpangan rata-rata 3,7–14,0 mm.

## Tabel 3. Rute dan program index (log konsol robot)

| No | Program | Hasil | Lama |
|---|---|---|---|
| 1 | Rute contoh 6 indeks (j0001) | Selesai: berhenti di tujuan, indeks 6/6 | 16,2 s |
| 2 | Program index: simpang 1 kiri, simpang 2 kanan, simpang 3 berhenti | Selesai | 13,12 s |
| 3 | sama | **Gagal: garis tidak ketemu saat belok** | 5,23 s |
| 4 | sama | Selesai | 13,18 s |
| 5 | sama | Selesai | 13,62 s |
| 6 | sama | Selesai | 10,22 s |

"Selesai" = robot menjalankan semua indeks sampai akhir program menurut log. Apakah belokannya terjadi di simpang yang benar tidak
tercatat di log. Yang terlihat di video (tanggal rekam dan program tidak tercatat, kemungkinan versi sebelum 21/12): video 1 (sampai
FINISH 1) dan video 2 (path planning belok kiri) benar.

## Batasan data

- Pada pagi-siang 21/12 bacaan sensor sebagian kembar (S1 = S5, S7 = S11; `sensor-mentah-21-12-*.txt`). Waktu persisnya relatif terhadap
  jalan di atas tidak diketahui.
- Kecepatan dan jarak berhenti tidak diukur langsung (kotak hitam tidak menyimpan encoder). Sasaran 1, 4, 6, 8 butuh uji terpisah
  (`panduan-uji-sasaran.md` Uji A, C, E).
