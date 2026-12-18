# PCB utama tanpa PTH (04–05/12/2026)

**Encoder kiri cuma terbaca −1, 0, 1 (18/12):** jalur A (J2.3 → GPIO13) lewat via V1 (179,45; 129,46) dan V2 (182,75; 123,86),
jalur B (J2.4 → GPIO14) lewat V3 (184,55; 132,06) dan V4 (189,25; 124,56). Semua di bawah ESP32, V3 tertutup TB6612. Titik
ukur dan jumper: `cek-encoder-kiri-bawah.png`, letak via: `cek-encoder-kiri-atas.png`. Langkah di `docs/panduan-kalibrasi.md`.

## Hasil: `jadi/` (05/12, siap cetak)

**Tersambung semua: DRC 0 error / 0 unconnected, ERC 0, 51 via** (via 1,8 / 0,8 = kawat disolder atas-bawah). Kunci
berhasilnya (sesudah >10 percobaan gagal, lihat bawah):
1. **R1–R5 jadi SMD 0805 di B.Cu** (permintaan user 04/12; C1, C2, Q1, D1 tetap THT), ditaruh dekat pin tujuannya:
   R2 di bawah U1.3 (VBAT_SENSE), R1 di samping C2, R3/R4 di atas/bawah basis Q1, R5 di bawah J5.2 (+3V3).
   Skrip `skrip/r_smd.py` (satu resistor per proses, lihat docstring). **Nilai terpasang beda dari skematik** (07/12:
   0805 10k dan 33k tidak ada di toko): **R2 10k** (desain 33k; rencana 12k, yang terpasang ternyata 103, dicek 13/12), R4 10k, R5 10k sesuai desain (13/12: 0805 12k habis untuk PCB sensor); R1 100k, R3 1k sesuai.
   Firmware sudah ikut (`VBAT_DIVIDER` = 110/10, `BTN_EDGE_*` untuk pull-up 10k); nilai di skematik/KiCad tidak diubah.
2. **Cincin F.Cu pad THT yang tertutup badan dibuang** (`npth_cincin.py`, padstack "remove unconnected layers"): di
   F.Cu tinggal lubangnya, jalur F.Cu boleh lewat di antara kaki header dengan jarak **0,45 mm ke tepi lubang**
   (`.kicad_dru`: `hole_clearance` + aturan "F.Cu dekat lubang tanpa cincin"). D*, Q*, C2 tetap bercincin di kedua sisi
   (kakinya kelihatan dari atas, dipakai sebagai via). **Cek ke tempat cetak: jarak tembaga ke lubang 0,45 mm.**
3. AUX (GPIO35 ↔ J6.6) diputus: pin 6 board interface memang tidak tersambung.
4. Router `x2_cari.py` dengan `VIA_COST=16` (0 tabrakan di iterasi 18, 56 via → 51 sesudah via berimpit digabung);
   `VIA_COST=8`: 70 via, `12`: 62 via.

Isi `jadi/`: proyek KiCad (pcb, sch, pro, dru), `gerber/` (Gerber + bor PTH/NPTH terpisah), `render-atas/bawah.png`,
`jalur.json` (hasil router). Parity sisa 8 = disengaja: pad GND U2 11/16 dihapus (`celah.py`, modul punya 3 GND),
SW1 pad 3 tanpa net, dan nama net otomatis buzzer; pembagian pin per net sudah dicocokkan dengan netlist skematik
(32 net sama persis). Peringatan sisa hanya silkscreen/pustaka.

**Pin TB6612 versi ini sudah dipakai firmware sejak 05/12** (lihat "Pemetaan pin" di bawah): `Pins.h`, sketch
belajar Wi-Fi, dan Wokwi sudah diganti (keputusan user). PCB utama versi PTH di `hardware/pcb-utama/` masih memakai
pin lama, jadi firmware sekarang **tidak cocok** dengan PCB versi PTH itu.

### Revisi 05/12 siang: SW1 + via H3 (audit `skrip/audit.py`)

Audit ulang sebelum cetak (permintaan user "pastikan semua jalur terverifikasi"):
- **SW1 diganti footprint MSK-12D19** (`ltm:SW_Slide_SPDT_Angled_MSK-12D19_P2.50mm`, file di
  `hardware/ltm-lib/ltm.pretty/`): saklar yang dibeli (MSK-12D19, 3 kaki) berjarak kaki **2,5 mm** (dikonfirmasi user;
  semua listing toko juga 2,5 mm), footprint lama CK OS102011MA1Q 2,0 mm + 2 lubang penahan. Footprint baru: 3 pad
  1,6 × 2,6 mm bor 0,9 (cincin 0,35, celah antar pad 0,9), tanpa lubang penahan, kaki 3 (NC) tetap bertembaga supaya
  ikut disolder untuk kekuatan. Baris kaki x 162,5 (0,5 mm lebih dekat ke tepi papan), pad 1 BAT+ y 139,55, pad 2 VBAT
  y 142,05 (sama seperti dulu), pad 3 y 144,55. Badan 9 × 3,5 mm dan tuas 3 mm di F.Fab = perkiraan dari listing
  (letak kaki di tengah tebal badan belum diukur); tuas kira-kira 2 mm keluar dari tepi papan. Saklar sebaiknya diberi
  lem di bawah badannya karena hanya bertumpu di 3 kaki.
- **Via VBAT (170,55; 124,16) dipindah ke (171,25; 120,9)**: dulu 2,17 mm dari pusat H3, jadi kawat via yang menonjol
  tertindih boss sasis (r 3,5, di bawah PCB) dan kaki rangka interface (r 3,25, di atas). Sekarang jalur F.Cu lurus
  dari via (171,25; 129,06) ke atas, lalu B.Cu ke U3.1. Jumlah via tetap 51.
- Hasil: DRC 0 error / 0 unconnected, ERC 0, netlist 32 dari 33 net sama persis (GND beda hanya di pad U2 11/16 yang
  sengaja dihapus), tembaga-tembaga beda net ≥ 0,7 mm, jalur ke tepi lubang tanpa tembaga ≥ 0,476 mm, tidak ada pad
  tertutup badan yang disambung di F.Cu, tidak ada via di courtyard komponen selain modul. Gerber + bor + render
  diekspor ulang (lubang 143 → 141). Skrip: `skrip/sw1_msk.py` (langkah `jalur`, `sw1`, `isi`, `pustaka`, satu proses
  per langkah), `skrip/audit.py`.
- Catatan perakitan tanpa PTH: D1 kaki 1 (+5V) dan Q1 kaki 3 (buzzer −) disambung **di F.Cu saja**, jadi wajib disolder
  dari atas; C2, D1 kaki 2, Q1 kaki 1/2 dari bawah. Ke-51 via diisi kawat dan disolder di kedua sisi.

Urutan perintah (dari `kerja/pcb-utama.kicad_pcb`, folder sementara `$O`, `$W` = path Windows-nya):
```bash
cp kerja/pcb-utama.kicad_{pcb,pro,dru} $O/; for r in R1 R2 R3 R4 R5; do "$KPY" skrip/r_smd.py $O/pcb-utama.kicad_pcb $r; done
# drc + ekspor + npth_pad_atas + npth_courtyard seperti "Melanjutkan" di bawah, lalu:
"$KPY" $A/npth_lubang.py $B $O/lubang.json
LUBANG=$W/lubang.json HOLE_CLR=0.45 CLR=0.7 BUANG_NET=AUX py -I -X utf8 $A/npth_siapkan.py eks0.json eks.json atas.json cy.json
py -u -I -X utf8 $A/x2_cari.py eks.json jalur.json 40 <pengaturan di bawah> VIA_COST=16
"$KPY" $A/npth_cincin.py $B 'R*' 'D*' 'Q*' C2
VIA_D=1.8 VIA_DRILL=0.8 POUR_LAPIS=B W_MIN=0.5 POUR_CLR=0.7 "$KPY" $A/x2_router.py pasang $B jalur.json   # lalu pour
# lalu: net AUX dilepas, R1 diputar 180° (pad 1 = VBAT), FPID R = Resistor_SMD:R_0805_2012Metric, via berjarak 1,0 mm
# digabung, skematik: footprint R diganti 0805
```

## Revisi 05/12 sore: ketentuan ELMECH PCB + via di bawah plastik header

Ketentuan tempat cetak (ELMECH PCB, info user): jalur >= 0,5; lubang >= 0,6; jarak antar jalur >= 0,35; **jarak polygon
>= 0,8**; PDF hitam (jalur) putih (latar) tanpa mirror; belum bisa through hole. Perubahan (`skrip/elmech.py`,
`skrip/geser_via.py`):
- Jarak pour GND 0,7 -> **0,8** (PCB utama dan board interface), diukur dari isi zona: terdekat 0,800.
- Via ENC_R_B pindah dari bawah plastik socket ESP32 (dekat posisi kaki 18/19) ke (203,25; 149,8); **J1 baterai geser
  2,5 mm ke kiri** (pad 1 BAT+ x 196,25) supaya via itu tidak di bawah badan J1.
- 4 via digeser 0,1–0,8 mm keluar dari tepi plastik header (+3V3, +5V, SDA dekat socket ESP32; GND dekat ujung header
  TB6612). Sisa: **via ML_P (186,65; 125,25) masih 0,55 mm di bawah tepi plastik header TB6612** (tidak ada ruang
  geser, jalur BUZ di atasnya): lepas plastik spacer header TB6612 (geser keluar sesudah kaki disolder ke modul) atau
  ratakan solderan via itu. Via ENC_L_A 0,01 mm (diabaikan).
- `audit.py` ditambah cek 6 (via di bawah plastik header modul, dari footprint pustaka asli termasuk kaki yang
  lubangnya dihapus) dan cek 7 (ketentuan ELMECH).
- DRC 0 error / 0 unconnected; 3 peringatan leher pour 0,486 < 0,5 (B.Cu, sekitar (156,6; 97,5) dan (197,1; 116)).
- **PDF cetak** `jadi/pdf-cetak/` (F_Cu, B_Cu; skala 1:1, A3, hitam-putih, tanpa mirror, lubang putih), Gerber dan
  render diekspor ulang. Board interface: tidak dicetak ulang, pakai board interface lama ber-PTH (revisi tanpa PTH dibatalkan 05/12, arsip di
  `arsip/hardware/board-interface-tanpa-pth/`).

## Percobaan 04/12 (sebelum R SMD, tidak konvergen)

Tempat cetak di Surabaya tidak bisa PTH (lubang tidak berlapis tembaga). Permintaan user: kaki THT yang tertutup badan
komponen hanya disambung di sisi solder (B.Cu, "opsi 1"), via sesedikit mungkin, via 1,8 / 0,8 mm = kawat yang
disolder di atas dan bawah, **via tidak boleh di bawah badan komponen / plastik header**, tetapi boleh di bawah badan
modul (ESP32 di socket, TB6612, MP1584) selama tidak di jalur pin (jawaban user 04/12). Area J6 + GPIO interface (SDA
21, SCL 22, BTN 34, AUX 35) tidak boleh diubah. **Board interface sudah selesai** (0 via, lihat
`hardware/board-interface/README.md`); folder ini hanya PCB utama.

**Status: router `x2_cari.py` tidak konvergen.** Lebih dari 10 percobaan, sisa tabrakan selalu ±20–40 rute:

| Percobaan | Pengaturan | Hasil terbaik |
|---|---|---|
| tata letak asli, semua net | LAPIS_K 2–8, VIA_COST 3–12 | 64–93 via, 31–37 tabrakan |
| kendali TB6612 diurutkan ulang (`remap.py`), via dilarang di semua courtyard | LAPIS_K 4/8, VIA_COST 4/8 | 21–48 via, 36–47 tabrakan |
| sama, tanpa GND (GND lewat pour) | LAPIS_K 4, VIA_COST 8 | 37 via, 20–23 tabrakan |
| + celah (`celah.py`) + D1 pindah, varian A (MUX tetap) / B (MUX dibalik, `muxbalik.py`) | VIA_COST 4/8 | 31–57 via, 30–39 tabrakan |
| + via boleh di bawah U1/U2/U3 | sama | A8: 31 via, 33 tabrakan (`hasil/`) |

**Penyebab** (bukan pengaturan router): dengan jalur 0,5 / jarak 0,7 tidak ada jalur yang muat di antara kaki 2,54 mm
(celah pad 0,84 < 1,9), di B.Cu maupun F.Cu (cincin tembaga THT tetap ada di F.Cu). Baris pin ESP32, TB6612, J2, J3,
J5, J6 jadi tembok; jalur hanya bisa lewat ujung baris. Simpul utama:
- **J6 (tetap) duduk di antara pin MUX ESP32 (pin 6–9) dan J5.** Lewat kiri J6 hanya muat 1–2 jalur (pad kanan U3 di
  x 190,45 ke J6.1 2,25 mm); lewat kanan J6 memotong AUX/BTN (pin 4/5 → J6.5/J6.6), dan celah J6–ESP32 (6,95 mm)
  tidak cukup untuk 2 via + 4 jalur.
- Kalau MUX turun ke dalam ESP32 lalu kembali ke J5 dari kanan, pin daya J5 (+5V, +3V3, GND di ujung kanan) terkurung
  di bawah berkas MUX; kalau J5 diputar, SIG yang terkurung.
- Bagian dalam ESP32 (antara dua baris pin) berisi TB6612 + R3/R4/R5/Q1/C2: keluar masuk hanya lewat ujung kiri/kanan;
  zona antena (x 219–226,5, y 124,85–143,95, tanpa jalur) menyempitkan jalan keluar kanan jadi ±4 mm.
- Encoder kanan, motor kanan, dan kabel motor (pin 1 dan 6 di ujung J2/J3) saling silang di jalur belakang.

## Isi folder

| Folder | Isi |
|---|---|
| `kerja/pcb-utama-sebelum-celah.kicad_pcb` | papan repo dikosongkan (`kosongkan.py`) + kendali TB6612 diurutkan ulang (`remap.py`) |
| `kerja/pcb-utama.kicad_pcb` | + celah: pad U1 1/10/18/19 (EN, IO27, TX, RX, tidak dipakai) dan U2 11/16 (GND, modul punya 3 GND) dihapus, D1 tegak di (175,5; 120,5–130,66) di bawah ujung USB ESP32 (`celah.py`) |
| `kerja/pcb-utama-muxb.kicad_pcb` | + urutan MUX dibalik: pin 6..9 = MUX_S0..S3 (`muxbalik.py`) |
| `kerja/pcb-utama.kicad_sch` | skematik dengan label kendali sisi ESP32 diurutkan ulang (`remap_sch.py`; netlist dicek: U1.28↔U2.1 … U1.22↔U2.7) |
| `hasil/` | ekspor router (`eks2_A/B.json`, sudah lewat `npth_siapkan.py`), hasil terbaik `j2_A8/B8.json`, log, gambar |
| `skrip/` | skrip di atas + `dump.py` (posisi, pad, courtyard) + `balik_j1.py` (J1 board interface dibalik ke sisi atas) |

**Pemetaan pin `kerja/` dan `jadi/` = firmware sejak 05/12.** `remap.py`: PWMA GPIO15, AIN2 GPIO2, AIN1 GPIO4, STBY
GPIO16, BIN1 GPIO17, BIN2 GPIO5, PWMB GPIO18 (STBY tetap LOW saat boot karena TB6612 punya pull-down internal).
`Pins.h`, sketch belajar Wi-Fi, dan Wokwi sudah memakai pin ini (keputusan user 05/12). PCB utama versi PTH di
`hardware/pcb-utama/` (dan skematiknya) masih memakai pin lama (PWMA 18, AIN1 5, AIN2 17, PWMB 16, BIN1 4, BIN2 15,
STBY 2); kalau versi PTH itu yang dipakai, `Pins.h` harus dikembalikan.

## Melanjutkan

```bash
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
A=hardware/tools/autoroute; P=hardware/pcb-utama/tanpa-pth; B=$P/kerja/pcb-utama.kicad_pcb; O=<folder sementara>
"$K" pcb drc --format json --severity-all -o $O/drc.json $B
W_MIN=0.5 POUR_CLR=0.7 "$KPY" $A/x2_router.py ekspor $B $O/drc.json $O/eks0.json
"$KPY" $A/npth_pad_atas.py $B $O/atas.json 'R*' 'D*' 'Q*' C2          # pad yang bisa disolder dari atas
"$KPY" $A/npth_courtyard.py $B $O/cy.json U1 U2 U3                    # larangan via, kecuali badan modul
py -I -X utf8 $A/npth_siapkan.py $O/eks0.json $O/eks.json $O/atas.json $O/cy.json
py -u -I -X utf8 $A/x2_cari.py $O/eks.json $O/jalur.json 40 W_MIN=0.5 CLR=0.7 CLR_AMAN=0.8 MARGIN=0.02 GESER=0.005 \
  VIA_D=1.8 LAPIS=*:B LEBAR_VBAT=0.8 LEBAR_BAT+=0.8 LEBAR_ML_P=0.6 LEBAR_ML_N=0.6 LEBAR_MR_P=0.6 LEBAR_MR_N=0.6 \
  RIWAYAT=1.0 BIAYA_B=1.0 PRES_NAIK=1.4 LAPIS_K=4 VIA_COST=8
py -I -X utf8 $A/x2_gambar.py $O/eks.json $O/jalur.json $O/gambar.png
# kalau 0 tabrakan: VIA_D=1.8 VIA_DRILL=0.8 POUR_LAPIS=B W_MIN=0.5 POUR_CLR=0.7 "$KPY" $A/x2_router.py pasang ...
```

**Jangan jalankan lebih dari 1–2 `x2_cari.py` sekaligus**: 4 proses paralel (04/12) menghabiskan RAM, pagefile
Windows membesar sampai 27 GB, dan disk C: penuh (pagefile baru menyusut sesudah restart).

## Pilihan yang ditawarkan ke user (04/12; dijawab: R jadi SMD di bawah → `jadi/`)

1. Cetak PCB utama repo (sudah DRC 0, dengan PTH) di tempat cetak yang bisa PTH (mis. JLCPCB, ±1 minggu); board
   interface tetap dicetak di Surabaya.
2. PCB utama dirakit di PCB lubang (protoboard) dengan kabel; isinya hanya modul + konektor.
3. Tata ulang manual versi tanpa PTH (beberapa jam, kemungkinan tetap ±10–15 kawat jumper). Arah yang sudah
   terlihat: pindahkan R3/R4/Q1 (buzzer), R5, C2 keluar dari dalam ESP32; tentukan dulu topologi berkas MUX
   (J5 mungkin perlu pindah/diputar, pin MUX boleh diurutkan ulang di firmware) sebelum router dijalankan.
