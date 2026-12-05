"""Geser via keluar dari bawah plastik header modul (temuan cek 6 audit.py, 05/12/2026).

  "$KPY" geser_via.py <board> [net,net,... yang tidak digeser]

Untuk tiap via yang tembaganya masuk ke pita plastik header (U1 socket ESP32, U2 TB6612, U3 MP1584), via digeser
menjauhi titik terdekat pita sejauh tumpangan + 0,1 mm; ujung jalur bernet sama yang menempel di via ikut pindah.
"""
import collections, math, os, sys
import pcbnew

f = sys.argv[1]
KECUALI = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else set()
b = pcbnew.LoadBoard(f)
mm, MM = pcbnew.ToMM, pcbnew.FromMM
F = pcbnew.F_Cu
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'ltm-lib', 'ltm.pretty')
BARIS = {'U1': [range(1, 16), range(16, 31)], 'U2': [range(1, 9), range(9, 17)], 'U3': None}
PL = 1.27
pita = []
for ref, baris in BARIS.items():
    fp = b.FindFootprintByReference(ref)
    L = pcbnew.FootprintLoad(LIB, str(fp.GetFPID().GetLibItemName()))
    L.SetPosition(fp.GetPosition()); L.SetOrientation(fp.GetOrientation())
    P = collections.defaultdict(list)
    for p in L.Pads():
        P[p.GetNumber()].append((mm(p.GetPosition().x), mm(p.GetPosition().y)))
    pita += list(P.values()) if baris is None else [[P[str(i)][0] for i in r] for r in baris]
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
tracks = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
for v in vias:
    if v.GetNetname() in KECUALI:
        continue
    vx, vy = mm(v.GetPosition().x), mm(v.GetPosition().y)
    r = mm(v.GetWidth(F)) / 2
    for pts in pita:
        (ax, ay), (cx, cy) = pts[0], pts[-1]
        n = math.hypot(cx - ax, cy - ay)
        ux, uy = ((cx - ax) / n, (cy - ay) / n) if n else (1, 0)
        s = (vx - ax) * ux + (vy - ay) * uy
        t = -(vx - ax) * uy + (vy - ay) * ux
        sc = max(-PL, min(n + PL, s)); tc = max(-PL, min(PL, t))      # titik terdekat di pita
        dx, dy = s - sc, t - tc
        d = math.hypot(dx, dy)
        if r - d <= 0:
            continue
        if d == 0:
            raise SystemExit(f'via {v.GetNetname()} ({vx}; {vy}) di dalam pita, geser manual')
        k = (r - d + 0.1) / d
        gx, gy = (dx * ux - dy * uy) * k, (dx * uy + dy * ux) * k          # ke koordinat papan
        lama = v.GetPosition()
        baru = pcbnew.VECTOR2I(lama.x + MM(gx), lama.y + MM(gy))
        for tr in tracks:
            if tr.GetNetCode() != v.GetNetCode():
                continue
            if tr.GetStart() == lama: tr.SetStart(baru)
            if tr.GetEnd() == lama: tr.SetEnd(baru)
        v.SetPosition(baru)
        vx, vy = mm(baru.x), mm(baru.y)
        print(f'via {v.GetNetname():8} geser ({gx:+.2f}; {gy:+.2f}) -> ({vx:.2f}; {vy:.2f})')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(f)
