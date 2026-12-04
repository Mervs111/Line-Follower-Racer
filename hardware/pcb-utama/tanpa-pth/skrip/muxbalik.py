import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
fps = {f.GetReference(): f for f in b.GetFootprints()}
BARU = {"6": "MUX_S0", "7": "MUX_S1", "8": "MUX_S2", "9": "MUX_S3"}
for q in fps["U1"].Pads():
    if q.GetNumber() in BARU: q.SetNet(b.FindNet(BARU[q.GetNumber()]))
pcbnew.SaveBoard(sys.argv[2], b)
