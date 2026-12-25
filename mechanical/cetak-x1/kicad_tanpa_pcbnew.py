"""Menjalankan gen_cetak_x1.py TANPA KiCad (mode tanpa GUI KiCad, 11/12/2026).

gen_cetak_x1.py membaca footprint ketiga PCB X1 lewat python KiCad 10 (pcbnew, C:\\Program Files\\KiCad\\10.0). Skrip ini
mengganti panggilan itu dengan pembaca .kicad_pcb (s-expression) sederhana yang menghasilkan data yang sama: posisi
footprint, kotak pembatas (gambar + pad, tanpa teks), pad (posisi, ukuran kotak, bor, PTH).

Dicek 11/12 terhadap STL buatan laptop (KiCad asli): 9 dari 10 STL sama persis bentuknya (titik, volume, luas);
sasis volume dan luas sama, beda hanya beberapa titik di tepi kepala benam lubang H1/H2 PCB utama (pembulatan).

Jalankan:  python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py
           python3 mechanical/cetak-x1/kicad_tanpa_pcbnew.py --dump   (cetak data footprint JSON saja)
Di Windows dengan KiCad 10 tetap pakai  py mechanical/cetak-x1/gen_cetak_x1.py
"""
import json, math, os, re, runpy, subprocess, sys

TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse(text):
    stack, cur = [], []
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append(cur)
            cur = []
        elif t == ')':
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0]


def kids(node, name):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == name]


def one(node, name):
    k = kids(node, name)
    return k[0] if k else None


def nums(node):
    return [float(v) for v in node[1:] if isinstance(v, str)]


def rot(lx, ly, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return lx * c + ly * s, -lx * s + ly * c


def footprints(path):
    root = parse(open(path, encoding='utf-8').read())
    out = []
    for fp in kids(root, 'footprint'):
        at = nums(one(fp, 'at'))
        fx, fy = at[0], at[1]
        fa = at[2] if len(at) > 2 else 0.0
        layer = one(fp, 'layer')[1]
        ref = ''
        for pr in kids(fp, 'property'):
            if pr[1] == 'Reference':
                ref = pr[2]
        for t in kids(fp, 'fp_text'):
            if t[1] == 'reference':
                ref = t[2]
        X = lambda lx, ly: (fx + rot(lx, ly, fa)[0], fy + rot(lx, ly, fa)[1])
        bx = []                                            # (x0, y0, x1, y1) KiCad (y ke bawah)

        def addpts(pts, w):
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            bx.append((min(xs) - w / 2, min(ys) - w / 2, max(xs) + w / 2, max(ys) + w / 2))
        for g in fp[1:]:
            if not isinstance(g, list) or g[0] not in ('fp_line', 'fp_rect', 'fp_circle', 'fp_arc', 'fp_poly'):
                continue
            st = one(g, 'stroke')
            w = nums(one(st, 'width'))[0] if st is not None and one(st, 'width') is not None else 0.0
            if g[0] in ('fp_line',):
                addpts([X(*nums(one(g, 'start'))), X(*nums(one(g, 'end')))], w)
            elif g[0] == 'fp_rect':
                (x0, y0), (x1, y1) = nums(one(g, 'start')), nums(one(g, 'end'))
                addpts([X(x0, y0), X(x1, y0), X(x1, y1), X(x0, y1)], w)
            elif g[0] == 'fp_circle':
                (cx, cy), (ex, ey) = nums(one(g, 'center')), nums(one(g, 'end'))
                r = math.hypot(ex - cx, ey - cy)
                c = X(cx, cy)
                addpts([(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)], w)
            elif g[0] == 'fp_arc':
                pts = [nums(one(g, k)) for k in ('start', 'mid', 'end')]
                addpts([X(*p) for p in pts], w)
            elif g[0] == 'fp_poly':
                addpts([X(*nums(xy)) for xy in kids(one(g, 'pts'), 'xy')], w)
        pads = []
        for pd in kids(fp, 'pad'):
            kind, shape = pd[2], pd[3]
            pat = nums(one(pd, 'at'))
            pa = pat[2] if len(pat) > 2 else 0.0           # orientasi pad absolut
            px, py = X(pat[0], pat[1])
            w, h = nums(one(pd, 'size'))[:2]
            if shape == 'circle':
                W = H = w
            else:
                c, s = abs(math.cos(math.radians(pa))), abs(math.sin(math.radians(pa)))
                W, H = w * c + h * s, w * s + h * c
            dr = one(pd, 'drill')
            d = 0.0
            if dr is not None:
                v = [x for x in dr[1:] if isinstance(x, str) and x != 'oval']
                d = float(v[0]) if v else 0.0
            pads.append(dict(p=(round(px - 200.0, 4), round(180.55 - py, 4)), s=[W, H], d=d, pth=kind == 'thru_hole'))
            bx.append((px - W / 2, py - H / 2, px + W / 2, py + H / 2))
        x0 = min(b[0] for b in bx); y0k = min(b[1] for b in bx); x1 = max(b[2] for b in bx); y1k = max(b[3] for b in bx)
        bb = [round(x0 - 200.0, 4), round(x1 - 200.0, 4), round(180.55 - y1k, 4), round(180.55 - y0k, 4)]
        out.append(dict(ref=ref, side='B' if layer.startswith('B.') else 'F', p=(round(fx - 200.0, 4), round(180.55 - fy, 4)),
                        bb=bb, pads=pads))
    return out



def main():
    here = os.path.dirname(os.path.abspath(__file__))
    if '--dump' in sys.argv:
        repo = os.path.normpath(os.path.join(here, '..', '..'))
        boards = {'utama': 'hardware/pcb-utama/pcb-utama.kicad_pcb', 'sensor': 'hardware/sensor-garis/sensor-garis.kicad_pcb',
                  'interface': 'hardware/board-interface/board-interface.kicad_pcb'}
        print(json.dumps({k: footprints(os.path.join(repo, v)) for k, v in boards.items()}))
        return
    run = subprocess.run

    def fake_run(args, *a, **k):                       # [KICAD_PY, "-c", KICAD_DUMP, arg] -> data dari pembaca ini
        if isinstance(args, list) and args and str(args[0]).lower().endswith('python.exe'):
            data = {key: footprints(path) for key, path in json.loads(args[-1]).items()}
            return subprocess.CompletedProcess(args, 0, stdout=json.dumps(data) + '\n', stderr='')
        return run(args, *a, **k)
    subprocess.run = fake_run
    target = os.path.join(here, 'gen_cetak_x1.py')
    sys.argv = [target]
    sys.path.insert(0, here)
    runpy.run_path(target, run_name='__main__')


if __name__ == '__main__':
    main()
