"""Mengganti "A. Perhitungan rancangan" di Google Doc laporan dengan bagian perhitungan lengkap (perhitungan() di
gen_laporan.py, 11/12/2026). Skrip hanya mencetak JSON batchUpdate; dikirim lewat alat update_doc konektor.

    python docs/laporan/gdocs_perhitungan.py KINI.json --rencana
    python docs/laporan/gdocs_perhitungan.py KINI.json --hapus      > b.json   # langkah 1
    python docs/laporan/gdocs_perhitungan.py KINI.json --sisip K    > b.json   # langkah 2, K = 0, 1, ...

KINI.json = read_doc terbaru (baca ulang sebelum tiap batch). Langkah 1 menomori ulang tabel/gambar sesudah bagian
A (Tabel 2.4-2.6 -> 2.15-2.17, Gambar 2.1-2.3 -> 2.4-2.6) lalu menghapus bagian A lama. Langkah 2 menyisipkan
potongan bagian baru tepat sesudah judul "Project yang Terselesaikan", dari potongan terakhir ke pertama, jadi
indeks judul tidak bergeser. Gambar diambil Google dari raw.githubusercontent.com: push dulu.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdocs_laporan import Par, PenulisGD, TemplateGD, paragraf_doc, rng  # noqa: E402
from gen_laporan import perhitungan  # noqa: E402

BATAS = 30000  # karakter JSON per panggilan update_doc
JUDUL = "Project yang Terselesaikan"
LAMA_A, B = "A. Perhitungan rancangan", "B. Elektronik dan PCB"
NOMOR = [("Tabel 2.6", "Tabel 2.17"), ("Tabel 2.5", "Tabel 2.16"), ("Tabel 2.4", "Tabel 2.15"),
         ("Gambar 2.3", "Gambar 2.6"), ("Gambar 2.2", "Gambar 2.5"), ("Gambar 2.1", "Gambar 2.4")]


def blok_baru():
    T = TemplateGD.__new__(TemplateGD)
    T.n_daftar = 0
    w = PenulisGD(T, None)
    perhitungan(w)
    return T, w.blok


def potong(T, blok, c0):
    """Bagi blok di depan subjudul ("A." atau "1."-"9."), digabung sampai batas ukuran JSON."""
    bagian, cur = [], []
    for b in blok:
        if isinstance(b, Par) and re.match(r"^([A-Z]|\d)\. ", b.teks()) and b.fmt.get("keep") and cur:
            bagian.append(cur)
            cur = []
        cur.append(b)
    bagian.append(cur)
    ukur = lambda bl: len(json.dumps(tulis(T, bl, c0), ensure_ascii=False, separators=(",", ":")))  # noqa: E731
    out = [bagian[0]]
    for bg in bagian[1:]:
        if ukur(out[-1] + bg) <= BATAS:
            out[-1] = out[-1] + bg
        else:
            out.append(bg)
    return out


def tulis(T, bl, c0):
    w = PenulisGD(T, None)
    w.blok = bl
    return T.tulis(w, c0)


def cari(P, teks):
    k = [i for i, p in enumerate(P) if p["teks"].strip() == teks]
    assert len(k) == 1, (teks, k)
    return k[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kini")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rencana", action="store_true")
    g.add_argument("--hapus", action="store_true")
    g.add_argument("--sisip", type=int)
    a = ap.parse_args()
    doc = json.load(open(a.kini, encoding="utf-8"))["content"]
    P = paragraf_doc(doc)
    h = cari(P, JUDUL)
    c0 = P[h]["e"] - 1
    T, blok = blok_baru()
    ptg = potong(T, blok, c0)
    if a.rencana:
        for k, bl in enumerate(ptg):
            n = len(json.dumps(tulis(T, bl, c0), ensure_ascii=False, separators=(",", ":")))
            print(f"potongan {k}: {bl[0].teks()[:40]!r} ... {len(bl)} blok, {n} karakter")
        return
    if a.hapus:
        ia, ib = cari(P, LAMA_A), cari(P, B)
        assert ia == h + 1, "bagian A lama tidak tepat sesudah judul"
        sA, sB = P[ia]["s"], P[ib]["s"]
        teks_doc = "".join(p["teks"] + "\n" for p in P[:ib])
        for lama, _ in NOMOR:
            assert lama not in teks_doc, (lama, "muncul sebelum bagian B")
        req = [{"replaceAllText": {"containsText": {"text": x, "matchCase": True}, "replaceText": y}}
               for x, y in NOMOR]
        req.append({"deleteContentRange": {"range": rng(sA, sB)}})
    else:
        k = a.sisip
        assert 0 <= k < len(ptg)
        # potongan sesudahnya (k+1) harus sudah ada tepat sesudah judul; untuk potongan terakhir: bagian B
        nxt = P[h + 1]["teks"].strip()
        harap = B if k == len(ptg) - 1 else ptg[k + 1][0].teks().strip()
        assert nxt == harap, (nxt, harap)
        req = tulis(T, ptg[k], c0)
    print(json.dumps({"requests": req, "writeControl": {"requiredRevisionId": doc["revisionId"]}},
                     ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
