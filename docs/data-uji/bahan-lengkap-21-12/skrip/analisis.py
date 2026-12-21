"""Analisis kotak hitam LFM-X1 21/12/2026 (jalan jNNNN, rekam simpang sNNNN, konsol, rekaman sensor 17/12 dan 21/12).

Hanya MEMBACA file di repo. Semua keluaran ke folder bahan-lengkap-21-12.
Pakai: python analisis.py
"""
import io
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path("C:/ITS/Line-Follower-Racer")
DU = REPO / "docs/data-uji"
KOTAK = DU / "kotak-2026-12-21_1240"
OUT = Path(__file__).resolve().parent.parent
GRF = OUT / "grafik"
CSV = OUT / "csv"
GRF.mkdir(parents=True, exist_ok=True)
CSV.mkdir(parents=True, exist_ok=True)

MM_PER_POS = 41.39 / 1000           # 1000 satuan posisi = 41,39 mm (x sensor terluar, RobotConfig.h)
X_MM = np.array([-41.39, -35.26, -28.01, -20.19, -12.22, -4.25, 4.25, 12.22, 20.19, 28.01, 35.26, 41.39])
MM_PER_COUNT = np.pi * 36.0 / 840   # RobotConfig.h: roda 36 mm, 840 hitungan per putaran (sama dengan jarak_mm di rekam)
DT_MS = 40                          # kotak hitam jalan: 25 sampel/s
PASANGAN = [(1, 5), (2, 6), (7, 11), (8, 12)]  # pasangan kembar kalau bit MUX_S2 macet (olah_rekam.py)
ARM_L = 0x007   # S1..S3 (LineFollower.cpp)
ARM_R = 0xE00   # S10..S12

# ---------------------------------------------------------------- gaya grafik (palet bawaan skill dataviz, mode terang)
BIRU, ORANYE, AQUA, KUNING = "#257de0", "#f47230", "#00b894", "#f2a600"
ABU, ABU_MUDA = "#9a9a9a", "#d6d6d6"
TINTA, TINTA2, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "axes.titlesize": 13, "axes.labelsize": 11,
    "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA, "xtick.color": TINTA2, "ytick.color": TINTA2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 160,
})


def catatan(fig, teks):
    fig.text(0.01, 0.005, teks, fontsize=8.5, color=TINTA2, ha="left", va="bottom")


def pola_int(s):
    return int(str(s), 16)


def nbit(p):
    return bin(p).count("1")


# ================================================================ 1. jalan jNNNN
def baca_ringkasan():
    h = {}
    for l in io.open(KOTAK / "ringkasan-jalan.txt", encoding="utf-8"):
        m = re.match(r"(j\d{4}): menyala ke-(\d+), (.*?), (\d+\.\d+) s, baterai (\d+) -> min (\d+) mV, alasan: (.*)$", l.strip())
        if m:
            h[m.group(1)] = dict(boot=int(m.group(2)), mode=m.group(3), lama=float(m.group(4)),
                                 va=int(m.group(5)) / 1000, vm=int(m.group(6)) / 1000, alasan=m.group(7).strip())
    return h


def ruas(mask, t):
    """Daftar (awal, akhir) indeks ruas True berurutan."""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def kembar_frac(S):
    """% sampel dengan >= 2 dari 4 pasangan MUX_S2 berbeda <= 20 ADC (pasangan yang keduanya >= 4090 tidak dihitung)."""
    hit = np.zeros(len(S), int)
    for a, b in PASANGAN:
        x, y = S[:, a - 1], S[:, b - 1]
        hit += ((np.abs(x - y) <= 20) & ~((x >= 4090) & (y >= 4090))).astype(int)
    return float(np.mean(hit >= 2))


def olah_jalan(nama, ring):
    df = pd.read_csv(KOTAK / f"{nama}.csv")
    r = ring[nama]
    t = df.t_ms.values
    pos = df.posisi.values
    pola = df.pola.apply(pola_int).values
    pl, pr = df.pwm_kiri.values, df.pwm_kanan.values
    S = df[[f"S{i}" for i in range(1, 13)]].values
    jalan = (pl != 0) | (pr != 0)
    lihat = jalan & (pola != 0)                                  # definisi Tabel 2 resmi
    fw_hilang = (pola == 0) & (np.abs(pos) == 1000)              # = kolom garis 0 di rekam simpang (dicek 100% cocok)
    fw_lihat = jalan & ~fw_hilang
    mm = pos * MM_PER_POS
    sl = mm[lihat]
    # ruas & kehilangan, hanya sampel motor jalan (sampel motor diam memutus ruas)
    rr = ruas(lihat, t)
    terpanjang = max(((t[b] - t[a] + DT_MS) / 1000 for a, b in rr), default=0.0)
    rr_fw = ruas(fw_lihat, t)
    terpanjang_fw = max(((t[b] - t[a] + DT_MS) / 1000 for a, b in rr_fw), default=0.0)
    hil = ruas(jalan & (pola == 0), t)
    hil_fw = ruas(jalan & fw_hilang, t)
    # kehilangan yang berada di tengah jalan (bukan ruas terakhir sebelum berhenti)
    gap_fw_ms = [(t[b] - t[a] + DT_MS) for a, b in hil_fw]
    idx_lihat = np.where(lihat)[0]
    idx_fw = np.where(fw_lihat)[0]
    hilang_ms = hilang_fw_ms = None
    sisi = ""
    if "garis hilang" in r["alasan"] and len(idx_lihat):
        hilang_ms = round(r["lama"] * 1000 - t[idx_lihat[-1]])
        hilang_fw_ms = round(r["lama"] * 1000 - t[idx_fw[-1]])
        sisi = "kanan" if pos[idx_fw[-1]] >= 0 else "kiri"
    neg = jalan & ((pl < 0) | (pr < 0))
    v = df.vbat_mv.values
    d = dict(
        jalan=nama, menyala_ke=r["boot"], mode=r["mode"], lama_s=r["lama"], alasan=r["alasan"], n_sampel=len(df),
        n_motor_jalan=int(jalan.sum()),
        garis_terlihat_pct=100 * lihat.sum() / max(1, jalan.sum()),
        garis_terdeteksi_fw_pct=100 * fw_lihat.sum() / max(1, jalan.sum()),
        simp_rata_mm=float(np.mean(np.abs(sl))) if len(sl) else np.nan,
        simp_bertanda_mm=float(np.mean(sl)) if len(sl) else np.nan,
        simp_rms_mm=float(np.sqrt(np.mean(sl ** 2))) if len(sl) else np.nan,
        simp_p95_mm=float(np.percentile(np.abs(sl), 95)) if len(sl) else np.nan,
        simp_maks_mm=float(np.max(np.abs(sl))) if len(sl) else np.nan,
        pct_posisi_mentok=100 * float(np.mean(np.abs(pos[lihat]) == 1000)) if lihat.any() else np.nan,
        pwm_rata=float(np.mean((pl[jalan] + pr[jalan]) / 2)),
        pct_roda_mundur=100 * neg.sum() / max(1, jalan.sum()),
        bat_awal_v=r["va"], bat_min_v=r["vm"], bat_min_csv_v=v.min() / 1000, bat_awal_csv_v=v[0] / 1000,
        bat_min_per_sel_v=r["vm"] / 2,
        ruas_terpanjang_s=terpanjang, ruas_terpanjang_fw_s=terpanjang_fw,
        kehilangan_pola=len(hil), kehilangan_fw=len(hil_fw),
        kehilangan_fw_ge120ms=sum(g >= 120 for g in gap_fw_ms),
        hilang_terlama_fw_ms=max(gap_fw_ms, default=0),
        garis_hilang_ke_berhenti_ms=hilang_ms, garis_hilang_ke_berhenti_fw_ms=hilang_fw_ms, sisi_garis_terakhir=sisi,
        kembar_mux_pct=100 * kembar_frac(S),
    )
    # kejadian pola lebar (>= 8 sensor >= 500 berturut-turut) = tanda simpang / daerah hitam lebar
    nbs = np.array([nbit(x) for x in pola])
    ev = []
    for a_, b_ in ruas(nbs >= 8, t):
        k = a_ + int(np.argmax(nbs[a_:b_ + 1]))
        sesudah = slice(b_ + 1, b_ + 13)  # 12 sampel = 0,48 s sesudahnya
        ps = pos[sesudah]
        ev.append(dict(jalan=nama, t_s=round(t[a_] / 1000, 2), sampel=int(b_ - a_ + 1), maks_sensor=int(nbs[k]),
                       pola=df.pola.iloc[k], pos_abs_rata_sesudah_mm=round(float(np.abs(ps).mean()) * MM_PER_POS, 1)
                       if len(ps) else None, pola000_sesudah=int((pola[sesudah] == 0).sum()),
                       akhir_rekaman=bool(b_ + 1 >= len(df))))
    d["n_pola_lebar"] = len(ev)
    d["n_pola_12"] = sum(e["maks_sensor"] == 12 for e in ev)
    EV.extend(ev)
    return d, df


EV = []
ring = baca_ringkasan()
nama_jalan = sorted(ring)
hasil, data = [], {}
for n in nama_jalan:
    d, df = olah_jalan(n, ring)
    hasil.append(d)
    data[n] = df
M = pd.DataFrame(hasil)

# ---------------------------------------------------------------- pemilihan jalan terbaik
SYARAT_LAMA = 10.0
SYARAT_KEMBAR = 5.0
M["calon"] = (M["mode"] == "ikut garis") & (M.lama_s >= SYARAT_LAMA) & (M.kembar_mux_pct <= SYARAT_KEMBAR)
C = M[M.calon].copy()
C["rank_terlihat"] = C.garis_terlihat_pct.rank(ascending=False, method="min")
C["rank_rms"] = C.simp_rms_mm.rank(ascending=True, method="min")
C["rank_ruas"] = C.ruas_terpanjang_s.rank(ascending=False, method="min")
C["skor"] = C.rank_terlihat + C.rank_rms + C.rank_ruas
C = C.sort_values(["skor", "garis_terlihat_pct"], ascending=[True, False])
TERBAIK = C.iloc[0].jalan
for k in ["rank_terlihat", "rank_rms", "rank_ruas", "skor"]:
    M[k] = M.jalan.map(C.set_index("jalan")[k])
M["peringkat"] = M.jalan.map({j: i + 1 for i, j in enumerate(C.jalan)})
M["terbaik"] = M.jalan == TERBAIK

# per kriteria tunggal (semua 14 ikut garis, tanpa syarat)
IG = M[M["mode"] == "ikut garis"]
tunggal = {
    "garis_terlihat_tertinggi": IG.loc[IG.garis_terlihat_pct.idxmax(), "jalan"],
    "rms_terendah": IG.loc[IG.simp_rms_mm.idxmin(), "jalan"],
    "ruas_terpanjang": IG.loc[IG.ruas_terpanjang_s.idxmax(), "jalan"],
    "terlama": IG.loc[IG.lama_s.idxmax(), "jalan"],
}

kol = ["jalan", "menyala_ke", "mode", "lama_s", "alasan", "n_sampel", "n_motor_jalan", "garis_terlihat_pct",
       "garis_terdeteksi_fw_pct", "simp_rata_mm", "simp_bertanda_mm", "simp_rms_mm", "simp_p95_mm", "simp_maks_mm",
       "pct_posisi_mentok", "pwm_rata", "pct_roda_mundur", "bat_awal_v", "bat_min_v", "bat_awal_csv_v", "bat_min_csv_v",
       "bat_min_per_sel_v", "ruas_terpanjang_s", "ruas_terpanjang_fw_s", "kehilangan_pola", "kehilangan_fw",
       "kehilangan_fw_ge120ms", "hilang_terlama_fw_ms", "garis_hilang_ke_berhenti_ms", "garis_hilang_ke_berhenti_fw_ms",
       "sisi_garis_terakhir", "kembar_mux_pct", "calon", "rank_terlihat", "rank_rms", "rank_ruas", "skor", "peringkat",
       "terbaik"]
kol.insert(kol.index("kembar_mux_pct"), "n_pola_lebar")
kol.insert(kol.index("kembar_mux_pct"), "n_pola_12")
M[kol].round(2).to_csv(CSV / "metrik_jalan.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(EV).to_csv(CSV / "kotak_pola_lebar.csv", index=False, encoding="utf-8-sig")

# ================================================================ 2. rekam simpang
def olah_simpang(nama):
    df = pd.read_csv(KOTAK / f"{nama}.csv", comment="#")
    t = df.t_ms.values / 1000
    pola = df.pola.apply(pola_int).values
    N = df[[f"S{i}" for i in range(1, 13)]].values
    hitam = N >= 500
    nb = hitam.sum(1)
    span = np.array([X_MM[h].max() - X_MM[h].min() if h.any() else 0.0 for h in hitam])
    eL, eR = df.enc_kiri.values, df.enc_kanan.values
    dL, dR = np.diff(eL), np.diff(eR)
    # perubahan arah encoder kanan (histeresis 10 hitungan = 1,3 mm)
    arah, balik, acuan = 0, 0, eR[0]
    for e in eR[1:]:
        if e - acuan >= 10:
            if arah == -1:
                balik += 1
            arah, acuan = 1, e
        elif acuan - e >= 10:
            if arah == 1:
                balik += 1
            arah, acuan = -1, e
        else:
            if arah == 1:
                acuan = max(acuan, e)
            elif arah == -1:
                acuan = min(acuan, e)
    kedua_lengan = ((pola & ARM_L) != 0) & ((pola & ARM_R) != 0)
    # pola berlubang: satu sensor putih diapit dua sensor hitam (1-0-1); garis 2 cm tidak bisa membuat ini
    lubang = np.array([any(h[i - 1] and not h[i] and h[i + 1] for i in range(1, 11)) for h in hitam])
    # kembar MUX_S2 (nilai ternormalisasi): pasangan sama persis dan salah satunya > 100
    kemb = {}
    for a, b in PASANGAN:
        x, y = N[:, a - 1], N[:, b - 1]
        aktif = (x > 100) | (y > 100)
        kemb[f"S{a}=S{b}"] = 100 * float(np.mean(np.abs(x - y)[aktif] <= 20)) if aktif.any() else np.nan
    satu_garis = (nb >= 1) & (nb <= 2)
    blok = []
    for h in hitam:
        w, i = 0.0, 0
        while i < 12:
            if h[i]:
                j = i
                while j + 1 < 12 and h[j + 1]:
                    j += 1
                w = max(w, X_MM[j] - X_MM[i])
                i = j + 1
            else:
                i += 1
        blok.append(w)
    blok = np.array(blok)
    lub_sensor = {f"S{i + 1}": int(sum(h[i - 1] and not h[i] and h[i + 1] for h in hitam)) for i in range(1, 11)}
    i_maks = int(np.argmax(nb))
    d = dict(
        rekaman=nama, n_sampel=len(df), lama_s=round(t[-1] - t[0], 2),
        mode=",".join(map(str, sorted(set(df["mode"])))), pwm_maks=int(max(np.abs(df.pwm_kiri).max(), np.abs(df.pwm_kanan).max())),
        fase=",".join(map(str, sorted(set(df.fase)))),
        jarak_mm_awal=df.jarak_mm.iloc[0], jarak_mm_akhir=df.jarak_mm.iloc[-1],
        enc_kiri_naik=int(dL[dL > 0].sum()), enc_kiri_turun=int(-dL[dL < 0].sum()),
        enc_kanan_naik=int(dR[dR > 0].sum()), enc_kanan_turun=int(-dR[dR < 0].sum()),
        kanan_maju_mm=round(dR[dR > 0].sum() * MM_PER_COUNT, 1), kanan_mundur_mm=round(-dR[dR < 0].sum() * MM_PER_COUNT, 1),
        kanan_bersih_mm=round((eR[-1] - eR[0]) * MM_PER_COUNT, 1),
        kiri_total_mm=round((eL[-1] - eL[0]) * MM_PER_COUNT, 1),
        kanan_ganti_arah=balik,
        garis_hilang_pct=round(100 * float(np.mean(df.garis.values == 0)), 1),
        maks_sensor_hitam=int(nb.max()), pola_saat_maks=df.pola.iloc[i_maks], t_maks_s=round(t[i_maks], 2),
        n_ge6_hitam=int((nb >= 6).sum()), n_ge8_hitam=int((nb >= 8).sum()), n_12_hitam=int((nb == 12).sum()),
        lebar_pola_maks_mm=round(float(span.max()), 1),
        blok_bersambung_maks_mm=round(float(blok.max()), 1),
        pola_blok_maks=df.pola.iloc[int(np.argmax(blok))],
        n_kedua_lengan_pola=int(kedua_lengan.sum()),
        n_cabang_kiri=int(df.cabang_kiri.sum()), n_cabang_kanan=int(df.cabang_kanan.sum()),
        n_cabang_keduanya=int(((df.cabang_kiri == 1) & (df.cabang_kanan == 1)).sum()),
        pct_cabang_kiri=round(100 * df.cabang_kiri.mean(), 1), pct_cabang_kanan=round(100 * df.cabang_kanan.mean(), 1),
        n_pola_berlubang=int(lubang.sum()), pct_pola_berlubang=round(100 * float(lubang.mean()), 1),
        lubang_per_sensor=" ".join(f"{k}:{v}" for k, v in lub_sensor.items() if v),
        median_puncak_satu_garis=float(np.median(N[satu_garis].max(1))) if satu_garis.any() else np.nan,
        median_puncak_s6s7_garis_terlihat=float(np.median(N[df.garis.values == 1][:, 5:7].max(1))),
        **{f"kembar_{k}_pct": round(v, 1) for k, v in kemb.items()},
    )
    return d, df, dict(t=t, N=N, nb=nb, span=span, eL=eL, eR=eR, lubang=lubang)


SIMP = {}
srows = []
for n in ["s0001", "s0002", "s0003"]:
    d, df, aux = olah_simpang(n)
    srows.append(d)
    SIMP[n] = (df, aux)
SD = pd.DataFrame(srows)


def lintasan(nama, df, aux):
    """Bagi rekaman jadi lintasan maju/mundur menurut encoder kanan (titik balik dengan histeresis 10 hitungan)."""
    eR = aux["eR"]
    t = aux["t"]
    gerak = np.where(np.abs(eR - eR[0]) >= 3)[0]
    if not len(gerak):
        return []
    mulai = max(0, gerak[0] - 1)
    titik = [mulai]
    arah, ext_i = 0, mulai
    for i in range(mulai + 1, len(eR)):
        if arah >= 0 and eR[i] > eR[ext_i]:
            ext_i = i if arah == 1 or eR[i] - eR[titik[-1]] >= 10 else ext_i
            if arah == 0 and eR[i] - eR[titik[-1]] >= 10:
                arah = 1
        if arah <= 0 and eR[i] < eR[ext_i]:
            ext_i = i if arah == -1 or eR[titik[-1]] - eR[i] >= 10 else ext_i
            if arah == 0 and eR[titik[-1]] - eR[i] >= 10:
                arah = -1
        if arah == 1 and eR[ext_i] - eR[i] >= 10:
            titik.append(ext_i); arah = -1; ext_i = i
        elif arah == -1 and eR[i] - eR[ext_i] >= 10:
            titik.append(ext_i); arah = 1; ext_i = i
    titik.append(len(eR) - 1)
    pola = df.pola.apply(pola_int).values
    out = []
    for k in range(len(titik) - 1):
        a_, b_ = titik[k], titik[k + 1]
        sl = slice(a_, b_ + 1)
        dmm = (eR[b_] - eR[a_]) * MM_PER_COUNT
        if abs(dmm) < 5:
            continue
        pl = pola[sl]
        kiri = (pl & ARM_L) != 0
        kanan = (pl & ARM_R) != 0
        out.append(dict(rekaman=nama, lintasan=len(out) + 1, arah="maju" if dmm > 0 else "mundur",
                        t_awal_s=round(t[a_], 2), t_akhir_s=round(t[b_], 2), jarak_kanan_mm=round(dmm, 1),
                        maks_sensor_hitam=int(aux["nb"][sl].max()),
                        sampel_lengan_kiri=int(kiri.sum()), sampel_lengan_kanan=int(kanan.sum()),
                        sampel_kedua_lengan=int((kiri & kanan).sum()),
                        cabang_kiri=int(df.cabang_kiri.values[sl].sum()), cabang_kanan=int(df.cabang_kanan.values[sl].sum()),
                        garis_hilang=int((df.garis.values[sl] == 0).sum()), n=int(b_ - a_ + 1)))
    return out


LT = pd.DataFrame([r for n, (df, aux) in SIMP.items() for r in lintasan(n, df, aux)])
LT.to_csv(CSV / "kotak_simpang_lintasan.csv", index=False, encoding="utf-8-sig")
SD.to_csv(CSV / "simpang.csv", index=False, encoding="utf-8-sig")

# ================================================================ 3. konsol: baterai berkala
bat = []
boot = 0
for l in io.open(KOTAK / "konsol.txt", encoding="utf-8"):
    m = re.match(r"===== menyala ke-(\d+)", l)
    if m:
        boot = int(m.group(1))
    m = re.match(r"\[\s*(\d+) s\] baterai (\d+\.\d+) V", l.strip())
    if m:
        bat.append((boot, int(m.group(1)), float(m.group(2))))
B = pd.DataFrame(bat, columns=["menyala_ke", "t_s", "v"])
B.to_csv(CSV / "kotak_baterai_konsol.csv", index=False, encoding="utf-8-sig")

# ================================================================ 4. rekaman sensor 17/12 + mentah 21/12
def baca_mentah(f):
    """Kembalikan dict bagian -> array (n,12). Berkas a/b: kolom 1 = detik. c: 12 angka per baris. d/e/f: bagian ### raw."""
    bagian, nama, waktu = {}, "raw", {}
    for l in io.open(f, encoding="utf-8"):
        s = l.strip()
        if s.startswith("###"):
            nama = s[3:].strip()
            continue
        if "|" in s or not s:
            continue
        a = s.split()
        if not all(re.fullmatch(r"-?\d+(\.\d+)?", x) for x in a):
            continue
        if len(a) == 13:
            waktu.setdefault(nama, []).append(float(a[0]))
            a = a[1:]
        if len(a) == 12:
            bagian.setdefault(nama, []).append([int(x) for x in a])
    return {k: np.array(v) for k, v in bagian.items()}, {k: np.array(v) for k, v in waktu.items()}


rows_s = []


def statistik(label, A, ket):
    for i in range(12):
        c = A[:, i]
        rows_s.append(dict(rekaman=label, keterangan=ket, sensor=f"S{i + 1}", n=len(c), rata=round(float(c.mean()), 1),
                           min=int(c.min()), maks=int(c.max()), simpangan_baku=round(float(c.std(ddof=0)), 1),
                           pct_4095=round(100 * float(np.mean(c >= 4095)), 1)))


for f in sorted((DU / "2026-12-17").glob("rekam-sensor-*.csv")):
    df = pd.read_csv(f)
    statistik(f.name, df[[f"S{i}" for i in range(1, 13)]].values, "halaman web 17/12 dini hari, mentah ADC")
mentah_ket = {
    "a": "baterai mati, 0-85 s diam lalu dipegang/disenter (kalibrasi-putih-21-12.md)",
    "b": "0-78 s diutak-atik, 80-120 s diam di putih baterai 7,81 V (kalibrasi-putih-21-12.md)",
    "c-mux-s2": "sesudah upload paket baru, MUX_S2 rusak (log-kerja 21/12)",
    "d-sesudah-upload-rekam": "sesudah upload paket rekam, MUX_S2 masih rusak (log-kerja 21/12)",
    "e-mux-macet-tetap": "MUX_S2 macet tetap (log-kerja 21/12)",
    "f-sesudah-abaikan": "sesudah user memutuskan MUX diabaikan (log-kerja 21/12)",
}
kembar_mentah = []
for f in sorted(DU.glob("sensor-mentah-21-12-*.txt")):
    key = f.stem.replace("sensor-mentah-21-12-", "")
    parts, waktu = baca_mentah(f)
    A = parts.get("raw")
    if A is None or not len(A):
        continue
    statistik(f.name, A, mentah_ket.get(key, ""))
    if key == "b" and "raw" in waktu:
        w = waktu["raw"]
        sel = (w >= 85) & (w <= 123)
        statistik(f.name + " [85-123 s]", A[sel], "segmen putih untuk cek silang kalibrasi-putih-21-12.md")
    for a, b in PASANGAN:
        x, y = A[:, a - 1], A[:, b - 1]
        ok = ~((x >= 4090) & (y >= 4090))
        kembar_mentah.append(dict(rekaman=f.name, pasangan=f"S{a}=S{b}",
                                  pct_beda_le20=round(100 * float(np.mean(np.abs(x - y)[ok] <= 20)), 1) if ok.any() else np.nan))
ST = pd.DataFrame(rows_s)
ST.to_csv(CSV / "kotak_sensor_statistik.csv", index=False, encoding="utf-8-sig")
KM = pd.DataFrame(kembar_mentah)
KM.to_csv(CSV / "kotak_sensor_kembar.csv", index=False, encoding="utf-8-sig")

# ================================================================ 5. grafik
SUMBER = "Sumber: docs/data-uji/kotak-2026-12-21_1240 (kotak hitam LFM-X1, 21/12/2026). 1000 satuan posisi = 41,39 mm."

# --- G1: posisi vs waktu jalan terbaik
df = data[TERBAIK]
r = M.set_index("jalan").loc[TERBAIK]
t = (df.t_ms.values) / 1000
pola = df.pola.apply(pola_int).values
mm = df.posisi.values * MM_PER_POS
jalan = (df.pwm_kiri.values != 0) | (df.pwm_kanan.values != 0)
lihat = jalan & (pola != 0)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw=dict(height_ratios=[3, 2]))
a1.plot(t, np.where(lihat, mm, np.nan), color=BIRU, lw=1.6, label="garis terlihat (≥ 1 sensor ≥ 500)")
nl = jalan & (pola == 0)
a1.scatter(t[nl], mm[nl], s=22, color=ORANYE, zorder=3, label="tidak ada sensor ≥ 500 (pola 000)")
a1.axhline(0, color=TINTA2, lw=0.8)
a1.set_ylim(-45, 45)
a1.set_ylabel("Simpangan garis dari tengah (mm)\n+ = garis di kanan robot")
a1.set_title(f"{TERBAIK}: posisi garis menurut sensor (jalan terbaik dari {int(M.calon.sum())} calon, "
             f"{len(IG)} jalan ikut garis, 15 rekaman)", loc="left")
a1.legend(loc="lower right", frameon=False, fontsize=9.5)
a1.text(0.005, 0.03, f"garis terlihat {r.garis_terlihat_pct:.0f}%  ·  simpangan rata {r.simp_rata_mm:.1f} mm  ·  "
        f"RMS {r.simp_rms_mm:.1f} mm  ·  ruas terpanjang {r.ruas_terpanjang_s:.1f} s", transform=a1.transAxes,
        fontsize=9.5, color=TINTA)
a2.plot(t, df.pwm_kiri, color=BIRU, lw=1.2, label="PWM kiri")
a2.plot(t, df.pwm_kanan, color=ORANYE, lw=1.2, label="PWM kanan")
a2.axhline(0, color=TINTA2, lw=0.8)
a2.set_ylabel("PWM motor (−255…255)")
a2.set_xlabel("Waktu sejak mulai ikut garis (s)")
a2.legend(loc="lower right", frameon=False, fontsize=9.5, ncol=2)
catatan(fig, SUMBER + f" Berkas {TERBAIK}.csv, 25 sampel/s.")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(GRF / "kotak_g1_posisi_jalan_terbaik.png")
plt.close(fig)

# --- G2: histogram simpangan
bins = np.arange(-43, 43.1, 2)
semua = []
for n in IG.jalan:
    d = data[n]
    p = d.pola.apply(pola_int).values
    j = (d.pwm_kiri.values != 0) | (d.pwm_kanan.values != 0)
    semua.append(d.posisi.values[j & (p != 0)] * MM_PER_POS)
semua = np.concatenate(semua)
best = mm[lihat]
fig, ax = plt.subplots(figsize=(10, 5.4))
w1 = np.ones_like(semua) * 100 / len(semua)
w2 = np.ones_like(best) * 100 / len(best)
ax.hist(semua, bins=bins, weights=w1, color=ABU_MUDA, edgecolor="white", linewidth=1.5,
        label=f"14 jalan ikut garis digabung (n = {len(semua)} sampel)")
ax.hist(best, bins=bins, weights=w2, histtype="step", color=BIRU, linewidth=2.2,
        label=f"{TERBAIK} saja (n = {len(best)} sampel)")
ax.set_xlabel("Simpangan garis dari tengah robot (mm), + = garis di kanan")
ax.set_ylabel("Persen sampel (%)")
ax.set_title("Sebaran simpangan garis saat garis terlihat", loc="left")
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
ax.text(0.99, 0.97, "Posisi dibatasi ±1000 = ±41,4 mm\n(sensor terluar)", transform=ax.transAxes,
        ha="right", va="top", fontsize=9, color=TINTA2)
catatan(fig, SUMBER + " Sampel motor jalan dengan ≥ 1 sensor ≥ 500; j0001 (rute) tidak ikut.")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(GRF / "kotak_g2_histogram_simpangan.png")
plt.close(fig)

# --- G2b: simpangan absolut per jalan (box)
fig, ax = plt.subplots(figsize=(11, 5.2))
dat, lab, warna = [], [], []
for n in M.jalan:
    d = data[n]
    p = d.pola.apply(pola_int).values
    j = (d.pwm_kiri.values != 0) | (d.pwm_kanan.values != 0)
    dat.append(np.abs(d.posisi.values[j & (p != 0)] * MM_PER_POS))
    lab.append(n + ("\n(rute)" if n == "j0001" else ""))
    warna.append(BIRU if n == TERBAIK else ABU)
bp = ax.boxplot(dat, tick_labels=lab, showfliers=False, widths=0.5, patch_artist=True,
                medianprops=dict(color=TINTA, lw=1.5), whiskerprops=dict(color=TINTA2), capprops=dict(color=TINTA2))
for b, c in zip(bp["boxes"], warna):
    b.set_facecolor(c)
    b.set_edgecolor("white")
for i, n in enumerate(M.jalan):
    rr = M.set_index("jalan").loc[n]
    ax.scatter(i + 1, rr.simp_rms_mm, marker="D", s=26, color=ORANYE, zorder=4, label="RMS" if i == 0 else None)
ax.set_ylabel("|Simpangan| (mm)")
ax.set_title(f"|Simpangan| per jalan (kotak = kuartil, garis = median, kumis = 1,5×IQR); biru = {TERBAIK}", loc="left")
ax.legend(frameon=False, loc="upper right")
ax.tick_params(axis="x", labelsize=9)
catatan(fig, SUMBER + " Hanya sampel motor jalan dengan ≥ 1 sensor ≥ 500.")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(GRF / "kotak_g2b_simpangan_per_jalan.png")
plt.close(fig)

# --- G3: baterai
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
low = M.loc[M.bat_min_v.idxmin(), "jalan"]
for n in M.jalan:
    d = data[n]
    if n in (TERBAIK, low):
        continue
    a1.plot(d.t_ms / 1000, d.vbat_mv / 1000, color=ABU_MUDA, lw=1.0)
a1.plot([], [], color=ABU_MUDA, lw=1.0, label="jalan lain")
d = data[TERBAIK]
a1.plot(d.t_ms / 1000, d.vbat_mv / 1000, color=BIRU, lw=1.8, label=f"{TERBAIK} (terbaik)")
d = data[low]
a1.plot(d.t_ms / 1000, d.vbat_mv / 1000, color=ORANYE, lw=1.8, label=f"{low} (terendah {M.bat_min_v.min():.2f} V)")
a1.set_xlabel("Waktu sejak mulai jalan (s)")
a1.set_ylabel("Tegangan baterai (V)")
a1.set_title("Tegangan selama jalan (kotak hitam, 25 sampel/s)", loc="left")
a1.legend(frameon=False, fontsize=9.5, loc="lower left")
a1.set_ylim(6.8, 7.9)
warna_boot = {1: BIRU, 3: ORANYE, 13: AQUA, 15: KUNING}
lain = sorted(set(B[B.v > 0].menyala_ke) - set(warna_boot))
for bt, g in B[B.v > 0].groupby("menyala_ke"):
    c = warna_boot.get(bt, ABU)
    if bt in warna_boot:
        lab = f"menyala ke-{bt}"
    else:
        lab = "menyala ke-" + ", ".join(map(str, lain)) if bt == lain[0] else None
    a2.plot(g.t_s / 60, g.v, marker="o", ms=5, lw=1.5, color=c, label=lab)
a2.set_xlabel("Waktu sejak robot menyala (menit)")
a2.set_ylabel("Tegangan baterai (V)")
a2.set_title("Catatan berkala konsol (tiap ±60 s)", loc="left")
a2.legend(frameon=False, fontsize=9.5, loc="lower left", ncol=2)
a2.set_ylim(6.8, 7.9)
nol = int((B.v == 0).sum())
catatan(fig, SUMBER + f" Bacaan 0,00 V di konsol ({nol} baris, hanya USB) tidak digambar. 3,2 V/sel = 6,4 V.")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(GRF / "kotak_g3_baterai.png")
plt.close(fig)

# --- G4: tiap rekam simpang
for n, (df, aux) in SIMP.items():
    t, Nn = aux["t"], aux["N"]
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(13.5, 8.8), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1.2, 1.1]))
    im = a1.imshow(Nn.T, aspect="auto", origin="lower", cmap="Greys", vmin=0, vmax=1000,
                   extent=[t[0], t[-1], 0.5, 12.5], interpolation="nearest")
    a1.set_yticks(range(1, 13), [f"S{i}" for i in range(1, 13)], fontsize=8.5)
    a1.set_ylabel("Sensor (S1 kiri … S12 kanan)")
    a1.grid(False)
    ck, cr = df.cabang_kiri.values == 1, df.cabang_kanan.values == 1
    a1.scatter(t[ck], np.full(ck.sum(), 0.2), marker="|", s=40, color=BIRU, label="cabang kiri diakui firmware",
               clip_on=False)
    a1.scatter(t[cr], np.full(cr.sum(), 12.8), marker="|", s=40, color=ORANYE, label="cabang kanan diakui firmware",
               clip_on=False)
    a1.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False, fontsize=9)
    cb = fig.colorbar(im, ax=a1, pad=0.01, fraction=0.03)
    cb.set_label("ternormalisasi (0 putih … 1000 hitam)", fontsize=8.5)
    a1.set_title(f"{n}: 12 sensor ternormalisasi (motor mati, didorong tangan)", loc="left", pad=8)
    a2.plot(t, (aux["eR"] - aux["eR"][0]) * MM_PER_COUNT, color=ORANYE, lw=1.6, label="roda kanan (naik-turun)")
    a2.plot(t, (aux["eL"] - aux["eL"][0]) * MM_PER_COUNT, color=BIRU, lw=1.6, label="roda kiri (hampir hanya naik)")
    a2.set_ylabel("Encoder\nrelatif (mm)")
    a2.legend(frameon=False, fontsize=9, loc="upper left")
    a3.step(t, aux["nb"], where="post", color=TINTA, lw=1.2)
    a3.set_ylabel("Sensor ≥ 500\n(jumlah)")
    a3.set_ylim(-0.3, 12.3)
    a3.set_yticks([0, 3, 6, 9, 12])
    a3.set_xlabel("Waktu rekaman (s)")
    catatan(fig, f"Sumber: docs/data-uji/kotak-2026-12-21_1240/{n}.csv (100 sampel/s). mm encoder = hitungan × π·36/840. "
                 "Jenis simpang rekaman ini tidak tercatat.")
    fig.tight_layout(rect=(0, 0.03, 0.98, 1))
    fig.savefig(GRF / f"kotak_g4_simpang_{n}.png")
    plt.close(fig)

# ================================================================ ringkasan ke JSON (untuk menulis md)
ring_out = dict(terbaik=TERBAIK, calon=list(C.jalan), skor=C[["jalan", "rank_terlihat", "rank_rms", "rank_ruas", "skor"]]
                .to_dict("records"), tunggal=tunggal, n_semua=int(len(semua)))
(OUT / "skrip" / "ringkasan.json").write_text(json.dumps(ring_out, indent=1, default=str), encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
print(M[["jalan", "mode", "lama_s", "alasan", "garis_terlihat_pct", "garis_terdeteksi_fw_pct", "simp_rata_mm",
         "simp_bertanda_mm", "simp_rms_mm", "simp_p95_mm", "simp_maks_mm", "pct_posisi_mentok"]].round(1).to_string())
print(M[["jalan", "pwm_rata", "pct_roda_mundur", "bat_awal_v", "bat_min_v", "bat_awal_csv_v", "bat_min_csv_v",
         "ruas_terpanjang_s", "ruas_terpanjang_fw_s", "kehilangan_pola", "kehilangan_fw", "kehilangan_fw_ge120ms",
         "hilang_terlama_fw_ms", "garis_hilang_ke_berhenti_ms", "garis_hilang_ke_berhenti_fw_ms", "sisi_garis_terakhir",
         "kembar_mux_pct", "skor", "peringkat"]].round(2).to_string())
print(json.dumps(ring_out, indent=1, default=str))
print(SD.T.to_string())
print(LT.to_string())
print(B.to_string())
print(KM.to_string())
