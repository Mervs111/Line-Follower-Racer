"""Titik pad THT yang kakinya kelihatan dari atas (boleh disolder dua sisi), untuk npth_siapkan.py.

  "$KPY" npth_pad_atas.py <board> <out.json> <pola ref ...>      mis. R* D* Q* C2
"""
import fnmatch
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
pts = []
for fp in b.GetFootprints():
    if any(fnmatch.fnmatchcase(fp.GetReference(), p) for p in sys.argv[3:]):
        for q in fp.Pads():
            if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                c = q.GetPosition()
                pts.append([round(pcbnew.ToMM(c.x), 4), round(pcbnew.ToMM(c.y), 4)])
json.dump(pts, open(sys.argv[2], "w"))
print(len(pts), "pad boleh disolder dari atas")
