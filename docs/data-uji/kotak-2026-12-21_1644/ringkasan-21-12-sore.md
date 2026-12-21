# Ekspor kotak hitam 21/12/2026 16.44 (data baru sesudah 12.40)

Sumber: `docs/data-uji/kotak-2026-12-21_1644/` (diambil lewat USB COM7, `ambil_kotak.ps1`). Robot hanya menyimpan 20 rekaman jalan terakhir,
jadi j0001–j0015 sudah tidak ada di robot; salinannya di `kotak-2026-12-21_1240/`. Semua 20 jalan di bawah dari menyala ke-24, mode ikut garis.
Tidak ada program index / rute baru. Menyala ke-19 s.d. 23 tercatat baterai 0,00 V = hanya disuplai USB.

Cara hitung sama dengan `tabel-hasil-uji-21-12.md` (garis terlihat = pola ≠ 0; simpangan = |posisi| × 41,39/1000 mm saat garis terlihat).
Kolom "garis hilang → berhenti" memakai aturan firmware (garis hilang = pola 0 dan posisi ±1000), sama dengan keputusan robot sendiri.

## Tabel 4. Rekaman ikut garis 21/12 sore (j0016–j0035)

| Rekaman | Lama (s) | Garis terlihat | Simpangan rata (mm) | PWM rata | Baterai min (V) | Berhenti karena | Garis hilang → berhenti (ms) |
|---|---|---|---|---|---|---|---|
| j0016 | 8,8 | 100% | 17,2 | 58 | 7,16 | STOP web | – |
| j0017 | 11,0 | 62% | 8,8 | 52 | 7,18 | STOP web | – |
| j0018 | 6,5 | 42% | 12,9 | 46 | 7,12 | garis hilang | 352 |
| j0019 | 12,6 | 85% | 7,1 | 47 | 7,08 | STOP web | – |
| j0020 | 16,7 | 64% | 9,2 | 45 | 6,96 | STOP web | – |
| j0021 | 14,6 | 48% | 9,7 | 45 | 6,97 | STOP web | – |
| j0022 | 8,7 | 29% | 12,3 | 46 | 7,11 | STOP web | – |
| j0023 | 14,2 | 68% | 10,6 | 51 | 7,07 | STOP web | – |
| j0024 | 20,4 | 67% | 7,6 | 45 | 7,05 | STOP web | – |
| j0025 | 7,8 | 50% | 9,5 | 44 | 7,03 | STOP web | – |
| j0026 | 11,7 | 46% | 11,3 | 48 | 6,85 | garis hilang | 354 |
| j0027 | 1,7 | 48% | 7,0 | 49 | 7,22 | garis hilang | 418 |
| j0028 | 12,6 | 58% | 12,5 | 48 | 7,0 | garis hilang | 377 |
| j0029 | 11,5 | 56% | 14,4 | 49 | 7,04 | garis hilang | 383 |
| j0030 | 20,2 | 62% | 12,9 | 52 | 7,04 | STOP web | – |
| j0031 | 9,1 | 60% | 9,8 | 49 | 7,08 | garis hilang | 353 |
| j0032 | 15,2 | 51% | 12,3 | 50 | 6,93 | STOP web | – |
| j0033 | 13,0 | 57% | 10,1 | 47 | 7,05 | garis hilang | 366 |
| j0034 | 6,5 | 74% | 14,3 | 51 | 7,12 | garis hilang | 377 |
| j0035 | 33,3 | 63% | 11,8 | 52 | 6,92 | STOP web | – |

Ringkas: 20 jalan, total 256,2 s, rata 12,8 s, terlama 33,338 s (j0035).
Garis terlihat 29%–100%; simpangan rata 7,0–17,2 mm (rata 11,1 mm); PWM rata 49; baterai terendah 6,848 V.
Berhenti karena garis hilang: 8 kali, 352–418 ms (rata 372 ms), semua ≤ 1 s.

Gabungan dengan data 12.40 (aturan firmware yang sama): 12 kali berhenti karena garis hilang, 352–418 ms, rata 374 ms → sasaran 7 (≤ 1 s) 12/12.
Catatan: dengan aturan pola ≠ 0, data 12.40 memberi 366–419 ms (angka di laporan); dengan aturan firmware 366–388 ms. Keduanya ≤ 1 s.
Dibanding jalan terbaik pagi (j0011: garis terlihat 95%, simpangan 4,1 mm), jalan sore rata-rata lebih buruk (simpangan rata 11,1 mm).
