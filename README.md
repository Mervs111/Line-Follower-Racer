# LFM X1 — Robot Line Follower Micro Berbasis ESP32 & Block Programming

Proyek **Project Based Learning (PjBL) Semester 5 — Skema Pengembangan Produk (P)**  
**Departemen Teknik Elektro Otomasi, Fakultas Vokasi — Institut Teknologi Sepuluh Nopember (ITS)**

- **Kelompok:** P01-5 (Kelompok 5)
- **Anggota:**
  1. Mararevi Subagyo (`2040241036`) — Ketua / Project Manager
  2. Fernandy Raditya Wardhana (`2040241007`)
  3. Achmad Iqbal Adiputra (`2040241121`)
  4. Adhityanoval Dewa Mahendra (`2040241085`)
- **Dosen Pembimbing:** Fira Aulia, S.Tr.T., M.Tr.T.

---

## Ringkasan Proyek

**LFM X1** adalah robot *line follower* edukasi berbasis **ESP32** hasil *reverse engineering* dan perancangan ulang mandiri (elektronik, 2 PCB cetak lokal, sasis & velg 3D print, *firmware* kendali PD `1 kHz` + *path planning* per indeks, halaman kontrol web lewat Wi-Fi, *extension* blok Mind+ V2, serta simulator web Blockly berbasis WebAssembly). Robot dirancang dengan anggaran **Rp937.390** (batas Rp1.000.000) dan massa aktual **270 g** (batas lomba 350 g) sebagai alternatif edukatif terjangkau dari kit komersial (±Rp2 juta).

---

## Arsitektur Sistem & Diagram Blok

![Arsitektur Sistem LFM X1](docs/diagram-drawio/pratinjau/2-arsitektur-sistem-simple.png)

<details>
<summary>Lihat Diagram Blok Kendali PD, Wiring Diagram, dan Flowchart Sistem</summary>

![Diagram Blok Kendali PD LFM X1](docs/diagram-drawio/pratinjau/1-diagram-blok-kendali.png)

![Wiring Diagram LFM X1](docs/diagram-drawio/pratinjau/3-wiring-diagram-foto.png)

![Flowchart Utama LFM X1](docs/diagram-drawio/pratinjau/4-flowchart-ltm-gabungan.png)

Berkas Draw.io sumber (5 tab): [`docs/diagram-drawio/LFM-X1-semua-diagram.drawio`](docs/diagram-drawio/LFM-X1-semua-diagram.drawio).

</details>

---

## Spesifikasi Teknis LFM X1

| Bagian | Spesifikasi Aktual |
|---|---|
| **Dimensi & Massa** | `206,6 × 117,0 × 52,4 mm` · **270 g** (hasil timbang aktual; batas lomba 250 × 200 × 100 mm, 350 g) |
| **Mikrokontroler** | ESP32 DevKit 30 pin (Dual-Core 240 MHz, Wi-Fi 2,4 GHz, ADC1 12-bit, **Flash 40 MHz**) |
| **Sensor Garis** | 12× QRE1113GR (jarak 8 mm pada busur lebar 95 mm) via multiplexer **CD74HC4067M** SOIC-24W (hanya 5 pin ESP32) |
| **Penggerak** | 2× Motor DC Micro Metal N20 6 V 500 RPM + encoder kuadratur + driver **TB6612FNG** (PWM 20 kHz 8-bit) + ban silikon Ø36 × 19 mm |
| **Catu Daya** | 2× baterai Li-ion 18650 seri (7,4 V nominal, 3.000 mAh) + BMS 2S 8A + charger USB-C + buck converter **MP1584** 5 V |
| **Kendali & Proteksi** | Kendali PD `1 kHz` (`Kp = 0,07`, `Kd = 3,5`), filter median 3 sampel, *path planning* per indeks, *data logger* LittleFS, berhenti otomatis garis hilang (`350 ms`), dan pemutus baterai lemah (`< 6,4 V`) |
| **Antarmuka & Blok** | Halaman kontrol web Wi-Fi (`http://192.168.4.1`), 29 blok Mind+ V2 (`mindplus-ext/`), dan simulator web Blockly (`simulasi/simulator-web/`) |

---

## Toolchain, Versi Library & Dependensi Firmware

Seluruh *source code* firmware berada pada folder [`firmware/`](firmware/) dan dikonfigurasi menggunakan **PlatformIO** ([`firmware/platformio.ini`](firmware/platformio.ini)).

| Komponen / Library | Versi | Fungsi |
|---|---|---|
| **PlatformIO Platform** | `espressif32@^6.9.0` (Arduino-ESP32 Core `2.0.x`; mendukung juga Core `3.x`/`4.x` via `LfCompat.h`) | Toolchain kompilasi C++ & *flashing* ESP32 (`board = esp32dev`) |
| **olikraus/U8g2** | `^2.35.30` | Driver tampilan OLED 0,96" I2C (opsional bila modul OLED dipasang) |
| **WiFi, WebServer, ArduinoOTA** | Bawaan ESP32 Arduino Core | Hotspot AP `LFM-X1`, halaman kontrol web `192.168.4.1`, dan upload OTA |
| **Preferences (NVS) & LittleFS** | Bawaan ESP32 Arduino Core | Penyimpanan kalibrasi sensor, parameter PID, rute, dan *data logger* kotak hitam |
| **driver/pcnt.h (ESP-IDF)** | Bawaan ESP32 SDK | Pembacaan *hardware pulse counter* encoder motor kiri & kanan |
| **LineFollower (Library Internal)** | `v1.0` ([`firmware/lib/LineFollower/`](firmware/lib/LineFollower/)) | Inti pembacaan mux 12 sensor, kalibrasi, kendali PD 1 kHz, encoder, rute indeks, dan interpreter program blok |

### Pemetaan Pin ESP32 (`firmware/lib/LineFollower/src/Pins.h`)

| Fungsi | GPIO | Keterangan |
|---|---|---|
| `MUX_SIG` | `36` (ADC1) | Keluaran analog multiplexer 12 sensor (ADC1 agar tidak bentrok Wi-Fi) |
| `VBAT_SENSE` | `39` (ADC1) | Pembagi tegangan baterai `100 kΩ / 10 kΩ` + kapasitor `100 nF` |
| `MUX_S0 / S1 / S2 / S3` | `26 / 25 / 33 / 32` | 4-bit pemilih kanal CD74HC4067M (`S1–S12` = kanal `I2–I13`) |
| `TB6612 PWMA / AIN1 / AIN2` | `15 / 4 / 2` | Kendali PWM (20 kHz 8-bit) dan arah motor kiri |
| `TB6612 PWMB / BIN1 / BIN2` | `18 / 17 / 5` | Kendali PWM (20 kHz 8-bit) dan arah motor kanan |
| `TB6612 STBY` | `16` | *Standby* driver motor (pull-down agar motor mati saat boot) |
| `ENC_L A / B` & `ENC_R A / B` | `13 / 14` & `23 / 19` | Encoder kuadratur motor kiri & kanan (hardware PCNT) |
| `BUZZER` | `12` | Buzzer aktif 5 V via transistor S8050 + pull-down `10 kΩ` |
| `I2C SDA / SCL` & `BTN` | `21 / 22` & `34` | OLED 0,96" I2C dan 5 tombol tangga resistor (opsional) |

---

## Cara Build & Upload Firmware

### Menggunakan PlatformIO (Disarankan)
```bash
cd firmware
pio run                  # kompilasi firmware (env default: x1)
pio run -t upload        # upload ke ESP32 via USB (tahan tombol BOOT saat mulai)
pio device monitor       # buka serial monitor 115200 baud
```

### Catatan Penting Flashing ESP32
- **Flash Frequency wajib `40 MHz`** (sudah otomatis di `pio run -e x1`; bila menggunakan Arduino IDE, atur `Tools → Flash Frequency → 40MHz`).
- Setelah terpasang, sambungkan ke hotspot Wi-Fi **`LFM-X1`** (sandi `lfmx1234`) lalu buka `http://192.168.4.1` untuk memantau sensor, kalibrasi, setel PID, dan memilih rute.
- Sebelum bertanding secara otonom, matikan Wi-Fi melalui perintah serial/web: `wifi off`.

---

## Hasil Pengujian Akhir

Seluruh data diambil langsung dari *data logger* ESP32 (34 rekaman jalan di Arena Mini Cobot HIMATRB ITS), rekaman video uji, dan pengukuran multimeter.

**Rekap 10 Sasaran Project Charter: 5 LULUS · 4 GAGAL · 1 BELUM TERBUKTI**

| No | Sasaran | Target | Hasil Pengujian Aktual | Status |
|---:|---|---|---|---|
| 1 | Akurasi posisi garis | ≤ 2 mm | Uji statis di kertas milimeter belum dilakukan | **BELUM TERBUKTI** |
| 2 | Kecepatan rata-rata | ≥ 0,5 m/s | ±0,08–0,10 m/s (titik berat condong ke belakang saat PWM tinggi) | **GAGAL** |
| 3 | Keterulangan waktu | Simpangan ≤ 5% | Program sama 12,4%; ruas lurus 3× ulangan 2,7% | **GAGAL** |
| 4 | Deteksi persimpangan | ≥ 95% | Lintasan latihan belum rata/lurus penuh, masih ada salah deteksi | **GAGAL** |
| 5 | *Path planning* | 10 dari 10 | Berjalan di video demo (`5/6` rute selesai, 83%), belum 10 kali uji | **GAGAL** |
| 6 | Ketepatan berhenti | ≤ 30 mm | Berhenti ±18–22 mm dari titik target | **LULUS** |
| 7 | Berhenti garis hilang | ≤ 1 s | **12 dari 12** percobaan berhenti otomatis dalam **352–419 ms** | **LULUS** |
| 8 | Proteksi baterai lemah | < 3,2 V/sel | Ukur multimeter `3,25–3,31 V/sel` pada ambang pemutusan `6,4 V` | **LULUS** |
| 9 | Total biaya (RAB) | ≤ Rp1.000.000 | **Rp937.390** (47% harga kit pembanding, sisa Rp62.610) | **LULUS** |
| 10 | Dokumentasi | Lengkap | Logbook pekan 4–16, laporan akhir, manual book, poster, & video demo | **LULUS** |

<details>
<summary>Lihat Grafik Hasil Pengujian (300 DPI)</summary>

![Waktu Berhenti Garis Hilang](docs/data-uji/bahan-lengkap-21-12/grafik/grafik-berhenti-garis-hilang.png)

![Respons Kendali PD](docs/data-uji/bahan-lengkap-21-12/grafik/grafik-respon-pd-j0011.png)

Rekap data lengkap: [`docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx`](docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx).

</details>

---

## Struktur Repositori

```text
Line-Follower-Racer/
├── README.md                 dokumentasi utama, spesifikasi, versi library, dan cara build
├── firmware/                 proyek PlatformIO ESP32 (src/, lib/LineFollower/, tambalan/)
├── hardware/                 proyek KiCad 10: pcb-utama/ (+ tanpa-pth/), sensor-garis/ (Rev D),
│                             board-interface/, sensor-tht/, ltm-lib/ (custom library), lfm-x2/
├── mechanical/               cetak-x1/ (9 file STL siap cetak 3D), konsep-v18/v19/, rakitan-pcb/ (STEP/GLB)
├── mindplus-ext/             extension pemrograman blok Mind+ V2 (29 blok Bahasa Indonesia)
├── simulasi/                 uji 2D, CoppeliaSim, Wokwi, pratinjau OLED, & simulator-web/ (Blockly WASM)
├── docs/
│   ├── charter.md            Project Charter & rincian RAB tervalidasi
│   ├── aturan-cetak-pcb.md   spesifikasi design rules cetak PCB lokal
│   ├── wiring-diagram.html   panduan wiring interaktif 7 blok + cek multimeter
│   ├── Manual_Book_LFM_X1_P01-5.pdf                     Manual Book & SOP pengguna (9 halaman)
│   ├── Poster_PKM_LFM_X1_P01-5.pdf                      Poster ringkasan proyek LFM X1
│   ├── Checklist_Preventive_Maintenance_LFM_X1_Mararevi.xlsx  Checklist QC & perawatan
│   ├── diagram-drawio/       diagram blok kendali, arsitektur sistem, wiring, & flowchart
│   ├── data-uji/             rekaman data logger, Excel rekap terpadu, & grafik uji
│   ├── logbook/              logbook mingguan (pekan 1–16) & logbook utama
│   └── presentasi-akhir/     naskah & bahan presentasi akhir
└── arsip/                    revisi rancangan terdahulu
```
