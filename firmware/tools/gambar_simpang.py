"""Gambar rekam simpang (perintah robot "rekam", 21/12) jadi PNG: simpang seperti terlihat oleh 12 sensor.

Pakai:
    python firmware/tools/gambar_simpang.py <s0001.csv | semua.txt> [--waktu] [--keluar folder]

Masukan: berkas sNNNN.csv dari ambil_kotak.ps1, atau semua.txt / salinan konsol yang berisi bagian
"##### s0001.bin ..." (semua rekaman simpang di dalamnya digambar). Keluaran: sNNNN.png di sebelah masukan.

Gambar kiri  = "foto" lintasan dari sensor: kolom = S1..S12 di posisi x aslinya (mm, + = kanan robot), baris = jarak
               tempuh dari encoder (mm, ke atas = maju). Hitam = sensor melihat garis (nilai 1000), putih = lantai (0).
               Perempatan muncul sebagai pita hitam melintang selebar semua sensor; simpang T hanya sampai satu sisi.
               Tanda biru di kiri / oranye di kanan = robot sudah memutuskan "ada cabang kiri / kanan" (3 bacaan berturut-turut).
               Garis abu-abu tipis = fase rute berganti (CHECK = mulai memeriksa simpang, TURN = berbelok, dst.).
Gambar kanan = posisi garis (-1000..1000) dan PWM motor pada jarak yang sama.
Kalau robot tidak berpindah (encoder diam / rusak), sumbu tegak otomatis memakai waktu; paksa dengan --waktu.
"""
import argparse
import csv
import io
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

FASE = ["WATCH", "CHECK", "SKIP", "CROSS", "APPROACH", "SETTLE", "TURN", "POST"]
MODE = {0: "diam", 1: "ikut garis", 2: "rute", 3: "kalibrasi", 4: "motor", 9: "prog jalan"}
KIRI, KANAN = "#257de0", "#f47230"  # slot 1 dan 2 palet bawaan (sudah diuji buta warna)
TEKS, TEKS2 = "#191919", "#666666"
PER_SAMPEL = {"t_ms", "jarak_mm", "posisi", "pwm_kiri", "pwm_kanan", "fase", "mode", "cabang_kiri", "cabang_kanan", "S"}


def pecah(teks):
    """Kembalikan daftar (nama, keterangan, baris CSV) untuk tiap rekaman simpang di teks."""
    hasil, nama, ket, isi = [], None, "", None
    for baris in teks.splitlines():
        if baris.startswith("##### "):
            bagian = baris[6:].split(" ", 1)
            if bagian[0] == "akhir":
                if nama and isi:
                    hasil.append((nama, ket, isi))
                nama, isi = None, None
            elif bagian[0].startswith("s") and bagian[0].endswith(".bin"):
                nama, ket, isi = bagian[0][:-4], bagian[1] if len(bagian) > 1 else "", []
            else:
                nama, isi = None, None
            continue
        if isi is not None:
            isi.append(baris)
    if not hasil and "# x_mm" in teks:  # berkas sNNNN.csv dari ambil_kotak.ps1 (tanpa baris #####)
        hasil.append((None, "", teks.splitlines()))
    return hasil


def baca(baris):
    x_mm, data = None, []
    kepala = None
    for b in baris:
        b = b.strip()
        if not b:
            continue
        if b.startswith("# x_mm"):
            x_mm = [float(v) for v in b.split(",")[1:]]
            continue
        if b.startswith("t_ms"):
            kepala = b.split(",")
            continue
        if kepala and b[0].isdigit():
            data.append(b.split(","))
    if not kepala or not data:
        raise ValueError("tidak ada data rekam simpang (baris t_ms,... tidak ketemu)")
    kol = {k: i for i, k in enumerate(kepala)}
    arr = lambda k, f=float: np.array([f(r[kol[k]]) for r in data])  # noqa: E731
    d = {k: arr(k) for k in ["t_ms", "jarak_mm", "posisi", "pwm_kiri", "pwm_kanan", "fase", "mode"]}
    d["cabang_kiri"] = arr("cabang_kiri", int)
    d["cabang_kanan"] = arr("cabang_kanan", int)
    d["S"] = np.array([[float(r[kol[f"S{k}"]]) for k in range(1, 13)] for r in data])
    if x_mm is None:  # rekaman lama tanpa baris x: koordinat busur rev B dari RobotConfig.h
        x_mm = [-41.39, -35.26, -28.01, -20.19, -12.22, -4.25, 4.25, 12.22, 20.19, 28.01, 35.26, 41.39]
    d["x_mm"] = np.array(x_mm)
    return d


def tepi(nilai):
    """Batas sel untuk pcolormesh dari titik tengah yang tidak berjarak sama."""
    nilai = np.asarray(nilai, dtype=float)
    if len(nilai) == 1:
        return np.array([nilai[0] - 0.5, nilai[0] + 0.5])
    tengah = (nilai[:-1] + nilai[1:]) / 2
    return np.concatenate([[nilai[0] - (tengah[0] - nilai[0])], tengah, [nilai[-1] + (nilai[-1] - tengah[-1])]])


def gambar(d, judul, keluar, pakai_waktu):
    jarak = d["jarak_mm"] - d["jarak_mm"][0]
    if not pakai_waktu and (np.ptp(jarak) < 20 or np.any(np.diff(jarak) < -5)):
        pakai_waktu = True
        catatan = "encoder hampir tidak berubah / mundur: sumbu tegak memakai waktu"
    else:
        catatan = ""
    y = d["t_ms"] / 1000.0 if pakai_waktu else jarak
    label_y = "waktu (s)" if pakai_waktu else "jarak tempuh dari encoder (mm), ke atas = maju"
    if not pakai_waktu:  # urutkan menurut jarak, satu sampel per jarak (saat berputar di tempat jaraknya tetap)
        urut = np.argsort(y, kind="stable")
        _, pertama = np.unique(y[urut], return_index=True)
        idx = urut[pertama]
        d = {k: (v[idx] if k in PER_SAMPEL else v) for k, v in d.items()}
        y = y[idx]

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 9), gridspec_kw={"width_ratios": [3, 2]}, sharey=True)
    fig.patch.set_facecolor("white")
    xe = tepi(d["x_mm"])
    ye = tepi(y)
    ax.pcolormesh(xe, ye, d["S"], cmap="Greys", vmin=0, vmax=1000, shading="flat")
    lebar = xe[-1] - xe[0]
    for sisi, warna, x0, nama in [("cabang_kiri", KIRI, xe[0] - 0.06 * lebar, "cabang kiri terdeteksi"),
                                  ("cabang_kanan", KANAN, xe[-1], "cabang kanan terdeteksi")]:
        on = d[sisi] == 1
        for i in np.nonzero(on)[0]:
            ax.add_patch(plt.Rectangle((x0, ye[i]), 0.06 * lebar, ye[i + 1] - ye[i], color=warna, lw=0))
        ax.plot([], [], color=warna, lw=6, label=nama)
    # fase rute berganti
    fase = d["fase"].astype(int)
    for i in range(1, len(fase)):
        if fase[i] != fase[i - 1] and fase[i] >= 0:
            ax.axhline(y[i], color=TEKS2, lw=0.6, ls="--")
            ax.text(xe[-1] + 0.07 * lebar, y[i], FASE[fase[i]] if fase[i] < len(FASE) else str(fase[i]),
                    fontsize=7, color=TEKS2, va="center")
    ax.set_xlim(xe[0] - 0.07 * lebar, xe[-1] + 0.07 * lebar)
    ax.set_xticks(d["x_mm"])
    ax.set_xticklabels([f"S{k}" for k in range(1, 13)], fontsize=8)
    ax.set_xlabel("sensor (posisi asli di busur; kiri robot di kiri)", color=TEKS)
    ax.set_ylabel(label_y, color=TEKS)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.07), ncol=2, frameon=False, fontsize=8)
    ax.set_title("Lintasan seperti terlihat sensor (hitam = garis)", fontsize=10, color=TEKS)

    ax2.plot(d["posisi"], y, color=TEKS, lw=1.2, label="posisi garis")
    ax2.plot(d["pwm_kiri"] * 4, y, color=KIRI, lw=1, alpha=0.8, label="PWM kiri × 4")
    ax2.plot(d["pwm_kanan"] * 4, y, color=KANAN, lw=1, alpha=0.8, label="PWM kanan × 4")
    ax2.axvline(0, color=TEKS2, lw=0.6)
    ax2.set_xlim(-1050, 1050)
    ax2.set_xlabel("posisi (−1000 kiri .. 1000 kanan), PWM × 4", color=TEKS)
    ax2.grid(axis="x", color="#e6e6e6", lw=0.6)
    ax2.legend(loc="upper left", bbox_to_anchor=(0, -0.07), ncol=1, frameon=False, fontsize=8)
    ax2.set_title("Posisi dan motor", fontsize=10, color=TEKS)
    for a in (ax, ax2):
        for s in a.spines.values():
            s.set_color("#cccccc")
    mode = sorted(set(int(m) for m in d["mode"]))
    sub = f"mode: {', '.join(MODE.get(m, str(m)) for m in mode)}; {len(y)} sampel"
    if catatan:
        sub += f"\n{catatan}"
    fig.suptitle(f"{judul}\n{sub}", fontsize=10, color=TEKS)
    fig.tight_layout()
    fig.savefig(keluar, dpi=130, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("masukan")
    ap.add_argument("--waktu", action="store_true", help="sumbu tegak = waktu, bukan jarak encoder")
    ap.add_argument("--keluar", help="folder PNG (bawaan: folder masukan)")
    a = ap.parse_args()
    teks = io.open(a.masukan, encoding="utf-8", errors="replace").read()
    bagian = pecah(teks)
    if not bagian:
        sys.exit("tidak ada rekaman simpang di berkas ini (cari bagian '##### s0001.bin' atau baris '# x_mm')")
    folder = a.keluar or os.path.dirname(os.path.abspath(a.masukan))
    os.makedirs(folder, exist_ok=True)
    for nama, ket, baris in bagian:
        nama = nama or os.path.splitext(os.path.basename(a.masukan))[0]
        d = baca(baris)
        keluar = os.path.join(folder, f"{nama}.png")
        gambar(d, f"{nama} {ket}".strip(), keluar, a.waktu)
        print(f"{keluar}  ({len(d['t_ms'])} sampel)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
