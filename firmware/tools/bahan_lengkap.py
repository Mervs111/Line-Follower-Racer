"""Satukan semua bahan data LFM-X1 jadi satu berkas Excel.

Pakai:
    python bahan_lengkap.py <folder bahan> [--keluar berkas.xlsx]

<folder bahan> berisi:
    csv/*.csv         satu sheet per berkas (baris pertama = judul kolom, kolom "sumber" kalau ada)
    *.md              tabel Markdown di dalamnya ikut jadi sheet (judul dari heading terdekat)
    grafik/*.png      ditempel di sheet "Grafik"

Sheet pertama "Daftar isi" berisi daftar sheet + asal datanya. Semua angka disalin apa adanya
dari berkas sumber; skrip ini tidak menghitung atau mengubah data.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XlImage
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

FONT = 'Arial'
ISI = Font(name=FONT, size=10)
TEBAL = Font(name=FONT, size=10, bold=True)
JUDUL = Font(name=FONT, size=12, bold=True)
ABU = PatternFill('solid', fgColor='D9D9D9')


def angka(teks):
    """Ubah teks jadi angka kalau memang angka murni (titik desimal); selain itu biarkan teks."""
    t = teks.strip()
    if re.fullmatch(r'-?\d+', t):
        try:
            return int(t)
        except ValueError:
            return t
    if re.fullmatch(r'-?\d+\.\d+', t):
        return float(t)
    return t


def nama_sheet(dasar, dipakai):
    bersih = re.sub(r'[\[\]:*?/\\]', ' ', dasar).strip()[:31] or 'Sheet'
    nama, n = bersih, 2
    while nama.lower() in dipakai:
        akhiran = f' {n}'
        nama = bersih[:31 - len(akhiran)] + akhiran
        n += 1
    dipakai.add(nama.lower())
    return nama


def tulis_tabel(ws, baris_awal, judul_kolom, isi):
    for j, k in enumerate(judul_kolom, 1):
        c = ws.cell(row=baris_awal, column=j, value=k)
        c.font, c.fill = TEBAL, ABU
        c.alignment = Alignment(wrap_text=True, vertical='top')
    for i, baris in enumerate(isi, baris_awal + 1):
        for j, v in enumerate(baris, 1):
            c = ws.cell(row=i, column=j, value=angka(v) if isinstance(v, str) else v)
            c.font = ISI
            c.alignment = Alignment(wrap_text=isinstance(c.value, str) and len(c.value) > 40,
                                    vertical='top')
    return baris_awal + len(isi) + 1


def lebar_kolom(ws):
    lebar = {}
    for baris in ws.iter_rows():
        for c in baris:
            if c.value is None:
                continue
            n = min(len(str(c.value)), 60)
            lebar[c.column] = max(lebar.get(c.column, 8), n + 2)
    for kol, w in lebar.items():
        ws.column_dimensions[get_column_letter(kol)].width = w


def baca_csv(berkas):
    with open(berkas, encoding='utf-8-sig', newline='') as f:
        baris = [b for b in csv.reader(f)]
    baris = [b for b in baris if any(x.strip() for x in b)]
    return (baris[0], baris[1:]) if baris else ([], [])


def tabel_md(berkas):
    """Kembalikan daftar (judul, kolom, isi) untuk tiap tabel Markdown di berkas."""
    hasil, judul, blok = [], berkas.stem, []
    baris = berkas.read_text(encoding='utf-8').splitlines() + ['']
    for b in baris:
        if b.lstrip().startswith('|'):
            blok.append(b)
            continue
        if blok:
            sel = [[x.strip().replace('**', '') for x in r.strip().strip('|').split('|')] for r in blok]
            sel = [r for r in sel if not all(re.fullmatch(r':?-{2,}:?', x) for x in r if x)]
            if len(sel) >= 2:
                hasil.append((judul, sel[0], sel[1:]))
            blok = []
        m = re.match(r'#+\s+(.*)', b)
        if m:
            judul = m.group(1).strip()
    return hasil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--keluar')
    ap.add_argument('--judul', default='Bahan data LFM-X1')
    a = ap.parse_args()
    folder = Path(a.folder)
    keluar = Path(a.keluar) if a.keluar else folder / 'bahan-data-lengkap.xlsx'

    wb = Workbook()
    daftar = wb.active
    daftar.title = 'Daftar isi'
    dipakai = {'daftar isi'}
    isi_daftar = []

    for berkas in sorted((folder / 'csv').glob('*.csv')):
        kolom, isi = baca_csv(berkas)
        if not kolom:
            continue
        ws = wb.create_sheet(nama_sheet(berkas.stem, dipakai))
        tulis_tabel(ws, 1, kolom, isi)
        ws.freeze_panes = 'A2'
        lebar_kolom(ws)
        isi_daftar.append((ws.title, f'csv/{berkas.name}', f'{len(isi)} baris'))

    for berkas in sorted(folder.glob('*.md')):
        tabel = tabel_md(berkas)
        if not tabel:
            continue
        ws = wb.create_sheet(nama_sheet('md ' + berkas.stem, dipakai))
        r = 1
        for judul, kolom, isi in tabel:
            ws.cell(row=r, column=1, value=judul).font = JUDUL
            r = tulis_tabel(ws, r + 1, kolom, isi) + 1
        lebar_kolom(ws)
        isi_daftar.append((ws.title, berkas.name, f'{len(tabel)} tabel'))

    gambar = sorted((folder / 'grafik').glob('*.png')) if (folder / 'grafik').is_dir() else []
    if gambar:
        ws = wb.create_sheet(nama_sheet('Grafik', dipakai))
        r = 1
        for g in gambar:
            ws.cell(row=r, column=1, value=g.stem).font = JUDUL
            img = XlImage(str(g))
            skala = min(1.0, 900 / img.width)
            img.width, img.height = int(img.width * skala), int(img.height * skala)
            ws.add_image(img, f'A{r + 1}')
            r += int(img.height / 20) + 4
        isi_daftar.append((ws.title, 'grafik/*.png', f'{len(gambar)} gambar'))

    daftar['A1'] = a.judul
    daftar['A1'].font = Font(name=FONT, size=14, bold=True)
    daftar['A2'] = ('Semua angka disalin dari berkas sumber (kolom "sumber" di tiap sheet). '
                    'Data uji asli, simulasi, dan perhitungan dipisah per sheet.')
    daftar['A2'].font = ISI
    tulis_tabel(daftar, 4, ['Sheet', 'Asal', 'Isi'], isi_daftar)
    lebar_kolom(daftar)

    keluar.parent.mkdir(parents=True, exist_ok=True)
    wb.save(keluar)
    print(keluar)


if __name__ == '__main__':
    sys.exit(main())
