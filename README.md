# Line Follower ESP32 + Block Programming

Proyek PjBL Semester 5: robot line follower edukasi yang murah tapi performanya bagus, dan bisa diprogram pakai
blok (user extension Mind+). Target lomba: IARC XII Smart Robotics (9–10/01/2027). Anggaran maks Rp1.000.000 (naik dari Rp900.000 pada 26/10/2026).

> **Untuk anggota kelompok:** baca bagian [Status terkini](#status-terkini-05122026) dan
> [Yang harus dilakukan](#yang-harus-dilakukan-berikutnya) dulu. Catatan kerja harian ada di
> [`docs/log-kerja.md`](docs/log-kerja.md); detail rancangan lengkap (pin map, keputusan, aturan) di
> [`CLAUDE.md`](CLAUDE.md).

## Status terkini (05/12/2026)

Robot yang dikerjakan untuk PjBL = **LFM X1** (versi modul). Lomba IARC XII: **9–10 Januari 2027**.

| Bagian | Status | Di mana |
|---|---|---|
| Charter & RAB | RAB resmi **Rp937.390** (27/10), sisa Rp62.610 dari Rp1.000.000. **Belum dihitung ulang** sesudah perubahan desain (holder 18650, board interface, resistor SMD PCB utama, cetak ulang PCB sensor dan PCB utama) | `docs/charter.md`, `docs/Project_Charter_PJBL.docx` |
| Perhitungan | Diperbarui 27/10 (kecepatan, torsi, massa, daya, baterai, rangkaian; spesifikasi motor MTR-0239) | `docs/perhitungan-motor.md` |
| PCB sensor | **Sudah dicetak ulang, rev D (ber-PTH)**, jangan diubah lagi | `hardware/sensor-garis/` |
| Board interface | **Sudah dicetak** (versi lama ber-PTH, rev B 20/11). Tangga tombol: R1 1k, R2 3,9k, **R3 10k**, R4 18k, R5 39k. Revisi tanpa PTH 04/12 dibatalkan (arsip) | `hardware/board-interface/` |
| PCB utama | **Versi tanpa PTH dicetak ulang di ELMECH (request 05/12, diambil 08/12), sudah terpasang di robot**: trapesium 86,6/62 × 58 mm, DRC 0, 51 via (= kawat solder atas-bawah), R1–R5 SMD 0805 di sisi bawah, SW1 MSK-12D19 | `hardware/pcb-utama/tanpa-pth/` (PDF cetak di `jadi/pdf-cetak/`) |
| Komponen | Sudah ada: ESP32, QRE ×12, CD74HC4067M, motor N20 ×2, OLED, TB6612, MP1584, 2× 18650, charger, BMS, resistor THT, kapasitor 100 nF, tombol 6×6, MSK-12D19, header, elco 100 µF (50 V), S8050, 1N5819, buzzer, holder 2× 18650, resistor SMD 0805 (07/12; 13/12: PCB utama R2/R4/R5 10k, 12k hanya di pull-up PCB sensor, firmware sudah ikut) | `docs/log-kerja.md` 30/11–04/12 |
| Mekanik | Sasis cetak X1 (skid plate 3D print) untuk **holder 2× 18650** + charger/BMS + kantong pemberat, velg Ø34 + ban TPU; printer Bambu Lab A1. Belum dicetak versi 18650 | `mechanical/cetak-x1/`, konsep `mechanical/konsep-v19/` |
| Firmware | M0–M7 **ditulis 28/11**, lolos build core 2.0.17 dan 4.0.0. **Tes hardware pertama 04/12: ESP32 + OLED (0x3C) jalan.** Pin TB6612 sudah mengikuti PCB utama tanpa PTH | `firmware/`, urutan tes `docs/firmware-uji.md` |
| Extension Mind+ | M6–M7 ditulis 28/11 (Mind+ V2, 29 blok). Belum dibangun dengan builder resmi dan belum dicoba di Mind+ | `mindplus-ext/`, `docs/panduan-blok.md` |
| Simulasi | CoppeliaSim (rute contoh 8,3 s, berhenti 12,6 mm dari tujuan), Wokwi (firmware asli), pratinjau menu OLED | `simulasi/` |
| LFM X2 | Side project full SMD (dana sendiri, di luar RAB): 4 papan sudah dirouting | `hardware/lfm-x2/` |

### Lihat hasilnya (artifact claude.ai)

- Badan cetak X1: https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw · Konsep mekanik v18/v19: https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm
- Pratinjau menu OLED: https://claude.ai/artifact/5214jvQaMXbjTbSZEzdqfG
- Wiring diagram per blok: https://claude.ai/artifact/Enb11oGXVb5YkwQmU6DhJY
- Diagram blok sistem: https://claude.ai/artifact/VgPaH3FbRFSDaHB658YTcT
- Arsitektur sistem: https://claude.ai/artifact/9dNV7sB3TdaNBcSojbtzAa · Flowchart: https://claude.ai/artifact/EMfY1GGrPrx9etNHpKmhEi

Artifact bersifat privat. Kalau link tidak bisa dibuka, minta pemiliknya membagikan lewat menu Share.

## Yang harus dilakukan berikutnya

Urut dari yang paling mendesak. Lomba 9–10/01/2027.

### 1. Sambil menunggu PCB utama dari ELMECH

- [x] Beli **resistor SMD 0805** (07/12): 100k, 1k, 220 Ω, **12k** (10k dan 33k tidak ada). Pasang R1 100k, R2 12k, R3 1k,
      R4 12k, R5 12k di PCB utama (13/12: yang terpasang R2/R4/R5 = 10k, 12k habis untuk PCB sensor); 220 Ω ×12 dan **12k ×12** (pull-up) di PCB sensor.
- [ ] Opsional: elco 10 µF EN–GND ESP32 (upload tanpa menahan BOOT).
- [ ] Cetak sasis versi holder 18650 + potongan uji dulu (`mechanical/cetak-x1/`).
- [ ] Rakit dan tes PCB sensor + board interface lebih dulu (tes per bagian di `docs/firmware-uji.md`).
- [ ] Atur keluaran MP1584 ke **5,35 V** sebelum disambung (kompensasi dioda D1).

### 2. Saat PCB utama datang

- [ ] **51 via tanpa PTH**: masukkan kawat dan solder di kedua sisi. Kaki THT yang tertutup badan komponen hanya
      tersambung di sisi bawah. Detail di `hardware/pcb-utama/tanpa-pth/README.md`.
- [ ] Ada via ML_P di bawah plastik header TB6612: lepas spacer plastik header saat merakit.
- [ ] Saklar SW1 = MSK-12D19 (3 kaki 2,5 mm). Geser saklar hanya saat robot diam (rating saklar mini ±0,5 A).
- [ ] Ujung kabel motor diberi housing XH 6 pin: urutan pin 1 Motor+, 2 VCC encoder, 3 A, 4 B, 5 GND, 6 Motor−
      (ikuti label di PCB encoder motor, bukan warna kabel).

### 3. Tes dan penyetelan (Merv)

- [ ] Tes firmware berurutan mengikuti `docs/firmware-uji.md` (M0 → M5), ukur konstanta bertanda (UKUR) di
      `RobotConfig.h`, lalu centang milestone di bawah.
- [ ] Buat rute arena IARC di `firmware/src/Routes.cpp` setelah ukuran arena asli diketahui.

### 4. Lomba dan dokumen PjBL

- [ ] **Program onsite IARC wajib Ardublock (Day 2)**: belum dibahas terhadap rencana Mind+. Cek guidebook
      `docs/GUIDEBOOK SD.pdf` dan tanyakan panitia.
- [ ] Cek batas lomba: berat robot ±318 g (batas 350 g), ukuran 207 × 115 × 51 mm (batas 25 × 20 × 10 cm), baterai.
- [ ] Hitung ulang RAB dengan barang yang benar-benar dibeli.
- [ ] **Analisis bahaya (FMEA) ≥ 8 mode kegagalan** untuk G3, belum ada di repo.
- [ ] Logbook mingguan: isi `docs/logbook/logbook-utama.md` dengan kegiatan tim yang benar-benar terjadi.
- [ ] Laporan akhir: draf `docs/laporan/Laporan-PjBL-P01-Kel5.docx` (dibuat ulang dengan `gen_laporan.py`); isi bagian
      yang ditandai kuning dan hasil uji.
- [ ] Bangun extension dengan builder resmi dan coba di Mind+ V2 (`mindplus-ext/README.md`).

## Rancangan singkat

| Bagian | Pilihan |
|---|---|
| MCU | ESP32 DevKit 30 pin (ESP32 biasa, CH340), di socket di atas PCB utama |
| Sensor | 12× QRE1113GR + mux CD74HC4067 (SOIC-24) di PCB sensor bentuk jangkar, kabel JST XH 8 pin ke PCB utama |
| Driver motor | Modul TB6612FNG + motor N20 6V 500 RPM dengan encoder, roda Ø34 |
| Daya | 2× 18650 (2S) + BMS 2S + charger USB-C → buck MP1584 5 V |
| UI | Board interface: OLED 0,96" I2C + 5 tombol 6×6 (tangga resistor ke GPIO34); buzzer aktif di PCB utama |
| Mekanik | Sasis = skid plate 3D print (PCB sensor, PCB utama, rangka board interface, holder 18650, charger/BMS), velg Ø34 cetak + ban TPU |

Arsitektur perangkat lunak 3 lapis:

1. **Library C++ `LineFollower`** (`firmware/lib/LineFollower/`): logika utama, ditulis dan dites duluan.
2. **Desain blok**: 1 blok = 1 fungsi library.
3. **Extension Mind+** (`mindplus-ext/`): blok menghasilkan kode C++ yang memanggil library, di-compile native
   sehingga loop PID tetap cepat.

## Struktur repo

```
├── CLAUDE.md        rancangan lengkap, pin map, riwayat keputusan, aturan kerja
├── firmware/        proyek PlatformIO (library LineFollower + program uji)
├── mindplus-ext/    extension Mind+
├── hardware/        KiCad: sensor-garis/ (PCB sensor), pcb-utama/ (+ tanpa-pth/ = versi yang dicetak),
│                    board-interface/, lfm-x2/ (side project), ltm-lib/ (footprint modul), tools/ (generator, router)
├── mechanical/      cetak-x1/ (STL sasis + velg siap cetak), konsep-v18/ dan v19/, model v16
├── simulasi/        logika kendali, uji 2D, CoppeliaSim, Wokwi, pratinjau menu OLED
├── docs/            charter, RAB, wiring diagram, diagram blok, aturan cetak PCB, logbook, log kerja
└── arsip/           file yang sudah digantikan rancangan terbaru
```

## Cara ikut mengerjakan

1. `git pull` dulu sebelum mulai, supaya dapat versi terbaru.
2. Buka file KiCad pakai **KiCad 10** (KiCad 8 tidak bisa membuka file versi ini).
3. File cetak 3D: STL di `mechanical/cetak-x1/`; model lain lewat link artifact.
4. Sesudah mengerjakan sesuatu, tulis ringkasannya di `docs/log-kerja.md` (per hari), lalu commit dengan pesan
   Bahasa Indonesia.

## Build firmware

```bash
cd firmware
pio run            # compile (env x1 = Arduino-ESP32 core 2.x)
pio run -t upload  # flash
pio device monitor # serial 115200, ketik "help"
```

Env `x1_terbaru` (core 3.x/4.x, pioarduino) dipakai untuk mengecek kompatibilitas; jalankan dari PowerShell, bukan
Git Bash.

## Progres firmware

Semua milestone sudah **ditulis dan lolos build** (28/11/2026). Di hardware baru ESP32 + OLED yang dites (04/12, sketch
tes `firmware/uji-oled/`). Centang
diisi sesudah lulus tes di hardware (`docs/firmware-uji.md`).

- [ ] M0: setup PlatformIO, serial jalan, tanda hidup lewat OLED/buzzer
- [ ] M1: driver motor + perintah serial `m <kiri> <kanan>`
- [ ] M2: baca 12 sensor mentah lewat mux, stream ke serial
- [ ] M3: kalibrasi + posisi + simpan/muat NVS
- [ ] M4: PID `follow()` + tuning lewat serial
- [ ] M5: persimpangan, tombol, buzzer, baterai + peringatan baterai lemah; path planning per indeks, gerak
      terukur encoder, rute terpendek, menu OLED
- [ ] M6: extension Mind+ V2 (`mindplus-ext/`)
- [ ] M7: contoh program + panduan blok (`mindplus-ext/contoh/`, `docs/panduan-blok.md`)
