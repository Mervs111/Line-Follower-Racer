# Mekanik — Robot Line Tracer Micro

## Konsep v19 (02/12/2026): holder 2× 18650 menggantikan pack 14500

Permintaan user (komentar artifact): "aku jadinya pake baterai 18650 dengan holder". Artifact yang sama dengan v18
(sudah diperbarui ke v19): https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm
(`konsep-v19/gen_konsep.py` membaca `../konsep-v18/konsep-v18-model.json` + konstanta/fungsi sasis dari
`../cetak-x1/gen_cetak_x1.py` → `konsep-v19-model.json`; `konsep-v19.html` = halaman v18 dengan teks v19; cara melihat
lokal sama dengan v18). Urutan jalan: konsep v19 dulu, lalu cetak X1.

- **Holder 2× 18650 seri** 76 × 42 × 20 mm rebah melintang di belakang motor, 2 baut M3 × 6 kepala benam dari bawah
  skid plate (mur di lantai holder, di sela sel), sel ditahan strap velcro 16 mm melintang lewat 2 celah skid plate.
- Ujung holder (x ±38) akan mepet 1,5 mm ke ban kalau tepat di belakang motor, jadi holder dimundurkan sampai lepas dari
  lingkaran ban (tepi depan y −20, celah 3 mm). **Ekor skid plate y −43 → −64**, ujung ekor ±30 → ±40,8 mm.
- **04/12: charger + BMS di dinding belakang** (pilihan user 03/12): dinding 2,8 mm dicetak menyatu dengan ekor sasis
  (y −72,2…−69,4, sampai z 43,5); BMS 2S di muka dalam (di belakang strap), charger USB-C 2S di ceruk muka luar,
  lubang USB-C ke atas. Ukuran modul masih perkiraan (charger 20 × 32 × 5,2, BMS 45 × 16 × 4).
- **11/12: dinding untuk modul asli**: charger 40 × 20 (diukur user) **rebah, lubang USB-C ke kanan** (pilihan user),
  ceruk terbuka ke sisi kanan ekor; BMS 3S yang terbeli diganti **BMS 2S 8A strip** (41 × 8 × 3 dari listing, belum
  diukur). Dinding selebar ekor sampai z 34 (dulu menyempit sampai 43,5), ekor y −71,2, robot 206,6 × 115 × 51,4 mm,
  ±316 g (±337 g berpemberat), beban tumpuan depan 5,1% → hidung terangkat di atas ±1,8 m/s² (12,7%, ±4,6 m/s²
  berpemberat).
- 207,6 × 115 × 51,4 mm, perkiraan ±318 g (batas 250 × 200 × 100 mm, 350 g), puncak sel 32 mm. Beban di tumpuan
  depan ±4,5% → hidung terangkat di atas ±1,6 m/s². Pilihan user 04/12 "keduanya": **batas percepatan di firmware**
  (`Config::ACCEL_MAX_MM_S2` 800 mm/s², perintah serial `acc`) + **2 kantong pemberat terbuka di hidung sasis**
  (kosong dulu; 4 mur M8 ±21 g → ±12%, ±4,3 m/s², ±339 g).
- **12/12: roda = ban silikon beli jadi Ø36 × 33** (lebar diukur, listing 30; pilihan user, dipakai selebar penuh) dengan
  velg cetak selebar ban. **13/12: ban dipotong user jadi lebar 30** (selebar velg cetakan pertama), velg kembali 30 mm:
  robot **206,6 × 139 × 52,4 mm** (jarak tengah ban 109), badan di atas poros naik 1 mm (sensor tetap ±3,1 mm dari
  lantai, spacer sensor 4,6), perkiraan **±354 g** (±375 g berpemberat), **di atas 350 g** guidebook butir C. Beban
  tumpuan depan 4,6% (±1,6 m/s²), 11,4% / ±4,0 m/s² berpemberat. Ø dalam ban 25 mm (diukur), dudukan velg Ø25,6.
- Belum: holder dan tebal charger belum diukur, BMS 2S belum datang; massa belum
  ditimbang.

## Badan cetak X1 (22/11/2026, sasis direvisi 04/12 untuk konsep v19): STL siap cetak

Sasis, tutup klem motor, rangka interface, velg (12/12: untuk ban silikon Ø36, 13/12 lebar 30; ban TPU tidak dicetak lagi), skid
sensor, dan potongan uji untuk Bambu Lab A1, semua di
`cetak-x1/stl/` (posisi cetak, tanpa support). Viewer + petunjuk: https://claude.ai/artifact/PNojYiuq8fW5ogUY8qWuLw.
Penjelasan, setelan, baut, dan hasil cek di `cetak-x1/README.md`.

## Konsep v18 (14/11/2026): susunan A "ransel" dipilih user, semua PCB punya pengikat

Model 3D yang bisa diputar + gambar urai (tombol **Urai**): https://claude.ai/artifact/Q4KdmPtV6vY7v5J78FXZrm
(`konsep-v18/gen_konsep.py` → `konsep-v18.html` + `konsep-v18-model.json` + `interface-rev-b.png`, jalankan dengan `py`;
untuk melihat lokal, bungkus HTML-nya dengan `<html><body>` dan sajikan foldernya lewat `py -m http.server` karena
halaman mengambil JSON dengan `fetch`). Model dirakit dari mesh v16 (`viewer/model.json`) + bentuk buatan skrip, tanpa
CadQuery; belum ada STEP/STL.

- **Baterai**: pack Li-ion 14500 7,4 V 50 × 30 × 15 mm, 46 g, rebah tepat di belakang motor, strap velcro 16 mm lewat
  celah skid plate + bibir 4 mm. Puncak baterai 27 mm (v17: 44 mm), panjang 174 mm, lebar 115 mm, perkiraan ±230 g.
- **Cara pasang PCB**:

  | Bagian | Pengikat |
  |---|---|
  | PCB sensor rev B | 2 baut M3 × 10 dari bawah di H1/H2, spacer nilon ±3,5 mm, mur di atas hidung skid plate |
  | PCB utama rev B | 4 baut M3 × 30 kepala benam dari bawah skid plate, boss 3 mm menyatu dengan skid plate |
  | Rangka interface (3D print, baru) | pelat 2,5 mm + 4 kaki 19,5 mm di 4 baut M3 yang sama, mur di atas kaki |
  | Board interface rev B | 4 baut M2 × 6 ke boss rangka, tepi belakang bertumpu di balok rangka, header ke J6 |
  | OLED | socket 4 pin + 4 spacer M2 ±11 mm, baut di 2 lubang atas |

- **Koreksi tinggi**: plastik header pin (2,54 mm) antara socket dan ESP32/OLED sekarang ikut dihitung. Puncak ESP32
  32,3 mm (model lama 29,8), board interface z 36,1–37,7 (dulu 33), puncak robot (kaca OLED) 51,4 mm.
- Cek kotak pembatas (rangka terhadap komponen PCB utama, kabel, jalur USB, tuas SW1; kaki solder board interface
  terhadap ESP32): 0 masalah. Kaki solder ESP32 dan tinggi nyata modul belum diukur.
- Riwayat: versi 1 (2× 18650 rebah) ditolak user; versi 2 membandingkan tiga susunan pack (A ransel, B bak, C tengah),
  ada di commit 620f487. Konsep v17 (PCB ringkas + board interface, skid plate) ada di `konsep-v17/`.

## Rakitan PCB LFM (24/10/2026): v16 dengan PCB asli dari KiCad

PCB sensor rev B dan PCB utama hasil layout diekspor langsung dari KiCad lalu digabung dengan bagian mekanik v16.
Viewer dengan garis ukuran dan alat ukur: https://claude.ai/artifact/7JpKSCkUepxGQdxK5ZhVpv. Penjelasan, ukuran, dan
cara membuat ulang di `rakitan-pcb/README.md`. `viewer/model.json` = data viewer v16 (dibaca `viewer/v16.html` dan
skrip rakitan).

## v16 (22/10/2026): v15 + PCB sensor rev B (jangkar) dari KiCad

Model v15 disamakan dengan **PCB sensor rev B** buatan user (`hardware/sensor-garis/`). Bentuk papan, lubang, dan
posisi komponen PCB sensor **dibaca langsung dari file `.kicad_pcb`**, jadi kalau PCB sensor direvisi, cukup jalankan
ulang skripnya. Roda Ø34, dudukan baterai, dan sayap belakang sama dengan v15. Outline PCB utama diganti ke bentuk
**"mobil F1"** (22/10, pilihan user): sidepod lebar, pinggang lengkung di antara roda, hidung panjang (100 × 127 mm).

- Model 3D yang bisa diputar: https://claude.ai/artifact/C6BMXLgUPLJN5Aubm8uyx3
- Render: `render/ltm-v16-{iso,atas,bawah,depan,samping,belakang}.png`
- Sumber: `cadquery/ltm_v16.py` (`python ltm_v16.py <folder>`, `CHECK=1` untuk cek tabrakan: hasil terakhir 107
  bagian, 0 tabrakan). Viewer lokal: `viewer/v16.html` + `model.json` hasil skrip.

| | v16 |
|---|---|
| PCB sensor | rev B: bentuk jangkar, lebar 95 mm, 12 QRE1113GR jarak 8 mm di busur (sisi bawah), IC mux SOIC-24 + C1 + J1 di tangkai (sisi atas), tepi depan tetap Y 131 (jarak sensor ke poros roda sama dengan v15) |
| Pemasangan | 2 baut M3 di H1/H2 ujung tangkai (robot X ±4,75, Y 85,55), spacer nilon 4 mm, mur di atas PCB utama |
| Penahan depan (usulan) | **skid nilon di kedua baut H1/H2**: baut nilon dari bawah, kepala kubah menyentuh lantai. Rev B tidak punya lubang skid terpisah, jadi skid ujung sayap v15 hilang. Perlu dikonfirmasi user |
| Kabel | **JST XH 8 pin** J5 (PCB utama) ↔ J1 (PCB sensor), urutan pin sama: 1 +5V, 2 +3V3, 3 GND, 4–7 MUX_S3..S0, 8 MUX_SIG. Pengganti kabel pita IDC |
| J5 | sejajar tepi miring **sidepod kiri** PCB utama (sidepod kanan penuh: TB6612, buzzer; hidung terpakai OLED, tombol, baut H1/H2). Tengah rumah robot (−37,24; 55,12), diputar 205,6°, **pin 1 di ujung dekat hidung** (−29,34; 58,89). Kabel dibundel menyusuri tepi kiri hidung (kiri tombol A) lalu masuk J1 dari depan, tidak bersilangan |
| C1 elko | pindah ke sidepod kiri (−37; 40) |
| Ukuran robot | ±116 × 165 × 62 mm |

Posisi 12 sensor (dari KiCad; titik 0,0 = tengah tepi depan PCB sensor, Y ke belakang) ada di
`v16/dxf/pcb_sensor_posisi_qre1113.csv`; untuk firmware pakai tabel di `hardware/sensor-garis/REVISI.md`.

### File (`v16/`)

- `step/`: `LTM_v16_rakitan.step`, `pcb_sensor.step` (rev B), `pcb_utama.step`, `roda_34x12.step`, bagian cetak 3D
- `stl/`: dudukan motor + baterai, sayap belakang, tiang sayap
- `dxf/`: outline PCB utama dan PCB sensor, posisi QRE1113GR (DXF + CSV)

### Yang perlu dicek

- Skid di H1/H2: tinggi kepala baut nilon harus pas supaya muka sensor ±3 mm dari lantai.
- Posisi J5 hanya usulan untuk PCB utama baru (`hardware/pcb-utama/`); boleh dipindah selama urutan pin sama.

## v15 (20/10/2026, digantikan v16): PCB sensor gaya JSumo XLINE

PCB sensor pita 13 mm (tengah lurus + sayap 30°), 12 QRE1113GR jarak 9 mm, IC mux di badan tengah, skid di tab dan
ujung sayap, kabel pita IDC. Model: https://claude.ai/artifact/AKgsuWNwB9LYzNtRYeSRqo. File tetap di `v15/`,
`cadquery/ltm_v15.py`, `viewer/v15.html`, `render/ltm-v15-*.png`.

## Versi lama

Usulan v11–v14 (STEP, DXF/STL, sumber CadQuery, viewer, render) dan konsep sebelumnya ada di
`arsip/mechanical/` (penjelasan di `arsip/mechanical/README.md`).
