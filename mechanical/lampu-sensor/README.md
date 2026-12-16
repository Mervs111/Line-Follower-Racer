# Lampu permanen sensor garis (16/12/2026)

Penerang untuk PCB sensor QRE rev D yang terpasang, permintaan user sesudah semua sensor membaca garis dengan baik saat
disinari senter (15/12 malam). **Belum dirakit dan belum diuji di robot.**

Panduan bergambar: https://claude.ai/artifact/7Y9KnTvGNTexvYtJM7ifk1 (`panduan.html`, dengan model 3D robot + lampu yang bisa diputar).

![lampu terpasang](lampu-dekat.png)
![dudukan dibuat tembus pandang: cahaya jatuh di bawah sensor](lampu-cahaya.png)

- **Cek dulu**: +5V di J1 pin 1–3 (4,5–5 V dari baterai) dan LED IR QRE lewat kamera HP. Kalau +5V tidak sampai, itu
  sebabnya, dan lampu ini tidak akan menyala karena memakai jalur yang sama.
- **Rangkaian**: 12 cabang paralel, +5V (J1 pin 1) → R 220 Ω → LED putih 3 mm → GND (J1 pin 3). Rel +5V ±4,65 V sesudah
  D1 dan Vf ±3,1 V → ±7 mA per LED, ±85 mA total. Kurang terang: 150 Ω; hitam ikut terang: 470 Ω.
- **Posisi**: satu LED per sensor, di depan tepi PCB, menyorot 35° ke titik lantai di bawah sensor, ujung LED 11 mm dari
  titik itu. Batas sudutnya ±45° (di atas itu terhalang tepi PCB). Dibanding 6 LED di antara sensor: dengan LED bening
  25° cahaya di bawah sensor tinggal ±1/5, jadi dipilih 12.
- **Dudukan** `stl/x1_lampu_sensor.stl` (110,7 × 33,2 × 8,5 mm, sudah di posisi cetak, atap di alas, tanpa support): 6 kaki
  di antara resistor PCB, dilem tembak, bibir menempel ke tepi depan PCB. Titik terendah 4,8 mm dari lantai.
- **Akibat ke robot**: panjang 206,6 → 218,6 mm; tambahan ±14 g (dudukan ±8,5 g, sisanya perkiraan), perlu ditimbang.
- **Kabel**: kaki panjang LED ditekuk ke belakang (resistor → +5V), kaki pendek ke depan (GND) supaya tidak bersilangan;
  kedua kabel turun lewat ceruk di samping leher PCB dan masuk J1 dari sisi bawah (titik terendah ±3 mm dari lantai).
- **Sesudah dipasang**: kalibrasi geser dengan lampu menyala; kalibrasi putih baru dipakai kalau angka hitamnya sudah
  diketahui (`WHITE_CAL_BLACK_RAW` 3200 diambil tanpa lampu).

Dicek di model: 0 tabrakan dengan PCB, komponen atas, dan LED; jalur cahaya ke-12 LED bebas; STL tertutup. Asumsi: LED
3 mm umum (badan Ø3, flens Ø3,8, panjang 5,3). Terang LED yang dibutuhkan QRE belum diketahui → coba satu LED dulu.

Jalankan ulang: `py gen_lampu_sensor.py` (numpy, shapely, trimesh, manifold3d) `py gen_model_3d.py`
(model.json + kabel.json), lalu `py gen_panduan.py`; publish ulang `panduan.html` (sebagai index.html), `model.json`, dan
`tampilan-3d.js`. Melihat di laptop: `py -m http.server` di folder ini (file:// tidak bisa memuat model.json).
`pcb-sensor.json` = tepi, pad, dan posisi sensor dari `hardware/sensor-garis/sensor-garis.kicad_pcb`.
