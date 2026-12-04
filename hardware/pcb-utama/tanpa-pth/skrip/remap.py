"""tukar net pin ESP32 kendali TB6612 (urutan sejajar dengan pin TB6612 1-7, 04/12)"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
BARU = {"28": "PWMA", "27": "AIN2", "26": "AIN1", "25": "STBY", "24": "BIN1", "23": "BIN2", "22": "PWMB"}
u1 = b.FindFootprintByReference("U1")
for q in u1.Pads():
    if q.GetNumber() in BARU:
        q.SetNet(b.FindNet(BARU[q.GetNumber()]))
pcbnew.SaveBoard(sys.argv[1], b)
print({q.GetNumber(): q.GetNetname() for q in u1.Pads() if q.GetNumber() in BARU})
