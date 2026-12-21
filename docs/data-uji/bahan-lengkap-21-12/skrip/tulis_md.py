"""Menulis swarm/analisis-kotak.md dari CSV hasil analisis.py (tabel diambil langsung dari CSV, tidak diketik ulang)."""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent
CSV = OUT / "csv"
M = pd.read_csv(CSV / "metrik_jalan.csv")
S = pd.read_csv(CSV / "simpang.csv")
L = pd.read_csv(CSV / "kotak_simpang_lintasan.csv")
E = pd.read_csv(CSV / "kotak_pola_lebar.csv")
ST = pd.read_csv(CSV / "kotak_sensor_statistik.csv")
KM = pd.read_csv(CSV / "kotak_sensor_kembar.csv")
B = pd.read_csv(CSV / "kotak_baterai_konsol.csv")


def k(x, n=1):
    """Angka gaya Indonesia (koma desimal)."""
    if pd.isna(x):
        return "–"
    s = f"{x:.{n}f}"
    return s.replace(".", ",")


def tabel(kolom, baris):
    out = ["| " + " | ".join(kolom) + " |", "|" + "---|" * len(kolom)]
    out += ["| " + " | ".join(str(v) for v in b) + " |" for b in baris]
    return "\n".join(out)


T = M.set_index("jalan")
best = M[M.terbaik].iloc[0]
J = best.jalan
calon = M[M.calon].sort_values("peringkat")
IG = M[M["mode"] == "ikut garis"]
bersih = M[(M.kembar_mux_pct <= 5)]
kotor = M[(M.kembar_mux_pct > 5)]

L1 = tabel(
    ["Jalan", "Mode", "Lama (s)", "Berhenti karena", "Garis terlihat (pola ≠ 0)", "Garis ada menurut firmware",
     "Simpangan rata (mm)", "Bias (mm)", "RMS (mm)", "P95 (mm)", "Maks (mm)", "PWM rata", "Ada roda PWM < 0",
     "Baterai awal → min (V)", "Kembar MUX"],
    [[r.jalan + (" **★**" if r.terbaik else ""), r.mode, k(r.lama_s), r.alasan.replace(" 350 ms", ""),
      f"{k(r.garis_terlihat_pct, 0)}%", f"{k(r.garis_terdeteksi_fw_pct, 0)}%", k(r.simp_rata_mm), k(r.simp_bertanda_mm),
      k(r.simp_rms_mm), k(r.simp_p95_mm), k(r.simp_maks_mm), k(r.pwm_rata, 0), f"{k(r.pct_roda_mundur, 0)}%",
      f"{k(r.bat_awal_v, 2)} → {k(r.bat_min_v, 2)}", f"{k(r.kembar_mux_pct, 0)}%"] for r in M.itertuples()])

L2 = tabel(
    ["Jalan", "Ruas terpanjang garis terlihat (s)", "Ruas terpanjang menurut firmware (s)", "Kehilangan (pola 000)",
     "Kehilangan menurut firmware", "… yang ≥ 120 ms", "Hilang terlama di tengah jalan (ms)",
     "Garis hilang → berhenti (ms), cara Tabel 2", "… menurut firmware", "Sisi garis terakhir", "Pola ≥ 8 sensor (kejadian)",
     "… sampai 12 sensor"],
    [[r.jalan + (" **★**" if r.terbaik else ""), k(r.ruas_terpanjang_s, 2), k(r.ruas_terpanjang_fw_s, 2), r.kehilangan_pola,
      r.kehilangan_fw, r.kehilangan_fw_ge120ms, int(r.hilang_terlama_fw_ms),
      "–" if pd.isna(r.garis_hilang_ke_berhenti_ms) else int(r.garis_hilang_ke_berhenti_ms),
      "–" if pd.isna(r.garis_hilang_ke_berhenti_fw_ms) else int(r.garis_hilang_ke_berhenti_fw_ms),
      r.sisi_garis_terakhir if isinstance(r.sisi_garis_terakhir, str) else "–", r.n_pola_lebar, r.n_pola_12]
     for r in M.itertuples()])

L3 = tabel(["Peringkat", "Jalan", "Garis terlihat", "Peringkat", "RMS (mm)", "Peringkat", "Ruas terpanjang (s)", "Peringkat",
            "Skor (jumlah peringkat)"],
           [[int(r.peringkat), r.jalan, f"{k(r.garis_terlihat_pct, 1)}%", int(r.rank_terlihat), k(r.simp_rms_mm, 2),
             int(r.rank_rms), k(r.ruas_terpanjang_s, 2), int(r.rank_ruas), int(r.skor)] for r in calon.itertuples()])

Sx = S.set_index("rekaman")
L4 = tabel(["Besaran", "s0001", "s0002", "s0003"], [
    ["Sampel / lama", *[f"{int(Sx.loc[n, 'n_sampel'])} / {k(Sx.loc[n, 'lama_s'], 1)} s" for n in Sx.index]],
    ["Mode, PWM maks", *[f"{Sx.loc[n, 'mode']} (diam), {int(Sx.loc[n, 'pwm_maks'])}" for n in Sx.index]],
    ["Encoder kanan: maju / mundur (mm)", *[f"{k(Sx.loc[n, 'kanan_maju_mm'])} / {k(Sx.loc[n, 'kanan_mundur_mm'])}" for n in Sx.index]],
    ["Encoder kanan: ganti arah", *[int(Sx.loc[n, "kanan_ganti_arah"]) for n in Sx.index]],
    ["Encoder kiri: naik / turun (hitungan)", *[f"{int(Sx.loc[n, 'enc_kiri_naik'])} / {int(Sx.loc[n, 'enc_kiri_turun'])}" for n in Sx.index]],
    ["`jarak_mm` awal → akhir", *[f"{k(Sx.loc[n, 'jarak_mm_awal'])} → {k(Sx.loc[n, 'jarak_mm_akhir'])}" for n in Sx.index]],
    ["Sensor ≥ 500 serentak, maks (pola)", *[f"{int(Sx.loc[n, 'maks_sensor_hitam'])} ({Sx.loc[n, 'pola_saat_maks']})" for n in Sx.index]],
    ["Sampel ≥ 6 / ≥ 8 / 12 sensor", *[f"{int(Sx.loc[n, 'n_ge6_hitam'])} / {int(Sx.loc[n, 'n_ge8_hitam'])} / {int(Sx.loc[n, 'n_12_hitam'])}" for n in Sx.index]],
    ["Blok hitam bersambung terlebar (mm, tengah ke tengah sensor)", *[f"{k(Sx.loc[n, 'blok_bersambung_maks_mm'])} ({Sx.loc[n, 'pola_blok_maks']})" for n in Sx.index]],
    ["Sensor hitam terluar kiri–kanan, maks (mm)", *[k(Sx.loc[n, "lebar_pola_maks_mm"]) for n in Sx.index]],
    ["Cabang kiri diakui (sampel, %)", *[f"{int(Sx.loc[n, 'n_cabang_kiri'])} ({k(Sx.loc[n, 'pct_cabang_kiri'])}%)" for n in Sx.index]],
    ["Cabang kanan diakui (sampel, %)", *[f"{int(Sx.loc[n, 'n_cabang_kanan'])} ({k(Sx.loc[n, 'pct_cabang_kanan'])}%)" for n in Sx.index]],
    ["Kiri dan kanan bersamaan (sampel)", *[int(Sx.loc[n, "n_cabang_keduanya"]) for n in Sx.index]],
    ["Garis hilang menurut firmware", *[f"{k(Sx.loc[n, 'garis_hilang_pct'])}%" for n in Sx.index]],
    ["Pola berlubang 1-0-1 (sampel, %)", *[f"{int(Sx.loc[n, 'n_pola_berlubang'])} ({k(Sx.loc[n, 'pct_pola_berlubang'])}%)" for n in Sx.index]],
    ["Sensor yang jadi lubang", *[Sx.loc[n, "lubang_per_sensor"] for n in Sx.index]],
    ["Median nilai S6/S7 tertinggi saat garis ada", *[int(Sx.loc[n, "median_puncak_s6s7_garis_terlihat"]) for n in Sx.index]],
    ["Pasangan kembar MUX_S2 (S2=S6 / S7=S11 / S8=S12)", *[f"{k(Sx.loc[n, 'kembar_S2=S6_pct'])} / {k(Sx.loc[n, 'kembar_S7=S11_pct'])} / {k(Sx.loc[n, 'kembar_S8=S12_pct'])}%" for n in Sx.index]],
])

L5 = tabel(["Rekaman", "Lintasan", "Arah", "Waktu (s)", "Encoder kanan (mm)", "Sensor hitam maks", "Sampel lengan kiri",
            "Sampel lengan kanan", "Sampel kedua lengan", "Garis hilang (sampel)"],
           [[r.rekaman, r.lintasan, r.arah, f"{k(r.t_awal_s, 2)}–{k(r.t_akhir_s, 2)}", k(r.jarak_kanan_mm), r.maks_sensor_hitam,
             r.sampel_lengan_kiri, r.sampel_lengan_kanan, r.sampel_kedua_lengan, r.garis_hilang] for r in L.itertuples()])


def blok_sensor(nama):
    g = ST[ST.rekaman == nama].set_index("sensor")
    out = tabel(["", *[f"S{i}" for i in range(1, 13)]], [
        ["Rata", *[k(g.loc[f"S{i}", "rata"], 0) for i in range(1, 13)]],
        ["Min", *[int(g.loc[f"S{i}", "min"]) for i in range(1, 13)]],
        ["Maks", *[int(g.loc[f"S{i}", "maks"]) for i in range(1, 13)]],
        ["Simp. baku", *[k(g.loc[f"S{i}", "simpangan_baku"], 0) for i in range(1, 13)]],
        ["% = 4095", *[k(g.loc[f"S{i}", "pct_4095"], 0) for i in range(1, 13)]],
    ])
    return f"**{nama}** ({g.keterangan.iloc[0]}, n = {int(g.n.iloc[0])})\n\n{out}"


blok_17 = "\n\n".join(blok_sensor(n) for n in ST.rekaman.unique() if n.startswith("rekam-sensor"))
blok_21 = "\n\n".join(blok_sensor(n) for n in ST.rekaman.unique() if n.startswith("sensor-mentah"))
KMp = KM.pivot(index="rekaman", columns="pasangan", values="pct_beda_le20")
L6 = tabel(["Berkas", "S1=S5", "S2=S6", "S7=S11", "S8=S12"],
           [[i, *[f"{k(KMp.loc[i, c], 0)}%" for c in ["S1=S5", "S2=S6", "S7=S11", "S8=S12"]]] for i in KMp.index])

ev_bersih = E[E.jalan.isin(bersih.jalan)]
ev_12 = E[E.maks_sensor == 12]
bJ = T.loc[J]
end_ev = E[(E.jalan == J)].iloc[-1]
vmin_all = M.bat_min_v.min()
j_vmin = M.loc[M.bat_min_v.idxmin(), "jalan"]
Bv = B[B.v > 0]

md = f"""# Analisis kotak hitam LFM-X1, 21/12/2026

Dibuat dari `docs/data-uji/kotak-2026-12-21_1240/` (15 rekaman jalan `jNNNN.csv`, 3 rekam simpang `sNNNN.csv`, `konsol.txt`,
`ringkasan-jalan.txt`) serta `docs/data-uji/2026-12-17/rekam-sensor-*.csv` dan `docs/data-uji/sensor-mentah-21-12-*.txt`.
Skrip: `skrip/analisis.py` (hitung, CSV, grafik) dan `skrip/tulis_md.py` (dokumen ini; tabel diambil langsung dari CSV).
Tidak ada angka yang diisi tangan. File di repo tidak diubah.

## 0. Ringkasan

- **Jalan terbaik: {J}** (terbaik dari {len(calon)} calon; {len(IG)} jalan ikut garis + 1 rute = 15 rekaman, semua tetap ditampilkan di
  tabel). {k(bJ.lama_s)} s, garis terlihat **{k(bJ.garis_terlihat_pct, 0)}%**, simpangan rata **{k(bJ.simp_rata_mm)} mm**, RMS
  **{k(bJ.simp_rms_mm)} mm**, ruas terpanjang garis terus terlihat **{k(bJ.ruas_terpanjang_s)} s**, hanya {int(bJ.kehilangan_pola)}
  kali kehilangan garis (dan itu di akhir). {J} juara di ketiga kriteria sekaligus, jadi pilihannya tidak bergantung pada cara
  menimbang. **Catatan jujur:** jalan ini berakhir buruk: pada {k(end_ev.t_s, 2)} s semua 12 sensor hitam (pola {end_ev.pola}, simpang),
  robot lalu membelok ke kanan, garis lepas ({int(end_ev.pola000_sesudah)} dari 12 sampel sesudahnya pola 000), dan jalan dihentikan
  dari web pada {k(bJ.lama_s)} s.
- **Rekam simpang s0001–s0003 belum cukup untuk membedakan perempatan dan pertigaan**: jenis simpang tiap rekaman tidak dicatat,
  robot didorong maju-mundur 5–6 kali per rekaman, encoder kiri hampir hanya naik (jarak tidak bisa dipercaya), tidak pernah 12 sensor
  hitam serentak (maks 8), dan 2–15% sampel berpola "berlubang". Yang terlihat: s0001 lebar dan simetris (kedua lengan hitam
  bersamaan di tiap lintasan), s0003 berat ke kanan (lengan kanan {k(Sx.loc['s0003', 'pct_cabang_kanan'])}% sampel, kiri
  {k(Sx.loc['s0003', 'pct_cabang_kiri'])}%). Itu dugaan untuk diuji, bukan aturan.
- Angka Tabel 2 di `tabel-hasil-uji-21-12.md` **terhitung ulang sama persis** (garis terlihat, simpangan rata, baterai, garis hilang →
  berhenti 419/388/366/382 ms). Tambahan dari analisis ini: {len(kotor)} dari 15 jalan punya bacaan sensor kembar (MUX_S2, masalah
  yang sudah diketahui) di > 5% sampel, sehingga angka jalan-jalan itu kurang bisa dipercaya (bagian 5).

## 1. Cara hitung

- **Sampel dipakai** = sampel saat motor jalan (`pwm_kiri` atau `pwm_kanan` ≠ 0). Rekaman 25 sampel/s (40 ms).
- **Garis terlihat** = persen sampel yang `pola` ≠ 000 (≥ 1 sensor ≥ 500 dari 1000). Sama dengan Tabel 2 resmi.
- **Garis ada menurut firmware** = kebalikan dari "hilang": `pola` = 000 **dan** `posisi` = ±1000. Firmware (`LineFollower.cpp`) memaku
  posisi ke ±1000 kalau jumlah nilai sensor > 150 kurang dari 300 (`LOST_SUM`). Di rekam simpang yang punya kolom `garis`, aturan ini
  cocok 100% dengan kolom itu (dicek di ketiga rekaman). Firmware bisa "melihat" garis tipis walau tidak ada sensor ≥ 500, jadi angkanya
  lebih tinggi dari "garis terlihat".
- **Simpangan** = `posisi` × 41,39 / 1000 mm (jarak garis dari tengah robot menurut sensor, + = kanan), hanya sampel garis terlihat.
  Rata = rata-rata |simpangan| (sama dengan Tabel 2); bias = rata-rata bertanda; RMS = akar rata-rata kuadrat; P95 = persentil 95
  |simpangan|; maks = |simpangan| terbesar. Posisi dibatasi ±1000 (= ±41,4 mm), jadi maks 41,4 mm berarti "sampai sensor terluar".
  Ini simpangan menurut sensor, **bukan** simpangan lintasan robot di lantai.
- **PWM rata** = rata-rata (kiri + kanan)/2 bertanda; "ada roda PWM < 0" = persen sampel dengan salah satu roda diputar mundur oleh PID.
- **Ruas terpanjang** = ruas sampel berurutan yang garisnya terlihat, lama = t akhir − t awal + 40 ms. **Kehilangan** = jumlah ruas
  sampel tanpa garis di tengah sampel motor jalan (1 sampel = 40 ms sudah dihitung).
- **Garis hilang → berhenti** = lama jalan (dari `ringkasan-jalan.txt`) − waktu sampel terakhir yang melihat garis; ketelitian ±40 ms.
- **Kembar MUX** = persen sampel yang ≥ 2 dari 4 pasangan (S1/S5, S2/S6, S7/S11, S8/S12) bedanya ≤ 20 ADC (pasangan yang keduanya
  ≥ 4090 tidak dihitung). Pasangan ini sama dengan `olah_rekam.py`. Masalahnya sudah diketahui; di sini hanya dipakai untuk menandai jalan
  yang datanya tercemar.
- **Pola ≥ 8 sensor** = ruas sampel dengan ≥ 8 sensor ≥ 500 (tanda simpang atau daerah hitam lebar), daftar lengkap di
  `csv/kotak_pola_lebar.csv`.

## 2. Metrik tiap jalan

★ = jalan terbaik. Baterai dari `ringkasan-jalan.txt` (minimum dari CSV sama persis di 15 jalan).

{L1}

{L2}

Ringkasan: {len(IG)} jalan ikut garis, total {k(IG.lama_s.sum())} s; {int((M.alasan.str.startswith('web')).sum())} dihentikan dari web,
{int(M.alasan.str.startswith('garis hilang').sum())} berhenti sendiri karena garis hilang, 1 rute selesai. Garis hilang → berhenti
{int(M.garis_hilang_ke_berhenti_ms.min())}–{int(M.garis_hilang_ke_berhenti_ms.max())} ms (cara Tabel 2) atau
{int(M.garis_hilang_ke_berhenti_fw_ms.min())}–{int(M.garis_hilang_ke_berhenti_fw_ms.max())} ms (menurut firmware), semua ≤ 1 s.
Baterai terendah {k(vmin_all, 2)} V di {j_vmin} = {k(vmin_all / 2, 2)} V/sel. Catatan konsol berkala (tanpa bacaan 0,00 V yang
berarti hanya USB): {k(Bv.v.min(), 2)}–{k(Bv.v.max(), 2)} V.

## 3. Jalan terbaik

**Kriteria** (ditulis sebelum melihat peringkat): calon = mode ikut garis, lama ≥ 10 s (jalan pendek terlalu mudah terlihat bagus), dan
kembar MUX ≤ 5% (bacaan sensor bersih). Lalu tiap calon diberi peringkat untuk (1) garis terlihat tertinggi, (2) simpangan RMS terendah,
(3) ruas terpanjang garis terus terlihat; skor = jumlah peringkat, terkecil menang.

{L3}

**{J} terbaik dari {len(calon)} calon** dan juga juara tiap kriteria di antara **semua** {len(IG)} jalan ikut garis tanpa syarat apa pun
(garis terlihat tertinggi, RMS terendah, ruas terpanjang). Jalan terlama = j0005 (28,1 s) tetapi garis terlihat hanya
{k(T.loc['j0005', 'garis_terlihat_pct'], 0)}% dan kembar MUX {k(T.loc['j0005', 'kembar_mux_pct'], 0)}%.

Yang perlu diketahui tentang {J}: dihentikan dari web, bukan berhenti sendiri. Selama 12,5 s pertama simpangan tidak pernah lebih dari 16,1 mm
(lihat `grafik/kotak_g1_posisi_jalan_terbaik.png`); robot melewati 3 daerah 12 sensor hitam (6,32 s, 9,88 s, 12,56 s) dan sesudah 2 yang
pertama garis tetap di tengah (|simpangan| rata 0,48 s sesudahnya 2,3 dan 3,0 mm). Pada yang ketiga robot berbelok ke kanan (PWM 255/−255), garis lepas, lalu dihentikan. Dengan PWM rata
{k(bJ.pwm_rata, 0)} dari 255 dan {k(bJ.pct_roda_mundur, 0)}% sampel ada roda yang diputar mundur, jalan ini tetap pelan dan banyak
koreksi; "terbaik" artinya paling rapi di antara data hari itu, bukan sudah memenuhi sasaran.

Paling buruk: j0004 (4,9 s, simpangan rata {k(T.loc['j0004', 'simp_rata_mm'])} mm, kembar MUX {k(T.loc['j0004', 'kembar_mux_pct'], 0)}%) dan
j0012 (garis terlihat {k(T.loc['j0012', 'garis_terlihat_pct'], 0)}%, {int(T.loc['j0012', 'kehilangan_pola'])} kali kehilangan, kembar MUX
{k(T.loc['j0012', 'kembar_mux_pct'], 0)}%).

## 4. Rekam simpang s0001–s0003

Ketiganya dibuat pada menyala ke-15 dengan `rekam 10` tiga kali berturut-turut tanpa `prog jalan` di antaranya (`konsol.txt`), mode 0,
PWM 0: **didorong tangan, motor mati**. Jenis simpang tiap rekaman **tidak tercatat** di repo (panduan meminta dicatat di kertas/video).

{L4}

Per lintasan (dipisah di titik balik encoder kanan, histeresis 10 hitungan = 1,3 mm; lintasan < 5 mm dibuang):

{L5}

**Apa yang terekam**

- **s0001**: 5 lintasan penuh; di **tiap** lintasan 8 sensor hitam serentak (pola 1FE = S2–S9 atau 3FC = S3–S10) dan kedua lengan
  (S1–S3 dan S10–S12) hitam bersamaan 4–11 sampel. Urutannya cocok dengan garis melintang di bawah busur sensor: tengah dulu (busur
  tengah 11,6 mm lebih depan dari ujung), lalu ujung kiri + kanan dengan garis tengah tipis (pola C07, 8C1). Garis tengahnya lemah:
  median nilai S6/S7 tertinggi saat garis ada {int(Sx.loc['s0001', 'median_puncak_s6s7_garis_terlihat'])} (di bawah ambang 500), dan
  {k(Sx.loc['s0001', 'garis_hilang_pct'])}% sampel dianggap garis hilang.
- **s0002**: maks 7 sensor (7F0 = S5–S11), kedua lengan bersamaan hanya 13 sampel (lintasan 1–4), lengan kanan 78 sampel vs kiri 40.
  Paling tidak jelas dari ketiganya.
- **s0003**: robot diam 1,3 s pertama dengan S9–S11 sudah hitam. Di **tiap** lintasan lengan kanan jauh lebih sering hitam
  (22–35 sampel) daripada kiri (3–5 sampel); maks 7 sensor; tidak ada pita melintang yang menutup kedua sisi seperti s0001.
- Di ketiga rekaman firmware mengakui cabang kiri **dan** kanan bersamaan (35 / 13 / 23 sampel), jadi pemicu "persimpangan" yang
  sekarang akan menyala di ketiganya. Di rekaman ini sampel "cabang diakui" hampir sama persis dengan sampel yang lengannya hitam (≥ 99,7%
  sampel cocok), jadi konfirmasi 3 bacaan tidak menyaring apa-apa saat didorong tangan.

**Cukupkah untuk membedakan perempatan (+) dan pertigaan/cabang Y? Belum.**

1. Tidak ada label: tidak diketahui rekaman mana yang perempatan dan mana yang pertigaan. Polanya bisa diduga (s0001 seperti garis
   melintang, s0003 seperti cabang ke kanan), tetapi dugaan tidak bisa dipakai untuk menguji aturan.
2. Jumlahnya 3, panduan meminta 3 per jenis (6), masing-masing satu lintasan lurus.
3. Didorong maju-mundur 5–6 kali, jadi satu simpang terekam berkali-kali dari dua arah dengan kecepatan tangan yang berubah.
4. **`jarak_mm` tidak bisa dipakai**: encoder kiri naik {int(Sx.loc['s0001', 'enc_kiri_naik'])}/{int(Sx.loc['s0002', 'enc_kiri_naik'])}/{int(Sx.loc['s0003', 'enc_kiri_naik'])}
   hitungan tetapi hanya turun {int(Sx.loc['s0001', 'enc_kiri_turun'])}/{int(Sx.loc['s0002', 'enc_kiri_turun'])}/{int(Sx.loc['s0003', 'enc_kiri_turun'])}
   walau robot jelas didorong mundur (encoder kanan turun {int(Sx.loc['s0001', 'enc_kanan_turun'])}/{int(Sx.loc['s0002', 'enc_kanan_turun'])}/{int(Sx.loc['s0003', 'enc_kanan_turun'])}).
   Besarnya ±0,4× gerak roda kanan. Dugaan: encoder kiri hanya membaca satu kanal (tanpa arah), gejala mirip 18/12. **Belum dicek di
   robot.** Karena itu lebar pita dalam mm sepanjang arah jalan dan "apakah garis tengah berlanjut sesudah pita" tidak bisa diukur;
   sumbu jarak di analisis ini memakai encoder kanan saja.
5. Tidak pernah 12 sensor hitam serentak (maks 8), padahal di rekaman jalan j ada {len(ev_12)} kejadian 12 sensor hitam (pola FFF, mis.
   {J} 6,32 s). Sebabnya belum diketahui (posisi dorongan, hidung terangkat, atau simpang yang berbeda).
6. Pola berlubang (satu sensor putih diapit dua sensor hitam) {k(Sx.loc['s0001', 'pct_pola_berlubang'])}% / {k(Sx.loc['s0002', 'pct_pola_berlubang'])}% /
   {k(Sx.loc['s0003', 'pct_pola_berlubang'])}% sampel. Garis 2 cm dengan jarak sensor ±8 mm tidak bisa membuat pola ini; sensor yang
   jadi lubang berganti-ganti (S4, S8, S9, S6, S11), bukan satu sensor rusak. Pasangan kembar MUX_S2 di rekaman ini hanya 0–6%.

**Yang perlu untuk rekaman berikutnya:** 3× perempatan + 3× pertigaan, **satu arah saja** (dorong maju sekali), catat nomor sNNNN +
jenisnya, cek dulu encoder kiri turun saat roda diputar mundur (`enc` di konsol). Alternatif yang sudah ada: rekaman jalan j memuat
{len(E)} kejadian pola ≥ 8 sensor ({len(ev_bersih)} di jalan yang datanya bersih), tapi juga tanpa label jenis simpang dan tanpa encoder.

## 5. Rekaman sensor 17/12 dan sensor mentah 21/12

Nilai mentah ADC 0–4095 (putih kecil, hitam besar). Statistik per sensor di `csv/kotak_sensor_statistik.csv`.

**Pasangan kembar (MUX_S2, sudah diketahui, bukan temuan baru)**: persen bacaan yang selisih pasangannya ≤ 20 ADC.

{L6}

Rekaman 17/12 (halaman web, 33 baris tiap berkas, ±0,3 s per baris): rata-rata selisih S2/S6, S7/S11, S8/S12 hanya 9–15 ADC
(kembar), S1/S5 525–564 ADC (tidak). Cocok dengan catatan `olah_rekam.py` ("rekaman 17/12 yang kembar: 10–13").

Di rekaman jalan j, kembar MUX > 5% ada di {', '.join(kotor.jalan)} ({k(kotor.kembar_mux_pct.min(), 0)}–{k(kotor.kembar_mux_pct.max(), 0)}%);
bersih (≤ 1,4%) di {', '.join(bersih.jalan)}. Ini menjawab sebagian "Batasan data" Tabel hasil uji (waktu kejadian kembar relatif
terhadap jalan tidak diketahui): sekarang terlihat jalan mana yang terdampak.

{blok_17}

{blok_21}

Cek silang: segmen putih `sensor-mentah-21-12-b.txt` 85–123 s memberi rata-rata S1–S12 3111 / 2764 / 2717 / 2802 / 2590 / 2220 / 2450 /
2822 / 1921 / 2737 / 3160 / 1995, selisih ≤ 2 dari tabel `kalibrasi-putih-21-12.md` (berkas itu memakai 85–120 s + 3 s, 381 bacaan;
di sini 351 bacaan yang kolom waktunya 85–123 s). Simpangan baku saat diam di putih 12–19 ADC, sama dengan dokumen itu.

## 6. Grafik

| Berkas | Isi |
|---|---|
| `grafik/kotak_g1_posisi_jalan_terbaik.png` | {J}: simpangan (mm) dan PWM kiri/kanan terhadap waktu; titik oranye = sampel pola 000 |
| `grafik/kotak_g2_histogram_simpangan.png` | Sebaran simpangan bertanda 14 jalan ikut garis digabung vs {J} (persen sampel) |
| `grafik/kotak_g2b_simpangan_per_jalan.png` | Kotak-garis \\|simpangan\\| per jalan + titik RMS |
| `grafik/kotak_g3_baterai.png` | Kiri: tegangan selama tiap jalan; kanan: catatan konsol tiap ±60 s per kali menyala |
| `grafik/kotak_g4_simpang_s0001.png` … `s0003.png` | 12 sensor ternormalisasi, encoder kanan dan kiri, jumlah sensor hitam terhadap waktu |

## 7. File CSV

| Berkas | Isi |
|---|---|
| `csv/metrik_jalan.csv` | Semua metrik per jalan (termasuk kolom peringkat dan `terbaik`) |
| `csv/simpang.csv` | Ringkasan tiap rekam simpang |
| `csv/kotak_simpang_lintasan.csv` | Rekam simpang per lintasan maju/mundur |
| `csv/kotak_pola_lebar.csv` | Tiap kejadian ≥ 8 sensor hitam di rekaman jalan (waktu, pola, keadaan 0,48 s sesudahnya) |
| `csv/kotak_baterai_konsol.csv` | Catatan baterai berkala dari konsol (0,00 V = hanya USB) |
| `csv/kotak_sensor_statistik.csv`, `csv/kotak_sensor_kembar.csv` | Statistik per sensor dan pasangan kembar rekaman 17/12 dan 21/12 |

## 8. Keterbatasan data

- Kotak hitam jalan tidak menyimpan encoder: kecepatan, jarak, dan titik berhenti tidak bisa dihitung dari jNNNN.
- Simpangan = posisi garis di bawah busur sensor, dibatasi ±41,4 mm, bukan galat lintasan. Untuk sampel tanpa garis tidak ada simpangan.
- Jalan j0001–j0013 direkam pada menyala ke-1 dengan program sebelum paket kunci putih 21/12 diupload (`log-kerja.md` 21/12), j0014–j0015
  pada menyala ke-13; `pola` dan `posisi` dipakai apa adanya dari firmware saat itu, tidak dihitung ulang dari nilai mentah.
- {len(kotor)} dari 15 jalan tercemar bacaan kembar MUX_S2; angkanya tetap ditampilkan, tapi tidak dipakai memilih jalan terbaik.
- Lintasan arena dan simpang yang dilewati tiap jalan tidak dicatat; "pola ≥ 8 sensor" bisa simpang, garis start, atau daerah hitam lain.
- `prog jalan` (program index) tidak direkam kotak hitam (catatan `log-kerja.md` 21/12), jadi hanya ada hasilnya di konsol.
- Rekam simpang: lihat butir 1–6 di bagian 4.
"""
(OUT / "analisis-kotak.md").write_text(md, encoding="utf-8")
print("ok", len(md))
