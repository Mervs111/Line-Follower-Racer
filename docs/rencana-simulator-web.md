# Rencana simulator web + Blockly LFM X1 (14/12/2026)

Status: **Tahap 1 selesai 14/12** (user minta dikerjakan sekarang sesudah sempat ditunda), ditambah sebagian Tahap 3
(kirim program ke robot lewat Wi-Fi). Hasil: `simulasi/simulator-web/` (README di sana), online
https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY. Belum dites dengan robot asli: data dan uji yang dibutuhkan di
`docs/checklist-uji-data.md`. Tahap 2 dan sisa Tahap 3 belum.

Asal: judul/charter menjanjikan "platform block coding berbasis web (Blockly)" (charter tujuan 5), sedangkan yang
jadi baru extension Mind+ (aplikasi desktop). User memberi referensi video "IDLINEBOT SIMULATOR" (TikTok @idrsldev);
ringkasan fiturnya di `docs/referensi/simulator-web/brief-video-idlinebot.md`. **Hanya ide fungsinya yang dipakai**:
nama, logo, teks, dan tampilan IDLINEBOT tidak disalin.

## Keputusan

- **Logika robot di simulator = firmware asli** (pilihan user 14/12, bukan tulis ulang di JavaScript). Library
  `firmware/lib/LineFollower` (PID, deteksi simpang, belok encoder, mesin rute) dikompilasi ke WebAssembly seperti
  `simulasi/oled-pratinjau/` (zig, shim Arduino). Lapisan hardware diganti:
  - `analogRead` lewat mux → 12 sensor virtual membaca piksel lintasan di posisi QRE (`SENSOR_X_CMM`, `RobotConfig.h`)
  - PCNT encoder → pulsa dari putaran roda hasil kinematika
  - LEDC PWM → kecepatan roda (model motor N20 orde satu)
  - `millis()`/`micros()` → jam simulasi; fungsi yang menunggu (`runIndex`, `forwardMm`, `turnDegrees`, kalibrasi)
    dijeda Asyncify tiap bingkai (rencana awal Web Worker), jam virtual memajukan fisika
  - `Preferences` (NVS) → memori di browser
- **Program blok = daftar langkah** yang dijalankan interpreter C++ di library (satu kode untuk robot dan simulator),
  bukan C++ yang dikompilasi (browser tidak bisa mengompilasi Arduino; itu peran extension Mind+, tetap ada).
- Satuan blok ikut keputusan 26/10: jarak/belok diukur encoder (mm, derajat); blok motor "selama ms" tetap ada
  seperti Mind+. Nama blok disamakan dengan `docs/panduan-blok.md`.
- Pengganti layar TFT di video: robot tidak memakai layar lagi (13/12) → panel simulator = halaman kontrol web
  (`firmware/src/WebPage.h`), tersambung ke robot virtual atau robot asli.
- BLE tidak dipakai (flash aplikasi sudah 88% di core 4; Wi-Fi + USB cukup).

## Tahapan

| Tahap | Isi |
|---|---|
| 1 (MVP) | Library di WebAssembly + shim; kanvas tampak atas, robot diferensial, 12 sensor virtual, encoder. Blockly blok inti (ikuti garis sampai simpang/kiri/kanan/ujung, ikuti garis sejauh mm, belok sampai ketemu garis, putar derajat, motor kiri/kanan selama ms, berhenti, bunyi, ulangi). Play/Pause/Stop/Reset, timer, kecepatan 1×/2×/4×, slider PID. Lintasan bawaan: oval, kotak, arena IARC perkiraan. Selesai bila: lintasan oval/kotak selesai dari program Blockly, waktu tercatat, perubahan PID/kecepatan terlihat pengaruhnya. |
| 2 | Editor lintasan (gambar, grid, kunci, simpan/muat, START/FINISH/checkpoint); rekap jarak, waktu, keluar jalur/potong jalur; panel halaman kontrol web di simulator; rute terpendek grid. |
| 3 | Kirim program ke robot: Wi-Fi (endpoint baru di `WebUi.cpp`, simpan di NVS, jalan tanpa laptop) dan USB Web Serial (Chrome/Edge); status robot asli tampil di simulator; leaderboard waktu per lintasan. |

## Hasil Tahap 1 (14/12)

- Library asli + interpreter baru `LfProgram` (`firmware/lib/LineFollower/src/LfProgram.*`, dipakai robot dan
  simulator) dikompilasi zig ke WebAssembly 74 KB. Fungsi yang menunggu dijeda dengan **Asyncify** (binaryen) di
  batas bingkai, bukan Web Worker seperti rencana awal: lebih sederhana, satu instance per run.
- 18 blok (sesuai blok Mind+ inti), blok yang sedang jalan menyala, teks program bisa disalin, contoh per lintasan,
  catatan waktu terbaik per lintasan (per browser), model motor/sensor bisa diubah (angka UKUR).
- Lintasan: oval, kotak, grid 4×4 (uji CoppeliaSim), arena IARC perkiraan, lintasan uji lakban (lurus + T).
- Uji tanpa browser `uji.mjs`: 10 contoh lulus, mis. rute slide 8 grid 10,80 s / 3,0 mm dari T (CoppeliaSim 26/10:
  8,30 s / 12,6 mm; beda karena model motor berbeda, belum dikalibrasi).
- Robot: perintah konsol `prog` + panel "Program blok" di halaman kontrol, program disimpan di NVS (maks 2047 huruf).
- Belum: editor lintasan, rute terpendek grid di blok, Web Serial USB, simulator disajikan dari robot (LittleFS),
  status robot asli di simulator, **tombol start tanpa laptop** (board interface dilepas 13/12).

## Catatan teknis

- Upload lewat Wi-Fi hanya bisa dari halaman yang disajikan robot sendiri: browser memblokir permintaan dari halaman
  https (artifact, GitHub Pages) ke `http://192.168.4.1`. Laptop di hotspot robot juga tidak punya internet, jadi
  Blockly tidak bisa dari CDN; untuk versi di robot, Blockly (±300 KB terkompres) disimpan di partisi data (LittleFS,
  partisi bawaan ±1,3 MB kosong) dan di-upload sekali lewat USB.
- Waktu tempuh simulasi baru perkiraan sampai konstanta (UKUR) di `RobotConfig.h` dan model motor dikalibrasi dari
  tes robot asli.
- Hari ke-2 lomba tetap wajib Ardublock; simulator ini tidak menggantikannya.
- Acuan validasi: uji 2D Python `simulasi/test_2d.py` dan hasil CoppeliaSim (`simulasi/README.md`).
