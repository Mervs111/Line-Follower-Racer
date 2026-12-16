# Handover: PCB sensor THT baru (14/12/2026)

> **Status 14/12 malam: PCB rev A sudah dirancang** di `hardware/sensor-tht/` (README di sana: daftar komponen, urutan
> solder, pemasangan, angka firmware). Keputusan user: **busur landai 120 mm**, mux **IC SOIC-24** di sisi atas, aturan
> cetak aman sementara (jalur 0,8/0,6, jarak 0,6, pour 0,8, lubang 0,8). Dudukan: `mechanical/sensor-tht/` (skid baru
> 10,4 mm, tanpa spacer, sasis lama). Belum dicetak. Yang masih terbuka: uji jalur MUX_S3 (bagian 1), uji 1 pasang LED +
> fototransistor di breadboard, aturan Shelter PCB, timbang robot. Isi di bawah = latar belakang.

Untuk sesi Claude berikutnya. Permintaan user (14/12 malam): **"aku mau bikin PCB sensor THT yang seperti umumnya
aja"**, dikerjakan di sesi Claude lain. Baca juga `docs/handover.md` (keadaan robot keseluruhan) dan `CLAUDE.md`.

## 1. Kenapa

- **TEMUAN USER 15/12 malam (menggeser diagnosa di bawah):** dengan penerangan tambahan menghadap lantai (senter),
  **semua sensor membaca garis dengan baik**. Angka mentahnya belum dicatat. Artinya jalur baca ke-12 kanal (fototransistor,
  pull-up, mux, MUX_S3, kabel, ADC) bekerja saat itu, jadi tersangka MUX_S3 dan via +3V3 melemah (kontak putus-nyambung
  belum sepenuhnya gugur). Dugaan sekarang: **cahaya yang sampai ke fototransistor kurang** (LED IR QRE redup/mati,
  solder LED atau R 220 Ω, atau sensor terlalu tinggi/miring). Belum dibuktikan. Dicek dari PCB rev D: +5V untuk 12 LED IR
  = satu jalur berantai di F.Cu tanpa via, masuk dari S12 lalu ke S1, jadi satu putus di jalur itu akan mematikan S1 dulu,
  bukan hanya S7–S12. Cek berikutnya: LED IR ke-12 sensor lewat kamera HP tanpa senter; tegangan di tiap R 220 Ω
  (hitungan ±3,8 V = ±17 mA); rekam CSV dengan dan tanpa senter. Penerangan harus menempel di robot (bukan senter
  tangan) dan kalibrasi diulang dengan lampu menyala.
- PCB sensor sekarang (`hardware/sensor-garis/`, rev D, 12× QRE1113GR SMD di sisi bawah + mux CD74HC4067M SOIC-24,
  sudah dicetak ber-PTH dan dirakit): **S1–S6 sehat, S7–S12 (kanan) ngawur** (laporan user 14/12).
- Bacaan mentah sensor yang sehat bagus: putih 5–75, hitam 3200–4094 (S10 lemah, putih 2293).
- **Diagnosa 14/12 (belum dibuktikan dengan multimeter):** S7–S12 = kanal mux I8–I13, satu-satunya kanal dengan
  select **S3 = HIGH**. Firmware sudah dicocokkan dengan kedua file KiCad: GPIO32 = U1 pin 6 → J5 pin 4 (PCB utama,
  satu jalur B.Cu tanpa via) → kabel XH kabel ke-4 → J1 pin 4 → U13 pin 13 (S3). Jadi bukan salah pemetaan pin.
  Tersangka: solder pin 13 mux, solder kaki D32 header ESP32, J5/J1 pin 4, crimp kabel 4. **Koreksi 14/12 malam:**
  pin 12 (GND) dan pin 13 berseberangan di badan IC, jadi tidak bisa berjembatan; tetangga pin 13 hanya pin 14 (S2).
- **Petunjuk baru dari angka mentah putih user** (621/42/5/47/…/45/2293/75/42): kalau S3 tertahan LOW, S9–S12 membaca
  kanal yang sama dengan S1–S4, tetapi S9 = 45 ≠ S1 = 621 dan S10 = 2293 ≠ S2 = 42. Jadi **saat itu S3 bekerja**;
  kalau sekarang ngawur, kemungkinan kontak putus-nyambung atau masalahnya bukan di S3. Uji: tahan kanal 10 (S9), tutup
  sensor paling kiri (S1); angka ikut berubah = S3 tidak sampai ke mux.
- **Tersangka baru 15/12 (belum diukur):** di PCB sensor rev D, +3V3 untuk pull-up **S7–S12 dan VCC mux (pin 24)** hanya
  lewat satu jalur B.Cu + **satu via** tepat di kanan pin 24, sedangkan S1–S6 lewat jalur lain. Kontak buruk di sana
  kena persis separuh kanan, dan mux yang catunya tidak benar bisa membuat sensor lain ikut ngawur. Laporan user 15/12:
  sesudah uji jari, sensor yang ngawur **bertambah** (angka mentahnya belum ada). Ukur +3V3 di kaki kanan C1 dan di pin 24:
  `hardware/sensor-garis/titik-ukur.png`. Kalau hanya pin 24 yang kurang: kawat jumper C1 kaki kanan → pin 24.
- **PENTING: kalau putusnya di PCB utama / kabel / header ESP32, PCB sensor baru TIDAK menyelesaikan masalah.**
  Sarankan user tetap menjalankan uji 5 menit dulu: halaman robot → menu Lihat sensor → **Uji kanal mux (− / +)**,
  kanal 8, ukur pin 13 IC mux (kaki paling belakang di sisi kanan) ke GND: harus ±3,3 V (kanal 7: 0 V). Uji bunyi (robot mati) D32 ↔ pin 13 mux harus
  bunyi, pin 13 ↔ pin 14 dan pin 13 ↔ GND tidak boleh bunyi.

## 2. Keputusan yang harus ditanyakan ke user (jangan diasumsikan)

**Permintaan tetap user (14/12): "jangan lupa kasih LED madep bawah"** → PCB baru WAJIB punya LED yang menghadap ke
bawah (ke lantai). Tanyakan detailnya: LED indikator per sensor (menyala saat sensor melihat garis, seperti robot kit
umumnya) atau LED penerang; warna (umumnya merah/putih 3 mm). Catatan listrik: LED indikator per sensor **tidak boleh**
digantung langsung di jalur sinyal sensor ke mux (membebani pull-up, bacaan ADC rusak) dan tidak ada pin ESP32 sisa
untuk 12 LED. Pilihan umum: pembanding **LM393/LM339** per sensor (ambang trimpot) yang menyalakan LED, sinyal analog
tetap ke mux; atau transistor kecil per sensor. Kalau LED penerang (merah/putih), ingat cahayanya ikut terbaca
fototransistor IR (TCRT5000 punya filter, tetap cek) dan pemakaian arus +5V.

**DIPUTUSKAN USER (14/12): LED PENERANG** ("aku buat led penerang aja deh butuh soalnya"), bukan indikator per
sensor → tanpa LM393/LM339, tanpa transistor: tiap LED + resistor langsung ke +5V/GND, selalu nyala. **Warna putih
(user 14/12)**; jumlah: **usulan Claude 4 LED** (user minta saran, belum konfirmasi akhir), sebaris simetris di
belakang deret sensor, merata selebar PCB, tiap LED ≥ 5 mm dari lubang sensor; 6 hanya kalau PCB jauh lebih lebar. Saran: **putih** (hampir tanpa IR; merah 620–660 nm masih sedikit lolos filter fototransistor),
LED 3 mm di antara sensor, tidak tepat di sebelah lubang fototransistor; R 220 Ω untuk putih (Vf ±3 V, ±9 mA), 330 Ω
untuk merah. Arus +5V sudah ±200 mA untuk 12 LED IR sensor; 4–6 LED penerang menambah ±40–55 mA (MP1584 cukup).
Kalibrasi wajib dilakukan dengan LED penerang menyala; cek kontras hitam/putih (`Lihat sensor` → Rekam) dengan LED
penerang dicabut vs terpasang.

**UPDATE USER (14/12, lebih baru, menggantikan saran TCRT5000 di butir 1): "mau dibuat lebih lebar lagi dan gamau pake
tcrt, pake photodioda/phototransistor seperti umumnya".** Usulan Claude (menunggu konfirmasi user):
- Per sensor = **1 LED superbright 3 mm menghadap bawah + 1 fototransistor 3 mm lensa bening** (gaya kit robot umum).
  LED penerang di atas jadi **pemancar sensor** (12 LED, satu per sensor), bukan 4 LED hiasan lagi.
- **Fototransistor, bukan photodioda**: arusnya jauh lebih besar, cocok dengan rangkaian sekarang (+3V3 → R pull-up →
  kolektor = S1..S12, emitor → GND; gelap = bacaan besar, firmware tidak berubah). Photodioda butuh R 100k–1M, sinyal
  lambat menetap di mux (perlu `MUX_SETTLE_US` lebih lama).
- Nilai awal: LED putih +5V → 150–220 Ω (±9–13 mA, 12 LED ±110–160 mA); pull-up fototransistor **22k–47k** (cahaya
  pantul tampak lebih lemah dari QRE; tentukan dari uji breadboard 2 kanal dulu, rekam putih/hitam/arena dengan
  `Lihat sensor` → Rekam). Fototransistor silikon lebih peka ke merah daripada putih: kalau sinyal putih kurang, merah.
- Tiap fototransistor diberi **pelindung (heat shrink hitam / sekat)** supaya tidak melihat LED langsung; lebih peka
  cahaya lampu ruangan daripada pasangan IR → kalibrasi wajib di arena.
- **Lebih lebar**: robot maks 25 × 20 × 10 cm, massa sekarang ±336 g dari batas 350 g (FR4 1,6 mm ±0,3 g/cm²: tambah
  40 cm² = +12 g, mepet). Jarak sensor tengah tetap ≤ 10 mm (garis 2 cm harus kena ≥ 2 sensor); kerapatan sensor luar
  boleh renggang (untuk simpang T). `SENSOR_X_CMM`/`SENSOR_Y_MM` diisi ulang dari posisi baru.

**Transistor untuk LED? (pertanyaan user 14/12)** Umumnya **tidak perlu**:
- LED indikator lewat LM393/LM339: keluaran open collector sanggup menarik arus LED langsung (dijamin ≥ 6 mA, khas
  16 mA). Rangkai +5V → R 1k → LED → keluaran pembanding (±3 mA per LED). **Catu LM393/LM339 dari +5V, bukan +3V3**:
  masukan hanya benar sampai Vcc − 1,5 V (3,5 V di 5 V; 1,8 V di 3,3 V, sinyal gelap sensor sampai ±3,3 V akan salah).
- LED penerang selalu nyala: cukup resistor dari +5V. Transistor/MOSFET hanya kalau mau dinyalakan-matikan ESP32, dan
  J1 8 pin tidak punya pin sisa untuk itu.
- Transistor per sensor tanpa pembanding tidak disarankan: arus basisnya ikut membebani sinyal analog ke mux.

1. **Sensor THT apa?** Paling umum: **TCRT5000** (THT, 10,2 × 5,8 × 7 mm, jarak baca terbaik ±2,5 mm, rentang
   0,2–15 mm). Kit panitia IARC juga TCRT5000. Alternatif: ITR20001/T, atau LED IR 3/5 mm + fototransistor terpisah.
2. **Berapa sensor?** Firmware mendukung 12 (`SENSOR_COUNT`); mengubah jumlah = mengubah library, simulator, extension
   Mind+, halaman web (banyak tempat memakai 12). **Paling aman tetap 12.**
3. **Mux:** tetap pakai (ADC1 ESP32 tidak cukup pin untuk 12 sensor tanpa mux). Pilihan THT: **CD74HC4067E (DIP-24)**,
   atau **modul breakout mux 16 kanal** (HW-178, header 2,54) ditancap di PCB. Mux SOIC yang sudah terpasang bisa
   dipindah? (cuma 1, tanpa cadangan.)
4. **Tempat cetak: DIPUTUSKAN USER (14/12) → Surabaya, utamanya SHELTER PCB: TANPA PTH (lubang tidak berlapis) dan
   via harus sesedikit mungkin** (via = kawat yang disolder atas-bawah manual). Aturan desain Shelter PCB (lebar jalur,
   jarak, lubang, jarak pour) **belum diketahui → tanyakan user**; sementara pakai aturan ELMECH yang lebih ketat (jalur
   ≥ 0,5, lubang ≥ 0,6, jarak ≥ 0,35, jarak pour ≥ 0,8, PDF hitam-putih tanpa mirror) dan aturan tanpa PTH di
   `CLAUDE.md` (kaki THT hanya bisa disolder di sisi seberang badan; via 1,8/0,8, tidak di bawah badan komponen).
   Akibatnya untuk PCB ini:
   - LED + fototransistor menghadap lantai → **badan di sisi bawah, disolder di sisi atas (F.Cu)** → rancang
     **satu sisi: semua jalur di F.Cu**, sisi bawah tanpa tembaga (atau hanya pour GND tanpa sambungan ke pad tertutup).
     Persilangan jalur: lewat sela kaki, resistor THT sebagai jembatan, atau kawat jumper; via hanya kalau terpaksa.
   - Mux: SOIC (atau modul) di **sisi atas** supaya pad/kaki tersolder di F.Cu. Modul HW-178 di header: header dari
     atas berarti solder di bawah → bentrok; pakai SOIC SMD di F.Cu, atau modul dipasang dari bawah (cek tinggi ke lantai).
   - J1 XH 8 dari atas → kakinya tersolder di B.Cu → perlu ±8 via ke F.Cu. Pilihan lain: kaki J1 disolder dari sisi
     atas (header diangkat ±1 mm), atau kabel langsung disolder ke pad F.Cu. **DIPUTUSKAN USER (14/12): J1 XH 8 dari
     atas, kaki disolder di B.Cu, 8 via ke F.Cu** ("tetep 8 via deh"); via di luar badan J1, dekat kakinya.
   - Catat jumlah via akhir di README PCB; targetnya **8 (hanya untuk J1)**, via lain hanya kalau terpaksa.
5. **Bentuk:** tetap jangkar/busur seperti rev B–D, atau **lurus** seperti umumnya (lebih gampang, tikungan tajam sedikit
   lebih buruk; arena IARC semuanya simpang T 90°, jadi lurus cukup).
6. **Tinggi pasang (lihat 3.4):** TCRT5000 tinggi ±7 mm, tidak muat di bawah PCB pada tinggi sekarang.

## 3. Batasan dari bagian robot yang lain (supaya PCB utama, kabel, firmware tidak ikut diubah)

### 3.1 Konektor (wajib sama kalau kabel + PCB utama tetap)
**J1 = JST XH 8 pin tegak (B8B-XH-A)**, urutan pin: 1 +5V, 2 +3V3, 3 GND, 4 MUX_S3, 5 MUX_S2, 6 MUX_S1, 7 MUX_S0,
8 MUX_SIG. Pasangannya J5 di PCB utama (urutan sama). Posisi J1 sekarang: KiCad (208,75; 83,06) = robot x +8,75,
y 97,49 mm; steker dicolok dari atas, kabel ke J5 di tepi kiri PCB utama.

### 3.2 Listrik (firmware mengandaikan ini)
- **Tegangan sinyal maks 3,3 V**: pull-up fototransistor ke **+3V3** (bukan +5V), VCC mux +3V3 + 100 nF. ADC ESP32
  GPIO36, atenuasi 11 dB.
- Polaritas: **gelap / garis hitam = angka besar** (fototransistor kolektor-ke-pull-up, emitor ke GND). Rangkaian
  sekarang: LED IR ← 220 Ω ← +5V (±17 mA), kolektor ← 12k (rancangan 10k) ← +3V3. TCRT5000: LED 220 Ω dari 5 V OK
  (±16 mA), pull-up 10k ke 3V3 (bisa dituning; lantai abu-abu arena → lihat `docs/firmware-uji.md` bag. 8).
- LED IR selalu nyala (tidak ada pin IR_EN). Total arus 12 LED ±200 mA dari +5V (buck MP1584).
- **Kanal mux:** sekarang S1..S12 = I2..I13 (`Pins::MUX_FIRST_CHANNEL = 2`, `firmware/lib/LineFollower/src/Pins.h`).
  Boleh diganti (mis. I0..I11 → `MUX_FIRST_CHANNEL = 0`), asal 12 kanal berurutan. S1 = sensor paling **kiri** dilihat
  dari belakang robot. Kalau terbalik tidak perlu ubah kode: perintah `sensor balik` / tombol di menu Lihat sensor.
- Select mux S0..S3 = GPIO 26 / 25 / 33 / 32.

### 3.3 Posisi + pemasangan mekanik (sasis cetak `mechanical/cetak-x1/`)
- Koordinat: KiCad **X = 200 + x robot**, **Y = 180,55 − y robot** (y = mm di depan poros roda, + x = kanan). Proyek
  KiCad baru sebaiknya memakai sistem yang sama.
- **2 lubang M3 H1/H2**: KiCad (195,25; 95,00) dan (204,75; 95,00) = robot (±4,75; 85,55). Baut M3 × 10 dari atas
  hidung sasis → spacer → lubang H1/H2 → skid cetak di bawahnya (mur tertanam di skid). Pertahankan lubang ini.
- Outline sekarang: KiCad X 152,82–247,18, Y 49,55–100,50 (±94,4 × 51 mm), tangkai + tab 2 lubang menempel di bawah
  hidung sasis. Kalau outline baru melebar/memanjang, cek tabrakan dengan sasis + roda (robot 117 mm lebar, ban di
  x ±49 dari tengah, Ø36): jalankan `python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py` (membaca
  `hardware/sensor-garis/sensor-garis.kicad_pcb`; ganti path kalau proyek baru di folder lain) → "Cek tabrakan".
- Sensor lama: 12 titik jarak 8 mm di busur, tabel di `hardware/sensor-garis/REVISI.md` (rev B). Garis hitam 2 cm:
  jarak antar sensor **≤ 10 mm** supaya posisi halus (minimal 2 sensor di atas garis).

### 3.4 Tinggi (ini yang paling berubah dengan THT)
- Sekarang: sisi bawah PCB sensor **z = 4,8 mm** dari lantai, muka QRE1113 ±3,1 mm (QRE tipis ±1,7 mm), spacer 3,6 mm
  (lama) / 4,6 mm (gen terbaru), skid di bawah H1/H2.
- **TCRT5000 tinggi badan ±7 mm** → kalau dipasang di sisi bawah pada z 4,8 akan menabrak lantai. Pilihan:
  (a) PCB dinaikkan: sisi bawah PCB ±9–10 mm (muka TCRT ±2–3 mm dari lantai) → spacer + skid di `gen_cetak_x1.py`
  (`SB_Z`, spacer, skid) dibuat ulang, sasis tidak perlu dicetak ulang kalau baut M3 cukup panjang;
  (b) TCRT dipasang dari atas lewat lubang/coakan PCB (umum di robot kit) supaya tinggi PCB tetap.
  Tanyakan user, lalu sesuaikan `SB_Z` dan konstanta spacer/skid di `mechanical/cetak-x1/gen_cetak_x1.py`.
- Massa robot ±336 g, batas lomba 350 g: PCB THT + TCRT lebih berat dari QRE (perkiraan +5–10 g), cek lagi.

## 4. Yang harus diubah sesudah PCB baru jadi

1. `firmware/lib/LineFollower/src/RobotConfig.h`: `SENSOR_X_CMM` (x tiap sensor, 0,01 mm, S1..S12 kiri → kanan),
   `SENSOR_Y_MM` (mm di depan poros), mungkin `MIN_CAL_RANGE`, `LINE_THRESHOLD`. `Pins.h`: `MUX_FIRST_CHANNEL` kalau
   kanal berubah.
2. Build: `bash firmware/tools/cek_build_cloud.sh` dan `... 4` (core 2.0.17 + 4.0.0, wajib tanpa warning; flash core 4
   sudah 90%).
3. Simulator: `python3 simulasi/simulator-web/bangun.py` (10 uji harus LULUS) lalu publish ulang
   https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY. Wokwi: `python3 simulasi/wokwi-firmware/siapkan.py` (chip tiruan
   `robot-lfm.chip.c` mungkin punya posisi sensor sendiri, cek).
4. Mekanik: `kicad_tanpa_pcbnew.py` (spacer/skid/tabrakan), publish ulang viewer
   https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw (index.html + cetak-x1-model.json).
5. Wiring diagram https://claude.ai/artifact/Enb11oGXVb5YkwQmU6DhJY (`docs/wiring-diagram-src/gen_wiring.py`), laporan
   (Google Doc kelompok, edit kecil lewat konektor, jangan isi ulang), `CLAUDE.md` bagian PCB, `docs/log-kerja.md`.

## 5. Alat yang sudah ada untuk menguji PCB sensor baru (firmware 14/12, belum dites di robot)

Halaman robot http://192.168.4.1 (hotspot LFM-X1), menu:
- **3 Kalibrasi**: lama 3–30 s (bawaan 10), tabel min/max/beda/status per sensor; sensor gagal dimatikan, robot tetap
  jalan kalau S6/S7 baik dan maks 2 gagal.
- **4 Lihat sensor**: bar + nilai mentah, cek arah + tombol "Balik urutan sensor", **Rekam** (CSV), **Uji kanal mux − / +**
  (perintah `mux <0-15>|off`, kanal ditahan supaya pin select bisa diukur).
- Konsol: `raw`, `pos`, `calshow`, `sensor balik|normal|terbalik`, `mux`.

## 6. Cara kerja user (ringkas)

Bahasa Indonesia santai, sering huruf besar kalau buru-buru; kuota Claude user sedang tipis → **catat progres di
`docs/log-kerja.md` dan commit + push sering**. KiCad 10 ada di laptop user (MCP KiCad di `hardware/tools/kicad-mcp/`,
lihat `docs/handover-claude-lokal.md`); sesi cloud tidak punya KiCad tapi bisa membaca `.kicad_pcb` dengan
`mechanical/cetak-x1/kicad_tanpa_pcbnew.py` (parser s-expression) dan membuat file KiCad dengan generator Python
(contoh `hardware/tools/gen_sch_utama.py` + `kisym.py`). Konfirmasi keputusan besar sebelum mengerjakan.
