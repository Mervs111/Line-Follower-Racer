# Checklist pengambilan data + pengujian LFM X1 (14/12/2026)

Versi isian (spreadsheet, kolom hasil, status, rumus robot vs simulator):
https://claude.ai/artifact/Buf3U2BRVZcPco8Ak12ip6 (privat sampai dibagikan dari menu Share). Berkas ini salinan
teksnya untuk repo; hasil ukur diisi di spreadsheet, lalu angka yang sudah pasti dipindah ke `RobotConfig.h` /
NVS robot / tab Model robot simulator.

Urutan kerja: data F (firmware) dulu, karena encoder, jarak, dan sudut baru benar sesudah F1–F6 dipasang; lalu
uji 1–34; data S (model simulator) bisa diambil bersamaan; terakhir bandingkan robot dengan simulator di
lintasan uji lakban. Perintah serial/konsol lengkap di `docs/firmware-uji.md`.

## A. Data yang harus diukur

Bagian F masuk firmware, S masuk tab **Model robot** di simulator (`simulasi/simulator-web/`), R untuk syarat
lomba dan laporan.

| No | Data | Satuan | Nilai sekarang | Cara ambil | Dipakai untuk |
|---|---|---|---|---|---|
| F1 | Arah motor kiri & kanan | maju / mundur | **14/12: kanan benar, kiri terbalik → kiri true**, kanan false (MOTOR_L/R_INVERT) | Roda diangkat, perintah "m 100 100": kedua roda harus berputar maju. Roda yang mundur: balik flag-nya. | RobotConfig.h |
| F2 | Arah encoder kiri & kanan | naik / turun | kiri false, kanan true (ENC_L/R_INVERT) | Sesudah F1. "enc" lalu "m 100 100": kedua angka harus naik. Yang turun: balik flag-nya. | RobotConfig.h |
| F3 | Urutan sensor | normal / terbalik | normal (SENSOR_REVERSED false) | "raw", geser garis dari kiri ke kanan robot: S1 harus bereaksi duluan. | RobotConfig.h |
| F4 | Hitungan encoder per putaran roda | hitungan | 840 (PPR 7 asumsi × gear 30 × 4) | Tandai roda, "enc 0", putar roda 10 putaran dengan tangan, baca "enc", bagi 10. PPR = hasil ÷ 120. | RobotConfig.h ENCODER_PPR |
| F5 | Diameter roda efektif | mm | 36 | Sesudah F4. "enc 0", dorong robot lurus 1000 mm di samping meteran, baca jarak. Diameter = 36 × 1000 ÷ jarak terbaca. | RobotConfig.h WHEEL_DIAMETER_MM |
| F6 | Jarak tengah roda kiri-kanan | mm | 98 | Sesudah F5. "enc 0", putar robot tepat 1 putaran (360°) di tempat dengan tangan, baca sudut. Jarak = 98 × sudut terbaca ÷ 360. | RobotConfig.h WHEEL_TRACK_MM |
| F7 | Koreksi baca baterai | × | 1 | Ukur baterai dengan multimeter dan "bat" bersamaan. Koreksi = V multimeter ÷ V terbaca. | RobotConfig.h VBAT_TRIM |
| F8 | Lama ayunan kalibrasi | ms | 150 | "cal 3000 putar" di atas garis: semua sensor harus sempat melewati garis dan lantai. Ayunan kurang: naikkan. | RobotConfig.h CAL_SWING_MS |
| F9 | Kp / Kd / kecepatan ikut garis | - | 0,07 / 3,5 / 120 | Tuning di lintasan uji (docs/firmware-uji.md bagian 4), lalu "simpan". | NVS robot + blok "atur PID" di simulator |
| F10 | Batas percepatan | mm/s² | 800 | "spd 200", "jalan" dengan "acc" 800, 1200, 1600, ...: nilai terkecil yang membuat hidung terangkat × 0,8, lalu "simpan". Rekam video dari samping. | NVS robot + blok "batas percepatan" |
| F11 | Koreksi titik belok | mm | 0 | "indeks simpang berhenti" di simpang T lintasan uji: ukur poros roda ke tengah garis melintang (+ = berhenti sebelum tengah). | RobotConfig.h APPROACH_OFFSET_MM |
| S1 | Kecepatan robot pada PWM 100 | mm/s | 266 (model) | Lantai lurus, "enc 0", "m 100 100 2000", baca jarak "enc". Kecepatan ≈ jarak ÷ 2 s. | Simulator: cek kurva PWM-kecepatan |
| S2 | Kecepatan robot pada PWM 150 | mm/s | 445 (model) | Sama dengan S1, "m 150 150 2000". | Simulator: cek kurva PWM-kecepatan |
| S3 | Kecepatan robot pada PWM 200 | mm/s | 623 (model) | Sama dengan S1, "m 200 200 2000". | Simulator: cek kurva PWM-kecepatan |
| S4 | Kecepatan robot pada PWM 255 | mm/s | 820 (model) | Sama dengan S1, "m 255 255 1500" (perlu lantai ±1,5 m). | Simulator: Kecepatan roda maks pada 6 V |
| S5 | PWM terkecil robot mulai bergerak | PWM | 26 (model 0,6 V) | "m 20 20", naikkan 5 tiap kali sampai robot bergerak di lantai. Tegangan = PWM × 6 ÷ 255. | Simulator: Tegangan mulai berputar |
| S6 | Roda kanan ÷ kiri pada PWM sama | × | 1 | "enc 0", "m 150 150 2000", lalu "enc": hitungan kanan ÷ kiri. | Simulator: Roda kanan ÷ kiri |
| S7 | Waktu naik motor (63%) | ms | 40 | Opsional. Video HP slow-motion (240 fps) saat "m 255 255 1000" dari diam: waktu sampai ±63% kecepatan akhir. | Simulator: Waktu naik motor |
| S8 | ADC lantai putih / garis hitam | 0–4095 | 300 / 3300 | Di banner atau lantai uji: "cal", lalu "calshow". Rata-rata baris min = putih, rata-rata baris max = hitam. | Simulator: ADC lantai putih, ADC garis hitam |
| S9 | Derau ADC | simpangan | 15 | "raw" diam di atas putih 5 detik: (terbesar − terkecil) ÷ 4 tiap sensor, ambil rata-rata. | Simulator: Derau ADC |
| S10 | Tegangan baterai saat uji | V | 7,6 | "bat" sebelum tiap sesi uji. | Simulator: Tegangan baterai |
| R1 | Massa robot lengkap | g | ±336 (perkiraan desain) | Timbang lengkap dengan baterai. Batas guidebook butir C: 350 g. | Syarat lomba + laporan |
| R2 | Ukuran robot P × L × T | mm | 206,6 × 117 × 52,4 | Penggaris / jangka sorong, bagian terluar. Batas: 250 × 200 × 100. | Syarat lomba + laporan |
| R3 | Tinggi sensor dari lantai | mm | ±2,6–2,8 | Jangka sorong atau tumpukan kertas di bawah PCB sensor, depan dan samping. | Kalibrasi + laporan |
| R4 | Ukuran arena asli | mm | perkiraan dari gambar guidebook: lajur x 481 / 2528, melintang y 1200 / 2062 / 2830 | Dari banner asli (technical meeting) atau foto berskala. Ganti angka di simulator (dunia.js, fungsi iarc). | Simulator + rute lomba |
| R5 | Lingkaran / hexagon terbaca terang atau gelap | terang / gelap | dianggap terang (garis terputus) | "raw" dengan sensor di atas lingkaran biru, merah, dan hexagon kuning. | Simulator + rute lomba |
| R6 | Lama pakai baterai | jam | 3,1–6,0 (perhitungan) | Catat "bat" tiap 10 menit selama uji sampai peringatan lemah (6,8 V). | Laporan |

## B. Pengujian

Kolom "Lulus" dan hasil diisi di spreadsheet.

| No | Tahap | Uji | Kriteria lulus | Cara uji |
|---|---|---|---|---|
| 1 | M0 | Upload lewat USB | Upload berhasil, serial menulis hotspot "LFM-X1" dan http://192.168.4.1 | cd firmware, "pio run -t upload", "pio device monitor" |
| 2 | M0 | info dan buzzer | "info" menampilkan versi; "beep 500" berbunyi 0,5 s | Ketik "info", "beep 500" |
| 3 | Wi-Fi | Halaman kontrol | Laptop tersambung ke LFM-X1, http://192.168.4.1 terbuka, status "tersambung", sensor bergerak | Sandi hotspot di docs/firmware-uji.md bagian 8 |
| 4 | Wi-Fi | STOP | Tombol STOP / Spasi menghentikan motor seketika | Roda diangkat, tahan W di kemudi manual, tekan Spasi |
| 5 | M1 | Motor maju | "m 100 100": kedua roda maju 1,5 s | Roda diangkat (data F1) |
| 6 | M1 | Motor putar | "m 100 -100": roda kiri maju, kanan mundur | Roda diangkat |
| 7 | M2 | Sensor mentah | 12 angka; putih kecil, hitam besar; S1 bereaksi duluan saat garis digeser dari kiri | "raw" (data F3) |
| 8 | M3 | Kalibrasi dengan tangan | Log "Kalibrasi berhasil" + tabel min/max | "cal", geser robot melintasi garis selama 3 s |
| 9 | M3 | Kalibrasi berayun | Berhasil tanpa disentuh | "cal 3000 putar" di atas garis (data F8) |
| 10 | M3 | Posisi garis | ±0 saat garis di tengah, + saat garis di kanan robot | "pos" |
| 11 | M3 | Cabang | "<KIRI" / "KANAN>" muncul di simpang T | "pos" dengan robot di simpang T lintasan uji |
| 12 | M3 | Kalibrasi tersimpan | Sesudah robot dimatikan lalu dinyalakan, "info" menulis kalibrasi ada | Matikan, nyalakan, "info" |
| 13 | M4 | Ikut garis lurus | 1 m tanpa lepas garis | "jalan" di lintasan uji lakban |
| 14 | M4 | Tuning PID | Tidak berayun di lurus, tidak lepas di belokan; nilai tetap sesudah restart | docs/firmware-uji.md bagian 4, lalu "simpan" (data F9) |
| 15 | M4 | Hidung tidak terangkat | Saat start "spd 200" sensor tetap menempel lantai | Video dari samping (data F10) |
| 16 | M5 | Encoder naik | Kedua angka naik saat roda maju | "enc" lalu "m 100 100" (data F2) |
| 17 | M5 | Jarak encoder | Dorong 1000 mm: terbaca 1000 ± 10 mm | Sesudah data F4, F5 dipasang di RobotConfig.h |
| 18 | M5 | Sudut encoder | Putar 360°: terbaca 360 ± 5° | Sesudah data F6 |
| 19 | M5 | Baterai | "bat" sama dengan multimeter ± 0,1 V | Sesudah data F7 |
| 20 | Gerak | Maju terukur | "maju 300": 300 ± 10 mm dan lurus | Meteran di lantai |
| 21 | Gerak | Putar terukur | "putar 90": 90 ± 5° | Garis siku di lantai |
| 22 | Gerak | Belok ke garis | "belok kiri": berhenti dengan garis di tengah sensor | Robot di simpang T |
| 23 | Gerak | Berhenti di simpang | "indeks simpang berhenti": poros roda di tengah garis melintang ± 15 mm | Lintasan uji (data F11) |
| 24 | Gerak | Belok di simpang | "indeks simpang kiri": belok lalu ikuti lengan kiri 80 mm | Lintasan uji |
| 25 | Program blok | Kirim dari simulator | Log robot "program disimpan: N perintah" | Simulator tab Kirim ke robot, atau salin teks ke panel Program blok di halaman robot |
| 26 | Program blok | Program salah ditolak | "program salah di baris N", program lama tetap tersimpan | Kirim teks dengan satu baris salah, mis. "maju" tanpa angka |
| 27 | Program blok | Jalankan | Robot menjalankan program, log "program selesai dalam ... s" | Tombol Jalankan program (hitung mundur 3 s) atau "prog jalan" |
| 28 | Program blok | STOP membatalkan | STOP menghentikan program di tengah langkah | Tekan STOP saat robot mengikuti garis |
| 29 | Program blok | Tetap tersimpan | Sesudah restart, "prog" menampilkan program yang sama | Matikan, nyalakan, "prog" |
| 30 | Sim vs robot | 4 program lintasan uji | Semua percobaan "lulus" di sheet Robot vs simulator | Sheet Robot vs simulator |
| 31 | Wi-Fi | Upload lewat Wi-Fi | "pio run -e x1_ota -t upload" berhasil, robot restart sendiri | Laptop di hotspot LFM-X1, robot diam |
| 32 | Lomba | Mulai tanpa laptop | Program bisa dimulai tanpa laptop saat Wi-Fi mati (Belum ada caranya: board interface dilepas 13/12. Perlu tombol start (usulan: tombol BOOT GPIO0), keputusan tim.) | Tunggu keputusan tombol start |
| 33 | Lomba | Wi-Fi mati | "wifi off", robot tetap bisa dijalankan dan tidak memancarkan hotspot | Konsol web / serial |
| 34 | Lomba | Massa dan ukuran | ≤ 350 g dan ≤ 250 × 200 × 100 mm | Data ukur R1, R2 |

## C. Robot vs simulator (lintasan uji lakban)

Lintasan di lantai/banner, sama persis dengan lintasan "Lintasan uji lakban (lurus + T)" di simulator:

```
   ←──────────── 800 mm ────────────→
   ━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━   simpang T: garis melintang, tengahnya di ujung garis lurus
                   ┃
                   ┃   lakban hitam lebar 2 cm (sama dengan arena), lurus 1650 mm
                   ┃
                   ┃
                 [robot]   start: poros roda 100 mm dari ujung bawah garis,
                   ┃       robot menghadap T, garis di tengah sensor
                   ╹   ujung bawah garis
```

Program uji (sama dengan "Pakai contoh" di simulator; tempel ke panel **Program blok** di halaman robot):

| Program | Teks | Ukur di robot | Sim (model bawaan 14/12) |
|---|---|---|---|
| Ikuti garis 1 m lalu berhenti | `pid 0.07 3.5` / `ikuti 120 1000` / `berhenti` | waktu, jarak start → poros roda | 3,37 s, 1000 mm |
| Sampai simpang T lalu berhenti | `pid 0.07 3.5` / `indeks simpang berhenti 120 0` | waktu, poros roda ke tengah T (+ = sebelum) | 5,18 s, 0 mm |
| Belok kiri di T, ikuti 250 mm | `pid 0.07 3.5` / `indeks simpang kiri 120 250` / `berhenti` | waktu, poros roda ke tengah T | 6,75 s, 251 mm |
| Maju 500 mm lalu putar 180° | `maju 500 120` / `putar 180 90` | waktu, jarak start → poros roda | 2,58 s, 513 mm |

(`/` = ganti baris.) Tiap program 3 percobaan. Waktu robot = angka di log "program selesai dalam ... s"
(dihitung firmware, jadi tidak perlu stopwatch). Kalau nilai Kp/Kd sudah dituning (data F9), ganti baris
`pid` di **kedua** tempat.

Usulan batas lulus (sepakati dulu dengan dosen pembimbing): selisih waktu ≤ 15% dan selisih ukuran akhir ≤ 30 mm,
robot menyelesaikan program. Spreadsheet menghitung selisih dan "lulus/belum" otomatis; jumlah lulus dari 12
percobaan bisa dipakai sebagai ukuran keberhasilan "program blok di simulator berjalan sama di robot".

Kalau banyak yang belum lulus: isi data S1–S10 di tab Model robot simulator, jalankan ulang, perbarui kolom
waktu/ukuran sim, lalu bandingkan lagi. Selisih waktu yang tetap besar sesudah itu = model motor perlu diperbaiki
(catat di `docs/rencana-simulator-web.md`); selisih posisi berhenti = data F11 / konstanta encoder.
