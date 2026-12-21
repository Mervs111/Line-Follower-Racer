# Video robot di arena (dikirim user 21/12/2026 pukul 08.26)

Tiga video HP (464 × 832, 60 fps). Videonya tidak masuk repo (repo publik, ada tangan dan kaki orang); salinan ada di laptop user
(`Pictures\Whatsapp\WhatsApp Video 2026-12-21 at 08.26.02 / 08.26.07 / 08.26.14.mp4`). **Tanggal rekam tidak tercatat** (metadata kosong), jadi
belum bisa dipastikan sama malamnya dengan `konsol-web-diterima-21-12.txt`. Program di robot saat itu juga tidak diketahui pasti.

Waktu dibaca dari potongan gambar tiap 0,25–0,5 s, jadi ketelitiannya ±0,3 s.

| Video | Lama | Yang terlihat | Waktu |
|---|---|---|---|
| 1 (08.26.02) | 21,6 s | Mulai di START 1, lewat tikungan S, lurus melewati 3 simpang, ambil cabang kiri di simpang Y, sampai palang FINISH 1 (bintang ungu) | mulai jalan ±4,5 s, sampai palang ±20,1 s → **±15,6 s** |
| 2 (08.26.07) | 13,6 s | Mulai di START 2, lurus melewati simpang pertama, **belok kiri di simpang kedua** (seharusnya lurus), lalu diam | lewat simpang 1 ±5,1 s, mulai belok ±10,4 s, diam ±12,0 s |
| 3 (08.26.14) | 21,9 s | Diam di START 2, jalan lurus, **belok kiri di simpang pertama**, lalu diam | mulai jalan ±8,5 s, mulai belok ±18,3 s, diam ±20 s |

## Yang bisa disimpulkan

- **Ikut garis di arena berhasil 1 dari 3** (video 1). Video 2 dan 3 salah di simpang + (belok, padahal mode ikut garis seharusnya lurus): data untuk
  sasaran 4 (deteksi simpang), bukan sasaran 8.
- **Kecepatan sangat rendah**: perkiraan kasar ±0,05–0,1 m/s (jarak antar simpang diukur dengan panjang robot 206,6 mm sebagai skala di gambar,
  kamera bergerak, jadi bisa meleset ±30%). Jauh di bawah sasaran 0,5 m/s; cocok dengan PWM 60–65 dari 255.
- **Sesudah berhenti, layar OLED robot kelihatan masih menyala** (video 2 detik 12,1–13,5; video 3 detik 20,2–21,7). Jadi robot tidak mati listrik,
  motornya yang berhenti. Di video 2 ada bunyi nada 4,8 kHz (nada buzzer robot) ±0,3 s sesudah robot diam; program versi Kamis berbunyi begitu saat
  berhenti sendiri karena garis hilang 1 s. Kemungkinan besar: waktu berputar di simpang sensornya kehilangan garis, lalu program menghentikan motor.
  Suara tidak bisa dijadikan bukti pasti: nada 4,8 kHz yang sama juga terdengar saat robot masih jalan (perintah `beep` dari laptop atau robot lain).

## Sasaran 8 (motor mati saat baterai < 3,2 V per sel): belum bisa diklaim

- Program versi Kamis **tidak punya pemutus motor karena baterai** (hanya peringatan di bawah 6,8 V). Berhentinya robot di video bukan fitur itu.
- Bacaan baterai di log konsol 6,59–6,79 V = 3,30–3,40 V per sel, **di atas** batas 3,2 V, dan lognya belum tentu malam yang sama dengan video.
- Bukti yang sah: program di `kirim/upload-lama/` (pemutus 6,4 V selama 0,5 s, jalan lagi di atas 7,0 V) + kotak hitam yang mencatat
  "baterai lemah x V, motor dimatikan" beserta tegangannya, diuji dengan power supply lab (Uji E di `panduan-uji-sasaran.md`) atau baterai yang
  dipakai sampai habis.
