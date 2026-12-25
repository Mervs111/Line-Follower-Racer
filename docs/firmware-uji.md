# Uji firmware LFM X1 di robot

Firmware M0–M5 + path planning + menu OLED ditulis 28/11/2026 **sebelum barang ada**, jadi semua di bawah ini
belum pernah jalan di robot. Sudah dicek: build tanpa warning di Arduino-ESP32 core 2.0.17 dan 4.0.0. Belum dicek:
semua perilaku di hardware. Tes **berurutan**: bagian berikutnya bergantung pada yang sebelumnya benar.

## 0. Upload dan serial

```
cd firmware
pio run -t upload          # pertama kali mengunduh toolchain (±5 menit)
pio device monitor         # 115200 baud, ketik perintah lalu Enter
```

Tanpa VS Code: `pip install platformio`, lalu perintah yang sama dipanggil sebagai `python -m platformio ...`.
Upload gagal `ModuleNotFoundError: No module named 'intelhex'` (esptool 4.11 bawaan PlatformIO, ditemui 11/12):
jalankan sekali `%USERPROFILE%\.platformio\penv\Scripts\python.exe -m pip install intelhex` lalu upload ulang.
Ketik `help` untuk daftar perintah. Untuk tes pertama **angkat robot** (roda tidak menyentuh lantai).

## 1. Dasar (M0)

| Perintah / cek | Harus terjadi | Kalau tidak |
|---|---|---|
| nyalakan | buzzer bunyi pendek, OLED menampilkan layar utama LFM X1 | OLED gelap: cek SDA 21 / SCL 22, alamat 0x3C |
| `info` | versi firmware, core, kalibrasi BELUM, tegangan baterai | |
| `beep 500` | buzzer bunyi 0,5 s | cek Q1 S8050, GPIO12 |

## 2. Motor (M1) — roda diangkat

| Perintah | Harus terjadi | Kalau tidak |
|---|---|---|
| `m 100 100` | kedua roda berputar **maju** 1,5 s | roda mundur: balik `MOTOR_L_INVERT` / `MOTOR_R_INVERT` di `RobotConfig.h` |
| `m 100 -100` | robot akan **putar kanan** (kiri maju, kanan mundur) | kiri-kanan tertukar: cek kabel J2/J3 |
| `m 255 255` | lebih cepat; dengan baterai penuh tetap setara 6 V (kompensasi) | |
| `stop` | rem | |

## 3. Sensor (M2–M3)

| Perintah | Harus terjadi | Kalau tidak |
|---|---|---|
| `raw` | 12 angka; di atas putih kecil, di atas hitam besar | semua sama / acak: cek kabel JST XH 8, mux, `MUX_S0..S3` |
| geser garis dari kiri ke kanan | angka naik berurutan S1 → S12 | terbalik: `SENSOR_REVERSED = true` |
| satu sensor ditutup, tetangganya ikut naik | — | bocor antar kanal: naikkan `MUX_SETTLE_US` (4 → 10) |
| `cal putih` (robot diam, 12 sensor di atas putih, 2 s) | "Kalibrasi putih berhasil", min = angka putih, max = 3200 | S.. (loncat-loncat): kontak/solderan; S.. (terlalu gelap): sensor tidak di atas putih atau LED mati. Angka hitam lain: `cal putih 2000 <hitam>` |
| `cal` lalu geser robot melintasi garis 3 s | "Kalibrasi berhasil" + tabel min/max | GAGAL S…: sensor itu tidak pernah melihat garis + lantai, ulangi |
| `cal 1-6 10000`, lalu `cal 7-12 10000` (dibagi dua, 16/12) | "Kalibrasi S1-S6 berhasil...", lalu `calshow`: angka S7–S12 tidak berubah sesudah bagian pertama | GAGAL S…: ulangi bagian itu saja. Juga bisa `cal putih 1-6`, atau satu sensor `cal 5-5` |
| `jalan` dengan robot diam lurus di garis (19/12) | "Sensor: sudah disesuaikan ..." sebelum roda berputar; `calshow` tidak berubah | "garis kurang jelas": di simpang / miring. "S.. gelap di luar garis": noda, bayangan, sensor rusak. Banding: `sesuai off` |
| `cal 3000 putar` | robot berayun kiri-kanan sendiri, lalu berhasil | ayunan terlalu kecil/besar: ubah `CAL_SWING_MS` |
| `pos` | nilai 0–1000 per sensor, `pos` ≈ 0 saat garis di tengah, + saat garis di kanan robot | tanda terbalik = urutan sensor terbalik (lihat di atas) |
| letakkan di persimpangan | `<KIRI` / `KANAN>` muncul | |
| bandingkan `raw` dan `pos` saat robot diam (saringan noise, 16/12) | lonjakan sesaat masih terlihat di `raw`, tidak lagi di `pos` | masih terlihat di `pos` = lonjakan lebih dari 1 bacaan berturut-turut: cari kontak/solderan |

## 4. Ikut garis (M4)

`jalan` = ikuti garis sampai `stop` (atau berhenti sendiri kalau garis hilang 350 ms, diubah dengan `hilang <ms>`). Nilai awal dari simulasi:
`kp 0.07`, `kd 3.5`, `spd 120`. Tuning:

1. `spd 80`, `kd 0`, naikkan `kp` sampai robot mengikuti garis tapi berayun.
2. Naikkan `kd` sampai ayunan hilang (biasanya 20–60 × kp).
3. Naikkan `spd` sedikit demi sedikit, ulangi 1–2 kalau mulai lepas di tikungan.
4. `simpan` (tersimpan ke NVS, sama dengan menu Atur PID).

**Penghalus PID (`saring`, `zona`, 19/12).** `saring <ms>` meratakan suku D (bawaan 10), `zona <0-200>` mengabaikan posisi
kecil di tengah garis (bawaan 15). 0 = mati, langsung disimpan. Uji: `saring 0` + `zona 0` dibanding bawaan pada lintasan dan
PID yang sama; langkahnya di `docs/panduan-kalibrasi.md` bagian 5.

**Garis hilang dan baterai lemah (19/12).** Garis hilang `hilang` ms (bawaan 350) = berhenti, sama untuk ikut garis, rute, dan program
blok. Baterai di bawah 6,4 V selama 0,5 s = motor mati sampai di atas 7,0 V, pesan di konsol dan "MOTOR MATI" di halaman web. Samakan bacaan
baterai dulu: `bat <volt multimeter>` (disimpan). Cara mengujinya: `docs/data-uji/panduan-uji-sasaran.md` uji D dan E.

**Batas percepatan (`acc`, 04/12).** Holder 18650 + charger + BMS di ekor membuat tumpuan depan ringan: kalau robot
dipercepat terlalu cepat, hidung (dan sensor) terangkat. `follow()`, maju lurus di rute, dan `maju` menaikkan
kecepatan paling cepat `acc` mm/s² (default 800). Rem, belok, dan perintah `m` tidak dibatasi.

1. Robot di garis lurus, `spd 200`, lalu `jalan` beberapa kali dengan `acc 800`, `1200`, `1600`, ... Lihat dari
   samping (rekam video HP kalau bisa): catat nilai terkecil yang membuat hidung atau ball caster/skid terangkat.
2. Pakai ±80 % nilai itu, lalu `simpan`.
3. Kalau hidung sudah terangkat di `acc 800`, isi kantong pemberat di hidung sasis (2 mur M8 per kantong + lem
   tembak) lalu ulangi. Perkiraan: kosong ±1,6 m/s², berpemberat ±4,3 m/s².
4. `acc 0` = tanpa batas (hanya untuk membandingkan).

**Rem di cabang (`rem`, 17/12).** Begitu cabang pemicu belok / berhenti terlihat, robot mengerem aktif (maks. 120 ms),
jalan pelan ke tengah persimpangan, berhenti sebentar (maks. 150 ms), baru berputar. "Ikuti garis saja" juga mengerem dan
melambat selama cabang atau tikungan tajam terlihat. PWM pelan = 80% kecepatan jalan, paling besar `rem` (default 70).
Roda macet atau terlalu lambat 120 ms → PWM dinaikkan sendiri. `rem off` = perilaku lama. Langsung tersimpan (NVS `rem`).

1. Rute "Uji simpang" 5 kali dengan `rem 70`, lalu 5 kali dengan `rem off`: catat benar/salah dan jarak berhenti.
2. Robot tersendat saat pelan → naikkan `rem` atau `spd`.

## 5. Encoder, tombol, baterai (M5)

Sejak 18/12 ukuran roda, trim, dan arah motor/encoder diatur lewat konsol / web tanpa build ulang (`enc pin`, `ukur roda`,
`cpr`, `roda`, `jarakban`, `trim`, `balik`): langkahnya di [panduan-kalibrasi.md](panduan-kalibrasi.md).

| Perintah | Harus terjadi | Kalau tidak |
|---|---|---|
| `enc` lalu `m 100 100` | kedua angka **naik** | turun: `balik enc kiri` / `balik enc kanan`; diam atau cuma −1, 0, 1: `enc pin`, cek kabel encoder (A/B ke GPIO 13/14 dan 23/19) |
| `enc 0`, dorong robot lurus 500 mm dengan tangan | jarak ≈ 500 mm | `ukur roda` → `cpr` (bawaan 840, pulsa per putaran belum pernah diukur), lalu `roda` |
| `enc 0`, putar robot 90° dengan tangan di tempat | sudut ≈ +90 (ke kiri) | `jarakban` |
| `tombol on`, `btn`, tekan tombol satu per satu | nama tombol benar | lihat mV yang tercetak, sesuaikan `BTN_EDGE_*_MV` |
| `bat` | sama dengan multimeter ± 0,1 V | `VBAT_TRIM` = V multimeter / V terbaca |

## 6. Gerak terukur dan path planning

Robot di lantai. STOP di halaman web (atau tombol, kalau `tombol on`) membatalkan.

| Perintah | Harus terjadi |
|---|---|
| `maju 300` | maju lurus 30 cm lalu berhenti |
| `putar 90` | putar kiri 90° di tempat |
| robot di garis lurus, `belok kiri` | putar kiri sampai menemukan garis lain (minimal 60°) |
| `indeks simpang berhenti` | ikut garis sampai persimpangan, berhenti dengan poros roda di tengah persimpangan |
| `indeks simpang kiri` | belok kiri di persimpangan, ikuti garis 80 mm, berhenti |
| `rute` / `rute 1` | daftar rute / jalankan rute 1 (log tiap indeks di serial) |

Titik belok terlalu awal/terlambat: ubah `APPROACH_OFFSET_MM` (+ = lebih jauh). Belok kebablasan: turunkan `TURN_PWM`.

## 7. Menu OLED (pemakaian tanpa laptop)

**13/12: OLED + board interface tidak dipakai lagi**, robot dikontrol dari laptop (bagian 8). Menu di bawah hanya
jalan kalau OLED terpasang (dicek sekali 1 s sesudah nyala) dan tombol dinyalakan dengan `tombol on` (bawaan mati,
diingat di NVS). Tombol kiri → kanan: **KEMBALI, ATAS, OK, BAWAH, LANJUT**.

- Layar utama: OK = mulai rute terpilih (hitung mundur 3 s), ATAS/BAWAH = ganti rute, LANJUT = menu.
- Menu: Mulai, Pilih rute, Kalibrasi (OK = robot berayun, LANJUT = geser dengan tangan), Lihat sensor, Atur PID
  (Kp, Kd, kecepatan; disimpan otomatis), Warna garis, Tes motor, Info robot, Wi-Fi (bagian 8).
- Saat robot berjalan layar tidak diperbarui (supaya PID tetap 1 kHz); tombol apa pun = STOP. Sesudah selesai
  tampil waktu tempuh dan indeks yang tercapai.

Rute ada di `firmware/src/Routes.cpp` (satu baris = satu indeks). Rute arena IARC dibuat setelah ukuran arena asli
diketahui.

## 8. Kontrol dari laptop lewat Wi-Fi + upload lewat Wi-Fi (OTA)

Wi-Fi + OTA ditambahkan 13/12 dari program teman (`ltm_wifi.ino`, `firmware/src/WifiOta.cpp`), lalu hari yang sama
(permintaan user: OLED + board interface dibuang) jadi **hotspot sendiri + halaman kontrol** (`WebUi.cpp`,
`WebPage.h`). Dicek: build tanpa warning di core 2.0.17 dan 4.0.0 (flash 69% / 89% dari partisi app 1,25 MB sesudah halaman menu 14/12),
server web diuji di PC dengan WiFi tiruan, halaman diuji di browser dengan robot tiruan. **Belum dicoba di ESP32
asli.** Wi-Fi **nyala bawaan**.

1. Upload firmware ini sekali lewat USB. Serial menulis
   `Wi-Fi: hotspot "LFM-X1" (sandi lfmx1234), buka http://192.168.4.1 di laptop`.
2. Laptop: sambung Wi-Fi ke **LFM-X1**, sandi **lfmx1234** (Windows mungkin bilang "tanpa internet": biarkan).
   Buka **http://192.168.4.1** di browser. Titik di judul hijau "tersambung", baterai dan sensor bergerak.
3. Halaman berbentuk **menu seperti menu OLED** (14/12, permintaan user): daftar menu di kiri (di HP jadi strip di
   atas), satu halaman per menu, kepala berisi koneksi / baterai / mode / kalibrasi + **STOP**. Cek tiap menu:

| Menu | Coba | Harus terjadi |
|---|---|---|
| STOP | tombol merah / **Spasi** / Esc | motor langsung berhenti, rute / ikut garis / `maju` dibatalkan |
| 1 Mulai | "Mulai rute" / "Ikuti garis saja" | hitung mundur 3 s (buzzer), "Indeks 2/6 · 1.8 s", lalu "Terakhir: Selesai ..."; tombol mati + peringatan selama belum kalibrasi |
| 2 Pilih rute | klik salah satu rute | `rute pilih N`, rute ditandai, tetap terpilih sesudah robot dimatikan |
| 3 Kalibrasi | pilih lama (bawaan 10 s, 3–30 s), "Geser tangan", lalu geser robot sampai **semua 12 sensor** melewati garis hitam dan lantai putih | bilah sesuai lama, "Kalibrasi berhasil dan disimpan."; tabel min/max/beda tiap sensor: **OK** (beda ≥ 1000), lemah (< 1000), gagal (< 100, sensor dimatikan), belum (belum pernah kalibrasi) |
| 3 Kalibrasi: dibagi dua (16/12) | "Kalibrasi S1–S6", geser garis melewati 6 sensor itu; lalu "Kalibrasi S7–S12" | hasil 6 sensor lain tidak berubah (lihat tabel), bar sensor di luar bagian kosong selama kalibrasi. Robot bisa jalan sesudah kedua bagian selesai. Lampu / senter harus sama dengan waktu robot jalan |
| 3 Kalibrasi: putih saja (15/12) | robot diam, semua 12 sensor di atas putih, "Kalibrasi putih" (2 s) | "Kalibrasi putih berhasil..." atau daftar sensor yang loncat-loncat / terlalu gelap. **Wajib dicek sesudahnya** di menu Lihat sensor: geser garis melewati S1–S12, tiap bar harus penuh (nilai hitam 3200 tidak diukur, dan sensor yang macet di angka kecil tidak ketahuan di putih) |
| 4 Lihat sensor | geser robot di atas garis | bar S1–S12 + penanda posisi + tanda cabang; "nilai mentah" = 0–4095 |
| 4 Lihat sensor: Rekam / Uji kanal mux | Rekam 10 s; − / + kanal (perintah `mux <0-15>`, `mux off`) | file CSV terunduh; pin S3 IC mux (pin 13) ±3,3 V di kanal 8–15, 0 V di kanal 0–7 |
| 5 Atur PID | ubah Kp, "Terapkan", lalu "Simpan" | log "kp ... kd ...", nilai tetap sesudah robot dimatikan |
| 6 Warna garis | pilih Putih lalu Hitam | `warna ...` + `simpan`, pilihan sekarang ditandai |
| 7 Tes motor | roda diangkat: 4 tes OLED, 4 tes per roda (1,5 s), **W A S D** / panah | roda yang benar berputar ke arah yang benar; encoder bertambah saat maju |
| 8 Info / 9 Wi-Fi | buka | versi, konstanta, rute; status hotspot + router |
| Program blok / Konsol | tempel program / ketik `help`, `bat` | sama dengan serial; baris log terakhir tampil di bawah tiap halaman (klik = buka Konsol) |
| Koneksi putus | matikan Wi-Fi laptop saat kemudi manual | robot berhenti sendiri ≤ 0,4 s; halaman "terputus", nyambung lagi sendiri |

**Arah sensor** (14/12, belum pernah dites): di menu Lihat sensor, dilihat dari belakang robot, garis di bawah sisi
kiri harus terbaca "garis di kiri". Kalau terbalik, robot membelok menjauhi garis: tombol "Balik urutan sensor" /
`sensor balik` (diingat). **Kalibrasi sebagian** (14/12): sensor yang gagal dimatikan, sisanya disimpan; robot tetap
jalan kalau S6/S7 baik dan paling banyak 2 sensor gagal.

**Sensor "tidak mendeteksi hitam maupun putih"** (14/12): bacaan mentah robot sehat (putih 5–75, hitam 3200–4094;
S10 putih 2293 = lemah). Penyebabnya kalibrasi belum/gagal sebagian: tanpa kalibrasi min/max = 0/4095, dan sensor
yang beda < 100 saat kalibrasi memakai nilai lama. Lihat tabel di menu Kalibrasi.

4. Sambil halaman terbuka, jalankan rute / ikut garis beberapa kali: bandingkan dengan Wi-Fi mati (seharusnya sama;
   saat robot berjalan status diperbarui 2–3× per detik dan bar sensor ±20× lewat siaran `/e`, permintaan dilayani tiap 10 ms).
5. Upload lewat Wi-Fi (laptop di hotspot LFM-X1, robot diam): `pio run -e x1_ota -t upload` (ke 192.168.4.1).
   Halaman terputus sebentar, robot restart sendiri, halaman nyambung lagi. Upload saat robot berjalan harus
   **ditolak**. Windows Firewall bisa menahan balasan robot: izinkan python saat ditanya.
6. **Sebelum lomba: `wifi off`** (konsol halaman / serial; diingat sesudah restart). Robot wajib otonom (guidebook
   butir B), kontrol dari laptop kemungkinan besar tidak boleh saat match. Menyalakan lagi: serial `wifi on`.

```
wifi                         -> hotspot "LFM-X1", http://192.168.4.1, 1 perangkat; router: tidak dipakai
wifi ssid Nama Jaringan      (opsional) robot juga ikut router 2,4 GHz, boleh berspasi; halaman di IP router
wifi pass katasandinya       sandi router (tanpa sandi = jaringan terbuka)
wifi scan | wifi hapus       cari jaringan | hapus SSID router (hotspot tetap)
tombol on|off                pakai / abaikan 5 tombol board interface (bawaan off)
```

Router opsional: satu radio, jadi selama robot mencari router hotspot ikut tersendat. Percobaan dibatasi 3× (lalu
berhenti, `wifi on` = coba lagi) dan tidak diulang selama ada laptop di hotspot. Begitu tersambung, kanal hotspot
ikut kanal router (laptop tersambung ulang sendiri).

Sandi hotspot = sandi OTA, bawaan `lfmx1234`, ganti dengan `wifi ota <sandi>` (8–32 huruf, berlaku sesudah restart)
lalu samakan `--auth` di `platformio.ini`. Ganti bila repo ini publik. SSID/sandi router tidak ada di kode (NVS
namespace `lfm_wifi`). Ubah tampilan halaman tanpa robot: `python firmware/tools/web_pratinjau.py`, buka
http://localhost:8080 (halaman asli dari `WebPage.h`, robot tiruan).

## 9. Program blok dari simulator (`prog`)

Program disusun di simulator web (`simulasi/simulator-web/`, blok → teks), disimpan di NVS robot (namespace
`lfm_prog`, maks 2047 huruf, tetap ada sesudah restart), lalu dijalankan interpreter `LfProgram` yang sama dengan
di simulator. Format teks: kepala `firmware/lib/LineFollower/src/LfProgram.h`.

```
prog                 -> tampilkan program tersimpan
prog baru            mulai menulis program baru (buffer kosong)
prog + <baris>       tambah satu baris, mis. "prog + indeks simpang kiri 120 250"
prog simpan          periksa lalu simpan; salah -> "program salah di baris N: ..." dan program lama tetap
prog jalan           jalankan; selesai -> "program selesai dalam X s" (STOP / Spasi membatalkan)
prog hapus           hapus program tersimpan
```

Di halaman kontrol (http://192.168.4.1) ada panel **Program blok**: tempel teks dari simulator (tab Teks program →
Salin), **Simpan ke robot**, **Jalankan program** (hitung mundur 3 s). Halaman mengirim baris demi baris lewat
`/c` (paling banyak 200 huruf per permintaan). Simulator juga bisa mengirim langsung (tab Kirim ke robot) kalau
`simulator.html` dibuka dari laptop, bukan dari browser lokal: browser memblokir halaman https memanggil http robot.
Untuk itu jawaban JSON robot memuat `Access-Control-Allow-Origin: *`; ini tidak menambah akses karena halaman robot
sendiri sudah terbuka tanpa sandi bagi siapa pun di hotspot.

Pengaturan di program (`pid`, `warna`, `akselerasi`) hanya berlaku selama program jalan; sesudahnya nilai
tersimpan (`kp`, `kd`, `acc`) dipakai lagi. Uji dan data yang dibandingkan dengan simulator:
`docs/checklist-uji-data.md` (uji 25–30, bagian C).

## Konstanta yang harus diukur (`firmware/lib/LineFollower/src/RobotConfig.h`)

| Konstanta | Nilai sekarang | Cara ukur |
|---|---|---|
| `MOTOR_L/R_INVERT` | kiri **true** (diuji 14/12: kabel motor kiri terbalik), kanan false | bagian 2 |
| `ENC_L/R_INVERT`, `SENSOR_REVERSED` | perkiraan | bagian 3, 5 |
| `ENCODER_PPR` | 7 (asumsi) | bagian 5 / tanya penjual |
| `WHEEL_DIAMETER_MM` | 36 | bagian 5 (ban silikon Ø36 lebar 19 terpasang) |
| `WHEEL_TRACK_MM` | 98 | bagian 5 |
| `VBAT_TRIM` | 1,0 | bagian 5 |
| `CAL_SWING_MS` | 150 | bagian 3 |
| `APPROACH_OFFSET_MM`, `TURN_PWM`, `APPROACH_PWM` | 0 / 90 / 90 | bagian 6 |
| `CORNER_PWM` | 70 | bagian 4 (`rem`; nilai di NVS menimpa default) |
| `ACCEL_MAX_MM_S2` | 800 | bagian 4 (`acc`; nilai di NVS menimpa default) |
