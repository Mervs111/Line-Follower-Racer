# Ukur putih 21/12 dan kalibrasi terkunci baru (S1–S7)

Keluhan user 21/12: sensor "fluktuasi gajelas" walau tidak ada garis, lalu "S1–S6 masih kurang bagus kalibrasinya".
Data dibaca Claude lewat USB (COM6, perintah `raw`, ±12 bacaan per detik). Kolom pertama berkas = detik sejak mulai rekam.

## Rekaman

| Berkas | Keadaan |
|---|---|
| `sensor-mentah-21-12-a.txt` | Baterai mati (0,00 V, hanya USB). 0–85 s robot diam: S6–S8 **4095** (gelap total), lainnya 1450–3370, berubah hanya ±20–40. 110–150 s robot dipegang / disenter: S6–S8 turun ke ±2400 saat disenter, jadi fototransistornya hidup. |
| `sensor-mentah-21-12-b.txt` | 0–37 s: S4–S6 yang 4095 (bagian gelap pindah, jadi bukan LED mati). 40–78 s: robot diutak-atik user (baterai dinyalakan, hidung ditekan). **80–120 s robot diam di lantai putih, baterai 7,81 V: tidak ada sensor yang 4095.** |

Kesimpulan: nilainya tidak bergoyang (simpangan baku 12–19 saat diam). Yang salah adalah letak / cahayanya: sesudah
robot ditaruh ulang dengan baterai menyala, semua sensor normal. Sisi kiri tetap membaca lantai lebih gelap dari
ukur putih 20/12, sisi kanan lebih terang.

## Putih 85–120 s (rekaman b) + 3 s sesudahnya, 381 bacaan

| Sensor | Rata-rata | Simpangan baku | Persentil 99 | Kunci 20/12 | Terbaca di putih dengan kunci 20/12 (0–1000) | Kunci baru |
|---|---|---|---|---|---|---|
| S1 | 3110 | 14 | 3136 | 2727 | 213 | **3136** |
| S2 | 2763 | 17 | 2819 | 2294 | 261 | **2819** |
| S3 | 2715 | 14 | 2743 | 1535 | 656 | **2743** |
| S4 | 2801 | 16 | 2836 | 1833 | 538 | **2836** |
| S5 | 2589 | 18 | 2613 | 2161 | 238 | **2613** |
| S6 | 2220 | 19 | 2303 | 1594 | 348 | **2303** |
| S7 | 2450 | 12 | 2480 | 2239 | 117 | **2480** |
| S8 | 2821 | 19 | 2851 | 2876 | 0 | 2876 (tetap) |
| S9 | 1921 | 17 | 1977 | 2287 | 0 | 2287 (tetap) |
| S10 | 2737 | 13 | 2774 | 2992 | 0 | 2992 (tetap) |
| S11 | 3161 | 16 | 3225 | 3388 | 0 | 3388 (tetap) |
| S12 | 1996 | 18 | 2042 | 2890 | 0 | 2890 (tetap) |

Aturan sama dengan kunci 20/12 (putih = nilai **tertinggi** yang pernah terukur): kunci baru = nilai terbesar dari
kunci 20/12 dan persentil 99 hari ini. "Terbaca dengan kunci 20/12" = (rata-rata − kunci) ÷ 1800 × 1000
(`FLOOR_CONTRAST` 1800; geseran lantai 0 karena sensor ke-4 paling terang masih di bawah kuncinya). Dengan kunci baru
semua sensor terbaca 0 di lantai ini. Hitam tetap 3900.

Berlaku di paket `kirim/upload-lama/` (dibuat ulang 21/12) dan `firmware/tambalan/kamis-geser-lantai-kotak-hitam.patch`.
Robot yang sekarang masih memakai kunci 20/12 sampai paket diupload.
