# PCB sensor THT: spesifikasi kerja (14/12/2026)

Acuan bersama untuk skematik, layout, dan mekanik. Latar belakang: `docs/handover-pcb-sensor-tht.md`.

## Keputusan user

| Hal | Keputusan |
|---|---|
| Sensor | 12 pasang LED superbright 3 mm + fototransistor 3 mm lensa bening, badan di sisi BAWAH menghadap lantai |
| Bentuk | busur landai, lebar 120 mm, sensor tepi mundur ±12 mm (dipilih 14/12) |
| Mux | IC CD74HC4067M SOIC-24W di sisi ATAS (dipilih 14/12) |
| J1 | JST XH 8 tegak dari atas, kaki disolder di B.Cu, **8 via** ke F.Cu |
| Cetak | Shelter PCB Surabaya, **tanpa PTH**, via sesedikit mungkin. Aturan resminya belum diketahui |
| Aturan sementara | jalur ≥ 0,6 (utamakan 0,8; daya ≥ 1,0), jarak ≥ 0,6, pour ≥ 0,8, lubang ≥ 0,8, via 1,8/0,8 |

## Komponen dan net

Indeks i = 1..12 = S1..S12, kiri ke kanan dilihat dari atas/belakang robot.

| Ref | Nilai | Kaki → net | Footprint (pustaka lokal `sensor-tht.pretty`, nama pustaka `sensor-tht`) |
|---|---|---|---|
| D1..D12 | LED putih 3mm | 1 (K, kaki pendek, sisi rata) → GND; 2 (A) → `LED_Ai` | `LED_3mm_bawah` |
| Q1..Q12 | PT204-6C | 1 (C, kaki pendek, sisi rata) → `Si`; 2 (E, kaki panjang) → GND | `PT_3mm_bawah` |
| R1..R12 | 150 | 1 → +5V; 2 → `LED_Ai` | `R_P7.62_atas` |
| R13..R24 | 22k | 1 → +3V3; 2 → `S(i)` (R13 = S1 … R24 = S12) | `R_P10.16_atas` |
| U1 | CD74HC4067M | 1 COM `MUX_SIG`; 2..7 = I7..I2 = S6..S1; 8, 9 NC; 10 `MUX_S0`; 11 `MUX_S1`; 12 GND; 13 `MUX_S3`; 14 `MUX_S2`; 15 E̅ GND; 16, 17 NC; 18..23 = I13..I8 = S12..S7; 24 +3V3 | `SOIC-24W_atas` |
| C1 | 100n | 1 → +3V3; 2 → GND | `C_P2.50_atas` |
| J1 | JST XH 8 | 1 +5V, 2 +3V3, 3 GND, 4 MUX_S3, 5 MUX_S2, 6 MUX_S1, 7 MUX_S0, 8 MUX_SIG | `JST_XH_B8B_atas` |
| H1, H2 | M3 | tanpa net, board only + exclude from BOM | `Lubang_M3` |

S1–S12 = kanal I2–I13, sama dengan PCB lama (`MUX_FIRST_CHANNEL` tetap 2). Gelap = angka besar (pull-up ke +3V3).

## Geometri

KiCad X = 200 + x robot, Y = 180,55 − y robot (mm, Y ke bawah). Y0 = 40,0 = garis tengah rel +5V di x = 0.

- Lengkung `s(x) = 122,16 − sqrt(122,16² − x²)` (0 di tengah, 12,0 di x = ±52,8).
- Fototransistor: x = ±4,8; ±14,4; ±24,0; ±33,6; ±43,2; ±52,8 (jarak 9,6), Y = Y0 + s(x) + 13,4 (tengah Y 53,5 = y robot 127,1; PCB lama 126,3).
- LED: x sama, Y = Y0 + s(x) + 8,0 (5,4 mm di depan fototransistor).
- Outline: tepi depan Y = Y0 + s(x) − 2,2 untuk |x| ≤ 59,8; tepi belakang pita Y 71,8; tangkai |x| ≤ 14 sampai Y 87;
  tab |x| ≤ 9 sampai Y 100,5.
- H1/H2 M3 di (±4,75; 95,0) dan J1 (kaki 1 di x +8,75, Y 83,06, kaki 8 di kiri) **sama dengan PCB lama**.

## Susunan jalur (satu sisi, tanpa persilangan)

Dari depan ke belakang di F.Cu: rel +5V, rel +3V3, rel GND, LED, fototransistor, jalur S ke mux. R 150 melompati rel
+3V3 dan GND, R 22k melompati rel GND. +3V3 turun ke kaki 24 mux lewat celah antara sensor 6 dan 7. GND memutar lewat
kedua ujung busur ke belakang. B.Cu hanya berisi 8 jalur dari J1 ke 8 via.
