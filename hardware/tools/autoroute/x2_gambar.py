"""gambar ekspor + hasil x2_cari.py (pad, jalur tetap, rute, via, titik tabrakan) ke PNG untuk mencari letak masalah:
  py -I x2_gambar.py <ekspor.json> <jalur.json> <keluaran.png> [x0 x1 y0 y1]
jalur.json boleh {"rute": []} untuk melihat papan saja. Butuh matplotlib (python sistem)."""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

d = json.load(open(sys.argv[1], encoding="utf8"))
j = json.load(open(sys.argv[2], encoding="utf8"))
fig, ax = plt.subplots(figsize=(22, 13), dpi=110)
ol = d["outline"] + [d["outline"][0]]
ax.plot([p[0] for p in ol], [p[1] for p in ol], "k-", lw=1)
for net, lay, kind, data, *_ in d["items"]:
    col = {"F": "#d33", "B": "#33d", "FB": "#a6a"}.get(lay, "#888")
    if kind == "rect":
        x0, y0, x1, y1 = data
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, alpha=0.35, ec=col))
    else:
        ax.add_patch(Circle((data[0], data[1]), data[2], fc=col, alpha=0.35, ec=col))
    if net and kind == "rect" and lay != "FB":
        ax.text((data[0] + data[2]) / 2, (data[1] + data[3]) / 2, net.replace("Net-(", "").replace(")", ""), fontsize=5,
                ha="center", va="center", clip_on=True)
for net, L, kind, dd in d.get("jalur", []):
    if kind == "seg":
        (x1, y1), (x2, y2), hw = dd
        ax.plot([x1, x2], [y1, y2], "-", color="#f99" if L == "F" else "#9bf", lw=hw * 8, alpha=0.7, solid_capstyle="round")
    else:
        ax.add_patch(Circle((dd[0], dd[1]), dd[2], fc="#fe8", ec="#999", lw=0.5))
for x in j["rute"]:
    for L, x1, y1, x2, y2, w in x["tracks"]:
        ax.plot([x1, x2], [y1, y2], "-", color="#e33" if L == "F" else "#36f", lw=w * 4, alpha=0.8,
                solid_capstyle="round")
    for vx, vy in x["vias"]:
        ax.add_patch(Circle((vx, vy), 0.65, fc="#fc0", ec="k", lw=0.5))
    for tx, ty in x.get("tabrak", []):
        ax.plot(tx, ty, "x", color="k", ms=9, mew=2)
    if x["tracks"]:
        L, x1, y1, x2, y2, w = x["tracks"][len(x["tracks"]) // 2]
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, x["net"], fontsize=6, color="#060", clip_on=True)
if len(sys.argv) > 4:
    x0, x1, y0, y1 = map(float, sys.argv[4:8])
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0)
else:
    ax.invert_yaxis()
ax.set_aspect("equal")
nv = sum(len(x["vias"]) for x in j["rute"])
ax.set_title(f"{sys.argv[2]}: {nv} via, merah = F.Cu, biru = B.Cu, x = tabrakan")
plt.savefig(sys.argv[3], bbox_inches="tight")
