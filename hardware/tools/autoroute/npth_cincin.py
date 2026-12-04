"""Buang cincin F.Cu pad THT yang tertutup badan komponen (PCB tanpa PTH, 04/12/2026).

  "$KPY" npth_cincin.py <board> <pola ref yang boleh disolder dari atas ...>    mis. 'R*' 'D*' 'Q*' C2

Pad THT lain diberi padstack "remove unconnected layers" (semua lapis): cincin F.Cu hilang kalau tidak ada jalur F.Cu
yang menyentuhnya, jadi jalur F.Cu boleh lewat di antara kaki header (jarak ke lubang diatur `hole_clearance` di
.kicad_dru). Pad yang kakinya kelihatan dari atas tetap punya cincin di kedua sisi (dipakai sebagai via).
"""
import fnmatch
import sys

import pcbnew

f = sys.argv[1]
b = pcbnew.LoadBoard(f)
n = 0
for fp in b.GetFootprints():
    if any(fnmatch.fnmatchcase(fp.GetReference(), p) for p in sys.argv[2:]):
        continue
    for q in fp.Pads():
        if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            q.Padstack().SetUnconnectedLayerMode(pcbnew.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
            n += 1
b.Save(f)
print(n, "pad THT tanpa cincin F.Cu")
