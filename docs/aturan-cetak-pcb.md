# Aturan cetak PCB (dari tempat cetak, 21/10/2026)

## Aturan terbaru 20/11/2026 (LFM X1: PCB utama, PCB sensor, board interface)

Info user 20/11: **lebar jalur minimal 0,5 mm, clearance 0,7 mm**. Menggantikan angka 0,3 / 0,3 di bawah untuk
ketiga PCB jalur utama PjBL. Lubang ikut SPECTRA (bor 0,7, pad via 1,3). LFM X2 belum diubah (masih 0,3).

| Isian KiCad (Board Setup → Constraints / Net Classes) | Nilai |
|---|---|
| Minimum track width, minimum connection width | 0,5 mm |
| Minimum clearance | 0,7 mm (PCB utama: 0,3 di Constraints supaya aturan pad pemasang SW1 berlaku, 0,7 lewat net class) |
| Net class Default dan Power: clearance | 0,7 mm |
| Lebar jalur | sinyal/GND/+3V3 0,5; +5V 0,6; keluaran motor 0,6; VBAT/BAT+ 0,8 (PCB utama) |
| Via | 1,3 / 0,7 mm; minimum through hole 0,7, minimum via diameter 1,2 |
| GND pour | clearance 0,7, tebal minimum 0,5, thermal gap 0,5 / jari 0,5 |

Akibat aturan ini, sebuah jalur 0,5 mm butuh celah 1,9 mm di antara dua rintangan. GND tidak cukup lewat pour (pad
GND terkurung jalur sinyal dan pour tidak bisa masuk), jadi GND dirouting sebagai jalur biasa dan pour hanya
tambahan. Rincian perubahan tiap papan ada di `docs/logbook/logbook-utama.md` (20/11).

## Aturan 21/10/2026

Sumber: gambar "Standard Spesification Product" + "Harap diperhatikan" dari tempat cetak, ditambah pesan
perubahan dari mereka: **tebal jalur minimal 0,3 mm, jarak ke ground minimal 0,5 mm**. Menggantikan asumsi lama
13/10 (jalur 0,8 mm, jarak 0,5 mm, via 1,6/0,8).

## Batas dari tempat cetak

| Item | Batas |
|---|---|
| Tebal jalur | min 0,3 mm (perubahan terbaru; standar lama 0,254 mm / 10 mil) |
| Jarak jalur ke jalur / jalur ke pad (beda net) | min 0,254 mm (10 mil) |
| Jarak ke ground pour | min 0,5 mm (perubahan terbaru; standar lama 0,3 mm) |
| Lubang via / bor terkecil | lubang 0,6 mm, pad 1,0 mm; untuk 2 layer di gambar: lubang 0,61 mm, diameter 1,27 mm |
| Lubang slot (memanjang) | min 1 mm, pad 1,5 mm |
| Garis silkscreen | min 0,203 mm (8 mil) |
| Solder mask expansion | 0,1016 mm (4 mil) |
| Thermal relief (sambungan pad ke pour) | jari-jari 0,254 mm, celah 0,254 mm (dipakai 0,3 dan 0,5 karena aturan baru) |

Tempat cetak tidak memberi garansi kalau desain di bawah batas ini (short / jalur putus).

## SPECTRA pcb (WhatsApp 0877-2211-2221, jawaban chat 17/11/2026)

Ditanyakan user untuk LFM X2 (konektor USB-C 16 pin). Katalog WhatsApp mereka ("Spesifikasi Pcb", "Standar Pembuatan
PCB", "Price List & Cara Hitung Harga PCB") belum terbaca di sini (perlu login WhatsApp).

| Item | Jawaban SPECTRA |
|---|---|
| Pad lubang (via / PTH) | pad min **1,2 mm**, lubang min **0,7 mm** (lebih besar dari angka 21/10: 0,6) |
| Slot | lebar min **1 mm** |
| Jarak jalur ke jalur, jalur ke lubang | **0,3 mm** aman; 0,254 mm batas mentok dan kadang tetap short |
| Di bawah 0,3 mm | boleh dicetak, risiko pemesan ("kalau short dikerik pakai cutter") |
| Cek desain + hitung harga | hanya 1 kali; kirim file kalau desain sudah final |

Dipakai di LFM X2 (17/11): semua via bor 0,7 / pad 1,3, kaki pelindung USB-C slot 1,0 / pad 1,5, pasak USB-C 0,7,
DRC `min_through_hole_diameter` 0,7 dan `min_via_diameter` 1,2 di keempat `.kicad_pro`. Celah pad USB-C 0,2 mm
dibiarkan (keputusan user: terima risiko). PCB jalur utama PjBL (`pcb-utama` 17 via, `sensor-garis` 52 via) masih
via bor 0,6, belum diubah.

## Cara cepat: impor template

Semua isian di bawah sudah disimpan di `hardware/aturan-cetak-template/` (`aturan-cetak.kicad_pcb`, `.kicad_pro`,
`.kicad_dru`). Di PCB Editor: **File → Board Setup → Import Settings from Another Board…** → pilih
`aturan-cetak.kicad_pcb` → centang semua → Import → OK. Template ini dibuat tanpa KiCad (tidak bisa dibuka di
lingkungan pembuatnya); kalau impor gagal atau ada isian yang tidak ikut, isi manual sesuai tabel di bawah.

## Isian KiCad (Board Setup)

**Design Rules → Constraints**

| Isian | Nilai |
|---|---|
| Minimum clearance | 0,3 mm |
| Minimum track width | 0,3 mm |
| Minimum connection width | 0,3 mm |
| Minimum annular width | 0,2 mm |
| Minimum via diameter | 1,0 mm |
| Minimum through hole | 0,6 mm |
| Copper to hole clearance | 0,25 mm |
| Copper to edge clearance | 0,5 mm |
| Hole to hole clearance | 0,5 mm |
| Minimum text height / thickness | 0,8 / 0,15 mm (footprint pustaka KiCad memakai 0,15) |

Batas di atas = batas tempat cetak (dengan sedikit cadangan). Ukuran via sehari-hari diatur di net class (1,3 / 0,6).

**Design Rules → Pre-defined Sizes**: track 0,3 / 0,5 / 1,2 mm; via 1,3 / 0,6 mm.

**Design Rules → Net Classes**

| Kelas | Lebar jalur | Clearance | Via | Pola net |
|---|---|---|---|---|
| Default | 0,3 mm | 0,3 mm | 1,3 / 0,6 | sinyal (S1–S12, MUX_S0–S3, MUX_SIG, I2C, tombol, encoder) |
| Daya | 0,5 mm | 0,3 mm | 1,3 / 0,6 | `+5V`, `+3V3`, `GND` (LED 12 QRE ±190 mA) |
| Daya besar | 1,2 mm | 0,3 mm | 1,3 / 0,6 | `VBAT`, `/VBAT`; tambahkan sendiri net keluaran motor TB6612 di PCB utama (puncak 2–3 A) |

Net dari simbol daya (`+5V`, `GND`) tidak berawalan `/`; net dari label lokal berawalan `/` (misalnya `/S1`).

**Custom Rules** (`.kicad_dru`): jarak tembaga ke ground pour minimal 0,5 mm.

**Zona ground (pour)**, isi di properti tiap zone: clearance 0,5 mm, minimum width 0,3 mm, thermal relief gap
0,5 mm, spoke width 0,3 mm, Remove islands.

**Text & Graphics → Defaults**: garis silkscreen 0,2 mm, teks tinggi 1,0 mm, tebal 0,2 mm.

**Board Stackup**: 2 lapis tembaga, tebal 1,6 mm; **Solder Mask/Paste**: solder mask expansion 0,1 mm.

## Dampak ke desain

- **IC mux CD74HC4067 SOIC-24 aman**: celah antar pad SOIC 0,67 mm (> 0,3), jalur 0,3 mm dari pad bersebelahan
  berjarak 0,97 mm. Jalur tidak bisa lewat di antara dua pad SOIC (butuh 0,3 + 2 × 0,3 = 0,9 mm), dan memang tidak perlu.
- **SSOP (kaki 0,65 mm) tetap jangan**: celah antar pad ±0,25 mm, di bawah batas 0,254 mm. Driver TB6612 tetap modul.
- `hardware/tools/gen_pcb.py` (konstanta `FAB`) masih memakai aturan lama 0,8 mm; generator itu juga belum ikut
  keputusan sensor terbaru.
