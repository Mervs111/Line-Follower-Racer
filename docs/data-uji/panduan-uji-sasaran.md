# Panduan ambil data untuk 10 sasaran

> Untuk firmware di folder `firmware/` versi 19/12. Robot yang memakai program **LFM-X1 baru**: [panduan-uji-program-baru.md](panduan-uji-program-baru.md).

Sasaran, target, dan cara uji diambil dari `docs/charter.md` bagian 6 (sama dengan Tabel 1.2 laporan). Status yang diterima
pedoman: LULUS, GAGAL, atau BELUM TERBUKTI. **GAGAL dengan data lengkap tetap sah**, jadi catat apa adanya dan jangan hapus
percobaan yang gagal.

| No | Sasaran | Target | Diambil di | Bisa sekarang? |
|---|---|---|---|---|
| 1 | Akurasi posisi | ≤ 2 mm | Uji A | ya |
| 2 | Kecepatan rata-rata | ≥ 0,5 m/s | Uji B | ya, tetapi PWM 65 tidak akan cukup |
| 3 | Keterulangan waktu | simpangan baku ≤ 5% | Uji B (data yang sama) | ya |
| 4 | Deteksi simpang | ≥ 95% dari ≥ 40 simpang | Uji C | ya, kedua encoder harus sudah beres |
| 5 | Path planning | 10 dari 10 | Uji C (jalan yang sama) | ya, sama |
| 6 | Error berhenti | ≤ 30 mm | Uji C (jalan yang sama) | ya, sama |
| 7 | Berhenti sesudah garis hilang | ≤ 1 s | Uji D | ya, dengan firmware 19/12 ke atas |
| 8 | Motor mati saat baterai lemah | < 3,2 V per sel | Uji E | ya, dengan firmware 19/12 ke atas + power supply lab |
| 9 | Biaya | ≤ Rp1.000.000 | nota belanja | ya, tanpa robot |
| 10 | Dokumentasi | lengkap | logbook pekan 1–3, manual, laporan | ya, tanpa robot |

## Sebelum mulai

1. Upload firmware terbaru, lalu kalibrasi menurut [panduan kalibrasi](../panduan-kalibrasi.md): encoder, sensor, motor. Sensor cukup
   sekali; sesudah itu robot menyesuaikan sendiri tiap kali mulai.
2. **Cek sensor (8 detik)** harus tanpa sensor kembar. Kedua encoder harus naik saat roda didorong maju.
3. Baterai penuh. Catat tegangannya, Kp, Kd, saringan D, dan zona mati. Jangan diubah di tengah satu uji.
4. HP merekam semua jalan. Sebut nomor percobaannya di awal tiap video.

**Lakban hitam 2 cm, total ±10,6 m**, di atas alas putih:

- **Lintasan lurus + T**: lurus 240 cm, di ujungnya garis melintang 80 cm.
- **Grid 4 × 4**: 4 garis mendatar dan 4 garis tegak, masing-masing 92 cm, jarak antar garis 30 cm. Sisakan 20 cm kosong di semua sisi.

## Uji A: akurasi posisi (sasaran 1), 27 bacaan

Robot diam, motor mati, buka menu **4. Lihat sensor**. Yang digeser garisnya: tempel lakban 20 cm di kertas putih, lalu taruh di atas
kertas milimeter. Nol = garis tepat di tengah PCB sensor (antara S6 dan S7), ditentukan dengan penggaris, **bukan** dari angka di web.

Geser garis tiap 5 mm, catat angka **posisi**. Garis di kanan robot = plus. 1.000 = 41,39 mm, jadi 1 mm = 24 satuan dan batas 2 mm =
selisih 48 satuan.

| Geser (mm) | −20 | −15 | −10 | −5 | 0 | 5 | 10 | 15 | 20 |
|---|---|---|---|---|---|---|---|---|---|
| Posisi seharusnya | −483 | −362 | −242 | −121 | 0 | 121 | 242 | 362 | 483 |
| Ulangan 1 | | | | | | | | | |
| Ulangan 2 | | | | | | | | | |
| Ulangan 3 | | | | | | | | | |

## Uji B: kecepatan dan keterulangan (sasaran 2 dan 3), 10 jalan

Lintasan lurus. Poros roda 10 cm dari ujung bawah garis. Tempel di menu **Program blok**, Simpan, lalu Jalankan:

```
pid 0.07 3.5
ikuti 200 2000
berhenti
```

Waktunya muncul di Konsol: `program selesai dalam ... s`. Jarak sebenarnya (poros roda awal sampai akhir) diukur meteran, jangan memakai
angka 2.000 mm dari program. Kecepatan = jarak / waktu.

Perkiraan simulator, termasuk percepatan dari diam: PWM 65 = 0,14 m/s, PWM 180 = 0,48, **PWM 200 = 0,53**, PWM 220 = 0,57. Cari dulu PWM yang
lolos 0,5 m/s tanpa keluar garis, baru mulai 10 jalan yang dihitung. Kalau ruangnya hanya cukup untuk garis 165 cm, pakai
`ikuti 220 1400` (simulator 0,53 m/s).

| No | Jarak (cm) | Waktu (s) | Sampai? | Catatan |
|---|---|---|---|---|
| 1–10 | | | | |

Sasaran 2 memakai jalan 1–3, sasaran 3 memakai simpangan baku waktu dari 10 jalan. Pada **tiga jalan pertama** tekan Rekam 30 detik di Lihat
sensor sebelum menjalankan program: CSV-nya jadi grafik "uji gerak 3 kali dalam satu grafik" yang diminta pedoman.

Tambahan untuk Tabel 2.16 laporan, 3 jalan berturut-turut di lintasan yang sama: program `pid 0.07 3.5` lalu
`indeks simpang berhenti 65 0`. Catat waktu, simpang terdeteksi atau tidak, dan jarak poros roda ke tengah T.

## Uji C: simpang, path planning, dan titik berhenti (sasaran 4, 5, 6), 10 jalan

Satu kali uji untuk tiga sasaran: 10 rute ini melewati **53 simpang**. Titik (0,0) di kiri bawah grid, timur = kanan, utara = atas.

```
(0,3)──(1,3)──(2,3)──(3,3)        utara
  │      │      │      │            ↑
(0,2)──(1,2)──(2,2)──(3,2)          └→ timur
  │      │      │      │
(0,1)──(1,1)──(2,1)──(3,1)
  │      │      │      │
(0,0)──(1,0)──(2,0)──(3,0)
```

Mulai: poros roda 2 cm di depan titik awal, robot menghadap arah di tabel.

| Rute | Awal | Menghadap | Tujuan | Simpang | Program | Simpang benar | Sampai tujuan? | Jarak ke tujuan (mm) |
|---|---|---|---|---|---|---|---|---|
| 1 | (0,0) | timur | (3,3) | 6 | P1 | | | |
| 2 | (0,0) | utara | (3,3) | 6 | P2 | | | |
| 3 | (3,0) | utara | (0,3) | 6 | P1 | | | |
| 4 | (0,3) | timur | (3,0) | 6 | P2 | | | |
| 5 | (3,3) | barat | (0,0) | 6 | P1 | | | |
| 6 | (1,0) | utara | (3,2) | 4 | P3 | | | |
| 7 | (0,1) | timur | (3,3) | 5 | P4 | | | |
| 8 | (2,0) | barat | (0,3) | 5 | P5 | | | |
| 9 | (3,1) | utara | (0,2) | 4 | P6 | | | |
| 10 | (0,0) | timur | (2,3) | 5 | P7 | | | |

Program dibuat dari perencana rute terpendek firmware (`simulasi/uji-sasaran/program_robot.mjs`) dan lolos 5 dari 5 tiap rute di simulator.
Tiap baris `indeks` = satu simpang. Jalankan rute 1, 3, 5 berurutan supaya P1 cukup disimpan sekali; begitu juga 2 dan 4 untuk P2.

P1 (rute 1, 3, 5):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang kiri 65 80
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P2 (rute 2, 4):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang kanan 65 80
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P3 (rute 6):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang kanan 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P4 (rute 7):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang kiri 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P5 (rute 8):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang kanan 65 80
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P6 (rute 9):

```
pid 0.07 3.5
indeks simpang kiri 65 80
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

P7 (rute 10):

```
pid 0.07 3.5
indeks simpang lurus 65 80
indeks simpang kiri 65 80
indeks simpang lurus 65 80
indeks simpang lurus 65 80
indeks simpang berhenti 65 80
```

- **Simpang benar**: berapa simpang yang dilewati dengan aksi yang benar, dihitung dari video. Robot gagal di simpang ke-4 = 3 benar.
- **Jarak ke tujuan**: poros roda (tengah antara dua ban) ke tengah simpang tujuan, diukur penggaris.
- Robot yang gagal tidak diulang untuk mengganti angkanya. Kalau mau memperbaiki robot lalu mengulang, ulang **semua 10 rute** sebagai seri baru.
- Simpang benar minimal 51 dari 53 untuk lolos 95% (50 dari 53 = 94,3%).

## Uji D: garis hilang (sasaran 7), 3 ulangan

Robot berjalan di garis yang ujungnya putus (bukan T), **Ikuti garis saja**. HP mode gerak lambat 240 fps dari samping, setinggi lantai, sensor dan
roda terlihat. Hitung gambar dari saat deret sensor melewati ujung garis sampai roda berhenti: waktu = jumlah gambar / 240. 1 s = 240 gambar.
Perkiraan simulator: 409–427 ms (batas firmware 350 ms + mengerem), jauh di bawah 1 s. Sasaran ini dulu ≤ 500 ms, dilonggarkan jadi ≤ 1 s
(21/12, permintaan user).

Video 17/12 (0,10–0,12 s) jangan dipakai: firmware waktu itu punya bug penghitung waktu yang membuat robot sering berhenti seketika,
kemungkinan besar itu yang terekam. Ukur ulang dengan firmware baru.

| Ulangan | Jumlah gambar | Waktu (ms) |
|---|---|---|
| 1–3 | | |

## Uji E: baterai lemah (sasaran 8), 3 ulangan

1. Baterai dan BMS dilepas. Power supply lab 8,0 V, batas arus 2 A, disambung ke masukan baterai **PCB utama** (BAT+ dan GND). Periksa polaritas dua
   kali, dan jangan menyambungnya ke baterai atau BMS.
2. Samakan bacaan robot: ukur tegangan di masukan itu dengan multimeter, ketik di Konsol `bat 7.98` (angka multimeter). Cukup sekali, disimpan.
   Tanpa ini bacaan yang meleset 5% membuat motor mati di 6,0 atau 6,7 V (simulator).
3. Roda diangkat, ketik `m 100 100 0` (motor berputar terus).
4. Turunkan 0,1 V tiap 2 detik. Catat angka multimeter saat motor mati; Konsol menulis `BATERAI LEMAH ... motor dimatikan`.
5. Ulangan berikutnya: naikkan ke 8,0 V sampai Konsol menulis `baterai cukup lagi`, lalu ulangi dari langkah 3.

Batas di firmware 6,4 V (3,2 V per sel) selama 0,5 detik.

| Ulangan | Tegangan saat motor mati (V) | Per sel (V) |
|---|---|---|
| 1–3 | | |

## Tanpa robot (sasaran 9 dan 10)

- **Biaya**: foto atau tangkapan layar nota semua barang, lalu jumlahkan. Angka sekarang Rp937.390 masih rencana (RAB), dan PCB cetak ulang, BMS
  pengganti, dan ban belum dihitung di sana.
- **Dokumentasi**: logbook pekan 1–3 masih kosong. Manual perlu dicoba satu orang di luar kelompok; catat bagian yang membuatnya bingung.

## Sesudah selesai

Kirim: foto atau ketikan tabel, CSV, dan video uji C + D. Simpan berkasnya di `docs/data-uji/<tanggal>/`.
