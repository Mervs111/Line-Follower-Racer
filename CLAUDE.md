# Line Follower ESP32 + Block Programming

> **Status Akhir PjBL (22/12/2026):** Robot **LFM X1** selesai dirakit & diuji (**massa timbang aktual `270 g`**). Hasil akhir 10 sasaran: **5 LULUS** (error berhenti `±18–22 mm`, garis hilang `12/12` dalam `352–419 ms`, proteksi baterai lemah multimeter `3,25–3,31 V/sel` di ambang `6,4 V`, biaya dibelikan departemen mengacu RAB `Rp937.390`, dokumentasi lengkap), **4 GAGAL** (kecepatan `±0,08–0,1 m/s` akibat pusat massa berat ke belakang, keterulangan `12,4%`, deteksi simpang di lintasan tak rata, *path planning* `5/6` di demo), **1 BELUM TERBUKTI** (uji statis kertas milimeter). Laporan Akhir Google Docs & PPT Canva (`DAHd57qvFCQ`, 34 slide + 4 diagram baru + 2 video bukti) sudah sinkron 100%. Ringkasan terkini selalu di [`docs/handover-antigravity.md`](docs/handover-antigravity.md).

## Tujuan
Robot line follower yang murah tapi performanya bagus, bisa diprogram pakai blok (Mind+ user extension, MicroBlocks opsional).
Arsitektur 3 lapis:
1. **Library C++ `LineFollower`**: logika aslinya, ditulis & dites duluan
2. **Desain blok**: 1 blok = 1 fungsi library
3. **Extension Mind+**: blok menghasilkan kode C++ yang memanggil library (compile native → PID tetap cepat)

Target lomba: **IARC XII Smart Robotics tingkat SD** (9–10/01/2027; guidebook `docs/GUIDEBOOK SD.pdf`, baca itu,
jangan dari ingatan). Arena 4 × 3 m banner FL, **garis hitam 2 cm**, **bentuk tangga/H, bukan grid**: 2 jalur panjang
(±3,7 m, berjarak ±2 m) dihubungkan 3 jalur melintang, semua simpang T 90°, tanpa tikungan lengkung. 4 zona tim di
pojok (start + 2 lingkaran 10 poin di cabang pendek); di tengah 2 lingkaran biru 30 poin dan 1 hexagon 50 poin (babak
grup 4 robot sekaligus, jadi objek tengah kemungkinan diperebutkan). Jarak antar simpang ±0,3–0,9 m (perkiraan dari
gambar, ukuran tidak tertulis). Misi: dorong kubus 4 × 4 × 4 cm keluar zona poin lalu ke finish, 5 menit/match,
peringkat dari poin. Robot maks 25 × 20 × 10 cm, **350 g** (butir C; butir A menulis 500 g), Li-ion maks 8,2 V ± 1 V (butir A.e: 4000 mAh).
Program onsite pakai **Ardublock** (wajib di Day 2), belum dibahas terhadap rencana Mind+. Spesifikasi kit panitia
(Nano, TCRT5000 5 ch, motor kuning) tidak wajib. Robot dibuat **serbaguna** (arena lomba + lintasan banyak tikungan).

## Rancangan terkini (22/10/2026)

### Elektronik
- **MCU: ESP32 biasa (DevKit 30 pin, CH340/CP2102)**, bukan S3 (harga). Hanya ADC1; ADC2 tidak dipakai (bentrok WiFi).
- **Sensor: 12× QRE1113GR** (LED IR + fototransistor SMD; pin 1 A, 2 K, 3 C, 4 E) di sisi bawah PCB sensor.
  A ← R 220 Ω ← +5V (±17 mA), K → GND, C ← R 10k (**dipasang 12k**, 07/12; **19/12 info user: S6 dan S7 12k, sepuluh lainnya 6,8k**, diganti sesudah Kamis 17/12 = tersangka utama "putih kebaca hitam"; 20/12 ditunda: 19/12 malam robot jalan dengan 6,8k, jadi cek dulu hidung robot mengambang saat PCB interface dilepas; gambar `hardware/sensor-garis/ganti-resistor-12k.png`) ← +3V3, C → label `S1`…`S12`, E → GND. LED IR **selalu nyala**
  (tanpa MOSFET/IR_EN): andalkan kalibrasi + pelindung cahaya.
- **Mux: IC CD74HC4067M SOIC-24W** (`Package_SO:SOIC-24W_7.5x15.4mm_P1.27mm`) disolder di PCB sensor: VCC +3V3 +
  C 100 nF, E̅ → GND, **S1–S12 = I2–I13**, I0/I1/I14/I15 tidak tersambung, COM → `MUX_SIG`, select → `MUX_S0`…`MUX_S3`.
  **Dipilih: CD74HC4067M SOP-24 (SOIC, bukan SSOP; dikonfirmasi penjual) Rp20.000 di WKH Electronic (Tokopedia), 1 pcs
  tanpa cadangan** (26/10; **sudah datang**, info user 03/12). Cadangan toko: 74HC4067D (SO-24) Rp35.000 di marconijawa. Hindari akhiran DB/SM (SSOP).
- **J1 PCB sensor = JST XH 8 pin** (B8B-XH-A): 1 +5V, 2 +3V3, 3 GND, 4 MUX_S3, 5 MUX_S2, 6 MUX_S1, 7 MUX_S0,
  8 MUX_SIG. Konektor pasangannya di PCB utama **wajib urutan sama**.
- Motor N20 6V 500 RPM + encoder, **roda ban silikon beli Ø36, dipotong user jadi lebar 19** (13/12; lebar asli diukur 33, listing 30; dulu velg cetak + ban TPU Ø34 × 18); driver TB6612FNG (modul).
- Daya: 2S (2× 18650, holder 76×42×20 mm), BMS 2S, charger 2S USB-C (di dinding belakang rangka, OUT ke P+/P− BMS),
  buck MP1584 5 V, pembagi baterai 100k/**10k** (13/12: R2 ternyata terpasang 103 = 10k, bukan 12k; `VBAT_DIVIDER` 110/10, KiCad tetap 33k).
  **12k hanya di pull-up 12 sensor** (PCB sensor); R4, R5 di PCB utama **10k** sesuai KiCad (13/12, info user: 12k habis
  untuk PCB sensor; batas tombol `BTN_EDGE_*` 613/1288/1886/2374/2875, **kelima tombol lulus tes 13/12**), KiCad tidak diubah.
- UI: OLED 0,96" I2C (bacaan sensor tampil sebagai bar) + **5 tombol 6×6 di board interface** (tangga resistor ke
  GPIO34, rev B 03/11), buzzer aktif + S8050 di PCB utama. **Tanpa IMU** (arahan dosen
  09/10: belok 90° di persimpangan pakai selisih encoder lalu dikunci ke garis oleh sensor). **Tanpa MCP23017/LED
  indikator**. I2C hanya untuk OLED. **13/12 sore: OLED + board interface dibuang** (user: "BUANG AJA OLED AMA PCB
  INTERFACE ... KONTROL LEWAT LAPTOP", sesudah tombol ATAS terbaca terus), robot dikontrol dari halaman web lewat
  hotspot Wi-Fi robot; firmware tetap mendukung OLED kalau terpasang, tombol mati bawaan (`tombol on`).

### Pin ESP32 (dari `docs/skematik-v1.md`, 13/10; sudah di `firmware/lib/LineFollower/src/Pins.h` sejak 28/11)
TB6612 sejak 05/12 mengikuti **PCB utama tanpa PTH** (keputusan user); PCB utama versi PTH masih PWMA/AIN1/AIN2
18/5/17, PWMB/BIN1/BIN2 16/4/15, STBY 2.
| Fungsi | GPIO | | Fungsi | GPIO |
|---|---|---|---|---|
| MUX_SIG (ADC1) | 36 | | TB6612 PWMA / AIN1 / AIN2 | 15 / 4 / 2 |
| VBAT_SENSE (ADC1) | 39 | | TB6612 PWMB / BIN1 / BIN2 | 18 / 17 / 5 |
| MUX_S0 / S1 / S2 / S3 | 26 / 25 / 33 / 32 | | TB6612 STBY (pull-down TB6612, LOW saat boot) | 16 |
| BTN tangga 5 tombol (R5 pull-up 10k) / AUX | 34 / 35 | | ENC_L A / B | 13 / 14 |
| Buzzer (R4 pull-down, LOW saat boot) | 12 | | ENC_R A / B | 23 / 19 |
| I2C SDA / SCL | 21 / 22 | | IR_EN (tidak dipakai lagi) | 27 |

Semua pin taruh di `Pins.h` sebagai satu-satunya sumber kebenaran. Kedua jalur PCB (lihat Riwayat 08/10) wajib
memakai pin map yang sama.

### PCB
- **PCB sensor THT rev A (14/12, belum dicetak)**: `hardware/sensor-tht/` (README + SPEC), pengganti PCB sensor QRE. 12
  LED putih 3 mm + 12 PT204-6C menghadap lantai, busur landai 119,6 × 62,7 mm (pilihan user), jarak sensor 9,6, mux
  SOIC-24 di atas, J1 + H1/H2 + kanal I2–I13 sama dengan PCB lama. **Tanpa PTH**: semua jalur di F.Cu tanpa persilangan
  (resistor THT = jembatan di atas rel), **8 via** semuanya untuk J1. Papan dibuat skrip `hardware/tools/gen_pcb_sensor_tht.py`
  (koordinat pasti, tanpa autorouter), sambungan per sisi dicek `cek_tanpa_pth_sensor.py` (DRC KiCad menganggap lubang
  berlapis). Pad satu sisi = `*.Cu` + "remove unused layers"; pad yang lapisnya hanya F.Cu diubah KiCad 10 jadi dua sisi
  saat dimuat. Dudukan: `mechanical/sensor-tht/` (menempel di bawah hidung, skid 10,4 mm). `RobotConfig.h` belum diubah
  (angkanya di README), diganti saat papan terpasang.
- **PCB sensor**: `hardware/sensor-garis/` (KiCad 10, buatan user; asli di `C:\ITS\LineFollowerRacer\PCB_LFM_FIX\` →
  sekarang salinannya di `LineFollowerRacer/` dalam repo, di-gitignore). **Rev B (disetujui)**: bentuk jangkar, lebar
  95 mm, 12 QRE jarak 8 mm di busur (tengah ±4,25, segmen 5/5/12/25/40°), DRC 0. Koordinat sensor untuk firmware
  dan riwayat revisi di `hardware/sensor-garis/REVISI.md`. **Rev C (20/11, aturan 0,5/0,7)**: posisi QRE sama, pita
  busur lebih tebal ke belakang, U13/C1/J1 mundur 2,5 mm, 24 resistor di F.Cu, GND dirouting sebagai jalur; DRC 0 /
  0 unconnected / parity 0. 21/11: leher pour 0,48 dirapikan (via S8 geser 0,1 mm), warning tinggal footprint U13.
  **Rev D (02/12, permintaan user "via diminimalisir")**: 12 R10k mundur 3,3 mm ke belakang sensornya, C1 pindah ke
  antara U13 dan J1, routing ulang (`autoroute/README.md` bagian rev D): **72 → 34 via**, DRC 0 / 0 unconnected /
  parity 0. **PCB sensor sudah dicetak dengan PTH (info user 05/12): jangan diubah lagi**, aturan tanpa PTH tidak
  berlaku untuknya. **Dicetak dua kali (info user 15/12)**: cetakan pertama hijau (disolder 01–02/12), cetak ulang
  **rev D putih** = yang terpasang di robot (dikenali dari foto: C1 di antara U13 dan J1). Gerber di folder proyek sudah rev D; `hardware/Gerber PCB X1/sensor-garis/`, zip, dan `PDF CETAK/` (buatan
  user) masih rev C sampai diekspor ulang. Salinan `hardware/PCB X1/` milik user (dibuka di KiCad) masih rev C.
- **PCB utama baru**: `hardware/pcb-utama/` (KiCad 10, dibuat 22/10 oleh `hardware/tools/gen_pcb_utama_awal.py`;
  nama folder boleh diganti user). Isi awal: outline **"mobil F1"** 100 × 127 (pilihan user 22/10, `MAIN_R` di
  `ltm_v16.py`; perbandingan opsi https://claude.ai/artifact/PYASQTHgLPKjVaxw33yyMZ), lubang, gambar bantu penempatan
  (User.Drawings), outline PCB sensor (User.Comments). **Skematik sudah dibuat Claude 22/10** (atas permintaan user,
  `hardware/tools/gen_sch_utama.py` + `kisym.py`; ERC 0, netlist dicek terhadap tabel pin). **Layout 22/10**:
  21 footprint ditempatkan sesuai model v16, routing pertama FreeRouting (`hardware/tools/autoroute/`) + GND pour 2 sisi,
  0 unconnected; tertunda: Q1 → `TO-92_Inline_Wide` (ganti di Eeschema + F8, jangan buat ulang skematik karena UUID
  acak), keputusan SW1 (pad pemasang 0,25 mm), merapikan jalur, footprint
  SW2/SW3 → tactile 12×12 mm dan J2/J3 → JST XH 6 pin (ikut barang di RAB 27/10). Koordinat sama dengan proyek PCB sensor (X = 200 + x robot, Y = 180,55 − y robot). J5 JST XH 8 pin
  di tepi miring sidepod kiri (pin 1 dekat hidung), urutan = J1; C1 elko di sidepod kiri. ESP32 di socket di atas (jangan di bawah, keputusan user 18/10). Penjelasan di
  `hardware/pcb-utama/README.md`. **Skematik rev B (03/11)**: J6 1×6 ke board interface (+3V3, GND, SDA, SCL, BTN, AUX),
  J4/SW2/SW3/R6 dihapus, C2 100 nF di VBAT_SENSE, J2/J3 XH 6 pin, Q1 TO-92 Wide; ERC 0. **Layout rev B (04/11)** dari
  file: `hardware/tools/gen_pcb_utama_v17.py` + FreeRouting `-mp 8` (SES di `pcb-utama/routing/`), trapesium
  86,6/62 × 58, ESP32 melintang di tengah, TB6612 di bawahnya, SW1 di tepi kiri; DRC 0 error / 0 unconnected / parity
  0 (warning SW1 pad dikecilkan, jangan Update from Library). Butir "tertunda" rev A di atas sudah tidak berlaku.
  **Routing ulang 20/11 (aturan 0,5/0,7)**: router sendiri, GND dirouting sebagai jalur, VBAT/BAT+ 0,8, motor 0,6,
  pad SW1 1–3 lebar 1,3, pad GND J1 baterai penuh ke pour; outline tetap. DRC 0 error / 0 unconnected; parity 10 =
  beda nama net otomatis sesudah skematik diedit user 19/11 (netlist sama), hilang dengan F8. 21/11: 2 leher pour
  < 0,5 dipotong rule area kecil "potong leher GND" (F.Cu dekat U1.30, B.Cu antara pad C1); warning tinggal SW1.
  **Board interface**: `hardware/board-interface/` (skematik rev A dari `gen_sch_interface.py`; **PCB rev B 14/11**
  dari `gen_pcb_interface.py` + `autoroute/sisa.py`: **39 × 45 mm simetris**, OLED di tengah, 5 tombol sebaris di
  belakangnya (KEMBALI, ATAS, OK, BAWAH, LANJUT; permintaan user), 4 lubang M2 ke rangka + 4 lubang M2 spacer OLED
  (jarak lubang OLED belum diukur dari modul asli), J1 di sisi bawah tepat di atas J6, DRC 0; dirouting ulang 20/11
  untuk aturan 0,5/0,7. Gambar bantu outline
  interface di PCB utama masih rev A). `hardware/ltm-main/` = PCB utama v2 lama (13/10, kabel pita IDC), tidak dipakai.
- **Aturan cetak terbaru (20/11, info user) untuk LFM X1: jalur min 0,5 mm, clearance 0,7 mm**, via 1,3/0,7; ketiga
  PCB X1 sudah ikut (gerber + PDF cetak di `hardware/Gerber PCB X1/` + zip dan `hardware/PDF CETAK/`). LFM X2 belum.
- **Tanpa PTH (04/12, tempat cetak Surabaya)**: kaki THT tertutup badan hanya di B.Cu, via 1,8/0,8 = kawat solder
  atas-bawah, tidak di bawah badan komponen (boleh di bawah badan modul, bukan di jalur header). **Board interface
  tanpa PTH (04/12) DIBATALKAN 05/12** (user: board interface lama ber-PTH yang sudah dicetak masih bisa dipakai):
  file revisinya di `arsip/hardware/board-interface-tanpa-pth/`; `hardware/board-interface/` dikembalikan ke versi
  lama (rev B 20/11, Gerber di `Gerber PCB X1/board-interface/`). Pin J1 (B.Cu) dan 8 lubang board interface lama
  berimpit tepat dengan J6 / rangka PCB utama tanpa PTH (dicek 05/12). **PCB utama tanpa PTH selesai 05/12**
  (`hardware/pcb-utama/tanpa-pth/jadi/`, README di folder induknya): **R1–R5 jadi SMD 0805 di B.Cu** (keputusan user;
  C1/C2/Q1/D1 tetap THT), cincin F.Cu pad tertutup dibuang (jalur F.Cu 0,45 mm dari tepi lubang, perlu dicek ke
  tempat cetak), AUX diputus, DRC 0 / 0 unconnected, **51 via**. **Pin TB6612 versi ini beda** (PWMA 15, AIN1 4,
  AIN2 2, STBY 16, BIN1 17, BIN2 5, PWMB 18): `Pins.h`, belajar-wifi, Wokwi **sudah diganti 05/12** (versi PTH jadi
  tidak cocok dengan firmware). **Audit 05/12 siang** (`skrip/audit.py`): SW1 diganti footprint **MSK-12D19 3 kaki
  2,5 mm** (`ltm:SW_Slide_SPDT_Angled_MSK-12D19_P2.50mm`; CK lama 2,0 mm salah, dikonfirmasi user), via VBAT dipindah
  keluar dari boss baut H3, Gerber diekspor ulang; DRC 0 / ERC 0 / netlist cocok. PCB utama versi PTH di
  `hardware/pcb-utama/` masih footprint CK. **05/12 sore: tempat cetak = ELMECH PCB** (jalur >= 0,5, lubang >= 0,6,
  jarak jalur >= 0,35, **jarak pour >= 0,8**, PDF hitam-putih tanpa mirror): pour PCB utama 0,8, J1 geser 2,5 mm kiri,
  via keluar dari bawah plastik header (sisa ML_P 0,55 mm di header TB6612), PDF cetak di `jadi/pdf-cetak/`. **Request cetak ke ELMECH dikirim user 05/12, papan diambil 08/12 malam** (cetak ulang, pengganti PCB utama ber-PTH). Maksimal 1–2 router `x2_cari.py` sekaligus (4 proses memenuhi disk lewat pagefile).
- **Aturan cetak (tempat cetak user, 21/10)**: jalur min **0,3 mm**, jarak beda net 0,254, ke ground pour **0,5**,
  via 0,6/1,0 (2 layer 1,27), slot 1/1,5, silkscreen 0,2, mask expansion 0,1. SOIC aman, SSOP 0,65 tidak. Isian
  KiCad di `docs/aturan-cetak-pcb.md`, template impor di `hardware/aturan-cetak-template/`. **SPECTRA pcb (17/11, chat)**: lubang
  min 0,7 / pad 1,2, slot min 1, jarak aman 0,3 (0,254 mentok, di bawah 0,3 risiko pemesan), cek desain hanya 1x;
  LFM X2 sudah ikut (via 0,7), PCB PjBL juga sejak 20/11. Konstanta `FAB` di
  `gen_pcb.py` masih aturan lama (0,8 mm).

### LFM X2 (side project, mulai 15/11)
- `hardware/lfm-x2/` (baca `README.md` di sana): **full SMD gaya Ichibot Ultimate 5 Max, di luar RAB PjBL, dana
  sendiri; rancangan utama di atas tidak berubah.** Keputusan user: modul ESP32-WROOM-32E + CH340C + USB-C di papan,
  **4× BTN7971B** (TO-263-7). Pin X2 beda dari jalur utama, **disusun ulang 16/11 untuk routing** (tabel di README
  X2): ML_IN1/IN2 = 13/21, MR_IN1/IN2 = 15/19, DRV_EN = 2, ENC_L 4/18, ENC_R 16/5, BUZ 27, SDA/SCL 22/23; START di
  GPIO35, MUX/VBAT/BTN sama dengan jalur utama.
- **Rev B (15/11, rombak keputusan user)**: 4 proyek KiCad `utama/` (segitiga, ESP32 + hampir semua komponen di sisi
  bawah), `antarmuka/` (OLED 0,96" + 7 tombol, ditumpuk 11 mm di atas), `driver/` (4× BTN7971B, 11 mm di bawah
  bagian belakang), `sensor/` (bulan sabit + leher garpu, 12,5 mm di bawah ujung segitiga, **kabel JST XH 8 pin** ke
  utama: J3 siku di sisi bawah utama, J1 tegak di sensor). Sensor = **12× QRE1113GR** (16/11, ganti PT67-21B + LED IR
  3528), posisi = busur PCB sensor rev B. **ESP32 membujur di tengah papan utama, antena ke depan** (16/11; modul
  y 34,7–60,2, larangan antena y 53,4–61,0; J4 socket antarmuka di kiri ESP32, J5 driver di kiri belakang). **LiPo 2S** kecil di dudukan 3D print di atas motor, konektor **XT30** (J1 XT30PW-M siku di kanan
  belakang papan utama, pin 1 = GND, pin 2 = BAT+; pack belum dipilih). Pin konektor
  antar-papan didefinisikan sekali (`KONEKTOR` di `gen_sch_x2.py`) dan dicek `cek_net_x2.py` + cek tumpuk.
- Generator: `gen_lib_x2.py`, `gen_sch_x2.py [papan]`, `cek_net_x2.py`, `gen_pcb_x2.py tata|peta|pour [papan]`
  (python KiCad). **Keempat papan dirouting Claude 16–17/11** (permintaan user "ROUTING SEMUA PCB SEKARANG", sesudah
  rombak tata letak) dengan router sendiri `hardware/tools/autoroute/x2_router.py` + `x2_cari.py` (FreeRouting
  gagal): jarak ≥ 0,3 (utamakan 0,4), GND pour 2 sisi + jalur GND; **semua papan ERC 0, DRC 0 error / 0 unconnected /
  parity 0** (17/11), hasil per papan di README X2. Papan utama memakai jalur tetap sebelum router:
  `x2_vbat_utama.json` (VBAT + GND XT30), `x2_fanout_utama.json` (dibuat `x2_fanout_utama.py`: fanout deret kanan
  ESP32, MUX ke J3, GND USB-C/R CC/CH340C), `x2_sambungan_utama.json` (`ekspor --ganti`). Pelajaran: pad GND di titik
  sempit diberi jalur tetap, jangan diandalkan ke pour (router tidak melihat pour). Jangan jalankan `tata` lagi untuk
  papan yang sudah ada jalurnya (perlu `--paksa`, menghapus jalur). Rev A (1 PCB 94,5 × 177 mm) di
  `arsip/hardware/lfm-x2-rev-a/`.
- **Rakitan + usulan rangka cetak (16/11)**: `mechanical/lfm-x2/` (`gen_rakitan_x2.py`, STL, viewer
  https://claude.ai/artifact/NV6wvHKBGvuGv3AQEQm5ZU). Rangka motor (klem gearbox + tiang 11 mm di telinga ±44; 23,5),
  dudukan baterai (tutup klem + strap), skid depan 4,5 mm; **belum disetujui user**. Generator mengekspor papan dari
  KiCad tiap jalan: jalankan ulang + publish ulang sesudah papan berubah. Temuan 16/11: J2/J3 driver versi JST XH siku
  menumpuk dengan motor N20 + PCB encoder.
- Terbuka: celah pad USB-C 0,2 mm < 0,254; header JST XH 8 siku belum dicari; jangkauan Wi-Fi (antena di tengah,
  belum diuji); driver J2/J3 siku vs motor (versi tegak B6B pad sama); lubang OLED, spacer 12,5 mm. Referensi di `docs/referensi/ichibot-ultimate-5-max/`.

### Mekanik
- **v16** (`mechanical/`, 22/10): model https://claude.ai/artifact/C6BMXLgUPLJN5Aubm8uyx3, ±116 × 165 × 62 mm.
  Bentuk rendah gaya Ichiduino: PCB sensor + PCB utama sejajar dekat lantai, semua komponen + baterai di atas.
  PCB sensor rev B dibaca langsung dari `.kicad_pcb` (`cadquery/ltm_v16.py`), PCB utama bentuk mobil F1, kabel JST
  XH 8 pin menyusuri tepi kiri hidung, skid nilon
  di baut H1/H2 (diganti **ball caster** di RAB 27/10; model belum diperbarui). v15 (XLINE) https://claude.ai/artifact/AKgsuWNwB9LYzNtRYeSRqo.
- **Rakitan PCB LFM** (`mechanical/rakitan-pcb/`, 24/10): kedua PCB asli diekspor `kicad-cli` (GLB) + mekanik v16,
  viewer dengan garis ukuran + alat ukur https://claude.ai/artifact/7JpKSCkUepxGQdxK5ZhVpv. Jalankan ulang
  `gen_rakitan.py` tiap PCB berubah. Footprint `pcb-utama` belum punya model 3D (skrip menambahkannya di salinan).
  STEP kedua PCB (sumbu = STEP v16, nol di lantai): `LFM_rakitan_pcb.step` dari `gen_rakitan_step.py`.
- Body 3D print = opsi B: PCB jadi sasis, 3D print untuk cover, bumper, dudukan motor & baterai, sayap belakang.
  Belum di RAB (tunggu info printer lab). Target dosen: desain mekanik selesai minggu ke-8.
- **Konsep v18** (`mechanical/konsep-v18/`, 14/11, model 3D + gambar urai
  https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm): baterai satu bidang dengan PCB. **Susunan A "ransel" dipilih
  user 14/11**: **pack Li-ion 14500 2S siap colok** (BLACK CELL 7,4 V, 50 × 30 × 15 mm, 46 g) rebah tepat di belakang
  motor, **diikat strap** velcro lewat celah skid plate. Puncak baterai 44 → 27 mm, 174 × 115 × 51 mm, ±230 g.
  Pengikat PCB: sensor 2 baut M3 + spacer ke hidung skid plate; PCB utama 4 baut M3 × 30 dari bawah skid plate (boss
  3 mm); **rangka interface 3D print** (4 kaki di baut M3 yang sama) memikul board interface rev B (4 baut M2, tepi
  belakang bertumpu di balok rangka); OLED socket + 4 spacer M2. **Koreksi tinggi**: plastik header pin 2,54 mm ikut
  dihitung → puncak ESP32 32,3 mm (dulu 29,8), board interface z 36,1 (dulu 33), header J6 → J1 pakai header susun
  1×6 atau header pin ±19 mm. Belum diputuskan: cas di luar robot (charger balance; modul charger + BMS keluar) atau
  tetap USB-C di robot, harga pack, label 5.000 mAh vs batas 4.000 mAh guidebook, ukuran lubang modul OLED (belum
  diukur). Model dirakit skrip dari mesh v16 (CadQuery tidak ada di laptop); belum ada STEP.
- **Konsep v19** (`mechanical/konsep-v19/`, 02/12, artifact v18 yang sama diperbarui): **holder 2× 18650** 76 × 42 × 20
  mm menggantikan pack 14500 (keputusan user). Holder dimundurkan sampai lepas dari ban; 2 baut M3 × 6 kepala benam +
  strap velcro. **04/12**: charger USB-C (muka luar, lubang ke atas) + BMS 2S (muka dalam) di **dinding belakang**
  yang dicetak menyatu dengan ekor sasis (pilihan user 03/12; ukuran modul masih perkiraan), ekor y −72,2.
  207,6 × 115 × 51,4 mm, ±318 g; beban tumpuan depan ±4,5% (hidung naik > ±1,6 m/s²) → pilihan user "keduanya":
  batas percepatan firmware (`ACCEL_MAX_MM_S2` 800, serial `acc`) + 2 kantong pemberat di hidung sasis (4 mur M8 →
  ±12%, ±339 g). Konstanta sasis/holder/dinding/kantong di `cetak-x1/gen_cetak_x1.py`, dibaca `gen_konsep.py`
  (jalankan konsep v19 dulu, lalu cetak X1). STL cetak X1 sudah ikut. **11/12: dinding untuk modul asli**:
  charger 40 × 20 **rebah, USB-C ke kanan** (pilihan user; ceruk terbuka ke sisi kanan ekor), BMS 2S 8A strip
  (41 × 8 × 3 dari listing) di muka dalam di atas lubang kabel; dinding selebar ekor sampai z 34, ekor y −71,2,
  206,6 × 115 × 51,4 mm, ±316 g (±337 g berpemberat), beban depan 5,1% (12,7%). Angka laporan (Tabel 2.8/2.9,
  III.C, Gambar 2.1–2.3) masih versi 04/12. **12/12: ban silikon beli Ø36 × 33 dipakai selebar penuh** (pilihan user; lebar diukur 33, listing 30,
  listing iSeerobot; opsi potong 2 × 15 ditolak): velg cetak baru selebar ban (dudukan polos, **Ø dalam ban 25 mm**
  diukur user, dudukan Ø25,6, konstanta `T_ID`), sisi dalam ban tetap ±39,5 →
  robot 145 mm lebar (velg 33). **13/12: ban dipotong user jadi lebar 19 mm → velg 19 mm,
  robot 117 mm lebar, jarak tengah ban 98** (`RobotConfig.h` 36 / 98; serongan tepi 0,4); poros naik 1 mm (`LIFT`), semua di atas
  poros ikut naik, sensor tetap ±3,1 mm (spacer 4,6; **user tetap pakai badan + spacer 3,6 lama, hanya cetak velg baru**:
  miring 0,7°, QRE ±2,6–2,8 mm). 206,6 × 117 × 52,4 mm, **±336 g (di bawah 350 g butir C), ±357 g berpemberat (di atas)**,
  beban depan 4,8% (12,0%).
- **Badan cetak X1** (`mechanical/cetak-x1/`, 22/11, permintaan user "siapkan file 3d ... untuk badannya"): STL siap
  cetak dari konsep v18 untuk **Bambu Lab A1** milik user (PLA/PETG/TPU): sasis (bawah rata, kantong THT/encoder buntu dari atas, 22/11; **25/11 kantong THT jadi satu kantong polos simetris**, permintaan user; **04/12 ekor untuk holder 18650 + dinding belakang charger/BMS + kantong pemberat hidung**, lihat Konsep v19) + dudukan motor, 2 tutup klem
  motor (M3 × 16), rangka interface, velg **5 jari-jari Y** (gaya velg forged, permintaan user; **12/12 untuk ban silikon
  Ø36 (13/12 lebar 19, ban dipotong), ban TPU Ø34 × 18 tidak dicetak lagi**; **24/11 cetakan pertama: lubang D as terlalu sesak → lubang Ø3,4 /
  sisi rata 1,2**; **13/12 Ø3,4 longgar sekali di velg ban silikon → Ø3,25 / sisi rata 1,1**; **14/12 Ø3,25 masih longgar (velg berputar
dan lepas) → Ø3,3 / sisi rata 1,0 + 3 rusuk penjepit** ujung r 1,40, blok uji jepit 0,05 / 0,10 / 0,15), skid
  sensor + 2 spacer, 2 potongan uji (dudukan motor,
  lubang D as). Lubang/kaki THT dibaca dari KiCad (`gen_cetak_x1.py`), 0 tabrakan, STL tertutup. **Tanpa KiCad (sesi cloud)**:
  `python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py` (pembaca `.kicad_pcb` pengganti pcbnew, hasil dicek sama 11/12). Viewer
  https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw. Beda dari v18: klem jadi alur terbuka + tutup berbaut, ekor
  sasis −47,5 (celah strap), **skid cetak di bawah H1/H2 PCB sensor sebagai tumpuan depan selama ball caster belum
  punya ukuran** (belum dikonfirmasi user). Ukuran motor/pack dari model/listing: cetak uji dulu.
- **17/12 (info user): sensor ngawur karena GND kabel 8 pin PCB sensor putus, sudah disambung, semua sensor terbaca**; kaki 14-15 mux juga sudah
  lepas. Kalau sensor ngawur lagi, ukur GND dulu (kaki 12 IC mux harus 0 V; gambar `hardware/sensor-garis/cek-*.png`).
- **18/12: encoder kiri cuma −1, 0, 1** = satu kanal tidak sampai ke ESP32; **user menemukan kabel encoder yang kurang bagus** (gambar ukur jalur
  PCB kalau kambuh: `hardware/pcb-utama/tanpa-pth/cek-encoder-kiri-*.png`). **Encoder kanan terbalik** (maju = minus, info user) →
  `ENC_R_INVERT = false`; setelan NVS `inv` di robot mengalahkan bawaan. Sesudah flash, kedua hitungan harus naik saat roda maju (belum dicek).
- **Lampu sensor garis** (`mechanical/lampu-sensor/`, 16/12, permintaan user; belum dirakit): 12 LED putih 3 mm + R 220 Ω
  dari J1 pin 1/3 PCB sensor rev D, dudukan cetak dilem di depan PCB (robot 218,6 mm, ±14 g). Alasannya: 15/12 malam semua
  sensor membaca garis dengan baik saat disinari senter. Panduan https://claude.ai/artifact/7Y9KnTvGNTexvYtJM7ifk1.
- Versi lama (v11–v14) di `arsip/` (lihat `arsip/README.md`).

### Anggaran & dokumen
- RAB terakhir **Rp937.390** (27/10/2026, harga hasil validasi marketplace dari spreadsheet kelompok
  `RAB PJBL P01.ods`): Electrical Rp862.390 + Mechanical Rp50.000 + Lain-lain (timah + flux) Rp25.000.
  **Batas anggaran Rp1.000.000** (naik dari Rp900.000 pada 26/10) → **sisa Rp62.610**. Mux tetap IC WKH Rp20.000
  (spreadsheet masih menulis modul kakarobot Rp35.000, perlu dikoreksi kelompok). QRE1113GR Rp15.000/pcs, 12 tanpa
  cadangan. Breadboard dipinjam lab; lintasan uji di luar RAB. Tautan toko di `docs/charter.md` bagian 8.
  **03/12 (info user): QRE ×12, CD74HC4067M, motor N20, OLED, TB6612, MP1584, 2× 18650, modul charger sudah
  ada (BMS kemungkinan sudah).** Resistor THT, kapasitor 100 nF, tombol 6×6, MSK-12D19, header dibeli offline 30/11.
  **11/12 (foto depan + belakang): BMS yang ada pasti 3S** (sablon belakang "12.6V 锂电池保护板 REV 2.0", pad
  0/4,2/8,4/12,6 V + ⊕/⊖ 充电/放电, 3 IC pelindung, 60 × 20 mm) walau dibeli sebagai 2S 20A → **diganti BMS 2S 8A** (pilihan user 11/12: papan
  strip, B−/B+ di satu ujung, BM/P−/P+ di ujung lain, 2 MOSFET SOP-8; kemungkinan tanpa balancing; ukuran belum).
  Charger = modul boost USB-C 40 × 20 mm (LED CR/OK, USB-C di ujung pendek), USB tanpa baterai BAT–GND ±9 V (user
  11/12) → bukan 3S, kemungkinan 2S; tegangan akhir cas belum dicek (ukur dengan beban 1 kΩ / per sel saat OK). Dinding belakang sudah disesuaikan 11/12 (lihat Konsep v19); ukur
  BMS 2S dan tebal charger saat datang. MP1584 sudah terpasang; **12/12 trimpot R6 rusak** (diputar lewat batas, berputar bebas; kode "2?4" = 200k). Dugaan dari hasil ukur: R_atas = 10k + R6, R_bawah 10k (min 1,6 V, 5,8 V = batas dari baterai) → rencana R6 diganti **resistor tetap 47k di pad 1–3** (±5,36 V), belum dicoba. **15/12 (user, logbook pekan 15):
  diganti modul MP1584 fixed output 5 V.**
- Charter: `docs/charter.md`; docx dibuat ulang dengan `docs/charter-docx/gen_charter.js` (`npm i docx`, lalu
  `node gen_charter.js ../Project_Charter_PJBL.docx`; isinya harus sama dengan `charter.md`). Node.js 24 LTS sudah
  terpasang di laptop (22/10); di shell lama tambahkan `C:Program Files
odejs` ke PATH.
- Perhitungan rancangan (`docs/perhitungan-motor.md`, diperbarui 27/10): kecepatan 0,89 m/s, torsi desain 10,2 N·mm
  (0,10 kg·cm) per roda, massa ±0,29 kg (desain 0,30), daya 3,1–4,1 W, baterai 3,3–6,5 jam, rangkaian. Rekomendasi:
  MP1584 5,35 V (kompensasi dioda D1), 100 nF di GPIO39, PWM kompensasi 6,0/V_bat, encoder via PCNT; cek listing motor.
- **Laporan akhir (05/12)**: `docs/laporan/gen_laporan.py` mengisi template kelompok (`template-laporan-pjbl.docx`,
  .docx milik anggota di Drive, tidak bisa diedit lewat konektor) → `Laporan-PjBL-P01-Kel5.docx`. Ubah isi di skrip,
  jalankan ulang; isian kuning `[[...]]` = data yang belum ada (jangan dikarang). **08/12: laporan sudah diisi
  langsung ke Google Doc kelompok** (salinan Google Docs dari .docx itu, ID `1jJWna7Vc0ub0q4MTs9M4CJD_HfcoXtCYEEGHKtOeSAA`)
  lewat `gdocs_laporan.py` (isi sama dengan `isi(T)`). Batch hanya berlaku untuk template asli; perubahan berikutnya
  dilakukan langsung di Google Doc (edit kecil lewat konektor), bukan dengan mengisi ulang. **11/12**: II.2 A diganti
  perhitungan lengkap gaya bab robot arm (fungsi `perhitungan(w)`, Tabel 2.3–2.14, Gambar 2.1–2.3 render v19), masuk
  Google Doc lewat `gdocs_perhitungan.py`; massa 0,34 kg, torsi 0,118 kgf·cm/roda, lama pakai 3,1–6,0 jam.
  **15/12: perhitungan dipendekkan (permintaan user, "terlalu detail"): tiga rumus + Tabel 2.3/2.4, jangan dipanjangkan
  lagi**; rincian di `docs/laporan/rincian-perhitungan.md`. **16/12 (permintaan user): ditambah
  hitungan daya dari datasheet** (Tabel 2.4, nomor tabel sesudahnya bergeser satu): 2,53–4,67 W, 3.000 mAh tahan 4,3–7,9 jam. Versi terbaru = Google Doc itu dan Claude Doc
  https://claude.ai/artifact/XeqLrKohAxSagsoDYoNi93 (isi sama); `gen_laporan.py` dan .docx masih versi lama, jangan dipakai
  untuk mengisi ulang.
- **Presentasi akhir 17/12** (`docs/presentasi-akhir/`, 16/12): generator PPT 26 slide + lampiran (`generator/build.js`), naskah
  bicara, 30 tanya jawab. Arahan dosen: **semua angka yang tampil di slide wajib ada penjelasan asalnya**; kendala sensor
  disampaikan sebagai "solusi sudah ditemukan, belum diterapkan". .pptx tidak masuk repo. **Versi Canva yang bisa diedit:**
  https://www.canva.com/design/DAHd57qvFCQ/edit (DAHd5-pMMCk = cadangan berupa gambar; sejak 17/12 Canva
  33 slide, slide 11 spesifikasi, 13 perhitungan PWM, dan 19 kendala jadwal + perencanaan hanya ada di Canva, nomor di naskah/audit mengikuti Canva). **Laporan Google Doc: jangan diubah dulu
  (info user 16/12 malam, anggota lain sedang menambah isinya); tanya user sebelum menyentuhnya lagi.**
- Belum ikut rancangan terkini: `docs/skematik-v1.md`, `docs/minsys-v1.md`, `docs/gen_rab_pemeliharaan.py`,
  generator `hardware/tools/`.

### Visual (artifact claude.ai)
- Wiring diagram per blok: https://claude.ai/artifact/Enb11oGXVb5YkwQmU6DhJY (`docs/wiring-diagram.html`, dibuat
  `docs/wiring-diagram-src/gen_wiring.py`; **12/12: panduan rakit sesuai PCB tercetak** (tanpa PTH, nilai resistor
  terpasang), 7 blok + cek multimeter + tabel pin ESP32; jalankan ulang + publish ulang tiap rangkaian berubah)
- Diagram blok (21/10; kendali 03/11: 2 jalur PWM, encoder kiri/kanan): https://claude.ai/artifact/VgPaH3FbRFSDaHB658YTcT (`docs/diagram-blok.png`,
  `docs/diagram-blok-kendali.png`, sumber `docs/diagram-blok-src/`)
- **Simulator web + Blockly** (library asli di WebAssembly, 14/12): https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY
  (`simulasi/simulator-web/simulator.html`, dibuat `bangun.py` dari `halaman.html` + `dunia.js` + `blok.js`; jangan
  edit `simulator.html` langsung)
- Pratinjau menu OLED (firmware asli di WebAssembly, 01/12): https://claude.ai/artifact/5214jvQaMXbjTbSZEzdqfG
  (`simulasi/oled-pratinjau/`; jalankan `bangun.py` lalu publish ulang tiap `Ui.cpp` berubah)
- Arsitektur sistem: https://claude.ai/artifact/9dNV7sB3TdaNBcSojbtzAa; flowchart 3 slide:
  https://claude.ai/artifact/EMfY1GGrPrx9etNHpKmhEi
- Model lama: v11 3rW7AaXeb6bug9ahwW6mWv, v12 MjwounZ25sDKUH1FWent3d, v13 MPiswHWgW5SBjHc9BhH8u4,
  v14 5zf7kFLtjenLFpFJ7Ukids, bentuk rendah PHUWVJWJy2sDEXEf3AtSyx (semua `https://claude.ai/artifact/<id>`)

## Riwayat keputusan (ringkas)
- 05/10: arahan dosen: line tracer ikuti garis + **path planning**, budget maks Rp900.000, reverse engineering
  produk contoh (Ichibot).
- 08/10: ESP32-S3 → ESP32 biasa. Dua jalur PCB: (1) **jalur utama PjBL** versi modul (ESP32 DevKit, modul TB6612,
  modul buck disolder ke PCB carrier); (2) **side project pribadi** PCB semi-terintegrasi (chip di PCB, dana sendiri;
  kalau bagus bisa jadi versi utama dengan persetujuan tertulis koordinator).
- 09/10: IMU MPU6050 dihapus (arahan dosen).
- 11/10: bentuk jangkar (v10/v11), layout PCB v1 dari generator.
- 13/10: PCB utama v2 (lebih sedikit komponen, silkscreen blok untuk edukasi); sensor 16 ITR20001 + mux + MCP23017.
- 15/10: 12 TCRT5000, LED IR selalu nyala; user menggambar skematik sendiri.
- 16–18/10: mekanik v13 gaya Ichiduino Pro, ESP32 di atas.
- 20/10: sensor LED merah + PT 1206 (v14), lalu diganti **12 QRE1113GR**, PCB sensor gaya XLINE (v15); MCP23017 dihapus.
- 21/10: mux jadi IC SOIC-24W; aturan cetak baru (0,3 mm).
- 22/10: PCB sensor user masuk repo (rev A), lalu **rev B jangkar** disetujui; MCP KiCad; kerja pindah ke laptop.
  File usang dipindah ke `arsip/`.
- 25/10: gambar arsitektur sistem: kotak **Database / Log Pengujian** dan jalur **Wi-Fi/HTTP** ESP32 ↔ platform
  Blockly dipertahankan (keputusan user); upload program juga bisa lewat USB-C.

- 26/10: **path planning = pre-defined map by index** (usulan Bu Fira lewat WhatsApp; pemetaan otonom dinilai terlalu
  lama), meniru blok path planning Ichiduino di mBlock (video ICHIBOT "02. Tutorial Path Planning ICHIDUINO PRO …",
  screenshot dari user). **Indeks = nomor langkah di rute, bukan nomor persimpangan.** Tiap indeks: pemicu (pola
  sensor dengan OR/XOR, atau langsung tanpa sensor) → aksi (FORWARD, TURN LEFT/RIGHT, atau kecepatan motor L/R)
  selama sekian ms → ikuti garis BLACK/WHITE dengan kecepatan tertentu selama sekian ms → indeks berikutnya; diakhiri
  ROBOT STOP. Konsep **gabungan** (keputusan user): rencana per indeks disusun lewat blok + untuk lintasan grid urutan
  indeks dibuat otomatis dari rute terpendek (BFS). Pengembangan dari kit: aksi diukur encoder (jarak/sudut), bukan
  waktu. Robot tidak menjelajah. Charter (tujuan 3 dan 5, lingkup, sasaran 5) dan deck pitching sudah ikut; hardware
  dan RAB tetap. Tambahan blok Mind+: `indeks () jika [pola sensor] lakukan [aksi] lalu ikuti garis [hitam/putih]
  kecepatan ()`, `buat rute terpendek dari () ke ()`.

- 26/10: **batas RAB menjadi Rp1.000.000** (sebelumnya Rp900.000; info user, charter Word user sudah direvisi). RAB
  Rp902.000 tetap, sisa Rp98.000. Charter, deck pitching, README, pedoman ringkas ikut diperbarui.
- 26/10: toko lokal hanya punya mux SSOP (tidak lolos aturan cetak); dapat **CD74HC4067M SOP-24 Rp20.000 di WKH
  Electronic**, beli 1 tanpa cadangan (keputusan user). PCB tidak berubah. RAB **Rp887.000**, sisa Rp113.000.
- 26/10: syarat pitching dari dosen: (1) charter + RAB, (2) desain rangkaian dan mekanik, (3) **simulasi seperti
  CoppeliaSim**. Dipilih **CoppeliaSim**, dijalankan user lewat Claude lokal (container cloud tidak bisa mengunduh
  CoppeliaSim). `simulasi/`: `lfm_control.py` (PID, persimpangan dari sensor lengan, path planning per indeks, belok
  encoder 60° lalu kunci sensor, rute terpendek) dipakai bersama uji 2D dan CoppeliaSim; arena grid 4 × 4 jarak 30 cm
  (perkiraan). Uji 2D lulus (rute slide 8,2 s, 9 mm dari T; 0,3–0,7 m/s 25/25). **CoppeliaSim Edu 4.10 di laptop
  (26/10 malam): rute slide LULUS 8,30 s / 12,6 mm dari T, BFS dengan halangan LULUS 5,69 s / 11,2 mm**, fisika roda
  asli (Bullet), video + screenshot di `simulasi/hasil/`.
- 27/10: **RAB Rp937.390** dari harga hasil validasi marketplace (spreadsheet kelompok `RAB PJBL P01.ods`).
  Keputusan user: mux tetap IC CD74HC4067M WKH Rp20.000 (bukan modul kakarobot di spreadsheet), ball caster
  menggantikan skid nilon, bracket motor dihapus (dudukan 3D print), timah + flux masuk RAB, resistor THT masuk
  paket komponen pendukung, dan **PCB utama ikut barang di link**: tombol tactile 12×12 mm dan konektor motor JST XH
  6 pin (footprint belum diganti). Charter + docx, deck (diubah langsung di XML .pptx), naskah, README ikut.
- 27/10 (pitching RAB, info user 03/11): masukan dosen **perhitungan ditambah** dan ditanya **kenapa kecepatan robot
  lambat sekali** (sasaran ≥ 0,5 m/s, simulasi 0,4 m/s). Usulan teman: roda lebih kecil atau motor N20 1000 RPM.
  Opsi kecepatan sedang dihitung (03/11), belum diputuskan.
- 29/10: user menghapus 11 catatan teks di skematik PCB utama (disengaja), revisi skematik "A"; listrik tidak berubah.
- 03/11: motor **tetap N20 500 RPM + encoder** (versi 1000 RPM di CNC Store tanpa encoder). Keputusan user untuk
  rombak desain: **tetap pakai modul** (bukan chip-down), PCB utama **seringkas mungkin** supaya hemat cetak,
  **sasis jadi skid plate 3D print** (PCB tidak lagi jadi sasis), **board interface terpisah** (hanya tombol 6×6 +
  socket OLED) ditumpuk di atas PCB utama, **di depan baterai**. Konsep v17 to-scale (`mechanical/konsep-v17/`,
  https://claude.ai/artifact/3zbiuQzc9YBamEs8NX5sxH): PCB utama 62 × 58 mm + interface 46 × 32 mm (−47% luas),
  OLED di tengah diapit tombol (2 kiri, 3 kanan; permintaan user), 5 tombol lewat resistor ladder di GPIO34, TB6612 disolder rendah di bawah ESP32, charger di skid plate, BMS di
  holder, ball caster di skid plate (y ±72). Komentar user di artifact: **skid plate trapesium** (depan 62 mm melebar
  lurus ke belakang sampai sisi luar ban 115 mm, coakan roda celah 4 mm), **ban lebih lebar ke luar** (konsep Ø34 × 18 mm → lebar robot 115 mm, jarak tengah ban 97 mm). Roda N20 Ø34
  di toko hanya 6,5–7 mm; pilihan: velg 3D print + ban TPU, atau Ø44 × 17,5 mm (CNC Store Bandung, maks 1,15 m/s),
  belum diputuskan. Menunggu konfirmasi user sebelum KiCad + model 3D diubah.
- 03/11 (jawaban user): ban **velg 3D print Ø34 × 18 mm** (bahan ban + printer TPU belum dicek), **5 tombol untuk menu
  OLED** (kiri ▲ ▼, kanan ◀ kembali / OK / ▶ lanjut), **TB6612 disolder di bawah ESP32 disetujui**. TB6612 cukup 1 modul
  (2 kanal); diagram blok kendali diperbaiki jadi **2 jalur PWM kiri/kanan** (masukan dosen 27/10). Sisi bawah ESP32
  DevKit (chip CH340 di bawah atau tidak) belum dicek.
- 14/11: user menolak baterai bertingkat dan opsi 2× 18650 rebah; memilih **pack Li-ion 2S diikat strap, susunan A
  (pack di belakang motor)**, lalu minta semua PCB "difiksasi" dan **tombol disimetriskan** → board interface rev B +
  rangka interface 3D print (lihat Konsep v18). RAB belum dihitung ulang (harga pack belum ada).
- 03/11 (komentar user): **PCB utama trapesium** dipilih: sisi sejajar skid plate, depan 62, belakang 87, panjang 58 mm
  (y robot 24–82), 42,9 cm², 4 lubang M3 di sayap (±38,5; 29) dan (±32,5; 56). J2/J3 = JST XH 6 pin (17,4 mm).
- 15/11: user memulai **LFM X2** (full SMD, minimalis, mirip Ichibot; user routing sendiri). Jawaban user: side
  project paralel, 1 PCB all-in-one, modul ESP32-WROOM-32E, driver **4× BTN7971B** (usul Claude MX1508 ditolak).
  Pilihan Claude yang belum dikonfirmasi user: saklar beban AO3401A, 6 tombol 3 + 3, antena ESP32 menonjol 5 mm,
  ekor PCB sebagai alas baterai, cas di luar robot (daftar di `hardware/lfm-x2/README.md`).
- 15/11 (lanjutan): user merombak X2 jadi **4 papan gaya Ichibot** (ESP32 + komponen di sisi bawah papan utama
  segitiga, antarmuka ditumpuk, driver terpisah, sensor bulan sabit), **12 sensor**, **OLED 0,96"**, **LiPo 2S** kecil,
  QRE1113 diganti **PT67-21B + LED IR 940 nm 3528** (photodioda 3528 tidak ketemu). Pilihan Claude yang belum
  dikonfirmasi: tinggi tumpukan 11 / 12,5 mm, FFC tipe B, OLED diputar 180°, lubang leher 7 mm (BOOT pindah ke sisi atas 17/11, permintaan user).
- 15/11: konektor LiPo X2 = **XT30** (keputusan user); J1 JST XH diganti XT30PW-M jantan siku.
- 16/11: user memindah file X2 sendiri (driver J2/J3 siku) dan menilai routing papan utama jelek → **ESP32 di tengah,
  antena depan**, Claude merouting ulang, kabel sensor **JST XH 8** (jawaban AskUserQuestion). Lalu: "WES PAKE QRE AJA
  ... ROUTING SEMUA PCB SEKARANG" → sensor X2 = **12× QRE1113GR**, keempat papan dirouting Claude.
- 28/11: user minta program dibuat sekarang (deadline ±2 minggu). Jawaban AskUserQuestion: target **firmware lengkap +
  blok Mind+**, barang X1 belum ada, **tulis M0–M5 sekaligus** (tes menyusul), **Mind+ V2**. Firmware M0–M5 + path
  planning per indeks (port `Controller` simulasi) + menu OLED (port simulasi Wokwi) + extension Mind+ (M6) + contoh
  dan panduan blok (M7) ditulis Claude; semua lolos build, belum dites di robot.
- 13/12: Wi-Fi + OTA dari program teman masuk firmware, lalu (permintaan user) **kontrol lewat laptop**: hotspot
  robot "LFM-X1" (sandi lfmx1234) **nyala bawaan**, halaman http://192.168.4.1 (`WebUi.cpp` + `WebPage.h`), OLED +
  board interface tidak dipakai. Wajib `wifi off` sebelum lomba (robot otonom); belum dites di hardware.
- 14/12: **simulator web + Blockly** (referensi video IDLINEBOT, ringkasan di `docs/referensi/simulator-web/`):
  arsitektur disetujui = **firmware asli dikompilasi ke WebAssembly** (bukan tulis ulang JS), program blok = daftar
  langkah untuk interpreter C++ yang sama di robot dan simulator. Rencana + tahapan di `docs/rencana-simulator-web.md`.
  Sempat ditunda, lalu (user, hari yang sama) **Tahap 1 selesai**: `simulasi/simulator-web/` (README),
  https://claude.ai/artifact/ByWTfeFgAx591Pyo72D8sY; robot menerima program lewat perintah `prog` / panel "Program
  blok". **Checklist data + uji** (27 data, 34 uji, robot vs simulator di lintasan uji lakban):
  https://claude.ai/artifact/Buf3U2BRVZcPco8Ak12ip6 (salinan `docs/checklist-uji-data.md`). Belum diputuskan: cara
  mulai program tanpa laptop (usulan tombol BOOT GPIO0), batas lulus sim vs robot (usulan 15% / 30 mm).

## Aturan teknis firmware
- **Program untuk ambil data (19/12 malam, user: "ayo ambil data pake kode baru") = program LFM-X1 baru dari user**, bukan `firmware/`: `kirim/LFM-X1-siap-data.zip` (lokal, tidak di repo),
  panduan `docs/data-uji/panduan-uji-program-baru.md`. Nama perintah dan skalanya beda: 1.000 posisi = 44 mm, NVS `lfmx1`, tanpa OLED. Belum dites di robot.
- **Flash ESP32 robot ini wajib 40 MHz (20/12)**: bawaan Arduino IDE 80 MHz membuat bacaan flash salah satu bit, lalu crash `IllegalInstruction` saat Wi-Fi
  menyala (beep terus, hotspot tidak muncul). PlatformIO `esp32dev` sudah 40 MHz. Arduino IDE: Tools > Flash Frequency > 40MHz. Upload: tahan tombol BOOT.
  Sesudah diganti 40 MHz: 0 crash dari 15 kali nyala (tadinya 10 dari 15 crash).
- **Program di paket upload robot (21/12) = versi Kamis + `firmware/tambalan/kamis-geser-lantai-kotak-hitam.patch`**: kalibrasi dikunci (dikembalikan tiap robot menyala; **putih S1–S7 dinaikkan 21/12**, `docs/data-uji/kalibrasi-putih-21-12.md`),
  geseran cahaya / tinggi hidung dibuang sendiri (`updateFloorShift()`, 20/12, user: "sensornya udah aman"), **kotak hitam** (`src/Kotak.cpp`, LittleFS: riwayat konsol +
  sebab tiap menyala ulang + baterai tiap 60 s + rekaman 40 s tiap jalan; serial `kotak`, ambil dengan `firmware/tools/ambil_kotak.ps1`), pemutus baterai 6,4 V
  (port dari 19/12), **bug `millis() | 1` dibetulkan, garis hilang 350 ms, `ENC_R_INVERT = false`** (21/12), **perintah `rekam` = rekam simpang** (21/12 siang, `docs/data-uji/panduan-rekam-simpang.md`; tujuan user: robot membedakan perempatan + vs pertigaan / cabang Y di ujung kanan arena latihan (dikonfirmasi user), pemicu baru belum dibuat, tunggu rekaman). Belum dites di robot; kalau terbukti,
  baru dimasukkan ke `firmware/`.
- **SEMENTARA (19/12 malam, permintaan user "balikin aja dulu kodenya ke versi kamis"): folder `firmware/` = versi Kamis 17/12 (`a4b1e71`).** Versi terbaru
  ada di `617ab2d`; pasang lagi **hanya kalau user minta**: `git restore --source 617ab2d --staged --worktree -- firmware`. Selama versi Kamis dipakai,
  yang bertanda 18/12 dan 19/12 di bawah (uji encoder, `saring`, `zona`, `hilang`, `bat <volt>`, `sesuai`, siaran `/e`, pemutus baterai, `ENC_R_INVERT = false`) **tidak ada di
  robot**, dan `simulasi/` (masih untuk versi baru, `uji-sasaran/bangun.py` tidak bisa dibangun) jangan dibangun ulang.
- **Kompatibel dengan Arduino-ESP32 core 2.x DAN 3.x.** API LEDC berubah di 3.0 (`ledcSetup/ledcAttachPin` →
  `ledcAttach`). Bungkus pakai `#if ESP_ARDUINO_VERSION_MAJOR >= 3`, karena Mind+ bisa jadi pakai core yang lebih lama.
- PWM motor 20 kHz, resolusi 8-bit.
- ADC cuma boleh pakai ADC1, atenuasi 11 dB. Sensor dibaca lewat mux (satu pin SIG).
- LED IR selalu nyala: tidak ada pembacaan ON/OFF; andalkan kalibrasi min/max.
- Posisi pakai weighted average dari nilai ternormalisasi 0–1000. Kalau garis hilang, return nilai ujung sesuai sisi
  terakhir. Rentang posisi **−1000..+1000 (+ = garis di kanan robot)** dari rata-rata berbobot koordinat x busur
  rev B (`SENSOR_X_CMM` di `RobotConfig.h`); dipilih Claude 28/11, belum dikonfirmasi user.
- **Saringan noise (16/12, disetujui user)**: `sampleSensors()` memakai nilai tengah 3 bacaan terakhir tiap sensor (juga saat
  kalibrasi; `readRaw()` dan stream `raw` tetap asli), cabang kiri/kanan harus terlihat `BRANCH_CONFIRM` 3 bacaan
  berturut-turut. Jangan pakai `pattern_` langsung untuk mendeteksi simpang: pakai `branchL_` / `branchR_`.
- **Penyesuaian sensor otomatis saat mulai (19/12, disetujui user; user capek kalibrasi terus, jangan menyuruh kalibrasi ulang tanpa alasan)**:
  `adaptStart()` (0,15 s, robot diam di garis) membaca ulang putih dan hitam, dipakai `startFollow()`, `startRoute()`, `LfProgram::run()`.
  `readSensors()` memakai `useMin_`/`useMax_`; `calMin_`/`calMax_` tetap kalibrasi tersimpan. Meragukan = kalibrasi tersimpan dipakai. Serial
  `sesuai on|off` (NVS `sesuai`). Uji: `simulasi/uji-sasaran/uji_sesuai.mjs`. Belum dites di robot. Flash core 4 sudah 95,0%.
- **Penghalus PID (19/12, disetujui user)**: suku D disaring orde satu `D_FILTER_MS` 10 ms + zona mati `DEAD_ZONE` ±15 posisi
  (`setSmoothing()`, serial `saring` / `zona`, web Atur PID, NVS `lfm_app`, 0 = mati). Di simulator sentakan motor turun ±15–20×, hampir
  seluruhnya dari saringan D. Belum dites di robot; uji banding di `docs/panduan-kalibrasi.md` bag. 5.
- **Berhenti saat garis hilang + pemutus baterai (19/12, disetujui user)**: garis hilang `LOST_STOP_MS` 350 ms (`setLostStopMs()`, serial
  `hilang`) untuk ikut garis, rute, dan blok; `batteryCut()` mematikan motor di bawah 6,4 V selama 0,5 s sampai di atas 7,0 V (`bat <volt>`
  mengoreksi bacaan, NVS `vtrim`). Simulator: diam 409–427 ms sesudah garis habis (`simulasi/uji-sasaran/uji_berhenti.mjs`). Belum dites di robot.
  **Sasaran 7 di charter + laporan + PPT Canva dilonggarkan jadi ≤ 1 s (21/12, permintaan user; dulu ≤ 500 ms)**; paket upload tetap 350 ms.
  **Jangan pakai `millis() | 1`** sebagai catatan waktu mulai (meluap di milidetik genap, robot berhenti seketika); pakai `lfStampMs()`.
- `follow()` jalan di rate tetap (mis. 1 kHz, cek pakai `micros()`). Kalau dipanggil lebih cepat, langsung return.
  Nggak boleh ada `delay()`.
- **Rem di cabang (17/12, permintaan user)**: `setCornerSlow()` / serial + web `rem <pwm>|off` (NVS `rem`, default 70). Rute mengerem,
  pelan (80% kecepatan jalan), berhenti, baru berputar (`PH_SETTLE`); `followCorner()` dipakai "Ikuti garis saja" dan `followMs()`.
  `rem off` = perilaku lama persis. Belum dites di robot.
- Nggak pakai `String` dan alokasi dinamis di loop.
- Semua dokumentasi dan komentar dalam Bahasa Indonesia, nama kode tetap bahasa Inggris.
- `platformio.ini` (28/11): env `x1` (default, espressif32@^6.9.0 = Arduino core 2.0.17) dan `x1_terbaru`
  (pioarduino stable, core 4.0.0; jalankan dari **PowerShell**, Git Bash ditolak; build pertama kadang gagal
  "TypeError ... NoneType", ulangi). **Sesudah `x1_terbaru` selalu tutup dengan `pio run -e x1`**: keduanya berbagi folder
  paket `framework-arduinoespressif32`, jadi IntelliSense VS Code user rusak (FreeRTOS.h tidak ketemu, 16/12).
  Lebih aman: build `x1_terbaru` dengan `$env:PLATFORMIO_PACKAGES_DIR="$env:USERPROFILE\.platformio\packages-core4"`
  (folder paket terpisah, tidak menyentuh milik user). Keduanya wajib lolos tanpa warning. `build_src_flags` tidak mencakup library:
  cek warning library dengan `PLATFORMIO_BUILD_FLAGS="-Wall -Wextra"` sesudah menghapus `.pio/build/x1/lib*`.

- **Ukuran robot bisa disetel tanpa build ulang (18/12)**: `firmware/src/Diag.cpp` (perintah `enc pin`, `ukur roda`, `cek sensor`, `cpr`, `roda`,
  `jarakban`, `trim`, `balik`, `motor`, `ambang`, `derau`; NVS `lfm_app`), langkah di `docs/panduan-kalibrasi.md`. Di library pakai
  `threshold_`, `noiseFloor_`, `mmPerCount_`, `trackMm_`, bukan konstanta `Config::` (itu hanya nilai bawaan). Belum dites di robot. Flash core 4
  sudah 94%: tambahan berikutnya harus kecil.

### API library
Sumber kebenaran: `firmware/lib/LineFollower/src/LineFollower.h` (sensor, kalibrasi NVS, posisi, cabang/persimpangan,
motor + kompensasi tegangan, encoder PCNT, `follow()`, rute per indeks `routeBegin/routeUpdate` untuk menu dan
`runIndex()` menunggu untuk blok, `forwardMm/turnDegrees/turnToLine`, `planGridRoute/runShortestRoute`, buzzer,
tombol, baterai). Konstanta di `RobotConfig.h`; yang bertanda (UKUR) wajib diukur di robot. Batas percepatan
(`setAccelLimit`, serial `acc`, 04/12) hanya di `follow()`, maju lurus rute, dan `forwardMm()` lewat `driveBase()`;
`motor()` langsung (dipakai blok Mind+ motor + `delay`) sengaja tidak dibatasi. Program bawaan
(`firmware/src/`): **halaman kontrol web** (`WebUi.cpp` server HTTP kecil tanpa String + `WebPage.h` HTML; 13/12; **14/12 berbentuk menu
seperti OLED**, satu halaman per menu, tabel kalibrasi per sensor; kalibrasi per sensor: sensor gagal dimatikan, robot jalan kalau S6/S7 baik dan maks 2 gagal;
urutan sensor bisa dibalik `sensor balik`, NVS `srev`; **15/12 kalibrasi putih** `cal putih [ms] [hitam]`: robot diam di
putih, hitam dianggap `WHITE_CAL_BLACK_RAW` 3200, sensor loncat-loncat / terlalu gelap dimatikan; **16/12 kalibrasi dibagi dua** `cal 1-6`, `cal 7-12`, `cal putih 1-6`
(`calibrationStart(mask)`, sensor di luar mask tetap); keduanya belum dites di robot),
Wi-Fi hotspot "LFM-X1" + router opsional + upload OTA (`WifiOta.cpp`, dari program teman; **nyala bawaan**, env
`x1_ota` ke 192.168.4.1), perintah serial / konsol web (`Console.cpp`; keluaran lewat `Out` di `LogOut.h` = Serial +
buffer log web), rute contoh (`Routes.cpp`), menu OLED (`Ui.cpp`, hanya kalau OLED terdeteksi). Tes di
`docs/firmware-uji.md` bag. 8; pratinjau halaman tanpa robot `firmware/tools/web_pratinjau.py`. Library:
`setButtonsEnabled()`, `setAbortCheck()` (STOP web membatalkan fungsi yang menunggu), `followMs/motorMs/waitMs`,
`pollAbort()`. **18/12: siaran sensor `/e`** (SSE, 30 ms diam / 50 ms jalan, kirim `MSG_DONTWAIT`; bar web + rekaman CSV; di core 4 jangan `stop()` klien
yang soketnya sudah diserahkan ke siaran). **`LfProgram`** (`LfProgram.h`, 14/12) = interpreter teks program blok, sama di robot
(`firmware/src/Program.cpp`, perintah `prog`, NVS `lfm_prog`) dan simulator web; tiap library / `RobotConfig.h` berubah
jalankan `simulasi/simulator-web/bangun.py` lalu publish ulang artifact simulator. Tidak ada
`led()` (WS2812 tidak di rancangan).

### Milestone (kerjakan berurutan, 1 milestone = 1 commit)
**28/11: M0–M7 sudah ditulis dan lolos build** (keputusan user: tulis semuanya sekarang karena barang X1 belum ada,
deadline ±2 minggu), **belum ada yang dites di hardware**. Urutan tes + konstanta yang harus diukur:
`docs/firmware-uji.md`. Centang diisi sesudah lulus tes Merv; perbaikan dari hasil tes.
- [ ] M0: setup PlatformIO, serial jalan, blink (WS2812 belum ada di rancangan; pakai OLED/buzzer)
- [ ] M1: driver motor + perintah serial `m <kiri> <kanan>`
- [ ] M2: baca sensor mentah lewat mux, stream ke serial
- [ ] M3: kalibrasi + posisi + simpan/muat NVS
- [ ] M4: PID `follow()` + tuning lewat serial (`kp`, `kd`, `spd`)
- [ ] M5: junction, tombol, buzzer, baterai + low-battery warning
- [ ] M6: extension Mind+ (lihat catatan di bawah)
- [ ] M7: contoh program + `docs/` panduan pemakaian blok

### Catatan extension Mind+
- **Mind+ V2** (jawaban user 28/11). Format diambil dari builder resmi https://gitee.com/mind-plus/mindplus-ext2-builder
  (`examples/example-upload-module`) + dokumentasi https://mindplus.dfrobot.com.cn/mp2/Extensions/: `index.js`
  (`getInfo()`: blocks + menus, `'---'` = pemisah), `func.js` (method per opcode; `generator.addInclude/addObject/
  addSetup(id, code, prioritas 0–9, 9 paling awal)`; blok perintah return string, reporter return `[kode, ORDER]`),
  `public/config.json` (`mode: upload`, papan `dev-DFRobot-Esp32`), library non-resmi di `public/libraries/`.
  Dokumentasi **tidak** menyebut versi core ESP32 Mind+ dan bentuk `parameter.X.code` (dianggap nilai apa adanya,
  dari contoh resmi). Mode pengembang Mind+ mematikan simpan proyek. Muat: Mind+ ≥ 2.0.7, mode pengembang,
  "muat ekstensi uji", pilih `config.json`.
- Extension di `mindplus-ext/lfm-x1/` (29 blok, teks Indonesia, daftar di `docs/panduan-blok.md`), build
  `node mindplus-ext/build.js <folder builder>` (menyalin library dari `firmware/lib`). Menjalankan builder di laptop
  ditolak pengaman Claude Code (28/11) → user menjalankan sendiri. Contoh `.ino` dibuat `mindplus-ext/uji/gen_contoh.mjs`
  dari `func.js` dan dicek kompilasi dengan `pio ci`.

## Struktur repo
```
Line-Follower-Racer/
├── CLAUDE.md
├── firmware/        proyek PlatformIO (lib/LineFollower/src/{LineFollower.h,.cpp, Pins.h}, src/main.cpp);
│                    belajar-wifi/ = 3 sketch Arduino IDE untuk belajar Wi-Fi (bukan program robot; firmware robot
│                    punya Wi-Fi + halaman kontrol sendiri sejak 13/12, src/WifiOta.cpp + src/WebUi.cpp)
├── mindplus-ext/    extension Mind+ V2 (lfm-x1/, contoh/, build.js; lihat README di sana)
├── hardware/        KiCad: sensor-garis/ (PCB sensor), pcb-utama/ (PCB utama baru), board-interface/, lfm-x2/ (side
│                    project all-in-one), ltm-main/ (v2 lama), tools/
├── mechanical/      model 3D v16 (CadQuery, STEP, DXF, STL, render)
├── simulasi/        logika kendali + uji 2D + CoppeliaSim (lihat simulasi/README.md); wokwi-firmware/ = firmware
│                    asli di wokwi.com + custom chip tiruan robot (jalankan siapkan.py tiap firmware berubah)
│                    simulator-web/ = simulator + Blockly di browser (library asli WebAssembly, bangun.py)
├── docs/            charter, skematik, wiring diagram, logbook, referensi
└── arsip/           file yang sudah digantikan (lihat arsip/README.md)
```

## KiCad & MCP
- MCP KiCad `hardware/tools/kicad-mcp/` (IPC API KiCad 9/10 lewat kicad-python, KiCad 8 tidak didukung). Panduan:
  `kicad-mcp/README.md` dan `docs/handover-claude-lokal.md` bagian 4. KiCad 9 belum punya FlipItems & GetItemsById.
- Jangan `save_board` tanpa diminta. Sesudah mengubah tata letak: render (tampak bawah untuk sensor) + DRC.
- Net dari label lokal KiCad berawalan `/` (pola net class `/VBAT`, bukan `VBAT`); net simbol daya tidak.
- `.kicad_dru`: pakai `intersectsCourtyard` (`memberOfFootprint` tidak jalan di KiCad 7).
- FreeRouting mentok: cari leher botol (celah antar baris kaki) daripada menambah passes.

## Workflow dengan Claude Code
- **Handover pindah alat (21/12, permintaan user): `docs/handover-antigravity.md` = dokumen hidup.** Perbarui bagian "Status terakhir"
  + jam "Terakhir diperbarui" tiap selesai satu pekerjaan (bersama log kerja), supaya user bisa pindah ke Antigravity kapan saja saat limit habis.
- **PCB sensor THT baru (14/12 malam, permintaan user): `docs/handover-pcb-sensor-tht.md`** (batasan + keputusan terbuka; user minta LED menghadap ke bawah, diputuskan LED + fototransistor terpisah, cetak Shelter PCB Surabaya tanpa PTH + via minimal).
- **Handover terbaru: `docs/handover.md` (14/12)**: keadaan robot, link artifact, langkah berikutnya, cara kerja
  laptop/cloud, jebakan. Setup laptop + MCP KiCad tetap di `docs/handover-claude-lokal.md` (22/10).
- Tiap selesai milestone: `pio run` harus sukses tanpa warning baru.
- Flash dan tes di hardware dilakukan Merv. Tunggu hasil tesnya sebelum lanjut ke milestone berikutnya.
- Kalau ada keputusan desain yang belum jelas, tanya dulu, jangan diasumsikan. **Konfirmasi keputusan besar**
  (pernah salah mengira pertanyaan user sebagai keputusan).
- Visual: buka `docs/referensi/`, cocokkan siluet, render dan bandingkan berdampingan dengan foto referensi sebelum
  dikirim. User berkali-kali kecewa karena gambar tidak mirip referensi.
- Commit per pekerjaan selesai, pesan commit Bahasa Indonesia, push ke `main`.
- **Tiap selesai mengerjakan sesuatu: tambahkan entri di `docs/log-kerja.md` (log per hari), commit, push** (permintaan
  user 22/10).

## Pedoman PjBL
- Ringkasan pedoman resmi (gerbang G1–G5, 7 butir tugas, kriteria penerimaan, penilaian):
  `docs/pedoman-ringkas.md`. Cek ini sebelum menyusun dokumen apa pun untuk gerbang.
- Kelompok ini jalur P, tapi kit yang dibeli hanya contoh/pembanding: seluruh robot dibuat
  dari nol. Di dokumen, kit acuan diposisikan sebagai pembanding.
- PjBL berjalan per **gate**: tiap gate wajib diasistensikan ke dosen pembimbing sebelum
  lanjut ke tahap berikutnya (G1 = lembar telaah & uji defisit, sudah ditandatangani 02/10/2026).

## Logbook mingguan (PjBL)
- PERHATIAN: pedoman (Lampiran C) mewajibkan logbook PERSEORANGAN dengan menit praktik
  (dari 1020 menit) dan 5 pertanyaan. Template departemen di `docs/logbook/README.md` berbeda;
  konfirmasi ke pembimbing mana yang dipakai (mungkin keduanya).
- Tiap minggu kelompok wajib mengumpulkan logbook/laporan mingguan.
- Format WAJIB mengikuti template resmi: lihat `docs/logbook/README.md`
  (1. Project Identity, 2. Weekly Report Description, 3. Obstacle(s), 4. Documentation).
- Kalau diminta bikin logbook: tanya minggu ke- dan tanggalnya, kegiatan yang benar-benar
  dilakukan, kendala yang belum selesai, dan foto/dokumentasi yang ada. Jangan mengarang kegiatan.
- Simpan drafnya di `docs/logbook/minggu-XX.md`.
- Ada juga logbook utama (tabel harian: Tanggal | Rincian Kegiatan | Dokumentasi) di
  `docs/logbook/logbook-utama.md`. Laporan mingguan dirangkum dari entri di sana;
  tambahkan entri baru ke tabel itu tiap ada kegiatan.
