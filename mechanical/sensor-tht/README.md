# Pemasangan PCB sensor THT di sasis lama (14/12/2026)

Sasis **tidak dicetak ulang**. PCB baru (LED + fototransistor 3 mm di sisi bawah, `hardware/sensor-tht/`) dipasang
**menempel di bawah hidung sasis, tanpa spacer**, dengan **skid baru** yang lebih tinggi. Skid lama (4,8 mm) dan spacer lama
(3,6 mm) tidak boleh dipakai: ujung LED akan 1 mm di bawah lantai.

![tampak samping](tampak-samping.png)

Susunan dari atas: kepala baut M3 x 10 (baut lama) → hidung sasis 2 mm → PCB 1,6 mm → skid (mur M3 tertanam). Panjang
minimum baut 6,2 mm; M3 x 10 masuk 6,4 mm ke skid (lubang 7,2 mm). **Jangan M3 x 12** (mentok).

## Yang dicetak

`py mechanical/sensor-tht/gen_sensor_tht.py` (tanpa KiCad) membuat `stl/`, sudah di posisi cetak, tanpa support, tertutup.
PETG/PLA, lapisan 0,2, 4 dinding.

| STL | Ukuran (mm) | Penanda (sisi depan) | Robot | Ujung LED ke lantai | Ujung fototransistor |
|---|---|---|---|---|---|
| `tht_skid_A_9p4mm` | 17 x 9 x 9,4 | 1 alur | rata | 3,9–4,2 | 3,9–4,2 |
| **`tht_skid_B_10p4mm`** (mulai dari ini) | 17 x 9 x 10,4 | 2 alur | hidung naik 0,7° | **5,3–5,8** | **5,2–5,7** |
| `tht_skid_C_11p4mm` | 17 x 9 x 11,4 | 3 alur | hidung naik 1,3° | 6,7–7,3 | 6,6–7,2 |
| `tht_ganjal_0p6mm` (opsional) | 17 x 9 x 0,6 | – | – | +0,9 | +0,9 |

Rentang = tinggi LED 5,2–5,5 mm + beda sensor tengah/tepi. Ganjal dipasang di antara skid dan PCB. Skid naik 1 mm =
jarak lensa naik 1,5 mm, karena sensor ada 45 mm di depan skid.

## Kenapa kasus "sasis lama" dan "z 11–13" sama

STL sasis tidak berubah sejak 11/12 (volume dan luas permukaan sama). Yang membedakan hanya tumpukan di bawah hidung:
dengan ban Ø36 robot rata kalau tumpukan 11 mm; sekarang 4,8 + 1,6 + 3,6 = 10 mm → hidung turun 0,7°. Skid baru
menentukan tumpukan itu, jadi tabel di atas berlaku untuk sasis yang sudah tercetak.

Jarak ujung lensa (tinggi LED 5,35) untuk muka bawah hidung setinggi S di H1/H2:

| Cara pasang | z bawah PCB saat rata | S = 10 (miring sekarang) | S = 11 (rata, z 11–13) | S = 12 | S = 13 |
|---|---|---|---|---|---|
| **(a) bawah hidung, tanpa spacer** | 9,4 | 2,5–2,7 | 4,05 | 5,4–5,6 | 6,8–7,2 |
| (a) + spacer 1,0 | 8,4 | 1,5–1,7 | 3,05 | 4,4–4,6 | – |
| (c) bawah hidung + spacer lama 3,6 | 5,8 | −1,1…−0,9 | 0,45 | – | – |
| (b1) atas hidung, di atas bibir depan | 15,5 | 8,6–8,8 | 10,15 | – | – |
| (b2) atas hidung, bibir depan dipotong | 13,0 | 6,1–6,3 | 7,65 | – | – |

- (b1) ditolak: tab menabrak PCB utama (33 mm², tumpang 1,1 mm) dan tangkai menabrak dinding kantong pemberat.
- (b2) tingginya cocok, tapi bibir hidung harus dipotong 18 mm (pengaku hilang) dan tangkai PCB dipersempit ke ±13,3.
- Dengan FR4 1,2 mm dan skid yang sama: A 3,9 / B 5,3 / C 6,6–6,9 (baut yang sama).

## Cek tabrakan (PCB dari `sensor-tht.kicad_pcb` 14/12)

0 tabrakan terhadap sasis, kantong pemberat, PCB utama + kaki THT, baut, dan ban. Celah: J1 + steker ke hidung 1,6 dan ke
kantong pemberat 2,1; PCB ke "telinga" sasis 7,2; PCB ke ban 70; skid ke kaki J1 6,4, ke fototransistor 35, ke LED 40;
kaki J1 ke lantai 8 (skid B). Kabel sensor tidak dicek (steker J1 naik ±5 mm, jalurnya jadi lebih pendek).

Larangan untuk layout (sekarang sudah dipenuhi): sisi atas tanpa komponen/solder/via di Y ≥ 87 (tertutup hidung) dan di
|x| ≥ 13,3 untuk Y ≥ 79; sisi bawah tanpa solder di Y ≥ 90 (tapak skid).

Robot baru: panjang **219 mm**, lebar **120 mm** (PCB, dulu ban 117), tinggi 53 mm (dengan OLED) → di dalam 250 x 200 x 100.

## Massa

Dihitung: luas papan 41,3 cm² (lama 22,7), volume skid. **Asumsi** (belum ditimbang): FR4 1,85 g/cm³, tembaga 60 %, berat
tiap komponen (konstanta `KOMP_BARU` / `KOMP_LAMA`), semua angka model v19.

| | PCB + komponen | Model v19 penuh* | Tanpa OLED/board interface/caster** | + 4 mur M8** |
|---|---|---|---|---|
| PCB lama | 10,7 g (7,6 + 3,1) | 336 g | 315 g | 335 g |
| PCB baru FR4 1,6 | 23,2 g (13,0 + 10,2) | **351 g** | **329 g** | 349 g |
| PCB baru FR4 1,2 | 20,1 g (9,9 + 10,2) | 348 g | 326 g | 346 g |

\* masih memuat OLED + board interface 14 g dan ball caster 8 g. \*\* keadaan menurut `docs/handover.md` (OLED dibuang 13/12,
tumpuan = skid). Beban di skid menurut model: PCB baru 1,6 ±5,5 % (hidung terangkat di atas ±2,4 m/s²), dengan 4 mur M8
±11,6 %. Robot perlu ditimbang.

## Belum pasti

- Tinggi LED/fototransistor 5,2–5,5 mm dan badannya rapat ke PCB. Kalau kaki diberi jarak, ujungnya turun sebesar itu.
- Jarak lensa terbaik belum diketahui: coba B, lalu A dan C; kalibrasi ulang tiap ganti skid.
- Hidung sasis hasil cetak dianggap rata. Sesudah dipasang, ukur jarak ujung LED ke lantai di S1, S6, S12.
- Layout bisa masih berubah: jalankan ulang skrip (membaca `sensor-tht.kicad_pcb`, atau SPEC kalau berkas itu tidak ada).
