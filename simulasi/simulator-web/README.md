# Simulator web + Blockly LFM X1

Halaman web untuk menyusun program robot dengan blok (Blockly) lalu mencobanya di lintasan virtual. Yang menjalankan
program **bukan tiruan JavaScript**: library robot asli (`firmware/lib/LineFollower`, sama persis dengan yang di
ESP32) dikompilasi ke WebAssembly, hanya lapisan hardware-nya yang diganti fisika simulasi. Program yang sama
lalu dikirim ke robot dan dijalankan interpreter yang sama (`LfProgram`).

- Versi online (artifact, privat): https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY
- Berkas siap buka: `simulator.html` (satu berkas ±860 KB, tanpa internet kecuali font)
- Rencana dan tahapan: `docs/rencana-simulator-web.md`; data yang harus diambil dari robot: `docs/checklist-uji-data.md`

## Pakai

1. Buka `simulator.html` di Chrome/Edge (klik dua kali) atau versi online.
2. Pilih lintasan, susun blok di bawah "saat robot mulai" (atau "Pakai contoh"), tekan **Jalankan**.
3. Blok yang sedang jalan menyala; status, waktu, bar 12 sensor, PWM, dan jejak robot tampil di kiri.
4. Tab **Teks program**: teks yang dikirim ke robot (boleh diedit lalu "Terapkan ke blok").
5. Tab **Model robot**: parameter motor dan sensor. Angka bertanda UKUR masih perkiraan: ganti dengan data dari
   robot asli (`docs/checklist-uji-data.md` bagian S) supaya waktu simulasi mendekati robot.
6. Tab **Kirim ke robot**:
   - Cara A (selalu bisa): Salin teks → laptop ke Wi-Fi `LFM-X1` → http://192.168.4.1 → panel **Program blok** →
     tempel → Simpan ke robot → Jalankan program.
   - Cara B: buka `simulator.html` dari laptop (bukan dari claude.ai: browser memblokir halaman https memanggil
     http robot), sambung ke `LFM-X1`, tombol **Kirim ke robot** lalu **Jalankan di robot**.

Lintasan bawaan: oval (latihan PID), kotak (belok 90°), grid 4×4 (sama dengan uji CoppeliaSim 26/10), arena IARC XII
(ukuran dari gambar guidebook, **perkiraan**), dan **lintasan uji lakban** (lurus 1650 mm + simpang T 800 mm) yang
mudah dibuat sama persis di lab untuk membandingkan robot asli dengan simulator.

## Bangun ulang

Jalankan tiap library, `RobotConfig.h`, halaman, blok, atau lintasan berubah:

```
python -m pip install ziglang          # sekali
cd simulasi/simulator-web && npm install   # sekali (blockly 13.5.1, binaryen 132.0.0)
python simulasi/simulator-web/bangun.py
```

`bangun.py`: zig mengompilasi library + `hal.cpp` + `sim.cpp` ke `build/sim_raw.wasm` (harus tanpa peringatan),
`asyncify.mjs` (binaryen) menambahkan Asyncify, `uji.mjs` menjalankan semua contoh program (harus LULUS), lalu
`halaman.html` + `dunia.js` + Blockly + `blok.js` + wasm (base64) digabung jadi `simulator.html`. Cek di browser:
`node simulasi/simulator-web/cek_halaman.cjs` (Playwright: 2 contoh sampai selesai, terang/gelap/HP, lebar halaman,
error). Sesudah itu publish ulang artifact-nya dari berkas yang sama.

## Isi folder

| Berkas | Isi |
|---|---|
| `sim.cpp` | harness: satu `LineFollower` + `LfProgram`, ekspor ke JavaScript (teks program, snapshot tampilan, konstanta `RobotConfig.h`) |
| `hal.cpp`, `hal.h`, `shim/` | pengganti Arduino-ESP32: jam virtual (tick 500 µs), mux + ADC → sensor virtual, LEDC → mode/duty motor, PCNT → hitungan encoder dari roda, `esp_timer` (buzzer, watchdog rantai, encoder), `Preferences` di memori |
| `asyncify.mjs` | fungsi library yang menunggu (`runIndex`, `forwardMm`, `turnDegrees`, kalibrasi) dijeda tiap bingkai layar lalu dilanjutkan, tanpa Web Worker |
| `dunia.js` | lintasan, raster garis (1 px = 1 mm), model motor orde satu + kinematika diferensial, model 12 QRE1113 (posisi dari `SENSOR_X_CMM`/`SENSOR_Y_MM`), aturan finish / keluar jalur / 5 menit, kelas `SimRun` |
| `blok.js` | 18 blok (Rute & garis, Gerak, Kontrol, Suara, Pengaturan), blok → teks program, teks → blok |
| `halaman.html` | tampilan (sumber `simulator.html`) |
| `uji.mjs` | uji tanpa browser: `node uji.mjs` |
| `uji_halus.mjs` | banding saringan D + zona mati PID pada derau sensor berbeda: `node uji_halus.mjs [ms,zona ...]` |
| `cek_halaman.cjs` | cek halaman di Chromium (Playwright), gambar ke `build/cek/` |

Format teks program dan daftar perintah: kepala `firmware/lib/LineFollower/src/LfProgram.h`. Di robot: perintah
konsol `prog` (`firmware/src/Program.cpp`, uji di `docs/firmware-uji.md` bagian 9).

## Batas ketelitian

- Logika (PID, deteksi simpang, belok encoder, mesin rute, interpreter) = kode robot asli. Fisika = model:
  motor orde satu tanpa slip, lantai rata, sensor dari darkness piksel + derau. Waktu dan posisi akhir baru
  **perkiraan** sampai parameter model diisi dari tes robot (checklist bagian S) lalu dibandingkan di lintasan uji
  lakban (sheet "Robot vs simulator").
- Konstanta robot (`RobotConfig.h`: roda, jarak roda, PPR, posisi sensor) ikut terkompilasi: ubah di sana, bangun ulang.
- Lingkaran/hexagon arena IARC dianggap terbaca terang (garis terputus): belum dicek di banner asli.
- Hanya ide fungsi dari video referensi (`docs/referensi/simulator-web/`) yang dipakai; nama, logo, teks, dan
  tampilannya tidak disalin.
