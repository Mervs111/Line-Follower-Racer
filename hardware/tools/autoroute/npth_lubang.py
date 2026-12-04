"""Pusat + diameter bor semua pad THT, untuk npth_siapkan.py (rintangan F.Cu = lubang saja, 04/12/2026).

  "$KPY" npth_lubang.py <board> <out.json>

Pad THT yang tertutup badan komponen hanya tersambung di B.Cu; cincin F.Cu-nya dibuang (padstack "remove unconnected
layers", lihat npth_cincin.py), jadi di F.Cu yang tersisa hanya lubangnya.
"""
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
out = []
for fp in b.GetFootprints():
    for q in fp.Pads():
        if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            c = q.GetPosition()
            out.append([round(mm(c.x), 4), round(mm(c.y), 4), round(mm(min(q.GetDrillSize().x, q.GetDrillSize().y)), 4)])
json.dump(out, open(sys.argv[2], "w"))
print(len(out), "lubang THT")
