"""R1-R5 THT diganti R 0805 di sisi bawah (B.Cu), dekat pin tujuannya (permintaan user 04/12/2026).

  for r in R1 R2 R3 R4 R5; do "$KPY" r_smd.py <board> $r; done      (board diubah di tempat)

Posisi = pusat resistor (koordinat KiCad), arah tegak. Net tiap pad dipilih dari titik acuan: pad yang lebih dekat
ke titik A dapat net A. C1, C2, Q1, D1 tetap THT (keputusan user).
"""
import sys

import pcbnew

LIB = r"C:\Program Files\KiCad\10.0\share\kicad\footprints\Resistor_SMD.pretty"
# ref: (x, y, sudut, (net A, titik A), net B)
POS = {
    "R2": (209.2, 125.3, 90, ("VBAT_SENSE", (209.2, 121.7)), "GND"),        # tepat di bawah U1.3
    "R1": (215.5, 140.5, 90, ("VBAT_SENSE", (215.5, 130.0)), "VBAT"),       # VBAT keluar lewat ujung kanan baris bawah
    "R3": (203.44, 131.6, 90, ("Net-(Q1-B)", (203.44, 135.05)), "BUZ"),     # di atas basis Q1
    "R4": (203.44, 138.5, 90, ("Net-(Q1-B)", (203.44, 135.05)), "GND"),     # di bawah basis Q1
    "R5": (210.5, 108.6, 90, ("+3V3", (210.5, 102.75)), "BTN"),            # tepat di bawah J5.2 (+3V3)
}
# Satu resistor per proses: di KiCad 10, sesudah satu footprint diganti, panggilan SWIG berikutnya mengembalikan
# SwigPyObject tanpa tipe (FootprintLoad, Duplicate, Pads), dan FOOTPRINT(proto) berbagi pad dengan proto.
f = sys.argv[1]
b = pcbnew.LoadBoard(f)
mm, I = pcbnew.ToMM, pcbnew.FromMM
for ref in sys.argv[2:3]:
    x, y, rot, (na, (ax, ay)), nb = POS[ref]
    fp = pcbnew.FootprintLoad(LIB, "R_0805_2012Metric")
    lama = next(q for q in b.GetFootprints() if q.GetReference() == ref)
    nilai = lama.GetValue()
    b.Remove(lama)
    fp.SetReference(ref)
    fp.SetValue(nilai)
    b.Add(fp)
    fp.SetPosition(pcbnew.VECTOR2I(I(x), I(y)))
    fp.SetOrientationDegrees(rot)
    fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    pads = sorted(fp.Pads(), key=lambda p: (mm(p.GetPosition().x) - ax) ** 2 + (mm(p.GetPosition().y) - ay) ** 2)
    pads[0].SetNet(b.FindNet(na))
    pads[1].SetNet(b.FindNet(nb))
    print(ref, nilai, "B" if fp.IsFlipped() else "F",
          [(p.GetNumber(), p.GetNetname(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2)) for p in fp.Pads()])
b.Save(f)
