# Belajar Wi-Fi ESP32 dengan Arduino IDE (LFM X1)

Tiga sketch bertahap: ESP32 robot jadi hotspot Wi-Fi, HP membuka halaman web dari ESP32. Tiap sketch berdiri
sendiri (bisa langsung di-upload), dengan pin yang sama dengan robot X1 (`firmware/lib/LineFollower/src/Pins.h`).
Dicek kompilasi di core ESP32 2.0.17 dan 4.0.0 tanpa warning (01/12/2026), **belum dicoba di ESP32 asli**.

| Sketch | Isi | Bisa dites sekarang dengan |
|---|---|---|
| `01_halo_wifi` | hotspot + halaman pertama | ESP32 + USB saja |
| `02_data_robot` | HP menampilkan baterai, tombol, encoder, 12 sensor (diperbarui 5× per detik) | + board interface / motor dengan encoder |
| `03_kendali_hp` | tombol MAJU / KIRI / KANAN / MUNDUR / BUNYI dari HP, atau keyboard laptop (panah / WASD) + pengaman deadman | + TB6612 + motor + baterai (roda diangkat) |

## Cara cepat: VS Code / PlatformIO (12/12)

Tiap folder sketch punya `platformio.ini` sendiri, jadi bisa di-upload seperti firmware robot tanpa Arduino IDE.
Tutup dulu serial monitor yang masih terbuka, lalu di terminal:

```
cd firmware/belajar-wifi/01_halo_wifi
pio run -t upload
pio device monitor
```

Ganti `01_halo_wifi` dengan `02_data_robot` atau `03_kendali_hp` untuk langkah berikutnya. Build pertama tiap folder
agak lama (menyiapkan build baru). Lanjut ke bagian **Mencoba** langkah 3.

## Menyiapkan Arduino IDE (sekali)

1. Pasang Arduino IDE 2 dari arduino.cc.
2. File > Preferences > *Additional boards manager URLs*, isi:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager, cari **esp32** (Espressif Systems), Install. Versi 2.x atau 3.x sama-sama jalan.
4. Tools > Board > esp32 > **ESP32 Dev Module**. Tools > Port > port **USB-SERIAL CH340** (COM6/COM7, lihat Device Manager).
5. Tutup serial monitor PlatformIO kalau sedang terbuka (port COM hanya bisa dipakai satu program).

Tidak perlu library tambahan: `WiFi.h` dan `WebServer.h` sudah ikut paket esp32.

## Mencoba

1. File > Open > `firmware/belajar-wifi/01_halo_wifi/01_halo_wifi.ino`, klik Upload (panah kanan).
   Kalau macet di `Connecting....`, tahan tombol **BOOT** di ESP32 sampai mulai menulis.
2. Tools > Serial Monitor, 115200 baud: muncul `Hotspot siap` dan alamatnya.
3. HP: Wi-Fi > **LFM-X1**, kata sandi **lfmx1234**. Kalau HP bilang "tidak ada internet", pilih tetap tersambung.
4. Browser HP: `192.168.4.1`.

**Dari laptop** sama saja: Wi-Fi laptop ke **LFM-X1** (internet laptop putus selama tersambung), browser ke
`192.168.4.1`. Di `03_kendali_hp` robot bisa dikendalikan keyboard: tahan panah / WASD = jalan, lepas = berhenti,
spasi = stop, B = bunyi, `-` / `+` = kecepatan. Pindah jendela saat menahan tombol juga menghentikan motor.

Upload sketch ini **menimpa program robot** di ESP32. Untuk kembali ke program robot: `pio run -t upload` di folder
`firmware`. Kalibrasi sensor dan pengaturan PID di NVS tidak ikut terhapus.

## Konsep per langkah

**Langkah 1, hotspot + halaman.** `WiFi.softAP(nama, sandi)` membuat jaringan Wi-Fi sendiri; ESP32 selalu di
`192.168.4.1`. `WebServer server(80)` menunggu browser. `server.on("/", handleRoot)` artinya "kalau browser
meminta `/`, panggil `handleRoot()`", lalu `server.send(200, "text/html", isi)` mengirim jawaban. `loop()` hanya
memanggil `server.handleClient()`: semua kerja terjadi di fungsi handler.

**Langkah 2, data langsung.** Halaman dikirim sekali, lalu JavaScript di HP meminta `/data` tiap 200 ms dengan
`fetch()`. ESP32 menjawab JSON, misalnya `{"bat_mv":7600,"btn":"OK","sensor":[260,270,...]}`, dan JavaScript
mengubah angka dan tinggi bar tanpa memuat ulang halaman. Di sisi ESP32:
- `analogReadMilliVolts(39) × 110 / 10` = tegangan baterai (pembagi 100k / 10k).
- GPIO34 = tangga resistor 5 tombol: tiap tombol memberi tegangan berbeda (ATAS 0,30 V ... LANJUT 2,63 V).
- Mux: angka kanal (2..13) ditulis sebagai 4 bit ke S0..S3, tunggu 4 µs, baca GPIO36.
- Encoder: `attachInterrupt()` memanggil fungsi kecil tiap pulsa kaki A; kaki B menentukan arah.

**Langkah 3, perintah dari HP.** Alamat bisa membawa angka: `/motor?l=120&r=-120`, dibaca dengan
`server.arg("l").toInt()`. Motor memakai PWM LEDC 20 kHz; perintah LEDC berbeda di core 2.x dan 3.x, jadi ada
`#if ESP_ARDUINO_VERSION_MAJOR >= 3`. Pengaman **deadman**: selama tombol ditahan HP mengirim `/motor` tiap
150 ms; kalau 400 ms tidak ada perintah (tombol dilepas, Wi-Fi putus, layar HP mati), ESP32 menghentikan motor
sendiri. Semua pewaktu memakai `millis()`, bukan `delay()`, supaya server tetap bisa menjawab.

## Coba sendiri

- Langkah 1: ganti nama dan sandi Wi-Fi; tambah halaman `/tentang` berisi nama anggota kelompok.
- Langkah 2: tampilkan juga tegangan GPIO35 (AUX); ubah jeda `setTimeout(update, 200)` lalu lihat bedanya;
  hitung posisi garis di JavaScript (rata-rata berbobot nilai sensor, lihat `readSensors()` di `LineFollower.cpp`).
- Langkah 3: tambah slider terpisah untuk motor kiri dan kanan; ubah `DEADMAN_MS` lalu coba matikan Wi-Fi HP saat
  motor jalan.

## Aturan lomba

Guidebook IARC (butir B): robot harus bergerak *autonomous* tanpa kendali langsung dari peserta, dan pelanggaran
mencakup memakai bantuan kendali atau komunikasi yang tidak diperbolehkan selama pertandingan. Wi-Fi hanya untuk
tes dan latihan. Sejak 13/12 firmware robot sendiri punya Wi-Fi (hotspot "LFM-X1" + halaman kontrol
http://192.168.4.1 + router opsional + upload OTA, `firmware/src/WifiOta.cpp` dan `WebUi.cpp`, cara pakai di
`docs/firmware-uji.md` bagian 8): **nyala bawaan**, jadi wajib `wifi off` sebelum lomba (diingat sesudah restart).
Sketch belajar di folder ini tetap berdiri sendiri.

## Kalau bermasalah

| Gejala | Coba |
|---|---|
| Port COM tidak ada / sibuk | tutup serial monitor PlatformIO, cabut-colok USB |
| `Connecting....` lalu gagal | tahan BOOT saat upload |
| Hotspot tidak muncul | lihat Serial Monitor; kata sandi minimal 8 huruf |
| Halaman tidak terbuka | pastikan HP tersambung ke LFM-X1 (bukan data seluler), alamat `192.168.4.1` tanpa `https` |
| Motor tidak berputar | baterai terpasang dan saklar ON; "USB" di halaman = motor tidak dapat daya |
| Encoder tidak berubah | cek kabel J2/J3 (A/B ke GPIO 13/14 dan 23/19) |
