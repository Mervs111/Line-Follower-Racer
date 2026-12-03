"""Konsep v19 (02/12/2026, permintaan user di komentar artifact: "aku jadinya pake baterai 18650 dengan holder"):
konsep v18 susunan A dengan pack 14500 2S diganti holder 2x 18650 seri (76 x 42 x 20 mm, ukuran di CLAUDE.md).

Holder tidak muat tepat di belakang motor seperti pack lama (ujung holder x +-38 mepet 1,5 mm ke sisi dalam ban x 39,5
di dalam lingkaran ban r 17), jadi holder dimundurkan sampai lepas dari lingkaran ban (tepi depan y -20) dan ekor
skid plate dipanjangkan dari y -43 ke y -64 (ujung ekor dilebarkan +-30 -> +-40,8). Pengikat: 2 baut M3 x 8 kepala
benam dari bawah skid plate, mur di lantai holder di sela sel; sel ditahan strap velcro 16 mm melintang.
Komponen lain (PCB utama/sensor rev B, rangka, board interface rev B) sama dengan v18.

Tidak menghitung ulang dari nol: membaca ../konsep-v18/konsep-v18-model.json, membuang mesh pack/strap/bibir/kabel
pack, menggeser ekor skid plate, lalu menambah holder, 2 sel, strap, baut, dan kabel holder -> J1.
Menulis konsep-v19-model.json. konsep-v19.html = halaman v18 dengan teks/angka v19 (diedit tangan).

Jalankan: py mechanical/konsep-v19/gen_konsep.py
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, '..', 'konsep-v18', 'konsep-v18-model.json'), encoding='utf-8'))

DROP = {'Pack Li-ion 14500 2S', 'Pack ujung', 'Strap velcro 16 mm', 'Gesper strap', 'Bibir penahan pack',
        'Steker balancer XH 3 pin', 'Kabel balancer', 'Kabel pack'}
meshes = [o for o in d['meshes'] if o['n'] not in DROP]

# --- skid plate: ekor diperpanjang dari y -43 ke y -64, ujung ekor dilebarkan dari ±30 ke ±40,8
TAIL = -64.0
for o in meshes:
    if o['n'] == 'Skid plate 3D print':
        p = o['p']
        for k in range(0, len(p), 3):
            x, y = p[k], p[k + 1]
            if y < -40:
                p[k + 1] = y + (TAIL + 43.0)
                p[k] = math.copysign(abs(x) + 10.8, x)

d['mats']['cell18650'] = ['#2f7f5a', 0.35, 0.15]
d['mats']['cell_neg'] = ['#b9bec5', 0.3, 0.9]

def add(n, m, g, p, i):
    meshes.append({'n': n, 'm': m, 'g': g, 'p': [round(v, 3) for v in p], 'i': i, 'd': 1})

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

# --- holder 2x18650 (76 x 42 x 20 mm), rebah melintang di belakang motor
HX0, HX1, HY0, HY1, HZ0 = -38.0, 38.0, -62.0, -20.0, 12.0
YC = (HY0 + HY1) / 2            # -41
R = 9.25                        # sel 18,5 mm
ZC = HZ0 + 1.5 + R              # dasar holder 1,5 mm -> sumbu sel 22,75, puncak sel 32,0
CY = [YC + 9.6, YC - 9.6]
H = 'pack'
box('Holder 2x18650 dasar', 'black_plastic', H, HX0, HX1, HY0, HY1, HZ0, HZ0 + 1.5)
box('Holder 2x18650 dinding', 'black_plastic', H, HX0 + 2, HX1 - 2, HY0, HY0 + 1.2, HZ0, ZC + 2)
box('Holder 2x18650 dinding', 'black_plastic', H, HX0 + 2, HX1 - 2, HY1 - 1.2, HY1, HZ0, ZC + 2)
for x0, x1 in ((HX0 + 2, -26.0), (-18.0, 18.0), (26.0, HX1 - 2)):
    box('Holder 2x18650 sekat', 'black_plastic', H, x0, x1, YC - 0.6, YC + 0.6, HZ0, HZ0 + 7)
for x0, x1 in ((HX0, HX0 + 2), (HX1 - 2, HX1)):
    box('Holder 2x18650 ujung', 'black_plastic', H, x0, x1, HY0, HY1, HZ0, HZ0 + 20)
# pegas (-) dan pelat (+): sel seri, + di kiri untuk sel depan, + di kanan untuk sel belakang
for yc, plus_left in ((CY[0], True), (CY[1], False)):
    xs, xp = (HX1 - 2, HX0 + 2) if plus_left else (HX0 + 2, HX1 - 2)
    sgn = 1 if plus_left else -1   # arah dari ujung pegas ke dalam
    for k in range(4):
        x = xs - sgn * (0.6 + k * 1.1)
        cyl_x('Pegas holder', 'steel', H, x - 0.3, x + 0.3, yc, ZC, 4.2 - k * 0.5, seg=20)
    box('Pelat kontak +', 'steel', H, min(xp, xp + sgn * 0.6), max(xp, xp + sgn * 0.6), yc - 4, yc + 4, ZC - 4, ZC + 4)
# baut pengikat holder: 2 baut M3 x 8 kepala benam dari bawah skid plate, mur di lantai holder di sela sel
for x in (-22.0, 22.0):
    cyl_z('Mur M3 holder', 'chrome', H, x, YC, HZ0 + 1.5, HZ0 + 3.9, 3.1, seg=6)
    cyl_z('Baut M3 x 8 holder', 'chrome', H, x, YC, HZ0 - 2.0, HZ0 + 4.6, 1.5)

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

# strap velcro 16 mm melintang di atas kedua sel, lewat 2 celah skid plate
TOP = ZC + R
Pst = []; Ist = []
yF, yB = HY1 + 0.9, HY0 - 0.9
# profil strap (y, z): bawah skid plate depan, naik, melengkung di atas kedua sel, turun, kembali di bawah plate
A0 = 0.35
zA = ZC + (R + 0.9) * math.sin(A0)
prof = [(yF, 8.6), (yF, zA)] + [(CY[0] + (R + 0.9) * math.cos(A0 + k / 12 * (math.pi / 2 - A0)), ZC + (R + 0.9) * math.sin(A0 + k / 12 * (math.pi / 2 - A0))) for k in range(13)] \
     + [(CY[1] - (R + 0.9) * math.cos(math.pi / 2 - k / 12 * (math.pi / 2 - A0)), ZC + (R + 0.9) * math.sin(math.pi / 2 - k / 12 * (math.pi / 2 - A0))) for k in range(13)] \
     + [(yB, zA), (yB, 8.6), (yF, 8.6)]
for x in (-8.0, 8.0):
    for (y, z) in prof:
        Pst += [x, y, z]
n = len(prof)
for k in range(n - 1):
    Ist += [k, k + 1, n + k + 1, k, n + k + 1, n + k]
add('Strap velcro 16 mm', 'strap', S, Pst, Ist)
box('Gesper strap', 'buckle', S, -9.5, 9.5, YC - 2.2, YC + 2.2, TOP + 0.9, TOP + 2.7)

# kabel holder ke J1 PCB utama (keluar dari ujung kiri holder, lewat atas motor kiri)
for nm, mat, dx in (('Kabel holder +', 'wire_red', 0.0), ('Kabel holder -', 'wire_blk', 1.8)):
    pts = [[HX0 + 1.0, HY1 - 4 + dx, HZ0 + 19], [HX0 + 3, HY1 - 2 + dx, HZ0 + 23.5], [-26, -14 + dx, 31.5],
           [-12 + dx, -2, 31.5], [-2 + dx, 14, 31], [-1.2 + dx * 1.3, 24.5, 29.5], [-1.2 + dx * 1.3, 28.1, 26.4]]
    tube(nm, mat, 'kabel', pts)

d['meshes'] = meshes
json.dump(d, open(os.path.join(HERE, 'konsep-v19-model.json'), 'w', encoding='utf-8'), separators=(',', ':'))
print('ok', len(meshes))
