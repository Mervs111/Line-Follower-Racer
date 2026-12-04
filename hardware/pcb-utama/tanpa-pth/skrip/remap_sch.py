"""Tukar label global kendali TB6612 di sisi ESP32 skematik PCB utama (04/12/2026, percobaan tanpa PTH).

  py remap_sch.py <pcb-utama.kicad_sch>

Pin ESP32 28..22 dibuat sejajar dengan pin modul TB6612 1..7, sama dengan `remap.py` untuk papan.
Label sisi ESP32 ada di x 228,6 (y 177,8 .. 193,04); label sisi TB6612 (x 175,26) tidak diubah.
"""
import re
import sys

p = sys.argv[1]
s = open(p, encoding="utf8").read()
BARU = {"177.8": "PWMB", "180.34": "BIN2", "182.88": "BIN1", "185.42": "STBY", "187.96": "AIN1", "190.5": "AIN2",
        "193.04": "PWMA"}
n = 0


def ganti(m):
    global n
    if m.group(2) == "228.6" and m.group(3) in BARU:
        n += 1
        return m.group(0).replace(f'"{m.group(1)}"', f'"{BARU[m.group(3)]}"', 1)
    return m.group(0)


s = re.sub(r'\(global_label "(PWMA|PWMB|AIN1|AIN2|BIN1|BIN2|STBY)"\s*\(shape \w+\)\s*\(at ([\d.\-]+) ([\d.\-]+) \d+\)',
           ganti, s)
assert n == 7, n
open(p, "w", encoding="utf8").write(s)
print("label ESP32 diganti:", n)
