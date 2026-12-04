"""Perbaikan PCB utama tanpa PTH (05/12): SW1 -> MSK-12D19 (3 kaki, jarak 2,5 mm) + via VBAT keluar dari boss H3.

  "$KPY" sw1_msk.py <board> <folder .pretty> jalur|sw1|isi|pustaka      (satu langkah per proses: sesudah
  fp.Remove/b.Remove, objek SWIG KiCad 10 kadang kehilangan tipenya)
"""
import sys
import pcbnew

f, libdir, LANGKAH = sys.argv[1], sys.argv[2], sys.argv[3]
b = pcbnew.LoadBoard(f)
MM, mm = pcbnew.FromMM, pcbnew.ToMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))
NAME = 'SW_Slide_SPDT_Angled_MSK-12D19_P2.50mm'
PITCH = 2.5
X0, Y0 = 162.5, 139.55          # pad 1; baris kaki 0,5 mm lebih dekat ke tepi papan dari CK lama (x 163)
B, F = pcbnew.B_Cu, pcbnew.F_Cu

if LANGKAH == 'jalur':
    T = [(t, t.GetClass(), t.GetNetname(), t.GetLayer(),
          (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2)),
          (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))) for t in b.GetTracks()]
    buang = []
    def hapus(net, layer, pts):
        for row in T:
            t, cls, n, lay, s, e = row
            if cls == 'PCB_TRACK' and n == net and lay == layer and {s, e} in pts:
                buang.append(t); pts.remove({s, e})
        assert not pts, f'tidak ketemu {net}: {pts}'
    def jalur(net, layer, w, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(layer)
            t.SetNet(b.FindNet(net))
            b.Add(t)
    # SW1: pad 1 (162,5; 139,55) BAT+, pad 2 (162,5; 142,05) VBAT
    hapus('BAT+', B, [{(163.0, 140.05), (163.85, 140.16)}, {(163.85, 140.16), (165.25, 140.16)},
                      {(165.25, 140.16), (167.25, 138.16)}, {(167.25, 138.16), (167.25, 137.75)}])
    jalur('BAT+', B, 0.8, (X0, Y0), (165.45, Y0), (167.25, 137.75))
    hapus('VBAT', B, [{(163.0, 142.05), (163.85, 142.06)}, {(163.85, 142.06), (165.95, 142.06)},
                      {(165.95, 142.06), (169.75, 138.25)}])
    jalur('VBAT', B, 0.8, (X0, Y0 + PITCH), (165.95, Y0 + PITCH), (169.75, 138.25))
    # via VBAT (170,55; 124,16) keluar dari boss sasis H3 (r 3,5, bawah) dan kaki rangka interface (r 3,25, atas)
    buang += [r[0] for r in T if r[1] == 'PCB_VIA' and r[2] == 'VBAT' and r[4] == (170.55, 124.16)]
    hapus('VBAT', F, [{(171.25, 129.06), (170.55, 128.35)}, {(170.55, 128.35), (170.55, 124.16)}])
    hapus('VBAT', B, [{(170.55, 124.16), (171.35, 123.36)}, {(171.35, 123.36), (171.35, 117.56)},
                      {(171.35, 117.56), (171.75, 117.14)}])
    VIA = (171.25, 120.9)
    jalur('VBAT', F, 0.8, (171.25, 129.06), VIA)
    jalur('VBAT', B, 0.8, VIA, (171.25, 117.64), (171.75, 117.14))
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(*VIA)); v.SetWidth(F, MM(1.8)); v.SetDrill(MM(0.8)); v.SetNet(b.FindNet('VBAT'))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    b.Add(v)
    assert len(buang) == 13, len(buang)
    for t in buang:
        b.Remove(t)

elif LANGKAH == 'sw1':
    fp = b.FindFootprintByReference('SW1')
    fp.SetPosition(V(X0, Y0))
    gs = [g.Cast() for g in fp.GraphicalItems() if g.GetClass() == 'PCB_SHAPE']
    ps = [p for p in fp.Pads() if not p.GetNumber()]     # 2 lubang penahan CK, MSK-12D19 tidak punya
    for p in fp.Pads():
        if not p.GetNumber():
            continue
        p.SetFPRelativePosition(V((int(p.GetNumber()) - 1) * PITCH, 0))
        p.SetSize(F, V(1.6, 2.6))     # cincin 0,35 melintang / 0,85 membujur, celah antar pad 0,9
        p.SetDrillSize(V(0.9, 0.9))
        if p.GetNumber() == '3':      # kaki NC tetap bertembaga (B.Cu) supaya ikut disolder untuk kekuatan
            p.Padstack().SetUnconnectedLayerMode(pcbnew.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END)
    def rect(layer, lx0, ly0, lx1, ly1, w):
        s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT)
        s.SetLayer(layer); s.SetWidth(MM(w))
        s.SetStart(V(X0 - ly1, Y0 + lx0))     # lokal (lx, ly) -> global (X0 - ly, Y0 + lx), rotasi -90
        s.SetEnd(V(X0 - ly0, Y0 + lx1))
        fp.Add(s)
    # badan 9 x 3,5 mm berpusat di kaki 2 (kaki di tengah tebal badan: perkiraan), tuas 3 mm ke arah tepi papan
    rect(pcbnew.F_Fab, -2.0, -1.75, 7.0, 1.75, 0.1)
    rect(pcbnew.F_Fab, 0.75, 1.75, 4.25, 4.75, 0.1)
    rect(pcbnew.F_SilkS, -2.1, -1.85, 7.1, 1.85, 0.15)
    rect(pcbnew.F_CrtYd, -2.25, -2.0, 7.25, 5.0, 0.05)
    fp.SetFPID(pcbnew.LIB_ID('ltm', NAME))
    fp.Reference().SetPosition(V(X0 + 2.6, Y0 + 2.5))
    for it in gs + ps:
        fp.Remove(it)

elif LANGKAH == 'isi':
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

elif LANGKAH == 'pustaka':
    fp = b.FindFootprintByReference('SW1')
    lib = pcbnew.FOOTPRINT(fp)
    lib.SetOrientation(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
    lib.SetPosition(V(0, 0))
    for p in lib.Pads():
        p.SetNetCode(0)
        p.Padstack().SetUnconnectedLayerMode(pcbnew.UNCONNECTED_LAYER_MODE_KEEP_ALL)
    lib.Reference().SetPosition(V(2.5, -2.8))
    lib.Value().SetPosition(V(2.5, 6.0))
    lib.Value().SetText(NAME)
    lib.SetLibDescription('Saklar geser SPDT MSK-12D19 tegak lurus (tuas sejajar PCB), 3 kaki jarak 2,5 mm, badan '
                          '9 x 3,5 x 3,5 mm (dari listing toko, cek dengan saklar asli). Tanpa kaki penahan.')
    lib.SetKeywords('switch slide SPDT MSK-12D19 MSK12D19')
    pcbnew.PCB_IO_KICAD_SEXPR().FootprintSave(libdir, lib)
    print('pustaka ok')
    sys.exit(0)

b.Save(f)
print(LANGKAH, 'ok')
