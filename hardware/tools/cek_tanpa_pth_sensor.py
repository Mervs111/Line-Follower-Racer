"""Cek sambungan PCB sensor THT seperti dicetak TANPA PTH (DRC KiCad menganggap semua lubang berlapis tembaga).

  "$KPY" hardware/tools/cek_tanpa_pth_sensor.py [papan.kicad_pcb] [net-harapan.json]

Aturan: kaki D/Q/R/C hanya tersambung di F.Cu (disolder dari atas), kaki J1 hanya di B.Cu (disolder dari bawah), U1 SMD di
F.Cu, via = kawat yang menyambung F dan B. Yang dicek: tiap net tetap satu kelompok dengan aturan itu dan TANPA bantuan
pour, tidak ada cincin tembaga di sisi yang salah, tidak ada via di bawah badan komponen, jumlah via, dan (kalau JSON
diberikan) isi tiap net sama dengan net-harapan.json.
"""
import json
import os
import sys

import pcbnew

HW = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
brd = sys.argv[1] if len(sys.argv) > 1 else HW + "/sensor-tht/sensor-tht.kicad_pcb"
harapan = sys.argv[2] if len(sys.argv) > 2 else HW + "/sensor-tht/net-harapan.json"
F, B = pcbnew.F_Cu, pcbnew.B_Cu
b = pcbnew.LoadBoard(brd)
galat = []


def sisi(ref):
    return B if ref.startswith("J") else F


simpul = []                                       # (net, lapis {F, B}, bentuk per lapis, nama)
for fp in b.GetFootprints():
    ref = fp.GetReference()
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        lay = sisi(ref)
        lain = B if lay == F else F
        if not p.FlashLayer(lay) and not p.GetNetname().startswith("unconnected"):
            galat.append(f"{ref}.{p.GetNumber()}: tidak ada tembaga di sisi soldernya ({b.GetLayerName(lay)})")
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.FlashLayer(lain):
            galat.append(f"{ref}.{p.GetNumber()}: ada cincin tembaga di {b.GetLayerName(lain)}, sisi yang tidak disolder")
        simpul.append((p.GetNetname(), {lay: p.GetEffectiveShape(lay)}, f"{ref}.{p.GetNumber()}"))
via = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        via += 1
        simpul.append((t.GetNetname(), {F: t.GetEffectiveShape(F), B: t.GetEffectiveShape(B)}, "via"))
        for ref in ("U1", "J1", "C1"):
            poly = b.FindFootprintByReference(ref).GetCourtyard(F)
            if poly.Collide(t.GetPosition(), t.GetWidth(F) // 2):
                galat.append(f"via {t.GetNetname()} di bawah badan {ref}")
    else:
        simpul.append((t.GetNetname(), {t.GetLayer(): t.GetEffectiveShape(t.GetLayer())}, "jalur"))

induk = list(range(len(simpul)))


def akar(i):
    while induk[i] != i:
        induk[i] = induk[induk[i]]
        i = induk[i]
    return i


per_net = {}
for i, (net, *_r) in enumerate(simpul):
    per_net.setdefault(net, []).append(i)
for net, idx in per_net.items():
    for a in range(len(idx)):
        for c in range(a + 1, len(idx)):
            i, j = idx[a], idx[c]
            if any(lay in simpul[j][1] and simpul[i][1][lay].Collide(simpul[j][1][lay], 0) for lay in simpul[i][1]):
                induk[akar(i)] = akar(j)

isi = {}
for net, idx in per_net.items():
    if not net or net.startswith("unconnected"):
        continue
    kel = {}
    for i in idx:
        kel.setdefault(akar(i), []).append(simpul[i][2])
    if len(kel) > 1:
        galat.append(f"net {net} pecah {len(kel)} kelompok: " +
                     " | ".join(", ".join(x for x in k if x not in ("jalur",))[:80] for k in kel.values()))
    isi[net.lstrip("/")] = sorted(simpul[i][2] for i in idx if "." in simpul[i][2])

if os.path.exists(harapan):
    mau = {k.lstrip("/"): sorted(v) for k, v in json.load(open(harapan, encoding="utf-8")).items()}
    for k in sorted(set(mau) | set(isi)):
        if mau.get(k) != isi.get(k):
            galat.append(f"net {k} beda dari net-harapan.json: {mau.get(k)} vs {isi.get(k)}")

print(f"{len(isi)} net, {via} via, {len(galat)} masalah")
for g in galat:
    print(" -", g)
sys.exit(1 if galat else 0)
