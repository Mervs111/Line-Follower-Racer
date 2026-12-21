# Naskah bicara presentasi akhir LFM X1 (17/12/2026)

Pegangan untuk 30 slide + lampiran A–C, target **±17 menit**, lalu tanya jawab (`tanya-jawab.md`). Tiap slide berisi:
kalimat yang diucapkan, satu angka kunci, dan **asal angka** (dibaca kalau dosen bertanya "angka ini dari mana?", tidak
ikut waktu bicara). Kalimat boleh diganti gaya sendiri, asal angkanya tetap. **[...]** = aksi pembicara atau isian.

Pedoman PjBL: penyaji bisa **ditunjuk acak**, jadi setiap anggota perlu bisa membawakan blok anggota lain.

## Pembagian pembicara (usulan)

Dibagi blok berurutan supaya pergantian hanya tiga kali. Waktu dihitung dari jumlah kata (±115 kata per menit) ditambah
4 detik ganti slide, jadi tetap harus dicek dengan stopwatch.

| Blok | Slide | Pembicara | Isi | Waktu |
|---|---|---|---|---|
| 1 | 1–6 | Achmad Iqbal Adiputra | Pembuka, latar belakang, reverse engineering, arsitektur | 3:05 |
| 2 | 7–13 | Fernandy Raditya Wardhana | Kendali, diagram alir, PCB, mekanik, spesifikasi, kecepatan, torsi, PWM | 4:20 |
| 3 | 14–18 | Adhityanoval Dewa Mahendra | Daya dan baterai, firmware, blok, simulasi, uji per bagian | 3:05 |
| 4 | 19–30 | Mararevi Subagyo | Kendala jadwal dan sensor, uji robot, status, anggaran, risiko, penutup | 6:30 |
| | | | **Total** | **17:00** |

Kalau Mararevi ingin membuka sebagai project manager: Mararevi membawakan slide 1–2, Iqbal mulai dari slide 3.

## Sebelum tampil

- [ ] Slide 2: peran tiap anggota ada di Lampiran A laporan (Achmad Iqbal Adiputra tertulis "Anggota"). Sebutkan bagian yang dikerjakan masing-masing.
- [ ] Slide 17: video `simulasi/hasil/coppeliasim_slide.mp4` tersimpan di laptop, jangan bergantung internet.
- [ ] Slide 21: bawa multimeter. Ukur **hambatan kaki 14–15 dalam ohm** dengan robot mati; baru "berbunyi" yang tercatat,
      nilai ohmnya belum. Ukur juga dengan kabel J1 dilepas, supaya pasti hubung singkatnya ada di papan sensor.
- [ ] Buka `simulasi/simulator-web/simulator.html` di laptop, siap diserahkan ke penguji.
- [ ] Ukur kaki 14–15 sebelum robot dinyalakan. Kalau masih terhubung, jangan menyalakan robot lama-lama: GPIO33 tersambung ke ground.
- [ ] Latihan sekali penuh dengan stopwatch, lalu sekali lagi dengan blok ditukar.

## Slide 1

**Judul** · Achmad Iqbal Adiputra · 0:25

Selamat pagi, Bapak dan Ibu. Kami dari kelompok P01-5. Hari ini kami mempresentasikan hasil proyek kami, Robot Line
Tracer Micro, atau LFM X1. Ini robot edukasi pengikut garis yang rutenya bisa direncanakan dan bisa diprogram dengan blok.

**Angka kunci:** 16 pekan pengerjaan.

**Asal angka:**
- 16 pekan: "Pekan satu mulai 31 Agustus, dan pekan ini pekan keenam belas, sesuai jadwal PjBL."

## Slide 2

**Tim** · Achmad Iqbal Adiputra · 0:20

Tim kami empat orang, dibimbing Ibu Fira Aulia. Project manager kami Mararevi Subagyo. Anggotanya Fernandy Raditya
Wardhana, Adhityanoval Dewa Mahendra, dan saya sendiri, Achmad Iqbal Adiputra. [Sebut peran masing-masing kalau sudah
disepakati.]

**Angka kunci:** 4 anggota.

**Asal angka:**
- 4 anggota: "Sesuai daftar anggota di Project Charter."

## Slide 3

**Latar belakang** · Achmad Iqbal Adiputra · 0:30

Robot pengikut garis cocok untuk belajar robotika, karena satu alat sudah memuat sensor, kendali, dan pemrograman.
Masalahnya harga. Satu kit Ichiduino Pro dijual sekitar dua juta rupiah, dan kit itu dibuat untuk kompetisi. Karena itu
dosen pembimbing mengarahkan kami untuk mempelajari kit tersebut, lalu merancang robot sendiri dengan biaya maksimal satu
juta rupiah.

**Angka kunci:** kit ±Rp2.000.000, batas biaya kami Rp1.000.000.

**Asal angka:**
- ±Rp2.000.000: "Dari halaman toko Ichibot, harganya Rp1.999.999, kami bulatkan."
- Rp1.000.000: "Batas dari dosen pembimbing, naik dari Rp900.000 pada 26 Oktober."

## Slide 4

**Solusi dan tujuan** · Achmad Iqbal Adiputra · 0:30

Solusi kami LFM X1, dirancang sendiri dari rangkaian, PCB, badan robot, sampai programnya. Ada empat kemampuan yang kami
tuju: mengikuti garis, menjalankan rute yang direncanakan, diprogram dengan blok, dan berhenti sendiri saat garis hilang.
Supaya hasilnya bisa dibuktikan, kami menetapkan sepuluh sasaran terukur, lengkap dengan cara uji dan alat ukurnya.

**Angka kunci:** 10 sasaran terukur.

**Asal angka:**
- 10 sasaran: "Dari Project Charter revisi 3.4, yang sama dengan Tabel 1.2 di laporan."

## Slide 5

**Reverse engineering: Ichiduino Pro dan LFM X1** · Achmad Iqbal Adiputra · 0:40

Dari kit Ichiduino Pro, kami mempertahankan dua belas sensornya. Otaknya kami ganti dari ATmega2560 ke ESP32, karena lebih
cepat dan sudah punya Wi-Fi. Motornya kami ganti ke N20 dengan encoder, supaya jarak dan sudut belok bisa diukur.
Baterainya dari 400 menjadi 3.000 miliampere-jam. Rencana biayanya Rp937.390, sekitar 47 persen dari harga kit.

**Angka kunci:** 47% dari harga kit.

**Asal angka:**
- 47%: "Rp937.390 dibagi Rp1.999.999, hasilnya 46,9 persen. Itu biaya bahan kami dibanding harga jual kit, jadi belum
  termasuk ongkos kerja."
- 12 sensor, ATmega2560, dan 400 mAh: "Dari spesifikasi di halaman toko kit. Kinerja kitnya belum kami ukur."
- 3.000 mAh: "Dari label penjual sel 18650. Kapasitas aslinya belum kami ukur."

## Slide 6

**Arsitektur sistem** · Achmad Iqbal Adiputra · 0:40

Ini susunan sistemnya. Dua belas sensor membaca garis, lalu dibaca bergantian lewat multiplexer, jadi ESP32 cukup memakai
lima pin. ESP32 menghitung posisi garis, lalu mengatur dua motor lewat driver TB6612. Encoder di motor melaporkan putaran
roda ke ESP32. Dayanya dari dua baterai 18650, dan robot dikendalikan dari laptop lewat Wi-Fi robot sendiri.
Selanjutnya Fernandy akan menjelaskan cara robot mengikuti garis.

**Angka kunci:** 12 sensor cukup 5 pin.

**Asal angka:**
- 5 pin: "Satu pin untuk membaca, empat pin untuk memilih kanal. Empat bit bisa memilih 16 kanal, kami pakai 12."
- 5 volt: "Keluaran modul MP1584, untuk sensor dan ESP32. Motor langsung dari baterai."

## Slide 7

**Kendali PD dan path planning per indeks** · Fernandy Raditya Wardhana · 0:35

Kendalinya loop tertutup. Setiap satu milidetik, robot menghitung seberapa jauh garis dari tengah, lalu mengoreksi
kecepatan roda kiri dan kanan. Kami memakai PD, bukan PID penuh, karena suku integral terus menumpuk saat garis hilang.
Untuk rute, kami memakai peta yang ditentukan di awal, sesuai usulan Bu Fira. Contohnya di arena lomba IARC ini. Indeks
satu dan dua melewati cabang, indeks tiga belok kanan, dan indeks empat berhenti di hexagon 50 poin.

**Angka kunci:** 1.000 koreksi per detik.

**Asal angka:**
- 1 milidetik: "Laju itu kami tetapkan di firmware. Membaca 12 sensor butuh sekitar 0,36 milidetik, jadi masih muat."
- 0,36 milidetik: "Dua belas sensor dikali sekitar 30 mikrodetik per sensor."
- Kp 0,07 dan Kd 3,5: "Itu nilai awal dari simulasi. Nilai akhirnya baru ada setelah disetel di lintasan."
- Posisi −1000 sampai +1000: "Seribu artinya garis tepat di sensor paling ujung, 41,4 milimeter dari tengah."
- 50 poin dan bentuk arena: "Dari guidebook IARC tingkat SD. Arenanya 4 × 3 meter. Letak garis di dalamnya tidak tertulis, jadi kami
  ukur dari gambar dan masih perkiraan."
- Rute di gambar: "Dijalankan di simulator web memakai kode robot yang sama, 10 dari 10 berhasil, 10,6 detik. Di robot asli belum
  dicoba, menunggu sensor diperbaiki."

## Slide 8

**Diagram alir program** · Fernandy Raditya Wardhana · 0:30

Begitu dinyalakan, motor dimatikan dulu supaya aman. Lalu ESP32 memuat data kalibrasi, menyalakan Wi-Fi, dan menunggu
perintah dari laptop: kalibrasi atau mulai. Selama rute berjalan, ada tiga kemungkinan. Kalau rute selesai, garis hilang,
atau STOP ditekan, motor berhenti dan robot kembali menunggu perintah. Kalau persimpangan yang ditunggu terlihat, robot
menjalankan aksinya; selain itu, robot terus mengikuti garis.

**Angka kunci:** garis hilang 1.000 ms (mode ikut garis) atau 1.500 ms (mode rute), motor berhenti.

**Asal angka:**
- 1.000 dan 1.500 milidetik: "Batas yang sekarang tertulis di firmware."
- Sasaran 1 detik: "Pada 0,5 meter per detik, robot maju paling jauh 50 sentimeter dalam satu detik, seperempat jarak dua jalur
  panjang arena, sekitar 2 meter menurut perkiraan dari gambar arena. Mode ikut garis sudah tepat di batas, mode rute yang 1,5 detik masih harus kami turunkan."
  (Sasaran ini dulu 500 milidetik, dilonggarkan jadi 1 detik pada 21/12.)

## Slide 9

**Rancangan PCB** · Fernandy Raditya Wardhana · 0:40

PCB-nya kami rancang sendiri di KiCad. PCB sensor berbentuk jangkar selebar 95 milimeter, dengan dua belas sensor berjarak
8 milimeter. Garis lomba lebarnya 2 sentimeter, jadi selalu ada dua sampai tiga sensor di atas garis. PCB utama memuat ESP32,
driver motor, dan penurun tegangan. PCB ini dicetak tanpa lubang berlapis tembaga, jadi 51 via kami buat dari kawat yang
disolder di kedua sisi.

**Angka kunci:** jarak sensor 8 mm untuk garis 20 mm.

**Asal angka:**
- 8 milimeter: "Kami pilih dari lebar garis. Dua puluh dibagi delapan sama dengan 2,5, jadi dua sampai tiga sensor kena garis."
- 95 milimeter: "Lebar papan di berkas KiCad, tepatnya 94,5."
- 51 via: "Jumlah via di berkas PCB utama."
- 72 menjadi 34 via: "Jumlah via PCB sensor sebelum dan sesudah revisi D."
- DRC 0 error: "Hasil pemeriksaan aturan desain di KiCad. Itu memeriksa gambar, bukan hasil solderan."

## Slide 10

**Rancangan mekanik** · Fernandy Raditya Wardhana · 0:40

Badan robot kami cetak 3D, dengan satu sasis rendah untuk PCB, motor, dan baterai. Velgnya cetak sendiri, dengan ban
silikon 36 milimeter. Panjangnya 20,7 dan lebarnya 11,7 sentimeter, masih di bawah batas lomba. Massanya sekitar 335 gram
dengan pemberat di hidung, dari batas 350 gram. Angka massa ini dari perhitungan, belum kami timbang.

**Angka kunci:** ±335 g dari batas 350 g.

**Asal angka:**
- 206,6 × 117 × 37 milimeter: "Diukur dari model 3D."
- 250 × 200 × 100 milimeter dan 350 gram: "Batas dari guidebook lomba IARC tingkat SD."
- 335 gram: "Jumlah perkiraan massa semua komponen 314,5 gram, ditambah empat mur pemberat, masing-masing 5,2 gram."
- 36 milimeter: "Diameter ban silikon yang kami beli. Lebarnya kami potong jadi 19 milimeter."

## Slide 11

**Spesifikasi lengkap robot** · Fernandy Raditya Wardhana · 0:30

Ini ringkasan spesifikasinya. Robot kami panjangnya 20,7 sentimeter, lebarnya 11,7, dan beratnya sekitar 315 gram tanpa
pemberat. Rodanya berdiameter 36 milimeter. Otaknya ESP32, matanya dua belas sensor garis, penggeraknya dua motor N20 500 RPM, dan sumber
dayanya dua baterai 18650 yang dirangkai seri, 7,4 volt 3.000 miliampere-jam.

**Angka kunci:** 206,6 × 117 × ±37 mm, ±315 g.

**Asal angka:**
- Dimensi dan berat: "Sama dengan slide 10. Dimensi dari model 3D, berat dari jumlah perkiraan tiap komponen, belum ditimbang."
- Lebar 117 milimeter: "Jarak tengah roda 98 ditambah lebar satu ban 19."
- Keliling roda 113 milimeter: "3,14 dikali diameter 36. Jadi satu putaran roda memajukan robot 11,3 sentimeter."
- 240 MHz, 2 inti, ADC 12 bit: "Dari datasheet ESP32. Dua belas bit artinya 2 pangkat 12 = 4.096 tingkat, jadi 0 sampai 4.095."
- 500 RPM, 30 : 1, 0,20 kgf·cm: "Data penjual motor."
- 1,2 ampere: "Arus terus-menerus tiap kanal menurut datasheet TB6612FNG."
- 8,4 volt dan 22,2 watt-jam: "Dua sel kali 4,2 volt saat penuh. Energinya 7,4 volt dikali 3 ampere-jam; yang dipakai 90 persen, jadi 20 watt-jam
  di slide 14."

## Slide 12

**Perhitungan kecepatan dan torsi** · Fernandy Raditya Wardhana · 0:45

Perhitungan ini memastikan motornya cukup. Kecepatan maksimum adalah keliling roda dikali putaran motor, hasilnya 0,94
meter per detik. Untuk sasaran 0,5 meter per detik, motor cukup berputar 265 RPM, atau 53 persen, jadi masih ada cadangan
untuk koreksi. Torsi yang dibutuhkan tiap roda 0,125 kilogram-gaya sentimeter, sudah termasuk faktor keamanan dua. Motornya
sanggup 0,20, jadi 1,6 kali kebutuhan.

**Angka kunci:** 0,94 m/s dan torsi 1,6 kali kebutuhan.

**Asal angka:**
- 0,94 m/s: "Pi dikali diameter 0,036 meter dikali 500 putaran, dibagi 60 detik."
- 500 RPM: "Putaran motor tanpa beban menurut penjual."
- 265 RPM dan 53%: "Rumusnya dibalik: 0,5 dikali 60, dibagi pi kali 0,036, hasilnya 265. Dibagi 500, jadi 53 persen."
- 12,2 N·mm: "Gaya dorongnya 0,34 kilogram dikali 1,8 ditambah hambatan gulir, hasilnya 0,679 newton. Dikali jari-jari 18
  milimeter, dapat 12,2 untuk dua roda. Tiap roda setengahnya, lalu dikali faktor keamanan dua, kembali ke 12,2."
- 0,125 kgf·cm: "12,2 newton-milimeter dibagi 98,1."
- 1,8 m/s²: "Target percepatan: dari diam ke 0,9 meter per detik dalam setengah detik."
- 0,20 kgf·cm dan 1,6 kali: "0,20 torsi rated dari penjual. 0,20 dibagi 0,125 sama dengan 1,6."
- Asumsi: "Hambatan gulir 0,02 masih asumsi, dan massa 0,34 kilogram dibulatkan dari 335 gram."

## Slide 13

**Perhitungan PWM motor** · Fernandy Raditya Wardhana · 0:40

Kecepatan motor diatur dengan PWM, yaitu menyalakan dan mematikan motor 20.000 kali per detik. Nilainya 0 sampai 255. Waktu
uji kami memakai 65, artinya motor menyala 25,5 persen dari waktu, setara 1,53 volt. Untuk belok, koreksi PD ditambahkan ke
roda kiri dan dikurangkan dari roda kanan. Contohnya, garis ada di kanan dengan nilai 100, koreksinya 7, jadi roda kiri 72 dan
roda kanan 58, dan robot belok ke kanan. Berikutnya Adhityanoval akan menjelaskan daya dan baterainya.

**Angka kunci:** PWM 65 = 25,5% = ±1,53 V.

**Asal angka:**
- 255: "Nilai terbesar 8 bit, 2 pangkat 8 dikurangi 1."
- 65, Kp 0,07, dan Kd 3,5: "Pengaturan yang dipakai saat uji robot 17 Desember."
- 25,5 persen dan 1,53 volt: "65 dibagi 255, lalu dikali 6 volt, tegangan nominal motor. Ini hitungan, belum diukur dengan multimeter."
- 50 mikrodetik: "Satu detik dibagi 20.000."
- 52: "Baterai saat uji 7,4 volt, lebih tinggi dari 6 volt. Jadi firmware mengirim 65 dikali 6 dibagi 7,4 = 52,7, pecahannya dibuang. 52 dibagi 255
  dikali 7,4 volt = 1,51 volt, hampir sama dengan 1,53."
- 100 dan 0: "Angka contoh supaya mudah dihitung, bukan hasil ukur."
- 136: "0,5 dibagi 0,94 dikali 255. Ini teori tanpa beban, jadi PWM di robot bisa perlu lebih besar. Kecepatan robot belum terukur."
- Kalau ditanya kenapa 20 kHz: "Di atas batas pendengaran manusia, jadi motor tidak berdenging."

## Slide 14

**Perhitungan daya dan baterai** · Adhityanoval Dewa Mahendra · 0:40

Daya kami hitung dari arus tiap komponen menurut datasheet. Saat ringan 2,53 watt. Saat berat, yaitu Wi-Fi terus mengirim
dan motor menahan beban, 4,67 watt. Energi baterai yang bisa dipakai sekitar 20 watt-jam, jadi robot tahan 4,3 sampai 7,9
jam. Kapasitas 3.000 miliampere-jam kami pilih karena untuk tiga jam beban berat dibutuhkan minimal 2.100.

**Angka kunci:** 4,67 W pada beban berat, tahan 4,3 jam.

**Asal angka:**
- 2,53 watt: "Rel 5 volt 308 miliampere, dibagi efisiensi 85 persen, jadi 1,81 watt. Ditambah dua motor tanpa beban 0,72 watt."
- 4,67 watt: "Rel 5 volt 448 miliampere, jadi 2,63 watt. Ditambah dua motor berbeban 2,04 watt."
- 20 watt-jam: "7,4 volt dikali 3 ampere-jam dikali 0,9. Dua sel dirangkai seri, jadi tegangannya dijumlah, kapasitasnya tetap."
- 0,9: "Kami hanya memakai 90 persen isi baterai, sampai sekitar 3,2 volt per sel. Ini asumsi."
- 4,3 dan 7,9 jam: "Dua puluh dibagi 4,67, dan dua puluh dibagi 2,53."
- 2.100 mAh: "4,67 watt dikali 3 jam, dibagi 7,4 volt kali 0,9. Cadangannya 1,4 kali, dan masih di bawah batas lomba 4.000."
- Yang belum diukur: "Arus robot dan kapasitas asli sel belum kami ukur."

## Slide 15

**Firmware dan halaman kontrol web** · Adhityanoval Dewa Mahendra · 0:35

Semua logika robot kami tulis dalam satu library C++: kalibrasi, kendali, deteksi persimpangan, encoder, dan rute. Robot
dioperasikan lewat halaman web di laptop, menggantikan layar dan tombol yang kami lepas karena satu tombolnya terbaca terus.
Kami juga menambah saringan gangguan sensor. Di simulator, kelulusannya naik dari 20 menjadi 60 dari 60 percobaan, tetapi
saringan ini belum diuji di robot.

**Angka kunci:** 20/60 menjadi 60/60 (simulator).

**Asal angka:**
- 60 percobaan: "Enam rute, masing-masing diulang sepuluh kali, di simulator."
- 20 menjadi 60: "Kami beri lonjakan buatan 0,02 persen per bacaan. Program lama lulus 20, program baru lulus semua."
- 3 bacaan: "Saringannya mengambil nilai tengah dari tiga bacaan, dan persimpangan baru diakui setelah tiga bacaan berturut-turut."
- 192.168.4.1: "Alamat halaman web robot di hotspot-nya sendiri."

## Slide 16

**Pemrograman blok dan simulator web** · Adhityanoval Dewa Mahendra · 0:35

Supaya cocok untuk siswa, robot diprogram dengan blok. Ada 29 blok untuk aplikasi Mind+, dan 18 blok di simulator web. Di
simulator, siswa bisa mencoba programnya dulu di lintasan virtual. Yang berjalan di sana adalah library robot yang sama, bukan
tiruan. Blok Mind+ dan pengiriman program blok ke robot belum kami uji langsung.

**Angka kunci:** 29 blok Mind+, 18 blok simulator.

**Asal angka:**
- 29 dan 18 blok: "Jumlah blok yang kami buat. Daftarnya ada di panduan blok dan di halaman simulator."
- 10 contoh program: "Sepuluh contoh di simulator kami jalankan lagi 16 Desember, semuanya lulus."

## Slide 17

**Hasil simulasi** · Adhityanoval Dewa Mahendra · 0:40

**[Putar video, sambil bicara]** Sebelum robot jadi, logika rutenya kami uji di CoppeliaSim, di arena grid empat kali empat.
Rute contoh selesai dalam 8,30 detik, dan robot berhenti 12,6 milimeter dari tujuan. Rute terpendek dengan halangan selesai
dalam 5,69 detik, berhenti 11,2 milimeter dari tujuan. Batas kami 30 milimeter, jadi keduanya lulus. Ini membuktikan logikanya,
tetapi belum membuktikan kinerja robot aslinya.

**Angka kunci:** 12,6 mm dan 11,2 mm, batas 30 mm.

**Asal angka:**
- 8,30 dan 5,69 detik: "Waktu simulasi dari start sampai robot berhenti, dicatat otomatis oleh program simulasi."
- 12,6 dan 11,2 milimeter: "Jarak pusat robot ke titik tujuan saat berhenti, dari catatan simulasi yang sama."
- 30 milimeter: "Sasaran keenam kami. Lebih kecil dari kubus lomba 40 milimeter, supaya kubus tetap di depan robot."
- 25 dari 25: "Uji 2D, lima kecepatan dari 0,3 sampai 0,7 meter per detik, masing-masing lima kali dengan gangguan acak berbeda."

## Slide 18

**Realisasi robot dan uji per bagian** · Adhityanoval Dewa Mahendra · 0:35

Ini robot yang sudah kami rakit. Kami mengujinya per bagian sejak 4 Desember. ESP32 menyala, kedua motor berputar, dan robot
sudah bisa dikemudikan dari halaman web. Kami menemukan lima masalah yang sudah diatasi, misalnya motor kiri yang berputar
terbalik. Yang belum selesai ada dua: velg yang masih longgar di as motor, dan papan sensor. Kendalanya akan dijelaskan
Mararevi.

**Angka kunci:** 5 masalah sudah diatasi, 2 belum.

**Asal angka:**
- 5 masalah: "Solderan tombol, kaki D1 dan Q1, resistor pembagi baterai, arah motor kiri, dan penyimpanan kalibrasi."
- 6,7 volt padahal 8 volt: "Program mengira resistornya 12 kilo-ohm, ternyata terpasang 10 kilo-ohm. Pembaginya kami betulkan di
  firmware menjadi 110 banding 10."
- Velg: "Lubang as 3,25 milimeter masih longgar. Versi berikutnya 3,3 milimeter dengan tiga rusuk penjepit, belum dicetak."

## Slide 19

**Kendala jadwal dan perencanaan** · Mararevi Subagyo · 0:45

Ada dua kendala besar selama pengerjaan. Pertama, jadwal kami mundur karena PCB utama harus dicetak ulang. Rancangan awal kami memakai PTH,
yaitu lubang yang dindingnya berlapis tembaga, sedangkan tempat cetaknya tidak menyediakan itu. Papannya kami rancang ulang tanpa PTH, dan
perakitannya mundur sekitar satu minggu. Kedua, kami salah merencanakan komponen di PCB sensor: tidak ada LED yang menyinari lantai.
Akibatnya garis sulit terbaca, dan kalibrasinya harus dibantu senter. Gantinya sudah kami rancang dengan dua belas LED menghadap ke
bawah, tetapi belum dicetak.

**Angka kunci:** perakitan mundur ±1 minggu.

**Asal angka:**
- ±1 minggu: "Mulai menyolder PCB pertama 1 Desember, PCB utama pengganti baru kami ambil 8 Desember. Tanggalnya dari logbook."
- 51 via: "Jumlah lubang penghubung sisi atas dan bawah di berkas PCB utama. Karena tidak berlapis tembaga, masing-masing diisi kawat dan disolder di
  dua sisi."
- 12 LED: "Satu LED untuk tiap sensor."
- Kalau ditanya "QRE1113 kan sudah punya LED?": "Betul, ada LED inframerah kecil di dalamnya. Di robot kami itu belum cukup: garis baru terbaca
  jelas setelah disinari senter."
- Kalau ditanya "tanpa senter kok tetap sampai finish?": "Karena batas putih dan hitamnya sudah disimpan saat kalibrasi dengan senter."

## Slide 20

**Uji awal di robot** · Mararevi Subagyo · 0:45

Kemarin malam robotnya kami uji. Kalibrasi berhasil setelah diulang, dan robot berhenti sendiri satu detik setelah garis
hilang. Tetapi waktu kami jalankan rute uji simpang tiga kali, rutenya selesai hanya sekitar satu detik. Ternyata simpang sudah
terbaca lima milidetik setelah mulai, padahal itu simpang palsu. Lihat gambarnya: S7 melihat garis, dan S11 ikut membaca angka
yang sama, padahal jaraknya 32 milimeter dan garisnya cuma 20 milimeter.

**Angka kunci:** simpang palsu terbaca 5 ms setelah mulai.

**Asal angka:**
- 1,04, 0,99, dan 0,99 detik: "Dicatat robot sendiri, muncul di halaman web setiap rute selesai."
- 5 milidetik: "Dari log konsol robot pada percobaan pertama."
- 1 detik: "Pesan robot 'stop, garis hilang 1 detik'. Batasnya memang 1.000 milidetik di firmware, sasarannya paling lama 1 detik."
- 32 milimeter: "S7 ke S11 ada empat jarak, masing-masing 8 milimeter."
- 0 sampai 1000: "Nilai sesudah kalibrasi. Nol berarti putih, seribu berarti hitam."

## Slide 21

**Kendala sensor: penyebab** · Mararevi Subagyo · 0:35

Lalu kami uji kanal multiplexer satu per satu dari halaman web. Ada delapan pasang kanal yang hanya berbeda di satu bit, yaitu
bit S2. Ternyata delapan-delapannya membaca angka yang hampir sama. Kanal 8 membaca 2581, kanal 12 membaca 2578. Bahkan kanal 14
yang kosong membaca angka yang sama dengan S9. Berarti bit S2 selalu nol. Kami cek dengan multimeter, dan benar: kaki 14, jalur
MUX_S2, terhubung singkat ke kaki 15, yaitu ground. Akibatnya, hanya enam dari dua belas sensor yang terbaca di kanalnya sendiri.

**Angka kunci:** 8 dari 8 pasang kanal bernilai sama, 6 dari 12 sensor terbaca benar.

**Asal angka:**
- 8 pasang: "Multiplexer punya 16 kanal dan 4 bit pemilih. Kalau satu bit mati, 16 kanal tinggal 8 pasang."
- 2581 dan 2578: "Nilai mentah dari ESP32, skalanya 0 sampai 4.095, dari uji kanal 16 Desember."
- 4.095: "ADC ESP32 12 bit, jadi dua pangkat dua belas, dikurangi satu."
- Bit S2 bernilai 4: "Bit pemilih bernilai 1, 2, 4, dan 8. Jadi kanal 12 tanpa bit 4 menjadi kanal 8."
- 6 sensor: "S1, S2, S7, S8, S9, dan S10. S5, S6, S11, dan S12 hanya salinan, S3 dan S4 membaca kanal kosong."

## Slide 22

**Kendala sensor: solusi dan rencana penerapan** · Mararevi Subagyo · 0:45

Kabar baiknya, penyebabnya sudah ketemu. Solusinya, hubung singkat itu dihilangkan, lalu dua belas sensor dikalibrasi ulang.
Pembersihan solder pertama sudah kami coba, tetapi kedua kaki masih terhubung. Jadi solusinya belum berhasil kami terapkan.
Berikutnya, kami bersihkan sisi dalam kakinya. Kalau masih terhubung, kaki 14 kami angkat dan kami sambung langsung ke
konektor. Cadangannya, papan sensor pengganti sudah selesai dirancang, tetapi belum dicetak. Perbaikan kami nyatakan berhasil
kalau multimeter tidak berbunyi lagi, dan tiap sensor bereaksi sendiri saat garis lewat di bawahnya.

Tadi pagi dua belas sensornya lolos kalibrasi, tetapi di rekaman pukul 02.54 tiga sensor nilainya masih kembar dengan sensor lain. Jadi kaki 14
dan 15 tetap akan kami perbaiki.

**Angka kunci:** 1 hubung singkat yang harus dihilangkan, 12 sensor dikalibrasi ulang.

**Asal angka:**
- 12 sensor dikalibrasi ulang: "Kalibrasi yang tersimpan berisi angka sensor yang salah, jadi semuanya harus diulang."
- Sela kaki 0,77 milimeter: "Jarak antarkaki IC 1,27 milimeter, dikurangi lebar pad 0,5. Sela sesempit itu mudah dijembatani solder."
- Papan pengganti: "Namanya PCB sensor THT revisi A. Pemeriksaan desainnya 0 error, dan hanya butuh 8 via."
- Tanggal selesai: "[Sepakati dulu. Belum ditetapkan kelompok.]"

## Slide 23

**Hasil uji robot, 17 Desember** · Mararevi Subagyo · 0:30

Tadi pagi robotnya kami uji lagi. Sepuluh kali jalan, sepuluh kali sampai finish: lima dengan senter, lima tanpa senter. Lintasannya
masih pendek, 30 sampai 65 sentimeter. Kalibrasinya
kami lakukan dengan senter, karena sebelumnya tanpa senter robot sering keluar jalur. Batas putih dan hitamnya tersimpan di robot, jadi tetap dipakai
setelah senter dilepas. Persimpangan kami uji tiga kali, dua benar dan satu salah, jadi belum memenuhi target 95 persen. Waktu berhenti saat garis hilang terbaca sekitar sebelas per
seratus detik, tetapi angka ini masih kami periksa ulang karena tidak cocok dengan batas satu detik di firmware.

**Angka kunci:** 10 dari 10 jalan sampai finish, 2 dari 3 simpang benar.

**Asal angka:**
- 10 dari 10: "Dihitung langsung saat uji. Catatannya di Tabel 2.24 laporan."
- 1.545 sampai 2.574: "Nilai hitam dikurangi putih tiap sensor di halaman kalibrasi. Batas OK di firmware 1.000."
- 30 sampai 65 sentimeter: "Panjang lintasan ujinya 60, 45, 30, 50, dan 65. Waktunya tidak kami catat, jadi kecepatannya belum ada."
- 67 persen: "Dua dibagi tiga. Ulangannya masih sedikit, targetnya minimal 40 simpang."
- 0,11 detik: "Rata-rata 0,10, 0,12, dan 0,11 detik, dibaca dari video HP."
- PWM 65: "Skalanya 0 sampai 255. Kami pakai pelan dulu supaya aman; kecepatannya belum kami ukur."

## Slide 24

**Status sasaran** · Mararevi Subagyo · 0:25

Dari sepuluh sasaran, baru satu yang lulus, yaitu biaya, dan itu berdasarkan rencana anggaran. Delapan sasaran kinerja belum
terbukti. Ujinya sudah kami mulai dan robot sudah sampai finish, tetapi kecepatan dan akurasinya belum kami ukur. Dokumentasi masih kami lengkapi. Kami sengaja menulis "belum terbukti", karena simulasi
dan perhitungan tidak bisa menggantikan pengujian robot.

**Angka kunci:** 1 dari 10 sasaran lulus.

**Asal angka:**
- 1 dari 10: "Dari tabel status sasaran, per 17 Desember. Yang lulus sasaran kesembilan, biaya di bawah satu juta."
- 8 belum terbukti: "Sasaran satu sampai delapan: akurasi, kecepatan, keterulangan, persimpangan, rute, titik berhenti, garis
  hilang, dan baterai lemah."
- Angka pendukung: "Semua angka simulasi di tabel ini hanya pendukung, bukan hasil ukur."

## Slide 25

**WBS (1/2)** · Mararevi Subagyo · 0:15

Ini pembagian kerja kami dari WBS. Tahap persiapan dan perancangan sudah selesai semua, dari studi literatur sampai desain PCB
dan mekanik.

**Angka kunci:** 100% untuk persiapan dan perancangan.

**Asal angka:**
- 100%: "Rata-rata sub-pekerjaan di WBS. Semua sub-pekerjaan di dua tahap itu sudah selesai."

## Slide 26

**WBS (2/2)** · Mararevi Subagyo · 0:20

Implementasi sudah 92 persen. Pengujian sudah dimulai, tetapi hasilnya belum bagus karena kendala sensor tadi, jadi baru
separuh. Laporan, manual, dan arsip desain masih kami lengkapi.

**Angka kunci:** implementasi 92%, uji sasaran 50%.

**Asal angka:**
- 92%: "Rata-rata lima kelompok pekerjaan implementasi: 100, 93, 82, 95, dan 92 persen."
- 50%: "Isian kemajuan kelompok. Ujinya sudah dimulai, tetapi belum ada yang memenuhi target dan harus diulang."

## Slide 27

**Anggaran dan jadwal (WBS)** · Mararevi Subagyo · 0:40

Rencana anggaran kami Rp937.390, jadi masih tersisa Rp62.610 dari batas satu juta. Setelah itu ada perubahan, misalnya PCB
dicetak ulang dan BMS diganti. Karena itu realisasi dari nota masih kami rekap, dan angkanya belum kami klaim. Untuk jadwal,
yang tersisa paling besar adalah mengulang pengujian sasaran setelah sensor diperbaiki.

**Angka kunci:** Rp937.390, sisa Rp62.610.

**Asal angka:**
- Rp937.390: "Elektrikal Rp862.390, mekanik Rp50.000, timah dan flux Rp25.000. Harganya dicek di toko online 27 Oktober, tetapi
  beberapa, seperti cetak PCB, masih perkiraan."
- Rp62.610: "Satu juta dikurangi Rp937.390, sekitar 6,3 persen."
- Persen di WBS (kalau tampil di slide): "Persen itu isian kemajuan dari kelompok, bukan hasil uji sasaran."
- Nomor pekan: "Di laporan, pekan satu dihitung dari 31 Agustus. Di spreadsheet WBS, minggu satu dihitung dari 21 September."

## Slide 28

**Analisis bahaya** · Mararevi Subagyo · 0:35

Kami menilai dua belas kemungkinan kegagalan. Tiap kegagalan diberi angka risiko: keparahan, dikali kekerapan, dikali kesulitan
deteksi. Tiga yang tertinggi adalah sensor, 224; baterai terkuras, 180; dan velg lepas, 168. Risiko tertinggi itu benar-benar
terjadi pada kami. Sebagian pencegahan sudah terpasang, tetapi untuk ketiganya belum lengkap, dan itu pekerjaan kami berikutnya.

**Angka kunci:** risiko tertinggi 224.

**Asal angka:**
- 224: "Keparahan 7, kekerapan 8, kesulitan deteksi 4. Tujuh dikali delapan dikali empat."
- 180: "Sembilan dikali empat dikali lima."
- 168: "Enam dikali tujuh dikali empat."
- Skor 1 sampai 10: "Skornya penilaian kami dari kejadian selama pengerjaan. Sepuluh berarti paling parah, paling sering, atau
  paling sulit dideteksi."

## Slide 29

**Kesimpulan dan langkah berikutnya** · Mararevi Subagyo · 0:35

Kesimpulannya, PCB, badan, firmware, dan simulator sudah jadi, dan logika rutenya lulus di simulasi. Tadi pagi robotnya juga sampai
finish sepuluh dari sepuluh jalan. Yang belum terbukti adalah kecepatan, akurasi, dan rutenya di robot. Langkah berikutnya tiga: memperbaiki hubung singkat di papan sensor, mengkalibrasi ulang dua belas
sensor, lalu menjalankan robot tiga kali berturut-turut. Setelah itu robot kami siapkan untuk lomba IARC, 9 dan 10 Januari 2027.

**Angka kunci:** 3 kali jalan berturut-turut tanpa perbaikan.

**Asal angka:**
- 3 kali: "Syarat butir 5 di pedoman PjBL, harus berturut-turut tanpa perbaikan di antaranya."
- 9 dan 10 Januari 2027: "Jadwal lomba IARC Smart Robotics tingkat SD."

## Slide 30

**Terima kasih** · Mararevi Subagyo · 0:20

Sekian dari kami. Terima kasih kepada Ibu Fira Aulia dan Bapak Ibu penguji. Kami siap menjawab pertanyaan, dan berkasnya sudah
terbuka di laptop kalau ingin dicoba langsung.

**Angka kunci:** tidak ada angka baru.

**Asal angka:**
- "Semua angka tadi bisa kami tunjukkan berkasnya."

## Lampiran A–C

**Rincian RAB** · dibuka hanya kalau ditanya · dijawab siapa saja

Ini rincian rencana anggaran kami per barang. Porsi terbesar cetak PCB Rp200.000, lalu dua belas sensor Rp180.000, dua motor
Rp110.000, baterai Rp94.990, dan ESP32 Rp65.900.

**Asal angka:**
- Rp180.000: "Dua belas sensor, masing-masing Rp15.000."
- Rp110.000: "Dua motor dengan encoder, masing-masing Rp55.000."
- Rp94.990: "Satu paket isi dua sel 18650."
- Rp200.000: "Perkiraan cetak dua papan dengan ongkos kirim. Cetak ulangnya belum masuk angka ini."
- Tautan toko: "Ada di Project Charter bagian delapan. Cetak PCB, komponen pendukung, roda, ball caster, baut, dan timah masih
  perkiraan, dan tautan toko multiplexer belum dicantumkan."
