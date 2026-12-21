# LFM X1 — Robot Line Follower Micro ESP32 + Block Programming

Proyek **PjBL Semester 5 — Departemen Teknik Elektro Otomasi ITS (Kelompok P01-5)**, dibimbing oleh **Fira Aulia, S.Tr.T., M.Tr.T.**

**LFM X1** adalah robot *line tracer* edukasi berbasis ESP32 yang dirancang dari nol (elektronik, 2 PCB cetak sendiri, sasis & velg cetak 3D, *firmware* kendali PD 1 kHz + *path planning* per indeks, halaman kontrol web lewat Wi-Fi, *extension* blok Mind+ V2, serta simulator web Blockly berbasis WebAssembly) dengan anggaran di bawah **Rp1.000.000** sebagai alternatif edukatif dari kit komersial seharga ±Rp2 juta.

> **Dokumentasi & catatan kerja:**
> - Status & handover terbaru: [`docs/handover-antigravity.md`](docs/handover-antigravity.md)
> - Log kerja harian: [`docs/log-kerja.md`](docs/log-kerja.md)
> - Memori teknis lengkap (pin map, riwayat keputusan, aturan firmware & PCB): [`CLAUDE.md`](CLAUDE.md)

---

## Ringkasan Akhir Proyek (22 Desember 2026)

| Bagian | Status Akhir | Lokasi di Repo |
|---|---|---|
| **Robot fisik LFM X1** | **Selesai dirakit & diuji** (dimensi `206,6 × 117 × ±37 mm`, **massa timbang aktual `270 g`** — 80 g di bawah batas lomba `350 g`) | `hardware/`, `mechanical/cetak-x1/` |
| **Anggaran (RAB)** | **Rp937.390** (47% harga kit pembanding, sisa Rp62.610 dari batas Rp1 juta); seluruh komponen dibelikan departemen (**LULUS**) | `docs/charter.md`, `docs/Project_Charter_PJBL.docx` |
| **PCB** | PCB sensor rev D (12× QRE1113GR + mux CD74HC4067) & PCB utama tanpa PTH (86,6 × 58 mm, 51 via kawat, DRC 0) sudah dicetak & terpasang | `hardware/sensor-garis/`, `hardware/pcb-utama/tanpa-pth/` |
| **Firmware & Web UI** | Kendali PD 1 kHz, PWM 20 kHz, kalibrasi terkunci, *filter noise*, pemutus baterai `6,4 V`, berhenti garis hilang `350 ms`, *data logger* LittleFS, hotspot web `192.168.4.1` | `firmware/`, `firmware/tambalan/` |
| **Pemrograman Blok & Simulator** | 29 blok Bahasa Indonesia (Mind+ V2) + 18 blok simulator web Blockly menggunakan *library* C++ yang sama (WebAssembly); uji 2D `25/25` & CoppeliaSim `11,2–12,6 mm` lulus | `mindplus-ext/`, `simulasi/simulator-web/`, `simulasi/` |
| **Data Uji Asli & Grafik** | 34 rekaman jalan ikut garis (pagi + sore, total 472,9 s), 6 uji rute, Excel rekap terpadu, dan 4 grafik resolusi 300 DPI | `docs/data-uji/bahan-lengkap-21-12/` |
| **Diagram Laporan (Draw.io)** | 5 diagram siap cetak 300–450 DPI (Diagram Blok Kendali, Arsitektur Sistem berfoto komponen, Wiring Diagram, Flowchart 1 & 2) | `docs/diagram-drawio/` |
| **Laporan & Presentasi Akhir** | Laporan Akhir Google Docs (seragam Times New Roman 12 pt, 5 diagram baru, 4 grafik 300 DPI) & PPT Canva (34 slide: 19 inti + Terima Kasih + 11 Cadangan Q&A + 3 RAB + 2 video bukti) — **sinkron 100%** | `docs/presentasi-akhir/`, `docs/laporan/` |
| **Pengembangan Lanjut (LFM X2)** | *Side project* 4 PCB *full SMD* (di luar RAB PjBL), seluruh papan sudah dirouting (ERC 0, DRC 0) | `hardware/lfm-x2/`, `mechanical/lfm-x2/` |

---

## Arsitektur Sistem & Diagram Blok

![Arsitektur Sistem LFM X1](docs/diagram-drawio/pratinjau/2-arsitektur-sistem-simple.png)

<details>
<summary>Lihat Diagram Blok Kendali (Gambar 1.1) dan Wiring Diagram (Gambar L.5)</summary>

![Diagram Blok Kendali LFM X1](docs/diagram-drawio/pratinjau/1-diagram-blok-kendali.png)

![Wiring Diagram LFM X1](docs/diagram-drawio/pratinjau/3-wiring-diagram-foto.png)

Sumber Draw.io gabungan 5 tab (termasuk Flowchart 1 & 2): [`docs/diagram-drawio/LFM-X1-semua-diagram.drawio`](docs/diagram-drawio/LFM-X1-semua-diagram.drawio).

</details>

---

## Spesifikasi Akhir LFM X1

| Bagian | Spesifikasi Aktual |
|---|---|
| **Dimensi & Massa** | `206,6 × 117 × ±37 mm` · **270 g** (hasil timbang langsung; batas lomba 250 × 200 × 100 mm, 350 g) |
| **Mikrokontroler** | ESP32 DevKit 30 pin (dual-core 240 MHz, Wi-Fi, ADC1 12-bit, flash **40 MHz**) |
| **Sensor Garis** | 12× QRE1113GR (jarak 8 mm, lebar PCB 95 mm) lewat multiplexer CD74HC4067M (cukup **5 pin** ESP32) |
| **Penggerak** | 2× Motor N20 6 V 500 RPM + *encoder* + driver TB6612FNG (PWM 20 kHz) + ban silikon Ø36 × 19 mm |
| **Catu Daya** | 2× baterai 18650 (7,4 V nominal, 3.000 mAh, 22,2 Wh) + BMS 2S + charger USB-C + buck MP1584 5 V |
| **Kendali & Fitur** | PD `1 kHz` (`Kp = 0,07`, `Kd = 3,5`), *path planning* per indeks, *data logger* 25 sampel/detik, pemutus baterai `6,4 V`, berhenti garis hilang `350 ms` |
| **Antarmuka & Blok** | Halaman kontrol web lewat Wi-Fi (`192.168.4.1`), 29 blok Mind+ V2, 18 blok simulator web Blockly |

---

## Hasil Pengujian Akhir (21 Desember 2026)

Seluruh angka berasal langsung dari *data logger* ESP32 (34 jalan ikut garis pagi + sore di Arena Mini Cobot HIMATRB ITS), rekaman video demo 30/60 fps, dan pengukuran multimeter — **tanpa data tiruan**.

**Rekap 10 Sasaran Project Charter: 5 LULUS · 4 GAGAL · 1 BELUM TERBUKTI**

| No | Sasaran | Target | Hasil Pengujian Aktual | Status |
|---:|---|---|---|---|
| 1 | Akurasi posisi garis | ≤ 2 mm | Uji statis di kertas milimeter belum dilakukan | **BELUM TERBUKTI** |
| 2 | Kecepatan rata-rata | ≥ 0,5 m/s | ±0,08–0,1 m/s (pusat massa berat ke belakang → hidung terangkat saat PWM dinaikkan) | **GAGAL** |
| 3 | Keterulangan waktu | Simpangan ≤ 5% | Program sama 12,4%; ruas lurus 3× ulangan 2,7% (belum 10× penuh) | **GAGAL** |
| 4 | Deteksi persimpangan | ≥ 95% | Sensor sensitif & lintasan latihan tidak datar/lurus, masih terjadi salah deteksi | **GAGAL** |
| 5 | *Path planning* | 10 dari 10 | Berjalan di video demo (`5/6` selesai, 83%), belum mencapai 10 kali uji | **GAGAL** |
| 6 | Ketepatan berhenti | ≤ 30 mm | Robot berhenti ±18–22 mm dari titik target | **LULUS** |
| 7 | Berhenti saat garis hilang | ≤ 1 s | **12 dari 12** kali berhenti otomatis dalam **352–419 ms** (±0,4 s) | **LULUS** |
| 8 | Proteksi baterai lemah | < 3,2 V/sel | Ukur multimeter `3,25–3,31 V/sel` (fluktuasi beban → motor nyala-mati di ambang `6,4 V`) | **LULUS** |
| 9 | Total biaya | ≤ Rp1.000.000 | RAB **Rp937.390**, seluruh komponen dibelikan departemen (< Rp1 juta) | **LULUS** |
| 10 | Dokumentasi | Lengkap | Logbook pekan 4–16 (pekan 1–3 pembelajaran awal), laporan, repo, & video demo lengkap | **LULUS** |

<details>
<summary>Lihat Grafik Bukti Data Asli (300 DPI)</summary>

![Waktu Berhenti Saat Garis Hilang 12/12](docs/data-uji/bahan-lengkap-21-12/grafik/grafik-berhenti-garis-hilang.png)

![Respons PD Percobaan Terbaik j0011](docs/data-uji/bahan-lengkap-21-12/grafik/grafik-respon-pd-j0011.png)

Data mentah dan rekap lengkap tersedia di [`docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx`](docs/data-uji/bahan-lengkap-21-12/bahan-data-lengkap-LFM-X1.xlsx).

</details>

### Evaluasi & Rencana Pengembangan Ke Depan
1. **Redesain pusat massa sasis:** geser posisi baterai 2× 18650 lebih ke depan/tengah (atau gunakan LiPo 2S lebih ringan) agar hidung robot tidak terangkat saat kecepatan dinaikkan.
2. **Perbaikan pembacaan sensor & simpang:** tambahkan LED penerang lantai yang merata (atau cetak PCB sensor cadangan `hardware/sensor-tht/`), pakai alas lintasan yang rata/lurus, dan sempurnakan *filter* pembeda perempatan vs pertigaan.
3. **Kelengkapan pengujian:** lengkapi 10× uji *path planning*, 10× uji keterulangan, 40 deteksi simpang, serta uji statis kertas milimeter.
4. **Pengembangan LFM X2:** lanjutkan fabrikasi versi *full SMD* (`hardware/lfm-x2/`) agar bobot lebih ringan dan distribusi massa lebih seimbang.

---

## Struktur Repo

```text
Line-Follower-Racer/
├── README.md                 ringkasan proyek, spesifikasi, dan hasil akhir
├── CLAUDE.md                 memori teknis lengkap (pin map, keputusan desain, aturan kerja)
├── firmware/                 proyek PlatformIO (library LineFollower, web UI, tambalan data logger)
├── hardware/                 KiCad 10: sensor-garis/, pcb-utama/ (+ tanpa-pth/), board-interface/,
│                             sensor-tht/, lfm-x2/ (side project full SMD), ltm-lib/, tools/
├── mechanical/               cetak-x1/ (STL sasis & velg siap cetak), konsep-v18/v19/, lfm-x2/
├── mindplus-ext/             extension blok Mind+ V2 (29 blok Bahasa Indonesia)
├── simulasi/                 uji 2D, CoppeliaSim, Wokwi, pratinjau OLED, dan simulator-web/ (Blockly WASM)
├── docs/
│   ├── handover-antigravity.md   ringkasan status terkini & handover
│   ├── log-kerja.md              catatan pengerjaan harian
│   ├── charter.md                Project Charter & RAB resmi
│   ├── diagram-drawio/           5 diagram laporan Draw.io + PNG 300–450 DPI
│   ├── data-uji/                 rekaman data logger 21/12 (pagi & sore), Excel terpadu, & 4 grafik 300 DPI
│   ├── logbook/                  logbook mingguan & logbook utama
│   ├── laporan/                  draf & skrip pendukung laporan
│   └── presentasi-akhir/         naskah bicara & bahan Q&A presentasi
└── arsip/                    file versi lama yang sudah digantikan
```

---

## Build Firmware & Menjalankan Simulator

### Firmware ESP32 (PlatformIO)
```bash
cd firmware
pio run             # compile (env x1 = Arduino-ESP32 core 2.x, flash 40 MHz)
pio run -t upload   # flash (tahan tombol BOOT pada ESP32 bila diperlukan)
pio device monitor  # serial 115200 baud, ketik "help"
```
> **Penting:** Untuk ESP32 robot LFM X1, frekuensi flash wajib **40 MHz** (80 MHz menyebabkan *boot crash* saat Wi-Fi aktif). Sebelum lomba, wajib matikan Wi-Fi lewat perintah `wifi off`.

### Mengambil Data Logger dari Robot
```powershell
.\firmware\tools\ambil_kotak.ps1 -Port COM7
```

### Arsitektur Perangkat Lunak 3 Lapis
1. **Library C++ `LineFollower`** (`firmware/lib/LineFollower/`): inti pembacaan sensor, PD 1 kHz, *encoder* PCNT, dan *path planning* per indeks.
2. **Interpreter Program Blok** (`LfProgram`): dipakai bersama di robot ESP32 dan di simulator web (WebAssembly).
3. **Antarmuka Blok** (`mindplus-ext/` & `simulasi/simulator-web/`): 1 blok berbahasa Indonesia memetakan langsung ke fungsi *library* tanpa mengorbankan kecepatan *loop* kendali.
