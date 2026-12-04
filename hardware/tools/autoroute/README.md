# Autoroute PCB utama (FreeRouting)

Dipakai 22/10/2026 untuk routing pertama `hardware/pcb-utama/`. Board yang sedang terbuka di KiCad tidak
disimpan; skrip bekerja di salinan lalu memasang hasilnya ke board live dalam satu langkah undo (Ctrl+Z).

Syarat: KiCad 10 dengan API aktif (lihat `../kicad-mcp/README.md`), `py -m pip install kicad-python`, plugin
**Freerouting** dari Plugin and Content Manager KiCad (jar `freerouting-2.1.0.jar` + JRE 21 yang diunduh plugin).

```bash
T=hardware/tools/autoroute; W=<folder kerja sementara>
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"                       # python KiCad (modul pcbnew)
JAVA=$LOCALAPPDATA/Temp/freerouting/jre/jdk-21.0.12.1+1-jre/bin/java.exe
JAR="$USERPROFILE/OneDrive/Documents/KiCad/10.0/3rdparty/plugins/app_freerouting_kicad-plugin/jar/freerouting-2.1.0.jar"

py $T/snap.py $W/snap/pcb-utama.kicad_pcb              # 1. salinan board live
"$KPY" $T/kpy.py dsn $W/snap/pcb-utama.kicad_pcb $W/pcb.dsn   # 2. ekspor DSN
py $T/dsnfix.py $W/pcb.dsn $W/pcb2.dsn                 # 3. lebar jalur per net + keepout lubang/celah
"$JAVA" -jar "$JAR" -de $W/pcb2.dsn -do $W/pcb2.ses -mp 40 --gui.enabled=false   # 4. FreeRouting
"$KPY" $T/kpy.py ses $W/snap/pcb-utama.kicad_pcb $W/pcb2.ses $W/fr.json          # 5. SES -> JSON
py $T/route.py $W/fr.json hapus                        # 6. pasang ke board live (hapus jalur lama dulu)
py $T/zones.py                                         # 7. GND pour F.Cu + B.Cu (sekali saja)
```

Lalu cek DRC (MCP `run_drc` atau `kicad-cli pcb drc`). `pads.py <out.json>` mencetak posisi semua pad
(koordinat KiCad dan robot) untuk merencanakan penempatan.

| Kelas (dsnfix.py) | Lebar | Net |
|---|---|---|
| BIG | 1,0 mm | VBAT, BAT+ |
| MOTOR5V | 0,8 mm | ML_P/N, MR_P/N, +5V, +5V_BUCK |
| PWR | 0,5 mm | +3V3, GND |
| SIG | 0,3 mm | sisanya |

Keepout lubang M3 diperbesar jadi Ø4,4 mm dan celah encoder +0,3 mm per sisi, supaya jarak tembaga ke tepi
lubang ≥ 0,5 mm (aturan tempat cetak). Clearance antar net 0,3 mm.

## Rev B (03–04/11/2026): dari file, tanpa board live

PCB utama rev B dibuat tanpa MCP (PCB Editor tidak terbaca API). Semua langkah bekerja di file:

```bash
W=<folder kerja sementara, isi: salinan .kicad_pro, .kicad_dru, .kicad_sch, fp-lib-table, sym-lib-table>
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
JAVA=<java 21 apa saja, mis. $LOCALAPPDATA/Programs/STM32CubeMX/jre/bin/java.exe>

"$K" sch export netlist -o $W/utama.net hardware/pcb-utama/pcb-utama.kicad_sch
git show <commit>:hardware/pcb-utama/pcb-utama.kicad_pcb > $W/pcb-utama.kicad_pcb   # dasar (setup saja yang dipakai)
"$KPY" hardware/tools/gen_pcb_utama_v17.py tata $W/utama.net $W/pcb-utama.kicad_pcb
"$KPY" $T/kpy.py dsn $W/pcb-utama.kicad_pcb $W/pcb.dsn && py $T/dsnfix.py $W/pcb.dsn $W/pcb2.dsn
"$JAVA" -jar "$JAR" -de $W/pcb2.dsn -do $W/pcb2.ses -mp 8 --gui.enabled=false
grep -c "(net " $W/pcb2.ses                          # harus 34 (net dengan 2 pad atau lebih)
"$KPY" hardware/tools/gen_pcb_utama_v17.py ses $W/pcb-utama.kicad_pcb $W/pcb2.ses
"$K" pcb drc --severity-all --schematic-parity --format json -o <drc.json> $W/pcb-utama.kicad_pcb
```

Catatan:
- **JRE plugin hilang**: JRE yang diunduh plugin ada di `%LOCALAPPDATA%\Temp`, jadi ikut terhapus kalau Temp
  dibersihkan. Java 21 lain bisa dipakai. Jangan jalankan java lewat `timeout` msys (gagal memuat DLL), dan jangan
  pakai `--help` (malah membuka GUI).
- **Bug FreeRouting 2.1**: di akhir run, log bisa menulis "Restoring an earlier board that has the score of ...", lalu
  SES berisi board lama yang **kurang 1–4 net**, walau statistiknya bilang lengkap. Cek jumlah `(net ` di SES. Untuk
  rev B, `-mp 8` lengkap (34 net, 17 via); `-mp` 12–30 kurang 1–3 net.
- `ses` memanggil `rapikan()`: membuang segmen kembar, segmen yang menumpuk di segmen lain, dan ujung menggantung
  sisa FreeRouting, lalu membuat GND pour (tebal minimum 0,35; dengan 0,3 tersisa leher pour 0,13 mm).
- **`sisa.py`**: router grid A* dua layer untuk net yang masih putus menurut laporan DRC (JSON kicad-cli). Hasilnya
  rapi untuk papan kecil (board interface di-route penuh dengan ini, GND lewat pour: `sisa.py <board> <drc.json> GND`),
  tapi di PCB utama yang padat jalurnya memutar jauh. Hapus pour dulu (`gen_pcb_utama_v17.py tanpa-pour`).
- Hasil rev B (DSN yang sudah lewat dsnfix + SES) disimpan di `hardware/pcb-utama/routing/`.

## LFM X2 keempat papan (16/11/2026): router sendiri, tanpa FreeRouting
FreeRouting 2.1.0 tidak bisa dipakai di papan ini: batas pass (`-mp`, setelan, env) diabaikan dan file SES tidak
pernah ditulis. Pengganti: `x2_router.py` (python KiCad, baca/tulis papan) + `x2_cari.py` (python sistem: numpy, scipy,
scikit-image; pencari jalur grid 0,1 mm dua layer, cara PathFinder). Jarak ke net lain minimal 0,3 mm, diutamakan
0,4 mm; lebar VBAT/BAT+ dan keluaran motor (ML_P/N, MR_P/N) 1,0, BUCK_SW 0,8, +5V/VBUS 0,6, +3V3/GND 0,5, sinyal
0,3 mm. Dipakai untuk keempat papan X2 (utama, antarmuka, driver, sensor); langkah 1 (fanout USB-C) hanya utama.

```bash
T=hardware/tools/autoroute; W=<folder kerja berisi salinan proyek utama/>; B=$W/utama/lfm-x2-utama.kicad_pcb
KPY="C:/Program Files/KiCad/10.0/bin/python.exe"; K="C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"

C="PRES_NAIK=1.25 RIWAYAT=1.5 BIAYA_B=1.2 VIA_COST=2.0"        # setelan yang konvergen di papan utama

"$KPY" $T/x2_router.py fanout $B                        # 1. fanout USB-C J2 (pola tetap, 2 via VBUS)
"$KPY" $T/x2_router.py pasang $B $T/x2_vbat_utama.json  # 1b. VBAT tetap lewat tepi belakang (16/11)
"$KPY" $T/x2_router.py pasang $B $T/x2_fanout_utama.json  # 1c. jalur tetap: fanout deret kanan ESP32, lajur MUX ke J3,
                                                        #     GND USB-C/R CC/CH340C (dibuat x2_fanout_utama.py)
"$K" pcb drc --format json --severity-all -o $W/drc.json $B
"$KPY" $T/x2_router.py ekspor $B $W/drc.json $W/eks.json GND --ganti $T/x2_sambungan_utama.json
                                                        # 2. pad, jalur, rule area, sambungan sinyal (tanpa GND);
                                                        #    --ganti hanya untuk papan utama
py -I -X utf8 $T/x2_cari.py $W/eks.json $W/jalur.json 40 $C    # 3. PathFinder; hasil terbaik ditulis tiap iterasi
py -I -X utf8 $T/x2_cari.py perbaiki $W/eks.json $W/jalur.json $W/jalur2.json   # 3b. kalau macet di beberapa tabrakan
"$KPY" $T/x2_router.py pasang $B $W/jalur2.json        # 4. pasang jalur + via
"$KPY" $T/x2_router.py pour $B                          # 5. GND pour dua sisi (SMD menempel penuh, THT thermal)
"$KPY" $T/x2_router.py jahit $B                         # 6. via jahit yang menyatukan pulau pour F/B
# 7. GND yang masih terpisah: kelompok tembaga GND -> sambungan ke titik dalam pour utama (>= 1 mm dari tepinya)
"$KPY" $T/x2_router.py gnd $B $W/gnd.json 1.0
# 7a. coba dulu sambungan GND saja, jalur lain dikunci; kalau 0 tabrakan langsung pasang ke $B, lalu pour + jahit
py -I -X utf8 $T/x2_cari.py $W/gnd.json $W/gndjalur.json 10 PRES_NAIK=1.25 RIWAYAT=1.5 BIAYA_B=1.0 VIA_COST=1.0
# 7b. kalau 7a menabrak: net sinyal di sekitar pad kelompok itu dibongkar dan dicari ulang bersama sambungan GND
py -I -X utf8 $T/x2_cari.py bongkar $W/eks.json $W/jalur2.json $W/jalur3.json 3 30 --gnd $W/gnd.json $C
# 8. jalur3 dipasang ke salinan papan hasil langkah 1 (pasang, pour, jahit); ulangi 7 sampai `gnd` melaporkan
#    1 kelompok, lalu DRC. Papan tanpa fanout: salinan bersih = `gen_pcb_x2.py tata <papan> --paksa`.
#    Satu persilangan yang tersisa: `bongkar ... <radius> 30 x,y` membongkar net di sekitar titik x,y
```
Satu iterasi ±45 s (91 sambungan sinyal); bongkar lokal 2–10 s per iterasi. Fanout J2: D+ disambung di belakang pad
(di bawah badan konektor), D− dengan bentuk C di depan ujung A6, VBUS lewat 2 via; celah 0,2–0,25 mm hanya ±0,6 mm
dari ujung pad (aturan peringatan `usb_c_fanout_0,2` di `.kicad_dru`).

Catatan dari routing 16/11:
- Setelan bawaan (`PRES_NAIK` 1,7) macet di 2–6 tabrakan; kenaikan biaya yang lebih pelan + riwayat lebih besar
  (`$C`) bersih di iterasi ±21. Sisi bawah tidak perlu semahal 1,5x.
- GND lewat pour saja membuat pour terpecah jadi belasan pulau (papan padat, dua sisi penuh jalur). `jahit` hanya
  memasang via yang benar-benar menyatukan dua kelompok; sisanya disambung jalur 0,5 mm lewat `gnd` + `bongkar`.
  Ujung sambungan GND di pad kelompok terpisah saja (pulau pour-nya berubah sesudah routing) dan titik pour utama
  yang jauh dari tepi (titik dekat tepi bisa ikut terputus sesudah pour diisi ulang).
- `pasang` tidak memasang via yang jatuh di dalam pad THT satu net (lubang bertumpuk) dan menggabung via satu net
  yang berjarak < 1,0 mm (dulu 0,65: di papan sensor tersisa 2 via berjarak 0,7 mm, peringatan hole_to_hole).
- Jalur SMD → pour: pad SMD menempel penuh, karena jari thermal sering terpotong jalur (starved thermal).

Catatan dari routing ulang 16/11 sore (ESP32 di tengah, 4 papan):
- Antarmuka bersih di iterasi pertama, sensor di iterasi ke-10; driver macet di 4 tabrakan sesudah 40 iterasi.
- GND driver: `bongkar` berulang malah bolak-balik (tiap putaran menyambung satu pulau dan memutus pulau lain di
  sekitar J1; radius 7 mm memutus 2 sinyal). Merutekan sambungan GND saja dengan jalur lain dikunci (langkah 7a)
  langsung 0 tabrakan: 5 segmen + 3 via, GND 1 kelompok.
- Lebar per net bisa diubah tanpa menyunting skrip: `LEBAR_VBAT=0.6` dst. di baris perintah `x2_cari.py`.
- Papan utama dengan ESP32 di tengah (16/11 malam): router mentok di 21-25 tabrakan selama deret kanan ESP32 dibiarkan
  bebas. Via 1,3 mm tidak muat sejajar pada jarak kaki 1,27 mm, dan jalur dari deret kanan pergi ke tiga arah (EN/BTN/
  BTN2/BUZ/+3V3 ke kiri, MUX ke depan, VBAT_SENSE ke kanan), jadi urutan keluarnya harus ditetapkan dulu.
  `x2_fanout_utama.json`: via kaki 2-7 dan 12 berselang dua kolom (x robot 10,45 / 11,45, jalur kolom B lewat sela
  via kolom A), 4 MUX_S di sisi bawah dalam lajur x 12,6-14,4 sampai J3, MUX_SIG di sisi atas (belok di y 64,6,
  jadi +3V3 dan EN bisa lewat depan daerah antena). Komponen yang dulu di lajur itu (pasif 3V3/EN, buck) dipindah di
  `gen_pcb_x2.py`.
- Sesudah fanout tetap (17/11): router "2 tabrakan" ternyata juga meninggalkan 3 sambungan **tidak sampai** (EN, BTN2):
  DRC melaporkan pad deret kanan ESP32 sebagai ujung, padahal pad itu terkurung dan via 1,3 mm baru dari router tidak
  muat di sebelah via fanout. `ekspor` sekarang memakai pulau jalur tetap (stub + via) sebagai ujung kalau pad sudah
  punya jalur dari net yang sama. Baca kolom "tidak sampai" di log, bukan hanya jumlah tabrakan.
- Dua sambungan ratsnest papan utama pasti bersilang (bukan soal biaya): +3V3 C11 → kaki 2 dan EN kaki 3 → Q2
  auto-reset. Keduanya berangkat dari kantong kaki 2/3 (terkurung MUX_SIG/MUX_S) lalu harus memotong berkas BTN/BTN2/
  BUZ/ESP_TX/ESP_RX. `x2_sambungan_utama.json` (`ekspor --ganti`) menggantinya dengan C11 → J5.10 dan C12 → Q2;
  kelompok tembaganya tetap tersambung lewat sambungan lain.
- +5V_BUCK (buck → D2) pasti memotong VBAT_SENSE (kaki 5 → pembagi): C11 dipindah ke belakang U2 supaya lajur sisi
  bawah x 14,9-17,2 kosong untuk +5V_BUCK, dan R3 diputar supaya ketiga pad VBAT_SENSE sebaris.
- Papan utama dengan larangan antena sampai badan J3 macet di ±50 tabrakan: lubang H5/H6 (±11; 67) + larangan
  antena menutup semua jalan dari J3. Gambar ratsnest dari `eks.json` membantu mencari leher botol seperti ini.
  Jalan keluarnya mengubah tata letak (ESP32 mundur 3 mm, larangan hanya sampai 0,8 mm di depan modul), bukan
  menambah iterasi.
- Router membawa VBAT (1,0 mm) dari kapasitor buck ke J5 lewat depan ESP32, menutup lorong MUX. Jalur tetap
  `x2_vbat_utama.json` (drain Q1 → tepi belakang → J5) dipasang sebelum ekspor, jadi VBAT tinggal disambung dari Q1 ke
  buck/pembagi di kanan.
- Lajur di samping deret pin ESP32 harus kosong di KEDUA sisi: pasif di sisi atas (walau pad-nya hanya di atas)
  menutup tempat via.

Catatan dari GND papan utama (17/11):
- Router tidak melihat pour. Tiap kali `bongkar` memindah jalur sinyal, pour berubah dan pad GND yang tadinya
  tersambung lewat pour bisa lepas (pulau baru di tempat lain). Contoh: VBUS dipindah ke sisi atas di kiri pad A1
  USB-C, pad A1/B12 lepas; jalur GND baru yang menyambung satu pulau malah memaksa VBUS memutar dan mengurung pad GND
  R10. Mengejar pulau satu per satu dengan `bongkar --gnd` bolak-balik.
- Yang berhasil: pad GND di titik sempit diberi **jalur tetap** ke titik GND yang pasti (kaki THT, via ke pour lebar),
  lalu tata letak disesuaikan supaya jalur itu pendek: pad GND USB-C → kaki SH, R10/R11 tegak dengan pad GND ke kaki
  SH, kaki 1 CH340C lewat via di jalur GND R10, C14 diputar (GND langsung ke kaki 1 ESP32), kaki GND XT30 jalur 1,0 mm
  ke pour tepi belakang (`x2_vbat_utama.json`). Sesudah itu `bongkar` biasa di sekitar perubahan, GND 1 kelompok.
- `bongkar` mengunci semua jalur GND. Jalur GND hasil `--gnd` sebelumnya yang jadi tembok harus dibuang dari JSON hasil
  dulu (beserta pulau GND-nya dihitung ulang) sebelum `bongkar` berikutnya.
- `pasang` memasang daftar `tracks`/`vias` di tingkat atas JSON hasil, bukan `rute`; kalau menggabung hasil dua
  percobaan, susun ulang kedua daftar itu dari `rute`. Rute bertabrakan tidak masuk `tracks`.
- Pad THT GND yang dikelilingi jalur (J3/J4/J1) cukup 1 jari thermal (aturan `thermal_satu_jari`), GND-nya sampai
  lewat jalur atau sisi lain.

`dsnfix_x2.py` = pengubah DSN untuk percobaan FreeRouting yang gagal, disimpan sebagai catatan.

## LFM X1 dengan aturan cetak 20/11/2026 (jalur 0,5, jarak 0,7)
Ketiga PCB jalur utama (PCB utama, sensor, board interface) dirouting ulang dengan `x2_router.py` + `x2_cari.py`.
Setelan baru (bawaan tetap aturan X2 0,3 mm):
- `x2_cari.py`: `W_MIN=0.5 CLR=0.7 CLR_AMAN=0.8 MARGIN=0.02 GESER=0.005`. `GESER` menggeser asal grid 0,005 mm:
  tanpa itu pad SOIC pitch 1,27 jatuh tepat di batas sel dan dianggap tidak bisa dicapai.
- `x2_router.py`: env `W_MIN=0.5 POUR_CLR=0.7` (lebar stub/jalur GND tambahan dan jarak pour).
- PCB utama: `LEBAR_VBAT=0.8 LEBAR_BAT+=0.8 LEBAR_ML_P=0.6 LEBAR_ML_N=0.6 LEBAR_MR_P=0.6 LEBAR_MR_N=0.6`
  (1,0 mm tidak muat di lorong TB6612/ESP32), `PRES_NAIK=1.4 RIWAYAT=1.0 BIAYA_B=1.0 VIA_COST=1.0`.
- Sensor: `PRES_NAIK=1.25 RIWAYAT=1.5 BIAYA_B=1.0 VIA_COST=1.5`.

Pelajaran:
- Dengan jarak 0,7, jalur 0,5 butuh celah 1,9 mm di antara dua rintangan. **GND harus ikut dirouting sebagai jalur**
  (`ekspor` tanpa melewati GND): pour saja pecah (PCB utama 7 pulau, sensor 16 kelompok) karena pad GND terkurung
  jalur sinyal, dan menambal per pulau dengan `bongkar --gnd` bolak-balik.
- Jangan mulai dari nol: `x2_benih.py` memindah hasil lama (mis. sinyal yang sudah bersih) ke ekspor baru yang
  memuat GND, lalu `perbaiki` hanya membongkar sekitar tabrakan dan pad sambungan baru. PCB utama bersih dengan cara ini
  (benih: sinyal bersih tanpa GND); sensor bersih sesudah tata letak diubah (lihat `sensor-garis/REVISI.md` rev C).
- Kalau tabrakan menumpuk di satu tempat, ubah tata letak di situ (sensor: mux mundur 2,5 mm, pita busur ditebalkan),
  jangan menambah iterasi. Beberapa varian setelan bisa jalan paralel, tapi hentikan yang tertinggal.
- Sesudah `pasang`/`pour`/`jahit`: cek peringatan `hole_to_hole`. Via GND yang jatuh dekat kaki THT GND (PCB utama:
  U3.4) dibuang dan jalurnya diteruskan ke tengah pad. Pad GND konektor daya (J1 baterai PCB utama, J1 sensor) disambung
  penuh ke pour; pad GND lain yang sudah tersambung jalur cukup 1 jari (`min_resolved_spokes 1` di `.kicad_dru`).
- Tebal minimum pour tetap 0,5: dinaikkan ke 0,55 malah memutus satu leher GND. Peringatan `connection_width` (leher
  pour 0,46–0,48 mm) dirapikan per titik 21/11. Laporan DRC hanya menyebut pojok zone, jadi letak leher dicari dari
  bentuk tembaga GND: pasangan titik tepi berjarak < 0,5 yang ruas di antaranya tembaga. Kalau pour di balik leher hanya
  ujung buntu, leher dipotong dengan rule area kecil tanpa pour ("potong leher GND", 0,3 mm melintang; PCB utama F.Cu
  BIN2–U1.30 dan B.Cu antara pad C1). Kalau pour di baliknya ikut hilang (pulau dibuang), lebarkan lehernya dengan
  menggeser rintangan 0,1 mm (sensor: via S8).

## PCB sensor rev D (02/12/2026): via 72 -> 34
Permintaan user "via diminimalisir". Audit rev C: 24 via wajib (QRE di B.Cu, resistor di F.Cu: 1 via A + 1 via S per
sensor), 48 sisanya karena lajur S di F.Cu memotong rel +5V/+3V3. Perbaikan tata letak lalu routing ulang:

```bash
SV=<folder kerja>; T=hardware/tools/autoroute; KPY="/c/Program Files/KiCad/10.0/bin/python.exe"
cp hardware/sensor-garis/revisi/rev-c/sensor-garis.kicad_* $SV/
"$KPY" $T/sensor_revd_tata.py $SV/sensor-garis.kicad_pcb          # R10k mundur 3,3 mm, C1 ke J1, rule area U13
kicad-cli pcb drc --format json --severity-all -o $SV/drc1.json $SV/sensor-garis.kicad_pcb
W_MIN=0.5 POUR_CLR=0.7 "$KPY" $T/x2_router.py ekspor $SV/sensor-garis.kicad_pcb $SV/drc1.json $SV/eks.json \
    --ganti $T/sensor_revd_ganti.json                               # +3V3/+5V/GND/SIG lewat batang ke J1
# di eks.json: sambungan +3V3, +5V, GND, MUX_SIG yang berujung di J1 (y 83,065) dan berpangkal di pita (y < 70)
# diberi "lapis": "B" (batang daya di B.Cu, 1 via per net)
py -I -X utf8 $T/x2_cari.py $SV/eks.json $SV/jalur.json 40 W_MIN=0.5 CLR=0.7 CLR_AMAN=0.8 MARGIN=0.02 \
    GESER=0.005 PRES_NAIK=1.25 RIWAYAT=1.5 BIAYA_B=1.0 "LAPIS=+5V:F,+3V3:F,GND:B,MUX_S*:F" LAPIS_K=3 VIA_COST=8
```

- `LAPIS=pola:F|B,...` (baru di `x2_cari.py`): sisi yang diutamakan per net (pola fnmatch), sisi lain `LAPIS_K` kali
  lebih mahal. Field `"lapis"` per sambungan di ekspor.json mengalahkan `LAPIS`. `VIA_COST` 8 menekan via tanpa
  membuat router macet (6: 38–48 via, 10: tabrakan tidak turun).
- Router berhenti di ±10 tabrakan. Rute bersih dipasang (`pasang` hanya memasang rute tanpa tabrakan), lalu sisa
  sambungan diekspor ulang dari papan itu dan dicari lagi (jalur yang sudah ada jadi rintangan tetap).
- **Grid 0,1 vs pitch 1,27**: pad mux kaki 6/7 dan 18/19 (S2/S1, S11/S12) jatuh di sel 68,455 dan 69,655, berjarak
  1,2 mm (celah 0,70 < `CLR + MARGIN`), jadi router selalu menandainya tabrakan. Ruas terakhir ke pad digeser tangan ke
  y pad yang tepat (celah 0,77), lalu dipasang.
- Ujung kanan (U12): R23 terjepit tepi papan, ruang via A antara pad QRE dan pad R23 menimpa pad. Dirouting tangan
  seperti rev C (`sensor_revd_u12.json`, pasang dengan `x2_router.py pasang`): A turun di B.Cu ke via (240,9; 70,25),
  naik di F.Cu x 241,3 ke atas pad +5V R23; +5V masuk R23 dari bawah menyusuri tepi belakang.
- Teks referensi yang menabrak resistor yang mundur (R3, R14, R19, C1) dipindah otomatis ke tempat kosong terdekat.
- `x2_gambar.py`: gambar ekspor + hasil router (jalur tetap pudar, rute baru, via, tanda x = tabrakan) untuk mencari
  letak masalah. Hasil akhir 475 segmen, **34 via**, DRC 0 error / 0 unconnected / parity 0, tanpa `jahit`.

## Tanpa PTH (04/12/2026, tempat cetak Surabaya)

Lubang tidak berlapis tembaga: kaki THT hanya tersambung ke tembaga di sisi tempat ia disolder, via = kawat yang
disolder di atas dan bawah. Aturan yang dipakai (permintaan user): kaki yang tertutup badan komponen (socket, JST,
header modul, buzzer, elko) hanya di B.Cu; kaki yang bisa disolder dari atas (resistor, dioda, transistor, kapasitor
keramik) boleh dua sisi; via 1,8 / 0,8 (`VIA_D`, `VIA_DRILL` di `x2_router.py`), tidak di bawah badan komponen, boleh
di bawah badan modul (ESP32 di socket, TB6612, MP1584) karena kawatnya disolder sebelum modul dipasang.

- `npth_pad_atas.py <board> <out.json> <pola ref...>`: titik pad PTH yang boleh disolder dari atas.
- `npth_courtyard.py <board> <out.json> [ref dikecualikan...]`: kotak courtyard sebagai larangan via.
- `npth_siapkan.py <ekspor.json> <ekspor-npth.json> [pad-atas.json] [courtyard.json]`: pad THT lain dikunci ke B.Cu
  (di F.Cu jadi rintangan `#tht`, cincin tembaganya tetap ada), ujung sambungan dipindah ke B.Cu.
- Router: `x2_cari.py ... VIA_D=1.8 LAPIS=*:B`; pasang dan pour: `VIA_D=1.8 VIA_DRILL=0.8 POUR_LAPIS=B
  x2_router.py pasang|pour ...` (pour GND hanya di B.Cu).

Hasil: **board interface 0 via** (J1 dibalik ke sisi atas dengan `hardware/pcb-utama/tanpa-pth/skrip/balik_j1.py`,
semua jalur B.Cu, DRC 0 / parity 0). **PCB utama tidak konvergen** (±30 tabrakan): dengan jarak 0,7 tidak ada jalur di
antara kaki 2,54 mm, baris pin jadi tembok di kedua sisi. Catatan, file kerja, dan pilihan lanjutan di
`hardware/pcb-utama/tanpa-pth/README.md`. Jangan menjalankan lebih dari 1–2 `x2_cari.py` sekaligus (4 proses
menghabiskan RAM dan pagefile memenuhi disk C:).
