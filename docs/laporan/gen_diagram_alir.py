"""Membuat docs/laporan/gambar/diagram-alir.png (Gambar 2.1 laporan) dengan simbol flowchart standar.

Simbol: oval = mulai, segi enam = inisialisasi, jajar genjang = input/output, persegi panjang = proses,
belah ketupat = keputusan, persegi panjang bergaris ganda = subproses, lingkaran = penghubung.

Jalankan: python docs/laporan/gen_diagram_alir.py   (perlu Microsoft Edge atau Chrome untuk merender)
"""
import os
import shutil
import subprocess
import tempfile
import time

W, H = 1509, 1640
GARIS, TEKS, KET, BIRU = "#5f6b7a", "#0f172a", "#475569", "#2563eb"
out = []


def teks(cx, cy, judul, ket=()):
    """Judul tebal dan keterangan, rata tengah di (cx, cy)."""
    tinggi = 30 * len(judul) + 29 * len(ket)
    y = cy - tinggi / 2 + 23
    for j in judul:
        out.append(f'<text x="{cx}" y="{y:.0f}" class="j">{j}</text>')
        y += 30
    for k in ket:
        out.append(f'<text x="{cx}" y="{y:.0f}" class="k">{k}</text>')
        y += 29


def simbol(jenis, cx, cy, w, h, judul, ket=(), sorot=False):
    x, y, r, b = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    gaya = f'fill="{"#e6edff" if sorot else "#ffffff"}" stroke="{BIRU if sorot else GARIS}" stroke-width="{4 if sorot else 3}" stroke-linejoin="round"'
    if jenis == "terminator":
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" {gaya}/>')
    elif jenis == "penghubung":
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{w / 2}" {gaya}/>')
    else:
        s = 42
        titik = {
            "persiapan": [(x + s, y), (r - s, y), (r, cy), (r - s, b), (x + s, b), (x, cy)],
            "io": [(x + s, y), (r, y), (r - s, b), (x, b)],
            "keputusan": [(cx, y), (r, cy), (cx, b), (x, cy)],
        }.get(jenis, [(x, y), (r, y), (r, b), (x, b)])
        out.append(f'<polygon points="{" ".join(f"{a:g},{c:g}" for a, c in titik)}" {gaya}/>')
        if jenis == "subproses":
            for a in (x + 20, r - 20):
                out.append(f'<line x1="{a}" y1="{y}" x2="{a}" y2="{b}" stroke="{GARIS}" stroke-width="3"/>')
    teks(cx, cy, judul, ket)


def panah(*titik, kepala=True):
    out.append(f'<polyline points="{" ".join(f"{a:g},{b:g}" for a, b in titik)}" fill="none" stroke="{GARIS}" '
               f'stroke-width="3"{" marker-end=\"url(#p)\"" if kepala else ""}/>')


def label(x, y, t, rata="start"):
    out.append(f'<text x="{x}" y="{y}" class="l" text-anchor="{rata}">{t}</text>')


T, R = 560, 1185  # sumbu kolom tengah dan kanan

simbol("terminator", T, 52, 260, 72, ["Mulai"])
simbol("persiapan", T, 200, 600, 128, ["Inisialisasi"], ["motor mati, multiplexer, ADC1, kalibrasi NVS", "hotspot Wi-Fi LFM-X1 nyala"])
simbol("io", T, 364, 560, 100, ["Tunggu perintah"], ["dari halaman web atau serial"])
simbol("keputusan", T, 534, 340, 144, ["Perintah?"])
simbol("subproses", R, 534, 480, 104, ["Kalibrasi sensor"], ["min–maks selama 10 s, simpan NVS"])
simbol("io", T, 712, 560, 96, ["Baca 12 sensor"], ["lewat multiplexer"])
simbol("proses", T, 852, 520, 96, ["Hitung posisi garis"], ["error e = posisi − 0"])
simbol("keputusan", T, 1014, 360, 152, ["Garis hilang", "atau STOP?"])
simbol("proses", 160, 1014, 260, 100, ["Motor berhenti"], ["kembali menunggu"])
simbol("penghubung", 160, 1142, 64, 64, ["A"])
simbol("keputusan", T, 1216, 360, 152, ["Simpang", "pemicu indeks?"])
simbol("subproses", R, 1216, 480, 132, ["Aksi indeks"], ["maju atau belok terukur encoder", "kunci ke garis, indeks + 1"])
simbol("keputusan", R, 1014, 340, 152, ["Indeks", "terakhir?"])
simbol("penghubung", 886, 1014, 64, 64, ["A"])
simbol("proses", T, 1406, 520, 104, ["Kendali PD"], ["u = Kp · e + Kd · Δe"], sorot=True)
simbol("io", T, 1566, 560, 104, ["Kirim PWM ke motor"], ["kiri dan kanan = dasar ± u"])

panah((T, 88), (T, 133))
panah((T, 264), (T, 311))
panah((T, 414), (T, 459))
panah((T + 170, 534), (R - 243, 534))
panah((R, 482), (R, 364), (T + 264, 364))
panah((T, 606), (T, 661))
panah((T, 760), (T, 801))
panah((T, 900), (T, 935))
panah((T - 180, 1014), (293, 1014))
panah((160, 1110), (160, 1067))
panah((160, 964), (160, 364), (T - 262, 364))
panah((T, 1090), (T, 1137))
panah((T + 180, 1216), (R - 243, 1216))
panah((R, 1150), (R, 1093))
panah((R - 170, 1014), (921, 1014))
panah((R, 938), (R, 712), kepala=False)
panah((T, 1292), (T, 1351))
panah((T, 1458), (T, 1511))
panah((T + 259, 1566), (1478, 1566), (1478, 712), (T + 264, 712))

label(836, 522, "kalibrasi", "middle")
label(T + 20, 640, "mulai rute")
label(336, 1002, "ya", "middle")
label(T + 20, 1120, "tidak")
label(840, 1204, "ya", "middle")
label(968, 1002, "ya", "middle")
label(R + 20, 900, "tidak")
label(T + 20, 1328, "tidak")
label(1462, 1500, "ulangi tiap 1 ms", "end")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><marker id="p" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.4" markerHeight="5.4" orient="auto">
<path d="M0,0 L10,5 L0,10 z" fill="{GARIS}"/></marker></defs>
<style>text{{font-family:"Segoe UI",Arial,sans-serif;fill:{TEKS}}} .j{{font-size:26px;font-weight:700;text-anchor:middle}}
.k{{font-size:23px;fill:{KET};text-anchor:middle}} .l{{font-size:23px;fill:{KET}}}</style>
<rect width="{W}" height="{H}" fill="#ffffff"/>
{chr(10).join(out)}
</svg>'''

if __name__ == "__main__":
    tujuan = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gambar", "diagram-alir.png")
    peramban = next(p for p in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ) if os.path.exists(p))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        html = os.path.join(d, "alir.html")
        with open(html, "w", encoding="utf-8") as f:
            f.write(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg}')
        png = os.path.join(d, "alir.png")
        subprocess.run([peramban, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                        "--user-data-dir=" + os.path.join(d, "profil"), f"--window-size={W},{H}", f"--screenshot={png}",
                        "file:///" + html.replace("\\", "/")], check=True, capture_output=True, timeout=90)
        for _ in range(60):  # Edge kadang kembali sebelum berkasnya selesai ditulis
            if os.path.exists(png) and os.path.getsize(png) > 0:
                break
            time.sleep(0.5)
        time.sleep(0.5)
        shutil.copyfile(png, tujuan)
    print(tujuan)
