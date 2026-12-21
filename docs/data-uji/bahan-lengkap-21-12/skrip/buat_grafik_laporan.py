# -*- coding: utf-8 -*-
"""Generator 4 grafik hasil uji LFM X1 untuk laporan akhir (Gambar 2.7 - 2.10).
Semua data asli dari data logger ESP32 21/12/2026 (pagi 12.40 + sore 16.44).
Resolusi 1800 px lebar (300 DPI pada lebar cetak A4 15 cm, <=2048 px bebas blur Google Docs).
"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DASAR = Path(__file__).resolve().parent.parent
PAGI = DASAR.parent / "kotak-2026-12-21_1240"
SORE = DASAR.parent / "kotak-2026-12-21_1644"
OUT = DASAR / "grafik"
OUT.mkdir(parents=True, exist_ok=True)

MM = 41.39 / 1000.0  # 1000 satuan posisi = 41,39 mm (setengah busur sensor)

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 8.6,
    "axes.edgecolor": "#222222",
    "axes.linewidth": 0.9,
})


def load_csv(path: Path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ==============================================================================
# GAMBAR 2.7 — POSISI GARIS 3 ULANGAN BERTURUT-TURUT (j0008-j0010)
# ==============================================================================
def buat_g27():
    fig, ax = plt.subplots(figsize=(6.0, 2.95), dpi=300)
    ax.axhspan(-10, 10, color="#fff2cc", zorder=0, label="Pita ±10 mm")
    gaya = [
        ("j0008", "#1f77b4", "Ulangan 1 (j0008)"),
        ("j0009", "#d62728", "Ulangan 2 (j0009)"),
        ("j0010", "#2ca02c", "Ulangan 3 (j0010)"),
    ]
    for j, c, lbl in gaya:
        rows = load_csv(PAGI / f"{j}.csv")
        t = [int(r["t_ms"]) / 1000.0 for r in rows if int(r["pola"], 16) != 0]
        y = [int(r["posisi"]) * MM for r in rows if int(r["pola"], 16) != 0]
        ax.plot(t, y, color=c, lw=1.25, label=lbl)

    ax.axhline(0, color="#222222", lw=0.7)
    ax.set_xlabel("Waktu sejak start (s)")
    ax.set_ylabel("Posisi garis (mm)")
    ax.set_ylim(-44, 44)
    ax.grid(True, linestyle=":", alpha=0.45, color="#999999")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=4,
              frameon=True, facecolor="white", edgecolor="#444444", fontsize=7.8,
              columnspacing=0.9, handlelength=1.6)
    fig.text(0.985, 0.012, "Sumber: data logger ESP32 21/12/2026", ha="right", fontsize=7.8, color="#444444")
    fig.tight_layout(rect=[0, 0.035, 1, 0.99])
    out = OUT / "grafik-3-ulangan.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


# ==============================================================================
# GAMBAR 2.8 — WAKTU BERHENTI SAAT GARIS HILANG (12/12 PERCOBAAN vs BATAS 1 s)
# ==============================================================================
def buat_g28():
    data = [
        ("j0003\n(pagi)", 419, "pagi"),
        ("j0004\n(pagi)", 388, "pagi"),
        ("j0007\n(pagi)", 366, "pagi"),
        ("j0014\n(pagi)", 382, "pagi"),
        ("j0018\n(sore)", 352, "sore"),
        ("j0026\n(sore)", 354, "sore"),
        ("j0027\n(sore)", 418, "sore"),
        ("j0028\n(sore)", 377, "sore"),
        ("j0029\n(sore)", 383, "sore"),
        ("j0031\n(sore)", 353, "sore"),
        ("j0033\n(sore)", 366, "sore"),
        ("j0034\n(sore)", 377, "sore"),
    ]
    labels = [d[0] for d in data]
    vals = [d[1] for d in data]
    colors = ["#2563eb" if d[2] == "pagi" else "#0d9488" for d in data]
    rata = sum(vals) / len(vals)

    fig, ax = plt.subplots(figsize=(6.0, 3.15), dpi=300)
    x = list(range(len(vals)))
    bars = ax.bar(x, vals, width=0.62, color=colors, edgecolor="#1e293b", linewidth=0.7, zorder=3)

    l1 = ax.axhline(1000, color="#dc2626", linestyle="--", lw=1.6, zorder=4, label="Target maksimal (1.000 ms / 1 s)")
    l2 = ax.axhline(rata, color="#f59e0b", linestyle="-.", lw=1.35, zorder=4, label=f"Rata-rata 12 uji ({rata:.0f} ms)")
    l3 = ax.axhline(350, color="#475569", linestyle=":", lw=1.15, zorder=2, label="Batas program (350 ms)")

    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 22, f"{v}", ha="center", va="bottom",
                fontsize=8.2, fontweight="bold", color="#111827")

    p_pagi = Patch(facecolor="#2563eb", edgecolor="#1e293b", linewidth=0.7, label="Uji pagi (4×)")
    p_sore = Patch(facecolor="#0d9488", edgecolor="#1e293b", linewidth=0.7, label="Uji sore (8×)")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.8)
    ax.set_ylabel("Waktu berhenti (ms)")
    ax.set_ylim(0, 1120)
    ax.grid(True, axis="y", linestyle=":", alpha=0.45, color="#999999", zorder=0)
    ax.legend(handles=[l1, l2, l3, p_pagi, p_sore],
              loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3,
              frameon=True, facecolor="white", edgecolor="#444444", fontsize=7.7, columnspacing=0.9)
    fig.text(0.985, 0.012, "Sumber: data logger ESP32 21/12/2026 (12/12 LULUS ≤ 1.000 ms)",
             ha="right", fontsize=7.8, color="#444444")
    fig.tight_layout(rect=[0, 0.035, 1, 0.99])
    out = OUT / "grafik-berhenti-garis-hilang.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


# ==============================================================================
# GAMBAR 2.9 — RESPONS KENDALI PD (POSISI GARIS & PWM MOTOR) PERCOBAAN TERBAIK j0011
# ==============================================================================
def buat_g29():
    rows = load_csv(PAGI / "j0011.csv")
    t_all = [int(r["t_ms"]) / 1000.0 for r in rows]
    pwm_l = [int(r["pwm_kiri"]) for r in rows]
    pwm_r = [int(r["pwm_kanan"]) for r in rows]

    t_vis, y_vis, t_lost, y_lost = [], [], [], []
    for r in rows:
        t = int(r["t_ms"]) / 1000.0
        y = int(r["posisi"]) * MM
        if int(r["pola"], 16) != 0:
            t_vis.append(t)
            y_vis.append(y)
        else:
            t_lost.append(t)
            y_lost.append(y)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 3.85), dpi=300, sharex=True,
                                   gridspec_kw={"height_ratios": [1.05, 1.0]})

    # Panel atas: Posisi garis
    ax1.axhspan(-10, 10, color="#fff2cc", zorder=0, label="Pita ±10 mm")
    ax1.plot(t_vis, y_vis, color="#1d4ed8", lw=1.3, label="Garis terbaca (95% waktu)")
    if t_lost:
        ax1.scatter(t_lost, y_lost, color="#ea580c", s=16, zorder=4, label="Keluar sensor (akhir uji)")
    ax1.axhline(0, color="#222222", lw=0.7)
    ax1.set_ylabel("Posisi garis (mm)")
    ax1.set_ylim(-24, 46)
    ax1.grid(True, linestyle=":", alpha=0.45, color="#999999")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.03), ncol=3,
               frameon=True, facecolor="white", edgecolor="#444444", fontsize=7.8, columnspacing=0.9)
    ax1.text(0.015, 0.78, "Simpangan rata-rata: 4,1 mm · Durasi stabil: 12,9 s",
             transform=ax1.transAxes, fontsize=8.0,
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#cbd5e1", alpha=0.92))

    # Panel bawah: Koreksi PWM motor kiri & kanan
    ax2.plot(t_all, pwm_l, color="#1d4ed8", lw=1.15, label="PWM motor kiri")
    ax2.plot(t_all, pwm_r, color="#ea580c", lw=1.15, label="PWM motor kanan")
    ax2.axhline(0, color="#222222", lw=0.7)
    ax2.set_xlabel("Waktu sejak start (s)")
    ax2.set_ylabel("PWM motor (−255..255)")
    ax2.set_ylim(-275, 285)
    ax2.grid(True, linestyle=":", alpha=0.45, color="#999999")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.52, 0.03), ncol=2,
               frameon=True, facecolor="white", edgecolor="#444444", fontsize=8.0)

    fig.text(0.985, 0.01, "Sumber: data logger ESP32 21/12/2026 (berkas j0011.csv, 25 sampel/s)",
             ha="right", fontsize=7.8, color="#444444")
    fig.tight_layout(rect=[0, 0.032, 1, 0.99], h_pad=0.55)
    out = OUT / "grafik-respon-pd-j0011.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


# ==============================================================================
# GAMBAR 2.10 — TEGANGAN BATERAI SELAMA 34 PERCOBAAN JALAN vs BATAS PEMUTUS 6,4 V
# ==============================================================================
def buat_g210():
    fig, ax = plt.subplots(figsize=(6.0, 3.05), dpi=300)

    semua = [(PAGI / f"j{i:04d}.csv") for i in range(2, 16)] + [(SORE / f"j{i:04d}.csv") for i in range(16, 36)]
    first_bg = True
    for p in semua:
        if p.stem in ("j0011", "j0026"):
            continue
        rows = load_csv(p)
        t = [int(r["t_ms"]) / 1000.0 for r in rows if int(r["vbat_mv"]) > 1000]
        v = [int(r["vbat_mv"]) / 1000.0 for r in rows if int(r["vbat_mv"]) > 1000]
        ax.plot(t, v, color="#cbd5e1", lw=0.85, alpha=0.85, zorder=1,
                label="32 percobaan lainnya" if first_bg else None)
        first_bg = False

    min_t, min_v = 0.0, 9.9
    for path, col, lbl, z in [
        (PAGI / "j0011.csv", "#2563eb", "j0011 — terbaik (7,30–7,52 V)", 3),
        (SORE / "j0026.csv", "#ea580c", "j0026 — terendah (6,85 V)", 4),
    ]:
        rows = load_csv(path)
        t = [int(r["t_ms"]) / 1000.0 for r in rows if int(r["vbat_mv"]) > 1000]
        v = [int(r["vbat_mv"]) / 1000.0 for r in rows if int(r["vbat_mv"]) > 1000]
        ax.plot(t, v, color=col, lw=1.55, zorder=z, label=lbl)
        if path.stem == "j0026":
            idx = min(range(len(v)), key=lambda k: v[k])
            min_t, min_v = t[idx], v[idx]

    ax.annotate(f"Terendah: {min_v:.2f} V".replace(".", ","), xy=(min_t, min_v), xytext=(min_t + 2.6, min_v - 0.16),
                fontsize=8.2, fontweight="bold", color="#c2410c",
                arrowprops=dict(arrowstyle="->", color="#c2410c", lw=1.0))

    ax.axhline(6.4, color="#dc2626", linestyle="--", lw=1.6, zorder=5,
               label="Batas pemutus motor (6,4 V / 3,2 V per sel)")
    ax.axhspan(6.2, 6.4, color="#fee2e2", alpha=0.75, zorder=0)
    ax.text(33.4, 6.43, "Batas aman ≥ 6,4 V", ha="right", va="bottom",
            fontsize=8.0, fontweight="bold", color="#b91c1c")

    ax.set_xlabel("Waktu sejak mulai jalan (s)")
    ax.set_ylabel("Tegangan baterai 2S (V)")
    ax.set_ylim(6.25, 7.75)
    ax.set_xlim(0, 34)
    ax.grid(True, linestyle=":", alpha=0.45, color="#999999")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2,
              frameon=True, facecolor="white", edgecolor="#444444", fontsize=7.9)
    fig.text(0.985, 0.012, "Sumber: data logger ESP32 21/12/2026 (34 jalan pagi + sore, 25 sampel/s)",
             ha="right", fontsize=7.8, color="#444444")
    fig.tight_layout(rect=[0, 0.035, 1, 0.99])
    out = OUT / "grafik-tegangan-baterai.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Saved {out.name}")


if __name__ == "__main__":
    buat_g27()
    buat_g28()
    buat_g29()
    buat_g210()
