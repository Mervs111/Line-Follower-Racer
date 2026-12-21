# Bahan video demo LFM-X1 (21/12/2026)

## 1. Spesifikasi

### Sensor garis
| Butir | Nilai |
|---|---|
| Sensor | 12× QRE1113GR (LED IR + fototransistor SMD dalam satu kemasan) |
| Susunan | busur, jarak antarsensor 8 mm, lebar PCB sensor 95 mm (rev D, cetak putih) |
| Rangkaian per sensor | LED: R 220 Ω dari 5 V (±17 mA, selalu menyala). Fototransistor: pull-up ke 3,3 V; S6 dan S7 12 kΩ, sepuluh sensor lainnya 6,8 kΩ |
| Pembacaan | 12 kanal masuk mux CD74HC4067M (SOIC-24), lalu 1 pin ADC1 ESP32 (GPIO36), 12 bit, atenuasi 11 dB |
| Pengolahan | Kalibrasi putih/hitam dikunci di firmware. Posisi garis = rata-rata berbobot −1000…+1000 (1.000 satuan = 41,4 mm). Nilai tengah dari 3 bacaan untuk meredam derau |
| Kabel ke PCB utama | JST XH 8 pin (5 V, 3,3 V, GND, S3–S0, SIG) |

### Mikrokontroler
| Butir | Nilai |
|---|---|
| Papan | ESP32 DevKit 30 pin (ESP32-WROOM-32, dual core 240 MHz, Wi-Fi + Bluetooth), USB CH340 |
| Flash | dijalankan 40 MHz (80 MHz membuat robot ini crash) |
| Firmware | C++ (PlatformIO / Arduino), PID 1 kHz, encoder lewat PCNT |
| Kendali | halaman web lewat hotspot robot "LFM-X1", http://192.168.4.1. OLED dan tombol tidak dipakai |
| Pencatat data | "kotak hitam" di LittleFS: konsol, sebab menyala ulang, baterai tiap 60 s, rekaman 25 Hz tiap jalan |

### Motor dan driver
| Butir | Nilai |
|---|---|
| Motor | 2× N20 6 V 500 RPM dengan encoder magnetik |
| Roda | ban silikon Ø36 mm dipotong jadi lebar 19 mm, velg cetak 3D; jarak tengah ban 98 mm |
| Driver | modul TB6612FNG (2 kanal), PWM 20 kHz 8 bit |
| Pin | PWMA/AIN1/AIN2 15/4/2, PWMB/BIN1/BIN2 18/17/5, STBY 16; encoder kiri 13/14, kanan 23/19 |
| Pengaman | percepatan dibatasi 800 mm/s², pelan di cabang (PWM 55–70), motor berhenti 350 ms setelah garis hilang |

### Baterai dan daya
| Butir | Nilai |
|---|---|
| Baterai | 2S Li-ion 2× 18650 (7,4 V nominal, 8,4 V penuh), dudukan 76 × 42 × 20 mm |
| Pengaman | BMS 2S. Firmware mematikan motor di bawah 6,4 V (3,2 V/sel) dan menyalakannya lagi di atas 7,0 V |
| Pengisian | modul charger 2S USB-C di dinding belakang |
| Regulator | buck MP1584 5 V keluaran tetap; 3,3 V dari regulator ESP32 |
| Pemantau tegangan | pembagi 100k/10k ke GPIO39 |
| Data asli 21/12 | baterai terendah terekam 6,98 V (kotak hitam) |

### Ukuran robot
±206,6 × 117 × 52,4 mm, massa hasil hitungan rancangan ±336 g (batas lomba 350 g).

## 2. Fungsi tiap menu halaman web

Cara masuk: sambungkan laptop/HP ke Wi-Fi **LFM-X1** (sandi `lfmx1234`), lalu buka **http://192.168.4.1**.
Tombol **STOP** merah selalu ada di atas, juga bisa ditekan lewat Spasi atau Esc.

| Menu | Fungsi | Tombol / isian |
|---|---|---|
| **Mulai** | Menjalankan robot | *Mulai rute*: jalan sesuai rute index yang dipilih. *Ikuti garis saja*: ikut garis tanpa rute |
| **Pilih rute** | Memilih rute index yang akan dijalankan (contoh: simpang 1 kiri, simpang 2 kanan, simpang 3 berhenti) | daftar rute |
| **Kalibrasi** | Mengajari robot nilai putih dan hitam | *Kalibrasi putih* (robot diam di lantai putih, S1–S6 / S7–S12 bisa terpisah). *Geser tangan* atau *Robot berayun sendiri* melewati garis. *Kalibrasi S1–S6 / S7–S12* |
| **Lihat sensor** | Bar 12 sensor secara langsung, untuk mengecek garis terbaca | *Balik urutan sensor*, *Rekam* ke CSV, *Selesai* |
| **Atur PID** | Menyetel cara robot mengikuti garis | Kp, Kd, Kecepatan (PWM 0–255), Batas percepatan (mm/s²), Pelan di cabang (PWM). *Terapkan* = coba sekarang, *Simpan ke robot* = disimpan permanen |
| **Warna garis** | Memilih garis hitam di lantai putih atau sebaliknya | pilihan hitam/putih |
| **Tes motor** | Mengecek arah dan kerja tiap motor | Maju, Mundur, Putar kiri/kanan, tiap roda maju/mundur, panah ▲◀▼▶, Kecepatan |
| **Info robot** | Tegangan baterai, versi, status | *Tombol fisik on/off*, *Info lengkap (di konsol)* |
| **Wi-Fi** | Mengatur jaringan robot | *Matikan Wi-Fi* (wajib sebelum lomba), *Status*, *Cari jaringan* |
| **Program blok** | Menerima program dari blok (simulator Blockly) dan menjalankannya | *Simpan ke robot*, *Jalankan program*, *Lihat tersimpan* |
| **Konsol** | Mengetik perintah langsung ke robot; hasilnya tampil di sini | kotak perintah + *Kirim*, *help*, *calshow*, *Bersihkan* |

## 3. Naskah rekaman layar 45 detik

Rekam dengan **Snipping Tool** (`Win + Shift + R`, pilih area browser) atau **Xbox Game Bar** (`Win + Alt + R`).
Kalau robot tidak ada, halaman tiruannya bisa dibuka di laptop:

```powershell
python C:\ITS\Line-Follower-Racer\firmware\tools\web_pratinjau.py
```

lalu buka http://localhost:8080. Halaman ini sama persis, tapi sensornya tiruan; sebut begitu kalau dipakai di video.

| Detik | Layar | Teks / suara |
|---|---|---|
| 0–5 | Daftar Wi-Fi, pilih LFM-X1, buka 192.168.4.1 | "Robot dikendalikan lewat Wi-Fi miliknya sendiri" |
| 5–13 | **Lihat sensor**: geser robot melewati garis, bar bergerak | "12 sensor terbaca langsung" |
| 13–20 | **Kalibrasi**: tekan Kalibrasi putih | "Kalibrasi putih dan hitam" |
| 20–28 | **Atur PID**: ubah Kp/Kd, tekan Terapkan | "Setelan PID bisa diubah tanpa upload ulang" |
| 28–34 | **Tes motor**: Maju lalu Putar kiri | "Cek motor dan encoder" |
| 34–40 | **Pilih rute**, lalu **Mulai rute** | "Pilih rute index, robot jalan sendiri" |
| 40–45 | Tekan **STOP**, lalu buka **Konsol** sebentar | "STOP selalu siap, semua kejadian tercatat" |
