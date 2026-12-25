# Logbook mingguan perseorangan: pekan 16

Draf untuk template Lampiran C pedoman PjBL (Google Doc). Menit praktik, capaian, dan paraf diisi sendiri dan oleh pembimbing lapangan.

| | |
|---|---|
| Nama dan NRP | Mararevi Subagyo (2040241036) |
| Kelompok dan jalur | P01-5 / Mobile Robot (Track 2) |
| Pekan ke | 16 (14/12–22/12/2026) |
| Peran pekan ini | Project Manager; Firmware & kendali; Elektronik & PCB |

**Jam dan capaian praktik** (menit dari 1020, capaian, paraf): menit 1020 dari 1020 (100%), capaian: Troubleshooting sensor/encoder, uji fisik 34 rekaman data logger, laporan akhir, PPT & poster; paraf diisi pembimbing lapangan.

## Apa yang saya kerjakan pekan ini

- 14/12: menguji motor (motor kiri terbalik, diperbaiki di firmware) dan bacaan sensor (S7–S12 tidak stabil); memperbaiki bug kalibrasi; membuat halaman kontrol web berbentuk menu dan alat rekam sensor; membuat simulator web Blockly (18 blok WebAssembly) dan checklist uji; merancang PCB sensor THT rev A beserta dudukannya.
- 15/12: uji sentuh jari pada PCB sensor dan uji penerangan tambahan dengan senter (garis terbaca baik); menyiapkan titik ukur +3V3 dan MUX_S3; merevisi draf laporan akhir sesuai kondisi robot terbaru.
- 16/12: mengaudit laporan akhir Google Docs; menguji 16 kanal multiplexer lewat halaman web dan menemukan bit MUX_S2 selalu 0 akibat hubung singkat kaki 14 (MUX_S2) dan kaki 15 (E/GND); memperbarui contoh rute arena IARC di PPT presentasi.
- 17/12: memanaskan IC multiplexer dengan heat blower dan menyambung ulang kabel GND konektor 8 pin sensor yang putus hingga 12 sensor terbaca kembali; menambahkan fitur rem di cabang pada firmware; melakukan uji jalan awal (10/10 sampai finish, simpang 2/3) dan presentasi progres pertama dengan masukan dosen untuk melengkapi data uji fisik.
- 18/12: melacak jalur encoder kiri dan menemukan arah encoder kanan terbalik (diperbaiki di firmware ENC_R_INVERT = false); menambahkan fitur uji encoder/kalibrasi motor (Diag.cpp) dan siaran sensor real-time Server-Sent Events (/e) pada halaman kontrol web.
- 19/12: menambahkan penghalus kendali PD (filter D dan zona mati), memperbaiki bug millis() | 1 penyebab berhenti sesaat saat garis hilang, menyetel batas berhenti garis hilang 350 ms dan pemutus baterai lemah < 6,4 V, serta mengevaluasi resistor pull-up sensor 6,8 kΩ vs 12 kΩ.
- 20/12: mengunci kalibrasi gabungan dan menambahkan kompensasi geser lantai otomatis; menemukan penyebab crash Wi-Fi pada flash 80 MHz lalu memperbaikinya dengan build flash 40 MHz; menambahkan data logger LittleFS 25 Hz (Kotak.cpp) beserta skrip ekspor USB.
- 21/12: melaksanakan pengujian fisik penuh di Arena Mini Cobot ITS (34 rekaman data logger pagi dan sore, 3 ulangan lurus berturut-turut, 12 uji berhenti garis hilang, uji cutoff baterai, perekaman video demo v6, dan penimbangan massa aktual); mengolah 4 grafik 300 DPI dan melengkapi Bab 2.2.20, Kesimpulan, serta pemadatan PPT Canva.
- 22/12: menerapkan 12 halaman revisi dosen dan 4 poin Sidang PjBL pada Laporan Akhir Google Docs (diagram blok kendali single-loop PD tanpa encoder, arsitektur sistem 3 kode garis/warna, flowchart gabungan, PCB board interface, peta arena Finish 2 cabang tiga, dan rincian sumber rumus posisi garis −1000..+1000); melakukan audit konsistensi 12 poin, membuat poster akhir PjBL, dan merapikan repositori GitHub.

## Hasil ukur atau hitung yang saya peroleh, beserta angkanya

- Bacaan awal 14/12 di putih S1–S12: 621/42/5/47/629/50/64/50/45/2293/75/42 (S10 lemah); pemeriksaan 16–17/12 menemukan kaki 14–15 mux terhubung singkat dan kaki 12 (GND) 3,4 V karena kabel GND putus.
- Uji boot flash 40 MHz (20/12): 15/15 kali menyala ulang tanpa crash (sebelumnya 10/15 crash pada 80 MHz), hotspot LFM-X1 siap dalam ±0,8 s.
- Massa timbang aktual robot (21/12): 270 g (80 g di bawah batas 350 g); dimensi 20,7 × 11,7 × 3,7 cm; biaya RAB Rp937.390 (hemat 53% dari kit pembanding ±Rp1.999.999).
- Data logger ESP32 (21/12, 34 rekaman total 472,9 s): berhenti saat garis hilang 12/12 LULUS dalam 352–419 ms (rata-rata 378 ms, target ≤ 1.000 ms); respons PD terbaik (j0011) garis terbaca 95% waktu dengan simpangan rata-rata 4,1 mm selama 12,9 s.
- Uji lintasan fisik (21/12): 3 ulangan lurus berturut-turut (j0008–j0010) 8,2 / 8,6 / 8,6 s (SD 2,7%, kecepatan ±0,08–0,1 m/s; SD seluruh rekaman 12,4%), error berhenti ±18–22 mm (≤ 30 mm), path planning 5/6 percobaan (83%), dan cutoff baterai aktif di bawah 6,4 V (3,2 V/sel).
- Rekap 10 sasaran akhir PjBL: 5 LULUS (error berhenti, berhenti garis hilang, cutoff baterai, biaya, dokumentasi), 4 GAGAL (kecepatan, keterulangan, deteksi persimpangan, path planning 10 rute penuh), dan 1 BELUM TERBUKTI (uji statis kertas milimeter).

## Kesulitan yang saya temui dan bagaimana saya menanganinya

- Sensor S7–S12 tidak stabil dan beberapa kanal kembar: dugaan awal jalur MUX_S3 gugur; pemeriksaan kontinuitas menemukan hubung singkat kaki 14–15 multiplexer (MUX_S2 ke GND) serta kabel GND konektor sensor putus. Ditangani dengan penyambungan kabel GND, heat blower, penguncian kalibrasi gabungan + kompensasi geser lantai, dan catatan pembersihan permanen pada revisi berikutnya.
- Velg lepas dari as, motor kiri & encoder kanan terbalik, serta bug millis() | 1 memicu berhenti palsu: lubang velg diberi rusuk penjepit, arah dibetulkan lewat konstanta MOTOR_L_INVERT dan ENC_R_INVERT = false, dan pencatat waktu diganti lfStampMs().
- ESP32 berulang kali crash saat menyalakan Wi-Fi: disebabkan setelan flash 80 MHz; diselesaikan dengan build ulang mode flash 40 MHz.
- Kecepatan fisik rendah (±0,08–0,1 m/s) karena titik berat baterai 2× 18650 di belakang poros roda serta lintasan banner kurang rata memicu deteksi simpang palsu: dicatat apa adanya pada evaluasi laporan sebagai dasar rancangan ulang LFM X2.

## Rencana pekan berikutnya

- Menuntaskan serah terima seluruh berkas akhir PjBL (laporan akhir, logbook, presentasi, dan poster) serta melanjutkan pengembangan LFM X2: memindahkan baterai atau beralih ke LiPo 2S di depan poros roda (target ≥ 0,5 m/s), PCB full-SMD dengan pembersihan permanen pin 14–15 multiplexer, filter durasi deteksi persimpangan, dan uji statis kertas milimeter.

## Bukti dokumentasi gambar

- Simulator web, checklist uji, PCB sensor THT, titik ukur PCB sensor, peta Arena Mini Cobot ITS (Finish 2 bercabang tiga), grafik data logger ESP32 (uji garis hilang 12/12 & respons PD j0011), serta diagram blok kendali dan arsitektur sistem revisi akhir.
- Gambar di Google Doc: [simulator web](gambar/2026-12-14-simulator-web.png), [checklist uji](gambar/2026-12-14-checklist.png), PCB sensor THT rev A, titik ukur PCB sensor, peta arena uji (`../laporan/gambar/peta-arena-uji-lfm.png`), grafik uji garis hilang & respons PD j0011 (`../data-uji/bahan-lengkap-21-12/grafik/`), diagram blok kendali & arsitektur sistem (`../diagram-drawio/pratinjau/`).
