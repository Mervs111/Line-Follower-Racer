# Pratinjau layar OLED LFM X1

Menu OLED firmware **asli** (`firmware/src/Ui.cpp` + `Routes.cpp` + `lib/LineFollower/src/LfRoute.cpp`, font U8g2
yang sama dengan PlatformIO) dikompilasi ke WebAssembly dan dijalankan di browser, dengan robot tiruan. Dibuat
01/12/2026 supaya tampilan bisa dilihat dan disetujui sebelum OLED terpasang di robot.

- Halaman: https://claude.ai/artifact/5214jvQaMXbjTbSZEzdqfG (atau buka `oled-pratinjau.html` langsung di
  Chrome/Edge). 5 tombol bisa diklik / pakai keyboard, panel robot tiruan (baterai, kalibrasi, posisi garis, layar
  gagal), pilihan warna modul OLED, dan galeri 27 layar (5 layar Wi-Fi / OTA ditambahkan 13/12).
- `gambar/*.png`: 27 layar yang sama (128 × 64 diperbesar 4×), untuk dokumen.

## Isi

| Berkas | Isi |
|---|---|
| `pratinjau.cpp` | robot tiruan (sensor, baterai, tombol, encoder, buzzer, jalannya rute 1,4 s per indeks, Wi-Fi pengganti `WifiOta.cpp`: menyambung 1,5 s lalu terhubung) + logika mode yang **disalin** dari `firmware/src/main.cpp`; samakan kalau `main.cpp` berubah |
| `shim/` | `Arduino.h`, `Print.h`, `Wire.h` tiruan (cukup untuk Ui.cpp dan U8g2) |
| `skenario.json` | urutan tombol untuk galeri; tiap `gambar` = satu layar dengan judul dan keterangan |
| `gambar.mjs` | menjalankan skenario di Node.js, menulis `gambar/*.png` dan `build/galeri.json` |
| `halaman.html` | templat halaman; `bangun.py` menyisipkan WebAssembly + galeri → `oled-pratinjau.html` |
| `bangun.py` | kompilasi (zig, target `wasm32-wasi`), jalankan `gambar.mjs`, tulis halaman |

## Membangun ulang (tiap `Ui.cpp` / `Routes.cpp` berubah)

```
python -m pip install ziglang          # sekali, compiler C/C++ untuk WebAssembly
cd firmware && pio run && cd ..        # sekali, supaya U8g2 ada di firmware/.pio/libdeps/x1
python simulasi/oled-pratinjau/bangun.py
```

Butuh Node.js (sudah terpasang di laptop). Lalu publish ulang `oled-pratinjau.html` ke artifact yang sama.

## Batasan

- Yang tiruan: bacaan sensor (garis hitam 2 cm di bawah busur 12 QRE rev B, putih ±260 / hitam ±3100 mentah),
  baterai, encoder, buzzer, jalannya rute. Pengaturan tidak tersimpan (di robot disimpan ke NVS).
- Mode "ikut garis" (`jalan`) hanya ada di perintah serial, tidak di menu, jadi tidak ditiru.
- Temuan 01/12 (sudah diperbaiki di `Ui.cpp` hari itu): layar Selesai "Selesai: berhenti di tujuan" (27 huruf)
  terpotong (font 5 × 7 muat 25 huruf) dan baris pesan tertutup footer 1 piksel.
