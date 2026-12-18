# Panduan perbaikan sensor + ambil data (17/12/2026)

Tujuannya data **sebelum dan sesudah** perbaikan yang bisa ditunjukkan ke dosen. Ubah **satu hal saja** tiap tahap, lalu rekam lagi.

Data "sebelum" sudah ada: dua rekaman 17/12 pukul 02.54-02.55 (folder `2026-12-17/`). Di situ S6 = S2, S11 = S7, S12 = S8, jadi hanya
6 dari 12 sensor yang benar-benar dibaca (jalur MUX_S2 mati, kaki 14-15 IC mux nyambung).

## Cara merekam (tiap tahap, dua berkas)

Laptop ke Wi-Fi `LFM-X1`, buka http://192.168.4.1, menu **4. Lihat sensor**, bagian **Rekam bacaan**. Berkas masuk ke Downloads.

1. **putih**: robot diam, 12 sensor di atas putih, 10 detik. Ganti nama jadi `putih.csv`.
2. **geser**: 30 detik, geser robot pelan ke samping sampai garis melewati S1 sampai S12, dua kali bolak-balik. Ganti nama jadi `geser.csv`.

Lampu ruangan sama untuk semua tahap. Jangan pakai senter, dan catat kalau terpaksa memakainya. Satu tahap satu folder:
`1-sebelum`, `2-sesudah-mux`, `3-sesudah-resistor`.

## Tahap 1: cek keadaan sekarang

18/12: GND sudah disambung. Kalibrasi dulu menurut [panduan kalibrasi](../panduan-kalibrasi.md), baru rekam; data simpang
sesudah encoder kiri beres.

Rekam dulu sebelum menyentuh solder, karena sensor sempat pulih sendiri 17/12 pagi. Lalu menu yang sama, **Uji kanal mux**: catat ADC di
kanal 2, 6, 3, 7, 8, 12, 9, 13 tanpa menggeser robot. Pasangan 2/6, 3/7, 8/12, 9/13 yang hampir sama = masih nyambung.

## Tahap 2: bereskan kaki 14-15 IC mux

Baterai dan USB dilepas, **kabel 8 pin J1 dilepas**, multimeter mode bunyi antara kaki 14 dan 15. Gambar titiknya:
`hardware/sensor-garis/cek-mux-s2.png`.

- **Bunyi**: nyambungnya di PCB sensor. Cek berurutan: sela kaki 14-15 sisi dalam dekat badan IC, sisi luar, lalu solderan J1 pin 5 atas dan
  bawah papan. Beri flux, tarik dengan solder wick, ukur lagi.
- **Tidak bunyi**: nyambungnya di kabel atau PCB utama. Ukur pin 5 ke pin 3 di kabel dan di konektor PCB utama, satu per satu.
- **Tetap bunyi sesudah dibersihkan**: angkat kaki 14 dari padnya, ukur kaki 14 ke 15 dan pad 14 ke GND. Yang masih bunyi adalah tempat
  masalahnya (IC atau jalur papan).

Sesudah tidak bunyi: pasang lagi, **kalibrasi ulang 12 sensor**, rekam `2-sesudah-mux`.

## Tahap 3: resistor LED, satu sensor dulu

Hanya kalau sesudah tahap 2 masih ada sensor dengan beda hitam-putih di bawah 1.000. Pilih satu yang paling jelek. Tumpuk resistor 0805 di atas
resistor 220 ohm LED sensor itu (tidak perlu mencabut yang lama):

| Ditumpuk | Hasil | Arus LED di 5 V | Daya tiap resistor |
|---|---|---|---|
| tidak ada | 220 ohm | 17 mA | 0,07 W |
| 470 ohm | 150 ohm | 25 mA | 0,07 dan 0,03 W |
| 220 ohm | 110 ohm | 35 mA | 0,07 dan 0,07 W |

Batas LED QRE1113 50 mA, jadi jangan di bawah 100 ohm. Rekam `3-sesudah-resistor`. Kalau bedanya naik, baru kerjakan sensor lain.

## Tahap 4: uji jalan

Cek dulu menu **7. Tes motor**: kedua angka encoder harus naik saat roda maju (encoder kiri pernah hanya 0 / 1 / -1). Ukur panjang lintasan dan
rekam semua jalan dengan video HP.

Ikut garis, 10 kali, pengaturan sama (Kp, Kd, PWM dicatat sekali):

| No | Panjang (cm) | Waktu (s) | Sampai? | Keluar garis di mana |
|---|---|---|---|---|
| 1-10 | | | | |

Simpang, 10 kali (rute "Uji simpang"):

| No | Harusnya | Yang dilakukan robot | Benar? |
|---|---|---|---|
| 1-10 | | | |

## Olah data

```
python docs/data-uji/olah_rekam.py <folder 1-sebelum> <folder 2-sesudah-mux> <folder 3-sesudah-resistor> -o <folder hasil>
```

Hasilnya `hasil.md` (tabel), `hasil.csv` (Excel), dan `hasil.png` (grafik). Data gagal juga dicatat, jangan dihapus.
