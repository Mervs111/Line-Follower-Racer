"""Dudukan 12 LED putih 3 mm di depan PCB sensor QRE (rev D), 16/12/2026.

Koordinat robot (mm): x kanan, y maju, z dari lantai. PCB sensor: bawah z 4,8, atas z 6,4, muka QRE z 3,1.
Tiap LED menyorot titik lantai tepat di bawah satu sensor, dari depan tepi PCB, miring EL derajat dari lantai.
Data papan: pcb-sensor.json (tepi, pad, posisi sensor; dibaca dari hardware/sensor-garis/sensor-garis.kicad_pcb).

Jalankan: py mechanical/lampu-sensor/gen_lampu_sensor.py   (numpy, shapely, trimesh, manifold3d)
Keluaran: stl/x1_lampu_sensor.stl (posisi cetak, atap di alas) dan ukuran.json (dipakai gambar panduan).
"""
import json, math, os, sys
if os.environ.get("PYLIB"): sys.path.append(os.environ["PYLIB"])
import numpy as np, trimesh
import manifold3d as m3
from shapely.geometry import Polygon, Point, box as sbox
from shapely.affinity import rotate, translate
from shapely.ops import unary_union

H = os.path.dirname(os.path.abspath(__file__))
EL, DIST = 35.0, 11.0               # sudut sorot dari lantai; ujung LED ke titik lantai di bawah sensor
PCB_B, PCB_T, QRE_Z = 4.8, 6.4, 3.1
LED_L, LED_D, FL_D, FL_T = 5.3, 3.0, 3.8, 1.0      # LED 3 mm umum: panjang, badan, flens
HOLE, SLOT = 3.3, 4.3               # lubang badan LED; alur flens + kaki
W0, W1 = 1.3, 4.3                   # dinding lubang, diukur dari ujung LED ke belakang
ROOF0, ROOF1 = 11.8, 13.3           # atap
DEPAN, BLK = 16.8, -3.0             # tepi atap terhadap titik sensor, searah keluar
BAWAH = 4.8                         # titik terendah dudukan
CE, SE = math.cos(math.radians(EL)), math.sin(math.radians(EL))

d = json.load(open(os.path.join(H, "pcb-sensor.json")))
pcb = Polygon(d["tepi"]).buffer(0)
S = []
for r, x, y, _ in sorted(d["sensor"], key=lambda s: s[1]):
    q = pcb.exterior.interpolate(pcb.exterior.project(Point(x, y)))
    n = math.hypot(q.x - x, q.y - y)
    S.append((x, y, (q.x - x) / n, (q.y - y) / n, n))

M, CS = m3.Manifold, m3.CrossSection
def frame(i):
    x, y, nx, ny, _ = S[i]
    a = np.array([-nx * CE, -ny * CE, -SE]); t = np.array([-ny, nx, 0.0]); u = np.cross(a, t)
    if u[2] < 0: t, u = -t, -u
    tip = np.array([x, y, 0.0]) - a * DIST
    return tip, a, t, u
def place(m, o, ex, ey, ez):        # sumbu lokal -> dunia
    return m.transform(np.column_stack([ex, ey, ez, o]).astype(float))
def extr(poly, z0, z1):
    out = M()
    for g in getattr(poly, "geoms", [poly]):
        if g.is_empty: continue
        rings = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]
        out += CS.even_odd(rings).extrude(z1 - z0).translate((0, 0, z0))
    return out

# dinding berlubang
blok = []
for i in range(12):
    tip, a, t, u = frame(i)
    b = M.cube((9.0, 9.2, W1 - W0)).translate((-4.5, -3.3, W0))      # x = t, y = u, z = -a (ke belakang LED)
    blok.append(place(b, tip, t, u, -a) if np.linalg.det(np.column_stack([t, u, -a])) > 0 else place(b, tip, -t, u, -a))
wall = M()
for p, q in zip(blok, blok[1:]): wall += M.batch_hull([p, q])
wall = wall.trim_by_plane((0, 0, 1), BAWAH).trim_by_plane((0, 0, -1), -ROOF1)

# atap
def arc(off, ext=5.0):
    P = [(x + nx * off, y + ny * off) for x, y, nx, ny, _ in S]
    (x, y, nx, ny, _), (x2, y2, nx2, ny2, _) = S[0], S[-1]
    return [(P[0][0] - ny * ext, P[0][1] + nx * ext)] + P + [(P[-1][0] + ny2 * ext, P[-1][1] - nx2 * ext)]
atap = Polygon(arc(DEPAN) + arc(BLK)[::-1]).buffer(0).buffer(-1.5).buffer(1.5)
body = wall + extr(atap, ROOF0, ROOF1)

# kaki di antara resistor, dengan bibir di depan tepi PCB
atas = unary_union([sbox(*p[7:11]) for p in d["pad"] if p[5] == "F.Cu"])
hal = []                                                              # badan resistor = kotak antar dua padnya
for r in {p[0] for p in d["pad"] if p[0][0] in "RC"}:
    hal.append(unary_union([sbox(*p[7:11]) for p in d["pad"] if p[0] == r]).convex_hull)
hal = unary_union(hal + [atas]).buffer(0.6)
kaki, info = [], []
for i in (0, 2, 4, 6, 8, 10):
    a, b = S[i], S[i + 1]
    nx, ny = a[2] + b[2], a[3] + b[3]; n = math.hypot(nx, ny); nx, ny = nx / n, ny / n
    rot = math.degrees(math.atan2(ny, nx)) - 90
    best = None
    for w in (5.0, 4.5, 4.0, 3.5):
        for h in (6.0, 5.5, 5.0, 4.5, 4.0):
            for k in np.arange(-3, 3.01, 0.25):
                cx, cy = (a[0] + b[0]) / 2 - ny * k, (a[1] + b[1]) / 2 + nx * k
                e = pcb.exterior.interpolate(pcb.exterior.project(Point(cx + nx * 4, cy + ny * 4)))
                f = translate(rotate(sbox(-w / 2, -h, w / 2, 0), rot, origin=(0, 0)), e.x - nx * 0.1, e.y - ny * 0.1)
                if not f.intersects(hal) and pcb.buffer(0.3).contains(f) and (best is None or f.area > best[0]): best = (f.area, f, e, w, h)
    assert best, f"kaki {i} tidak muat"
    _, f, e, w, h = best
    bibir = translate(rotate(sbox(-w / 2, 0.2, w / 2, 1.4), rot, origin=(0, 0)), e.x, e.y).difference(pcb.buffer(0.2))
    badan = unary_union([f, bibir]).convex_hull
    body += extr(f, PCB_T, ROOF0 + 0.1) + extr(badan, PCB_T + 0.4, ROOF0 + 0.1) + extr(bibir, PCB_B + 0.4, ROOF0 + 0.1)
    kaki.append(f); info.append((i + 1, w, h))

# lubang LED + alur flens dan kaki (terbuka ke atas)
for i in range(12):
    tip, a, t, u = frame(i)
    ex = t if np.linalg.det(np.column_stack([t, u, -a])) > 0 else -t
    lub = place(M.cylinder(W1 - W0 + 2, HOLE / 2, HOLE / 2, 48).translate((0, 0, W0 - 1)), tip, ex, u, -a)
    al = place(M.cylinder(16, SLOT / 2, SLOT / 2, 48).translate((0, 0, W1)), tip, ex, u, -a)
    body = body - lub - M.batch_hull([al, al.translate((0, 0, 12))])
parts = body.decompose(); assert len(parts) == 1, [p.volume() for p in parts]

# cek tabrakan dengan PCB dan komponen atas
papan = extr(pcb, PCB_B, PCB_T)
komp = extr(hal.buffer(-0.6), PCB_T, PCB_T + 1.0)
leds = M()
for i in range(12):
    tip, a, t, u = frame(i); ex = t if np.linalg.det(np.column_stack([t, u, -a])) > 0 else -t
    leds += place(M.cylinder(LED_L, LED_D / 2, LED_D / 2, 32) + M.cylinder(FL_T, FL_D / 2, FL_D / 2, 32).translate((0, 0, LED_L - FL_T)), tip, ex, u, -a)
cek = {"papan": (body ^ papan).volume(), "komponen": (body ^ komp).volume(), "LED": (body ^ leds).volume(), "LED-papan": (leds ^ papan).volume()}
print("tabrakan (mm3):", {k: round(v, 4) for k, v in cek.items()}); assert max(cek.values()) < 0.01, cek

# jalur cahaya ujung LED -> lantai di bawah sensor tidak terhalang papan maupun dudukan
for i in range(12):
    tip, a, t, u = frame(i); ex = t if np.linalg.det(np.column_stack([t, u, -a])) > 0 else -t
    sinar = place(M.cylinder(DIST - 0.4, 0.4, 0.4, 16).translate((0, 0, -(DIST - 0.4))), tip, ex, u, -a)
    assert (sinar ^ (papan + body)).volume() < 1e-6, f"cahaya S{i+1} terhalang"

b = body.bounding_box(); V = body.volume()
depan = max(b[4], 0); blk = -75.6
hasil = {"EL": EL, "DIST": DIST, "x": [b[0], b[3]], "y": [b[1], b[4]], "z": [b[2], b[5]], "volume_cm3": V / 1000,
         "massa_PETG_g": V / 1000 * 1.27, "panjang_robot": depan - blk, "kaki": info,
         "tip": [frame(i)[0].round(2).tolist() for i in range(12)], "kaki_poligon": [list(f.exterior.coords) for f in kaki],
         "atap": list(atap.exterior.coords)}
json.dump(hasil, open(os.path.join(H, "ukuran.json"), "w"), indent=0)
print({k: hasil[k] for k in ("x", "y", "z", "volume_cm3", "massa_PETG_g", "panjang_robot", "kaki")})

def mesh(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=True)
cetak = mesh(body.rotate((180, 0, 0)))
cetak.apply_translation(-cetak.bounds[0])
assert cetak.is_watertight and cetak.volume > 0
cetak.export(os.path.join(H, "stl", "x1_lampu_sensor.stl"))
print("STL", cetak.extents.round(1), "tertutup", cetak.is_watertight)
if os.environ.get("LIHAT"):
    for n, m in (("body", body), ("papan", papan), ("komp", komp), ("led", leds)): mesh(m).export(os.path.join(os.environ["LIHAT"], n + ".ply"))
