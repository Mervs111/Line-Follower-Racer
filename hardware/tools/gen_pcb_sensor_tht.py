"""Layout PCB sensor THT (14/12/2026): 12 LED 3 mm + 12 fototransistor 3 mm di busur landai 120 mm, dicetak TANPA PTH.

Semua koordinat dihitung di sini, tanpa autorouter: semua jalur di F.Cu tanpa persilangan, B.Cu hanya 8 jalur dari J1
ke 8 via kawat. Spesifikasi: hardware/sensor-tht/SPEC.md.

Dijalankan dengan python KiCad (modul pcbnew):
  "$KPY" hardware/tools/gen_pcb_sensor_tht.py pustaka                    # tulis sensor-tht.pretty
  "$KPY" hardware/tools/gen_pcb_sensor_tht.py proyek                     # tulis .kicad_pro, .kicad_dru, fp-lib-table
  "$KPY" hardware/tools/gen_pcb_sensor_tht.py tata <netlist.net> <out.kicad_pcb>

Koordinat: x = x robot (+ kanan, dilihat dari atas), Y = Y KiCad (ke bawah). KiCad X = 200 + x.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
PROYEK = HW + "/sensor-tht"
LIB = PROYEK + "/sensor-tht.pretty"
FP_SHARE = "C:/Program Files/KiCad/10.0/share/kicad/footprints"

# ---------------------------------------------------------------- geometri
Y0 = 40.0                                         # garis tengah rel +5V di x = 0
R_BUSUR = 122.16
XS = [-52.8 + 9.6 * i for i in range(12)]         # S1..S12
V_3V3, V_GND = 2.4, 4.9                           # rel +3V3 dan GND di belakang rel +5V
V_LED, V_PT = 8.0, 13.4
U_RL, U_RP = 3.2, -3.6                            # R LED (kanan) dan R pull-up (kiri) terhadap sensornya
P_KAKI = 1.27                                     # setengah jarak kaki LED / fototransistor
X_TEPI, Y_BLK = 59.8, 71.8                        # tepi samping dan tepi belakang pita
X_TGK, Y_TGK, X_TAB, Y_TAB = 14.0, 87.0, 9.0, 100.5
X_GND, Y_GND = 58.4, 70.4                         # jalur GND yang memutar di ujung dan tepi belakang
U1 = (0.0, 68.2)
J1 = (8.75, 83.065)                               # kaki 1, sama dengan PCB lama
C1 = (3.2, 58.9)                                  # kaki 1 (+3V3); kaki 2 (GND) di x 0,7
LUBANG = [(-4.75, 95.0), (4.75, 95.0)]
VIA = {"GND": (8.0, 78.0), "MUX_S3": (4.2, 78.0), "MUX_S2": (0.6, 78.0), "MUX_S1": (-7.2, 78.0),
       "MUX_S0": (-10.2, 78.0), "MUX_SIG": (-3.0, 59.0)}      # +5V dan +3V3 di rel (lihat jalur())
W_REL, W_SIG, W_KECIL = 1.0, 0.8, 0.6             # rel daya, sinyal, sinyal ke kaki mux (pitch 1,27)
CLR, CLR_POUR = 0.6, 0.8
VIA_D, VIA_DRILL = 1.8, 0.8


def s(x):
    return R_BUSUR - math.sqrt(R_BUSUR ** 2 - x * x)


def pin_u1(n):
    """posisi kaki SOIC-24W (kaki 1 depan kiri)"""
    if n <= 12:
        return (U1[0] - 4.65, U1[1] - 6.985 + 1.27 * (n - 1))
    return (U1[0] + 4.65, U1[1] + 6.985 - 1.27 * (n - 13))


def titik(i):
    """semua titik pad sensor ke-i (0..11)"""
    x = XS[i]
    xl, xr = x + U_RL, x + U_RP
    return dict(K=(x - P_KAKI, Y0 + s(x) + V_LED), A=(x + P_KAKI, Y0 + s(x) + V_LED),
                E=(x - P_KAKI, Y0 + s(x) + V_PT), C=(x + P_KAKI, Y0 + s(x) + V_PT),
                RL1=(xl, Y0 + s(xl)), RL2=(xl, Y0 + s(xl) + 7.62),
                RP1=(xr, Y0 + s(xr) + V_3V3), RP2=(xr, Y0 + s(xr) + V_3V3 + 10.16))


def jalur():
    """daftar (net, lapis, lebar, [titik...]) dan daftar via (net, titik)"""
    T, V = [], []
    sens = [titik(i) for i in range(12)]

    def rel(net, v, xs):
        """jalur mengikuti busur lewat semua xs (disisipi titik supaya halus)"""
        xs = sorted(set(round(x, 4) for x in xs))
        pts = [xs[0]]
        for a, b in zip(xs, xs[1:]):
            n = max(1, int(math.ceil((b - a) / 3.5)))
            pts += [a + (b - a) * k / n for k in range(1, n + 1)]
        T.append((net, "F", W_REL, [(x, Y0 + s(x) + v) for x in pts]))

    v5, v3 = (XS[6], Y0 + s(XS[6])), (XS[5], Y0 + s(XS[5]) + V_3V3)
    x3 = 0.2                                      # cabang +3V3 ke mux, di celah antara sensor 6 dan 7
    rel("+5V", 0.0, [t["RL1"][0] for t in sens] + [v5[0]])
    rel("+3V3", V_3V3, [t["RP1"][0] for t in sens] + [v3[0], x3])
    rel("GND", V_GND, [-X_GND] + [t["K"][0] for t in sens[:6]])
    rel("GND", V_GND, [t["K"][0] for t in sens[6:]] + [X_GND])

    for i, t in enumerate(sens):
        n = i + 1
        T.append(("GND", "F", W_SIG, [(t["K"][0], Y0 + s(t["K"][0]) + V_GND), t["K"], t["E"]]))
        T.append((f"/LED_A{n}", "F", W_SIG, [t["A"], t["RL2"]]))
        ye = t["E"][1]
        # pull-up memutar di belakang emitor ke kolektor
        T.append((f"/S{n}", "F", W_SIG, [t["RP2"], (t["RP2"][0], ye + 0.8), (t["RP2"][0] + 1.3, ye + 2.1),
                                         (t["C"][0] - 1.3, ye + 2.1), (t["C"][0], ye + 0.8), t["C"]]))

    # S1..S5 dan S8..S12: turun lurus, menyusuri lajur berjarak 1,5 mm, menyempit ke kaki mux berjarak 1,27 mm
    for i in (0, 1, 2, 3, 4, 7, 8, 9, 10, 11):
        n, t = i + 1, sens[i]
        kiri = i < 6
        k = i if kiri else 11 - i                 # 0 = sensor paling luar
        pin = pin_u1(7 - k if kiri else 18 + k)
        yl = 68.5 - 1.5 * k                       # lajur
        sg = -1 if kiri else 1
        xe = t["RP2"][0] if kiri else t["C"][0]
        ya = t["RP2"][1] if kiri else t["C"][1]
        c = min(1.2, abs(yl - ya) * 0.5)
        T.append((f"/S{n}", "F", W_SIG, [(xe, ya), (xe, yl - c), (xe - sg * c, yl), (sg * 13.5, yl)]))
        T.append((f"/S{n}", "F", W_KECIL, [(sg * 13.5, yl), (sg * 8.0, pin[1]), pin]))
    # S6 dan S7 tepat di depan mux
    ye = sens[5]["E"][1]
    p2, p23 = pin_u1(2), pin_u1(23)
    T.append(("/S6", "F", W_SIG, [(-6.7, ye + 2.1), (-6.7, 60.6)]))
    T.append(("/S6", "F", W_KECIL, [(-6.7, 60.6), (-6.7, p2[1] - 0.6), (-6.1, p2[1]), p2]))
    c7 = sens[6]["C"]
    T.append(("/S7", "F", W_SIG, [c7, (c7[0], c7[1] + 1.8), (6.7, c7[1] + 1.8 + 6.7 - c7[0]), (6.7, 60.6)]))
    T.append(("/S7", "F", W_KECIL, [(6.7, 60.6), (6.7, p23[1] - 0.6), (6.1, p23[1]), p23]))

    # +3V3 ke C1 dan kaki 24
    p24 = pin_u1(24)
    T.append(("+3V3", "F", W_SIG, [(x3, Y0 + s(x3) + V_3V3), (x3, 48.9), (-0.6, 50.2), (-0.6, 56.1), (0.3, 57.0),
                                   (2.5, 57.0), (3.2, 57.7), C1, (3.2, 59.9)]))
    T.append(("+3V3", "F", W_KECIL, [(3.2, 59.9), (4.515, p24[1]), p24]))
    # GND: memutar di kedua ujung, tepi belakang, tangkai; kaki 12 dan 15 mux, C1 lewat bawah badan IC
    yg = 80.5
    for sg in (-1, 1):
        T.append(("GND", "F", W_REL, [(sg * X_GND, Y0 + s(X_GND) + V_GND), (sg * X_GND, Y_GND - 1.5),
                                      (sg * (X_GND - 1.5), Y_GND), (sg * 13.6, Y_GND), (sg * 12.6, Y_GND + 1.0),
                                      (sg * 12.6, yg - 1.0), (sg * 11.6, yg), (0.0, yg)]))
    p12, p15 = pin_u1(12), pin_u1(15)
    T.append(("GND", "F", W_SIG, [(p12[0], p12[1] + 0.3), (p12[0], yg)]))
    T.append(("GND", "F", W_KECIL, [p12, (-1.6, p12[1]), (-0.4, p12[1] - 1.2), (-0.4, 60.8), (0.7, 59.7),
                                    (C1[0] - 2.5, C1[1])]))
    T.append(("GND", "F", W_KECIL, [p15, (7.2, p15[1]), (8.0, p15[1] + 0.8)]))
    T.append(("GND", "F", W_REL, [(8.0, p15[1] + 0.8), VIA["GND"], (8.0, yg)]))
    # select + COM
    p = {n: pin_u1(n) for n in (1, 10, 11, 13, 14)}
    T.append(("/MUX_SIG", "F", W_KECIL, [p[1], (-3.7, p[1][1]), (-3.0, p[1][1] - 0.7), VIA["MUX_SIG"]]))
    T.append(("/MUX_S0", "F", W_KECIL, [p[10], (-9.4, p[10][1]), (-10.2, p[10][1] + 0.8), VIA["MUX_S0"]]))
    T.append(("/MUX_S1", "F", W_KECIL, [p[11], (-6.5, p[11][1]), (-7.2, p[11][1] + 0.7), VIA["MUX_S1"]]))
    T.append(("/MUX_S2", "F", W_KECIL, [VIA["MUX_S2"], (0.6, 76.4), (1.6, 75.4), (1.6, 74.915), (2.6, p[14][1]), p[14]]))
    T.append(("/MUX_S3", "F", W_KECIL, [VIA["MUX_S3"], (4.2, 76.7), (4.65, 76.25), p[13]]))

    # B.Cu: 8 jalur dari kaki J1 ke 8 via
    j = {n: (J1[0] - 2.5 * (n - 1), J1[1]) for n in range(1, 9)}
    yv = 78.0
    # zigzag di antara kaki resistor: jarak 0,6 dari pad walau pad itu hanya ada di sisi atas
    T.append(("+5V", "B", W_SIG, [j[1], (10.0, j[1][1]), (12.3, 80.8), (12.3, 59.3), (8.6, 55.6), (8.6, 50.8),
                                  (9.9, 49.5), (9.9, 45.5), (v5[0] + 1.2, v5[1] + 1.2), v5]))
    T.append(("+3V3", "B", W_SIG, [j[2], (j[2][0], 82.05), (7.6, 80.7), (9.2, 80.7), (10.4, 79.5), (10.4, 71.4),
                                   (-1.1, 59.9), (-1.1, 55.4), (-0.7, 55.0), (-0.7, 51.0), (0.3, 50.0), (0.3, 45.4),
                                   (-2.6, 42.5), v3]))
    T.append(("GND", "B", W_SIG, [j[3], (j[3][0], 81.2), (6.95, 78.0), VIA["GND"]]))
    T.append(("/MUX_S3", "B", W_SIG, [j[4], (j[4][0], 80.95), VIA["MUX_S3"]]))
    T.append(("/MUX_S2", "B", W_SIG, [j[5], (j[5][0], 79.85), VIA["MUX_S2"]]))
    T.append(("/MUX_S1", "B", W_SIG, [j[6], (j[6][0], 81.45), VIA["MUX_S1"]]))
    T.append(("/MUX_S0", "B", W_SIG, [j[7], (j[7][0], 81.95), VIA["MUX_S0"]]))
    T.append(("/MUX_SIG", "B", W_SIG, [j[8], (-12.2, j[8][1] - 3.45), (-12.2, 68.6), VIA["MUX_SIG"]]))

    V += [("+5V", v5), ("+3V3", v3)] + [(n if n == "GND" else "/" + n, VIA[n]) for n in VIA]
    return T, V


# ---------------------------------------------------------------- pustaka footprint
def _teks(kind, txt, x, y, layer, size=0.8, rot=0, hide=False):
    return (f'\t(property "{kind}" "{txt}" (at {x} {y} {rot}) (layer "{layer}")' + (" (hide yes)" if hide else "") +
            f'\n\t\t(effects (font (size {size} {size}) (thickness {0.15 if size < 1 else 0.2}))))\n')


def _garis(a, b, layer, w=0.12):
    return (f'\t(fp_line (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
            f'(stroke (width {w}) (type solid)) (layer "{layer}"))\n')


def _busur(a, m, b, layer, w=0.12):
    return (f'\t(fp_arc (start {a[0]:.3f} {a[1]:.3f}) (mid {m[0]:.3f} {m[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
            f'(stroke (width {w}) (type solid)) (layer "{layer}"))\n')


def _kotak(a, b, layer, w=0.12):
    return (f'\t(fp_rect (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {w}) (type solid)) (fill no) '
            f'(layer "{layer}"))\n')


def _pad(no, x, y, w, h, drill, lapis, kotak):
    """pad THT tanpa PTH: cincin tembaga hanya di sisi yang ada jalurnya ("remove unused layers"). Pad yang lapisnya
    ditulis satu sisi saja tidak bisa dipakai: KiCad 10 menambahkan sisi sebaliknya lagi saat papan dimuat. `lapis`
    = sisi solder (bukaan mask); sambungan per sisi dijamin skrip cek_tanpa_pth_sensor.py."""
    bentuk = "rect" if kotak else "oval"
    return (f'\t(pad "{no}" thru_hole {bentuk} (at {x} {y}) (size {w} {h}) (drill {drill}) '
            f'(layers "*.Cu" "{lapis}.Mask") (remove_unused_layers yes) (keep_end_layers no))\n')


def _bungkus(nama, descr, isi, attr="through_hole"):
    return (f'(footprint "{nama}"\n\t(version 20260206)\n\t(generator "gen_pcb_sensor_tht")\n\t(layer "F.Cu")\n'
            f'\t(descr "{descr}")\n\t(attr {attr})\n{isi}\t(embedded_fonts no)\n)\n')


def pustaka():
    os.makedirs(LIB, exist_ok=True)
    fp = {}

    def bulat(nama, descr):
        """LED / fototransistor 3 mm: badan di sisi komponen, tembaga pad di sisi SEBERANG badan. Kaki 1 = kaki pendek
        = sisi rata = pad KOTAK."""
        r, f = 2.0, 1.55                          # flange Ø4,0; sisi rata 1,55 dari tengah
        h = math.sqrt(r * r - f * f)
        isi = _teks("Reference", "REF**", 0, -3.0, "F.SilkS") + _teks("Value", nama, 0, 3.0, "F.Fab")
        for lay, w in (("F.Fab", 0.1), ("F.SilkS", 0.2)):
            isi += _busur((-f, h), (r, 0), (-f, -h), lay, w) + _garis((-f, -h), (-f, h), lay, w)
        isi += f'\t(fp_circle (center 0 0) (end 2.15 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n'
        isi += _pad(1, -P_KAKI, 0, 1.7, 2.2, 0.9, "B", True) + _pad(2, P_KAKI, 0, 1.7, 2.2, 0.9, "B", False)
        return _bungkus(nama, descr, isi)

    fp["LED_3mm_bawah"] = bulat("LED_3mm_bawah", "LED 3 mm, badan di sisi bawah, disolder di sisi atas; 1 = katoda "
                                "(kaki pendek, sisi rata, pad kotak)")
    fp["PT_3mm_bawah"] = bulat("PT_3mm_bawah", "Fototransistor 3 mm, badan di sisi bawah, disolder di sisi atas; "
                               "1 = kolektor (kaki pendek, sisi rata, pad kotak), 2 = emitor")

    def resistor(nama, pitch):
        a, b = pitch / 2 - 3.15, pitch / 2 + 3.15
        isi = _teks("Reference", "REF**", pitch / 2, 0, "F.SilkS") + _teks("Value", nama, pitch / 2, 2.1, "F.Fab")
        isi += _garis((a, -1.0), (b - 0.6, -1.0), "F.SilkS") + _garis((a, 1.0), (b - 0.6, 1.0), "F.SilkS")
        isi += _kotak((round(a, 3), -1.25), (round(b, 3), 1.25), "F.Fab", 0.1)
        isi += _kotak((-1.2, -1.35), (pitch + 1.2, 1.35), "F.CrtYd", 0.05)
        isi += _pad(1, 0, 0, 2.2, 1.6, 0.8, "F", False) + _pad(2, pitch, 0, 2.2, 1.6, 0.8, "F", False)
        return _bungkus(nama, f"Resistor aksial 1/4 W rebah, kaki {pitch} mm, disolder di sisi atas (tanpa PTH)", isi)

    fp["R_P7.62_atas"], fp["R_P10.16_atas"] = resistor("R_P7.62_atas", 7.62), resistor("R_P10.16_atas", 10.16)

    isi = _teks("Reference", "REF**", 1.25, -1.9, "F.SilkS") + _teks("Value", "C_P2.50_atas", 1.25, 2.2, "F.Fab")
    for lay, w in (("F.SilkS", 0.12), ("F.Fab", 0.1)):
        isi += _kotak((-1.25, -1.2), (3.75, 1.2), lay, w)
    isi += _kotak((-1.35, -1.3), (3.85, 1.3), "F.CrtYd", 0.05)
    isi += _pad(1, 0, 0, 1.6, 1.6, 0.8, "F", False) + _pad(2, 2.5, 0, 1.6, 1.6, 0.8, "F", False)
    fp["C_P2.50_atas"] = _bungkus("C_P2.50_atas", "Kapasitor keramik 100 nF kaki 2,5 mm, disolder di sisi atas", isi)

    def salin(lib, asal, nama, ubah=lambda t: t):
        t = open(f"{FP_SHARE}/{lib}.pretty/{asal}.kicad_mod", encoding="utf-8").read()
        t = t.replace(f'(footprint "{asal}"', f'(footprint "{nama}"', 1)
        fp[nama] = ubah(t)

    def pad_xh(t):
        """kaki XH disolder di B.Cu (badan menutup sisi atas), pad 1,8 x 2,6; lubang 0,95 -> 1,0 (diagonal kaki 0,9)"""
        t, n = re.subn(r'\(size 1\.7 1\.95\)(\s*)\(drill 0\.95\)', r"(size 1.8 2.6)\1(drill 1.0)", t)
        t, m = re.subn(r'\(layers "\*\.Cu" "\*\.Mask"\)(\s*\(remove_unused_layers no\))?',
                       '(layers "*.Cu" "B.Mask") (remove_unused_layers yes) (keep_end_layers no)', t)
        assert n == 8 and m == 8, (n, m)
        return t

    salin("Connector_JST", "JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical", "JST_XH_B8B_atas", pad_xh)
    salin("Package_SO", "SOIC-24W_7.5x15.4mm_P1.27mm", "SOIC-24W_atas")
    # cincin tembaga 5,6 tanpa net: di PDF hitam-putih lubangnya jadi terlihat (tanpa cincin tercetak bulatan hitam penuh)
    def cincin(t):
        t, n = re.subn(r'\(size 3\.2 3\.2\)', "(size 5.6 5.6)", t)
        assert n == 1, n
        return t

    salin("MountingHole", "MountingHole_3.2mm_M3", "Lubang_M3", cincin)
    for nama, t in fp.items():
        open(f"{LIB}/{nama}.kicad_mod", "w", encoding="utf-8", newline="\n").write(t)
    print(len(fp), "footprint ->", LIB)


# ---------------------------------------------------------------- berkas proyek
def proyek():
    d = json.load(open(HW + "/sensor-garis/sensor-garis.kicad_pro", encoding="utf-8"))
    d["meta"]["filename"] = "sensor-tht.kicad_pro"
    r = d["board"]["design_settings"]["rules"]
    r.update(min_clearance=CLR, min_connection=0.5, min_copper_edge_clearance=0.5, min_hole_clearance=0.4,
             min_hole_to_hole=0.6, min_resolved_spokes=1, min_through_hole_diameter=0.8, min_track_width=0.6,
             min_via_annular_width=0.35, min_via_diameter=VIA_D)
    d["board"]["design_settings"]["drc_exclusions"] = []
    d["board"]["design_settings"]["track_widths"] = [0.0, 0.6, 0.8, 1.0]
    d["board"]["design_settings"]["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0},
                                                       {"diameter": VIA_D, "drill": VIA_DRILL}]
    for c in d["net_settings"]["classes"]:
        c.update(clearance=CLR, track_width=W_REL if c["name"] == "Power" else W_SIG, via_diameter=VIA_D,
                 via_drill=VIA_DRILL)
    if "sheets" in d:
        d["sheets"] = []
    json.dump(d, open(PROYEK + "/sensor-tht.kicad_pro", "w", encoding="utf-8", newline="\n"), indent=2)
    open(PROYEK + "/sensor-tht.kicad_dru", "w", encoding="utf-8", newline="\n").write(
        '(version 1)\n\n# via = kawat yang disolder di atas dan bawah: tidak boleh tertutup badan komponen\n'
        '(rule "via_di_bawah_badan"\n\t(constraint disallow via)\n'
        "\t(condition \"A.intersectsCourtyard('U1') || A.intersectsCourtyard('J1') || A.intersectsCourtyard('C1')\"))\n")
    open(PROYEK + "/fp-lib-table", "w", encoding="utf-8", newline="\n").write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "sensor-tht")(type "KiCad")(uri "${KIPRJMOD}/sensor-tht.pretty")'
        '(options "")(descr "Footprint PCB sensor THT tanpa PTH"))\n)\n')
    print("proyek ->", PROYEK)


# ---------------------------------------------------------------- papan
def tata(netfile, out):
    import pcbnew
    import gen_pcb_utama_v17 as gu                # fungsi outline + pembaca netlist
    mm = pcbnew.FromMM

    def P(x, y):
        return pcbnew.VECTOR2I(mm(200.0 + x), mm(y))

    comps, nets = gu.read_netlist(netfile)
    ket = {gu.val(c, "ref"): gu.val(gu.find(c, "libsource")[0], "description") for c in
           gu.find(gu.find(gu.sexpr(open(netfile, encoding="utf-8").read()), "components")[0], "comp")}
    b = pcbnew.BOARD()
    b.SetFileName(out)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.SetAuxOrigin(P(0, Y0)); ds.SetGridOrigin(P(0, Y0))
    tb = b.GetTitleBlock()
    tb.SetTitle("LFM - PCB sensor THT"); tb.SetRevision("A"); tb.SetDate("2026-12-14")
    tb.SetCompany("P01 Kel.5 PjBL"); tb.SetComment(0, "Tanpa PTH, 8 via kawat (semua untuk J1)")

    netobj = {}

    def net(nama):
        if nama not in netobj:
            netobj[nama] = pcbnew.NETINFO_ITEM(b, nama); b.Add(netobj[nama])
        return netobj[nama]

    # posisi: ref -> (x, Y, sudut, balik)
    pos = {"U1": (*U1, 0, False), "J1": (*J1, 180, False), "C1": (*C1, 180, False)}
    for i in range(12):
        t, x = titik(i), XS[i]
        pos[f"D{i + 1}"] = (x, t["K"][1], 0, True)         # katoda (pad 1) di kiri dilihat dari atas
        pos[f"Q{i + 1}"] = (x, t["E"][1], 180, True)       # kolektor (pad 1) di kanan dilihat dari atas
        pos[f"R{i + 1}"] = (*t["RL1"], 270, False)         # pad 1 (+5V) di depan
        pos[f"R{i + 13}"] = (*t["RP1"], 270, False)        # pad 1 (+3V3) di depan
    beda = set(comps) ^ set(pos)
    if beda:
        raise SystemExit(f"ref skematik dan layout beda: {sorted(beda)}")

    def kecil(t, h=0.8, w=0.15):
        t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(w))

    for ref in sorted(comps):
        c = comps[ref]
        lib, nama = c["fp"].split(":")
        fp = pcbnew.FootprintLoad(LIB, nama)
        if fp is None:
            raise SystemExit(f"footprint tidak ada: {c['fp']}")
        fp.SetFPID(pcbnew.LIB_ID(lib, nama))
        fp.SetReference(ref); fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        for jenis, isi in ((pcbnew.FIELD_T_DATASHEET, c["datasheet"]), (pcbnew.FIELD_T_DESCRIPTION, ket.get(ref))):
            fp.GetField(jenis).SetText(isi or ""); fp.GetField(jenis).SetVisible(False)
        x, y, rot, balik = pos[ref]
        b.Add(fp)
        fp.SetPosition(P(x, y))
        if balik:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        fp.SetOrientationDegrees(rot)
        for p in fp.Pads():
            nm = nets.get((ref, p.GetNumber()))
            if nm:
                p.SetNet(net(nm))
        # dua arah: pad harus jatuh tepat di titik rancangan
        fp.Value().SetVisible(False)
        kecil(fp.Reference())
        if ref[0] in "DQ":
            fp.Reference().SetPosition(P(x - 3.1 if ref[0] == "D" else x + 3.1, y)); fp.Reference().SetTextAngleDegrees(90)
        elif ref[0] == "R":
            fp.Reference().SetPosition(P(x, y + (3.81 if int(ref[1:]) <= 12 else 5.08)))
            fp.Reference().SetTextAngleDegrees(90)
        elif ref == "U1":
            fp.Reference().SetPosition(P(0, 68.2)); kecil(fp.Reference(), 1.0)
        elif ref == "C1":
            fp.Reference().SetPosition(P(5.35, 58.6))
        elif ref == "J1":
            fp.Reference().SetPosition(P(-12.4, 84.5))
    for i, (x, y) in enumerate(LUBANG, 1):
        fp = pcbnew.FootprintLoad(LIB, "Lubang_M3")
        fp.SetFPID(pcbnew.LIB_ID("sensor-tht", "Lubang_M3"))
        fp.SetReference(f"H{i}"); fp.SetValue("M3"); fp.SetPosition(P(x, y))
        fp.SetBoardOnly(True); fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True)
        fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetVisible(False)
        b.Add(fp)

    cek_pad(b, pcbnew)

    # outline: busur depan, sudut dibulatkan, tangkai, tab
    def garis(a, c):
        g = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        g.SetStart(P(*a)); g.SetEnd(P(*c)); g.SetLayer(pcbnew.Edge_Cuts); g.SetWidth(mm(0.05)); b.Add(g)

    def busur(a, m, c):
        g = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
        g.SetArcGeometry(P(*a), P(*m), P(*c)); g.SetLayer(pcbnew.Edge_Cuts); g.SetWidth(mm(0.05)); b.Add(g)

    for bentuk in outline():
        (garis if len(bentuk) == 2 else busur)(*bentuk)

    T, V = jalur()
    lapis = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}
    for nama, lay, w, pts in T:
        if nama not in netobj:
            raise SystemExit(f"net jalur tidak ada di netlist: {nama}")
        for a, c in zip(pts, pts[1:]):
            if math.dist(a, c) < 1e-3:
                continue
            tr = pcbnew.PCB_TRACK(b)
            tr.SetStart(P(*a)); tr.SetEnd(P(*c)); tr.SetWidth(mm(w)); tr.SetLayer(lapis[lay]); tr.SetNet(net(nama))
            b.Add(tr)
    for nama, p in V:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(P(*p)); v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNet(net(nama))
        v.SetFrontTentingMode(pcbnew.TENTING_MODE_NOT_TENTED)      # mask terbuka: kawat disolder di dua sisi
        v.SetBackTentingMode(pcbnew.TENTING_MODE_NOT_TENTED); b.Add(v)

    # GND pour hanya di F.Cu (sekalian menahan cahaya dari atas); tab baut tanpa tembaga
    z = pcbnew.ZONE(b)
    z.SetLayer(pcbnew.F_Cu); z.SetNet(net("GND")); z.SetZoneName("GND")
    z.SetLocalClearance(mm(CLR_POUR)); z.SetMinThickness(mm(0.6))
    z.SetThermalReliefGap(mm(0.6)); z.SetThermalReliefSpokeWidth(mm(0.8))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline(); ol.NewOutline()
    for p in ((-62, 36), (62, 36), (62, 73), (16, 73), (16, 86.3), (-16, 86.3), (-16, 73), (-62, 73)):
        ol.Append(P(*p))
    b.Add(z)

    # kaki J1 menembus F.Cu tanpa pad: pour harus dijauhkan (pengisi zona KiCad mengabaikan lubang pad yang tidak
    # punya tembaga di lapis ini; tanpa larangan ini kaki J1 menyentuh GND)
    q = pcbnew.ZONE(b)
    q.SetIsRuleArea(True); q.SetLayer(pcbnew.F_Cu); q.SetZoneName("tanpa pour di kaki J1")
    q.SetDoNotAllowZoneFills(True); q.SetDoNotAllowTracks(False); q.SetDoNotAllowVias(True)
    q.SetDoNotAllowPads(False); q.SetDoNotAllowFootprints(False)
    ol = q.Outline(); ol.NewOutline()
    for p in ((-10.6, 80.9), (10.6, 80.9), (10.6, 85.2), (-10.6, 85.2)):
        ol.Append(P(*p))
    b.Add(q)

    # via GND: KiCad selalu menyambung via penuh ke pour, sulit dipanaskan saat menyolder kawatnya. Pour dijauhkan,
    # sambungannya tinggal dua jalur 1,0 mm
    q = pcbnew.ZONE(b)
    q.SetIsRuleArea(True); q.SetLayer(pcbnew.F_Cu); q.SetZoneName("termal via GND")
    q.SetDoNotAllowZoneFills(True); q.SetDoNotAllowTracks(False); q.SetDoNotAllowVias(False)
    q.SetDoNotAllowPads(False); q.SetDoNotAllowFootprints(False)
    ol = q.Outline(); ol.NewOutline()
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ol.Append(P(VIA["GND"][0] + 1.6 * math.cos(a), VIA["GND"][1] + 1.6 * math.sin(a)))
    b.Add(q)

    silkscreen(b, pcbnew, P)
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(out, b, True)               # True: .kicad_pro tidak ditimpa setelan bawaan
    print(f"{len(comps)} komponen, {sum(len(p) - 1 for *_, p in T)} ruas jalur, {len(V)} via -> {out}")


def cek_pad(b, pcbnew):
    """posisi tiap pad sensor harus sama dengan titik() (menangkap kaki yang terbalik kiri-kanan)"""
    peta = {}
    for i in range(12):
        t = titik(i)
        peta.update({(f"D{i + 1}", "1"): t["K"], (f"D{i + 1}", "2"): t["A"], (f"Q{i + 1}", "1"): t["C"],
                     (f"Q{i + 1}", "2"): t["E"], (f"R{i + 1}", "1"): t["RL1"], (f"R{i + 1}", "2"): t["RL2"],
                     (f"R{i + 13}", "1"): t["RP1"], (f"R{i + 13}", "2"): t["RP2"]})
    peta.update({("U1", str(n)): pin_u1(n) for n in range(1, 25)})
    peta.update({("J1", str(n)): (J1[0] - 2.5 * (n - 1), J1[1]) for n in range(1, 9)})
    peta.update({("C1", "1"): C1, ("C1", "2"): (C1[0] - 2.5, C1[1])})
    for fp in b.GetFootprints():
        for p in fp.Pads():
            mau = peta.pop((fp.GetReference(), p.GetNumber()), None)
            if mau is None:
                continue
            q = p.GetPosition()
            d = math.dist(mau, (pcbnew.ToMM(q.x) - 200.0, pcbnew.ToMM(q.y)))
            if d > 0.011:
                raise SystemExit(f"{fp.GetReference()}.{p.GetNumber()} meleset {d:.3f} mm dari rancangan")
    if peta:
        raise SystemExit(f"pad tidak ketemu: {sorted(peta)}")


def outline():
    """daftar (a, b) garis dan (a, tengah, b) busur, koordinat (x, Y)"""
    R, yc = R_BUSUR, Y0 - 2.2 + R_BUSUR           # lingkaran tepi depan
    r = 2.0
    out = []
    cx = X_TEPI - r
    cy = yc - math.sqrt((R - r) ** 2 - cx ** 2)
    k = R / (R - r)
    ta = (cx * k, yc + (cy - yc) * k)             # titik singgung di busur depan
    ux, uy = ta[0] - cx, ta[1] - cy
    mx, my = (ux / r + 1), (uy / r)
    ln = math.hypot(mx, my)
    tm = (cx + r * mx / ln, cy + r * my / ln)
    out.append(((-ta[0], ta[1]), (0.0, yc - R), ta))
    import gen_pcb_utama_v17 as gu
    poly = [(X_TEPI, cy - 5), (X_TEPI, Y_BLK), (X_TGK, Y_BLK), (X_TGK, Y_TGK), (X_TAB, Y_TGK), (X_TAB, Y_TAB),
            (-X_TAB, Y_TAB), (-X_TAB, Y_TGK), (-X_TGK, Y_TGK), (-X_TGK, Y_BLK), (-X_TEPI, Y_BLK), (-X_TEPI, cy - 5)]
    b = gu.fillet(poly, r)
    sudut, ruas = b[0::2], b[1::2]
    for q in sudut[1:-1]:
        out.append((q[1], q[2], q[3]))
    awal, akhir = (X_TEPI, cy), (-X_TEPI, cy)
    for i in range(len(poly) - 1):
        a = awal if i == 0 else ruas[i][1]
        c = akhir if i == len(poly) - 2 else ruas[i][2]
        out.append((a, c))
    out.append((ta, tm, (X_TEPI, cy)))
    out.append(((-X_TEPI, cy), (-tm[0], tm[1]), (-ta[0], ta[1])))
    return out


def silkscreen(b, pcbnew, P):
    mm = pcbnew.FromMM

    def teks(t, x, y, h=1.0, w=0.2, rot=0, bawah=False, tembaga=False):
        o = pcbnew.PCB_TEXT(b)
        lapis = (pcbnew.F_Cu, pcbnew.B_Cu) if tembaga else (pcbnew.F_SilkS, pcbnew.B_SilkS)
        o.SetText(t); o.SetPosition(P(x, y)); o.SetLayer(lapis[bawah])
        o.SetMirrored(bawah); o.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); o.SetTextThickness(mm(w))
        o.SetTextAngleDegrees(rot); b.Add(o)

    for i, x in enumerate(XS):
        teks(f"S{i + 1}", x + 0.6, Y0 + s(x) + 10.7, 0.9, 0.18)
    for n, t in enumerate(("5V", "3V3", "GND", "MS3", "MS2", "MS1", "MS0", "SIG")):
        teks(t, J1[0] - 2.5 * n, 86.2, 0.8, 0.15)
    teks("LFM sensor THT A", 0, 99.1, 0.9, 0.18)
    # penanda arah di TEMBAGA: outline, J1, dan H1/H2 simetris, jadi lapisan yang tercetak mirror tetap pas di J1 dan
    # hanya ketahuan dari tulisan ini (harus terbaca normal dari sisinya masing-masing)
    teks("ATAS", 0, 89.7, 2.2, 0.6, tembaga=True)
    teks("BAWAH", 0, 89.7, 2.2, 0.6, bawah=True, tembaga=True)
    teks("LFM sensor THT rev A", 34.0, 69.2, 1.0, 0.2, bawah=True)
    teks("sisi rata = kaki pendek", -34.0, 69.2, 1.0, 0.2, bawah=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pustaka":
        pustaka()
    elif cmd == "proyek":
        proyek()
    elif cmd == "tata":
        tata(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)
