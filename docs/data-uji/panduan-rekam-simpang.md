# Panduan rekam simpang (21/12)

**Tujuan (user, 21/12):** supaya robot bisa **mengenali jenis simpang**. Arena latihan (Arena Mini Cobot HIMATRB ITS 2024)
punya dua macam simpang (**dikonfirmasi user 21/12**):

1. **perempatan (+)**: garis start memotong dua garis tegak (titik biru / coklat), garis lurus tetap berlanjut;
2. **pertigaan / cabang Y**: di ujung kanan garis start, garis terbelah ke serong atau bertemu garis penghubung, tanpa lurus.

Sebelum robot diajari membedakannya, kita rekam dulu seperti apa **masing-masing simpang terlihat oleh 12 sensor**. Cabang
serong 45° mungkin tidak pernah sampai ke sensor lengan (S1–S3 / S10–S12), jadi aturannya harus dari data, bukan tebakan.

## Syarat

- Program paket `kirim/upload-lama/` versi 21/12 siang (ada perintah `rekam`).
- **MUX_S2 harus sudah beres**: `raw` tidak boleh punya sensor kembar (S7 = S11, S8 = S12).

## Cara 1: dorong tangan (paling bersih, motor mati)

1. Taruh robot di garis, ±15 cm sebelum simpang, hidung menghadap simpang.
2. Di konsol (USB atau web): `rekam 10`.
3. Dalam 10 detik, dorong robot pelan dan lurus melewati simpang sampai ±15 cm sesudahnya. Rodanya harus menyentuh lantai,
   karena jarak dihitung dari encoder.
4. Tunggu tulisan `[rekam] selesai: ... sNNNN.bin`.
5. Ulangi **3× untuk perempatan dan 3× untuk pertigaan**. Catat nomor `sNNNN` dan jenis simpangnya di kertas atau di video.

## Cara 2: saat robot jalan

`rekam 20`, lalu langsung `prog jalan` (atau Ikuti garis). Rekaman ikut berjalan selama program. Lama rekam paling lama 60 s;
makin lama, makin jarang sampelnya (10 s = 10 ms per sampel, 20 s = 20 ms).

## Ambil dan lihat

Colok USB, lalu:

```powershell
& "C:\ITS\Line-Follower-Racer\firmware\tools\ambil_kotak.ps1" -Port COM7
```

Hasilnya `sNNNN.csv` + **`sNNNN.png`** di `docs/data-uji/kotak-<tanggal>/`. Gambar kiri = lintasan seperti terlihat sensor
(hitam = garis, ke atas = maju). Perempatan seharusnya tampak sebagai pita hitam melintang selebar semua sensor dengan garis
tengah yang berlanjut. Tanda biru / oranye = robot sudah memutuskan ada cabang kiri / kanan. Satu rekaman bisa digambar ulang:
`python firmware/tools/gambar_simpang.py <sNNNN.csv>`.

Perintah lain: `rekam stop` (berhenti lebih awal), `kotak simpang <n>` (CSV satu rekaman). Robot menyimpan 8 rekaman simpang terakhir.

## Sesudah ada rekaman

Rekaman kedua jenis simpang dipakai untuk menentukan aturan pembeda. Contoh: perempatan = kedua lengan melihat garis **dan**
garis tengah masih ada sesudah melewati garis melintang. Aturan itu lalu menjadi pemicu baru di program index
(usulan: `indeks perempatan ...` dan `indeks pertigaan ...`). Pemicu itu **belum dibuat**: tunggu data dan persetujuan user.
