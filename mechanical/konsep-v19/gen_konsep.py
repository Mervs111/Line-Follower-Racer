"""Konsep v19 (02/12/2026, permintaan user di komentar artifact: "aku jadinya pake baterai 18650 dengan holder"):
konsep v18 susunan A dengan pack 14500 2S diganti holder 2x 18650 seri (76 x 42 x 20 mm, ukuran di CLAUDE.md).

Holder tidak muat tepat di belakang motor seperti pack lama (ujung holder x +-38 mepet 1,5 mm ke sisi dalam ban x 39,5
di dalam lingkaran ban r 17), jadi holder dimundurkan sampai lepas dari lingkaran ban (tepi depan y -20). Pengikat:
2 baut M3 x 6 kepala benam dari bawah skid plate, mur di lantai holder di sela sel; sel ditahan strap velcro 16 mm.
Komponen lain (PCB utama/sensor rev B, rangka, board interface rev B) sama dengan v18.

03/12/2026 (pilihan user lewat AskUserQuestion): modul charger USB-C 2S + BMS 2S di DINDING BELAKANG yang dicetak
menyatu dengan ekor skid plate: BMS di muka dalam (di belakang strap), charger di ceruk muka luar, kabel charger lewat
lubang dinding. 11/12: charger asli 40 x 20 mm REBAH dengan lubang USB-C ke kanan (pilihan user), BMS diganti BMS 2S 8A
papan strip (ukuran dari listing, belum diukur); tebal kedua modul masih perkiraan.
12/12 (pilihan user): roda = ban silikon beli jadi O36 x 33 (lebar diukur; listing 30) di velg cetak selebar ban (C.make_velg/C.make_ban), sisi
dalam ban tetap x +-39,5. 13/12: ban dipotong user jadi 30 mm (selebar velg cetakan pertama) -> robot 139 mm lebar. Poros naik 1 mm (C.LIFT): semua mesh v18 ikut naik 1 mm kecuali PCB
sensor + komponennya (tetap di tinggi lama dari lantai, spacer/baut sensor dan rumah ball caster diregangkan).
Skid plate (outline + dinding) dan semua ukuran holder/strap/dinding/modul dibaca dari ../cetak-x1/gen_cetak_x1.py
supaya model konsep dan STL cetak tidak bisa beda. Massa + beban caster dihitung dengan cara konsep v18 (mass_model).

Membaca ../konsep-v18/konsep-v18-model.json, membuang mesh pack/strap/bibir/kabel pack + skid plate v18, lalu menambah
skid plate baru, holder, 2 sel, strap, baut, charger, BMS, dan kabel. Menulis konsep-v19-model.json.
konsep-v19.html = halaman v18 dengan teks/angka v19 (diedit tangan; angka dari keluaran skrip ini).

Jalankan: py mechanical/konsep-v19/gen_konsep.py   lalu   py mechanical/cetak-x1/gen_cetak_x1.py
"""
import importlib.util, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('gen_cetak_x1', os.path.join(HERE, '..', 'cetak-x1', 'gen_cetak_x1.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)          # hanya konstanta + fungsi (bagian utama skrip cetak ada di bawah __main__)

d = json.load(open(os.path.join(HERE, '..', 'konsep-v18', 'konsep-v18-model.json'), encoding='utf-8'))

DROP = {'Pack Li-ion 14500 2S', 'Pack ujung', 'Strap velcro 16 mm', 'Gesper strap', 'Bibir penahan pack',
        'Steker balancer XH 3 pin', 'Kabel balancer', 'Kabel pack', 'Skid plate 3D print', 'Ban merah', 'Velg'}
skid_v18 = [o for o in d['meshes'] if o['n'] == 'Skid plate 3D print'][0]
velg_v18 = [o for o in d['meshes'] if o['n'] == 'Velg'][0]
meshes = [o for o in d['meshes'] if o['n'] not in DROP]

# 12/12: roda O36 -> semua mesh v18 naik C.LIFT, kecuali yang menempel ke lantai lewat PCB sensor/skid. Mesh yang
# menjembatani keduanya diregangkan: titik di atas batas z ikut naik (spacer, baut sensor, rumah ball caster), kabel
# sensor naik bertahap dari steker sensor (y 100,5) ke steker J5 PCB utama (y 77,3)
STRETCH = {'Spacer nilon 4 mm': 8.0, 'Baut M3 x 10 sensor': 8.0, 'Ball caster rumah': 7.0}
for o in meshes:
    pt = np.array(o['p'], float).reshape(-1, 3)
    if o['n'] in STRETCH:
        pt[pt[:, 2] > STRETCH[o['n']], 2] += C.LIFT
    elif o['n'].startswith('Kabel sensor'):
        pt[:, 2] += C.LIFT * np.clip((100.5 - pt[:, 1]) / (100.5 - 77.3), 0.0, 1.0)
    elif (o['g'] == 'sensor' and o['n'] != 'Mur M3') or o['n'] == 'Ball caster bola':
        continue
    else:
        pt[:, 2] += C.LIFT
    o['p'] = np.round(pt, 3).ravel().tolist()

d['mats']['cell18650'] = ['#2f7f5a', 0.35, 0.15]
d['mats']['cell_neg'] = ['#b9bec5', 0.3, 0.9]
d['mats']['silikon'] = ['#eef0ee', 0.55, 0.0]


def add(n, m, g, p, i):
    meshes.append({'n': n, 'm': m, 'g': g, 'p': [round(float(v), 3) for v in p], 'i': [int(v) for v in i], 'd': 1})


def add_tri(n, m, g, tri):
    p, i = np.unique(np.round(np.asarray(tri).reshape(-1, 3), 3), axis=0, return_inverse=True)
    add(n, m, g, p.ravel(), np.asarray(i).ravel())


def box(n, m, g, x0, x1, y0, y1, z0, z1):
    P = []
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (z0, z1):
                P += [x, y, z]
    idx = lambda a, b, c: a * 4 + b * 2 + c
    I = []
    quads = [(idx(0,0,0), idx(0,1,0), idx(0,1,1), idx(0,0,1)), (idx(1,0,0), idx(1,0,1), idx(1,1,1), idx(1,1,0)),
             (idx(0,0,0), idx(0,0,1), idx(1,0,1), idx(1,0,0)), (idx(0,1,0), idx(1,1,0), idx(1,1,1), idx(0,1,1)),
             (idx(0,0,0), idx(1,0,0), idx(1,1,0), idx(0,1,0)), (idx(0,0,1), idx(0,1,1), idx(1,1,1), idx(1,0,1))]
    for a, b, c, e in quads:
        I += [a, b, c, a, c, e]
    add(n, m, g, P, I)


def cyl_x(n, m, g, x0, x1, yc, zc, r, seg=40):
    P = []; I = []
    for x in (x0, x1):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            P += [x, yc + r * math.cos(a), zc + r * math.sin(a)]
    P += [x0, yc, zc, x1, yc, zc]
    c0, c1 = 2 * seg, 2 * seg + 1
    for s in range(seg):
        t = (s + 1) % seg
        I += [s, t, seg + t, s, seg + t, seg + s, c0, t, s, c1, seg + s, seg + t]
    add(n, m, g, P, I)


def cyl_z(n, m, g, xc, yc, z0, z1, r, seg=24):
    P = []; I = []
    for z in (z0, z1):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            P += [xc + r * math.cos(a), yc + r * math.sin(a), z]
    P += [xc, yc, z0, xc, yc, z1]
    c0, c1 = 2 * seg, 2 * seg + 1
    for s in range(seg):
        t = (s + 1) % seg
        I += [s, t, seg + t, s, seg + t, seg + s, c0, t, s, c1, seg + s, seg + t]
    add(n, m, g, P, I)


def tube(n, m, g, pts, r=0.75, seg=10, steps=14):
    # Catmull-Rom lewat titik, lalu tabung
    P0 = [pts[0]] + pts + [pts[-1]]
    path = []
    for k in range(1, len(P0) - 2):
        a, b, c, e = P0[k - 1], P0[k], P0[k + 1], P0[k + 2]
        for s in range(steps):
            t = s / steps
            path.append([0.5 * ((2 * b[j]) + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t
                                + (-a[j] + 3 * b[j] - 3 * c[j] + e[j]) * t ** 3) for j in range(3)])
    path.append(pts[-1])
    P = []; I = []
    up = [0, 0, 1]
    for k, q in enumerate(path):
        a = path[max(k - 1, 0)]; b = path[min(k + 1, len(path) - 1)]
        tng = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(v * v for v in tng)) or 1; tng = [v / L for v in tng]
        ref = up if abs(tng[2]) < 0.9 else [1, 0, 0]
        n1 = [tng[1] * ref[2] - tng[2] * ref[1], tng[2] * ref[0] - tng[0] * ref[2], tng[0] * ref[1] - tng[1] * ref[0]]
        L = math.sqrt(sum(v * v for v in n1)); n1 = [v / L for v in n1]
        n2 = [tng[1] * n1[2] - tng[2] * n1[1], tng[2] * n1[0] - tng[0] * n1[2], tng[0] * n1[1] - tng[1] * n1[0]]
        for s in range(seg):
            an = 2 * math.pi * s / seg
            P += [q[j] + r * (math.cos(an) * n1[j] + math.sin(an) * n2[j]) for j in range(3)]
    for k in range(len(path) - 1):
        for s in range(seg):
            t = (s + 1) % seg
            a0, a1, b0, b1 = k * seg + s, k * seg + t, (k + 1) * seg + s, (k + 1) * seg + t
            I += [a0, a1, b1, a0, b1, b0]
    add(n, m, g, P, I)


# --- skid plate baru: outline sasis cetak (ekor lurus selebar holder, telinga hidung) + dinding belakang + kantong
# pemberat hidung, tanpa fitur kecil
plate_poly = C.plate_outline()
skid = C.Layered('Skid plate').add(C.CH_Z0, C.CH_Z1, plate_poly)
C.add_wall(skid, plate_poly)
C.add_ballast(skid)
skid_tri = skid.triangles()
add_tri('Skid plate 3D print', skid_v18['m'], skid_v18['g'], skid_tri)

# --- roda: velg cetak + ban silikon O36 x 30 (beli 33, dipotong), dari skrip cetak
velg_obj, ban_obj = C.make_velg(), C.make_ban()
for t in C.wheel_pose(velg_obj.triangles()):
    add_tri('Velg cetak', velg_v18['m'], velg_v18['g'], t)
for t in C.wheel_pose(ban_obj.triangles()):
    add_tri('Ban silikon 36 x 30', 'silikon', 'base', t)

# --- holder 2x18650 (76 x 42 x 20 mm), rebah melintang di belakang motor
HX0, HX1, HY0, HY1 = C.HOLDER
HZ0 = C.CH_Z1
YC = (HY0 + HY1) / 2            # -41
R = 9.25                        # sel 18,5 mm
ZC = HZ0 + C.HOLD_FLOOR + R     # sumbu sel 22,75, puncak sel 32,0
CY = [YC + 9.6, YC - 9.6]
H = 'pack'
box('Holder 2x18650 dasar', 'black_plastic', H, HX0, HX1, HY0, HY1, HZ0, HZ0 + C.HOLD_FLOOR)
box('Holder 2x18650 dinding', 'black_plastic', H, HX0 + 2, HX1 - 2, HY0, HY0 + 1.2, HZ0, ZC + 2)
box('Holder 2x18650 dinding', 'black_plastic', H, HX0 + 2, HX1 - 2, HY1 - 1.2, HY1, HZ0, ZC + 2)
for x0, x1 in ((HX0 + 2, -26.0), (-18.0, 18.0), (26.0, HX1 - 2)):
    box('Holder 2x18650 sekat', 'black_plastic', H, x0, x1, YC - 0.6, YC + 0.6, HZ0, HZ0 + 7)
for x0, x1 in ((HX0, HX0 + 2), (HX1 - 2, HX1)):
    box('Holder 2x18650 ujung', 'black_plastic', H, x0, x1, HY0, HY1, HZ0, HZ0 + C.HOLD_H)
# pegas (-) dan pelat (+): sel seri, + di kiri untuk sel depan, + di kanan untuk sel belakang
for yc, plus_left in ((CY[0], True), (CY[1], False)):
    xs, xp = (HX1 - 2, HX0 + 2) if plus_left else (HX0 + 2, HX1 - 2)
    sgn = 1 if plus_left else -1   # arah dari ujung pegas ke dalam
    for k in range(4):
        x = xs - sgn * (0.6 + k * 1.1)
        cyl_x('Pegas holder', 'steel', H, x - 0.3, x + 0.3, yc, ZC, 4.2 - k * 0.5, seg=20)
    box('Pelat kontak +', 'steel', H, min(xp, xp + sgn * 0.6), max(xp, xp + sgn * 0.6), yc - 4, yc + 4, ZC - 4, ZC + 4)
# baut pengikat holder: 2 baut M3 x 6 kepala benam dari bawah skid plate, mur di lantai holder di sela sel
NUT_Z0 = HZ0 + C.HOLD_FLOOR
for x, y in C.HOLD_BOLT:
    cyl_z('Mur M3 holder', 'chrome', H, x, y, NUT_Z0, NUT_Z0 + 2.4, 3.1, seg=6)
    cyl_z('Baut M3 x 6 holder', 'chrome', H, x, y, C.CH_Z0, C.CH_Z0 + 6.0, 1.5)

# --- sel 18650 (grup 'sel', terangkat saat diurai)
S = 'sel'
for yc, plus_left in ((CY[0], True), (CY[1], False)):
    L0, L1 = HX0 + 3.6, HX1 - 3.6          # 65 mm + tonjolan kutub +
    if plus_left:
        cyl_x('Sel 18650', 'cell18650', S, L0 + 0.8, L1, yc, ZC, R)
        cyl_x('Sel 18650 kutub +', 'cell_neg', S, L0, L0 + 0.8, yc, ZC, 3.0, seg=24)
        cyl_x('Sel 18650 cincin', 'silk', S, L0 + 0.8, L0 + 1.6, yc, ZC, R + 0.05)
    else:
        cyl_x('Sel 18650', 'cell18650', S, L0, L1 - 0.8, yc, ZC, R)
        cyl_x('Sel 18650 kutub +', 'cell_neg', S, L1 - 0.8, L1, yc, ZC, 3.0, seg=24)
        cyl_x('Sel 18650 cincin', 'silk', S, L1 - 1.6, L1 - 0.8, yc, ZC, R + 0.05)

# strap velcro 16 mm melintang di atas kedua sel, lewat 2 celah skid plate (sama dengan sasis cetak)
TOP = ZC + R
Pst = []; Ist = []
yF, yB = sum(C.SLOTS[1]) / 2, sum(C.SLOTS[0]) / 2
# profil strap (y, z): bawah skid plate depan, naik, melengkung di atas kedua sel, turun, kembali di bawah plate
A0 = 0.35
zA = ZC + (R + 0.9) * math.sin(A0)
zU = C.CH_Z0 - 1.4                               # strap di bawah skid plate
prof = [(yF, zU), (yF, zA)] + [(CY[0] + (R + 0.9) * math.cos(A0 + k / 12 * (math.pi / 2 - A0)), ZC + (R + 0.9) * math.sin(A0 + k / 12 * (math.pi / 2 - A0))) for k in range(13)] \
     + [(CY[1] - (R + 0.9) * math.cos(math.pi / 2 - k / 12 * (math.pi / 2 - A0)), ZC + (R + 0.9) * math.sin(math.pi / 2 - k / 12 * (math.pi / 2 - A0))) for k in range(13)] \
     + [(yB, zA), (yB, zU), (yF, zU)]
for x in (-8.0, 8.0):
    for (y, z) in prof:
        Pst += [x, y, z]
n = len(prof)
for k in range(n - 1):
    Ist += [k, k + 1, n + k + 1, k, n + k + 1, n + k]
add('Strap velcro 16 mm', 'strap', S, Pst, Ist)
box('Gesper strap', 'buckle', S, -9.5, 9.5, YC - 2.2, YC + 2.2, TOP + 0.9, TOP + 2.7)

# --- BMS 2S 8A papan strip di muka dalam dinding belakang (grup 'bms'): punggung PCB ke selotip, komponen ke depan.
# Ujung kiri = pad B-/B+ (dekat kabel holder), ujung kanan = pad BM/P-/P+ (ukuran dari listing, belum diukur)
BW, BH, BT = C.BMS
by0, bz0 = C.BMS_Y0 - BT, C.BMS_Z0               # punggung BMS, dasar BMS
B = 'bms'
box('BMS 2S PCB', 'pcb_blue', B, -BW / 2, BW / 2, by0, by0 + 1.0, bz0, bz0 + BH)
for x in (-13.0, -6.0):                           # 2 MOSFET ganda SOP-8
    box('BMS 2S MOSFET', 'black_plastic', B, x - 2.5, x + 2.5, by0 + 1.0, by0 + BT, bz0 + 2.0, bz0 + 6.0)
box('BMS 2S IC proteksi', 'black_plastic', B, 3.0, 6.0, by0 + 1.0, by0 + 2.2, bz0 + 2.5, bz0 + 5.5)
for z in (2.0, 6.0):                              # pad B-, B+ di ujung kiri
    box('BMS 2S pad', 'gold', B, -BW / 2 + 0.6, -BW / 2 + 3.6, by0 + 1.0, by0 + 1.1, bz0 + z - 1.2, bz0 + z + 1.2)
for z in (1.6, 4.0, 6.4):                         # pad BM, P-, P+ di ujung kanan
    box('BMS 2S pad', 'gold', B, BW / 2 - 3.6, BW / 2 - 0.6, by0 + 1.0, by0 + 1.1, bz0 + z - 1.0, bz0 + z + 1.0)

# --- charger USB-C 2S 40 x 20 rebah di ceruk muka luar dinding, komponen menghadap ke belakang, USB-C di ujung kanan
# rata dengan sisi kanan ekor (grup 'chg'; letak komponen dari foto modul user, tebal perkiraan)
CW, CHH, CT = C.CHG
cy1, cz0, cx0 = C.CHG_Y1, C.CHG_Z0, C.CHG_X0
cz1, cx1 = cz0 + CHH, cx0 + CW
K = 'chg'
box('Charger USB-C PCB', 'pcb_blue', K, cx0, cx1, cy1 - 1.2, cy1, cz0, cz1)
box('Charger USB-C port', 'shield', K, cx1 - 7.5, cx1 + 0.3, cy1 - 1.2 - 3.2, cy1 - 1.2, cz0 + 5.5, cz0 + 14.5)
box('Charger USB-C induktor', 'black_plastic', K, cx1 - 20.0, cx1 - 12.5, cy1 - CT, cy1 - 1.2, cz1 - 7.0, cz1 - 0.6)
for x in (cx1 - 22.8, cx1 - 28.8):                # 2 IC SOP-8
    box('Charger USB-C IC', 'black_plastic', K, x, x + 5.0, cy1 - 2.9, cy1 - 1.2, cz1 - 14.3, cz1 - 8.3)
box('Charger USB-C dioda', 'black_plastic', K, cx1 - 26.8, cx1 - 21.0, cy1 - 3.5, cy1 - 1.2, cz1 - 6.0, cz1 - 2.8)
for z in (cz1 - 3.0, cz0 + 2.5):                  # pad BAT (atas) dan GND (bawah) di ujung kiri
    box('Charger USB-C pad OUT', 'gold', K, cx0 + 0.8, cx0 + 3.3, cy1 - 1.3, cy1 - 1.2, z - 1.2, z + 1.2)

# --- kabel: holder -> BMS (B+, B- dari ujung kiri holder ke ujung kiri BMS; BM dari sambungan seri di ujung kanan
# holder), charger -> P+/P- BMS (lewat lubang dinding, di bawah BMS), BMS P+/P- -> J1 PCB utama (lewat atas holder,
# ujung kiri holder, dan motor kiri)
bf = C.BMS_Y0 + 0.4                                # tepat di depan muka komponen BMS
for nm, mat, dx in (('Kabel holder +', 'wire_red', 0.0), ('Kabel holder -', 'wire_blk', 1.8)):
    tube(nm, mat, 'kabel', [[HX0 + 1.0, HY0 + 6 + dx, HZ0 + 19], [HX0 + 2.5, HY0 + 0.4, HZ0 + 22],
                            [-31 + dx, HY0 - 1.4, HZ0 + 18], [-BW / 2 - 1.5 + dx, bf - 0.6, bz0 + 4.0],
                            [-BW / 2 + 2.1, bf - 0.2, bz0 + 6.0 - dx * 2.2]])
tube('Kabel holder BM', 'wire_blu', 'kabel', [[HX1 - 1.0, HY0 + 6, HZ0 + 19], [HX1 - 2.5, HY0 + 0.4, HZ0 + 22],
                                            [31, HY0 - 1.4, HZ0 + 18], [BW / 2 + 1.5, bf - 0.6, bz0 + 1.6],
                                            [BW / 2 - 2.1, bf - 0.2, bz0 + 1.6]])
wx = (C.WIRE_HOLE[0] + C.WIRE_HOLE[1]) / 2
wz = (C.WIRE_HOLE[2] + C.WIRE_HOLE[3]) / 2
yi = C.WALL_Y1 + 1.2                               # jalur kabel di belakang muka dalam dinding, di bawah BMS
for nm, mat, dx, pz, bz in (('Kabel charger +', 'wire_red', 0.0, cz1 - 3.0, 6.4),
                            ('Kabel charger -', 'wire_blk', 1.6, cz0 + 2.5, 4.0)):
    tube(nm, mat, 'kabel', [[cx0 + 2.0, cy1 - 1.9, pz], [cx0 - 1.0, C.TAIL_Y - 1.0, (pz + wz) / 2],
                            [wx - 0.8 + dx, C.TAIL_Y - 0.6, wz], [wx - 0.8 + dx, yi, wz],
                            [BW / 2 + 2.5 + dx, yi, wz - 0.8 + dx * 0.5], [BW / 2 + 2.5 + dx, yi + 0.6, bz0 + bz],
                            [BW / 2 - 2.1, bf - 0.2, bz0 + bz]])
for nm, mat, dx in (('Kabel BMS P+', 'wire_red', 0.0), ('Kabel BMS P-', 'wire_blk', 1.8)):
    pts = [[BW / 2 - 1.5, bf - 0.2, bz0 + 6.4 - dx * 1.3], [BW / 2 - 3.0, bf + 0.6, HZ0 + 22.5 + dx],
           [0.0, HY0 + 1.0, HZ0 + 23.5 + dx], [-33 + dx, HY0 + 1.0, HZ0 + 23.5 + dx], [-36 + dx, -44, HZ0 + 23.0],
           [-35 + dx, -24, HZ0 + 23.5], [-26, -14 + dx, 31.5 + C.LIFT], [-12 + dx, -2, 31.5 + C.LIFT],
           [-2 + dx, 14, 31 + C.LIFT], [-1.2 + dx * 1.3, 24.5, 29.5 + C.LIFT], [-1.2 + dx * 1.3, 28.1, 26.4 + C.LIFT]]
    tube(nm, mat, 'kabel', pts)

d['meshes'] = meshes


# ------------------------------ massa, beban caster, ukuran ------------------------------
# cara dan angka sama dengan konsep v18 mass_model (docs/perhitungan-motor.md bagian 4; asumsi, belum ditimbang)
G, R_W, CASTER_Y, L = 9.81, C.AX_Z, 72.0, C.LIFT
# 2 roda = 2 velg PETG padat + 2 ban silikon (massa jenis silikon perkiraan)
VELG_G = C.volume(velg_obj.triangles()) / 1000.0 * C.PETG
BAN_G = C.volume(ban_obj.triangles()) / 1000.0 * C.T_RHO
MBT, SOCK, HDR = C.MBT, C.SOCK, C.HDR
DK_Z0, EY, IBT = MBT + SOCK + HDR, 46.15, C.IB_Z0 + 1.6
plate_v = plate_poly.area * (C.CH_Z1 - C.CH_Z0) / 1000.0           # cm3
wall_v = C.volume(C.add_wall(C.Layered(''), plate_poly).triangles()) / 1000.0
bal_v = C.volume(C.add_ballast(C.Layered('')).triangles()) / 1000.0
BAL_Y = (C.BAL_IN[2] + C.BAL_IN[3]) / 2
ITEMS = [
    (92, YC, ZC, '2 sel 18650 (2 x 46 g)'), (12, YC, HZ0 + 7, 'holder 2x18650'), (3, YC, TOP, 'strap + gesper'),
    (2, YC, HZ0 + 2, '2 baut + mur holder'),
    (6, cy1 - CT / 2, (cz0 + cz1) / 2, 'modul charger USB-C 2S 40 x 20 (massa perkiraan)'),
    (3, by0 + BT / 2, bz0 + BH / 2, 'BMS 2S 8A strip (massa perkiraan)'), (4, -45.0, 28.0 + L, 'kabel baterai/BMS/charger'),
    (6, 52, 30 + L, 'rangka interface'), (24, 0, R_W, '2 motor + encoder'),
    (2 * (VELG_G + BAN_G), 0, R_W, f'2 roda: velg PETG {VELG_G:.1f} g + ban silikon 36 x 30 {BAN_G:.1f} g (perkiraan)'),
    (14, EY, DK_Z0, 'ESP32 DevKit + socket'), (5, 46.0, MBT + 3, 'TB6612'), (4, 70.5, MBT + 4, 'MP1584'),
    (15.5, 51.4, C.MB_Z0 + 0.8, 'PCB utama FR4 (43 cm2)'), (10, 50, MBT + 4, 'konektor, saklar, buzzer, elko, dioda'),
    (14, 58, IBT + 3, 'board interface + OLED + tombol'), (10, 110, 5.6, 'PCB sensor + komponen'),
    (8, CASTER_Y, 5, 'ball caster'), (10, 55, 14 + L, 'baut, mur, spacer'), (8, 45, 20 + L, 'kabel'),
    (plate_v * 1.24 + 12, plate_poly.centroid.y, 11.5 + L, 'skid plate PLA 2 mm + dudukan motor'),
    (wall_v * 1.24, C.TAIL_Y + C.WALL_T / 2, (C.CH_Z1 + C.WALL_Z1) / 2, 'dinding belakang PLA'),
    (bal_v * 1.24, BAL_Y, (C.CH_Z1 + C.BAL_Z1) / 2, 'kantong pemberat hidung PLA (kosong)'),
]
BALLAST = (20.8, BAL_Y, C.CH_Z1 + 6.5, '4 mur M8 (2 per kantong pemberat)')


def mass(items):
    m = sum(i[0] for i in items)
    y = sum(i[0] * i[1] for i in items) / m
    z = sum(i[0] * i[2] for i in items) / m
    return dict(M=m, ycm=y, zcm=z, share=y / CASTER_Y, a_lift=G * y / z)


R0, R1 = mass(ITEMS), mass(ITEMS + [BALLAST])
M, share = R0['M'], R0['share']
# ukuran tanpa kabel (velg cetak rata dengan ban)
allp = np.concatenate([np.array(o['p'], float).reshape(-1, 3) for o in meshes if o['g'] != 'kabel'])
lo, hi = allp.min(0), allp.max(0)
dims = (hi[1] - lo[1], hi[0] - lo[0], hi[2])

# cek sederhana: modul di dalam batas ekor, tidak menabrak holder/strap/dinding (kotak pembatas)
prob = []
if by0 < C.WALL_Y1 - 1e-6:
    prob.append('BMS menembus dinding')
if C.BMS_Y0 > sum(C.SLOTS[0]) / 2 - C.STRAP_T / 2:
    prob.append('BMS menabrak strap')
if BW / 2 > C.TAIL_HW - C.RIM_W:
    prob.append('BMS lebih lebar dari ekor')
if cx1 < C.TAIL_HW - 1e-6:
    prob.append('ujung USB-C charger tidak sampai sisi kanan ekor (steker terhalang)')
if cz1 + 0.3 > C.WALL_Z1 - 0.8:
    prob.append('bibir di atas ceruk charger < 0,8 mm')
if cx0 - 0.4 - C.WIRE_HOLE[1] < 1.5:
    prob.append('dinding antara lubang kabel dan ceruk charger < 1,5 mm')
if bz0 < C.WIRE_HOLE[3] + 1.0:
    prob.append('BMS menutup lubang kabel')
if bz0 + BH > C.WALL_Z1:
    prob.append('BMS lebih tinggi dari dinding')
for k, (v, lim) in enumerate(zip(dims, (250.0, 200.0, 100.0))):
    if v > lim:
        prob.append(f'ukuran {["panjang", "lebar", "tinggi"][k]} {v:.0f} > {lim:.0f} mm')
for r in (R0, R1):
    if r['M'] > 350:
        prob.append(f"massa {r['M']:.0f} g > 350 g")

if __name__ == '__main__':
    json.dump(d, open(os.path.join(HERE, 'konsep-v19-model.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print('mesh', len(meshes))
    print(f'ukuran p x l x t: {dims[0]:.1f} x {dims[1]:.1f} x {dims[2]:.1f} mm  (y {lo[1]:.1f} .. {hi[1]:.1f})')
    for nm, r in (('kantong pemberat kosong', R0), ('isi ' + BALLAST[3], R1)):
        print(f"{nm}: massa {r['M']:.0f} g, pusat massa y {r['ycm']:.1f} z {r['zcm']:.1f} mm, beban caster "
              f"{r['share'] * 100:.1f}% ({r['M'] * r['share']:.0f} g), roda {100 - r['share'] * 100:.0f}%, "
              f"hidung terangkat di atas {r['a_lift']:.2f} m/s2")
    for m_, y_, z_, nm in sorted(ITEMS, key=lambda i: -i[0]):
        print(f'   {m_:6.1f} g  y {y_:7.1f}  z {z_:5.1f}  {nm}')
    print('cek:', '0 masalah' if not prob else '; '.join(prob))
