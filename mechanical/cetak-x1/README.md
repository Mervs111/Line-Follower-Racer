# Badan cetak 3D LFM X1 (22/11/2026, revisi 04/12 untuk konsep v19, 11/12 dinding belakang)

Versi siap cetak dari konsep v18 (`mechanical/konsep-v18/`, susunan A "ransel" pilihan user 14/11) untuk **Bambu Lab
A1** (printer user, nozzle 0,4; PLA, PETG, TPU sudah punya profil di Bambu Studio). Permintaan user: sasis + dudukan
motor/baterai, rangka interface, velg Ø34 × 18. **04/12: sasis mengikuti konsep v19** (holder 2 × 18650, dinding
belakang untuk BMS + charger USB-C, kantong pemberat hidung; lihat "Revisi 04/12"). **11/12: dinding belakang untuk
modul asli** (charger 40 × 20 rebah, USB-C ke kanan; BMS 2S 8A strip; lihat "Revisi 11/12"). **12/12: roda = ban silikon
beli jadi Ø36** dengan velg cetak baru; ban TPU tidak dicetak lagi (lihat "Revisi 12/12"). **13/12: ban dipotong user jadi lebar
19 mm, velg ikut 19 mm; lubang as Ø3,25** (lihat "Revisi 13/12"). **14/12: lubang as
Ø3,3 + 3 rusuk penjepit** (lihat "Revisi 14/12").

- Viewer 3D (Rakitan / Sorot cetak / Alas cetak A1) + petunjuk: https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw
- Sumber: `py mechanical/konsep-v19/gen_konsep.py` lalu `py mechanical/cetak-x1/gen_cetak_x1.py` (±15 detik). Butuh
  KiCad 10 (python KiCad membaca ketiga PCB X1), numpy, shapely ≥ 2.1, trimesh. Ukuran holder, strap, dinding, BMS,
  charger, dan kantong pemberat ada di `gen_cetak_x1.py` dan dibaca juga oleh generator konsep v19 (satu sumber).
  Jalankan ulang sesudah PCB berubah, lalu publish ulang `index.html` bersama `cetak-x1-model.json`.
- **Tanpa KiCad** (Linux, sesi cloud): `python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py` (sesudah gen_konsep.py).
  Pembaca `.kicad_pcb` sendiri menggantikan pcbnew; dicek 11/12: hasilnya sama dengan STL buatan KiCad asli (volume dan
  luas sama, beda hanya letak beberapa titik di tepi kepala benam H1/H2).

| File | Isi |
|---|---|
| `gen_cetak_x1.py` | generator: baca KiCad, bangun bagian cetak, STL, cek tabrakan/baut/massa, data viewer |
| `kicad_tanpa_pcbnew.py` | menjalankan `gen_cetak_x1.py` tanpa KiCad (pembaca `.kicad_pcb` pengganti pcbnew) |
| `stl/*.stl` | bagian cetak di posisi cetak (alas z = 0, mm), tertutup rapat (dicek trimesh), tanpa support |
| `index.html` + `cetak-x1-model.json` | viewer (sumber artifact); JSON = mesh konsep v19 + bagian cetak, base64 |

## Bagian cetak

| File | Jml | Ukuran cetak (mm) | Padat | Isi |
|---|---|---|---|---|
| `x1_sasis` | 1 | 114,3 × 172,2 × 24,0 | 43,1 g | skid plate 2 mm (z 10–12), **bawah rata** (permintaan user 22/11) + bibir tepi 2,5 mm; alur kedua motor (rel 12,4 mm, ganjal gearbox di sudut bawah alur x 24,5–28,4); 4 boss baut tutup klem + kantong mur dari bawah; 4 boss PCB utama 3 mm + kepala benam; lubang H1/H2 PCB sensor; **satu kantong polos simetris** dari atas di bawah PCB utama untuk kaki THT (lantai 1,0 mm, 25/11) dan kantong piringan encoder (lantai 0,6 mm). **04/12:** ekor untuk holder 2 × 18650 (bibir sudut 4 mm, 2 lubang M3 kepala benam, 2 celah strap 17,5 × 2,2), dinding belakang 2,8 mm selebar ekor sampai z 34 (**11/12:** ceruk charger rebah 40,4 × 20,6 × 0,8 terbuka ke sisi kanan, lubang kabel 4,5 × 4 di kiri ceruk), 2 kantong pemberat terbuka di hidung (dalam 14,5 × 16,1 × 13,5). Di muka bawah hanya ada lubang baut, kantong mur/kepala benam, dan celah strap |
| `x1_tutup_klem_kanan`, `_kiri` | 1+1 | 21,2 × 32,1 × 3,0 | 1,9 g | pelat di atas motor (z 22–25), baut M3 × 16 di (±26; 12,6) dan (±33; −12). Boss 0,4 mm di bawah tutup: tutup melentur dan menekan motor |
| `x1_rangka_interface` | 1 | 83,5 × 53,5 × 19,5 | 5,4 g | rangka konsep v18 (pelat 2,5 mm + 4 kaki Ø6,5 di baut PCB utama), lubang pilot M2 Ø1,7. Boss depan (y 62) dipapas sampai y 60,4 supaya tidak di atas tepi PCB ESP32 DevKit. Dicetak terbalik |
| `x1_velg` | 2 | 25,6 × 25,6 × 19,0 | 5,0 g | **untuk ban silikon Ø36 dipotong lebar 19 (13/12)**: dudukan ban polos Ø25,6 sepanjang 19 mm (= lebar ban sesudah dipotong, tanpa flens; tepi diserong 0,4 mm), dinding rim 1,6. **5 jari-jari Y** gaya velg forged di muka luar (permintaan user 22/11; ukurannya diskalakan ke rim yang lebih kecil): lengan bercabang di r 5,7, sudut cekung dibulatkan 0,45 mm, punggung menebal ke hub (3 → 6,5 mm), jendela tembus; 5 lubang baut hias + cekungan tutup tengah. Hub Ø9,2 sepanjang velg, **lubang D Ø3,3, sisi rata 1,0 dari pusat + 3 rusuk penjepit ujung r 1,40 (14/12; Ø3,4 / 1,2 dan Ø3,25 / 1,1 longgar)** sedalam 8 mm di muka dalam, mulut diserong 0,8 mm: ditekan sampai mentok → celah velg–gearbox 2 mm. Dicetak muka luar di alas. Dudukan = Ø dalam ban 25 mm (diukur user 12/12) + 0,6 |
| `x1_skid_sensor` | 1 | 17,0 × 9,0 × 4,8 | 0,5 g | tumpuan depan di bawah H1/H2 PCB sensor, dasar tudung bola R 20, 2 kantong mur M3. Dicetak terbalik |
| `x1_spacer_sensor` | 2 | 6,4 × 6,4 × 4,6 | 0,1 g | antara PCB sensor (z 6,4) dan sasis (z 11; 12/12 dari 3,6 mm karena sasis naik 1 mm) |
| `x1_uji_dudukan_motor` | 1 | 27,0 × 35,0 × 11,6 | 4,3 g | potongan sasis di sekitar motor kanan (alur, ganjal, 2 boss), dipakai dengan tutup klem kanan |
| `x1_uji_lubang_as` | 1 | 30,0 × 10,0 × 10,0 | 3,5 g | 3 lubang D Ø3,3 / sisi rata 1,0 dengan rusuk penjepit ujung r 1,45 / 1,40 / 1,35 (jepit 0,05 / 0,10 / 0,15; 1 / 2 / 3 takik; 14/12); velg memakai lubang 2 |

Total badan tanpa uji 63 g padat (+ 2 ban silikon ±10,9 g/buah sesudah dipotong, perkiraan). Setelan: PETG atau PLA, lapisan 0,2 mm,
4 dinding, infill 40 % gyroid (velg 60 %). Semua STL sudah menghadap alas yang benar.

Baut: 4 × M3 × 30 kepala benam + mur (PCB utama + rangka, dari bawah sasis, butuh 28,5 mm), 4 × M3 × 16 + mur (tutup
klem, butuh 14,8), 2 × M3 × 10 + mur (PCB sensor, kepala di atas hidung sasis, mur di skid; sejak 12/12 butuh 10,6 untuk
masuk mur penuh, M3 × 10 masuk 1,8 dari 2,6 mm dan cukup; penuh = M3 × 12 + ring 1 mm), 2 × M3 × 6
kepala benam + mur (holder, butuh 5,9; M3 × 8 masih muat, ujungnya 0,3 mm di bawah sel), 4 × sekrup M2 × 6 (board
interface), strap velcro 16 mm ±15 cm, selotip busa 2 sisi (BMS, charger). Opsional: 4 mur M8 + lem tembak
(pemberat).

## Revisi 04/12: holder 2 × 18650, charger + BMS, kantong pemberat

- **Holder 2 × 18650** (konsep v19, keputusan user 02/12) menggantikan pack 14500: x ±38, y −62…−20 (tepi depan 3 mm
  dari lingkaran ban), bibir di 4 sudut + sisi belakang coakan roda (celah 0,5), rim tepi dibuang di daerah holder
  (sudut coakan roda (38; −20,5) menabrak sudut holder). Lantai holder dibor lewat 2 lubang sasis (±22; −41).
- **Dinding belakang** (pilihan user 03/12 lewat AskUserQuestion): BMS 2S di muka dalam (punggung ke selotip, di
  belakang strap, celah strap 1,0), charger USB-C 2S di ceruk muka luar dengan lubang USB-C ke atas (puncak dinding 1 mm
  di bawah ujung charger supaya steker masuk). Dinding selebar ekor (±40,8) sampai z 30 lalu menyempit bertangga ke
  ±13,5 di z 43,5. Lubang kabel 6 × 4 di kiri bawah (x −33…−27). **Ukuran modul masih perkiraan**: BMS 45 × 16 × 4,
  charger 20 × 32 × 5,2 (konstanta `BMS`, `CHG`). Ekor sasis y −72,2, robot 207,6 × 115 × 51,4 mm.
- **Kantong pemberat** (pilihan user 04/12, bersama batas percepatan di firmware): perkiraan beban di tumpuan depan
  ±4,5 % (hidung terangkat di atas ±1,6 m/s²) dengan kantong kosong; 4 mur M8 (±21 g) → ±12 %, ±4,3 m/s², massa ±339 g
  (batas 350). Hitungan di `mechanical/konsep-v19/gen_konsep.py`. Firmware: `Config::ACCEL_MAX_MM_S2` 800 mm/s²,
  perintah serial `acc`.

## Revisi 11/12: dinding belakang untuk modul asli

- **Charger** asli 40 × 20 mm (diukur user; tebal 5,2 masih perkiraan), dipasang **rebah dengan lubang USB-C ke kanan**
  (pilihan user, menggantikan "USB-C ke atas" 03/12 yang membuat dinding setinggi 51,5 mm). Ceruk 40,4 × 20,6 × 0,8 di
  muka luar, terbuka ke sisi kanan: ujung USB-C rata dengan sisi kanan ekor (x 40,8), steker dicolok dari samping.
  Pad BAT/GND di ujung kiri charger, kabelnya lewat lubang 4,5 × 4 (x −6,0…−1,5, z 13,5–17,5) ke P+/P− BMS.
- **BMS** 3S 20A yang terbeli tidak cocok untuk 2 sel → **BMS 2S 8A papan strip** (pilihan user). Ukurannya belum
  diukur; dipakai 41 × 8 × 3 mm (listing 38–41 × 8 × 2,2–2,6). Ditempel di muka dalam di atas lubang kabel (z 20,5),
  pad B−/B+ di ujung kiri (dekat kabel holder), BM/P−/P+ di ujung kanan. Muka dalam rata, BMS strip sampai
  70 × 12 × 3 mm muat.
- **Dinding** selebar ekor (±40,8) sampai z 34 tanpa penyempitan (bibir 1,2 mm di atas ceruk). Ekor sasis y −71,2
  (BMS lebih tipis), robot **206,6 × 115 × 51,4 mm**, perkiraan **±316 g** (±337 g dengan 4 mur M8). Beban tumpuan depan
  5,1 % (hidung terangkat di atas ±1,8 m/s², dulu 1,6) atau 12,7 % / ±4,6 m/s² dengan pemberat. Sasis 43,1 g (dulu 44,9).

## Revisi 12/12: ban silikon Ø36 × 33

- **Roda** = ban silikon beli jadi "Silicone Wheel Size 36 x 30mm" (listing Shopee iSeerobot, foto dari user), **dipakai
  selebar penuh 30 mm** (pilihan user, opsi lain: dipotong jadi 2 × 15 mm). Ban TPU cetak (`x1_ban_tpu`, Ø34 × 18)
  dihapus. **Lebar ban terukur 33 mm** (user, sesudah velg 30 mm cetakan pertama ternyata kurang lebar): `W_T` 30 → 33,
  serongan tepi dudukan 0,6 → 0,4 mm.
- **Velg** baru selebar ban: dudukan polos Ø25,6 × 33 (ban silikon cukup diregangkan, seperti velg aluminium bawaan
  penjual), jari-jari Y di muka luar, lubang D sama (Ø3,4 / 1,2 / 8 mm; diperkecil 13/12, lihat bawah). Ø dalam ban **25 mm** (diukur user,
  listing tidak menulis; sebelumnya diperkirakan ±24 dari foto), dudukan = Ø dalam + 0,6 → ban meregang ±2 %.
  Konstanta `T_ID` di `gen_cetak_x1.py`. Velg siap dicetak (alas 2).
- **Sisi dalam ban tetap x ±39,5** (celah velg–gearbox 2 mm), ban melebar ke luar: robot **145 mm** lebar (dulu 115),
  jarak tengah ban **112 mm** (dulu 97; `WHEEL_TRACK_MM` dan `WHEEL_DIAMETER_MM` 36 di `RobotConfig.h` ikut). Outline
  sasis tidak berubah (`SIDE_X` 57,5 = sisi luar ban lama), coakan roda ke ban 2,5 mm di depan/belakang.
- **Poros naik 1 mm** (jari-jari 17 → 18): sasis, motor, PCB utama, holder, dinding, dan semua di atasnya naik 1 mm
  (`LIFT`), STL-nya tidak berubah. PCB sensor + skid tetap di tinggi lama (muka QRE ±3,1 mm dari lantai), spacer sensor
  3,6 → 4,6 mm. Robot 206,6 × 145 × 52,4 mm.
- **Keputusan user (12/12): badan lama tetap, cukup cetak velg baru.** Sasis, tutup klem, rangka interface, dan skid
  tidak berubah karena ban baru. Spacer sensor lama 3,6 mm boleh tetap dipakai: robot miring 0,7° ke depan (poros
  naik 1 mm, skid tetap menapak), muka QRE ±2,6–2,8 mm dari lantai (dulu 3,1), ekor naik ±1,8 mm. Spacer 4,6 mm
  hanya perlu kalau ingin robot rata.
- **Massa** perkiraan **±359 g** (±380 g dengan 4 mur M8): 2 velg 8,3 g + 2 ban silikon ±19,0 g (karet silikon
  1,15 g/cm³, perkiraan) menggantikan 2 roda ±12 g. **Di atas 350 g** (guidebook butir C; butir A 500 g).
  Beban tumpuan depan 4,5 % (hidung terangkat di atas ±1,6 m/s²), 11,2 % / ±3,9 m/s² berpemberat.

## Revisi 14/12: lubang as velg dengan rusuk penjepit

- Velg Ø3,25 / sisi rata 1,1 **masih longgar**: velg berputar di as dan jatuh (laporan user). Ukuran lubang bolak-balik
  (Ø3,1 tidak masuk, Ø3,4 dan Ø3,25 longgar), jadi cara menjepitnya diganti: lubang **Ø3,3** (selalu lebih besar dari as
  Ø3) dengan **3 rusuk penjepit** di sisi bulat (alas 0,9, ujung 0,3 mm, ujung di r 1,40 → jepit 0,1 mm di jari-jari
  as 1,5). Satu rusuk di seberang sisi rata mendorong as ke **sisi rata 1,0** (tepat tebal as 2,5), dua lagi mendatar di kiri-kanan (0° / 180°).
  Rusuk tergerus waktu as ditekan, jadi selisih ukuran printer ±0,1 tidak lagi membuat lepas atau tidak masuk. Rusuk
  mulai di bawah serongan mulut 0,8 mm (as mudah diarahkan).
- Blok uji lubang as: ketiga lubang Ø3,3 / 1,0, rusuk ujung r 1,45 / 1,40 / 1,35 (jepit 0,05 / 0,10 / 0,15; 1 / 2 / 3
  takik). Velg = lubang 2. Dicek dari STL: lubang ±1,65, sisi rata 1,000, ketiga ujung rusuk r 1,400.
- Kalau lubang 2 masih bisa diputar: pakai jepit lubang 3 (kabari, STL dibuat ulang) atau setetes lem CA. Kalau terlalu
  sesak sampai velg retak: lubang 1.

## Revisi 13/12: ban dipotong 19 mm, lubang as velg

- **Ban silikon dipotong user jadi lebar 19 mm** → `W_T` 33 → **19** (velg 25,6 × 25,6 × 19, 5,0 g; sempat 30 mm
  sebelum ukuran potongan dikabari). Sisi dalam ban tetap x ±39,5: robot **206,6 × 117 × 52,4 mm**, jarak tengah ban
  **98** (`WHEEL_TRACK_MM` dan chip Wokwi ikut). Massa perkiraan **±336 g** (ban ±10,9 g/buah): **di bawah 350 g**;
  dengan 4 mur M8 ±357 g (di atas). Beban tumpuan depan 4,8 % (±1,7 m/s²), 12,0 % / ±4,1 m/s² berpemberat. Bagian
  lain tidak berubah.
- Velg ban silikon cetakan pertama: **lubang D Ø3,4 / sisi rata 1,2 longgar sekali** di as N20 (laporan user). Dulu
  Ø3,1 / 1,05 tidak bisa masuk (24/11), jadi ukuran baru di antaranya: **Ø3,25 / sisi rata 1,1** (as Ø3, tebal sisi rata
  2,5 → kelonggaran nominal 0,125 di jari-jari, 0,1 di sisi rata; lubang kecil FDM biasanya jadi 0,1–0,2 lebih kecil).
  Blok uji lubang as diganti Ø3,2 / 3,25 / 3,3 (sisi rata 1,05 / 1,1 / 1,15). Bagian lain tidak berubah.
- Kalau masih sesak: putar mata bor 3 mm dengan tangan di lubang (bagian bulat jadi Ø3, sisi rata tetap), atau di Bambu
  Studio naikkan *X-Y hole compensation* 0,05. Kalau masih longgar: setetes lem CA di sisi rata.

## Keputusan 25/11

- Kantong THT per kaki (bentuknya mirip jalur PCB) diganti **satu kantong kosong** (permintaan user "dibuat kosong
  aja jadi nggak usah ngikut jalur"): selubung cembung semua pad PTH PCB utama + cerminnya (simetris) + 1 mm, dibatasi
  sisi dalam bibir tepi, pulau boss PCB utama tetap setebal pelat. Lantai tetap 1,0 mm, bawah sasis tetap rata.
  Kantong ±82 × 57 mm; kekakuan di daerah itu dari bibir tepi + PCB utama yang dibaut di 4 boss. Sasis 33,6 → 29,8 g.

## Revisi 24/11 (hasil cetak pertama user)

- **Lubang D velg terlalu sesak** (as N20 tidak bisa masuk): Ø3,1 / sisi rata 1,05 (kelonggaran nominal 0,05) →
  **Ø3,4 / sisi rata 1,2** (kelonggaran 0,2 di jari-jari dan di sisi rata; lubang kecil FDM biasanya 0,1–0,2 mm lebih
  kecil dari STL). Mulut lubang diserong 2 tingkat (Ø4,2 → 3,8 → 3,4 dalam 0,8 mm) supaya as mudah masuk. Blok uji
  diganti Ø3,3 / 3,4 / 3,5. Kalau masih longgar sesudah dicetak: setetes lem CA di sisi rata.
- **Ban TPU tidak bisa dipasang**: Ø dalam 27,6 → **28,0** (sama dengan dudukan), flens dalam 29,6 tegak → landai
  28,2 / 28,5 / 28,8 (tiap 0,4 mm). Regangan saat melewati flens 7 % → 2,9 %. Flens luar (sisi alas) tetap Ø29,6
  sebagai penahan. Ban dipasang dari sisi motor (sisi yang landai).
- Konstanta di skrip: `V_BORE`, `BORE_TEST`, `V_LIP`, `T_RI`.

## Perubahan terhadap konsep v18

- **Klem motor**: konsep v18 = cincin tertutup (motor tidak bisa dimasukkan karena piringan encoder lebih besar dari
  lubangnya). Sekarang alur terbuka + tutup klem berbaut. Rel belakang (y −11,3…−6,2) dulu sekaligus penahan depan
  pack 14500 (sejak 04/12 holder 18650 punya bibir sendiri).
- **Tumpuan depan**: ball caster di RAB belum punya ukuran, jadi dipakai skid cetak di bawah PCB sensor (titik tumpu
  dekat sensor, tinggi muka QRE1113GR tetap ±3,1 mm). Kalau user tetap memilih ball caster, dudukan ditambah setelah
  link barangnya ada.
- **Ekor sasis** −43 → −47,5 supaya celah strap belakang muat di belakang pack; panjang robot 178,5 mm (sampai 03/12;
  sejak 04/12 ekor −72,2 untuk holder + dinding belakang, panjang 207,6 mm; sejak 11/12 −71,2, 206,6 mm).
- **Kantong THT** (sejak 25/11 satu kantong polos, lihat di atas): celah PCB utama–sasis hanya 3 mm, ekor pin socket female ±3 mm, jadi tiap pad PTH (dari KiCad)
  diberi kantong dari atas sedalam 1 mm (lantai 1 mm); pulau pelat yang terkurung kantong ikut diturunkan. Sampai
  22/11 siang masih jendela tembus; diganti kantong buntu supaya bawah sasis rata (permintaan user). Piringan encoder
  sama: kantong dengan lantai 0,6 mm.
- Mesh sensor konsep v18 (rev B) digeser untuk rev C di viewer: J1, U13, C1 mundur 2,5 mm.

## Hasil cek (04/12, diulang 11/12 dengan hasil sama)

- 0 tabrakan terhadap mesh konsep v19 (kotak pembatas; holder, sel, strap, BMS, charger dari konsep v19) + komponen
  KiCad (kaki THT PCB utama, sisi bawah PCB sensor, J1 sensor + steker).
- Celah terkecil: kaki THT ke dinding kantong 0,9 mm dan ke lantai 1,0 mm, PCB encoder ke lantai kantong 0,2 mm, steker J1 sensor ke hidung sasis 1,6,
  holder ke bibir 0,5, tepi depan holder ke lingkaran ban 3,0, BMS ke dinding 0,5, strap ke muka BMS 1,0, kantong
  pemberat ke tepi PCB utama 0,5, kaki rangka ke PCB ESP32 3,5, ganjal ke kaleng motor 0,1 (jarak dari sumbu 6,12 > r 6).
- Lubang KiCad dicek sama dengan konstanta skrip (PCB utama H1–H4, sensor H1/H2, board interface H1–H4).

## Belum pasti

- Ukuran motor N20 diambil dari model v16 (12 × 10 mm, gearbox 9 mm, encoder ≤ Ø14): cetak uji dulu.
- Bawah rata membuat celah PCB encoder (model r 6,2) ke lantai kantong tinggal 0,2 mm. Kalau PCB encoder motor asli
  lebih besar, `ENC_FLOOR` diturunkan atau kantong encoder dibuat tembus lagi. Potongan uji dudukan motor menjawab ini.
- Holder 76 × 42 × 20 dari listing (belum diukur); charger 40 × 20 diukur user tapi tebalnya perkiraan; BMS 2S 8A
  dari listing (belum datang).
- Rangka interface mengikuti socket J6 8,5 mm + header susun (board interface di z 36,1).
- Massa dan keseimbangan dari perkiraan berat tiap bagian, belum ditimbang.
