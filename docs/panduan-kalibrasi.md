# Panduan kalibrasi sensor dan motor

Dibuat 18/12/2026, sesudah kabel GND PCB sensor disambung dan semua sensor terbaca lagi. Kerjakan **berurutan**: encoder
kiri, sensor, motor, PID. Semua lewat halaman web robot (Wi-Fi **LFM-X1**, buka http://192.168.4.1) atau konsol; teks
`seperti ini` adalah perintah konsol. Butuh firmware terbaru:

```powershell
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -d C:\ITS\Line-Follower-Racer\firmware -e x1 -t upload
```

Kalibrasi lama yang tersimpan dibuat waktu GND masih putus, jadi **wajib diulang**.

## 1. Encoder kiri (angkanya cuma −1, 0, 1)

> **Hasil cek 18/12 (user):** ada kabel encoder yang kurang bagus, jadi penyebabnya kabel. Encoder kanan juga **terbalik**
> (roda maju, angkanya turun); bawaan firmware sudah dibetulkan. Sesudah upload, putar kedua roda ke depan dengan tangan:
> **dua-duanya harus naik**. Kalau kanan masih turun, robot masih memakai setelan lama: tekan **Balik encoder kanan** sekali.
> Jangan mencoba `maju`, `putar`, atau simpang sebelum ini benar. Encoder sehat tetapi satu arahnya terbalik membuat
> jarak dan sudut saling menghapus, jadi robot jalan terus sampai kena batas waktu.

Angka yang bolak-balik 0 dan ±1 berarti hanya **satu** dari dua kanal encoder (A atau B) yang sampai ke ESP32: satu tepi
menambah, tepi berikutnya mengurangi. Ini masalah sambungan, bukan masalah kalibrasi.

Yang terganggu selama ini belum beres:

| Fitur | Pengaruh encoder kiri mati |
|---|---|
| Ikuti garis saja | tidak terpengaruh (PID hanya memakai sensor) |
| Belok di simpang, `putar` | sudut yang terbaca hanya setengah, robot berputar ±2× terlalu jauh |
| Maju lurus di simpang, `maju` | robot dikira miring, lalu dibelokkan ke satu sisi; jarak terbaca setengah |

Jadi data "ikuti garis" boleh diambil sekarang, data simpang dan rute **sesudah** encoder beres.

**Langkah:**

1. Menu **7. Tes motor**, bagian Uji encoder, tekan **Mulai** (`enc pin`). Angkat robot, putar roda kiri pelan dengan tangan,
   lalu roda kanan. Kolom Kesimpulan:

   | Kesimpulan | Artinya | Yang dicek |
   |---|---|---|
   | baik | A dan B sama-sama berganti | lanjut ke bagian 2 |
   | kanal B mati (GPIO14) | hanya A yang sampai | jalur biru di gambar |
   | kanal A mati (GPIO13) | hanya B yang sampai | jalur merah di gambar |
   | A dan B terhubung (korslet) | solder kaki J2 menyatu | kaki 3 dan 4 J2 |
   | belum ada pulsa (padahal sudah diputar) | encoder tidak dapat listrik | J2 kaki 2 = 3,3 V, kaki 5 = GND |

2. **Uji tukar** (menentukan motor atau PCB): matikan robot, pindahkan konektor motor kiri ke konektor motor kanan (J3),
   nyalakan, tekan Mulai, putar roda kiri. Yang berubah sekarang kolom **Roda kanan**.
   - Jadi "baik" → encodernya sehat, yang putus jalur di PCB utama. Lanjut langkah 3.
   - Tetap mati → kabel atau encoder motornya yang rusak.
3. **Ukur jalur di PCB utama** (robot mati, mode bunyi), dari sisi bawah:

   ![Titik ukur dari bawah](../hardware/pcb-utama/tanpa-pth/cek-encoder-kiri-bawah.png)

   J2 kaki 3 ke GPIO13 harus bunyi, J2 kaki 4 ke GPIO14 harus bunyi, kaki 3 ke kaki 4 harus diam.
4. **Kalau tidak bunyi: solder satu kabel kecil** langsung antara dua lingkaran berwarna sama. Tidak perlu mencabut modul.

Kenapa paling curiga ke PCB: PCB ini tanpa PTH, dan tiap kanal encoder kiri melewati **dua via kawat** (V1 dan V2 untuk A,
V3 dan V4 untuk B). Keempatnya di bawah ESP32, dan V3 tertutup modul TB6612, jadi tidak terlihat dan tidak bisa disolder
ulang dari atas. Kanal A encoder kanan tidak memakai via sama sekali.

![Letak via dari atas](../hardware/pcb-utama/tanpa-pth/cek-encoder-kiri-atas.png)

## 2. Sensor

> **Cukup sekali (19/12).** Hasil kalibrasi tersimpan walau robot dimatikan atau di-upload ulang. Tiap kali mulai, robot menyesuaikan sendiri
> dengan lampu dan lantai: taruh **lurus di garis, bukan di simpang**, tekan Mulai, lepas. Di bawah tombol Mulai tertulis hasilnya:
> - "sudah disesuaikan ..." = beres.
> - "garis kurang jelas ..." = tetap jalan memakai kalibrasi tersimpan. Geser robot ke bagian garis yang lurus kalau mau disesuaikan.
> - "S1 gelap di luar garis ..." = ada noda, bayangan, atau sensor itu bermasalah.
>
> **Resistor sensor diganti (S6, S7 = 12k, lainnya 6,8k) = wajib kalibrasi geser sekali lagi**, langkah 2 di bawah. Jangan "Kalibrasi putih": cara itu menganggap
> hitam 3200, padahal dengan 6,8k putihnya saja bisa ±2.500–3.100, jadi banyak sensor dianggap rusak dan dimatikan.
>
> Langkah di bawah diulang hanya sesudah sensor, resistor, atau kabelnya diubah. Mematikan fitur ini: `sesuai off`.

**Syarat:** di lintasan yang akan dipakai, lampu ruangan / senter sama dengan waktu robot jalan, robot menapak di lantai
(jangan diangkat).

1. **Cek sensor.** Menu **4. Lihat sensor**, taruh garis searah robot, tekan **Cek sensor** (`cek sensor`), lalu geser robot
   kiri-kanan selama 8 detik sampai S1 sampai S12 semua melewati garis.
   - `beda` minimal 1000 di semua sensor. LEMAH = belum kena garis, terlalu jauh dari lantai, atau solderan.
   - `KEMBAR` = dua sensor selalu sama, masalah seperti 15–17/12 kambuh. Cek GND (kaki 12 IC mux harus 0 V) sebelum yang lain.
2. **Kalibrasi lengkap.** Menu **3. Kalibrasi**: **Kalibrasi S1–S6** (`cal 1-6`), lalu **Kalibrasi S7–S12** (`cal 7-12`).
   Selama 10 detik, geser keenam sensor itu melewati hitam **dan** putih beberapa kali. Semua harus **OK** di tabel.
   Cara "putih saja" untuk cadangan, karena nilai hitamnya angka perkiraan (3200), bukan hasil ukur.
3. **Cek diam di putih.** Di Lihat sensor, 12 bar harus hampir kosong. Lihat angka terbesarnya.
4. **Cek di garis.** Garis di tengah: S6 dan S7 hampir penuh. Geser garis ke kiri: tertulis "garis di kiri".
5. **Derau dan ambang**, hanya kalau perlu (skala 0–1000, langsung disimpan):

   | Setelan | Arti | Bawaan | Kapan diubah |
   |---|---|---|---|
   | `derau` | bacaan sampai angka ini dianggap 0 waktu menghitung posisi | 150 | angka terbesar di putih (langkah 3) di atas 100: isi angka itu + 100 |
   | `ambang` | mulai angka ini sensor dianggap melihat garis (simpang, belok) | 500 | cabang menyala padahal tidak ada simpang: 600. Simpang tidak terlihat: 400 |

   `ambang 500` sama dengan rata-rata putih dan hitam tiap sensor: 0 = putih dan 1000 = hitam hasil kalibrasi.

## 3. Kenapa robotnya "super sensitif"

Belum pasti, karena belum ada rekaman sesudah GND disambung. Cocokkan dengan gejalanya:

| Gejala | Kemungkinan | Yang dilakukan |
|---|---|---|
| Robot kaget-kaget di garis lurus | suku D bereaksi ke getaran bacaan | saringan D, bagian 5 |
| Robot goyang lebar kiri-kanan | Kp terlalu besar untuk kecepatan 65 | bagian 5 |
| Bar di putih ikut naik-turun | cahaya berubah sesudah robot mulai | berhenti lalu Mulai lagi di garis lurus (robot menyesuaikan sendiri), lalu derau |
| Robot mengerem sendiri di garis lurus | S1–S3 / S10–S12 sesekali lewat ambang, dikira cabang | `ambang 600` |
| Bar loncat-loncat walau robot diam | kontak kabel atau solderan | goyang kabel 8 pin sambil melihat bar |

Yang sudah bisa dihitung untuk Kp 0,07, Kd 3,5, kecepatan 65 **tanpa** saringan D (firmware sebelum 19/12):

- **Kp**: garis di ujung sensor = posisi 1000. 0,07 × 1000 = **70 PWM**, lebih besar dari kecepatan jalannya (65), jadi satu
  roda sampai berputar mundur (65 − 70 = −5) dan roda lain 135.
- **Kd**: posisi 1000 = 41,39 mm, jadi 1 satuan = 0,041 mm. Posisi yang bergetar 0,4 mm (10 satuan) saja dalam satu langkah
  sudah menambah 3,5 × 10 = **35 PWM**, lebih dari setengah kecepatan. Sejak 19/12 suku D disaring 10 ms, jadi getaran yang
  sama hanya menambah 35 / 11 = **±3 PWM** per langkah.

Kp 0,07 dan Kd 3,5 berasal dari simulasi pada kecepatan 120, belum disetel ulang untuk 65.

## 4. Motor (sesudah kedua encoder "baik")

Menu **7. Tes motor**, bagian Kalibrasi motor. Urutannya penting karena tiap langkah memakai hasil langkah sebelumnya. Nilainya
langsung disimpan di robot; `motor` menampilkan semua, `motor bawaan` mengembalikan ke awal.

1. **Arah.** Roda diangkat, tekan Kiri maju lalu Kanan maju. Roda yang mundur: `balik motor kiri` / `balik motor kanan`.
   Encoder harus **naik** saat roda maju; kalau turun: `balik enc kiri` / `balik enc kanan`.
2. **CPR** (hitungan encoder per satu putaran roda). Tempel selotip kecil di roda sebagai tanda. `ukur roda`, putar satu roda
   **tepat 10 kali**, `ukur roda` lagi. Robot mencetak `cpr = hitungan / 10`. Isi: `cpr <angka>`. Ulangi di roda lain: hasilnya
   harus hampir sama. Bawaan 840 = 7 pulsa × rasio gir 30 × 4, dan 7 pulsa itu **asumsi** yang belum pernah diukur.
3. **Diameter ban.** Robot di lantai, tandai titik awal, tekan **Maju 500 mm** (`maju 500`), ukur jarak sebenarnya dengan
   penggaris. Ulangi 3 kali, pakai rata-ratanya.

   diameter baru = diameter lama × jarak sebenarnya / 500

   Contoh: diameter 36, robot maju 520 mm → 36 × 520 / 500 = 37,44 mm. Di web cukup isi jaraknya, dihitung otomatis.
4. **Jarak tengah ban.** Tandai arah awal, tekan **Putar 360°** (`putar 360`), ukur sudut sebenarnya dengan busur.

   jarak ban baru = jarak ban lama × 360 / sudut sebenarnya

   Contoh: jarak ban 98, robot berputar 380° → 98 × 360 / 380 = 92,84 mm.
5. **Trim** (penyeimbang kiri dan kanan). Siapkan ±1,2 m lantai kosong, tekan **Lurus 2 detik**. Belok ke kiri → `trim 3`,
   belok ke kanan → `trim -3`, naik atau turun 1–2 sampai lurus. Angka + memperlambat motor kanan, − motor kiri.
   Jangan memakai `maju` untuk langkah ini, karena `maju` sudah diluruskan encoder.

## 5. PID untuk kecepatan 65

Menu **5. Atur PID**. Titik awal (**belum diuji di robot**; saran lama `kp 0.035` `kd 2.5` diganti karena penyebab
kaget-kaget ternyata suku D yang tidak disaring, bukan Kp):

```
kp 0.07
kd 3.5
spd 65
saring 10
zona 15
```

`saring` (ms) meratakan suku D, `zona` mengabaikan posisi sekecil itu di tengah garis (15 = 0,6 mm). Keduanya 0 = mati dan
langsung disimpan di robot.

1. Jalankan **Ikuti garis saja**. Masih kaget-kaget → `saring 20`.
2. Goyang lebar dan pelan → turunkan `kp` 0,01, atau naikkan `kd` 0,5.
3. Telat membelok atau keluar di tikungan → naikkan `kp` 0,005.
4. Ubah **satu** angka tiap percobaan, lalu catat. Kalau sudah bagus tekan **Simpan ke robot** (`simpan`).

### Uji banding sebelum dan sesudah (bisa jadi data laporan)

Lintasan, baterai, `kp`, `kd`, dan `spd` harus sama. Yang berbeda hanya dua angka ini:

| Percobaan | Isi | Jalankan |
|---|---|---|
| Tanpa penghalus | `saring 0`, `zona 0` | 5 kali |
| Dengan penghalus | `saring 10`, `zona 15` | 5 kali |

Tiap kali jalan: menu Lihat sensor → **Rekam** 30 detik, pindah ke Mulai → **Ikuti garis saja**. Beri nama `tanpa-1.csv` dan
`dengan-1.csv` dan seterusnya, catat sampai finish atau tidak. Kolom posisi di CSV dipakai menghitung seberapa jauh robot
menyimpang dari tengah garis.

## 6. Ambil datanya

Untuk 10 sasaran laporan: [panduan uji sasaran](data-uji/panduan-uji-sasaran.md) (tabel isian + program siap tempel).

Lanjut ke [panduan uji perbaikan](data-uji/panduan-uji-perbaikan.md): rekam `putih.csv` dan `geser.csv`, 10 kali jalan, 10 kali
simpang. Yang paling berguna untuk laporan: rekaman **sebelum** (sudah ada, 17/12) dibanding **sesudah** GND disambung.
