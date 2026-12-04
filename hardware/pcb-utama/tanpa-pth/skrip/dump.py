import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for z in b.Zones():
    bb = z.GetBoundingBox(); print("ZONE", z.GetZoneName(), z.GetIsRuleArea(), [round(mm(v),2) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())])
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        print("EDGE", d.GetShape(), [round(mm(p.x),2) for p in (d.GetStart(), d.GetEnd())], [round(mm(p.y),2) for p in (d.GetStart(), d.GetEnd())])
for fp in b.GetFootprints():
    cy = fp.GetCourtyard(pcbnew.F_CrtYd); bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    pads = {(round(mm(p.GetSize().x),2), round(mm(p.GetSize().y),2), round(mm(p.GetDrillSize().x),2)) for p in fp.Pads()}
    print("FP", fp.GetReference(), fp.GetFPID().GetLibItemName(), round(mm(fp.GetPosition().x),2), round(mm(fp.GetPosition().y),2), fp.GetOrientationDegrees(), "cy", [round(mm(v),2) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())], "pad", pads)
