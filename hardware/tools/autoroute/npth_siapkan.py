"""Ubah ekspor.json (`x2_router.py ekspor`) untuk PCB tanpa PTH (tempat cetak di Surabaya, 04/12/2026).

  py -I -X utf8 npth_siapkan.py <ekspor.json> <ekspor-npth.json> [pad-atas.json] [courtyard.json]

courtyard.json (opsional, dari `npth_courtyard.py`): kotak badan komponen yang tidak boleh berisi via (permintaan user
04/12: via harus di luar badan komponen supaya mudah disolder atas-bawah).

pad-atas.json (opsional, dari `npth_pad_atas.py`): titik pad THT yang kakinya kelihatan dari atas (resistor aksial,
dioda, TO-92, kapasitor keping) dan boleh disolder di kedua sisi seperti via; pad itu tetap FB.

Lubang tidak berlapis tembaga: kaki THT hanya tersambung ke tembaga sisi solder (B.Cu). Maka:
- pad THT jadi rintangan B.Cu milik net-nya sendiri + rintangan F.Cu "#tht" (net lain, termasuk net-nya sendiri):
  jalur F.Cu tidak boleh menyentuh pad THT mana pun, karena sambungan di atas tertutup badan socket/JST/tombol;
- ujung sambungan di pad THT hanya boleh di B.Cu.
Sisi atas tinggal untuk penyeberangan antar-via (tiap via = kawat/kaki resistor disolder di kedua sisi), jadi
x2_cari dijalankan dengan LAPIS=*:B dan VIA_COST tinggi supaya via sesedikit mungkin.
"""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf8"))
atas = json.load(open(sys.argv[3], encoding="utf8")) if len(sys.argv) > 3 else []
# lubang.json (opsional, env LUBANG, dari npth_lubang.py): cincin F.Cu pad tertutup dibuang, rintangan F.Cu tinggal
# lubangnya. Jari-jari rintangan = r_bor + HOLE_CLR - CLR, karena router memakai jarak CLR untuk semua rintangan.
import os
lubang = json.load(open(os.environ["LUBANG"], encoding="utf8")) if os.environ.get("LUBANG") else []
HOLE_CLR, CLR = float(os.environ.get("HOLE_CLR", 0.45)), float(os.environ.get("CLR", 0.7))


def bor(x, y):
    return next((d for a, b, d in lubang if abs(x - a) < 0.05 and abs(y - b) < 0.05), None)


def di_atas(x, y):
    return any(abs(x - a) < 0.05 and abs(y - b) < 0.05 for a, b in atas)


def pusat(kind, data):
    return (data[0], data[1]) if kind == "circ" else ((data[0] + data[2]) / 2, (data[1] + data[3]) / 2)
items = []
n_tht = 0
BUANG = set(filter(None, os.environ.get("BUANG_NET", "").split(",")))   # net yang tidak dirouting, mis. AUX
d["pasang"] = [p for p in d["pasang"] if p["net"] not in BUANG]
for n, lay, kind, data, smd in d["items"]:
    if n != "#lubang" and not smd and lay == "FB" and not di_atas(*pusat(kind, data)):
        n_tht += 1
        items.append([n, "B", kind, data, smd])
        cx, cy = pusat(kind, data)
        d_bor = bor(cx, cy)
        if d_bor:
            items.append(["#tht", "F", "circ", [cx, cy, max(0.05, d_bor / 2 + HOLE_CLR - CLR)], smd])
        else:
            items.append(["#tht", "F", kind, data, smd])
    else:
        items.append([n, lay, kind, data, smd])
d["items"] = items
n_u = 0
for p in d["pasang"]:
    for u in (p["A"], p["B"]):
        if u["jenis"] == "pad" and u["lay"] == "FB" and not di_atas(*u["anchor"]):
            u["lay"] = "B"
            n_u += 1
if len(sys.argv) > 4:
    for ref, x0, y0, x1, y1 in json.load(open(sys.argv[4], encoding="utf8")):
        d["area"].append(["FB", [x0, y0, x1, y1], False, True])
json.dump(d, open(sys.argv[2], "w", encoding="utf8"))
print(f"{n_tht} pad THT dikunci ke B.Cu, {n_u} ujung sambungan dipindah ke B.Cu, {len(d['pasang'])} sambungan")
