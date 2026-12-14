"""Bagian cetak 3D LFM X1 (badan robot konsep v18/v19), siap slice untuk Bambu Lab A1 (22/11/2026; 03/12: holder
2x18650 + dinding belakang charger/BMS dari konsep v19).

Konsep v18 (mechanical/konsep-v18/) baru berupa kotak-kotak. Skrip ini membuat versi cetaknya dengan ukuran yang sama;
posisi lubang dan kaki THT dibaca langsung dari KiCad (PCB utama rev B, PCB sensor rev C, board interface rev B):
  sasis             skid plate 2 mm + bibir tepi, dudukan kedua motor N20 (rel + ganjal gearbox), 4 boss M3 PCB utama
                    (baut kepala benam dari bawah), 4 boss baut tutup klem (mur di kantong bawah), lubang PCB sensor,
                    kantong buntu dari atas untuk kaki THT PCB utama dan piringan encoder (bawah sasis rata,
                    permintaan user 22/11); 03/12: ekor untuk holder 2x18650 (bibir sudut, 2 lubang baut kepala
                    benam, 2 celah strap) + dinding belakang (BMS di muka dalam, ceruk charger USB-C di muka luar,
                    lubang kabel)
  tutup klem        menekan motor dari atas, 2 baut M3 x 16 per motor (kiri = cermin kanan)
  rangka interface  pelat 2,5 mm + 4 kaki di baut M3 PCB utama, memikul board interface (dari konsep v18; boss depan
                    dipapas supaya tidak di atas tepi ESP32 DevKit)
  velg              untuk ban silikon O36 x 19 (beli jadi 33, dipotong user 13/12): dudukan polos selebar ban, 5 jari-jari Y di muka
                    luar, lubang D O3,3 + 3 rusuk penjepit untuk as N20 (ditekan; 14/12). Ban TPU O34 x 18 (22/11) tidak dipakai lagi
  skid sensor       tumpuan depan di bawah lubang H1/H2 PCB sensor, mur M3 tertanam (dipakai selama ball caster belum
                    ada; ball caster di RAB belum punya ukuran)
  spacer sensor     cincin 4,6 mm di antara PCB sensor dan sasis (12/12: 3,6 -> 4,6, sasis naik 1 mm karena roda O36)
  uji               potongan dudukan motor kanan + blok 3 ukuran lubang D, dicetak dulu sebelum sasis penuh
Semua benda = tumpukan ekstrusi 2D (shapely; cara yang sama dengan gen_rakitan_x2.py), jadi STL tertutup rapat dan
semua bagian bisa dicetak tanpa support pada posisi cetaknya.

Keluaran (folder ini):
  stl/*.stl              posisi cetak (alas di z = 0), mm
  cetak-x1-model.json    mesh untuk index.html: rakitan (mesh konsep v19 + bagian cetak) dan susunan di alas cetak A1
Hasil cek (STL tertutup, tabrakan terhadap komponen konsep v19 dan KiCad, panjang baut, massa) dicetak di akhir.
Ukuran holder, strap, dinding, BMS, dan charger di bawah ini juga dibaca ../konsep-v19/gen_konsep.py (satu sumber):
jalankan gen_konsep.py v19 dulu, lalu skrip ini.

Koordinat robot (mm): x kanan, y maju, z naik dari lantai, (0, 0) = tengah poros roda; KiCad X = 200 + x,
Y = 180,55 - y (sama di semua proyek PCB X1).
Jalankan: py mechanical/cetak-x1/gen_cetak_x1.py   (butuh KiCad 10 untuk membaca PCB, numpy, shapely >= 2.1, trimesh)
"""
import base64, json, math, os, struct, subprocess, sys
import numpy as np
import shapely
import shapely.affinity as aff
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
KICAD_PY = r"C:\Program Files\KiCad\10.0\bin\python.exe"

# ------------------------------ ukuran (konsep v18 + KiCad) ------------------------------
# 12/12 (pilihan user): ban silikon beli jadi O36 x 30 (listing "Silicone Wheel Size 36 x 30mm"), dipakai selebar penuh,
# menggantikan velg cetak + ban TPU O34 x 18. Sisi dalam ban tetap (WX), jadi ban melebar ke luar: robot 115 -> 139 mm,
# jarak tengah ban 97 -> 109. Poros naik 1 mm (LIFT): sasis, motor, PCB utama, dan semua di atasnya ikut naik 1 mm,
# sedangkan PCB sensor + skid tetap di tinggi lama dari lantai (QRE tetap +-3,1 mm), spacer sensor 1 mm lebih panjang.
# Lebar ban diukur user 33 mm (listing menulis 30; velg 30 mm cetakan pertama kurang lebar) -> velg 33 (12/12). 13/12: ban
# dipotong user jadi 19 mm -> velg 19: robot 117 mm, jarak tengah ban 98.
R_W, W_T, WX = 18.0, 19.0, 39.5             # ban O36 x 19 (dipotong dari 33), sisi dalam ban
LIFT = R_W - 17.0                           # naiknya semua bagian di atas poros terhadap konsep v18 (roda O34)
WO, WI = WX + W_T, WX - 1.5                 # sisi luar ban, tepi coakan roda
SIDE_X = 57.5                               # setengah lebar sasis maksimum (= sisi luar ban O34 x 18 lama, tidak diubah)
AX_Z = R_W                                  # tinggi poros
CH_Z0, CH_Z1 = 10.0 + LIFT, 12.0 + LIFT     # pelat sasis
RIM_W, RIM_Z = 1.6, 14.5 + LIFT             # bibir tepi (pengaku), puncaknya 0,5 mm di bawah PCB utama
WELL = 20.5                                 # coakan roda: setengah panjang
NOSE_HW, NOSE_Y = 31.0, 93.0                # hidung sasis
K_SIDE = (57.5 - NOSE_HW) / 125.0           # kemiringan sisi = sisi PCB utama trapesium

MB_Z0 = 15.0 + LIFT                         # PCB utama rev B
MBT = MB_Z0 + 1.6
MB_HOLE = [(-38.5, 29.0), (38.5, 29.0), (-32.5, 56.0), (32.5, 56.0)]
SENS_H = [(-4.75, 85.55), (4.75, 85.55)]    # H1/H2 PCB sensor
SB_Z = 4.8                                  # sisi bawah PCB sensor (muka QRE1113GR +-3,1 mm dari lantai)
SZ_TOP = SB_Z + 1.6

SOCK, HDR = 8.5, 2.54                       # board interface rev B di atas socket J6 + header susun
IB = (-19.5, 19.5, 34.0, 79.0)
IB_Z0 = MBT + 2 * SOCK + HDR                # 36,14
IB_HOLE = [(-17.0, 62.0), (17.0, 62.0), (-17.0, 76.5), (17.0, 76.5)]
FR_Z1 = IB_Z0                               # rangka interface: pelat di bawah tepi board
FR_Z0 = FR_Z1 - 2.5
RAIL_X0, RAIL_X1 = IB[1] + 0.4, IB[1] + 3.8
LEG_R, BOSS_R = 3.25, 2.7
ESP_EDGE_Y = 46.15 + 14.15                  # tepi depan PCB ESP32 DevKit (lebar 28,3)

# motor N20 (model v16): gearbox x 28,5..37,5, kaleng 13,5..28,5, lebar 12, tinggi 10 (z 12..22), encoder di x 5..13
GB_X0, MOT_Z1 = 28.5, AX_Z + 5.0
SLOT_HW = 6.2                               # setengah lebar alur motor (motor 12 mm + 0,2 tiap sisi)
RAIL_X = (14.5, 37.5)
RAIL_FY, RAIL_RY, RAIL_Z = 8.4, 11.3, 18.0 + LIFT  # rel depan y 6,2..8,4; rel belakang y -11,3..-6,2 = penahan depan pack
LEDGE = (24.5, GB_X0 - 0.1, 4.8, 13.2 + LIFT)  # ganjal di sudut bawah alur: menahan gearbox masuk ke tengah
ENC_WIN = (3.5, 14.0, 7.2)                  # kantong pelat di bawah piringan encoder (r 6,2 > setengah tinggi motor)
ENC_R = 6.2                                 # jari-jari PCB encoder (model v16): dasarnya di z 10,8
ENC_FLOOR = 0.6                             # lantai kantong encoder (3 lapis 0,2): bawah sasis tetap rata
THT_TAIL, THT_FLOOR = 3.0, 1.0              # ekor kaki THT di bawah PCB utama; lantai kantong THT
CAP_BOLT = [(26.0, 12.6), (33.0, -12.0)]    # baut tutup klem (sisi kanan), mur di kantong bawah sasis
CAP_BOSS_R, CAP_BOSS_Z = 3.75, MOT_Z1 - 0.4  # boss 0,4 mm di bawah tutup: tutup melentur menekan motor
CAP_Z1 = MOT_Z1 + 3.0

# holder 2x18650 seri (konsep v19, 02/12; ukuran listing 76 x 42 x 20, belum diukur): rebah melintang di belakang
# motor, tepi depan lepas 3 mm dari lingkaran ban; 2 baut M3 kepala benam dari bawah sasis, mur di lantai holder di
# sela sel; sel ditahan strap velcro 16 mm lewat 2 celah sasis
HOLDER = (-38.0, 38.0, -62.0, -20.0)        # x0, x1, y0, y1
HOLD_H, HOLD_FLOOR, HOLD_CLR = 20.0, 1.5, 0.5   # tinggi, tebal lantai holder, kelonggaran tiap sisi ke bibir
HOLD_BOLT = [(-22.0, -41.0), (22.0, -41.0)]
LIP_Z = CH_Z1 + 4.0
STRAP_HW, STRAP_T = 8.75, 1.2               # strap velcro 16 mm
SLOTS = [(-64.4, -62.2), (-19.4, -17.2)]    # celah strap di belakang dan di depan holder
# dinding belakang (03/12, pilihan user): BMS 2S di muka dalam, charger USB-C 2S di ceruk muka luar.
# 11/12: charger asli 40 x 20 mm (diukur user) dipasang REBAH dengan lubang USB-C ke kanan (pilihan user), ujung USB-C
# rata dengan sisi kanan ekor. BMS diganti BMS 2S 8A papan strip (pilihan user); ukurannya belum diukur, dipakai
# 41 x 8 x 3 (listing 38-41 x 8 x 2,2-2,6). Dinding selebar ekor tanpa penyempitan, muka dalam rata: BMS strip sampai
# 70 x 12 x 3 mm muat di atas lubang kabel. Tebal charger 5,2 = perkiraan (belum diukur).
BMS = (41.0, 8.0, 3.0)                      # lebar x, tinggi z, tebal y termasuk komponen (perkiraan dari listing)
CHG = (40.0, 20.0, 5.2)                     # panjang x (USB-C di ujung kanan), lebar z, tebal y (tebal perkiraan)
TAPE = 0.5                                  # selotip busa 2 sisi di punggung BMS
BMS_Y0 = SLOTS[0][0] - 0.5                  # muka depan BMS (sisi komponen), di belakang strap
BMS_Z0 = CH_Z1 + 8.5                        # dasar BMS, di atas lubang kabel
WALL_T = 2.8
WALL_Y1 = BMS_Y0 - BMS[2] - TAPE            # muka dalam dinding
TAIL_Y = WALL_Y1 - WALL_T                   # muka luar dinding = ekor sasis (v19 -64, v18 cetak -47,5)
TAIL_HW = 40.8                              # setengah lebar ekor: holder 38 + kelonggaran 0,5 + bibir tepi 1,6 + 0,7
CHG_RECESS = 0.8                            # ceruk charger di muka luar dinding
CHG_Y1 = TAIL_Y + CHG_RECESS                # punggung PCB charger
CHG_Z0 = CH_Z1 + 0.5
CHG_X0 = TAIL_HW - CHG[0]                   # ujung kiri charger (pad BAT/GND); ujung USB-C rata dengan sisi kanan ekor
WALL_Z1 = CHG_Z0 + CHG[1] + 1.5             # puncak dinding: bibir 1,2 mm di atas ceruk charger
WIRE_HOLE = (CHG_X0 - 6.8, CHG_X0 - 2.3, CH_Z1 + 1.5, CH_Z1 + 5.5)   # lubang kabel charger -> BMS (x0, x1, z0, z1)
# kantong pemberat hidung (04/12, pilihan user: batas percepatan di firmware + kantong pemberat): 2 kantong terbuka di
# kiri-kanan hidung, di luar jalur kabel sensor (x -9,2..13,5) dan di depan tepi PCB utama (y 82). Dicetak kosong;
# kalau hidung masih terangkat, isi mur/ring baja (2 mur M8 bertumpuk per kantong = ±21 g total) + lem tembak.
# Lantainya = plat hidung yang diberi "telinga" sampai y 101 (dicetak di alas, tanpa overhang).
BAL_IN = (15.0, 29.5, 83.7, 99.8)           # bagian dalam kantong kanan (x0, x1, y0, y1); kiri = cermin
BAL_WALL, BAL_Z1 = 1.2, CH_Z1 + 13.5

M3, M3_TAP, M2_TAP, NUT_AF, NUT_H = 3.4, 2.5, 1.7, 5.7, 2.6
CSK = [(CH_Z0 + dz, r) for dz, r in ((0.0, 3.2), (0.4, 2.8), (0.8, 2.4), (1.2, 2.0), (1.5, M3 / 2))]   # kepala benam M3 (z, r)

PETG, PLA, TPU = 1.27, 1.24, 1.21           # g/cm3
BED = 256.0                                 # Bambu Lab A1


# ------------------------------ geometri 2D ------------------------------
def rrect(x0, x1, y0, y1, r=0.0):
    b = sbox(x0, y0, x1, y1)
    return b.buffer(-r, join_style="mitre").buffer(r, quad_segs=8) if r > 0 else b


def circ(x, y, r, n=48):
    return Polygon([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


def hexa(x, y, af):
    rc = af / math.sqrt(3)
    return Polygon([(x + rc * math.cos(math.pi / 3 * k), y + rc * math.sin(math.pi / 3 * k)) for k in range(6)])


def mirror_x(g):
    return aff.scale(g, -1, 1, origin=(0, 0))


def both(g):
    return unary_union([g, mirror_x(g)])


def ring(x, y, ro, ri, n=96):
    return circ(x, y, ro, n).difference(circ(x, y, ri, n))


def d_hole(x, y, d, flat, rib=None):
    """lubang D as N20: lingkaran O d, sisi rata sejauh flat dari pusat (as asli O3, tebal di sisi rata 2,5).
    rib = jari-jari ujung 3 rusuk penjepit (crush rib) di sisi bulat: satu di seberang sisi rata (mendorong as ke sisi
    rata, jadi tidak oglek), dua mendatar di kiri-kanan (menjepit tanpa menarik as dari sisi rata); rusuk tergerus waktu as ditekan, jadi tahan selisih ukuran printer"""
    r = d / 2
    h = circ(x, y, r, 48).intersection(sbox(x - r, y - r, x + r, y + flat))
    if rib is None:
        return h
    ribs = []
    for a in (-90.0, 0.0, 180.0):
        t = math.radians(a)
        c, s_ = math.cos(t), math.sin(t)
        loc = [(r + 0.2, -0.45), (rib, -0.15), (rib, 0.15), (r + 0.2, 0.45)]      # trapesium: alas 0,9, ujung 0,3
        ribs.append(Polygon([(x + u * c - v * s_, y + u * s_ + v * c) for u, v in loc]))
    return h.difference(unary_union(ribs))


def fillet_dense(right, mirror=True):
    """poligon bersudut tumpul: right = [(x, y, jari-jari)] sisi kanan, dicerminkan ke kiri (dari konsep v18)"""
    pts = list(right) + ([(-x, y, r) for x, y, r in reversed(right)] if mirror else [])
    n, out = len(pts), []
    for i in range(n):
        (ax, ay, _), (bx, by, r), (cx, cy, _) = pts[i - 1], pts[i], pts[(i + 1) % n]
        u = ((ax - bx) / math.dist((ax, ay), (bx, by)), (ay - by) / math.dist((ax, ay), (bx, by)))
        v = ((cx - bx) / math.dist((cx, cy), (bx, by)), (cy - by) / math.dist((cx, cy), (bx, by)))
        th = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))
        t = r / math.tan(th / 2)
        bis = (u[0] + v[0], u[1] + v[1])
        lb = math.hypot(*bis)
        c = (bx + bis[0] / lb * r / math.sin(th / 2), by + bis[1] / lb * r / math.sin(th / 2))
        p1, p2 = (bx + u[0] * t, by + u[1] * t), (bx + v[0] * t, by + v[1] * t)
        a1, a2 = math.atan2(p1[1] - c[1], p1[0] - c[0]), math.atan2(p2[1] - c[1], p2[0] - c[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        out += [(c[0] + r * math.cos(a1 + da * k / 8), c[1] + r * math.sin(a1 + da * k / 8)) for k in range(9)]
    return out


def polys(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for h in getattr(g, "geoms", []) for q in polys(h)]


def clean(g):
    """buang serpih dan titik kembar (perpotongan yang jatuh hampir tepat di sudut lingkaran -> ruas nol, STL bocor)"""
    if g.is_empty:
        return Polygon()
    g = shapely.remove_repeated_points(g.buffer(0), 1e-5)
    return unary_union([p for p in polys(g) if p.area > 1e-3])


# ------------------------------ benda tumpukan ekstrusi (sama dengan gen_rakitan_x2.py) ------------------------------
class Layered:
    """benda = daftar fitur (z0, z1, poligon, +1 tambah / -1 potong). Tiap selang antar-ketinggian dihitung satu poligon
    (tambah - potong, lalu dipotong clip kalau ada); dinding dari cincin poligon, tutup dari selisih selang bawah-atas."""

    def __init__(self, name, clip=None):
        self.name, self.feats, self.clip = name, [], clip

    def add(self, z0, z1, g):
        self.feats.append((z0, z1, g, 1))
        return self

    def cut(self, z0, z1, g):
        self.feats.append((z0, z1, g, -1))
        return self

    def slabs(self):
        lv = sorted({round(z, 4) for f in self.feats for z in f[:2]})
        out = []
        for a, b in zip(lv, lv[1:]):
            m = (a + b) / 2
            add = [g for z0, z1, g, s in self.feats if s > 0 and z0 <= m <= z1]
            cut = [g for z0, z1, g, s in self.feats if s < 0 and z0 <= m <= z1]
            p = unary_union(add) if add else Polygon()
            if cut:
                p = p.difference(unary_union(cut))
            if self.clip is not None:
                p = p.intersection(self.clip)
            out.append((a, b, clean(p)))
        return lv, out

    def triangles(self):
        lv, sl = self.slabs()
        walls, tri = [], []
        for a, b, p in sl:
            for poly in polys(p):
                poly = orient(poly, 1.0)
                for rg in (poly.exterior, *poly.interiors):
                    c = list(rg.coords)[:-1]
                    walls += [(c[i], c[(i + 1) % len(c)], a, b) for i in range(len(c))]
        empty = Polygon()
        for i, z in enumerate(lv):
            below = sl[i - 1][2] if i > 0 else empty
            above = sl[i][2] if i < len(sl) else empty
            tri += cap(below.difference(above), z, 1) + cap(above.difference(below), z, -1)
        # titik tiap ketinggian (sudut tutup + ujung dinding): dinding dipecah di titik yang jatuh di tepinya supaya
        # tidak ada sambungan-T (STL tertutup rapat)
        pts = {z: set() for z in lv}
        for t in tri:
            for x, y, z in t:
                pts[z].add((x, y))
        for (p, q, a, b) in walls:
            pts[a].update((p, q)), pts[b].update((p, q))
        arr = {z: np.array(sorted(s)) for z, s in pts.items()}
        for p, q, a, b in walls:
            tri += zipper(p, q, a, b, on_edge(arr[a], p, q), on_edge(arr[b], p, q))
        # titik potong yang dihitung dua kali (tutup dan dinding) beda di digit terakhir: satukan di grid 1 nm, lalu
        # buang segitiga yang jadi nol (ruas nol) supaya tiap rusuk tepat dipakai dua segitiga
        tri = np.round(np.array(tri, float), 6)
        ok = ~((tri[:, 0] == tri[:, 1]).all(1) | (tri[:, 1] == tri[:, 2]).all(1) | (tri[:, 0] == tri[:, 2]).all(1))
        return tri[ok]


def on_edge(P, p, q, tol=1e-6):
    """titik P yang jatuh di ruas p-q, urut dari p ke q, termasuk kedua ujung: [(t, (x, y))]. Koordinat titik asli
    dipakai apa adanya (bukan hasil interpolasi t) supaya sama persis dengan sudut tutup di ketinggian itu."""
    pa, qa = np.array(p), np.array(q)
    d = qa - pa
    L2 = d @ d
    t = (P - pa) @ d / L2
    off = np.abs((P[:, 0] - pa[0]) * d[1] - (P[:, 1] - pa[1]) * d[0]) / math.sqrt(L2)
    m = (off < tol) & (t > 1e-7) & (t < 1 - 1e-7)
    mid = sorted({(round(float(tt), 9), (float(x), float(y))) for tt, (x, y) in zip(t[m], P[m])})
    return [(0.0, tuple(p))] + mid + [(1.0, tuple(q))]


def zipper(p, q, a, b, tb, tt):
    """dinding p->q dari z a ke b, tepi bawah dipecah di titik tb, tepi atas di tt; normal keluar = kanan arah p->q"""
    out, i, j = [], 0, 0
    while i < len(tb) - 1 or j < len(tt) - 1:
        if j == len(tt) - 1 or (i < len(tb) - 1 and tb[i + 1][0] <= tt[j + 1][0]):
            out.append(((*tb[i][1], a), (*tb[i + 1][1], a), (*tt[j][1], b)))
            i += 1
        else:
            out.append(((*tb[i][1], a), (*tt[j + 1][1], b), (*tt[j][1], b)))
            j += 1
    return out


def cap(g, z, up):
    out = []
    for poly in polys(g):
        if poly.area < 1e-4:
            continue
        for t in shapely.constrained_delaunay_triangles(poly).geoms:
            c = list(t.exterior.coords)[:3]
            ar = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0])
            if abs(ar) < 1e-7:
                continue
            if (ar > 0) != (up > 0):
                c = [c[0], c[2], c[1]]
            out.append(tuple((x, y, z) for x, y in c))
    return out


def volume(tri):
    return float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6)


def write_stl(tri, path, name):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    with open(path, "wb") as f:
        f.write(name.encode()[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(tri)))
        f.write(rec.tobytes())


def flip_x(tri):
    """putar 180 derajat terhadap sumbu x (muka atas jadi alas), tetap rotasi murni jadi arah normal benar"""
    return tri * np.array([1.0, -1.0, -1.0])


def to_bed(tri):
    """geser ke alas: tengah kotak pembatas di (0, 0), dasar di z 0"""
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    return tri - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])


# ------------------------------ data KiCad ------------------------------
KICAD_DUMP = r'''
import json, sys, pcbnew
out = {}
for key, path in json.loads(sys.argv[1]).items():
    b = pcbnew.LoadBoard(path)
    R = lambda p: (round(pcbnew.ToMM(p.x) - 200.0, 4), round(180.55 - pcbnew.ToMM(p.y), 4))
    fps = []
    for fp in b.GetFootprints():
        bb = fp.GetBoundingBox(False)
        (x0, y1), (x1, y0) = R(bb.GetOrigin()), R(bb.GetEnd())
        pads = [dict(p=R(pd.GetPosition()), s=[pcbnew.ToMM(pd.GetBoundingBox().GetWidth()),
                                                 pcbnew.ToMM(pd.GetBoundingBox().GetHeight())],
                     d=pcbnew.ToMM(pd.GetDrillSize().x), pth=pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)
                for pd in fp.Pads()]
        fps.append(dict(ref=fp.GetReference(), side="B" if fp.IsFlipped() else "F", p=R(fp.GetPosition()),
                        bb=[x0, x1, y0, y1], pads=pads))
    out[key] = fps
print(json.dumps(out))
'''


def kicad_data():
    boards = {"utama": "hardware/pcb-utama/pcb-utama.kicad_pcb", "sensor": "hardware/sensor-garis/sensor-garis.kicad_pcb",
              "interface": "hardware/board-interface/board-interface.kicad_pcb"}
    arg = json.dumps({k: os.path.join(REPO, v) for k, v in boards.items()})
    r = subprocess.run([KICAD_PY, "-c", KICAD_DUMP, arg], capture_output=True, text=True, check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def holes(fps, prefix="H"):
    return sorted((round(f["p"][0], 2), round(f["p"][1], 2)) for f in fps if f["ref"].startswith(prefix)
                  and f["ref"][1:].isdigit())


# ------------------------------ bagian cetak ------------------------------
def plate_outline():
    def sx(y):
        return min(NOSE_HW + (NOSE_Y - y) * K_SIDE, SIDE_X)
    front = [(WI, WELL, 1.5), (sx(WELL), WELL, 1.5), (NOSE_HW, NOSE_Y, 5)]
    wing = [(SIDE_X, -32.0, 3), (sx(-WELL), -WELL, 1.5), (WI, -WELL, 1.5)]
    tail = [(TAIL_HW, TAIL_Y, 3), (TAIL_HW, -44.0, 3)]       # ekor lurus selebar holder sampai dinding belakang
    x0, x1, y0, y1 = BAL_IN
    w = BAL_WALL
    ears = both(rrect(x0 - w, x1 + w, 80.0, y1 + w, 2.0))   # lantai kantong pemberat
    return clean(unary_union([Polygon(fillet_dense(tail + wing + front)), ears]))


def ballast_inner():
    x0, x1, y0, y1 = BAL_IN
    return both(sbox(x0, y0, x1, y1))


def add_ballast(p):
    """dinding 2 kantong pemberat hidung (dipakai juga konsep v19)"""
    x0, x1, y0, y1 = BAL_IN
    w = BAL_WALL
    p.add(CH_Z1, BAL_Z1, both(rrect(x0 - w, x1 + w, y0 - w, y1 + w, 1.5)).difference(ballast_inner()))
    return p


def tht_windows(utama, outline):
    """kantong di bawah kaki THT PCB utama: ekor pin socket female +-3 mm, celah PCB-sasis hanya 3 mm.
    25/11 (permintaan user): satu kantong kosong, tidak mengikuti pola kaki = selubung cembung semua pad PTH (dan
    cerminnya, supaya simetris) + 1 mm, dibatasi sisi dalam bibir tepi; pulau boss baut PCB utama tetap setebal pelat"""
    pads = unary_union([circ(*pd["p"], max(pd["s"]) / 2 + 0.7, 24) for f in utama for pd in f["pads"] if pd["pth"]])
    keep = unary_union([circ(x, y, 4.0) for x, y in MB_HOLE])
    hull = both(pads).convex_hull.buffer(1.0, quad_segs=8).intersection(outline.buffer(-RIM_W))
    # pad yang dekat tepi boleh memakan bibir sedikit (sama seperti kantong per kaki sebelumnya)
    win = unary_union([hull, pads.intersection(outline.buffer(-1.2))]).difference(keep)
    return clean(win)


def add_wall(p, out):
    """dinding belakang (dipakai juga konsep v19): selebar ekor sampai WALL_Z1; ceruk charger rebah di muka luar,
    terbuka ke sisi kanan (lubang USB-C), dan lubang kabel charger -> BMS di kiri ceruk"""
    band = out.intersection(sbox(-WO, TAIL_Y - 1.0, WO, WALL_Y1))
    p.add(CH_Z1, WALL_Z1, band)
    p.cut(CHG_Z0 - 0.3, CHG_Z0 + CHG[1] + 0.3, sbox(CHG_X0 - 0.4, TAIL_Y - 1.0, WO, CHG_Y1))
    wx0, wx1, wz0, wz1 = WIRE_HOLE
    p.cut(wz0, wz1, sbox(wx0, TAIL_Y - 1.0, wx1, WALL_Y1 + 1.0))
    return p


def make_sasis(utama, clip=None):
    p = Layered("Sasis", clip)
    out = plate_outline()
    win = tht_windows(utama, out)
    motor_zone = both(sbox(3.0, -6.5, 39.0, 6.5))
    p.add(CH_Z0, CH_Z1, out)
    hx0, hx1, hy0, hy1 = HOLDER
    c = HOLD_CLR
    hold_zone = sbox(hx0 - c, hy0 - c, hx1 + c, hy1 + c)     # rim di sudut coakan roda (38; -20,5) kena sudut holder
    p.add(CH_Z1, RIM_Z, out.difference(out.buffer(-RIM_W)).difference(motor_zone).difference(hold_zone)
          .difference(ballast_inner()))
    add_ballast(p)
    # dudukan motor: rel kiri-kanan alur, ganjal gearbox, boss baut tutup klem
    x0, x1 = RAIL_X
    p.add(CH_Z1, RAIL_Z, both(unary_union([sbox(x0, SLOT_HW, x1, RAIL_FY), sbox(x0, -RAIL_RY, x1, -SLOT_HW)])))
    lx0, lx1, ly, lz = LEDGE
    p.add(CH_Z1, lz, both(unary_union([sbox(lx0, ly, lx1, SLOT_HW), sbox(lx0, -SLOT_HW, lx1, -ly)])))
    p.add(CH_Z1, CAP_BOSS_Z, both(unary_union([circ(x, y, CAP_BOSS_R) for x, y in CAP_BOLT])))
    # boss PCB utama
    p.add(CH_Z1, MB_Z0, unary_union([circ(x, y, 3.5) for x, y in MB_HOLE]))
    # bibir holder di sudut depan/belakang + sisi di belakang coakan roda (sisi lain = bibir tepi): holder duduk di
    # tempatnya saat lantainya dibor lewat lubang sasis
    lips = both(unary_union([sbox(31.0, hy1 + c, hx1 + c, hy1 + c + 1.6), sbox(31.0, hy0 - c - 1.6, hx1 + c, hy0 - c),
                             sbox(hx1 + c, -30.0, hx1 + c + 1.6, -WELL - 0.1)]))
    p.add(CH_Z1, LIP_Z, lips)
    add_wall(p, out)
    # potongan: kantong THT dan encoder buntu dari atas, bawah sasis rata (hanya lubang baut, kantong mur, celah strap)
    p.cut(CH_Z0 + THT_FLOOR, RIM_Z, win)
    p.cut(CH_Z0 + ENC_FLOOR, CH_Z1, both(sbox(ENC_WIN[0], -ENC_WIN[2], ENC_WIN[1], ENC_WIN[2])))
    for y0, y1 in SLOTS:
        p.cut(CH_Z0, CH_Z1, sbox(-STRAP_HW, y0, STRAP_HW, y1))
    for x, y in HOLD_BOLT:                                          # baut holder, kepala benam dari bawah
        p.cut(CH_Z0, CH_Z1, circ(x, y, M3 / 2, 32))
        for (za, r), (zb, _) in zip(CSK, CSK[1:]):
            p.cut(za, zb, circ(x, y, r, 32))
    for x, y in CAP_BOLT:
        for s in (1, -1):
            p.cut(CH_Z0, CAP_BOSS_Z, circ(s * x, y, M3 / 2, 32))
            p.cut(CH_Z0, CH_Z0 + NUT_H, hexa(s * x, y, NUT_AF))
    for x, y in MB_HOLE:
        p.cut(CH_Z0, MB_Z0, circ(x, y, M3 / 2, 32))
        for (za, r), (zb, _) in zip(CSK, CSK[1:]):
            p.cut(za, zb, circ(x, y, r, 32))
    for x, y in SENS_H:
        p.cut(CH_Z0, CH_Z1, circ(x, y, M3 / 2, 32))
    return p


def cap_plan(s):
    body = sbox(15.5, -SLOT_HW, 36.5, SLOT_HW)
    g = unary_union([body.union(circ(x, y, CAP_BOSS_R)).convex_hull for x, y in CAP_BOLT])
    g = g.buffer(-1.0).buffer(1.0).difference(unary_union([circ(x, y, M3 / 2, 32) for x, y in CAP_BOLT]))
    return g if s > 0 else mirror_x(g)


def make_cap(s):
    return Layered("Tutup klem motor " + ("kanan" if s > 0 else "kiri")).add(MOT_Z1, CAP_Z1, cap_plan(s))


def make_frame():
    """rangka interface konsep v18: pelat di bawah tepi board interface + 4 kaki di lubang M3 PCB utama"""
    p = Layered("Rangka interface")
    plate = [sbox(-RAIL_X1, IB[2] - 2.0, RAIL_X1, IB[2] + 2.5)]                       # balok belakang (baris tombol)
    for s in (-1, 1):
        def sb(xa, xb, ya, yb):
            return sbox(min(s * xa, s * xb), ya, max(s * xa, s * xb), yb)
        plate.append(sb(RAIL_X0, RAIL_X1, IB[2] - 2.0, IB[3]))                       # rel samping di luar tepi board
        for hx, hy in IB_HOLE[1::2]:
            plate.append(sb(hx - BOSS_R, RAIL_X0, hy - BOSS_R, min(hy + BOSS_R, IB[3])))   # tab di bawah lubang M2
            boss = circ(s * hx, hy, BOSS_R, 24)
            if hy < 70:                                                              # papas di atas tepi ESP32 DevKit
                boss = boss.intersection(sbox(-50, ESP_EDGE_Y + 0.1, 50, 100))
            p.add(FR_Z0 - (2.4 if hy < 70 else 5.6), FR_Z0, boss)
        plate.append(sb(RAIL_X1, 32.5, 53.0, 59.0))                                  # lengan ke kaki depan
        plate.append(Polygon([(s * RAIL_X1, 32.0), (s * 37.0, 25.9), (s * 41.6, 30.6), (s * RAIL_X1, 37.0)]))
    p.add(FR_Z0, FR_Z1, unary_union(plate))
    p.add(MBT, FR_Z1, unary_union([circ(x, y, LEG_R, 32) for x, y in MB_HOLE]))
    p.cut(MBT, FR_Z1, unary_union([circ(x, y, M3 / 2, 32) for x, y in MB_HOLE]))
    p.cut(FR_Z0 - 6, FR_Z1, unary_union([circ(x, y, M2_TAP / 2, 16) for x, y in IB_HOLE]))
    return p


# velg, dibangun langsung di posisi cetak: sumbu = z, muka luar di alas (z 0), muka dalam (sisi motor) di z W_T.
# 12/12: untuk ban silikon O36 x 33 (beli jadi; listing menulis 30, diukur 33); 13/12 ban dipotong jadi 19 (W_T). Ban silikon dipasang dengan diregangkan di dudukan polos selebar ban
# (tanpa flens, seperti velg aluminium bawaan penjualnya), tepi dudukan diserong 0,6 mm supaya ban mudah masuk.
# Diameter dalam ban 25 mm (info user 12/12; listing hanya menulis 36 x 30, perkiraan dari foto sebelumnya 24).
T_OD, T_ID, T_W = 2 * R_W, 25.0, W_T             # ban silikon: diameter luar, diameter dalam, lebar
T_RHO = 1.15                                     # massa jenis karet silikon (perkiraan, g/cm3)
V_FIT = 0.6                                      # ban diregangkan 0,6 mm di diameter (+-2,5 %)
V_RS = (T_ID + V_FIT) / 2                        # dudukan ban
V_RI, V_RH = V_RS - 1.6, 4.6                     # sisi dalam rim (dinding 1,6), hub
V_CH = 0.4                                       # serongan tepi dudukan (2 tingkat 0,2; 12/12 0,6 -> 0,4 supaya dudukan
                                                 # penuh Ø25,6 hampir selebar ban)
# lubang D: diameter, jarak sisi rata dari pusat, dalam (as 10 mm ditekan sampai mentok -> celah velg-gearbox 2 mm).
# As N20 O3, tebal di sisi rata 2,5 -> kelonggaran nominal 0,2 di jari-jari dan di sisi rata. 24/11: O3,1 / 1,05
# (kelonggaran 0,05) terlalu sesak di cetakan pertama; lubang kecil FDM jadi ±0,1-0,2 lebih kecil dari STL.
# 13/12: O3,4 / 1,2 (velg ban silikon) longgar sekali -> O3,25 / 1,1 (di antara keduanya, sisi rata 0,1 dari as)
# 14/12: O3,25 / 1,1 masih longgar (as berputar di lubang dan velg lepas) -> lubang O3,3 / sisi rata 1,0 (tepat as)
# + 3 rusuk penjepit ujung r 1,40 (jepitan 0,1 di jari-jari as 1,5). Ukuran lubang dari printer tidak lagi menentukan:
# yang menjepit rusuk, yang mengunci putaran sisi rata.
V_BORE = (3.3, 1.0, 8.0, 1.40)                   # diameter, sisi rata, dalam, jari-jari ujung rusuk
BORE_TEST = [(3.3, 1.0, 1.45), (3.3, 1.0, 1.40), (3.3, 1.0, 1.35)]   # blok uji: 1 / 2 / 3 takik = jepit 0,05 / 0,10 / 0,15


def bore_cut(p, x, y, d, flat, z1, depth, rib=None):
    """lubang D dari muka atas z1 ke bawah sedalam depth, mulutnya diserong 2 tingkat supaya as mudah masuk (rusuk mulai
    di bawah serongan)"""
    p.cut(z1 - depth, z1, d_hole(x, y, d, flat, rib))
    p.cut(z1 - 0.8, z1, d_hole(x, y, d + 0.4, flat + 0.2))
    p.cut(z1 - 0.4, z1, d_hole(x, y, d + 0.8, flat + 0.4))


def polar(r, a):
    return (r * math.cos(a), r * math.sin(a))


def strip(p0, p1, w0, w1):
    """pita lurus p0 -> p1, lebar w0 di p0 menyempit/melebar ke w1 di p1"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return Polygon([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                    (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)])


# jari-jari Y: titik cabang (proporsi sama dengan velg O34: r 6 di antara hub 4,6 dan rim 12,4), sudut tiap lengan
Y_SPLIT, Y_SPREAD = V_RH + 0.18 * (V_RI - V_RH), math.radians(15.0)
Y_KNEE = V_RI - 0.8                              # lengan menebal masuk dinding rim mulai di sini


def yspokes():
    """5 jari-jari Y (permintaan user 22/11, foto velg forged): batang dari hub bercabang dua ke rim, ujungnya melebar
    masuk hub dan dinding rim; sudut cekung dibulatkan 0,45 mm (lingkaran rim/hub tidak ikut di-buffer supaya titiknya
    sama dengan selang di atasnya)"""
    g = []
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi / 5 * k
        g.append(strip(polar(V_RH - 0.2, a), polar(Y_SPLIT + 0.4, a), 3.0, 2.0))
        for s in (-1, 1):
            b = a + s * Y_SPREAD
            g.append(strip(polar(Y_SPLIT, a), polar(Y_KNEE, b), 1.6, 1.25))
            g.append(strip(polar(Y_KNEE, b), polar(V_RI + 1.2, b), 1.25, 2.0))
    return unary_union(g).buffer(0.45, quad_segs=6).buffer(-0.45, quad_segs=6)


def make_velg():
    """posisi cetak: muka luar (jari-jari) di alas z 0, muka dalam (sisi motor) di z W_T; jendela antar jari-jari tembus.
    Dudukan ban polos dari muka ke muka (selebar ban), tepinya diserong V_CH"""
    p = Layered("Velg")
    spokes, hub = yspokes(), circ(0, 0, 4.9, 48)
    windows = circ(0, 0, V_RI, 128).difference(spokes).difference(hub)
    sc = V_RI / 12.4                                                                   # skala terhadap velg O34
    h = V_CH / 2
    p.add(0.0, h, circ(0, 0, V_RS - V_CH, 128).difference(windows))                   # muka luar + serongan
    p.add(h, V_CH, circ(0, 0, V_RS - h, 128).difference(windows))
    p.add(V_CH, 3.0, circ(0, 0, V_RS, 128).difference(windows))
    p.add(3.0, 4.5, unary_union([spokes.intersection(circ(0, 0, 10.0 * sc, 64)), hub]))   # punggung jari-jari
    p.add(4.5, 6.5, unary_union([spokes.intersection(circ(0, 0, 7.6 * sc, 64)), hub]))    # menebal ke hub
    p.add(V_CH, W_T - V_CH, ring(0, 0, V_RS, V_RI, 128))                               # dudukan ban
    p.add(W_T - V_CH, W_T - h, ring(0, 0, V_RS - h, V_RI, 128))                        # serongan muka dalam
    p.add(W_T - h, W_T, ring(0, 0, V_RS - V_CH, V_RI, 128))
    p.add(0.0, W_T, circ(0, 0, V_RH, 48))
    lugs = unary_union([circ(*polar(3.5, math.pi / 2 + 2 * math.pi / 5 * (k + 0.5)), 0.55, 20) for k in range(5)])
    p.cut(0.0, 0.8, lugs)                                                              # 5 lubang baut hias
    p.cut(0.0, 0.4, circ(0, 0, 2.2, 40))                                               # cekungan tutup tengah
    d, flat, depth, rib = V_BORE
    bore_cut(p, 0, 0, d, flat, W_T, depth, rib)
    return p


def make_ban():
    """ban silikon beli jadi (hanya untuk gambar dan massa, tidak dicetak): posisi sama dengan velg, sudut dibulatkan
    0,8 mm, terpasang meregang di dudukan (Ø dalam = dudukan)"""
    p = Layered("Ban silikon")
    r = R_W
    steps = [(0.0, 0.3, r - 0.8), (0.3, 0.8, r - 0.3), (0.8, T_W - 0.8, r), (T_W - 0.8, T_W - 0.3, r - 0.3),
             (T_W - 0.3, T_W, r - 0.8)]
    for z0, z1, ro in steps:
        p.add(z0, z1, ring(0, 0, ro, V_RS, 160))
    return p


SKID_C, SKID_HX, SKID_HY, SKID_R = (0.0, 85.55), 8.5, 4.5, 20.0


def make_skid():
    """batang 17 x 9 di bawah H1/H2 PCB sensor (koordinat robot, z 0..4,8), dasar = tudung bola R 20 (titik sentuh di
    tengah), mur M3 di kantong dari atas, lubang buntu sampai z 1,2"""
    cx, cy = SKID_C
    plan = rrect(cx - SKID_HX, cx + SKID_HX, cy - SKID_HY, cy + SKID_HY, SKID_HY - 0.01)
    rmax = max(math.dist(SKID_C, q) for q in plan.exterior.coords)
    zmax = SKID_R - math.sqrt(SKID_R ** 2 - rmax ** 2)
    p = Layered("Skid sensor")
    zs = np.round(np.arange(0.0, zmax, 0.1), 4).tolist() + [round(zmax, 4)]
    for za, zb in zip(zs, zs[1:]):
        zm = (za + zb) / 2
        p.add(za, zb, plan.intersection(circ(cx, cy, math.sqrt(SKID_R ** 2 - (SKID_R - zm) ** 2), 96)))
    p.add(zmax, SB_Z, plan)
    for x, y in SENS_H:
        p.cut(SB_Z - NUT_H, SB_Z, hexa(x, y, NUT_AF))
        p.cut(1.2, SB_Z, circ(x, y, M3 / 2, 32))
    return p


def make_spacer(x, y):
    return Layered("Spacer sensor").add(SZ_TOP, CH_Z0, ring(x, y, 3.2, M3 / 2, 32))


def make_bore_test():
    """blok uji lubang D (BORE_TEST): kiri ke kanan rusuk jepit 0,05 / 0,10 / 0,15, ditandai 1 / 2 / 3 takik di sisi
    depan; velg memakai lubang 2"""
    p = Layered("Uji lubang as").add(0.0, 10.0, rrect(-15.0, 15.0, -5.0, 5.0, 1.0))
    for k, (d, flat, rib) in enumerate(BORE_TEST):
        x = -9.0 + 9.0 * k
        bore_cut(p, x, 0.0, d, flat, 10.0, V_BORE[2], rib)
        for j in range(k + 1):
            xt = x - 1.2 * k + 2.4 * j
            p.cut(9.0, 10.0, sbox(xt - 0.4, -5.1, xt + 0.4, -4.3))
    return p


# ------------------------------ cek ------------------------------
def clash(part, slabs, obst, ignore=()):
    hits = []
    for name, x0, x1, y0, y1, z0, z1 in obst:
        if any(name.startswith(s) for s in ignore):
            continue
        r = sbox(x0, y0, x1, y1)
        for a, b, p in slabs:
            if min(b, z1) - max(a, z0) > 0.05 and p.intersection(r).area > 0.05:
                hits.append(f"{part} <-> {name} (z {max(a, z0):.1f}..{min(b, z1):.1f})")
                break
    return hits


def gap(slabs, x0, x1, y0, y1, z0, z1):
    """jarak mendatar terkecil antara benda cetak dan kotak, pada selang z yang tumpang"""
    r, best = sbox(x0, y0, x1, y1), 1e9
    for a, b, p in slabs:
        if min(b, z1) - max(a, z0) > 0.05 and not p.is_empty:
            best = min(best, p.distance(r))
    return best


def watertight(tri):
    import trimesh
    m = trimesh.Trimesh(vertices=tri.reshape(-1, 3), faces=np.arange(len(tri) * 3).reshape(-1, 3), process=True)
    return bool(m.is_watertight and m.is_winding_consistent and m.volume > 0)


# ------------------------------ viewer ------------------------------
# mesh konsep v19 yang diganti bagian cetak (awalan nama); "Mur M3" = mur sensor saja (nama persis)
V19_DROP = ("Skid plate 3D print", "Klem motor", "Boss M3 skid plate", "Rangka interface", "Ban merah",
            "Velg", "Ban silikon", "Ball caster", "Spacer nilon", "Baut M3 x 10 sensor")
V19_DROP_EXACT = ("Mur M3",)
# rev C: U13/C1/J1 PCB sensor mundur 2,5 mm (nama persis/awalan; "... utama" = konektor PCB utama, tidak ikut)
REV_C_SHIFT = ("Header JST XH J1", "Steker JST XH J1", "IC mux", "C 100 nF mux")


def wheel_pose(t):
    """velg/ban dari posisi cetak (sumbu z, muka luar di z 0) ke roda kanan dan kiri rakitan (muka luar di x +-WO)"""
    R = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)
    right = t @ R.T + np.array([WO, 0.0, AX_Z])
    return right, right * np.array([-1.0, -1.0, 1.0])


def b64(a, dt):
    return base64.b64encode(np.ascontiguousarray(a, dtype=dt).tobytes()).decode()


def mesh_obj(name, mat, group, tri=None, dbl=False, p=None, i=None):
    """mesh viewer: titik float32 + indeks uint32 (base64); segitiga benda cetak disatukan titiknya dulu"""
    if tri is not None:
        p, i = np.unique(np.round(tri.reshape(-1, 3), 3), axis=0, return_inverse=True)
    o = {"n": name, "m": mat, "g": group, "p": b64(p, "<f4"), "i": b64(np.asarray(i).ravel(), "<u4")}
    if dbl:
        o["d"] = 1
    return o


def bolt_tri(x, y, z_head, up, L, head="socket"):
    """baut M3: muka bawah kepala di z_head, batang ke arah up (+1 atas / -1 bawah) sepanjang L"""
    hh, hr = {"socket": (3.0, 2.75), "csk": (1.7, 3.0)}[head]
    shank = Layered("").add(*sorted((z_head, z_head + up * L)), circ(x, y, 1.5, 16)).triangles()
    hd = Layered("").add(*sorted((z_head, z_head - up * hh)), circ(x, y, hr, 24)).triangles()
    return np.concatenate([shank, hd])


def nut_tri(x, y, z0, z1):
    return Layered("").add(z0, z1, hexa(x, y, 5.5).difference(circ(x, y, 1.5, 16))).triangles()


def shelf(items, gap=6.0, width=BED):
    """susun kotak pembatas (w, h) di alas: baris dari bawah, kiri ke kanan; hasil = posisi tengah tiap kotak"""
    pos, x, y, row = [], gap, gap, 0.0
    for w, h in items:
        if x + w + gap > width:
            x, y, row = gap, y + row + gap, 0.0
        pos.append((x + w / 2 - width / 2, y + h / 2 - width / 2))
        x, row = x + w + gap, max(row, h)
    assert y + row + gap <= width, "tidak muat di alas"
    return pos


# ------------------------------ utama ------------------------------
if __name__ == "__main__":
    kd = kicad_data()
    # sanity: lubang di KiCad harus sama dengan konstanta skrip
    assert holes(kd["utama"]) == sorted(MB_HOLE), holes(kd["utama"])
    assert holes(kd["sensor"]) == sorted(SENS_H), holes(kd["sensor"])
    assert sorted(h for h in holes(kd["interface"]) if abs(h[0]) == 17.0) == sorted(IB_HOLE), holes(kd["interface"])

    parts = {}                                   # nama file -> (Layered, jumlah cetak, bahan, transform ke alas)
    sasis = make_sasis(kd["utama"])
    parts["x1_sasis"] = (sasis, 1, "PETG/PLA", "up")
    parts["x1_tutup_klem_kanan"] = (make_cap(1), 1, "PETG/PLA", "up")
    parts["x1_tutup_klem_kiri"] = (make_cap(-1), 1, "PETG/PLA", "up")
    parts["x1_rangka_interface"] = (make_frame(), 1, "PETG/PLA", "flip")
    parts["x1_velg"] = (make_velg(), 2, "PETG/PLA", "up")
    parts["x1_skid_sensor"] = (make_skid(), 1, "PETG/PLA", "flip")
    parts["x1_spacer_sensor"] = (make_spacer(*SENS_H[1]), 2, "PETG/PLA", "up")
    parts["x1_uji_dudukan_motor"] = (make_sasis(kd["utama"], clip=sbox(11.0, -17.0, 40.0, 18.0)), 1, "PETG/PLA", "up")
    parts["x1_uji_lubang_as"] = (make_bore_test(), 1, "PETG/PLA", "up")

    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    tri_robot, tri_bed, slabs, info = {}, {}, {}, {}
    for name, (obj, n, bahan, how) in parts.items():
        t = obj.triangles()
        tri_robot[name] = t
        slabs[name] = obj.slabs()[1]
        tb = to_bed(flip_x(t) if how == "flip" else t)
        tri_bed[name] = tb
        write_stl(tb, os.path.join(HERE, "stl", name + ".stl"), obj.name)
        lo, hi = tb.reshape(-1, 3).min(0), tb.reshape(-1, 3).max(0)
        rho = TPU if "TPU" in bahan else PETG
        info[name] = dict(nama=obj.name, n=n, bahan=bahan, ukuran=[round(float(v), 1) for v in hi - lo],
                          vol=round(volume(t) / 1000, 2), massa=round(volume(t) / 1000 * rho, 1),
                          tertutup=watertight(tb), segitiga=len(tb))

    print("Bagian cetak (posisi cetak, massa = padat 100 %, PETG):")
    for name, d in info.items():
        u = d["ukuran"]
        print(f"  {name:24s} x{d['n']}  {u[0]:6.1f} x {u[1]:6.1f} x {u[2]:5.1f} mm  {d['vol']:6.2f} cm3  {d['massa']:5.1f} g"
              f"  {'tertutup' if d['tertutup'] else 'TIDAK TERTUTUP'}  {d['bahan']}")
        assert d["tertutup"], name
        assert max(d["ukuran"][:2]) <= BED - 10, name

    ban = make_ban()
    ban_g = volume(ban.triangles()) / 1000 * T_RHO
    print(f"Ban silikon (beli jadi, tidak dicetak): O{T_OD:.0f} x {T_W:.0f}, O dalam {T_ID:.1f}, dudukan velg "
          f"O{2 * V_RS:.1f}; massa +-{ban_g:.1f} g per ban (silikon {T_RHO} g/cm3, perkiraan)")

    # ---- cek tabrakan terhadap mesh konsep v19 (kotak pembatas) + komponen KiCad ----
    V19 = json.load(open(os.path.join(REPO, "mechanical", "konsep-v19", "konsep-v19-model.json"), encoding="utf-8"))
    keep, obst = [], []
    for o in V19["meshes"]:
        if o["n"].startswith(V19_DROP) or o["n"] in V19_DROP_EXACT:
            continue
        p = np.array(o["p"], float).reshape(-1, 3)
        if o["n"].startswith(REV_C_SHIFT) and not o["n"].endswith(" utama"):
            p[:, 1] -= 2.5
            o = dict(o, p=np.round(p, 2).ravel().tolist())
        keep.append(o)
        lo, hi = p.min(0), p.max(0)
        obst.append((o["n"], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    for f in kd["sensor"]:                                     # komponen sisi bawah PCB sensor (skid, sasis)
        if f["side"] == "B":
            x0, x1, y0, y1 = f["bb"]
            obst.append((f"sensor {f['ref']}", x0, x1, y0, y1, SB_Z - 1.8, SB_Z))
        if f["ref"] == "J1":                                   # header JST tegak di sisi atas, steker 10 mm
            x0, x1, y0, y1 = f["bb"]
            obst.append(("sensor J1 + steker", x0, x1, y0, y1, SZ_TOP, SZ_TOP + 11.0))
    # ekor kaki THT di bawah PCB utama: 3 mm (ekor socket female), harus jatuh di jendela sasis
    for f in kd["utama"]:
        for pd in f["pads"]:
            if pd["pth"]:
                x, y = pd["p"]
                obst.append((f"kaki THT {f['ref']}", x - 0.6, x + 0.6, y - 0.6, y + 0.6, MB_Z0 - THT_TAIL - 0.2, MB_Z0))
    # ban + velg baru (posisi rakitan) juga penghalang untuk sasis
    wheel_box = [("ban kanan", WX, WO, -R_W, R_W, 0.0, 2 * R_W), ("ban kiri", -WO, -WX, -R_W, R_W, 0.0, 2 * R_W)]
    probs = []
    motor_ok = ("Gearbox N20", "Motor N20", "Tutup motor", "Encoder PCB", "Magnet encoder", "Konektor encoder", "As roda")
    probs += clash("sasis", slabs["x1_sasis"], obst,
                   ignore=("Baut M3 x 30", "Baut M3 x 6 holder", "Kabel", "Strap velcro") + motor_ok)
    probs += clash("tutup klem", slabs["x1_tutup_klem_kanan"] + slabs["x1_tutup_klem_kiri"], obst,
                   ignore=("Kabel",) + motor_ok)
    probs += clash("rangka interface", slabs["x1_rangka_interface"], obst, ignore=("Baut M3 x 30", "Mur M3 rangka", "Kabel",
                                                                              "Baut M2 x 6"))
    probs += clash("skid", slabs["x1_skid_sensor"], obst, ignore=("Kabel",))
    # sasis terhadap ban (lantai sampai z 14,5 di coakan): jarak mendatar ke silinder ban
    for nm, x0, x1, y0, y1, z0, z1 in wheel_box:
        for a, b, p in slabs["x1_sasis"]:
            for poly in polys(p):
                for x, y in poly.exterior.coords:
                    if x0 - 1.0 < x < x1 + 1.0:
                        zc = AX_Z - math.sqrt(max(R_W ** 2 - y * y, 0.0)) if abs(y) < R_W else 99
                        if zc < b and abs(y) < R_W + 1.0:
                            probs.append(f"sasis <-> {nm} di ({x:.1f}; {y:.1f})")
                            break
    # motor di alur: alur 12,4, ganjal tidak menyentuh kaleng (r 6, rata di z 12/22), atap tutup = puncak motor
    lx0, lx1, ly, lz = LEDGE
    assert math.hypot(ly, AX_Z - lz) > 6.0 + 0.05, "ganjal menabrak kaleng motor"
    def bbox(prefix):
        bs = [o for o in obst if o[0].startswith(prefix)]
        return (prefix, min(b[1] for b in bs), max(b[2] for b in bs), min(b[3] for b in bs), max(b[4] for b in bs),
                min(b[5] for b in bs), max(b[6] for b in bs))
    hold_box, bms_box = bbox("Holder 2x18650"), bbox("BMS 2S")
    gaps = {
        "kaki THT terdekat ke dinding kantong": min(gap(slabs["x1_sasis"], *o[1:]) for o in obst if o[0].startswith("kaki THT")),
        "ekor kaki THT ke lantai kantong (tegak)": (MB_Z0 - THT_TAIL) - (CH_Z0 + THT_FLOOR),
        "PCB encoder ke lantai kantong (tegak)": (AX_Z - ENC_R) - (CH_Z0 + ENC_FLOOR),
        "steker J1 sensor ke hidung sasis": gap(slabs["x1_sasis"], *[o for o in obst if o[0] == "sensor J1 + steker"][0][1:]),
        "holder ke bibir": gap(slabs["x1_sasis"], *hold_box[1:]),
        "tepi depan holder ke lingkaran ban": abs(HOLDER[3]) - R_W,
        "BMS ke dinding": gap(slabs["x1_sasis"], *bms_box[1:]),
        "strap (tebal 1,2 di tengah celah) ke muka BMS": (sum(SLOTS[0]) / 2 - STRAP_T / 2) - bms_box[4],
        "kantong pemberat ke tepi PCB utama": gap(slabs["x1_sasis"], *[o for o in obst if o[0] == "PCB utama rev B"][0][1:]),
        "rangka ke ESP32 PCB": gap(slabs["x1_rangka_interface"], *[o for o in obst if o[0] == "ESP32 PCB"][0][1:]),
        "skid ke QRE terdekat": min(gap(slabs["x1_skid_sensor"], *o[1:]) for o in obst if o[0].startswith("sensor U")),
    }
    print("Cek tabrakan:", "0 masalah" if not probs else "")
    for s in probs:
        print("   -", s)
    print("Celah terkecil:")
    for k, v in gaps.items():
        print(f"   {k}: {v:.2f} mm")

    # ---- panjang baut ----
    bolts = [
        ("M3 x 30 kepala benam", 4, "PCB utama + rangka interface, dari bawah sasis", CH_Z0, FR_Z1 + 2.4),
        ("M3 x 16", 4, "tutup klem motor, mur di kantong bawah sasis", CAP_Z1, CH_Z0 + 0.2),
        ("M3 x 10", 2, "PCB sensor, kepala di atas hidung sasis, mur di skid", CH_Z1, SB_Z - NUT_H + 0.2),
        ("M3 x 6 kepala benam", 2, "holder 2x18650 dari bawah sasis, mur di lantai holder di sela sel (M3 x 8 maks)",
         CH_Z0, CH_Z1 + HOLD_FLOOR + 2.4),
    ]
    print("Baut (panjang minimum = sampai ujung mur):")
    for nm, n, guna, za, zb in bolts:
        print(f"   {n} x {nm:22s} butuh {abs(za - zb):4.1f} mm  {guna}")

    # ---- mesh viewer: rakitan + alas cetak ----
    meshes = [mesh_obj(o["n"], o["m"], o["g"], dbl=bool(o.get("d")), p=o["p"], i=o["i"]) for o in keep]
    col = {"x1_sasis": "print", "x1_tutup_klem_kanan": "print", "x1_tutup_klem_kiri": "print",
           "x1_rangka_interface": "print2", "x1_skid_sensor": "print", "x1_spacer_sensor": "print", "x1_velg": "print2",
           "ban": "silikon"}
    tri_robot["ban"] = ban.triangles()
    for name in col:
        t = tri_robot[name]
        if name in ("x1_velg", "ban"):                # posisi cetak -> poros roda kanan, lalu putar 180 untuk kiri
            nama, grp = (info[name]["nama"], "cetak") if name == "x1_velg" else ("Ban silikon 36 x 19 (dipotong)", "base")
            for tt in wheel_pose(t):
                meshes.append(mesh_obj(nama, col[name], grp, tt))
        elif name == "x1_spacer_sensor":
            for x, y in SENS_H:
                meshes.append(mesh_obj("Spacer sensor", col[name], "cetak", make_spacer(x, y).triangles()))
        else:
            meshes.append(mesh_obj(info[name]["nama"], col[name], "cetak", t))
    hw = []                                              # baut M3 x 30 + mur rangka + baut holder dari konsep v19
    for x, y in CAP_BOLT:
        for s in (1, -1):
            hw += [bolt_tri(s * x, y, CAP_Z1, -1, 16), nut_tri(s * x, y, CH_Z0 + 0.2, CH_Z0 + 2.6)]
    for x, y in SENS_H:
        hw += [bolt_tri(x, y, CH_Z1, -1, 10), nut_tri(x, y, SB_Z - NUT_H, SB_Z - 0.2)]
    meshes.append(mesh_obj("Baut + mur", "chrome", "base", np.concatenate(hw)))

    # alas cetak A1: alas 1 PETG/PLA, alas 2 velg, alas 3 potongan uji
    plates = [["x1_sasis", "x1_rangka_interface", "x1_tutup_klem_kanan", "x1_tutup_klem_kiri",
               "x1_skid_sensor", "x1_spacer_sensor", "x1_spacer_sensor"], ["x1_velg", "x1_velg"],
              ["x1_uji_dudukan_motor", "x1_uji_lubang_as"]]
    plate_meta = []
    for k, names in enumerate(plates):
        dims = [tuple(info[n]["ukuran"][:2]) for n in names]
        order = sorted(range(len(names)), key=lambda i: -dims[i][1] * 1000 - dims[i][0])
        pos = shelf([dims[i] for i in order])
        ox = k * (BED + 40.0)
        for i, (x, y) in zip(order, pos):
            n = names[i]
            m = {"x1_rangka_interface": "print2", "x1_velg": "print2"}.get(n, "print")
            meshes.append(mesh_obj(info[n]["nama"], m, "alas", tri_bed[n] + np.array([ox + x, y, 0.0])))
        plate_meta.append(dict(x=ox, judul=["Alas 1: PETG atau PLA", "Alas 2: velg",
                                            "Alas 3: cetak uji dulu"][k]))
    mats = dict(V19["mats"])
    mats.update({"print": ["#e4572e", 0.62, 0.0], "print2": ["#3a7bd5", 0.62, 0.0], "silikon": ["#eef0ee", 0.55, 0.0],
                 "strap": ["#f08a1c", 0.92, 0.0]})
    out = {"mats": mats, "meshes": meshes, "plates": plate_meta, "bed": BED,
           "parts": info, "bolts": [[nm, n, guna, round(abs(za - zb), 1)] for nm, n, guna, za, zb in bolts],
           "gaps": {k: round(v, 2) for k, v in gaps.items()}, "probs": probs}
    path = os.path.join(HERE, "cetak-x1-model.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    total = sum(d["massa"] * d["n"] for n, d in info.items() if not n.startswith("x1_uji"))
    print(f"Massa bagian cetak (padat, tanpa uji): {total:.0f} g;  mesh viewer {len(meshes)}, "
          f"{os.path.getsize(path) / 1e6:.1f} MB")
