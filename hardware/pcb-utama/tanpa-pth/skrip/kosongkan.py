"""hapus jalur, via, pour GND, dan rule area 'potong leher GND' (persiapan routing ulang tanpa PTH)"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
keep = []
for t in list(b.GetTracks()):
    keep.append(t); b.Remove(t)
for z in list(b.Zones()):
    if not z.GetIsRuleArea() or z.GetZoneName() == "potong leher GND":
        keep.append(z); b.Remove(z)
pcbnew.SaveBoard(sys.argv[1], b)
print("sisa zone:", [z.GetZoneName() for z in b.Zones()])
