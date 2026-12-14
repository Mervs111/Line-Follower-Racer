# Brief untuk Claude Code: Simulator Web Robot Line Follower

> Referensi: video TikTok **"IDLINEBOT SIMULATOR"** oleh @idrsldev (idrislaode), durasi ±80 detik, diunggah ±12 Des 2026.
> Link: https://www.tiktok.com/@idrsldev/video/7718009044950289672
>
> Video ini berupa rekaman layar sebuah website simulator + cuplikan robot fisik. Tidak ada subtitle, jadi isi di bawah diambil dari frame video dan teks caption yang muncul di layar. Bagian yang bertanda **(tafsiran)** adalah dugaan dari tampilan, bukan keterangan resmi.

---

## 1. Konteks proyekku

- Aku sedang membuat robot line follower berbasis **ESP32** yang bisa diprogram dengan **pemrograman blok** (block-based).
- Video ini kupakai sebagai **referensi fitur**. Tujuannya membangun simulator web sejenis untuk robotku sendiri.
- **Jangan menyalin** nama, logo, teks, desain visual, atau aset IDLINEBOT. Yang diambil hanya ide fungsinya.

---

## 2. Alur video (ringkas)

| Waktu | Yang ditampilkan | Caption di layar |
|---|---|---|
| 0–9 dtk | Landing page produk robot + daftar spesifikasi | "Penasaran sama IDLINEBOT? Belum punya robot fisiknya? Tenang!" |
| 10–14 dtk | Kartu robot dengan tab "Simulasi", status "READY TO RACE" | "Kenalin, IDLINEBOT Simulator" |
| 15–25 dtk | Simulator: kanvas lintasan + emulator layar TFT dan tombol | "Semua Fitur Robot Asli", "GUI TFT & Path Planning" |
| 27–40 dtk | Editor Blockly berisi program lintasan | "IDLINEBOT Blockly: belajar logika coding berbasis blok" |
| 41–49 dtk | Robot fisik di depan monitor, layar TFT robot sinkron dengan simulator | "Konek ke Robot Asli: sinkron & kendalikan lewat robot fisik" |
| 52–58 dtk | Pilih lintasan kompetisi (BINUS ROBOTIC CUP 2026), leaderboard | "Mini Kompetisi & Leaderboard" |
| 59–65 dtk | Promo akun Instagram pembuat | — |
| 66–80 dtk | Robot simulasi berjalan sampai finish, waktu tercatat | "Coba Sekarang!", "Komen #idlinebot untuk dapat link" |

---

## 3. Fungsi yang terlihat di video

### 3.1 Tata letak simulator
- **Top bar:** logo, indikator koneksi **USB**, tombol download/export, info, mode tampilan perangkat, fullscreen.
- **Kanvas lintasan** di bagian atas, **timer** di pojok kanan atas (mis. `6.58 s`).
- **Kontrol run:** pilih lintasan (dropdown "LINTASAN"), tombol bendera/checkpoint, **Play**, **Reset**. Saat berjalan berubah menjadi **Stop** (merah) dan **Pause** (oranye).
- **Panel bawah** dengan dua tab: **GUI** (emulator TFT) dan **BLOCK** (Blockly). Panelnya bisa di-resize atau dilipat.

### 3.2 Kanvas & editor lintasan
- Toolbar kanvas: fullscreen, grid, **pensil (gambar lintasan)**, putar/refresh, target (tafsiran: set titik start).
- Tombol **Kunci** untuk mengunci kanvas (tafsiran: mencegah lintasan tergeser tidak sengaja).
- Daftar lintasan: `SIMPLE RACE`, `SQUARE`, `BINUS ROBOTIC CUP`, tombol **+ TRACK**, dan ikon edit di tiap lintasan.
- Lintasan kompetisi lengkap: START, FINISH, persimpangan, zigzag, lingkaran, garis putus-putus, serta **marker checkpoint** (lingkaran hijau) dan penanda arah (segitiga merah).
- Status bar setelah run: `Finish: 7.63 m · 6.58 dtk | Shortcut (T26 → T28)`. Artinya simulator mencatat **jarak tempuh**, **waktu**, dan **deteksi potong jalur/shortcut** antar-titik.
- Robot ditampilkan dari atas (top-down) dengan sudut hadap.

### 3.3 Emulator GUI TFT (tab GUI)
- Meniru layar **TFT 240×240** robot asli dan **6 tombol navigasi**: `UP`, `DW`, `BCK`, `ENT`, `PL`, `MN`. Ada juga toggle **RST**.
- **Layar utama:** baterai (`12.6V`), slot memori (`M00`), `MEMORY`, `START CP` (checkpoint awal), `FROM PLAN`, `SET STOP PLAN`, `AFTER ACTION`.
- **Menu ikon:** Memory Plan, Set Gripper, Reset, File/Share, WiFi, Hotspot, Bluetooth, Robot Control, dan ikon lain yang tidak jelas terbaca.
- **Editor path plan** (parameter per langkah), lihat bagian 5.
- **Layar saat berjalan:** `RUNNING PLAN`. **Layar selesai:** `FINISH PLAN`, `TIME FINISH 06.583`, `P013 AFTER ACTION`.

### 3.4 Pemrograman Blockly (tab BLOCK)
- Kategori toolbox: **Setup, Kontrol, Sensor, Gerak, Suara, Tampilan**.
- Contoh blok yang terlihat (bahasa Indonesia):
  - `Tombol Start / Enter Ditekan` (event awal)
  - `Ikuti Garis dengan Kecepatan [30] Sampai [Logika Sensor ...]`
  - `Ikuti Garis dengan Kecepatan [90] Selama [Waktu 430 ms]`
  - `Belok [Kanan/Kiri] dengan Kecepatan Kiri [90] Kanan [200] Selama [70] ms`
  - `Jalan dengan Kecepatan [90] Selama [120] ms`
  - blok berhenti di akhir program
- Tombol: **Simpan di Memory**, **Upload ke Robot**, **Load Data**, serta undo/redo.
- Program blok dan path plan di GUI tampaknya **dua cara untuk mengisi data yang sama** (tafsiran).

### 3.5 Koneksi ke robot fisik (digital twin)
- Robot fisik tersambung ke PC. Menu dan layar TFT di simulator **sinkron** dengan TFT robot asli.
- Program bisa **di-upload ke robot** dari simulator.
- Konektivitas yang diklaim: **WiFi, BLE, dan USB**.

### 3.6 Mini kompetisi & leaderboard
- Banner kompetisi aktif (mis. "Kompetisi 'BINUS ROBOTIC CUP' aktif").
- Tombol **Submit**, pilihan **My Robot**, **Load**, dan **Leaderboard**.
- Waktu finish dipakai untuk ranking.

### 3.7 Landing page
- Hero, tombol pemesanan via WhatsApp, pilihan bahasa **ID/EN**, kartu spesifikasi, kartu robot dengan tombol "Simulasi", ajakan follow Instagram.

---

## 4. Spesifikasi robot referensi (dari landing page)

| Item | Nilai |
|---|---|
| Mikrokontroler | Keluarga ESP32 (terbaru ESP32-S3) |
| Antarmuka | TFT color 240×240 + 6 tombol navigasi |
| Sensor garis | 16 sensor (LED + photodiode) |
| Motor & roda | 2900 RPM dengan encoder, roda Ø38 mm |
| Kendali | PID atau LQR + encoder, smoothing & low-pass filter |
| Pemrograman | Path planning on-board + Blockly visual |
| Konektivitas | WiFi, BLE, USB |
| Memori path | 16 memori (M00–M15) × 121 plan, 16 checkpoint per memori |
| Dimensi | ±18.5 × 19.3 × 4.5 cm |

---

## 5. Model data path plan (tafsiran dari layar TFT)

Satu **memori** berisi banyak **plan** (langkah). Satu plan berisi parameter berikut:

| Label di layar | Contoh | Dugaan arti |
|---|---|---|
| PATH PLAN | `P:006` | Nomor langkah |
| MODE | `SCAN` | Mode pemicu langkah (scan sensor / timer) |
| ACTION | `RIGHT` | Aksi saat kondisi terpenuhi (belok kanan/kiri/lurus/stop) |
| STR | `OR` + pola 16 karakter `xxxx…` | Logika sensor (OR/AND) dan pola 16 sensor yang dicek |
| SPEED SCAN | `S:050` | Kecepatan saat mencari kondisi |
| CALA COLOR | `BLACK` | Warna garis yang diikuti |
| PID SCAN | `PID:3` | Preset PID saat scan |
| ACT TIME | `D:0010` | Durasi aksi |
| SPEED LEFT / RIGHT | `L:+200` / `R:-000` | Kecepatan tiap roda saat aksi |
| SET TIMER1 / SPEED1 | `T:0150` / `S:090` | Fase 1 setelah aksi: durasi & kecepatan |
| SET TIMER2 / SPEED2 | `T:0000` / `S:070` | Fase 2: durasi & kecepatan |
| PID TIMER | `PID:3` | Preset PID saat fase timer |
| FOLLOW | `RIGHT` | Sisi garis yang diikuti |

---

## 6. Tugas untuk Claude Code

1. **Baca repo dulu.** Cek apa yang sudah ada (firmware ESP32, editor blok, struktur data program). Simulator harus memakai format program/path plan yang sama dengan firmware.
2. **Usulkan arsitektur dan rencana bertahap sebelum menulis kode.** Tanyakan hal yang belum jelas, misalnya jumlah sensor robotku, dimensi, dan format data yang ada.
3. **Kerjakan bertahap:**

   **Tahap 1 (MVP)**
   - Kanvas lintasan top-down + robot diferensial (2 roda) dengan fisika kinematik sederhana.
   - Sensor garis virtual (jumlah dan jarak sesuai robotku) yang membaca piksel lintasan.
   - Line following PID dengan parameter yang bisa diatur.
   - Editor Blockly dengan blok inti (ikuti garis sampai kondisi sensor, ikuti garis selama waktu, belok dengan kecepatan roda kiri/kanan, jalan, berhenti) yang hasilnya dijalankan simulator.
   - Play / Pause / Stop / Reset + timer.

   **Tahap 2**
   - Editor lintasan (gambar, grid, kunci, simpan/load beberapa track) dengan START, FINISH, dan checkpoint.
   - Emulator layar TFT + tombol navigasi yang meniru menu robotku, termasuk editor path plan.
   - Rekap hasil run: jarak, waktu, deteksi shortcut/keluar jalur.

   **Tahap 3**
   - Upload program ke robot via **Web Serial (USB)** dan/atau **Web Bluetooth (BLE)**.
   - Sinkron status robot fisik ↔ simulator.
   - Leaderboard waktu tercepat per lintasan.

4. **Kriteria selesai Tahap 1:** robot simulasi bisa menyelesaikan lintasan sederhana (oval/persegi) dari program Blockly, waktu tercatat, dan perubahan parameter PID/kecepatan terlihat pengaruhnya.

**Usulan teknis** (sesuaikan dengan repo): web app HTML/JS atau TypeScript, Canvas 2D untuk lintasan, library Google Blockly untuk editor blok, Web Serial API dan Web Bluetooth API untuk koneksi ke ESP32.
