import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
fp = b.FindFootprintByReference("J1")
before = {q.GetNumber(): (q.GetPosition().x, q.GetPosition().y) for q in fp.Pads()}
fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
after = {q.GetNumber(): (q.GetPosition().x, q.GetPosition().y) for q in fp.Pads()}
if max(abs(after[k][0]-before[k][0]) + abs(after[k][1]-before[k][1]) for k in before) > 1000:
    fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)
    a1 = next(q for q in fp.Pads() if q.GetNumber() == "1").GetPosition()
    fp.Move(pcbnew.VECTOR2I(before["1"][0] - a1.x, before["1"][1] - a1.y))
after = {q.GetNumber(): (q.GetPosition().x, q.GetPosition().y) for q in fp.Pads()}
print("sisi", "B" if fp.IsFlipped() else "F", "selisih maks (mm):", max(mm(abs(after[k][0]-before[k][0]) + abs(after[k][1]-before[k][1])) for k in before))
pcbnew.SaveBoard(sys.argv[1], b)
