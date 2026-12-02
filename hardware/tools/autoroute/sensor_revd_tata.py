"""PCB sensor X1 rev D (02/12/2026): tata letak sebelum routing ulang untuk menekan jumlah via (72 -> 34).

Pakai (python KiCad), pada SALINAN papan rev C:
  "C:/Program Files/KiCad/10.0/bin/python.exe" sensor_revd_tata.py <salinan>.kicad_pcb

- buang semua jalur, via, dan pour (rule area tetap)
- geser 12 R10k (R2, R4, ..., R24) 3,3 mm ke belakang sensornya, searah pad +3V3 -> pad S. Pad +3V3 (depan) jadi
  sejajar rel +3V3, pad S (belakang) langsung ke lajur S yang menuju mux, sehingga lajur S di F.Cu tidak lagi
  memotong rel +5V/+3V3 (sumber 48 via tambahan di rev C).
- C1 pindah dari samping pin 24 (bertabrakan dengan R16 yang mundur) ke antara U13 dan J1: (205,5; 78,0) 180 derajat,
  pad 1 +3V3 di atas J1.2, pad 2 GND di atas J1.3.
- rule area "tanpa via di bawah U13" (badan IC; jalur boleh) supaya router tidak menaruh via di antara kaki mux.

Langkah berikutnya ada di README.md bagian "PCB sensor rev D".
"""
import math
import sys

import pcbnew

DV = 3.3
mm, FM = pcbnew.ToMM, pcbnew.FromMM

b = pcbnew.LoadBoard(sys.argv[1])
simpan = []                                    # objek yang dibuang tetap dirujuk sampai papan disimpan (SWIG)
for t in list(b.GetTracks()):
    simpan.append(t)
    b.Remove(t)
for z in [z for z in b.Zones() if not z.GetIsRuleArea()]:
    simpan.append(z)
    b.Remove(z)

for i in range(1, 13):
    fp = b.FindFootprintByReference(f"R{2 * i}")
    pads = {p.GetNumber(): p for p in fp.Pads()}
    s, v3 = pads["1"].GetPosition(), pads["2"].GetPosition()
    assert pads["1"].GetNetname() == f"S{i}" and pads["2"].GetNetname() == "+3V3", fp.GetReference()
    dx, dy = mm(s.x - v3.x), mm(s.y - v3.y)
    L = math.hypot(dx, dy)
    p = fp.GetPosition()
    nx, ny = mm(p.x) + DV * dx / L, mm(p.y) + DV * dy / L
    fp.SetPosition(pcbnew.VECTOR2I(FM(nx), FM(ny)))
    print(f"R{2 * i} S{i}: ({mm(p.x):.2f}, {mm(p.y):.2f}) -> ({nx:.2f}, {ny:.2f})")

c1 = b.FindFootprintByReference("C1")
c1.SetOrientationDegrees(180)
c1.SetPosition(pcbnew.VECTOR2I(FM(205.5), FM(78.0)))

if not any(z.GetIsRuleArea() and z.GetZoneName() == "tanpa via di bawah U13" for z in b.Zones()):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowZoneFills(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName("tanpa via di bawah U13")
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((196.3, 61.35), (203.7, 61.35), (203.7, 76.75), (196.3, 76.75)):
        ol.Append(FM(x), FM(y))
    b.Add(z)

pcbnew.SaveBoard(sys.argv[1], b)
print("tersimpan", sys.argv[1])
