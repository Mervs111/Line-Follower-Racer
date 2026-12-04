"""Audit PCB utama tanpa PTH (05/12/2026), pelengkap DRC KiCad.

  "$KPY" audit.py <pcb-utama.kicad_pcb>

Yang dicek (hal yang tidak terlihat dari DRC biasa karena aturan .kicad_dru sengaja melonggarkan F.Cu dekat lubang):
1. Pad THT yang badannya menutup sisi atas (semua kecuali D*, Q*, C2) tidak boleh disambung jalur/zona di F.Cu:
   tanpa PTH, sambungan itu putus karena kakinya tidak bisa disolder dari atas.
2. Via: ukuran, via di dalam courtyard komponen (boleh hanya di bawah badan modul U1/U2/U3), jarak ke pad lain.
3. Jarak geometri asli: tembaga-tembaga beda net >= 0,7 mm; jalur ke tepi lubang pad tanpa tembaga >= 0,45 mm.
4. Tembaga di dalam boss sasis (r 3,5 di bawah) / kaki rangka interface (r 3,25 di atas) lubang M3: via (kawat
   disolder, menonjol) tidak boleh di sana.
5. Lebar jalur per net dan cincin pad THT < 0,4 mm (tanpa PTH, cincin tipis mudah lepas saat disolder).
"""
import collections
import math
import sys

import pcbnew

B = pcbnew.LoadBoard(sys.argv[1])
F, Bc = pcbnew.F_Cu, pcbnew.B_Cu
mm = pcbnew.ToMM
BOSS_R = 3.5                     # boss sasis di bawah PCB utama (gen_cetak_x1.py), kaki rangka interface r 3,25


def atas_ok(ref):
    return ref.startswith(('D', 'Q')) or ref == 'C2'


tracks = [t for t in B.GetTracks() if t.GetClass() in ('PCB_TRACK', 'PCB_ARC')]
vias = [t for t in B.GetTracks() if t.GetClass() == 'PCB_VIA']
zones = list(B.Zones())
pads = [(fp.GetReference(), p) for fp in B.GetFootprints() for p in fp.Pads()]
masalah = []

# 1. sisi sambungan pad THT
for ref, p in pads:
    if p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH or not p.GetNetname() or atas_ok(ref):
        continue
    n = p.GetNetCode()
    kena = any(t.GetNetCode() == n and t.GetLayer() == F and (p.HitTest(t.GetStart()) or p.HitTest(t.GetEnd()))
               for t in tracks)
    kena |= any(z.GetNetCode() == n and z.IsOnLayer(F) and z.GetFilledPolysList(F).Collide(p.GetPosition(), 0)
                for z in zones)
    if kena:
        masalah.append(f'{ref}.{p.GetNumber()} ({p.GetNetname()}) disambung di F.Cu padahal tertutup badan')

# 2. via
print('via:', len(vias), dict(collections.Counter((round(mm(v.GetWidth(F)), 2), round(mm(v.GetDrillValue()), 2))
                                                  for v in vias)))
cy = [(fp.GetReference(), fp.GetCourtyard(l)) for fp in B.GetFootprints() for l in (pcbnew.F_CrtYd, pcbnew.B_CrtYd)]
for v in vias:
    pos = v.GetPosition()
    dalam = [r for r, s in cy if s.OutlineCount() and s.Contains(pos) and not r.startswith(('U1', 'U2', 'U3'))]
    if dalam:
        masalah.append(f'via {v.GetNetname()} ({mm(pos.x):.2f}; {mm(pos.y):.2f}) di courtyard {dalam}')

# 3. jarak geometri


def segdist(p, a, c):
    dx, dy = c.x - a.x, c.y - a.y
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L))
    return math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y)


lubang_min = (9.0, '')
for t in tracks:
    L = t.GetLayer()
    for ref, p in pads:
        if p.GetDrillSize().x == 0 or (p.GetNetCode() == t.GetNetCode() and p.GetNetCode() > 0):
            continue
        if p.FlashLayer(L):
            cl = mm(p.GetEffectiveShape(L).GetClearance(t.GetEffectiveShape(L)))
            if cl < 0.7:
                masalah.append(f'tembaga {t.GetNetname()} - {ref}.{p.GetNumber()} {cl:.3f} mm < 0,7')
        else:
            g = mm(segdist(p.GetPosition(), t.GetStart(), t.GetEnd()) - t.GetWidth() / 2 - p.GetDrillSize().x / 2)
            lubang_min = min(lubang_min, (g, f'{t.GetNetname()} - lubang {ref}.{p.GetNumber()}'))
            if g < 0.45:
                masalah.append(f'jalur {t.GetNetname()} ke lubang {ref}.{p.GetNumber()} {g:.3f} mm < 0,45')
print(f'jalur ke tepi lubang tanpa tembaga terdekat: {lubang_min[0]:.3f} mm ({lubang_min[1]})')

# 4. via di boss / kaki rangka lubang M3
for ref, p in pads:
    if not ref.startswith('H'):
        continue
    for v in vias:
        d = mm((v.GetPosition() - p.GetPosition()).EuclideanNorm()) - mm(v.GetWidth(F)) / 2
        if d < BOSS_R:
            masalah.append(f'via {v.GetNetname()} {d:.2f} mm dari pusat {ref} (boss r {BOSS_R})')

# 5. lebar jalur dan cincin pad
w = collections.defaultdict(list)
for t in tracks:
    w[t.GetNetname()].append(mm(t.GetWidth()))
print('lebar jalur min/maks:', ', '.join(f'{n} {min(v):.2f}/{max(v):.2f}' for n, v in sorted(w.items())))
tipis = collections.Counter()
for ref, p in pads:
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and p.FlashLayer(Bc):
        sz, d = p.GetSize(Bc), p.GetDrillSize()
        ring = min(mm(sz.x - d.x), mm(sz.y - d.y)) / 2
        if ring < 0.4:
            tipis[f'{ref} {ring:.2f}'] += 1
print('cincin pad < 0,4 mm (ref cincin: jumlah pad):', dict(tipis))

print('\nMASALAH:' if masalah else '\nTidak ada masalah.')
for m in masalah:
    print('  -', m)
sys.exit(1 if masalah else 0)
