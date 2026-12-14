"""Membuat skematik PCB sensor THT (hardware/sensor-tht/sensor-tht.kicad_sch), KiCad 10.

12 pasang LED putih 3 mm + fototransistor PT204-6C, mux CD74HC4067M, dan konektor JST XH 8 ke PCB utama. Kontraknya
(ref, nilai, kaki -> net, footprint) ada di hardware/sensor-tht/SPEC.md. H1/H2 sengaja tidak digambar (board only).

Semua UUID dihitung dengan uuid5 dari kunci tetap (ref, kaki, koordinat), jadi skrip ini boleh dijalankan ulang kapan
saja: path simbol tetap sama dan kaitan footprint di PCB tidak putus.

Jalankan dari folder repo:
  py hardware/tools/gen_sch_sensor_tht.py [--paksa]   tulis skematik (--paksa: timpa walau isinya sudah berbeda)
  py hardware/tools/gen_sch_sensor_tht.py --harapan   tulis net-harapan.json, dibaca dari tabel SPEC.md saja
  py hardware/tools/gen_sch_sensor_tht.py --cek       ekspor netlist lalu bandingkan dengan net-harapan.json + SPEC.md
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kisym  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIR = os.path.join(ROOT, "hardware", "sensor-tht")
SCH = os.path.join(DIR, "sensor-tht.kicad_sch")
SPEC = os.path.join(DIR, "SPEC.md")
HARAPAN = os.path.join(DIR, "net-harapan.json")
PROJECT = "sensor-tht"
FP = "sensor-tht:"
POWER = {"+5V": "power:+5V", "+3V3": "power:+3V3", "GND": "power:GND"}
STUB = 2.54

NS = uuid.uuid5(uuid.NAMESPACE_URL, "ltm/hardware/sensor-tht")     # JANGAN diubah: semua UUID bergantung padanya
_terpakai = set()


def uid(*kunci):
    """UUID tetap dari kunci; kunci yang sama dua kali berarti ada benda dobel, jadi dianggap salah"""
    k = "|".join(str(x) for x in kunci)
    if k in _terpakai:
        raise SystemExit(f"kunci UUID dobel: {k}")
    _terpakai.add(k)
    return str(uuid.uuid5(NS, k))


def f(v):
    """angka koordinat tanpa nol berlebih"""
    s = f"{round(v, 4):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ============================== net-harapan.json (dari SPEC.md, tanpa melihat skematik) ==============================
def baca_spec():
    """tabel "Komponen dan net" -> ({ref.kaki: net | "NC"}, {ref: (nilai, footprint)})"""
    pin, komp = {}, {}

    def rentang(a, b):
        a, b = int(a), int(b)
        return list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))

    isi = open(SPEC, encoding="utf8").read().split("## Komponen dan net")[1].split("\n## ")[0]
    for baris in isi.splitlines():
        kol = [k.strip() for k in baris.strip().strip("|").split("|")]
        m = re.match(r"([A-Z]+)(\d+)(?:(?:\.\.|, )\1(\d+))?$", kol[0])
        if len(kol) != 4 or not m or "board only" in kol[2]:       # kepala tabel, atau H1/H2
            continue
        kaki = kol[2].replace("`", "")
        for i, n in enumerate(rentang(m.group(2), m.group(3) or m.group(2)), 1):
            ref = m.group(1) + str(n)
            komp[ref] = (kol[1], FP + kol[3].strip("`"))
            if "→" in kaki:                                        # bentuk "1 (K, ...) → GND; 2 (A) → LED_Ai"
                for p, net in re.findall(r"(\d+)(?: \([^)]*\))? → (\S+?)(?=;|,| |$)", kaki):
                    pin[f"{ref}.{p}"] = re.sub(r"^(S|LED_A)(?:i|\(i\))$", rf"\g<1>{i}", net)
                continue
            for b in kaki.split("; " if ";" in kaki else ", "):     # bentuk daftar kaki U1 dan J1
                if r := re.match(r"(\d+)\.\.(\d+) = I\d+\.\.I\d+ = S(\d+)\.\.S(\d+)$", b):
                    for p, s in zip(rentang(*r.group(1, 2)), rentang(*r.group(3, 4)), strict=True):
                        pin[f"{ref}.{p}"] = f"S{s}"
                elif r := re.match(r"([\d, ]+) NC$", b):
                    pin.update({f"{ref}.{p}": "NC" for p in r.group(1).split(", ")})
                elif r := re.match(r"(\d+) (?:\S+ )?(\S+)$", b):   # nama kaki opsional, mis. "1 COM MUX_SIG"
                    pin[f"{ref}.{r.group(1)}"] = r.group(2)
                else:
                    raise SystemExit(f"SPEC.md: tidak paham '{b}' di baris {kol[0]}")
    return pin, komp


def urut(s):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]


def tulis_harapan():
    nets = {}
    for k, net in baca_spec()[0].items():
        if net != "NC":
            nets.setdefault(net, []).append(k)
    baris = [f"  {json.dumps(n)}: {json.dumps(sorted(nets[n], key=urut))}" for n in sorted(nets, key=urut)]
    open(HARAPAN, "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join(baris) + "\n}\n")
    print(f"ditulis {HARAPAN}: {len(nets)} net, {sum(map(len, nets.values()))} kaki")


def cek():
    """bandingkan netlist skematik dengan net-harapan.json; nilai, footprint, dan kaki NC dengan SPEC.md"""
    with tempfile.TemporaryDirectory() as tmp:
        x = os.path.join(tmp, "net.xml")
        subprocess.run([kisym.KICAD_CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", x, SCH],
                       check=True, capture_output=True)
        akar = ET.parse(x).getroot()
    dapat, nc = {}, set()
    for n in akar.iter("net"):
        kaki = {f"{k.get('ref')}.{k.get('pin')}" for k in n.iter("node")}
        if n.get("name").startswith("unconnected-"):
            nc |= kaki
        else:
            dapat[n.get("name").lstrip("/")] = kaki                # label lokal di lembar akar: "/S1" = S1
    harap = {n: set(k) for n, k in json.load(open(HARAPAN, encoding="utf8")).items()}
    pin, komp = baca_spec()
    salah = [f"net {n}: harusnya {sorted(harap.get(n, []))}, dapat {sorted(dapat.get(n, []))}"
             for n in sorted(harap.keys() | dapat.keys()) if harap.get(n) != dapat.get(n)]
    if nc != {k for k, n in pin.items() if n == "NC"}:
        salah.append(f"kaki NC: {sorted(nc)}")
    ada = {c.get("ref"): (c.findtext("value"), c.findtext("footprint")) for c in akar.iter("comp")}
    salah += [f"komponen {r}: harusnya {komp.get(r)}, dapat {ada.get(r)}"
              for r in sorted(komp.keys() | ada.keys()) if komp.get(r) != ada.get(r)]
    print("\n".join(salah))
    print(f"{len(dapat)} net, {sum(map(len, dapat.values()))} kaki, {len(nc)} kaki NC, {len(ada)} komponen: "
          + ("IDENTIK" if not salah else f"{len(salah)} BEDA"))
    return not salah


if "--harapan" in sys.argv:
    tulis_harapan()
    sys.exit()
if "--cek" in sys.argv:
    sys.exit(0 if cek() else 1)

# ============================== MESIN GAMBAR ==============================
LIB = {}
PINS = {}                                                          # "ref.kaki" -> titik sambung di lembar
SYMS, POWERS, WIRES, JUNCS, LABELS, NCS, BLOCKS, TEXTS = [], [], [], [], [], [], [], []


def lib(lib_id):
    if lib_id not in LIB:
        LIB[lib_id] = kisym.load(lib_id)
    return LIB[lib_id]


def to_sch(X, Y, lx, ly, r=0):
    """titik library (Y ke atas, diputar r derajat berlawanan jarum jam) -> lembar (Y ke bawah)"""
    a = math.radians(r)
    return (round(X + lx * math.cos(a) - ly * math.sin(a), 4), round(Y - lx * math.sin(a) - ly * math.cos(a), 4))


def part(ref, lib_id, value, fp, x, y, r=0, teks=None):
    """teks = ((x, y, rata) ref, (x, y, rata) nilai) relatif ke titik tengah simbol; None = posisi bawaan library"""
    SYMS.append((ref, lib_id, value, fp, x, y, r, teks))
    for q in lib(lib_id)[1]:
        PINS[f"{ref}.{q['num']}"] = to_sch(x, y, q["x"], q["y"], r)


def wire(*titik):
    """garis patah lewat semua titik"""
    WIRES.extend(zip(titik, titik[1:]))


def power(net, at):
    """simbol daya tegak di titik at; net None = PWR_FLAG"""
    POWERS.append((POWER[net] if net else "power:PWR_FLAG", at))


def geser(p, dx=0.0, dy=0.0):
    return round(p[0] + dx, 4), round(p[1] + dy, 4)


def ke_daya(kaki, net, *lewat):
    """kabel dari kaki lewat titik-titik siku, simbol daya di ujungnya"""
    wire(PINS[kaki], *lewat)
    power(net, lewat[-1])


def ke_label(kaki, net, dx):
    ujung = geser(PINS[kaki], dx)
    wire(PINS[kaki], ujung)
    LABELS.append((net, ujung, 0 if dx > 0 else 180))


def cabang(atas, bawah, net):
    """kabel tegak dari kaki atas ke kaki bawah dengan cabang pendek ke kanan berlabel net"""
    a, b = PINS[atas], PINS[bawah]
    t = geser(a, 0, 3.81)
    wire(a, t, b)
    wire(t, geser(t, STUB))
    JUNCS.append(t)
    LABELS.append((net, geser(t, STUB), 0))


# ============================== ISI SKEMATIK ==============================
KANAN = ((2.54, -1.27, "left"), (2.54, 1.27, "left"))              # teks ref/nilai di kanan simbol tegak
X0, Y0, LEBAR, TINGGI, SELA = 17.78, 17.78, 60.96, 55.88, 2.54     # kisi 6 x 2 blok sensor
X_AKHIR = X0 + 6 * LEBAR + 5 * SELA

# ---- 12 BLOK SENSOR (kiri ke kanan = urutan di robot) ----
for i in range(1, 13):
    kol, brs = (i - 1) % 6, (i - 1) // 6
    bx, by = X0 + kol * (LEBAR + SELA), Y0 + brs * (TINGGI + SELA)
    BLOCKS.append((bx, by, bx + LEBAR, by + TINGGI, f"SENSOR {i}"))
    TEXTS.append((bx + LEBAR - 2.54, by + 5.08, f"S{i} = kanal I{i + 1}", "right"))
    # cabang LED: +5V, R 150, anoda, katoda, GND
    xl, xq = bx + 12.7, bx + 40.64
    part(f"R{i}", "Device:R", "150", FP + "R_P7.62_atas", xl, by + 21.59, teks=KANAN)
    part(f"D{i}", "Device:LED", "LED putih 3mm", FP + "LED_3mm_bawah", xl, by + 38.1, 90, teks=KANAN)
    ke_daya(f"R{i}.1", "+5V", geser(PINS[f"R{i}.1"], 0, -STUB))
    cabang(f"R{i}.2", f"D{i}.2", f"LED_A{i}")
    ke_daya(f"D{i}.1", "GND", geser(PINS[f"D{i}.1"], 0, 3.81))
    # cabang fototransistor: +3V3, pull-up 22k, kolektor, emitor, GND
    part(f"R{i + 12}", "Device:R", "22k", FP + "R_P10.16_atas", xq, by + 21.59, teks=KANAN)
    part(f"Q{i}", "Device:Q_Photo_NPN", "PT204-6C", FP + "PT_3mm_bawah", xq - 2.54, by + 38.1)
    ke_daya(f"R{i + 12}.1", "+3V3", geser(PINS[f"R{i + 12}.1"], 0, -STUB))
    cabang(f"R{i + 12}.2", f"Q{i}.1", f"S{i}")
    ke_daya(f"Q{i}.2", "GND", geser(PINS[f"Q{i}.2"], 0, 2.54))

# ---- MUX ----
Y1 = Y0 + 2 * TINGGI + SELA + 5.08                                 # tepi atas deret blok bawah
Y2 = Y1 + 93.98
XM, XJ = X0 + 2 * (LEBAR + SELA), X0 + 4 * (LEBAR + SELA)          # tepi kiri blok J1 dan blok daya
BLOCKS.append((X0, Y1, XM - SELA, Y2, "MUX 16 KANAL"))
part("U1", "74xx:CD74HC4067M", "CD74HC4067M", FP + "SOIC-24W_atas", X0 + 50.8, Y1 + 46.99)
for kaki, net in {"1": "MUX_SIG", "10": "MUX_S0", "11": "MUX_S1", "14": "MUX_S2", "13": "MUX_S3"}.items():
    ke_label(f"U1.{kaki}", net, -5.08)
for i, kaki in enumerate((7, 6, 5, 4, 3, 2, 23, 22, 21, 20, 19, 18), 1):       # S1..S12 = I2..I13
    ke_label(f"U1.{kaki}", f"S{i}", 5.08)
NCS += [PINS[f"U1.{k}"] for k in (8, 9, 16, 17)]                   # I1, I0, I15, I14
ke_daya("U1.24", "+3V3", geser(PINS["U1.24"], 0, -STUB))
ke_daya("U1.12", "GND", geser(PINS["U1.12"], 0, STUB))
ke_daya("U1.15", "GND", geser(PINS["U1.15"], -5.08), geser(PINS["U1.15"], -5.08, 15.24))
part("C1", "Device:C", "100n", FP + "C_P2.50_atas", X0 + 101.6, Y1 + 46.99, teks=((3.175, -1.27, "left"),
                                                                                (3.175, 1.27, "left")))
ke_daya("C1.1", "+3V3", geser(PINS["C1.1"], 0, -STUB))
ke_daya("C1.2", "GND", geser(PINS["C1.2"], 0, STUB))

# ---- KONEKTOR ----
BLOCKS.append((XM, Y1, XJ - SELA, Y2, "KONEKTOR KE PCB UTAMA"))
part("J1", "Connector:Conn_01x08_Socket", "JST XH 8", FP + "JST_XH_B8B_atas", XM + 73.66, Y1 + 46.99)
a = PINS["J1.1"]
ke_daya("J1.1", "+5V", geser(a, -7.62), geser(a, -7.62, -7.62))
ke_daya("J1.2", "+3V3", geser(a, -17.78, 2.54), geser(a, -17.78, -7.62))
ke_daya("J1.3", "GND", geser(a, -27.94, 5.08), geser(a, -27.94, 25.4))
for kaki, net in {"4": "MUX_S3", "5": "MUX_S2", "6": "MUX_S1", "7": "MUX_S0", "8": "MUX_SIG"}.items():
    ke_label(f"J1.{kaki}", net, -5.08)

# ---- PWR_FLAG: ketiga rel datang dari J1 (pasif), jadi ERC perlu diberi tahu sumbernya ----
BLOCKS.append((XJ, Y1, X_AKHIR, Y2, "PENANDA SUMBER DAYA (ERC)"))
for k, net in enumerate(("+5V", "+3V3", "GND")):
    p = (XJ + 45.72, Y1 + 25.4 + k * 22.86)
    wire(p, geser(p, 25.4))
    power(None, p)
    power(net, geser(p, 25.4))

# ---- CATATAN (berhenti sebelum kotak judul lembar) ----
BLOCKS.append((X0, Y2 + 5.08, 289.56, 284.48, "CATATAN"))
for k, t in enumerate((
        "1. LED dan fototransistor dipasang dari sisi bawah PCB (menghadap lantai), komponen lain di sisi atas.",
        "2. Kaki 1 = kaki pendek = sisi rata badan: katoda pada LED, kolektor pada PT204-6C.",
        "3. Gelap = angka ADC besar, karena S1..S12 ditarik ke +3V3 lewat 22k.",
        "4. Kanal I2..I13 dan urutan kaki J1 sama dengan PCB sensor lama (MUX_FIRST_CHANNEL tetap 2).",
        "5. Lubang M3 H1 dan H2 hanya ada di PCB (board only), tidak digambar di sini.")):
    TEXTS.append((X0 + 2.54, Y2 + 19.05 + k * 6.35, t, "left"))


# ============================== TULIS FILE ==============================
def eff(size=1.27, justify=None, hide=False, bold=False):
    return (f"(effects (font (size {size} {size}){' (bold yes)' if bold else ''})"
            f"{f' (justify {justify})' if justify else ''}{' (hide yes)' if hide else ''})")


def lib_prop(blk, name):
    """(nilai, x, y, rata) sebuah properti simbol library"""
    m = re.search(r'\(property "%s" ' % name, blk)
    if not m:
        return "", 0, 0, None
    b = kisym._block(blk, m.start())
    nilai, x, y = re.match(r'\(property "[^"]*" "((?:[^"\\]|\\.)*)"\s*\(at ([\d.\-]+) ([\d.\-]+)', b).groups()
    j = re.search(r"\(justify ([^)]*)\)", b)
    return nilai, float(x), float(y), j.group(1) if j else None


ROOT_UUID = uid("lembar")


def symbol(kunci, lib_id, ref, value, fp, X, Y, r=0, teks=None, hide_ref=False):
    blk, pins = lib(lib_id)
    if teks:
        pos = [(X + dx, Y + dy, j) for dx, dy, j in teks]
    else:
        pos = []
        for nama in ("Reference", "Value"):
            _, lx, ly, j = lib_prop(blk, nama)
            pos.append((*to_sch(X, Y, lx, ly, r), j))
    sudut = 90 if r in (90, 270) else 0                            # sudut teks ikut putaran simbol: 90 = mendatar lagi
    if r == 90:                                                    # pada putaran 90, KiCad membalik rata kiri/kanan
        pos = [(x, y, {"left": "right", "right": "left"}.get(j, j)) for x, y, j in pos]
    (rx, ry, rj), (vx, vy, vj) = pos
    s = [f'\t(symbol (lib_id "{lib_id}") (at {f(X)} {f(Y)} {f(r)}) (unit 1) (body_style 1)',
         '\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) (dnp no)',
         f'\t\t(uuid "{uid("simbol", kunci)}")',
         f'\t\t(property "Reference" "{ref}" (at {f(rx)} {f(ry)} {sudut}) {eff(justify=rj, hide=hide_ref)})',
         f'\t\t(property "Value" "{value}" (at {f(vx)} {f(vy)} {sudut}) {eff(justify=vj)})',
         f'\t\t(property "Footprint" "{fp}" (at {f(X)} {f(Y)} 0) {eff(hide=True)})']
    for nama in ("Datasheet", "Description"):
        s.append(f'\t\t(property "{nama}" "{lib_prop(blk, nama)[0]}" (at {f(X)} {f(Y)} 0) {eff(hide=True)})')
    s += [f'\t\t(pin "{q["num"]}" (uuid "{uid("kaki", kunci, q["num"])}"))' for q in pins]
    s.append(f'\t\t(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))\n\t)')
    return "\n".join(s)


def xy(p):
    return f"{f(p[0])} {f(p[1])}"


out = ['(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")',
       f'\t(uuid "{ROOT_UUID}")\n\t(paper "A3")',
       '\t(title_block\n\t\t(title "LFM - PCB sensor THT")\n\t\t(date "2026-12-14")\n\t\t(rev "A")\n'
       '\t\t(company "P01 Kel.5 PjBL DTEO FV ITS")\n'
       '\t\t(comment 1 "12 LED putih 3 mm + PT204-6C, mux CD74HC4067M")\n'
       '\t\t(comment 2 "Acuan: hardware/sensor-tht/SPEC.md")\n'
       '\t\t(comment 3 "Dibuat oleh hardware/tools/gen_sch_sensor_tht.py")\n\t)']
dipakai = sorted({s[1] for s in SYMS} | {p[0] for p in POWERS})
out.append("\t(lib_symbols\n" + "\n".join(lib(u)[0] for u in dipakai) + "\n\t)")

for x0, y0, x1, y1, judul in BLOCKS:
    out.append(f'\t(rectangle (start {f(x0)} {f(y0)}) (end {f(x1)} {f(y1)}) (stroke (width 0.254) (type dash)) '
               f'(fill (type none)) (uuid "{uid("kotak", judul)}"))')
    out.append(f'\t(text "{judul}" (exclude_from_sim no) (at {f(x0 + 2.54)} {f(y0 + 5.08)} 0) '
               f'{eff(2.0, "left", bold=True)} (uuid "{uid("judul", judul)}"))')
for x, y, t, rata in TEXTS:
    out.append(f'\t(text "{t}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) {eff(1.27 if rata == "right" else 1.8, rata)} '
               f'(uuid "{uid("teks", t)}"))')

for ref, lib_id, value, fp, x, y, r, teks in SYMS:
    out.append(symbol(ref, lib_id, ref, value, fp, x, y, r, teks))
n = {"#PWR": 0, "#FLG": 0}
for lib_id, at in POWERS:
    awal = "#FLG" if lib_id == "power:PWR_FLAG" else "#PWR"
    n[awal] += 1
    out.append(symbol(f"{lib_id}@{xy(at)}", lib_id, f"{awal}{n[awal]:03d}", lib_id.split(":")[1], "", *at, hide_ref=True))

for a, b in WIRES:
    out.append(f'\t(wire (pts (xy {xy(a)}) (xy {xy(b)})) (stroke (width 0) (type default)) '
               f'(uuid "{uid("kabel", xy(a), xy(b))}"))')
for p in JUNCS:
    out.append(f'\t(junction (at {xy(p)}) (diameter 0) (color 0 0 0 0) (uuid "{uid("simpul", xy(p))}"))')
for p in NCS:
    out.append(f'\t(no_connect (at {xy(p)}) (uuid "{uid("nc", xy(p))}"))')
for net, p, ang in LABELS:
    out.append(f'\t(label "{net}" (at {xy(p)} {ang}) {eff(justify="left bottom" if ang == 0 else "right bottom")} '
               f'(uuid "{uid("label", net, xy(p))}"))')
out.append('\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
baru = "\n".join(out)

lama = open(SCH, encoding="utf8").read() if os.path.exists(SCH) else ""
if lama == baru:
    print("skematik sudah sama persis, tidak ada yang ditulis")
elif "(lib_id" in lama and "--paksa" not in sys.argv:
    raise SystemExit("skematik di disk berbeda dari hasil skrip (mungkin sudah disunting di KiCad); "
                     "pakai --paksa kalau memang mau ditimpa")
else:
    open(SCH, "w", encoding="utf8", newline="\n").write(baru)
    print(f"ditulis {SCH}: {len(SYMS)} komponen, {len(LABELS)} label, {len(WIRES)} kabel, {len(NCS)} NC")
