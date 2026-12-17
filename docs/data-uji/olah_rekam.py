"""Mengolah rekaman sensor robot (CSV dari halaman web, menu Lihat sensor > Rekam) menjadi tabel dan grafik.

Pakai (dari folder repo):
    python docs/data-uji/olah_rekam.py <folder tahap 1> [<folder tahap 2> ...] -o <folder hasil>

Satu folder = satu tahap (mis. 1-sebelum, 2-sesudah-mux, 3-sesudah-resistor). Isi tiap folder:
    geser*.csv   garis hitam digeser pelan melewati S1 sampai S12 (wajib)
    putih*.csv   robot diam, 12 sensor di atas lantai putih (untuk derau; boleh tidak ada)
CSV yang namanya tidak diganti (rekam-sensor-...) dianggap rekaman geser.

Keluaran: hasil.md (tabel), hasil.csv (untuk Excel), hasil.png (grafik).
Semua angka berasal dari CSV; tidak ada nilai yang diisi sendiri oleh skrip ini.
"""
import argparse
import csv
import statistics as st
import sys
from pathlib import Path

N = 12
BATAS_BEDA = 1000     # sama dengan batas "OK" di halaman kalibrasi robot
# Kalau MUX_S2 selalu LOW, dua sensor ini membaca kanal yang sama (kanal mux = nomor sensor + 1).
PASANGAN = [(1, 5), (2, 6), (7, 11), (8, 12)]
BATAS_KEMBAR = 60     # beda rata-rata (hitungan ADC); rekaman 17/12 yang kembar: 10-13
MIN_RENTANG = 400     # pasangan hanya dinilai kalau bacaannya memang berubah sebesar ini


def baca(berkas):
    """Mengembalikan daftar baris, tiap baris = 12 nilai mentah S1..S12."""
    baris = []
    with open(berkas, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            try:
                baris.append([int(float(r[f"S{i}"])) for i in range(1, N + 1)])
            except (KeyError, TypeError, ValueError):
                continue  # baris terpotong
    return baris


def olah(folder):
    folder = Path(folder)
    semua = sorted(p for p in folder.glob("*.csv") if p.name != "hasil.csv")
    putih = [b for p in semua if p.name.lower().startswith("putih") for b in baca(p)]
    geser = [b for p in semua if not p.name.lower().startswith("putih") for b in baca(p)]
    if not geser:
        sys.exit(f"{folder}: tidak ada rekaman geser yang bisa dibaca")
    kolom = list(zip(*geser))
    t = {"nama": folder.name, "sampel": len(geser), "sampel_putih": len(putih)}
    t["putih"] = [min(k) for k in kolom]
    t["hitam"] = [max(k) for k in kolom]
    t["beda"] = [h - p for p, h in zip(t["putih"], t["hitam"])]
    t["derau"] = [st.pstdev(k) for k in zip(*putih)] if len(putih) > 1 else None
    t["pasangan"] = []
    for a, b in PASANGAN:
        ka, kb = kolom[a - 1], kolom[b - 1]
        rata = st.fmean(abs(x - y) for x, y in zip(ka, kb))
        berubah = max(t["beda"][a - 1], t["beda"][b - 1]) >= MIN_RENTANG
        t["pasangan"].append((a, b, rata, "kembar" if berubah and rata < BATAS_KEMBAR
                              else "berbeda" if berubah else "belum bisa dinilai"))
    t["kembar"] = {b: a for a, b, _, s in t["pasangan"] if s == "kembar"}
    # Dua pasangan atau lebih kembar = jalur MUX_S2 mati (selalu LOW): S3 dan S4 pindah ke kanal mux yang kosong (0 dan 1),
    # S5, S6, S11, S12 membaca kanal S1, S2, S7, S8. Keenamnya bukan bacaan sensornya sendiri.
    t["palsu"] = {b: f"salinan S{a}" for b, a in t["kembar"].items()}
    t["s2_mati"] = len(t["kembar"]) >= 2
    if t["s2_mati"]:
        t["palsu"] = {3: "kanal kosong", 4: "kanal kosong", **{b: t["palsu"].get(b, "diragukan") for _, b in PASANGAN}}
    t["ok"] = sum(d >= BATAS_BEDA and i + 1 not in t["palsu"] for i, d in enumerate(t["beda"]))
    return t


def tulis_md(tahap, keluar):
    L = ["# Hasil olah rekaman sensor", "",
         "Dibuat `olah_rekam.py` dari CSV robot. Nilai mentah ADC 0-4095: putih kecil, hitam besar. Putih = nilai terkecil, hitam =",
         "nilai terbesar selama garis digeser melewati semua sensor. OK = beda minimal "
         f"{BATAS_BEDA} dan memang bacaan sensor itu sendiri.", ""]
    L += ["## Ringkasan", "", "| Tahap | Sampel | Sensor OK | Beda terkecil | Beda rata-rata | Pasangan kembar |", "|---|---|---|---|---|---|"]
    for t in tahap:
        kb = ", ".join(f"S{b} = S{a}" for b, a in t["kembar"].items()) or "tidak ada"
        i = min(range(N), key=lambda k: t["beda"][k])
        L.append(f"| {t['nama']} | {t['sampel']} | {t['ok']} dari 12 | {t['beda'][i]} (S{i + 1}) | {st.fmean(t['beda']):.0f} | {kb} |")
    for t in tahap:
        L += ["", f"## {t['nama']}", "", "| | " + " | ".join(f"S{i}" for i in range(1, N + 1)) + " |", "|---" * (N + 1) + "|"]
        for judul, k in (("Putih", "putih"), ("Hitam", "hitam"), ("Beda", "beda")):
            L.append(f"| {judul} | " + " | ".join(str(v) for v in t[k]) + " |")
        if t["derau"]:
            L.append("| Derau di putih (simpangan baku) | " + " | ".join(f"{v:.1f}" for v in t["derau"]) + " |")
        if t["s2_mati"]:
            L += ["", "Dua pasangan atau lebih kembar, jadi jalur MUX_S2 dianggap mati: "
                  + ", ".join(f"S{i} {k}" for i, k in sorted(t["palsu"].items())) + "."]
        L += ["", "| Pasangan | Beda rata-rata | Hasil |", "|---|---|---|"]
        L += [f"| S{a} dan S{b} | {r:.0f} | {s} |" for a, b, r, s in t["pasangan"]]
    (keluar / "hasil.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def tulis_csv(tahap, keluar):
    with open(keluar / "hasil.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["tahap", "sensor", "putih", "hitam", "beda", "derau_putih", "bukan_bacaan_sendiri"])
        for t in tahap:
            for i in range(N):
                w.writerow([t["nama"], f"S{i + 1}", t["putih"][i], t["hitam"][i], t["beda"][i],
                            f"{t['derau'][i]:.1f}" if t["derau"] else "", t["palsu"].get(i + 1, "")])


def gambar(tahap, keluar):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    LATAR, TINTA, TINTA2, GARIS, BIRU, MERAH = "#ffffff", "#191919", "#666666", "#e7e7e7", "#257de0", "#dc3c3d"
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10})
    fig, axs = plt.subplots(len(tahap), 1, figsize=(9, 2.9 * len(tahap) + 0.7), sharex=True, squeeze=False, facecolor=LATAR)
    for ax, t in zip(axs[:, 0], tahap):
        ax.set_facecolor(LATAR)
        for i in range(N):
            palsu = t["palsu"].get(i + 1)
            ax.bar(i, t["beda"][i], bottom=t["putih"][i], width=0.42, color=MERAH if palsu else BIRU, zorder=3)
            ax.text(i, t["hitam"][i] + 70, str(t["beda"][i]), ha="center", va="bottom", fontsize=9, color=TINTA)
            if palsu:
                ax.text(i, t["putih"][i] - 90, palsu, ha="center", va="top", fontsize=8, color=TINTA2)
        ax.set_ylim(-350, 4700)
        ax.set_yticks([0, 1000, 2000, 3000, 4000])
        ax.set_xlim(-0.6, N - 0.4)
        ax.grid(axis="y", color=GARIS, lw=0.8, zorder=0)
        ax.tick_params(colors=TINTA2, length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_ylabel("Nilai mentah ADC", color=TINTA2)
        ax.set_title(f"{t['nama']}: {t['ok']} dari 12 sensor OK", loc="left", color=TINTA, fontsize=11, fontweight="bold")
    axs[-1, 0].set_xticks(range(N), [f"S{i}" for i in range(1, N + 1)])
    ket = "Bawah batang = putih, atas batang = hitam, angka = bedanya (OK minimal 1.000)."
    if any(t["palsu"] for t in tahap):
        ket += " Merah = bukan bacaan sensor itu sendiri."
    fig.text(0.012, 0.012, ket, color=TINTA2, fontsize=9)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(keluar / "hasil.png", dpi=170, facecolor=LATAR)


def main():
    p = argparse.ArgumentParser(description="Olah rekaman sensor robot menjadi tabel dan grafik")
    p.add_argument("folder", nargs="+", help="satu folder per tahap, urut dari sebelum ke sesudah")
    p.add_argument("-o", "--keluar", default=".", help="folder hasil")
    a = p.parse_args()
    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    tahap = [olah(f) for f in a.folder]
    tulis_md(tahap, keluar)
    tulis_csv(tahap, keluar)
    gambar(tahap, keluar)
    for t in tahap:
        kb = ", ".join(f"S{b} = S{a}" for b, a in t["kembar"].items()) or "tidak ada"
        print(f"{t['nama']}: {t['ok']} dari 12 sensor OK, kembar: {kb}")
    print("hasil di", keluar.resolve())


if __name__ == "__main__":
    main()
