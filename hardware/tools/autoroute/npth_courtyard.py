"""Kotak courtyard footprint (sisi atas) sebagai larangan via untuk npth_siapkan.py (04/12/2026): via harus di luar
badan komponen supaya kawatnya bisa disolder di atas dan bawah.

  "$KPY" npth_courtyard.py <board> <out.json> [ref dikecualikan ...]     mis. U1 (ESP32 di socket, bisa dicabut)
"""
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
kecuali = set(sys.argv[3:])
out = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref in kecuali or ref.startswith("H"):
        continue
    cy = fp.GetCourtyard(pcbnew.F_CrtYd if not fp.IsFlipped() else pcbnew.B_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    out.append([ref] + [round(pcbnew.ToMM(v), 3) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())])
json.dump(out, open(sys.argv[2], "w"))
print(len(out), "courtyard jadi larangan via:", " ".join(o[0] for o in out))
