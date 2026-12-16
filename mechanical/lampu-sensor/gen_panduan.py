"""Membuat panduan.html (gambar berskala dari pcb-sensor.json + ukuran.json). Jalankan sesudah gen_lampu_sensor.py dan gen_model_3d.py (kabel.json)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "pcb-sensor.json"))); u = json.load(open(os.path.join(H, "ukuran.json"))); kb = json.load(open(os.path.join(H, "kabel.json")))
EL, DIST = u["EL"], u["DIST"]; CE, SE = math.cos(math.radians(EL)), math.sin(math.radians(EL))
P = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
def T(x, y, s, a="start", c="t", extra=""): return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" class="{c}" {extra}>{s}</text>'

# ---------------- tampak samping (potongan di S7), 20 px per mm ----------------
K = 20
def sx(h, z): return ((h + 12.5) * K, (17.5 - z) * K)
def w(s, v): return sx((DIST + s) * CE - v * SE, (DIST + s) * SE + v * CE)
def rect(h0, z0, h1, z1, c): a, b = sx(h0, z1); e, f = sx(h1, z0); return f'<rect x="{a:.1f}" y="{b:.1f}" width="{e-a:.1f}" height="{f-b:.1f}" class="{c}"/>'
tip = w(0, 0)
def lantai(el): hT, zT = DIST * CE, DIST * SE; return sx(hT - zT / math.tan(math.radians(el)), 0)
dome = [w(1.5 - 1.5 * math.cos(t), 1.5 * math.sin(t)) for t in [math.radians(a) for a in range(-90, 91, 10)]]
vb = -(((DIST + 1.3) * SE - 4.8) / CE); vb2 = -(((DIST + 4.3) * SE - 4.8) / CE); vt = ((11.8 - (DIST + 1.3) * SE) / CE); vt2 = ((11.8 - (DIST + 4.3) * SE) / CE)
wall = [w(1.3, max(vb, -3.3)), w(4.3, -3.3), w(4.3, vt2), w(1.3, vt)]
kaki = sx(16.2, 12.6)
samping = f'''<svg class="pas" viewBox="0 0 660 420" role="img" aria-label="Potongan samping: LED di depan PCB menyorot lantai tepat di bawah sensor, miring {EL:.0f} derajat">
<rect x="0" y="{sx(0,0)[1]:.1f}" width="660" height="70" class="lantai"/>
<polygon points="{P([tip, lantai(45), lantai(25)])}" class="cahaya"/>
{rect(-12.5,4.8,4.3,6.4,"pcb")}{rect(-1.8,3.1,1.8,4.8,"gelap")}{rect(-1.0,6.4,2.8,6.95,"gelap")}
{rect(-1.6,6.4,4.2,11.8,"kaki")}
<polygon points="{P(wall)}" class="dudukan"/>{rect(-3,11.8,16.8,13.3,"dudukan")}
<polyline points="{P([w(5.3,0.6), w(6.6,0.6), sx(14.6,14.6), sx(8.6,14.6)])}" class="kawat"/>
{rect(2.2,13.9,8.6,15.5,"res")}<polyline points="{P([sx(2.2,14.7), sx(-1.6,14.7)])}" class="kawat"/><circle cx="{sx(-1.6,14.7)[0]:.1f}" cy="{sx(-1.6,14.7)[1]:.1f}" r="6" class="plus"/>
<polygon points="{P(dome + [w(5.3,1.5), w(5.3,-1.5)])}" class="led"/><polygon points="{P([w(4.3,-1.9), w(5.3,-1.9), w(5.3,1.9), w(4.3,1.9)])}" class="led"/>
<line x1="{tip[0]:.1f}" y1="{tip[1]:.1f}" x2="{sx(0,0)[0]:.1f}" y2="{sx(0,0)[1]:.1f}" class="sinar"/>
<line x1="{sx(0,0)[0]:.1f}" y1="{sx(0,0)[1]:.1f}" x2="{sx(0,3)[0]:.1f}" y2="{sx(0,3)[1]:.1f}" class="sinar" marker-end="url(#pn)"/>
<defs><marker id="pn" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L8 4L0 8z" class="isisinar"/></marker></defs>
{T(16, sx(0,5.35)[1], "PCB sensor")}{T(sx(-2.3,0)[0], sx(0,3.6)[1], "sensor QRE", "end")}{T(16, sx(0,0)[1]+28, "lantai")}
{T(sx(-3.4,0)[0], sx(0,12.25)[1], "dudukan cetak 3D", "end")}{T(sx(-2.4,0)[0], sx(0,14.4)[1], "+5V", "end")}{T(sx(5.4,0)[0], sx(0,16.2)[1], "R 220 Ω", "middle")}
{T(sx(15.2,0)[0], sx(0,9.4)[1], "LED putih")}{T(sx(15.2,0)[0], sx(0,9.4)[1]+24, "3 mm")}{T(sx(7.6,0)[0], sx(0,2.4)[1], f"{EL:.0f}° dari lantai")}
{T(644, sx(0,0)[1]+28, "depan robot →", "end")}
</svg>'''

# ---------------- tampak atas, 7 px per mm ----------------
Q = 6.6
def ax(x, y): return (x + 57.6) * Q, (147.5 - y) * Q
S = sorted(d["sensor"], key=lambda s: s[1])
tips = u["tip"]; seg = []
bus5, busg = [], []
for i, (r, x, y, _) in enumerate(S):
    tx, ty, _z = tips[i]; n = math.hypot(tx - x, ty - y); nx, ny = (tx - x) / n, (ty - y) / n
    at = lambda o, s=0: ax(x + nx * o - ny * s, y + ny * o + nx * s)
    b5 = at(-1.2, 1.27); bg = at(16.2, -1.27); bus5.append(b5); busg.append(bg)
    seg.append(f'<polyline points="{P([at(14.2,1.27), at(9.2,1.27)])}" class="kawat"/><polygon points="{P([at(9.2,.35), at(9.2,2.2), at(2.8,2.2), at(2.8,.35)])}" class="res"/><polyline points="{P([at(2.8,1.27), b5])}" class="kawat"/>')
    seg.append(f'<polygon points="{P([at(9.0,-1.5) if False else at(9.0,-1.5), at(14.0,-1.5), at(14.0,1.5), at(9.0,1.5)])}" class="led" opacity=".85"/><polyline points="{P([at(14.2,-1.27), bg])}" class="kawat"/>')
    lx, ly = at(20); seg.append(T(lx, ly + 5, f"{i+1}", "middle", "k"))
j1 = {p[1]: ax(p[3], p[4]) for p in d["pad"] if p[0] == "J1"}
luar5 = [bus5[-1]] + [ax(*p[:2]) for p in kb["plus"]]; luarg = [busg[-1]] + [ax(*p[:2]) for p in kb["min"]]
atas = f'''<svg viewBox="0 0 760 462" role="img" aria-label="Tampak atas: dudukan mengikuti lengkung depan PCB sensor, 12 LED masing-masing di depan satu sensor, dua kabel ke J1">
<polygon points="{P([ax(*p) for p in d["tepi"]])}" class="pcb"/>
<polygon points="{P([ax(*p) for p in u["atap"]])}" class="dudukan tembus"/>
{"".join(f'<polygon points="{P([ax(*p) for p in k])}" class="kaki2"/>' for k in u["kaki_poligon"])}
{"".join(seg)}
<polyline points="{P(bus5)}" class="kplus"/><polyline points="{P(busg)}" class="kmin"/>
<polyline points="{P(luar5)}" class="kplus"/><polyline points="{P(luarg)}" class="kmin"/>
{"".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" class="{"plus" if k=="1" else "min" if k=="3" else "pin"}"/>' for k,(x,y) in j1.items())}
{T(ax(14,0)[0], ax(0,106.6)[1], "+5V")}{T(ax(22,0)[0], ax(0,95.8)[1], "GND")}
{T(ax(-15,0)[0], ax(0,97)[1], "J1 PCB sensor", "end")}{T(ax(0,0)[0], ax(0,108.6)[1], "PCB sensor", "middle")}
</svg>'''

# ---------------- titik solder, dilihat dari bawah (x dicerminkan), 9 px per mm ----------------
def bx(x, y): return 380 - x * 11, (113 - y) * 11
import itertools
luar = [p for p in d["tepi"]]
pins = "".join(f'<circle cx="{bx(p[3],p[4])[0]:.1f}" cy="{bx(p[3],p[4])[1]:.1f}" r="10" class="{"plus" if p[1]=="1" else "min" if p[1]=="3" else "pin"}"/>' for p in d["pad"] if p[0] == "J1")
p1, p3 = bx(8.75, 97.485), bx(3.75, 97.485)
h1, h2 = bx(-4.75, 85.55), bx(4.75, 85.55)
bawah = f'''<svg viewBox="0 0 760 370" role="img" aria-label="Sisi bawah PCB sensor dengan depan robot di atas: pin paling kiri +5V, pin ketiga dari kiri GND">
<defs><clipPath id="cb"><rect x="0" y="0" width="760" height="370"/></clipPath></defs>
<polygon points="{P([bx(*p) for p in luar])}" class="pcb" clip-path="url(#cb)"/>
<circle cx="{h1[0]:.1f}" cy="{h1[1]:.1f}" r="17" class="lubang"/><circle cx="{h2[0]:.1f}" cy="{h2[1]:.1f}" r="17" class="lubang"/>
<polyline points="{P([(p1[0],p1[1]), (p1[0]-60,p1[1]-34), (70,p1[1]-34)])}" class="kplus"/><polyline points="{P([(p3[0],p3[1]), (p3[0],p3[1]+42), (p3[0]-70,p3[1]+78), (70,p3[1]+78)])}" class="kmin"/>
{pins}
{T(60, p1[1]-29, "+5V", "end")}{T(60, p3[1]+83, "GND", "end")}
{T(p1[0], p1[1]+30, "1", "middle", "k")}{T(p3[0]+18, p3[1]+30, "3", "middle", "k")}{T(bx(-8.75,0)[0], p1[1]+30, "8", "middle", "k")}
{T(380, 34, "↑ depan robot (deret sensor)", "middle")}{T(h1[0]+92, h1[1]+6, "lubang baut")}
</svg>'''

# ---------------- rangkaian ----------------
def cab(x, n):
    return f'''<line x1="{x}" y1="70" x2="{x}" y2="104" class="kawat"/><rect x="{x-11}" y="104" width="22" height="62" class="res"/>
<line x1="{x}" y1="166" x2="{x}" y2="206" class="kawat"/><polygon points="{x-20},206 {x+20},206 {x},240" class="led"/><line x1="{x-20}" y1="241" x2="{x+20}" y2="241" class="kawat"/>
<line x1="{x}" y1="241" x2="{x}" y2="310" class="kawat"/><path d="M{x+25} 214l18 -14m-7 1l7 -1l-2 7M{x+25} 230l18 -14m-7 1l7 -1l-2 7" class="sinar2"/>
<circle cx="{x}" cy="70" r="4" class="plus"/><circle cx="{x}" cy="310" r="4" class="min"/>{T(x+20, 140, "220 Ω")}{T(x-27, 202, "+", "end")}{T(x-27, 252, "−", "end")}{T(x, 342, n, "middle", "k")}'''
rangkaian = f'''<svg viewBox="0 0 760 360" role="img" aria-label="Rangkaian: 12 cabang paralel, tiap cabang resistor 220 ohm seri dengan satu LED putih, antara +5V dan GND J1">
<rect x="14" y="44" width="128" height="292" class="kotak"/>{T(78, 180, "J1 PCB", "middle")}{T(78, 200, "sensor", "middle")}{T(78, 76, "pin 1: +5V", "middle")}{T(78, 316, "pin 3: GND", "middle")}
<line x1="142" y1="70" x2="700" y2="70" class="kplus"/><line x1="142" y1="310" x2="700" y2="310" class="kmin"/>
{cab(230,"LED 1")}{cab(360,"LED 2")}{cab(490,"LED 3")}{T(590,196,"…","middle","besar")}{cab(680,"LED 12")}
</svg>'''

html = open(os.path.join(H, "panduan-isi.html"), encoding="utf-8").read()
for k, v in (("SAMPING", samping), ("ATAS", atas), ("BAWAH", bawah), ("RANGKAIAN", rangkaian)): html = html.replace("{{" + k + "}}", v)
assert "{{" not in html
open(os.path.join(H, "panduan.html"), "w", encoding="utf-8", newline="\n").write(html); print(len(html))
