# PCB sensor garis THT, rev A (14/12/2026)

12 pasang LED 3 mm + fototransistor 3 mm menghadap lantai, busur landai 119,6 × 62,7 mm, mux CD74HC4067M, konektor sama
dengan PCB lama. Dirancang untuk dicetak **tanpa PTH**: semua jalur di sisi atas tanpa persilangan, sisi bawah hanya 8
jalur dari J1. **Belum dicetak, belum dites.** Geometri dan net: `SPEC.md`.

| Tampak atas | Tampak bawah (menghadap lantai) |
|---|---|
| ![atas](gambar/sensor-tht-atas.png) | ![bawah](gambar/sensor-tht-bawah.png) |

## Sebelum mencetak

1. **Ukur dulu kerusakan S7–S12 di robot** (halaman robot → Lihat sensor → Uji kanal mux, kanal 8: pin 13 IC mux harus
   ±3,3 V terhadap GND). Kalau putusnya di PCB utama, kabel, atau header ESP32, PCB baru ini akan rusak dengan gejala
   yang sama.
2. **Uji 1 pasang di breadboard, wajib sebelum cetak** (LED + R 150, fototransistor + R 22k, jarak 5,4 mm, ujung lensa
   ±5 mm dari banner arena): selisih hitam dan putih sebaiknya lebih dari 1000 di ADC. Ini risiko terbesar papan ini:
   LED dan fototransistor sama-sama menghadap lurus ke bawah, jadi LED bersudut sempit hampir tidak menerangi titik yang
   dilihat fototransistor. Pilih LED bersudut pancar **30° atau lebih** (jenis "straw hat" atau lensa susu paling lebar).
   Kalau selisihnya kecil, coba LED merah (R 220), R pull-up 47k, atau LED sedikit dimiringkan ke fototransistor; papan
   yang sama tetap bisa dipakai.
3. **Tanyakan ke Shelter PCB** aturan cetaknya, lalu bandingkan dengan tabel di bawah. Minta **solder mask** (celah pad
   ke jalur hanya 0,6 mm).
4. Saat papan jadi, baca tulisan tembaganya: **"ATAS" di sisi atas dan "BAWAH" di sisi bawah harus terbaca normal**.
   Kalau terbalik, lapisan itu tercetak mirror dan urutan kaki J1 ikut terbalik: jangan dirakit.

## Berkas untuk tempat cetak

| Berkas | Isi |
|---|---|
| `pdf-cetak/sensor-tht-F_Cu.pdf`, `-B_Cu.pdf` | tembaga atas dan bawah, 1:1, hitam-putih, **tanpa mirror** (dilihat dari atas, seperti ketentuan ELMECH) |
| `gerber/sensor-tht-drl_map.pdf` | peta lubang dan ukuran bornya, sertakan bersama PDF tembaga |
| `gerber/` | Gerber + bor (`sensor-tht.drl`), kalau mereka minta Gerber |
| `pdf-cetak/peta-rakit-atas.pdf`, `-bawah.pdf` | letak komponen untuk merakit (yang bawah dilihat dari bawah) |

| Aturan yang dipakai | Nilai |
|---|---|
| Jalur | 0,8; rel daya 1,0; 0,6 di dekat kaki IC |
| Jarak | ≥ 0,6; pour GND 0,8 |
| Lubang | 0,8 (resistor, C1, via), 0,9 (LED, fototransistor), 1,0 (J1), 3,2 (baut) |
| Via | 8 buah, 1,8 / 0,8, semuanya untuk J1 |

## Komponen

| Jumlah | Komponen | Ref |
|---|---|---|
| 12 | LED putih superbright 3 mm, sudut pancar ≥ 30° | D1–D12 |
| 12 | Fototransistor 3 mm **lensa bening** PT204-6C (atau L-3DP3C). Jangan PT204-6B: lensanya hitam, hanya membaca IR | Q1–Q12 |
| 12 | Resistor 150 Ω 1/4 W (LED merah: 220 Ω) | R1–R12 |
| 12 | Resistor 22 kΩ 1/4 W | R13–R24 |
| 1 | CD74HC4067M SOIC-24 badan lebar (baru, atau dipindah dari PCB lama) | U1 |
| 1 | Kapasitor keramik 100 nF kaki 2,5 mm | C1 |
| 1 | JST XH 8 pin tegak B8B-XH-A | J1 |
| 8 | Potongan kawat ±0,6 mm (sisa kaki resistor) | via |
| ±24 | Heat shrink hitam 3–4 mm, panjang ±4 mm, minimal untuk fototransistor | |

Beli fototransistor 2–3 lebih untuk cadangan. Merek lain bisa punya kaki terbalik: cek dulu satu buah.

## Arah kaki (paling sering salah)

**Kaki pendek = sisi rata badan = pad kotak**, untuk LED maupun fototransistor. Pada LED itu katoda, pada PT204-6C itu
**kolektor** (kebalikan dari kebiasaan LED). Di sisi atas, pad kotak LED ada di **kiri** dan pad kotak fototransistor di
**kanan**. Gambar di sisi bawah menunjukkan sisi ratanya.

## Urutan merakit

1. **8 via**: kawat dimasukkan, disolder di atas dan bawah, dipotong rata. Cek bunyi atas-bawah dengan multimeter.
2. **U1** di sisi atas (titik kaki 1 di depan kiri). Cek kaki yang bersebelahan tidak berjembatan, terutama 13–14 (S3–S2) dan 10–11–12.
3. **LED lalu fototransistor**: dimasukkan dari **bawah** sampai rapat, disolder dari **atas**, kaki dipotong pendek.
   Pasang sebelum resistor, karena badan resistor mempersempit ruang solder. Pakai kertas/karton supaya tinggi rata.
   Solder cepat (≤ 3 detik per kaki, ±300 °C): titik soldernya hanya 1,6 mm dari badan komponen.
4. **Resistor dan C1** dari atas, disolder dari **atas** juga: angkat badannya ±1 mm supaya ujung solder masuk.
5. **J1** dari atas, disolder di **bawah**. Label di papan: `MS0`–`MS3` = MUX_S0–S3 (bukan sensor S1–S3).
6. Robot mati: cek +5V, +3V3, dan GND tidak saling bunyi di J1. Baru colok ke robot.

## Pemasangan di robot

Sasis tidak dicetak ulang. PCB menempel di bawah hidung sasis **tanpa spacer**, dengan **skid baru 10,4 mm** dan baut M3 × 10
lama. Skid dan spacer lama jangan dipakai: ujung LED akan menyentuh lantai. STL dan angka lengkap:
`mechanical/sensor-tht/README.md`. Massa robot mepet batas 350 g, jadi **timbang robot** sesudah dipasang.

## Firmware (ubah saat PCB ini sudah terpasang, jangan sebelumnya)

`Pins.h` tidak berubah (S1 = kanal 2). `firmware/lib/LineFollower/src/RobotConfig.h`:

```cpp
constexpr int16_t SENSOR_X_CMM[SENSOR_COUNT] = {-5280, -4320, -3360, -2400, -1440, -480, 480, 1440, 2400, 3360, 4320, 5280};
constexpr float SENSOR_Y_MM[SENSOR_COUNT] = {115.15f, 119.26f, 122.44f, 124.77f, 126.30f, 127.06f, 127.06f, 126.30f, 124.77f, 122.44f, 119.26f, 115.15f};
constexpr uint8_t MUX_SETTLE_US = 10;       // dulu 4; pull-up 22k lebih lambat dari 12k (4 us: galat ±10-19 %, perkiraan)
```

Sesudah itu build dua core, `simulasi/simulator-web/bangun.py`, lalu kalibrasi ulang di arena dengan LED menyala.

## Membuat ulang

Papan dihasilkan skrip, jadi perubahan letak dilakukan di skrip. **Kalau kamu mengedit papan langsung di KiCad, jangan
jalankan `tata` lagi: editanmu tertimpa.**

```bash
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; P=hardware/sensor-tht
python hardware/tools/gen_sch_sensor_tht.py                                   # skematik
"$KPY" hardware/tools/gen_pcb_sensor_tht.py pustaka                           # footprint
"$KPY" hardware/tools/gen_pcb_sensor_tht.py proyek                            # aturan DRC
"$K" sch export netlist -o /tmp/tht.net $P/sensor-tht.kicad_sch
"$KPY" hardware/tools/gen_pcb_sensor_tht.py tata /tmp/tht.net $P/sensor-tht.kicad_pcb
"$K" pcb drc --severity-all --schematic-parity $P/sensor-tht.kicad_pcb -o /tmp/drc.rpt
"$KPY" hardware/tools/cek_tanpa_pth_sensor.py                                 # sambungan per sisi (DRC tidak bisa)
bash hardware/tools/ekspor_sensor_tht.sh                                      # Gerber, PDF, gambar
```

DRC KiCad menganggap semua lubang berlapis tembaga, jadi DRC bersih belum berarti papan tanpa PTH tersambung. Yang
memeriksa itu `cek_tanpa_pth_sensor.py`.
