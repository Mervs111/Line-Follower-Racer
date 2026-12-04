import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.FromMM
BUANG = {"U1": {"1", "10", "18", "19"}, "U2": {"11", "16"}}
fps = {f.GetReference(): f for f in b.GetFootprints()}
for ref, nomor in BUANG.items():
    fp = fps[ref]
    hapus = [p for p in fp.Pads() if p.GetNumber() in nomor]
    for p in hapus:
        fp.Remove(p)
    print(ref, "pad dihapus:", len(hapus))
d1 = fps["D1"]
d1.SetOrientationDegrees(90); d1.SetPosition(pcbnew.VECTOR2I(mm(175.5), mm(130.66)))
pcbnew.SaveBoard(sys.argv[2], b)
