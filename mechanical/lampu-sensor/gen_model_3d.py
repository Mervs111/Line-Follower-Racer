"""Model 3D robot dengan lampu terpasang -> model.json (dibaca panduan.html). Sumbu dan satuan = gen_lampu_sensor.py.

Robot diambil dari ../cetak-x1/cetak-x1-model.json tanpa OLED dan board interface (tidak dipakai sejak 13/12); resistor
dan C1 PCB sensor digambar ulang dari pcb-sensor.json (rev D). Kabel dicek tidak menembus papan, sasis, atau satu sama lain.
Jalankan: py mechanical/lampu-sensor/gen_model_3d.py   (pustaka sama dengan gen_lampu_sensor.py)
"""
import base64, json, math, os
import numpy as np
import gen_lampu_sensor as L
H, M, CS = L.H, L.M, L.CS
MU = os.path.join(H, "..", "cetak-x1", "cetak-x1-model.json")
out = []
def b64(a): return base64.b64encode(a.tobytes()).decode()
def add(g, n, m, p, i, halus=True):
    p = np.round(np.asarray(p, float) * 100); assert abs(p).max() < 32767, n
    i = np.asarray(i).reshape(-1)
    out.append({"g": g, "n": n, "m": m, "s": int(halus), "w": 2 if len(p) < 65536 else 4, "p": b64(p.astype("<i2")), "i": b64(i.astype("<u2" if len(p) < 65536 else "<u4"))})
def addm(g, n, m, man, halus=False):
    q = man.to_mesh(); add(g, n, m, np.array(q.vert_properties)[:, :3], np.array(q.tri_verts), halus)

# ---------------- robot ----------------
rob = json.load(open(MU, encoding="utf-8")); mats = rob["mats"]; sasis = None
BUANG = {"alas", "iface", "oled"}; GANTI = {"Resistor SMD sensor", "Silkscreen sensor", "Silkscreen sensor bawah", "C 100 nF mux"}
for e in rob["meshes"]:
    if e["g"] in BUANG or e["n"] in GANTI: continue
    p = np.frombuffer(base64.b64decode(e["p"]), "<f4").reshape(-1, 3); i = np.frombuffer(base64.b64decode(e["i"]), "<u4")
    m = {"print": "badan", "print2": "badan"}.get(e["m"], e["m"])
    if e["n"] == "PCB sensor": m = "pcb_putih"
    add("robot", e["n"], m, p, i, e["g"] != "cetak" and e["n"] != "Baut + mur")
    if e["n"] == "Sasis": sasis = p
for r in sorted({p[0] for p in L.d["pad"] if p[0][0] in "RC"}):
    a, b = [p for p in L.d["pad"] if p[0] == r]
    dx, dy = b[3] - a[3], b[4] - a[4]; n = math.hypot(dx, dy); rot = math.degrees(math.atan2(dy, dx)); c = ((a[3] + b[3]) / 2, (a[4] + b[4]) / 2, 6.42)
    q = lambda w, h, z, x=0: M.cube((w, h, z)).translate((x - w / 2, -h / 2, 0)).rotate((0, 0, rot)).translate(c)
    addm("robot", r, "cap_smd" if r == "C1" else "resistor_smd", q(1.3, 1.25, .5))
    addm("robot", r + " ujung", "steel", q(.4, 1.25, .5, -.85) + q(.4, 1.25, .5, .85))

# ---------------- lampu ----------------
def tabung(P, r, n=14):                       # kabel: P titik-titik, ujung tertutup
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], [0.3, 0.2, 1.0]); u /= np.linalg.norm(u); V = []
    for p, t in zip(P, T):
        u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u)
        V += [p + r * (math.cos(k) * u + math.sin(k) * v) for k in np.arange(n) * 2 * math.pi / n]
    I = []
    for a in range(len(P) - 1):
        for k in range(n):
            q, w = a * n + k, a * n + (k + 1) % n; I += [q, w, w + n, q, w + n, q + n]
    for c, b, s in ((P[0], 0, 1), (P[-1], (len(P) - 1) * n, 0)):
        V.append(c); o = len(V) - 1
        for k in range(n): I += [o, b + (k + 1) % n, b + k] if s else [o, b + k, b + (k + 1) % n]
    return np.array(V), np.array(I)
def halus(P, k=10):                           # Catmull-Rom sentripetal sederhana
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; R = []
    for a, b, c, e in zip(P, P[1:], P[2:], P[3:]):
        for t in np.arange(k) / k: R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return R + [P[-2]]
def siku(P, r=.7, k=5):                       # kaki komponen: lurus dengan tekukan kecil
    P = [np.array(p, float) for p in P]; R = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b; q = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); s, e = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q
        R += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, k)]
    return R + [P[-1]]
def solid(P, r): return M.batch_hull([M.sphere(r, 10).translate(tuple(map(float, p))) for p in P]) if len(P) == 2 else sum((solid([a, b], r) for a, b in zip(P, P[1:])), M())

addm("lampu", "Dudukan cetak 3D", "dudukan", L.body)
TEPI = [(0, 0)] + [(1.5 * math.sin(t), 1.5 - 1.5 * math.cos(t)) for t in np.linspace(.15, math.pi / 2, 9)] + [(1.5, 4.3), (1.9, 4.3), (1.9, 5.3), (0, 5.3)]
LED = CS.even_odd([np.array(TEPI)]).revolve(40)
cahaya, plus, minus, kawat = [], [], [], {"plus": [], "min": []}
R5, RG = .55, .55                             # jari-jari kabel bersama
for i in range(12):
    tip, a, t, u = L.frame(i); x, y, nx, ny, _ = L.S[i]
    ex = t if np.linalg.det(np.column_stack([t, u, -a])) > 0 else -t
    addm("lampu", f"LED {i+1}", "led", L.place(LED, tip, ex, u, -a), True)
    n, kiri = np.array([nx, ny, 0]), np.array([-ny, nx, 0]); up = np.array([0, 0, 1.0])
    at = lambda o, s, z: np.array([x, y, 0]) + n * o + kiri * s + up * z
    dasar = lambda s: tip - a * L.LED_L + kiri * s
    o1 = (L.DIST + L.LED_L + 1.0) * L.CE; z1 = (L.DIST + L.LED_L + 1.0) * L.SE       # kaki keluar 1 mm lalu ditekuk
    pa = siku([dasar(1.27), at(o1, 1.27, z1), at(o1, 1.27, 14.75), at(9.0, 1.27, 14.75)])                 # panjang: ke belakang, ke resistor
    pk = siku([dasar(-1.27), at(o1, -1.27, z1), at(o1, -1.27, 13.95), at(16.2, -1.27, 13.95)])              # pendek: ke depan, ke kabel GND
    pr = siku([at(2.9, 1.27, 14.75), at(-1.2, 1.27, 14.75)])
    for nama, P in (("kaki panjang", pa), ("kaki pendek", pk), ("kaki resistor", pr)): add("lampu", nama, "kawat", *tabung(P, .25, 8))
    kawat["plus"] += [pa, pr]; kawat["min"].append(pk)
    prof = [(0, 0), (.9, 0), (1.15, .4), (1.15, 1.2), (.98, 1.5), (.98, 4.8), (1.15, 5.1), (1.15, 5.9), (.9, 6.3), (0, 6.3)]
    addm("lampu", "R 220 Ω", "res", L.place(CS.even_odd([np.array(prof)]).revolve(24), at(2.8, 1.27, 14.75), kiri, -up, n) if np.linalg.det(np.column_stack([kiri, -up, n])) > 0 else L.place(CS.even_odd([np.array(prof)]).revolve(24), at(2.8, 1.27, 14.75), kiri, up, n), True)
    for s, w, rr, m in ((5.35, .45, 1.18, "cin_merah"), (4.2, .45, 1.01, "cin_merah"), (3.2, .45, 1.01, "cin_coklat"), (.6, .4, 1.18, "cin_emas")):   # merah merah coklat emas
        P = [at(2.8 + s - w / 2, 1.27, 14.75), at(2.8 + s + w / 2, 1.27, 14.75)]; add("lampu", "cincin", m, *tabung(P, rr, 24))
    plus.append(at(-1.2, 1.27, 14.45)); minus.append(at(16.2, -1.27, 13.95))
    # kerucut cahaya (LED bening, setengah sudut 12,5 derajat) sampai lantai, dipotong papan
    h = 26; k = L.place(M.cylinder(h, 1.2 + h * math.tan(math.radians(12.5)), 1.2, 48).translate((0, 0, -h)), tip, ex, u, -a).trim_by_plane((0, 0, 1), .08) - L.papan
    addm("cahaya", f"cahaya {i+1}", "cahaya", max(k.decompose(), key=lambda q: q.volume()), True)
    cahaya.append([round(float(v), 2) for v in (x, y, nx, ny)])

J = {p[1]: (p[3], p[4]) for p in L.d["pad"] if p[0] == "J1"}
# kabel bersama lalu turun di ceruk antara lengan dan leher PCB, masuk ke J1 dari sisi bawah
JALUR_P = [(36.5, 109.5, 14.6), (27, 106.6, 11.5), (21.5, 104.5, 6.4), (15.5, 101.6, 3.75), (J["1"][0] + .9, J["1"][1] + .7, 3.8), (*J["1"], 4.5)]
JALUR_M = [(53.6, 116.5, 14.2), (49.5, 108.6, 14.2), (40, 103.8, 13), (28, 102, 9.5), (20, 99.8, 5.2), (14, 95.2, 3.75), (6.5, 94.6, 3.75), (J["3"][0] + .2, J["3"][1] - 1.1, 3.8), (*J["3"], 4.5)]
p5, pg = halus(plus + JALUR_P), halus(minus + JALUR_M)
add("lampu", "Kabel +5V", "wire_red", *tabung(p5, R5)); add("lampu", "Kabel GND", "wire_blu", *tabung(pg, RG))
for k, r in (("1", "wire_red"), ("3", "wire_blu")): addm("lampu", "Solder J1 pin " + k, "steel", M.cylinder(.9, .9, .35, 20).translate((*J[k], 3.95)))

# ---------------- cek ----------------
K5, KG = solid(p5, R5), solid(pg, RG)
tetap = {"papan": L.papan - M.cylinder(4, 1.2, 1.2, 20).translate((*J["1"], 4)) - M.cylinder(4, 1.2, 1.2, 20).translate((*J["3"], 4)), "dudukan": L.body, "komponen atas": L.komp}
bawah = M()
for s in L.S: bawah += M.cylinder(1.7, 2.6, 2.6, 16).translate((s[0], s[1], 3.1))
tetap["sensor QRE"] = bawah
for n, k in (("+5V", K5), ("GND", KG)):
    v = {m: round((k ^ b).volume(), 3) for m, b in tetap.items()}; print("kabel", n, "tabrakan", v, "terendah", round(k.bounding_box()[2], 2)); assert max(v.values()) < .01, v
    assert k.bounding_box()[2] > 2.8
dekat = lambda k, q: min(np.linalg.norm(sasis - p, axis=1).min() for p in k)
print("jarak titik sasis terdekat ke kabel: +5V %.1f, GND %.1f mm" % (dekat(p5, 0), dekat(pg, 0)))
A = sum((solid(P, .25) for P in kawat["plus"]), M()) + K5; B = sum((solid(P, .25) for P in kawat["min"]), M()) + KG
g = A.min_gap(B, 10); print("jarak terdekat kawat plus ke minus: %.2f mm" % g); assert g > .6

mats = {k: v for k, v in mats.items() if any(o["m"] == k for o in out)}
mats |= {"pcb_putih": ["#eeefe9", .45, 0], "badan": ["#3b4047", .7, 0], "dudukan": ["#f08024", .6, 0], "led": ["#fff6d8", .2, 0], "kawat": ["#d5d9dd", .3, .9], "res": ["#d9b98a", .6, 0],
         "cin_merah": ["#c0271f", .5, 0], "cin_coklat": ["#6b3a1a", .5, 0], "cin_emas": ["#c9a23a", .4, .6], "cahaya": ["#ffe38a", 1, 0]}
mats["wire_red"] = ["#d6262b", .5, 0]; mats["wire_blu"] = ["#2459c4", .5, 0]
titik = {"led": [round(float(v), 1) for v in L.frame(3)[0] + np.array([0, 0, 2.0])], "res": [round(float(v), 1) for v in (plus[6] * .5 + minus[6] * .5)],
         "dudukan": [L.S[0][0] - 5, L.S[0][1] + 3, 12.5], "kabel": [31, 107.6, 13], "pcb": [-9.5, 105, 6.4], "sorot": [L.S[2][0], L.S[2][1], 0]}
json.dump({"skala": .01, "mats": mats, "cahaya": cahaya, "titik": titik, "meshes": out}, open(os.path.join(H, "model.json"), "w"), separators=(",", ":"))
json.dump({"plus": [[round(float(v), 2) for v in p] for p in JALUR_P], "min": [[round(float(v), 2) for v in p] for p in JALUR_M]}, open(os.path.join(H, "kabel.json"), "w"))
print("model.json", os.path.getsize(os.path.join(H, "model.json")) // 1024, "KB,", len(out), "bagian")
