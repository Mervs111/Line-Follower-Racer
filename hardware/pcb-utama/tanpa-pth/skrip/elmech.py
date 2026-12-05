"""Penyesuaian ke ketentuan cetak ELMECH PCB, Surabaya (05/12/2026, info user).

  "$KPY" elmech.py <board> via|j1|pour|isi      (satu langkah per proses, lihat sw1_msk.py)

Ketentuan: jalur >= 0,5; lubang >= 0,6; jarak antar jalur >= 0,35; jarak polygon >= 0,8; PDF hitam-putih tanpa
mirror; belum bisa through hole.
- via  (PCB utama saja): via ENC_R_B (207,05; 148,06) ada di bawah plastik socket ESP32 baris pin 16-30 (0,96 mm dari
       garis pin; plastik selebar 2,54). Pindah ke (203,25; 149,8): tembaga via 0,53 mm di luar plastik socket dan di
       luar badan elco C1 (r 3,15).
- j1  (PCB utama saja): J1 baterai geser 2,5 mm ke kiri supaya via ENC_R_B tidak di courtyard/badan J1. BAT+ dipendekkan,
       pad GND J1 tersambung ke pour (sambungan penuh, seperti sebelumnya) dan ke jalur GND lama.
- pour: jarak pour (zona bernet) 0,7 -> 0,8 mm. Dipakai untuk PCB utama dan board interface.
- isi : isi ulang zona.
"""
import sys
import pcbnew

f, LANGKAH = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(f)
MM, mm = pcbnew.FromMM, pcbnew.ToMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))
B, F = pcbnew.B_Cu, pcbnew.F_Cu

if LANGKAH == 'via':
    NET = 'ENC_R_B'
    VIA = (203.25, 149.8)
    T = [(t, t.GetClass(), t.GetNetname(),
          (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2)),
          (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))) for t in b.GetTracks()]
    lama = [{(207.05, 148.06), (208.55, 149.56)}, {(208.55, 149.56), (217.75, 149.56)},   # F.Cu
            {(206.05, 149.06), (207.05, 148.06)}, {(203.25, 149.06), (206.05, 149.06)}]   # B.Cu
    buang = [r[0] for r in T if r[2] == NET and r[1] == 'PCB_TRACK' and {r[3], r[4]} in lama]
    buang += [r[0] for r in T if r[2] == NET and r[1] == 'PCB_VIA' and r[3] == (207.05, 148.06)]
    assert len(buang) == 5, len(buang)
    def jalur(layer, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(0.5)); t.SetLayer(layer); t.SetNet(b.FindNet(NET))
            b.Add(t)
    jalur(B, (203.25, 149.06), VIA)
    jalur(F, VIA, (203.49, 149.56), (217.75, 149.56))
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(*VIA)); v.SetWidth(F, MM(1.8)); v.SetDrill(MM(0.8)); v.SetNet(b.FindNet(NET))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    b.Add(v)
    for t in buang:
        b.Remove(t)
elif LANGKAH == 'j1':
    fp = b.FindFootprintByReference('J1')
    fp.Move(V(-2.5, 0))
    T = [(t, t.GetNetname(), (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2)),
          (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))) for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
    lama = [{(184.85, 151.66), (198.35, 151.66)}, {(198.35, 151.66), (198.75, 151.95)}]
    buang = [r[0] for r in T if r[1] == 'BAT+' and {r[2], r[3]} in lama]
    assert len(buang) == 2, len(buang)
    def jalur(net, w, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(B); t.SetNet(b.FindNet(net))
            b.Add(t)
    jalur('BAT+', 0.8, (184.85, 151.66), (195.85, 151.66), (196.25, 151.95))
    jalur('GND', 0.5, (198.75, 151.95), (200.75, 151.25))
    for t in buang:
        b.Remove(t)
elif LANGKAH == 'pour':
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetCode() > 0:
            z.SetLocalClearance(MM(0.8))
            print('zona', z.GetNetname(), 'jarak 0,8')
elif LANGKAH == 'isi':
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(f)
print(LANGKAH, 'ok')
