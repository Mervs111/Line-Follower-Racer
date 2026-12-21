"""Grafik posisi garis 3 ulangan (j0008-j0010), berwarna untuk laporan (Gambar 2.7)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DASAR = Path(__file__).resolve().parent.parent
KOTAK = DASAR.parent / "kotak-2026-12-21_1240"
MM = 41.39 / 1000  # 1 satuan posisi = 0,04139 mm (lebar busur sensor)
GAYA = {"j0008": ("-", "#1f77b4"), "j0009": ("-", "#d62728"), "j0010": ("-", "#2ca02c")}

plt.rcParams.update({"font.family": "Arial", "font.size": 10})
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=200)
ax.axhspan(-10, 10, color="#fff2cc", zorder=0, label="±10 mm")
for i, (j, (ls, c)) in enumerate(GAYA.items(), 1):
    t, y = [], []
    for r in csv.DictReader(open(KOTAK / f"{j}.csv", encoding="utf-8")):
        if int(r["pola"], 16) != 0:  # hanya sampel saat garis terlihat
            t.append(int(r["t_ms"]) / 1000)
            y.append(int(r["posisi"]) * MM)
    ax.plot(t, y, ls, color=c, lw=1.2, label=f"Ulangan {i} ({j})")
ax.axhline(0, color="black", lw=0.6)
ax.set_xlabel("Waktu sejak start (s)")
ax.set_ylabel("Posisi garis (mm)")
ax.legend(loc="upper left", fontsize=8, frameon=True, edgecolor="black", ncol=4)
ax.grid(False)
for s in ax.spines.values():
    s.set_color("black")
fig.text(0.99, 0.01, "Sumber: log ESP32 (kotak hitam) 21/12/2026", ha="right", fontsize=7)
fig.tight_layout()
fig.savefig(DASAR / "grafik" / "grafik-3-ulangan.png")
print("ok")
