# Ambil data 10 sasaran dengan program LFM-X1 baru

Untuk program `LFM-X1-siap-data` (19/12/2026). Kalau robot memakai firmware di folder `firmware/`, pakai
[panduan-uji-sasaran.md](panduan-uji-sasaran.md).

Catat apa adanya. **GAGAL dengan data lengkap tetap sah**, jadi percobaan yang gagal jangan dihapus.

| Uji | Sasaran | Target | Lolos kalau |
|---|---|---|---|
| A | 1 akurasi posisi | ≤ 2 mm | selisih paling besar 45 satuan |
| B | 2 kecepatan, 3 keterulangan | ≥ 0,5 m/s, simpangan baku ≤ 5% | 10 jalan sampai finish |
| C | 4 simpang, 5 rute, 6 titik berhenti | ≥ 95%, 10 dari 10, ≤ 30 mm | minimal 51 dari 53 simpang |
| D | 7 garis hilang | ≤ 500 ms | paling banyak 120 gambar di video 240 fps |
| E | 8 baterai lemah | < 3,2 V per sel | motor mati di bawah 6,4 V |
| - | 9 biaya, 10 dokumen | ≤ Rp1.000.000, lengkap | tanpa robot: nota belanja dan logbook |

**Encoder kiri belum beres? Uji A, D, dan E tetap bisa dikerjakan** (E: roda kiri harus tetap terbaca bergerak). Uji B dan C menunggu encoder benar.

## Persiapan (sekali saja)

1. Upload `LFM_X1/LFM_X1.ino`. Di Arduino IDE **wajib** Tools > Flash Frequency > **40MHz** (bawaannya 80 MHz, di robot ini program crash dan
   beep terus saat menyala, 20/12). Tahan tombol BOOT waktu tulisan "Connecting..." muncul. Lalu sambungkan laptop ke Wi-Fi `LFM-X1`, buka http://192.168.4.1
2. **Cek encoder.** Nyalakan ulang robot supaya angkanya mulai dari 0, buka **Tes motor**, lalu dorong robot lurus **tepat 100 cm** dengan tangan.
   Kiri dan kanan harus sama-sama naik sampai **±7.400**.
   - Satu sisi cuma separuhnya: kabel encoder sisi itu masih bermasalah.
   - Keduanya sama tetapi bukan 7.400: di **Atur**, isi `cpr` = rata-rata kedua angka × 0,1131.
3. **Kalibrasi > Geser tangan**: geser sampai semua sensor kena garis dan putih.
4. Ukur baterai dengan multimeter. Di **Atur**, isi `vkoreksi` = angka multimeter ÷ angka baterai di halaman web.
5. `kp`, `kd`, dan `cpr` jangan diubah lagi di tengah uji.

**Lakban hitam 2 cm di alas putih:** garis lurus 240 cm, dan grid 4 × 4 (4 garis mendatar + 4 tegak, masing-masing 92 cm, jarak 30 cm).

> Tabel **Hasil jalan** hanya tersimpan di halaman yang sedang terbuka. **Jangan muat ulang halaman sebelum menekan "Unduh hasil (.csv)".**

## Uji A: posisi, tanpa mencatat

1. Tempel lakban 20 cm di kertas putih. Taruh di bawah sensor di atas kertas milimeter. Nol = garis tepat di tengah, antara S6 dan S7, diukur penggaris.
2. Buka **Sensor**, tekan **Mulai rekam**.
3. Tahan garis **5 detik** di tiap titik, berurutan: −20, −15, −10, −5, 0, 5, 10, 15, 20 mm. Garis di kanan robot = plus.
4. Ulangi urutan itu sampai 3 kali, lalu **Berhenti rekam** dan **Unduh rekaman**.

Angka seharusnya: 5 mm = 114, 10 mm = 227, 15 mm = 341, 20 mm = 455 (1 mm = 22,7 satuan).

## Uji B: kecepatan dan keterulangan, 10 jalan

1. Poros roda 10 cm dari ujung garis lurus. Di **Mulai**, isi "berhenti setelah" **2000** mm.
2. Cari kecepatan dulu: di **Atur** isi `pwm` 120, lalu 160, lalu 180. Berhenti menaikkan kalau kolom kecepatan sudah ≥ 0,5 m/s atau robot mulai keluar garis.
   Perkiraan simulasi: PWM 120 = 0,39 m/s, 160 = 0,50, 180 = 0,56, 200 = 0,60.
3. Jalankan **Ikuti garis saja 10 kali** dengan PWM itu, selalu dari titik mulai yang sama. Pada 3 jalan pertama, tekan **Mulai rekam** di Sensor sebelum jalan.
4. Tekan **Unduh hasil (.csv)**.

## Uji C: rute, simpang, titik berhenti, 10 jalan

Kembalikan `pwm` ke **65**. Titik 0,0 di kiri bawah, angka pertama ke kanan, angka kedua ke atas.

Tiap rute: **poros roda tepat di titik awal**, hadapkan robot, tempel perintahnya di **Konsol**, lalu **Mulai > Mulai rute**. Sesudah berhenti, ukur jarak poros roda ke
titik tujuan dengan penggaris. Semua direkam HP.

| Rute | Awal | Menghadap | Perintah | Simpang | Jarak ke tujuan (mm) |
|---|---|---|---|---|---|
| 1 | 0,0 | kanan | `grid 4 4 0,0 3,3 t` | 6 | |
| 2 | 0,0 | atas | `grid 4 4 0,0 3,3 u` | 6 | |
| 3 | 3,0 | atas | `grid 4 4 3,0 0,3 u` | 6 | |
| 4 | 0,3 | kanan | `grid 4 4 0,3 3,0 t` | 6 | |
| 5 | 3,3 | kiri | `grid 4 4 3,3 0,0 b` | 6 | |
| 6 | 1,0 | atas | `grid 4 4 1,0 3,2 u` | 4 | |
| 7 | 0,1 | kanan | `grid 4 4 0,1 3,3 t` | 5 | |
| 8 | 2,0 | kiri | `grid 4 4 2,0 0,3 b` | 5 | |
| 9 | 3,1 | atas | `grid 4 4 3,1 0,2 u` | 4 | |
| 10 | 0,0 | kanan | `grid 4 4 0,0 2,3 t` | 5 | |

Huruf terakhir = arah: `u` atas, `t` kanan, `s` bawah, `b` kiri. Jumlah simpang dan hasilnya tercatat sendiri, jadi akhiri dengan **Unduh hasil (.csv)**. Rute yang gagal
tidak diganti; kalau robotnya diperbaiki, ulang semua 10 rute sebagai seri baru.

Robot berbelok lebih atau kurang 90° terus: ubah `jejak` di Atur. Robot berhenti selalu lewat dari titik: naikkan `rem` sebesar lebihnya. Ubah sebelum seri dimulai.

## Uji D: garis hilang, 3 ulangan

`pwm` **65**. Jalankan **Ikuti garis saja** (kolom mm dikosongkan) sampai ujung garis lurus. HP gerak lambat **240 fps** dari samping, setinggi lantai, sensor dan roda terlihat.
Cukup kirim videonya; waktunya dihitung dari jumlah gambar sejak deret sensor melewati ujung garis sampai roda diam. Perkiraan simulasi: 456 ms.

Lebih dari 500 ms: di **Atur** turunkan `hilang` dari 300 ke 200, lalu ulangi ketiganya.

## Uji E: baterai lemah, 3 ulangan (butuh power supply lab)

1. Lepas baterai dan BMS. Power supply **8,0 V, batas arus 2 A** ke masukan baterai PCB utama. Periksa plus-minusnya dua kali. Jangan disambung ke baterai.
2. Ulangi pengisian `vkoreksi` dengan multimeter di masukan itu.
3. Ganjal robot supaya roda bebas, taruh kertas bergaris hitam di bawah sensor, lalu **Ikuti garis saja** (kolom mm dikosongkan).
4. Turunkan 0,1 V tiap 2 detik. Catat angka multimeter saat motor mati; Konsol menulis `BATERAI HABIS`.
5. Naikkan lagi ke 8,0 V, lalu ulangi.

| Ulangan | Multimeter saat motor mati (V) |
|---|---|
| 1 | |
| 2 | |
| 3 | |

## Yang dikirim

CSV uji A, B, C, jarak ke tujuan 10 rute, video uji C dan D, dan tiga angka uji E. Simpan di `docs/data-uji/<tanggal>/`.

## Asal angka

Perkiraan di atas dari simulasi program yang sama di laptop (19/12): 8 ulangan tiap kondisi, posisi sensor asli dari PCB, resistor 6,8k / 12k, encoder meleset ±2%,
motor kiri ±5%. Hasilnya: posisi meleset paling jauh 0,66 mm, 10 rute 8 dari 8, berhenti paling jauh 7 mm dari tujuan, motor mati di 6,38 V. Simulasi **bukan data uji**; yang masuk
laporan hanya hasil dari robot. 7.400 = 840 hitungan × 1.000 mm ÷ (π × 36 mm).
