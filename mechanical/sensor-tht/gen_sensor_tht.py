"""Pemasangan PCB sensor THT (LED + fototransistor 3 mm di sisi bawah) di sasis cetak X1 yang SUDAH ADA (14/12/2026).

Sasis tidak dicetak ulang: hanya skid baru (lebih tinggi) + ganjal tipis. Fungsi mesh, STL, dan bentuk skid dipakai ulang
dari ../cetak-x1/gen_cetak_x1.py (diimpor, berkasnya tidak diubah). Data PCB dibaca tanpa KiCad
(../cetak-x1/kicad_tanpa_pcbnew.py). Ukuran PCB baru = hardware/sensor-tht/SPEC.md; kalau
hardware/sensor-tht/sensor-tht.kicad_pcb sudah ada, outline + komponennya dari berkas itu.

Keluaran: stl/*.stl (posisi cetak), tampak-samping.png (kalau matplotlib ada), dan angka di layar.
Jalankan: py mechanical/sensor-tht/gen_sensor_tht.py   (numpy, shapely >= 2.1, trimesh; KiCad tidak perlu)

Koordinat robot (mm): x kanan, y maju, (0, 0) = tengah poros roda; KiCad X = 200 + x, Y = 180,55 - y.
z di skrip ini = tinggi saat robot rata dengan ban O36 (muka bawah pelat hidung di z 11). Robot miring kalau tumpukan depan
(skid + PCB + spacer) tidak 11 mm: jarak ke lantai dihitung tinggi() dari lingkaran ban dan bola skid.
"""
import math, os, sys
sys.dont_write_bytecode = True                  # jangan menulis __pycache__ di folder lain
import numpy as np
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(REPO, "mechanical", "cetak-x1"), os.path.join(REPO, "mechanical", "konsep-v19")]
import gen_cetak_x1 as C
import kicad_tanpa_pcbnew as K

# ------------------------------ ukuran ------------------------------
Z0, Z1 = C.CH_Z0, C.CH_Z1                       # pelat hidung saat rata (11..13)
HY = C.SENS_H[0][1]                             # y lubang H1/H2 = titik tumpu skid
T_PCB = 1.6
LED_H = (5.2, 5.5)                              # ujung lensa di bawah PCB (flange menempel PCB)
SKID = {"A": 9.4, "B": 10.4, "C": 11.4}         # tinggi skid; A = robot rata
REKOM = "B"
GANJAL = 0.6                                    # ganjal penyetel antara skid dan PCB (3 lapis 0,2)
BOLT_L, LUBANG = 10.0, 7.2                      # baut lama M3 x 10; dalam lubang baut di skid dari muka atas
J1_H = 12.0                                     # header XH + steker di atas PCB (batas atas; gen lama 11)
KAKI_J1, SOLDER_F, VIA_B = 2.5, 2.0, 1.0        # kaki J1 di bawah PCB; ujung kaki + solder di atas PCB; kawat via di bawah
TINGGI_ATAS = {"R": 2.5, "U": 2.65, "C": 5.0}

# PCB baru (SPEC.md)
Y0, RB = 40.0, 122.16
def s_(x): return RB - math.sqrt(RB * RB - x * x)
def ry(Y): return round(180.55 - Y, 3)          # Y KiCad -> y robot
SX = [s * x for s in (-1, 1) for x in (4.8, 14.4, 24.0, 33.6, 43.2, 52.8)]
LED = sorted((x, ry(Y0 + s_(x) + 8.0)) for x in SX)
PT = sorted((x, ry(Y0 + s_(x) + 13.4)) for x in SX)
PCB_LAMA = os.path.join(REPO, "hardware", "sensor-garis", "sensor-garis.kicad_pcb")
PCB_BARU = os.path.join(REPO, "hardware", "sensor-tht", "sensor-tht.kicad_pcb")

# ------------------------------ massa (asumsi, belum ditimbang) ------------------------------
FR4, CU = 1.85, 0.0313 * 0.6                    # g/cm3; g/cm2 per sisi (tembaga 35 um, terisi 60 %)
KOMP_BARU = {"12 LED 3 mm": 12 * 0.12, "12 fototransistor 3 mm": 12 * 0.12, "24 R 1/4 W": 24 * 0.15, "mux SOIC-24W": 0.65,
             "C 100n": 0.15, "JST XH 8": 1.1, "timah + 8 via kawat": 1.8}
KOMP_LAMA = {"12 QRE1113GR": 12 * 0.05, "24 R 0805": 24 * 0.005, "mux SOIC-24W": 0.65, "C 100n": 0.02, "JST XH 8": 1.1,
             "timah": 0.6}


# ------------------------------ tinggi dari lantai ------------------------------
def miring(S):
    """sudut (rad, + = hidung naik) kalau titik terendah skid S mm di bawah muka bawah pelat hidung: garis lantai
    menyinggung ban (r 18, poros 7 mm di atas pelat) dan bola skid (r 20)"""
    a, b, k = HY, (Z0 - S + C.SKID_R) - C.AX_Z, C.SKID_R - C.R_W       # a sin + b cos = k
    return math.asin(k / math.hypot(a, b)) - math.atan2(b, a)


def tinggi(y, z, S):
    """jarak titik (y, z rata) ke lantai"""
    t = miring(S)
    return C.R_W + y * math.sin(t) + (z - C.AX_Z) * math.cos(t)


def ujung(S, z_pcb, led_h, titik):
    """(min, maks) jarak ujung lensa ke lantai untuk deret titik (x, y)"""
    h = [tinggi(y, z_pcb - led_h, S) for _, y in titik]
    return min(h), max(h)


# ------------------------------ data PCB ------------------------------
def outline_spec():
    xs = np.linspace(-59.8, 59.8, 81)
    depan = [(float(x), ry(Y0 + s_(float(x)) - 2.2)) for x in xs]
    pita = Polygon(depan + [(59.8, ry(71.8)), (-59.8, ry(71.8))])
    return unary_union([pita, sbox(-14, ry(87.0), 14, ry(71.8)), sbox(-9, ry(100.5), 9, ry(87.0))])


def busur(a, m, b, n=32):
    (ax, ay), (bx, by), (cx, cy) = a, m, b
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    r, t0 = math.hypot(ax - ux, ay - uy), math.atan2(ay - uy, ax - ux)
    dm, db = ((math.atan2(q[1] - uy, q[0] - ux) - t0) % (2 * math.pi) for q in (m, b))
    if dm > db:
        db -= 2 * math.pi
    return [a] + [(ux + r * math.cos(t0 + db * k / n), uy + r * math.sin(t0 + db * k / n)) for k in range(1, n)] + [b]


def outline_kicad(root):
    """outline Edge.Cuts (garis + busur; polygonize sesudah titik dibulatkan 1 um) ke koordinat robot"""
    P = lambda g, k: tuple(round(v, 3) for v in K.nums(K.one(g, k))[:2])
    ln = []
    for g in root[1:]:
        if not isinstance(g, list) or g[0] not in ("gr_line", "gr_arc", "gr_rect", "gr_poly"):
            continue
        if K.one(g, "layer")[1] != "Edge.Cuts":
            continue
        if g[0] == "gr_line":
            ln.append([P(g, "start"), P(g, "end")])
        elif g[0] == "gr_arc":
            ln.append(busur(P(g, "start"), P(g, "mid"), P(g, "end")))
        elif g[0] == "gr_rect":
            (a, b), (c, d) = P(g, "start"), P(g, "end")
            ln.append([(a, b), (c, b), (c, d), (a, d), (a, b)])
        else:
            q = [tuple(round(v, 3) for v in K.nums(xy)[:2]) for xy in K.kids(K.one(g, "pts"), "xy")]
            ln.append(q + q[:1])
    ps = list(polygonize(unary_union([LineString(p) for p in ln])))
    g = max(ps, key=lambda p: p.area)
    return Polygon([(x - 200.0, 180.55 - y) for x, y in g.exterior.coords])


def pcb_baru():
    """(sumber, outline, kotak komponen atas, kotak bawah, titik solder) di koordinat robot; kotak = (nama, x0, x1, y0, y1,
    tinggi dari muka PCB)"""
    if os.path.exists(PCB_BARU):
        root = K.parse(open(PCB_BARU, encoding="utf-8").read())
        fps = K.footprints(PCB_BARU)
        assert C.holes(fps) == sorted(C.SENS_H), ("H1/H2 bergeser", C.holes(fps))
        atas, bawah, sol = [], [], []
        for f in fps:
            kind = f["ref"][:1]
            if kind in TINGGI_ATAS:
                atas.append((f["ref"], *f["bb"], TINGGI_ATAS[kind]))
            elif kind in "DQ":
                cx, cy = (sum(p["p"][i] for p in f["pads"]) / len(f["pads"]) for i in (0, 1))
                bawah.append((f["ref"], cx - 2.0, cx + 2.0, cy - 2.0, cy + 2.0, LED_H[1]))
            elif kind == "J":
                atas.append(("J1 + steker", *f["bb"], J1_H))
                bawah += [("kaki J1", p["p"][0] - 1, p["p"][0] + 1, p["p"][1] - 1, p["p"][1] + 1, KAKI_J1) for p in f["pads"]]
            if kind not in "H":
                sol += [(f["ref"], *p["p"], max(p["s"]) / 2) for p in f["pads"]]
        for v in K.kids(root, "via"):
            x, y = K.nums(K.one(v, "at"))[:2]
            vx, vy, vr = round(x - 200, 3), ry(y), K.nums(K.one(v, "size"))[0] / 2
            sol.append(("via", vx, vy, vr))
            bawah.append(("via", vx - vr, vx + vr, vy - vr, vy + vr, VIA_B))
        return "sensor-tht.kicad_pcb", outline_kicad(root), atas, bawah, sol
    j1 = [f for f in K.footprints(PCB_LAMA) if f["ref"] == "J1"][0]                # posisi J1 sama dengan PCB lama
    atas = [("J1 + steker", *j1["bb"], J1_H),
            ("zona R, U1, C1 (y > 101,5)", -59.8, 59.8, 101.5, 141.0, max(TINGGI_ATAS.values()))]
    bawah = [(f"{n}{i + 1}", x - 2.0, x + 2.0, y - 2.0, y + 2.0, LED_H[1]) for n, g in (("D", LED), ("Q", PT))
             for i, (x, y) in enumerate(g)]
    bawah += [("kaki J1", p["p"][0] - 1, p["p"][0] + 1, p["p"][1] - 1, p["p"][1] + 1, KAKI_J1) for p in j1["pads"]]
    sol = [(n, x, y, 2.5) for n, g in (("D", LED), ("Q", PT)) for x, y in g] + [("J1", *p["p"], 0.9) for p in j1["pads"]]
    return "SPEC.md (posisi U1/R/C1/via belum ada)", outline_spec(), atas, bawah, sol


# ------------------------------ bagian cetak ------------------------------
def make_skid(h, tanda):
    """skid lama (batang 17 x 9, dasar bola R 20, 2 kantong mur M3, lubang buntu) dengan tinggi h; alur tegak di sisi
    depan = penanda varian (1 / 2 / 3)"""
    lama, C.SB_Z = C.SB_Z, h                    # make_skid() memakai SB_Z sebagai tinggi skid
    p = C.make_skid()
    C.SB_Z = lama
    # lubang baut lama sampai z 1,2 (kulit dasar di tepi lubang hanya 0,1 mm): skid baru cukup tinggi, dasar lubang dinaikkan
    p.feats = [(h - LUBANG if s < 0 and z0 == 1.2 else z0, z1, g, s) for z0, z1, g, s in p.feats]
    p.name = f"Skid sensor THT {h:.1f}"
    for j in range(tanda):
        x = 2.4 * j - 1.2 * (tanda - 1)
        p.cut(h - 5.0, h, sbox(x - 0.5, HY + C.SKID_HY - 0.6, x + 0.5, HY + C.SKID_HY + 1.0))
    return p


def make_ganjal():
    plan = C.rrect(-C.SKID_HX, C.SKID_HX, HY - C.SKID_HY, HY + C.SKID_HY, C.SKID_HY - 0.01)
    return C.Layered("Ganjal skid THT").add(0.0, GANJAL, plan.difference(unary_union(
        [C.circ(x, y, C.M3 / 2, 32) for x, y in C.SENS_H])))


# ------------------------------ gambar ------------------------------
def gambar(kotak, sensor_y, depan, path):
    """tampak samping berskala: robot utuh dengan skid rekomendasi, lalu hidung dengan ketiga skid"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as Pg
    led_y, pt_y = sensor_y
    f = plt.figure(figsize=(13, 6.6), dpi=110)
    gs = f.add_gridspec(2, 3, height_ratios=(1.0, 0.95), hspace=0.1, wspace=0.06, left=0.02, right=0.98, top=0.95, bottom=0.03)

    def isi(ax, k, zoom):
        S = SKID[k] + T_PCB
        t = miring(S)
        T = lambda y, z: (y * math.cos(t) - (z - C.AX_Z) * math.sin(t), tinggi(y, z, S))
        def kot(y0, y1, z0, z1, c, **kw):
            ax.add_patch(Pg([T(y0, z0), T(y1, z0), T(y1, z1), T(y0, z1)], fc=c, ec="#333", lw=0.6, **kw))
        ax.axhspan(-3, 0, color="#d9d9d9")
        ax.axhline(0, color="#333", lw=1)
        ax.add_patch(Circle((0, C.R_W), C.R_W, fc="#e9edf0", ec="#555", lw=1))
        for y0, y1, z0, z1 in kotak:
            kot(y0, y1, z0, z1, "#eef1f4", zorder=1)
        zp = Z0 - T_PCB
        kot(C.TAIL_Y, C.NOSE_Y, Z0, Z1, "#e4572e", zorder=3)                             # pelat sasis
        kot(C.NOSE_Y - C.RIM_W, C.NOSE_Y, Z1, C.RIM_Z, "#e4572e", zorder=3)
        kot(C.BAL_IN[2] - C.BAL_WALL, C.BAL_IN[3] + C.BAL_WALL, Z0, C.BAL_Z1, "#e4572e", alpha=0.25, zorder=2)
        kot(80.05, depan, zp, Z0, "#2e8b57", zorder=4)                                   # PCB sensor
        kot(95.1, 100.9, Z0, Z0 + 7.0, "#f5f1e0", zorder=4)
        kot(96.0, 100.0, Z0 + 7.0, Z0 + J1_H - 1, "#fffaf0", zorder=4)
        kot(97.2, 97.8, zp - KAKI_J1, zp, "#b08d57", zorder=4)
        for x, y in C.SENS_H[:1]:
            kot(y - 2.75, y + 2.75, Z1, Z1 + 3, "#9aa3ab", zorder=5)
            kot(y - 1.5, y + 1.5, Z1 - BOLT_L, Z1, "#9aa3ab", zorder=6)
        h = SKID[k]
        arc = [(HY + u, zp - h + C.SKID_R - math.sqrt(C.SKID_R ** 2 - u * u)) for u in np.linspace(-C.SKID_HY, C.SKID_HY, 15)]
        ax.add_patch(Pg([T(*q) for q in arc + [(HY + C.SKID_HY, zp), (HY - C.SKID_HY, zp)]], fc="#3a7bd5", ec="#333", lw=0.6, zorder=5))
        for y, c, nm in ((led_y, "#ffd43b", "LED"), (pt_y, "#b9a7e8", "PT")):
            kot(y - 2.0, y + 2.0, zp - 1.0, zp, c, zorder=5)
            kot(y - 1.5, y + 1.5, zp - sum(LED_H) / 2 + 1.5, zp - 1.0, c, zorder=5)
            cy, cz = T(y, zp - sum(LED_H) / 2 + 1.5)
            ax.add_patch(Circle((cy, cz), 1.5, fc=c, ec="#333", lw=0.6, zorder=5))
            if zoom:
                d = cz - 1.5
                ax.annotate("", (cy, 0), (cy, d), arrowprops=dict(arrowstyle="<->", lw=1.1, shrinkA=0, shrinkB=0), zorder=7)
                ax.text(cy + (1.0 if nm == "LED" else -1.0), d / 2, f"{nm} {d:.1f}".replace(".", ","), va="center", fontsize=9,
                        ha="left" if nm == "LED" else "right")
        ax.set_aspect("equal")
        ax.axis("off")
        return S, t

    ax = f.add_subplot(gs[0, :])
    isi(ax, REKOM, False)
    ax.set_xlim(-82, 150), ax.set_ylim(-3, 50)
    ax.set_title(f"Robot utuh, tampak samping (depan di kanan), skid {REKOM}", fontsize=11)
    for txt, xy, at in (("PCB sensor THT", (112, 11.6), (112, 27)), ("sasis lama", (40, 12.6), (52, 4.0)),
                        ("skid baru", (HY, 4), (70, 4.0)), ("J1 + steker", (98, 21), (104, 36)), ("kantong pemberat", (88, 25), (88, 43))):
        ax.annotate(txt, xy, at, fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", lw=0.7))
    for i, (k, h) in enumerate(SKID.items()):
        ax = f.add_subplot(gs[1, i])
        S, t = isi(ax, k, True)
        ax.set_xlim(74, 149), ax.set_ylim(-3, 31)
        ax.set_title(f"Skid {k}: {h:.1f} mm, robot {'rata' if abs(t) < 1e-4 else f'hidung naik {math.degrees(t):.1f} derajat'}".replace(".", ","), fontsize=11)
    f.savefig(path)


# ------------------------------ cek ------------------------------
def tabrak(slabs, g, z0, z1):
    """luas tumpang terbesar (mm2) benda cetak (slabs) dengan poligon g setebal z0..z1"""
    return max([p.intersection(g).area for a, b, p in slabs if min(b, z1) - max(a, z0) > 0.05 and not p.is_empty] or [0.0])


def jarak(slabs, g, z0, z1):
    return min([p.distance(g) for a, b, p in slabs if min(b, z1) - max(a, z0) > 0.05 and not p.is_empty] or [1e9])


if __name__ == "__main__":
    import json
    sumber, OUT, ATAS, BAWAH, SOLDER = pcb_baru()
    if any(b[0] == "D1" for b in BAWAH):                          # posisi sensor sebenarnya dari PCB / SPEC
        tengah = lambda k: sorted(((b[1] + b[2]) / 2, (b[3] + b[4]) / 2) for b in BAWAH if b[0][0] == k)
        for nm, spec, nyata in (("LED", LED, tengah("D")), ("fototransistor", PT, tengah("Q"))):
            beda = max(math.dist(p, q) for p, q in zip(spec, nyata))
            print(f"{nm}: beda posisi terbesar terhadap SPEC {beda:.2f} mm")
        LED, PT = tengah("D"), tengah("Q")
    OUT_LAMA = outline_kicad(K.parse(open(PCB_LAMA, encoding="utf-8").read()))
    bx0, by0, bx1, by1 = OUT.bounds
    print(f"PCB baru dari {sumber}: x {bx0:.1f}..{bx1:.1f}, y {by0:.2f}..{by1:.2f}, {OUT.area / 100:.1f} cm2 "
          f"(lama {OUT_LAMA.area / 100:.1f} cm2)")
    yl, yp = ([y for _, y in g] for g in (LED, PT))
    print(f"Deret LED y {min(yl):.1f}..{max(yl):.1f}, fototransistor y {min(yp):.1f}..{max(yp):.1f}; skid y {HY}")

    # ---- STL ----
    parts = {f"tht_skid_{k}_{h:.1f}mm".replace(".", "p", 1): (make_skid(h, i + 1), "flip") for i, (k, h) in enumerate(SKID.items())}
    parts["tht_ganjal_0p6mm"] = (make_ganjal(), "up")
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    print("\nBagian cetak (posisi cetak; massa padat PETG):")
    massa_skid = {}
    for name, (obj, how) in parts.items():
        t = obj.triangles()
        tb = C.to_bed(C.flip_x(t) if how == "flip" else t)
        C.write_stl(tb, os.path.join(HERE, "stl", name + ".stl"), obj.name)
        u = np.ptp(tb.reshape(-1, 3), axis=0)
        g = C.volume(t) / 1000 * C.PETG
        massa_skid[name.split("_")[2]] = g
        assert C.watertight(tb), name
        print(f"  {name:22s} {u[0]:.1f} x {u[1]:.1f} x {u[2]:.1f} mm  {g:.2f} g  tertutup")

    # ---- cara pasang: z PCB (rata) dan jarak ujung lensa ke lantai ----
    LED_M = sum(LED_H) / 2
    def baris(nm, z, S, skid):
        a, b = ujung(S, z, LED_M, LED), ujung(S, z, LED_M, PT)
        print(f"  {nm:50s} {S:5.2f} {math.degrees(miring(S)):+5.2f}  {tinggi(HY, z, S):5.2f}  {tinggi(max(yl), z, S):5.2f}   "
              f"{a[0]:5.2f}..{a[1]:5.2f}  {b[0]:5.2f}..{b[1]:5.2f}  {skid:5.1f}")
    print(f"\nJarak ujung lensa ke lantai (mm), tinggi LED/PT {LED_M} +-0,15. S = muka bawah hidung ke lantai di H1/H2:"
          "\n  10 = sekarang (spacer 3,6 + skid lama, miring), 11 = rata (sasis z 11-13)")
    print(f"  {'cara':50s} {'S':>5s} {'sudut':>5s}  {'zPCB H':>5s} {'zPCB LED':>5s}  {'baris LED':>12s}  {'baris PT':>12s}  skid")
    for S in (10.0, 11.0, 12.0, 13.0):
        baris("(a) di bawah hidung, tanpa spacer, FR4 1,6", Z0 - T_PCB, S, S - T_PCB)
    for S in (10.0, 11.0, 12.0):
        baris("(a) sama, spacer 1,0", Z0 - 1.0 - T_PCB, S, S - T_PCB - 1.0)
    for S in (10.0, 11.0):
        baris("(a) sama, spacer lama 3,6", Z0 - 3.6 - T_PCB, S, S - T_PCB - 3.6)
    baris("    skid lama 4,8 + spacer lama 3,6", Z0 - 3.6 - T_PCB, 10.0, 4.8)
    for S in (9.0, 10.0, 11.0):
        baris("(b1) di atas bibir depan hidung", C.RIM_Z, S, S)
    for S in (10.0, 11.0):
        baris("(b2) rebah di pelat, bibir depan dipotong", Z1, S, S)
    print("  FR4 1,2 dengan skid yang sama:")
    for k, h in SKID.items():
        baris(f"(a) skid {k}, FR4 1,2", Z0 - 1.2, h + 1.2, h)
    print("  Rekomendasi (a), FR4 1,6, dengan rentang tinggi LED 5,2-5,5:")
    hasil = {}
    for k, h in SKID.items():
        for g in (0.0, GANJAL):
            S, z = h + g + T_PCB, Z0 - T_PCB
            lo = ujung(S, z, LED_H[1], LED)[0], ujung(S, z, LED_H[1], PT)[0]
            hi = ujung(S, z, LED_H[0], LED)[1], ujung(S, z, LED_H[0], PT)[1]
            hasil[k, g] = (lo, hi)
            print(f"    skid {k} {h:4.1f}{' + ganjal 0,6' if g else '':13s} sudut {math.degrees(miring(S)):+.2f}  LED {lo[0]:.2f}..{hi[0]:.2f}"
                  f"  PT {lo[1]:.2f}..{hi[1]:.2f}  kaki J1 {tinggi(97.49, z - KAKI_J1, S):.1f}  ekor sasis {tinggi(C.TAIL_Y, Z0, S):.1f}")

    # ---- tabrakan (koordinat rata; PCB, sasis, dan roda bergerak sebagai satu benda) ----
    utama = K.footprints(os.path.join(REPO, "hardware", "pcb-utama", "pcb-utama.kicad_pcb"))
    sasis = C.make_sasis(utama).slabs()[1]
    V19 = json.load(open(os.path.join(REPO, "mechanical", "konsep-v19", "konsep-v19-model.json"), encoding="utf-8"))
    lain, semua, samping = [], [], []
    for o in V19["meshes"]:
        p = np.array(o["p"], float).reshape(-1, 3)
        (x0, y0, z0), (x1, y1, z1) = p.min(0), p.max(0)
        if o["g"] not in ("kabel", "sensor"):
            semua.append((x0, x1, y0, y1, z0, z1))
            if o["g"] not in ("iface", "oled", "frame") and not o["n"].startswith(("Skid", "Ball", "Velg", "Ban", "Baut", "Mur", "Boss")):
                samping.append((y0, y1, z0, z1))                  # OLED + board interface sudah dibuang (13/12)
            if not o["n"].startswith(("Skid plate", "Ball caster", "Ban", "Velg", "Mur M3")):
                lain.append((o["n"], x0, x1, y0, y1, z0, z1))
    for f in utama:                                               # ekor kaki THT PCB utama
        for pd in f["pads"]:
            if pd["pth"]:
                x, y = pd["p"]
                lain.append((f"kaki THT {f['ref']}", x - .6, x + .6, y - .6, y + .6, C.MB_Z0 - C.THT_TAIL, C.MB_Z0))
    for x, y in C.SENS_H:
        lain.append(("kepala baut M3 sensor", x - 2.75, x + 2.75, y - 2.75, y + 2.75, Z1, Z1 + 3.0))
    for s in (1, -1):
        lain.append(("ban", *sorted((s * C.WX, s * C.WO)), -C.R_W, C.R_W, 0.0, 2 * C.R_W))

    def cek(nm, z):
        """PCB (sisi bawah di z) + komponennya terhadap sasis, PCB utama, roda, komponen lain"""
        zt, masalah = z + T_PCB, []
        benda = [("PCB sensor", OUT, z, zt)]
        benda += [(n, sbox(x0, y0, x1, y1), zt, zt + h) for n, x0, x1, y0, y1, h in ATAS]
        benda += [(n, sbox(x0, y0, x1, y1), z - h, z) for n, x0, x1, y0, y1, h in BAWAH]
        benda += [(f"solder {n}", C.circ(x, y, r, 16), zt, zt + SOLDER_F) for n, x, y, r in SOLDER if n != "J1"]
        for n, g, a, b in benda:
            luas = tabrak(sasis, g, a, b)
            if luas > 0.05:
                masalah.append(f"{n} <-> sasis ({luas:.1f} mm2)")
            for q in lain:
                t = min(b, q[6]) - max(a, q[5])
                ar = g.intersection(sbox(q[1], q[3], q[2], q[4])).area
                if q[0].startswith("kepala baut") and n == "PCB sensor" and a >= Z1 - 0.1:
                    continue
                if t > 0.05 and ar > 0.05:
                    masalah.append(f"{n} <-> {q[0]} ({ar:.1f} mm2, tebal {t:.1f})")
        print(f"  {nm}: {'0 tabrakan' if not masalah else ''}")
        for m in sorted(set(masalah)):
            print("     -", m)
        return benda
    print("\nTabrakan:")
    benda = cek("(a) di bawah hidung tanpa spacer", Z0 - T_PCB)
    cek("(b1) di atas bibir depan hidung", C.RIM_Z)
    cek("(b2) rebah di atas pelat", Z1)
    j1 = [b for b in benda if b[0] == "J1 + steker"][0]
    plan_skid = [p for a, b, p in make_skid(SKID["C"], 1).slabs()[1]]
    kantong = unary_union([p for a, b, p in C.add_ballast(C.Layered("")).slabs()[1]])
    plat = C.plate_outline()
    print("Celah mendatar (mm):")
    print(f"  J1 + steker (courtyard) ke tepi depan hidung/bibir {j1[1].distance(plat.intersection(sbox(-13, 0, 13, 94))):.2f}, "
          f"ke kantong pemberat {j1[1].distance(kantong):.2f}")
    print(f"  pita PCB (|x| > 14,5) ke 'telinga' sasis {OUT.difference(sbox(-14.5, 0, 14.5, 109)).distance(plat):.2f}; "
          f"PCB ke ban {OUT.distance(sbox(C.WX, -18, C.WO, 18)):.1f}")
    skid2d = unary_union(plan_skid)
    print("  skid ke " + ", ".join(f"{n} {min(b[1].distance(skid2d) for b in benda if b[0].startswith(p)):.1f}" for n, p in
                                   (("kaki J1", "kaki J1"), ("LED", "D"), ("fototransistor", "Q")) ))
    zona_f = plat.buffer(0.5)
    naik = [(n, x, y) for n, x, y, r in SOLDER if n != "J1" and C.circ(x, y, r, 16).intersects(zona_f)]
    turun = [(n, x, y) for n, x, y, r in SOLDER if C.circ(x, y, r, 16).distance(skid2d) < 0.5]
    print(f"  solder sisi atas di bawah hidung: {naik or 'tidak ada'}; solder di tapak skid: {turun or 'tidak ada'}")

    # ---- ukuran robot ----
    lo, hi = np.array([s[0::2] for s in semua]).min(0), np.array([s[1::2] for s in semua]).max(0)
    print("\nUkuran robot (batas 250 x 200 x 100):")
    for k, h in SKID.items():
        S = h + T_PCB
        t = miring(S)
        pj = (by1 - lo[1]) * math.cos(t) + (hi[2] - Z0) * abs(math.sin(t))
        zmax = max(tinggi(s[3] if t > 0 else s[2], s[5], S) for s in semua)
        print(f"  skid {k}: panjang {pj:.1f} (y {lo[1]:.1f}..{by1:.1f}), lebar {max(bx1 - bx0, 2 * C.WO):.1f}, tinggi {zmax:.1f}")

    # ---- baut ----
    butuh = (Z1 - Z0) + T_PCB + C.NUT_H
    print(f"\nBaut: pelat {Z1 - Z0:.1f} + PCB {T_PCB} + mur {C.NUT_H} = {butuh:.1f} mm (dengan ganjal {butuh + GANJAL:.1f}); M3 x 10 lama "
          f"masuk {BOLT_L - 3.6:.1f} mm ke skid, lubang skid sedalam {LUBANG} (M3 x 12 mentok)")

    # ---- massa ----
    def papan(luas, t, sisi):
        return luas / 100 * (t / 10 * FR4 + CU * sisi)
    lama = papan(OUT_LAMA.area, 1.6, 2) + sum(KOMP_LAMA.values())
    print(f"\nMassa PCB lama: papan {papan(OUT_LAMA.area, 1.6, 2):.1f} + komponen {sum(KOMP_LAMA.values()):.1f} = {lama:.1f} g (model v19 memakai 10)")
    baru = {}
    for t in (1.6, 1.2):
        baru[t] = papan(OUT.area, t, 1) + sum(KOMP_BARU.values())
        print(f"Massa PCB baru FR4 {t}: papan {papan(OUT.area, t, 1):.1f} + komponen {sum(KOMP_BARU.values()):.1f} = {baru[t]:.1f} g "
              f"(selisih {baru[t] - lama:+.1f})")
    import gen_konsep as G
    yc = OUT.centroid.y
    skid_g = massa_skid[REKOM]
    for judul, buang in (("model v19 penuh (masih memuat OLED + board interface 14 g, ball caster 8 g)", ()),
                         ("tanpa OLED + board interface (dibuang 13/12) dan tanpa ball caster (dipakai skid)",
                          ("board interface", "ball caster"))):
        it = [i for i in G.ITEMS if not i[3].startswith(buang)] if buang else list(G.ITEMS)
        dasar = [i for i in it if not i[3].startswith("PCB sensor")]
        sk = (C.volume(C.make_skid().triangles()) / 1000 * C.PETG, HY, 2, "skid lama")
        print(f"Robot, {judul}:")
        kas = [("PCB lama", it + ([sk] if buang else []), 10.0)]
        for t in baru:
            kas.append((f"PCB baru {t}", dasar + [(baru[t], yc, 10.0, "PCB baru"), (skid_g, HY, 5.0, "skid")], SKID[REKOM] + t))
        for nm, items, S in kas:
            for beban in ((), (G.BALLAST,)):
                r = G.mass(items + list(beban))
                th = miring(S)
                yk = r["ycm"] * math.cos(th) - (r["zcm"] - C.AX_Z) * math.sin(th)
                print(f"  {nm:13s}{' + 4 mur M8' if beban else '':11s} {r['M']:6.1f} g  beban skid {yk / HY * 100:5.1f} %  "
                      f"hidung terangkat di atas {G.G * yk / r['zcm']:4.1f} m/s2")

    try:
        gambar(samping,
               (max(y for _, y in LED), max(y for _, y in PT)), by1, os.path.join(HERE, "tampak-samping.png"))
        print("\ntampak-samping.png ditulis")
    except ImportError:
        print("\nmatplotlib tidak ada: gambar dilewati")
