# Rencana simulator web + Blockly LFM X1 (14/12/2026, DITUNDA)

Status: **ditunda** (keputusan user 14/12: tes robot asli dulu: kalibrasi, PID, rute). Dokumen ini menyimpan
arsitektur yang sudah disetujui supaya bisa langsung dikerjakan nanti.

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
    jalan di Web Worker dengan jam virtual yang memajukan fisika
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

## Catatan teknis

- Upload lewat Wi-Fi hanya bisa dari halaman yang disajikan robot sendiri: browser memblokir permintaan dari halaman
  https (artifact, GitHub Pages) ke `http://192.168.4.1`. Laptop di hotspot robot juga tidak punya internet, jadi
  Blockly tidak bisa dari CDN; untuk versi di robot, Blockly (±300 KB terkompres) disimpan di partisi data (LittleFS,
  partisi bawaan ±1,3 MB kosong) dan di-upload sekali lewat USB.
- Waktu tempuh simulasi baru perkiraan sampai konstanta (UKUR) di `RobotConfig.h` dan model motor dikalibrasi dari
  tes robot asli.
- Hari ke-2 lomba tetap wajib Ardublock; simulator ini tidak menggantikannya.
- Acuan validasi: uji 2D Python `simulasi/test_2d.py` dan hasil CoppeliaSim (`simulasi/README.md`).
