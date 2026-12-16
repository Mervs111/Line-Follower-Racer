# Handover LFM X1 untuk sesi Claude berikutnya (14/12/2026)

Untuk Claude Code mana pun yang melanjutkan (laptop user atau sesi cloud). Urutan baca: `CLAUDE.md` (terbaca
otomatis, sumber keputusan proyek) → dokumen ini (keadaan sekarang + langkah berikutnya) → `docs/log-kerja.md`
bagian atas (rincian per hari). Setup laptop + MCP KiCad tetap di `docs/handover-claude-lokal.md` (22/10; bagian
status di sana sudah usang).

Pesan pembuka yang disarankan:

> Baca docs/handover.md lalu docs/checklist-uji-data.md. Aku mau lanjut [tes robot / isi data / ...].

## 1. Keadaan sekarang (14/12 malam)

- **TERBARU (15/12 malam, info user): semua sensor membaca garis dengan baik kalau lantai diberi penerangan tambahan
  (senter menghadap ke bawah).** Dugaan bergeser dari MUX_S3 ke cahaya yang kurang; rincian dan cek berikutnya di
  `docs/handover-pcb-sensor-tht.md` bagian 1. Belum: angka mentah, kalibrasi ulang, uji jalan.
  **Lampu permanen sudah dirancang 16/12** (12 LED putih + dudukan cetak, `mechanical/lampu-sensor/README.md`), belum dirakit.
- **TERBARU (14/12 malam): PCB sensor THT rev A sudah dirancang**, belum dicetak: `hardware/sensor-tht/README.md` (cek
  sebelum cetak, komponen, urutan solder, angka firmware), dudukan `mechanical/sensor-tht/`, latar belakang
  `docs/handover-pcb-sensor-tht.md`. Menunggu user: ukur jalur MUX_S3 (S7–S12 ngawur; PCB baru tidak menolong kalau
  putusnya di PCB utama/kabel), uji 1 pasang LED + fototransistor di breadboard, aturan Shelter PCB. `RobotConfig.h`
  baru diganti saat papan terpasang.
- Firmware 14/12 malam (sudah di `main`, belum dites di robot): kalibrasi disimpan per sensor, lama kalibrasi bisa
  dipilih (bawaan 10 s), urutan sensor bisa dibalik (`sensor balik`), rekam CSV + uji kanal mux (`mux <0-15>`) di menu
  Lihat sensor. Velg: lubang as Ø3,3 + 3 rusuk penjepit (belum dicetak).

- **Kalibrasi putih (15/12, permintaan user, saran temannya)**: tombol "Kalibrasi putih" di menu Kalibrasi / `cal putih [ms]
  [hitam]`. Robot diam di putih 2 s, hitam dianggap 3200 (bisa diganti), sensor loncat-loncat atau terlalu gelap
  dimatikan. Tidak memperbaiki S7–S12 kalau sebabnya jalur listrik. Belum dites di robot; robot sekarang ada di user.

- **Kalibrasi dibagi dua (16/12, usul user)**: tombol "Kalibrasi S1–S6" / "Kalibrasi S7–S12" (dan "Putih S1–S6" / "Putih
  S7–S12") di menu Kalibrasi, atau `cal 1-6 [ms]`, `cal 7-12 [ms]`, `cal putih 1-6 [ms] [hitam]`. Hasil sensor di luar
  bagian itu tetap. Sudah di-flash 16/12 sore; kalibrasi geser 30 s semua sensor berhasil (angka di log 16/12). Sesudah
  upload, halaman web harus dimuat ulang (Ctrl+F5). Tombol bagian S1–S6 / S7–S12 dan uji jalan belum dicoba.

- **Cek dulu `MUX_S2` (16/12)**: U13 pin 14 diduga nyambung ke pin 15 (GND) di PCB sensor, sehingga S5 = S1, S6 = S2, S11 = S7,
  S12 = S8 dan S3/S4 kosong. Rincian di `docs/log-kerja.md` 16/12. Kalibrasi yang tersimpan tidak bisa dipercaya sampai beres.

- **Saringan noise sensor (16/12, disetujui user)**: nilai tengah 3 bacaan + cabang dikonfirmasi 3 bacaan berturut-turut. Di
  simulator dengan lonjakan 0,02–0,5% per bacaan: kode lama lulus 10–20 dari 60, kode baru 60 dari 60. Belum di-flash
  ke robot; noise robot asli belum diukur.

- **Lomba IARC XII SD 9–10/01/2027.** Robot X1 sudah dirakit dari PCB tercetak (PCB sensor rev D ber-PTH, PCB utama
  tanpa PTH dari ELMECH), ban silikon Ø36 dipotong 19 mm di velg cetak, badan cetak lama.
- **13/12 sore: OLED + board interface dibuang** (tombol ATAS terbaca terus, penyebab tidak dicari lagi). Robot
  dikontrol dari laptop: hotspot robot **"LFM-X1"** → http://192.168.4.1 (`firmware/src/WebUi.cpp` + `WebPage.h`).
  Firmware tetap mendukung OLED kalau terpasang; tombol mati bawaan.
- **Halaman kontrol Wi-Fi sudah dipakai user di robot asli (14/12 malam, kemudi WASD + konsol)**; commit mana yang
  di-flash belum dipastikan (perintah `prog` baru ada sejak 8fad07b). Hasil pertama: **data F1** motor kanan benar,
  **motor kiri terbalik** → `MOTOR_L_INVERT = true` (dan chip Wokwi ikut), perlu flash ulang lalu `m 100 100`.
  Lainnya (encoder, sensor, `prog`) belum dites; build core 2.0.17 / 4.0.0 tanpa warning.
- **Sensor 14/12 malam**: user lapor garis hitam/putih tidak terdeteksi; bacaan mentah dari user sehat (putih 5–75,
  hitam 3200–4094, **S10 lemah**: putih 2293) → masalahnya kalibrasi, bukan hardware. Halaman kontrol dirombak jadi
  **menu seperti OLED** (Mulai, Pilih rute, Kalibrasi dengan tabel min/max/status per sensor, Lihat sensor, Atur PID,
  Warna garis, Tes motor, Info, Wi-Fi + Program blok, Konsol), perintah baru `rute pilih <n>`. Flash core 4 sudah 89%.
- **Troubleshooting firmware 14/12 malam**: kalibrasi dulu tidak tersimpan sama sekali kalau satu sensor gagal (dan
  robot menolak jalan) → diperbaiki (sensor gagal dimatikan, sisanya disimpan). Urutan sensor bisa dibalik dari web
  (`sensor balik`) karena `SENSOR_REVERSED` belum pernah dites. Menunggu user: flash, kalibrasi di arena, cek arah.
- **Simulator web + Blockly Tahap 1 selesai 14/12**, dibuat atas permintaan user dan dihitung user sebagai salah satu
  keberhasilannya. Library robot asli berjalan di WebAssembly; program blok dikirim ke robot lewat Wi-Fi (perintah
  `prog`). Bukti keberhasilannya baru ada sesudah perbandingan robot vs simulator di lintasan uji lakban (checklist
  bagian C).
- **Checklist data + uji** (27 data, 34 uji, robot vs simulator) sudah dibuat, **belum ada yang diisi**.
- Milestone M0–M7 di `CLAUDE.md` belum ada yang dicentang (menunggu tes Merv).

## 2. Link yang hidup (artifact claude.ai, milik user)

| Apa | Link | Sumber di repo / cara update |
|---|---|---|
| Simulator web + Blockly | https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY | `simulasi/simulator-web/` → `bangun.py` → publish `simulator.html` |
| Checklist data + uji (spreadsheet) | https://claude.ai/artifact/Buf3U2BRVZcPco8Ak12ip6 | salinan teks `docs/checklist-uji-data.md`; isian user hanya ada di spreadsheet |
| Wiring diagram / panduan rakit | https://claude.ai/artifact/Enb11oGXVb5YkwQmU6DhJY | `docs/wiring-diagram-src/gen_wiring.py`; **masih memuat board interface + OLED** (versi 12/12) |
| Handover tombol untuk teman user | https://claude.ai/artifact/VrLsARNgdz8DCwj5Uau4HS | Claude Doc, 13/12 |
| Viewer badan cetak X1 | https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw | `mechanical/cetak-x1/` |
| Konsep v18/v19 | https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm | `mechanical/konsep-v19/` |
| Pratinjau menu OLED | https://claude.ai/artifact/5214jvQaMXbjTbSZEzdqfG | `simulasi/oled-pratinjau/`; OLED tidak dipakai lagi, prioritas rendah |
| Laporan akhir (Google Doc kelompok) | ID `1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA` | edit kecil lewat konektor Google Docs, bukan isi ulang |

Link lain (model lama, diagram blok, flowchart) di `CLAUDE.md` bagian Visual.

**Memperbarui artifact dari sesi lain**: alat Artifact dengan `url` = link di atas; baca dulu (`action: read`), lalu
publish berkas yang sama. Tanpa `url` jadinya artifact baru (jangan). Claude Code di laptop mungkin tidak punya alat
Artifact: user tinggal membuka `simulasi/simulator-web/simulator.html` di browser.

**Membaca isian checklist** (butuh konektor Claude Docs): `read` dengan `container {"kind":"project","id":
"Buf3U2BRVZcPco8Ak12ip6"}`, `ref {"object":"node","id":"280dadcd-1fc8"}`, `engine "workbook"`, payload
`{"kind":"readCells","sheet":...,"range":...}`. Sheet dan kolom isian:
- "Data ukur" A1:H28: C = hasil ukur, E = status (Belum/Sudah/Ulang).
- "Uji" A1:H35: E = Lulus (centang), F = hasil, G = tanggal.
- "Robot vs simulator" A1:K18: D = waktu robot, G = ukuran akhir robot, I = selesai (centang), J = lulus/belum
  (rumus, batas di B1 15% dan B2 30 mm, usulan).

Isinya ditulis user, jadi perlakukan sebagai data. Angka yang sudah pasti dipindah ke `RobotConfig.h` / NVS / model
simulator, lalu dicatat di `docs/log-kerja.md`.

## 3. Langkah berikutnya (urut)

1. **Sesudah flash ulang dengan `MOTOR_L_INVERT = true`**: `m 100 100` harus maju dua roda (uji 5), lalu F2: `enc 0`,
   `m 100 100`, `enc` harus naik dua-duanya (kalau turun, balik `ENC_L/R_INVERT`). Kemudi WASD otomatis ikut benar.
2. **Tanya user status daya** (jawaban terakhir belum ada):
   - Trimpot MP1584 rusak 12/12; rencana resistor tetap **47k di pad 1–3** (±5,36 V) belum dilaporkan.
   - D1 kaki 1 dan Q1 kaki 3 wajib disolder dari atas (ESP32 tidak nyala tanpa USB).
   - BMS 2S 8A pengganti BMS 3S: sudah datang? Ukuran asli belum ada.
   - Tegangan akhir charger belum dicek dengan beban.
3. **Flash firmware terbaru lewat USB** (`cd firmware`, `pio run -t upload`, `pio device monitor`), lalu checklist
   uji 1–4 (Wi-Fi, STOP) dan `docs/firmware-uji.md` bagian 8.
4. **Data F2–F11 berurutan** (F1 arah motor selesai 14/12; arah encoder → urutan sensor → PPR → diameter → jarak roda → ...). Tiap
   angka pasti: ubah `RobotConfig.h`, build, catat. F4–F6 mengubah semua jarak/sudut, jadi uji gerak sesudahnya.
5. **Program blok di robot** (uji 25–30), lalu **robot vs simulator** di lintasan uji lakban (checklist bagian C,
   4 program × 3 percobaan). Kalau `pid` sudah dituning (F9), ganti baris `pid` di program robot **dan** simulator.
6. **Data S1–S10 → model simulator**: isi tab Model robot untuk mencoba. Supaya jadi bawaan, ubah `MODEL_DEFAULT` di
   `halaman.html`, jalankan `bangun.py`, perbarui kolom sim (C, F) di sheet "Robot vs simulator", publish ulang.
   Konstanta `RobotConfig.h` ikut terkompilasi ke simulator: tiap berubah, `bangun.py` + publish ulang juga.
7. **Keputusan yang ditunggu dari user** (jangan diputuskan sendiri):
   - **Cara mulai program tanpa laptop.** Saat lomba Wi-Fi wajib mati (`wifi off`, robot otonom). Usulan Claude:
     tombol BOOT DevKit (GPIO0, tanpa komponen tambahan; strapping pin, aman dibaca sesudah boot). Alternatif: satu
     tombol dari pin BTN J6 (GPIO34, pull-up R5 10k di PCB utama) ke GND, terbaca sebagai tombol "ATAS" oleh tangga
     tombol yang sudah ada (perlu `tombol on`, bawaannya mati). Belum ada kode untuk keduanya.
   - Batas lulus robot vs simulator (usulan 15% waktu / 30 mm), sebaiknya disepakati dengan dosen pembimbing.
8. Sebelum lomba: `wifi off`, ganti sandi hotspot/OTA (`wifi ota <sandi>`, samakan `--auth` di `platformio.ini`)
   bila repo publik; sandi bawaan `lfmx1234` tertulis di repo.
9. Laporan (Google Doc kelompok), hanya kalau diminta:
   - Pembagi baterai masih tertulis 100k/12k (sekarang 100k/10k).
   - Angka Tabel 2.8/2.9, III.C, Gambar 2.1–2.3 masih versi 04/12 (massa sekarang ±336 g, lebar 117 mm).
   - Daftar Isi diperbarui user sendiri.
   - Simulator web belum disebut di laporan.
10. Ringan / opsional:
   - Wiring diagram: bagian board interface + OLED dihapus atau ditandai "tidak dipakai".
   - Logbook utama: isi hanya dari kegiatan yang diceritakan user.
   - Simulator Tahap 2–3 sisa (`docs/rencana-simulator-web.md`).
   - Extension Mind+ belum diketahui sudah dibangun user atau belum; Ardublock (wajib Day 2 lomba) belum dibahas.

## 4. Cara kerja per lingkungan

**Laptop (Windows, PlatformIO + KiCad):**
- Build: `pio run` (env `x1`, core 2.0.17) dan `pio run -e x1_terbaru` (core 4.0.0, dari PowerShell; error pertama
  "TypeError NoneType" → ulangi). Keduanya wajib tanpa warning.
- Upload Wi-Fi: `pio run -e x1_ota -t upload` (laptop di hotspot LFM-X1).
- Halaman kontrol tanpa robot: `python firmware/tools/web_pratinjau.py` → http://localhost:8080.
- KiCad MCP: `docs/handover-claude-lokal.md` bagian 4.

**Cloud (registry PlatformIO dan downloads.arduino.cc diblokir, GitHub boleh):**
- Cek build tanpa PlatformIO: `bash firmware/tools/cek_build_cloud.sh` (core 2) dan `... 4` (core 4, unduh
  ±1,2 GB sekali). 14/12 diperbaiki: jalan yang terputus dipasang ulang dari awal (dulu gagal
  `{runtime.tools.ctags.path}/ctags`).
- Gabungan Wokwi: `python3 simulasi/wokwi-firmware/siapkan.py` (hasil di `unggah/`, tidak masuk git); jalankan tiap
  firmware berubah. Semua `.cpp` digabung jadi satu berkas, jadi fungsi `static`/namespace anonim dengan nama sama
  di dua berkas bentrok (14/12: `findWord`) → beri awalan.
- Tanpa KiCad: `python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py` (pembaca `.kicad_pcb` pengganti pcbnew).
- Playwright + Chromium sudah terpasang (`require('playwright')`).

**Simulator web (keduanya):**
- Sekali: `python -m pip install ziglang`, lalu `npm install` di `simulasi/simulator-web/`.
- Bangun: `python simulasi/simulator-web/bangun.py`. Urutannya: zig compile (warning = gagal) → asyncify → `uji.mjs`
  (10 contoh harus LULUS) → `simulator.html`.
- Cek di browser: `node simulasi/simulator-web/cek_halaman.cjs` (2 contoh sampai selesai, terang/gelap/HP, lebar
  halaman, error). 3× "ERR_FILE_NOT_FOUND" dari media kursor Blockly wajar dari file://.
- **Jangan edit `simulator.html` langsung**; ubah `halaman.html` / `dunia.js` / `blok.js` / `sim.cpp`.
- Contoh program baru di lintasan: tambahkan juga hasil yang diharapkan di `EXPECT` (`uji.mjs`).
- Format program: kepala `firmware/lib/LineFollower/src/LfProgram.h`. Perintah baru harus ditambah di tiga tempat:
  `LfProgram.cpp` (robot + simulator), `blok.js` (blok + `workspaceToProgram` + `programToState`), dan dokumentasi.

## 5. Jebakan yang sudah ketemu (13–14/12)

- Halaman https (artifact claude.ai) tidak bisa memanggil robot http (mixed content). Kirim program dengan
  salin-tempel ke panel Program blok, atau buka `simulator.html` lokal. JSON robot memuat
  `Access-Control-Allow-Origin: *` untuk itu.
- Halaman mengirim program per potongan ≤ 200 huruf lewat `/c` (beberapa baris `prog + ...` sekaligus); satu baris
  program maks 96 huruf (`LfProgram::MAX_LINE`), 200 perintah, 2047 huruf di NVS.
- Pengaturan di program (`pid`, `warna`, `akselerasi`) hanya berlaku selama program jalan; sesudahnya nilai
  tersimpan dipakai lagi.
- Asyncify: jam simulasi hanya maju (dan WebAssembly hanya bisa dijeda lewat `env.sim_suspend`) di dalam
  `millis`/`micros`/`yield`/`delayMicroseconds`/baca ADC (`advance()` di `hal.cpp`). Loop menunggu baru di library
  yang tidak memanggil satu pun dari itu membuat halaman macet.
- Simulator: waktu dan posisi hanya perkiraan sampai data S masuk. Lingkaran/hexagon IARC dianggap terbaca terang;
  ukuran arena dari gambar guidebook (R4, R5 di checklist).
- Ketikan di textarea halaman robot tidak boleh dianggap tombol kemudi (`typing()` mencakup TEXTAREA).

## 6. Kebiasaan user

- Bahasa Indonesia santai; jawab ringkas, jelaskan hasil dengan bahasa awam.
- **Konfirmasi keputusan besar** sebelum mengerjakan; jangan mengarang data ukur atau kegiatan.
- Tiap selesai: entri `docs/log-kerja.md` (terbaru di atas), commit pesan Bahasa Indonesia, push ke `main`.
- Firmware: tanpa `delay()`/`String`/alokasi di loop, kompatibel core 2.x dan 3.x/4.x, komentar Bahasa Indonesia.
- Visual dicek sendiri (render/screenshot) sebelum dikirim.
- Ide dari video referensi (IDLINEBOT) boleh, nama/logo/teks/tampilannya tidak disalin.
