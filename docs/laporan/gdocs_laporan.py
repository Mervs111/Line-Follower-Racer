"""Menulis isi laporan (isi() di gen_laporan.py) langsung ke Google Docs kelompok, lewat konektor Google Docs.

Google Docs-nya dibuat user dari template (.docx -> "Simpan sebagai Google Dokumen"), jadi paragraf ke-i Google Docs
= paragraf ke-i template (76 paragraf, daftar isi tidak dihitung). Skrip ini tidak memanggil API sendiri: ia
mencetak JSON batchUpdate yang lalu dikirim lewat alat update_doc konektor.

    python docs/laporan/gdocs_laporan.py ASLI.json --rencana
    python docs/laporan/gdocs_laporan.py ASLI.json --batch K --kini KINI.json > batch.json

ASLI.json = hasil read_doc SEBELUM batch pertama; semua posisi dihitung dari sini. Paragraf template diproses
dari bawah ke atas, jadi bagian dokumen di atas paragraf yang belum diproses tidak bergeser. KINI.json = read_doc
terbaru: dipakai untuk revisionId dan untuk mengecek bahwa bagian yang belum diproses masih sama dengan ASLI.
Gambar diambil Google dari raw.githubusercontent.com (repo publik), jadi file gambar harus sudah di-push.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_laporan import WD_ALIGN_PARAGRAPH, isi, segmen  # noqa: E402

CM = 28.3465  # pt per cm
LEBAR_TEKS = 424.0  # pt, lebar bidang tulis (A4, margin 3,5 / 2,5 cm)
RAW = "https://raw.githubusercontent.com/mervs111/line-follower-racer/main/"
RATA = {WD_ALIGN_PARAGRAPH.LEFT: "START", WD_ALIGN_PARAGRAPH.CENTER: "CENTER",
        WD_ALIGN_PARAGRAPH.RIGHT: "END", WD_ALIGN_PARAGRAPH.JUSTIFY: "JUSTIFIED"}
BATAS_BATCH = 26000  # karakter JSON per panggilan update_doc


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def rng(a, b):
    return {"startIndex": a, "endIndex": b}


def pt(x):
    return {"magnitude": round(x, 2), "unit": "PT"}


class Par:
    def __init__(self, fmt):
        self.fmt = fmt
        self.runs = []  # (teks, tebal, miring, kuning, ukuran)
        self.daftar = None
        self.img = None

    def teks(self):
        return "".join(r[0] for r in self.runs)


class Tabel:
    def __init__(self, rows, lebar, garis, kepala):
        self.rows, self.lebar, self.garis, self.kepala = rows, lebar, garis, kepala


class PenulisGD:
    """API sama dengan Penulis (gen_laporan.py), tapi hanya mencatat blok."""

    def __init__(self, T, i):
        self.T, self.i, self.blok = T, i, []

    def runs(self, par, teks, size=None, bold=False, italic=False, asing=True):
        for s, b, it, k in segmen(teks, bold, italic, asing):
            par.runs.append((s.replace("\n", "\u000b"), b, it, k, size))
        return par

    def par(self, teks="", align=None, size=None, bold=False, italic=False, after=None, before=None,
            keep=False, line=None, indent=None, hanging=None):
        p = Par(dict(align=align, after=after, before=before, keep=keep, line=line, indent=indent, hanging=hanging))
        self.blok.append(p)
        return self.runs(p, teks, size=size, bold=bold, italic=italic)

    def sub(self, teks):
        return self.par(teks, bold=True, keep=True, before=6, after=3)

    def daftar(self, butir, angka=False):
        self.T.n_daftar += 1
        for k, t in enumerate(butir):
            self.par(t, after=3 if k < len(butir) - 1 else 6).daftar = (self.T.n_daftar, angka)

    def page_break(self):
        self.T.pb_sebelum(self.i + 1)

    def caption(self, label, teks, keep=False):
        p = self.par(after=6, before=3, align=WD_ALIGN_PARAGRAPH.CENTER, keep=keep, line=1.0)
        self.runs(p, label + " ", size=10, bold=True, asing=False)
        self.runs(p, teks, size=10)
        return p

    def tabel(self, baris, lebar, kepala=True, size=9.5, garis=True, rata=None):
        rows = []
        for r, isi_baris in enumerate(baris):
            row = []
            for c, val in enumerate(isi_baris):
                al = rata[c] if rata and rata[c] is not None else WD_ALIGN_PARAGRAPH.LEFT
                if kepala and r == 0:
                    al = WD_ALIGN_PARAGRAPH.CENTER
                p = Par(dict(align=al, after=1, before=1, line=1.0))
                self.runs(p, val, size=size, bold=(kepala and r == 0))
                row.append(p)
            rows.append(row)
        self.blok.append(Tabel(rows, lebar, garis, kepala))

    def gambar(self, path, lebar_cm, label, teks):
        p = self.par(align=WD_ALIGN_PARAGRAPH.CENTER, keep=True, line=1.0, after=0, before=6)
        p.img = (RAW + path, lebar_cm)
        self.caption(label, teks)


def paragraf_doc(doc):
    """Paragraf tingkat atas (tanpa daftar isi): list dict s, e, teks, pb (indeks page break)."""
    out = []
    for el in doc["tabs"][0]["documentTab"]["body"]["content"]:
        p = el.get("paragraph")
        if not p:
            continue
        teks, pb = "", []
        for x in p["elements"]:
            if "pageBreak" in x:
                pb.append(x["startIndex"])
            elif "textRun" in x:
                teks += x["textRun"]["content"]
            else:
                teks += "￼"
        out.append(dict(s=el["startIndex"], e=el["endIndex"], teks=teks.rstrip("\n"), pb=pb))
    return out


class TemplateGD:
    def __init__(self, doc):
        import docx
        tpl = [p.text for p in docx.Document(str(Path(__file__).resolve().parent / "template-laporan-pjbl.docx"))
               .paragraphs]
        self.P = paragraf_doc(doc)
        assert len(self.P) == len(tpl) == 76, (len(self.P), len(tpl))
        for i, (a, b) in enumerate(zip(self.P, tpl)):
            assert a["teks"].replace("\ufffc", "").strip() == b.strip(), (i, a["teks"], b)
        self.ops = defaultdict(list)
        self.n_daftar = 0

    def ganti(self, i, teks):
        self.ops[i].append(("ganti", teks))

    def hapus(self, i):
        self.ops[i].append(("hapus", None))

    def buang_pb(self, i):
        self.ops[i].append(("buang_pb", None))

    def pb_depan(self, i):
        self.ops[i].append(("pb_depan", None))

    def pb_sebelum(self, i):
        self.ops[i].append(("pb_sebelum", None))

    def kata_kunci(self, i, label, teks):
        self.ops[i].append(("kata_kunci", (label, teks)))

    def judul_lampiran(self, i, teks):
        self.ops[i].append(("judul_lampiran", teks))

    def penulis(self, i):
        w = PenulisGD(self, i)
        self.ops[i].append(("tulis", w))
        return w

    # ---------------------------------------------------------------- permintaan per paragraf template
    def permintaan(self, i):
        P = self.P[i]
        s, e = P["s"], P["e"]
        ops = self.ops[i]
        jenis = [k for k, _ in ops]
        R = []
        if "hapus" in jenis:
            assert jenis == ["hapus"], (i, jenis)
            return [{"deleteContentRange": {"range": rng(s, e)}}]
        for k, a in ops:
            if k == "tulis":
                R += self.tulis(a, e - 1)
        pb_belakang = [x for x in P["pb"] if x > s]  # page break sesudah teks paragraf
        pbb = "pb_sebelum" in jenis
        if "buang_pb" in jenis or "pb_depan" in jenis:
            for x in sorted(pb_belakang, reverse=True):
                R.append({"deleteContentRange": {"range": rng(x, x + 1)}})
            pbb = pbb or ("pb_depan" in jenis and pb_belakang and s not in P["pb"])
        if pbb:
            R.append({"updateParagraphStyle": {"range": rng(s, s + 1), "paragraphStyle": {"pageBreakBefore": True},
                                               "fields": "pageBreakBefore"}})
        for k, a in ops:
            if k in ("ganti", "judul_lampiran"):
                assert not P["pb"] and "\ufffc" not in P["teks"], i
                L, lama = u16(a), u16(P["teks"])
                R.append({"insertText": {"location": {"index": s}, "text": a}})
                if lama:
                    R.append({"deleteContentRange": {"range": rng(s + L, s + L + lama)}})
                if k == "judul_lampiran":
                    R += [{"deleteParagraphBullets": {"range": rng(s, s + L + 1)}},
                          {"updateParagraphStyle": {"range": rng(s, s + L + 1), "paragraphStyle": {
                              "indentStart": pt(0), "indentFirstLine": pt(0), "keepWithNext": True,
                              "spaceAbove": pt(6)}, "fields": "indentStart,indentFirstLine,keepWithNext,spaceAbove"}},
                          {"updateTextStyle": {"range": rng(s, s + L), "textStyle": {"bold": True},
                                               "fields": "bold"}}]
            elif k == "kata_kunci":
                label, teks = a
                assert P["teks"].startswith(label), P["teks"]
                x = s + u16(label)
                sisa = u16(P["teks"]) - u16(label)
                R += [{"deleteContentRange": {"range": rng(x, x + sisa)}},
                      {"insertText": {"location": {"index": x}, "text": teks}},
                      {"updateTextStyle": {"range": rng(x, x + u16(teks)), "textStyle": {"italic": True},
                                           "fields": "bold,italic"}}]
        return R

    def tulis(self, w, c0):
        R, paras, seg = [], [], []
        c, kosong = c0, False
        tunda = []  # [indeks, teks]: sisipan teks berurutan digabung jadi satu insertText

        def sisip(idx, t):
            if tunda and tunda[0] + u16(tunda[1]) == idx:
                tunda[1] += t
            else:
                lepas()
                tunda[:] = [idx, t]

        def lepas():
            if tunda and tunda[1]:
                R.append({"insertText": {"location": {"index": tunda[0]}, "text": tunda[1]}})
            tunda.clear()

        def catat(p, start):
            x = start
            for t, b, it, k, size in p.runs:
                seg.append((x, x + u16(t), dict(b=b, i=it, k=k, z=size)))
                x += u16(t)

        for b in w.blok:
            if isinstance(b, Par) and b.img:
                assert not b.runs
                if kosong:
                    pos = c
                else:
                    sisip(c, "\n")
                    pos = c + 1
                lepas()
                url, lebar = b.img
                R.append({"insertInlineImage": {"location": {"index": pos}, "uri": url,
                                                "objectSize": {"width": pt(lebar * CM)}}})
                c, kosong = pos + 1, False
                paras.append((pos, c + 1, b))
            elif isinstance(b, Par):
                t = b.teks()
                if kosong:
                    pos = c
                    if t:
                        sisip(c, t)
                else:
                    sisip(c, "\n" + t)
                    pos = c + 1
                c, kosong = pos + u16(t), False
                paras.append((pos, c + 1, b))
                catat(b, pos)
            else:
                assert not kosong, "dua tabel berurutan"
                lepas()
                nr, nc = len(b.rows), len(b.rows[0])
                R.append({"insertTable": {"rows": nr, "columns": nc, "location": {"index": c}}})
                S, stride = c + 1, 2 * nc + 1

                def dasar(r, k):
                    return S + 3 + r * stride + 2 * k
                for r in range(nr - 1, -1, -1):
                    for k in range(nc - 1, -1, -1):
                        t = b.rows[r][k].teks()
                        if t:
                            R.append({"insertText": {"location": {"index": dasar(r, k)}, "text": t}})
                geser = 0
                for r in range(nr):
                    for k in range(nc):
                        p = b.rows[r][k]
                        st = dasar(r, k) + geser
                        paras.append((st, st + u16(p.teks()) + 1, p))
                        catat(p, st)
                        geser += u16(p.teks())
                R += self.gaya_tabel(b, S)
                c, kosong = S + 2 + nr * stride + geser, True
        lepas()
        akhir = c + 1
        semua = rng(c0 + 1, akhir)
        R += [{"deleteParagraphBullets": {"range": semua}},
              {"updateParagraphStyle": {"range": semua, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                                        "fields": "namedStyleType,alignment,lineSpacing,indentStart,indentFirstLine,"
                                                  "indentEnd,spaceAbove,spaceBelow,keepWithNext,keepLinesTogether"}},
              {"updateTextStyle": {"range": semua, "textStyle": {},
                                   "fields": "bold,italic,underline,strikethrough,smallCaps,backgroundColor,"
                                             "foregroundColor,fontSize,weightedFontFamily,baselineOffset,link"}}]
        # gaya paragraf: tiap kelompok sifat digabung untuk paragraf berurutan bernilai sama
        gp = [(st, en, gaya_par(p)) for st, en, p in paras]
        for kel in (("lineSpacing", "spaceAbove", "spaceBelow"), ("keepWithNext",), ("indentStart", "indentFirstLine")):
            for st, en, v in gabung([(st, en, {k: g[k] for k in kel if k in g}) for st, en, g in gp]):
                R.append({"updateParagraphStyle": {"range": rng(st, en), "paragraphStyle": v, "fields": ",".join(v)}})
        # perataan: tiap rangkaian paragraf berperataan diberi nilai terbanyak, lalu pengecualiannya
        al = [(st, en, g.get("alignment")) for st, en, g in gp]
        dasar = []
        for st, en, v in al:
            if v and dasar and dasar[-1][3] == en_prev:
                dasar[-1][1] = en
                dasar[-1][2].append(v)
                dasar[-1][3] = en
            elif v:
                dasar.append([st, en, [v], en])
            en_prev = en
        for st, en, vs, _ in dasar:
            utama = max(set(vs), key=vs.count)
            R.append({"updateParagraphStyle": {"range": rng(st, en), "paragraphStyle": {"alignment": utama},
                                               "fields": "alignment"}})
            beda = [(a, b_, {"alignment": v} if v != utama else {}) for a, b_, v in al if st <= a and b_ <= en]
            for a, b_, v in gabung(beda):
                R.append({"updateParagraphStyle": {"range": rng(a, b_), "paragraphStyle": v, "fields": "alignment"}})
        daftar = {}
        for st, en, p in paras:
            if p.daftar:
                a = daftar.setdefault(p.daftar, [st, en])
                a[1] = en
        for (n, angka), (st, en) in sorted(daftar.items(), key=lambda x: x[1][0]):
            R.append({"createParagraphBullets": {"range": rng(st, en), "bulletPreset":
                      "NUMBERED_DECIMAL_ALPHA_ROMAN" if angka else "BULLET_DISC_CIRCLE_SQUARE"}})
        # gaya teks: rentang bersambung dengan nilai sama digabung
        for kunci, gaya in (("b", lambda v: {"bold": True}), ("i", lambda v: {"italic": True}),
                            ("k", lambda v: {"backgroundColor": {"color": {"rgbColor": {"red": 1, "green": 1}}}}),
                            ("z", lambda v: {"fontSize": pt(v)})):
            cur = None
            for a, b_, g in seg + [(None, None, {kunci: None})]:
                v = g[kunci]
                if cur and v == cur[2]:
                    cur[1] = b_
                    continue
                if cur and cur[2]:
                    ts = gaya(cur[2])
                    R.append({"updateTextStyle": {"range": rng(cur[0], cur[1]), "textStyle": ts,
                                                  "fields": ",".join(ts)}})
                cur = [a, b_, v]
        return R

    def gaya_tabel(self, b, S):
        nr, nc = len(b.rows), len(b.rows[0])
        loc = {"index": S}
        skala = min(1.0, LEBAR_TEKS / (sum(b.lebar) * CM))
        R = [{"updateTableColumnProperties": {"tableStartLocation": loc, "columnIndices": [k],
                                              "tableColumnProperties": {"widthType": "FIXED_WIDTH",
                                                                        "width": pt(w * CM * skala)},
                                              "fields": "widthType,width"}} for k, w in enumerate(b.lebar)]
        sel = {"paddingTop": pt(1.5), "paddingBottom": pt(1.5)}
        if not b.garis:
            g = {"color": {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}, "width": pt(0),
                 "dashStyle": "SOLID"}
            sel.update(borderTop=g, borderBottom=g, borderLeft=g, borderRight=g)

        def rentang(r0, nr_):
            return {"tableCellLocation": {"tableStartLocation": loc, "rowIndex": r0, "columnIndex": 0},
                    "rowSpan": nr_, "columnSpan": nc}
        R.append({"updateTableCellStyle": {"tableRange": rentang(0, nr), "tableCellStyle": sel,
                                           "fields": ",".join(sel)}})
        if b.kepala:
            R.append({"updateTableCellStyle": {"tableRange": rentang(0, 1), "tableCellStyle": {
                "backgroundColor": {"color": {"rgbColor": {"red": 0.851, "green": 0.851, "blue": 0.851}}}},
                "fields": "backgroundColor"}})
        return R


def gabung(items):
    """(awal, akhir, dict) berurutan -> rentang gabungan untuk dict sama yang tidak kosong."""
    out = []
    for st, en, v in items:
        if v and out and out[-1][2] == v and out[-1][3]:
            out[-1][1] = en
        else:
            out.append([st, en, v, bool(v)])
    return [(st, en, v) for st, en, v, _ in out if v]


def gaya_par(p):
    f = p.fmt
    g = {}
    if f.get("align") is not None:
        g["alignment"] = RATA[f["align"]]
    if f.get("line"):
        g["lineSpacing"] = round(f["line"] * 100)
    if f.get("before") is not None:
        g["spaceAbove"] = pt(f["before"])
    if f.get("after") is not None:
        g["spaceBelow"] = pt(f["after"])
    if f.get("keep"):
        g["keepWithNext"] = True
    if f.get("indent") is not None and not p.daftar:
        ind = f["indent"] * CM
        gantung = (f.get("hanging") or 0) * CM
        if f.get("hanging") and f["hanging"] == f["indent"]:
            ind = gantung = 36.0  # hanging indent = tab stop bawaan Google Docs (36 pt)
        g["indentStart"] = pt(ind)
        g["indentFirstLine"] = pt(ind - gantung)
    return g


def rencana(T):
    urut = sorted(T.ops, key=lambda i: -T.P[i]["s"])
    batch = [[75], [74, 73, 72]]  # batch kecil dulu untuk menguji (daftar, gambar, tabel)
    urut = [i for i in urut if i not in (75, 74, 73, 72)]
    cur, ukuran = [], 0
    for i in urut:
        n = len(json.dumps(T.permintaan(i), ensure_ascii=False, separators=(",", ":")))
        if cur and ukuran + n > BATAS_BATCH:
            batch.append(cur)
            cur, ukuran = [], 0
        cur.append(i)
        ukuran += n
    batch.append(cur)
    return batch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("asli")
    ap.add_argument("--rencana", action="store_true")
    ap.add_argument("--batch", type=int)
    ap.add_argument("--kini")
    a = ap.parse_args()
    asli = json.load(open(a.asli, encoding="utf-8"))["content"]
    T = TemplateGD(asli)
    isi(T)
    batch = rencana(T)
    if a.rencana:
        for k, b in enumerate(batch):
            n = sum(len(json.dumps(T.permintaan(i), ensure_ascii=False, separators=(",", ":"))) for i in b)
            print(f"batch {k}: paragraf {b}  {n} karakter, {sum(len(T.permintaan(i)) for i in b)} permintaan")
        return
    k = a.batch
    kini = json.load(open(a.kini, encoding="utf-8"))["content"]
    batas = min((T.P[i]["s"] for b in batch[:k] for i in b), default=10 ** 9)
    sekarang = {(p["s"], p["e"], p["teks"]) for p in paragraf_doc(kini)}
    for p in T.P:
        if p["e"] <= batas:
            assert (p["s"], p["e"], p["teks"]) in sekarang, ("dokumen berubah di", p)
    req = [r for i in batch[k] for r in T.permintaan(i)]
    out = {"requests": req, "writeControl": {"requiredRevisionId": kini["revisionId"]}}
    print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
