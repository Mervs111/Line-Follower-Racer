"""Mengisi template laporan PjBL (template-laporan-pjbl.docx, dari Drive kelompok) menjadi laporan LFM X1.

    python docs/laporan/gen_laporan.py            # -> docs/laporan/Laporan-PjBL-P01-Kel5.docx

Isi laporan ada di isi(T). T = adaptor template: TemplateDocx (di sini, menulis .docx) atau adaptor Google Docs di
gdocs_laporan.py (menulis langsung ke Google Docs kelompok lewat konektor). Ubah isi hanya di isi().

Isi diambil dari charter, perhitungan, hasil simulasi, dan status repo. Bagian yang belum ada datanya (hasil uji di
robot, peran anggota, foto, NIP) ditandai kuning [[...]], jangan dihapus sebelum diisi data asli.
Sesudah membuka di Word: klik kanan Daftar Isi -> Update Field (nomor halaman bergeser).
Butuh: python-docx.
"""
import re
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
TPL = HERE / "template-laporan-pjbl.docx"
OUT = HERE / "Laporan-PjBL-P01-Kel5.docx"

JUDUL = ("ROBOT LINE TRACER MICRO (LFM X1): LINE TRACER EDUKASI BERBASIS ESP32 DENGAN PATH PLANNING "
         "DAN PEMROGRAMAN BLOK")
TANGGAL_STATUS = "5 Desember 2026"

# istilah asing yang dimiringkan otomatis di teks biasa
ASING = ["line tracer", "line follower", "path planning", "reverse engineering", "firmware", "encoder", "library",
         "block coding", "extension", "driver", "multiplexer", "pre-defined map by index", "skid plate", "holder",
         "charger", "buck converter", "header", "socket", "render", "Project Based Learning", "slow-motion",
         "plated through hole", "breadboard", "pull-up", "flowchart", "dual-core", "software", "hardware"]
RE_ASING = re.compile(r"(?<![\w/.-])(" + "|".join(re.escape(a) for a in sorted(ASING, key=len, reverse=True))
                      + r")(?![\w/-])")
# **tebal**, [[isian kuning]], ~~miring~~
RE_TOKEN = re.compile(r"(\*\*.+?\*\*|\[\[.+?\]\]|~~.+?~~)")


def segmen(teks, bold=False, italic=False, asing=True):
    """Pecah teks bertanda jadi potongan (teks, tebal, miring, kuning). Dipakai kedua adaptor."""
    for tok in RE_TOKEN.split(teks):
        if not tok:
            continue
        b, i, kuning = bold, italic, False
        if tok.startswith("**"):
            tok, b = tok[2:-2], True
        elif tok.startswith("[["):
            tok, kuning = "[" + tok[2:-2] + "]", True
        elif tok.startswith("~~"):
            tok, i = tok[2:-2], True
        bagian = RE_ASING.split(tok) if (asing and not i) else [tok]
        for k, s in enumerate(bagian):
            if s:
                yield s, b, (i or k % 2 == 1), kuning


def dxa(cm):
    return str(int(round(cm * 567)))


class Penulis:
    """Menyisipkan paragraf/tabel/gambar berurutan sesudah elemen jangkar."""

    def __init__(self, doc, jangkar):
        self.doc = doc
        self.cur = jangkar
        abstrak = {n.get(qn("w:numId")): n.find(qn("w:abstractNumId")).get(qn("w:val"))
                   for n in doc.part.numbering_part.element.findall(qn("w:num"))}
        self.abs_peluru = abstrak["1"]
        self.abs_angka = abstrak["4"]

    # ---------------------------------------------------------------- dasar
    def _p(self):
        p = OxmlElement("w:p")
        self.cur.addnext(p)
        self.cur = p
        return Paragraph(p, self.doc._body)

    def runs(self, par, teks, size=None, bold=False, italic=False, asing=True):
        for s, b, i, kuning in segmen(teks, bold, italic, asing):
            r = par.add_run(s)
            r.bold = b or None
            r.italic = i or None
            if size:
                r.font.size = Pt(size)
            if kuning:
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        return par

    def par(self, teks="", align=None, size=None, bold=False, italic=False, after=None, before=None,
            keep=False, line=None, indent=None, hanging=None):
        p = self._p()
        self.runs(p, teks, size=size, bold=bold, italic=italic)
        f = p.paragraph_format
        if align is not None:
            f.alignment = align
        if after is not None:
            f.space_after = Pt(after)
        if before is not None:
            f.space_before = Pt(before)
        if keep:
            f.keep_with_next = True
        if line:
            f.line_spacing = line
        if indent is not None:
            f.left_indent = Cm(indent)
        if hanging is not None:
            f.first_line_indent = Cm(-hanging)
        return p

    def sub(self, teks):
        return self.par(teks, bold=True, keep=True, before=6, after=3)

    def _num_baru(self, abstrak):
        num_el = self.doc.part.numbering_part.element
        nid = max(int(n.get(qn("w:numId"))) for n in num_el.findall(qn("w:num"))) + 1
        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(nid))
        a = OxmlElement("w:abstractNumId")
        a.set(qn("w:val"), abstrak)
        num.append(a)
        ov = OxmlElement("w:lvlOverride")
        ov.set(qn("w:ilvl"), "0")
        so = OxmlElement("w:startOverride")
        so.set(qn("w:val"), "1")
        ov.append(so)
        num.append(ov)
        num_el.append(num)
        return nid

    def daftar(self, butir, angka=False):
        nid = self._num_baru(self.abs_angka) if angka else 1
        for k, t in enumerate(butir):
            p = self.par(t, after=3 if k < len(butir) - 1 else 6)
            numPr = p._p.get_or_add_pPr().get_or_add_numPr()
            numPr.get_or_add_ilvl().val = 0
            numPr.get_or_add_numId().val = nid
            p.paragraph_format.left_indent = Cm(1.27)
            p.paragraph_format.first_line_indent = Cm(-0.63)

    def page_break(self):
        p = self._p()
        r = OxmlElement("w:r")
        br = OxmlElement("w:br")
        br.set(qn("w:type"), "page")
        r.append(br)
        p._p.append(r)

    # ---------------------------------------------------------------- tabel & gambar
    def caption(self, label, teks, keep=False):
        p = self.par(after=6, before=3, align=WD_ALIGN_PARAGRAPH.CENTER, keep=keep, line=1.0)
        self.runs(p, label + " ", size=10, bold=True, asing=False)
        self.runs(p, teks, size=10)
        return p

    def tabel(self, baris, lebar, kepala=True, size=9.5, garis=True, rata=None):
        t = self.doc.add_table(rows=len(baris), cols=len(lebar))
        tbl = t._tbl
        self.cur.addnext(tbl)
        self.cur = tbl
        pr = tbl.tblPr
        for tag in ("w:tblW", "w:jc", "w:tblBorders", "w:tblLayout"):
            for old in pr.findall(qn(tag)):
                pr.remove(old)
        w = OxmlElement("w:tblW")
        w.set(qn("w:w"), dxa(sum(lebar)))
        w.set(qn("w:type"), "dxa")
        pr.append(w)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        pr.append(jc)
        if garis:
            bd = OxmlElement("w:tblBorders")
            for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
                e = OxmlElement("w:" + s)
                e.set(qn("w:val"), "single")
                e.set(qn("w:sz"), "4")
                e.set(qn("w:space"), "0")
                e.set(qn("w:color"), "808080")
                bd.append(e)
            pr.append(bd)
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        pr.append(lay)
        urutan = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
                  "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar",
                  "tblLook", "tblCaption", "tblDescription"]
        anak = sorted(pr, key=lambda e: urutan.index(e.tag.split("}")[1]))
        for e in anak:
            pr.append(e)  # append memindahkan elemen: hasilnya urut sesuai skema
        for i, gc in enumerate(tbl.tblGrid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), dxa(lebar[i]))
        for r, isi in enumerate(baris):
            row = t.rows[r]
            if kepala and r == 0:
                trPr = row._tr.get_or_add_trPr()
                h = OxmlElement("w:tblHeader")
                trPr.append(h)
            for c, val in enumerate(isi):
                cell = t.cell(r, c)
                cell.width = Cm(lebar[c])
                p = cell.paragraphs[0]
                self.runs(p, val, size=size, bold=(kepala and r == 0))
                f = p.paragraph_format
                f.space_after = Pt(1)
                f.space_before = Pt(1)
                f.line_spacing = 1.0
                f.alignment = (rata[c] if rata and rata[c] is not None else WD_ALIGN_PARAGRAPH.LEFT)
                if kepala and r == 0:
                    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    tcPr = cell._tc.get_or_add_tcPr()
                    shd = OxmlElement("w:shd")
                    shd.set(qn("w:val"), "clear")
                    shd.set(qn("w:color"), "auto")
                    shd.set(qn("w:fill"), "D9D9D9")
                    tcPr.append(shd)
        return t

    def gambar(self, path, lebar_cm, label, teks):
        p = self.par(align=WD_ALIGN_PARAGRAPH.CENTER, keep=True, line=1.0, after=0, before=6)
        p.add_run().add_picture(str(REPO / path), width=Cm(lebar_cm))
        self.caption(label, teks)


def hapus(p):
    p._p.getparent().remove(p._p)


def buang_page_break(p):
    for br in p._p.xpath('.//w:br[@w:type="page"]'):
        r = br.getparent()
        r.getparent().remove(r)


def ganti_teks(p, teks):
    p.runs[0].text = teks
    for r in p.runs[1:]:
        if not r._r.xpath(".//w:br"):
            r.text = ""


class TemplateDocx:
    """Adaptor template .docx: i = nomor paragraf template (d.paragraphs sebelum diubah)."""

    def __init__(self, path):
        self.d = docx.Document(str(path))
        self.P = list(self.d.paragraphs)
        assert self.P[5].text.strip() == "JUDUL PROJECT" and self.P[37].text == "KONSEP UMUM", \
            "template berubah, cek indeks"

    def ganti(self, i, teks):
        ganti_teks(self.P[i], teks)

    def hapus(self, i):
        hapus(self.P[i])

    def buang_pb(self, i):
        buang_page_break(self.P[i])

    def pb_depan(self, i):
        """Page break di dalam paragraf i dipindah jadi 'page break before'."""
        buang_page_break(self.P[i])
        self.P[i].paragraph_format.page_break_before = True

    def kata_kunci(self, i, label, teks):
        kk = self.P[i].runs[0]
        kk.text = label
        r = self.d.add_paragraph().add_run(teks)
        r.italic = True
        r._r.getparent().remove(r._r)
        kk._r.addnext(r._r)
        hapus(self.d.paragraphs[-1])

    def judul_lampiran(self, i, teks):
        p = self.P[i]
        pPr = p._p.pPr
        for tag in ("w:numPr", "w:ind"):
            for e in pPr.findall(qn(tag)):
                pPr.remove(e)
        ganti_teks(p, teks)
        p.runs[0].bold = True
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)

    def penulis(self, i):
        return Penulis(self.d, self.P[i]._p)

    def simpan(self, out):
        self.d.save(str(out))


def perhitungan(w):
    """II.2 A: perancangan dan perhitungan (gaya bab perancangan mekanik robot arm kelompok lain, 11/12/2026).

    Angka dari docs/perhitungan-motor.md (dihitung ulang dengan massa konsep v19, jarak ban 97 mm, pull-up 12k),
    mechanical/konsep-v19/gen_konsep.py (massa, titik berat), dan RobotConfig.h (konstanta firmware)."""
    C, R = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT
    w.sub("A. Perancangan dan perhitungan")
    w.par("Perancangan LFM X1 bertujuan menghasilkan robot yang mampu mengikuti garis hitam selebar 2 cm, mengenali "
          "persimpangan, dan menjalankan rute per indeks dengan kecepatan rata-rata minimal 0,5 m/s, dengan biaya "
          "dan cara perakitan yang tetap terjangkau. Perancangan meliputi penentuan konfigurasi robot, pemeriksaan "
          "dimensi dan massa terhadap batas lomba, pemilihan motor beserta kebutuhan torsinya, keseimbangan robot, "
          "resolusi encoder dan sensor, serta kebutuhan daya.")
    w.par("Nilai rancangan tidak ditentukan sembarang, melainkan mempertimbangkan batas robot pada guidebook IARC "
          "tingkat SD [2], sasaran terukur pada Project Charter, batas anggaran Rp1.000.000, serta keterbatasan "
          "proses manufaktur (PCB tanpa plated through hole dan cetak 3D). Hasil perhitungan dipakai langsung sebagai "
          "konstanta firmware. Nilai yang masih berupa asumsi disebutkan pada tiap tabel dan akan diganti dengan hasil "
          "ukur setelah robot dirakit.")

    # ---------------------------------------------------------------- 1. konfigurasi
    w.sub("1. Konfigurasi robot")
    w.par("LFM X1 memakai penggerak diferensial: dua roda di kiri dan kanan digerakkan motor masing-masing, "
          "sedangkan bagian depan bertumpu pada satu titik tumpu. Robot membelok dengan membedakan kecepatan roda "
          "kiri dan kanan, sehingga tidak memerlukan mekanisme kemudi. Seluruh PCB dan baterai dipasang pada satu "
          "sasis skid plate cetak 3D yang dekat dengan lantai. Susunan subsistem robot dirangkum pada Tabel 2.3, "
          "sedangkan bentuk keseluruhan dan susunan pemasangannya ditunjukkan pada Gambar 2.1 dan Gambar 2.2.")
    w.caption("Tabel 2.3", "Konfigurasi dan fungsi subsistem robot", keep=True)
    w.tabel([
        ["Subsistem", "Komponen", "Fungsi"],
        ["Penggerak", "2 motor N20 6 V 500 RPM dengan encoder; roda Ø34 × 18 mm (velg cetak 3D dan ban TPU)",
         "Menggerakkan robot, membelok dengan selisih kecepatan kiri–kanan, mengukur jarak dan sudut"],
        ["Tumpuan depan", "Ball caster (pada cetakan uji diganti skid cetak 3D di bawah PCB sensor)",
         "Titik tumpu ketiga dan penjaga jarak sensor ke lantai"],
        ["Sensor garis", "12 QRE1113GR pada PCB sensor berbentuk jangkar, multiplexer CD74HC4067M",
         "Membaca posisi garis dan pola persimpangan"],
        ["Pengendali", "ESP32 DevKit", "Kendali PID 1 kHz, pembacaan encoder, rute, dan menu"],
        ["Driver motor", "TB6612FNG", "Mengatur arah dan kecepatan dua motor dengan PWM 20 kHz"],
        ["Catu daya", "2 sel Li-ion 18650 seri (2S), BMS 2S, charger USB-C, buck converter MP1584",
         "6,4–8,4 V untuk motor, 5 V untuk sensor dan logika"],
        ["Antarmuka", "OLED 0,96 inci, 5 tombol, buzzer", "Menu, kalibrasi, dan informasi baterai"],
        ["Badan", "Sasis skid plate dan rangka board interface cetak 3D (PLA/PETG)",
         "Dudukan PCB, motor, dan baterai"],
    ], [2.6, 6.6, 5.8])
    w.gambar("docs/laporan/gambar/v19-belakang.png", 13, "Gambar 2.1",
             "Model 3D LFM X1 (konsep v19) tampak perspektif dari belakang")
    w.gambar("docs/laporan/gambar/v19-urai.png", 14, "Gambar 2.2", "Gambar urai susunan pemasangan LFM X1")

    # ---------------------------------------------------------------- 2. dimensi dan massa
    w.sub("2. Dimensi dan massa")
    w.par("Ukuran dan massa robot diperiksa terhadap batas pada guidebook [2]. Dimensi diambil dari model 3D konsep "
          "v19, sedangkan massa diperoleh dari penjumlahan perkiraan massa setiap komponen (rinciannya pada Tabel "
          "2.8). Hasil pemeriksaan ditunjukkan pada Tabel 2.4.")
    w.caption("Tabel 2.4", "Pemeriksaan dimensi dan massa terhadap batas lomba", keep=True)
    w.tabel([
        ["Parameter", "Rancangan", "Batas guidebook", "Sisa"],
        ["Panjang", "207,6 mm", "250 mm", "42,4 mm"],
        ["Lebar (sisi luar ban)", "115,0 mm", "200 mm", "85,0 mm"],
        ["Tinggi (puncak OLED)", "51,4 mm", "100 mm", "48,6 mm"],
        ["Massa, kantong pemberat kosong", "±318 g", "350 g", "±32 g"],
        ["Massa, kantong pemberat berisi 4 mur M8", "±339 g", "350 g", "±11 g"],
    ], [6.2, 3.0, 3.0, 2.8], rata=[None, C, C, C])
    w.par("", after=0)
    w.par("Seluruh dimensi masih di bawah batas. Sisa massa dengan pemberat hanya ±11 g, sehingga robot perlu "
          "ditimbang setelah dirakit sebelum pemberat dipasang.")

    # ---------------------------------------------------------------- 3. kecepatan
    w.sub("3. Kecepatan dan tegangan motor")
    w.par("Motor yang tersedia di pasaran dengan encoder adalah N20 6 V 500 RPM dengan rasio gearbox 30 : 1. "
          "Kecepatan maksimum teoritis robot dihitung dari kecepatan putar motor tanpa beban (n) dan diameter "
          "roda (D):")
    w.par("~~v = π · D · n / 60 = π · 0,034 · 500 / 60 ≈ 0,89 m/s~~", align=C)
    w.par("Untuk sasaran 0,5 m/s, roda cukup berputar n = 0,5 · 60 / (π · 0,034) ≈ 281 RPM, yaitu 56% dari "
          "putaran tanpa beban. Pada beban rated (300 RPM menurut listing) kecepatan masih 0,53 m/s, sehingga "
          "sasaran tetap tercapai walaupun motor dibebani penuh.")
    w.par("Motor 6 V dipasok baterai 2S yang tegangannya 6,4–8,4 V. Supaya tegangan rata-rata motor tidak "
          "melebihi 6 V dan kecepatan robot tidak berubah mengikuti kondisi baterai, duty PWM maksimum dibatasi "
          "sebesar PWMmaks = 6,0 / Vbat berdasarkan tegangan baterai yang dibaca ADC, seperti pada Tabel 2.5.")
    w.caption("Tabel 2.5", "Batas duty PWM motor terhadap tegangan baterai", keep=True)
    w.tabel([
        ["Kondisi baterai", "Vbat", "PWMmaks = 6,0 / Vbat", "Nilai PWM 8 bit"],
        ["Penuh (4,2 V per sel)", "8,4 V", "71,4%", "182 / 255"],
        ["Nominal (3,7 V per sel)", "7,4 V", "81,1%", "207 / 255"],
        ["Batas bawah (3,2 V per sel)", "6,4 V", "93,8%", "239 / 255"],
    ], [5.2, 2.4, 4.2, 3.2], rata=[None, C, C, C])
    w.par("", after=0)

    # ---------------------------------------------------------------- 4. torsi
    w.sub("4. Kebutuhan torsi motor")
    w.par("Perhitungan torsi dilakukan untuk memastikan motor mampu mempercepat robot dari diam sampai mendekati "
          "kecepatan maksimum. Gaya yang harus diatasi adalah gaya untuk percepatan dan hambatan gulir roda. "
          "Massa yang dipakai adalah massa terbesar, yaitu dengan pemberat, dibulatkan ke atas. Parameter "
          "perhitungan ditunjukkan pada Tabel 2.6.")
    w.caption("Tabel 2.6", "Parameter perhitungan torsi motor", keep=True)
    w.tabel([
        ["Parameter", "Simbol", "Nilai"],
        ["Massa robot dengan pemberat (339 g, dibulatkan)", "m", "0,34 kg"],
        ["Jari-jari roda (34 / 2)", "r", "17 mm"],
        ["Percepatan rancangan: 0 → 0,9 m/s dalam 0,5 s (0,9 / 0,5)", "a", "1,8 m/s²"],
        ["Koefisien hambatan gulir ban di banner (asumsi)", "Crr", "0,02"],
        ["Percepatan gravitasi", "g", "9,81 m/s²"],
        ["Faktor keamanan", "SF", "2"],
        ["Torsi rated N20 500 RPM (listing)", "τrated", "0,20 kgf·cm"],
        ["Torsi stall N20 500 RPM (listing)", "τstall", "0,45 kgf·cm"],
    ], [9.0, 2.2, 3.8], rata=[None, C, C])
    w.par("", after=0)
    w.caption("Tabel 2.7", "Perhitungan torsi kebutuhan per roda", keep=True)
    w.tabel([
        ["Besaran", "Rumus", "Hasil"],
        ["Gaya percepatan", "Fa = m · a = 0,34 · 1,8", "0,612 N"],
        ["Hambatan gulir", "Frr = Crr · m · g = 0,02 · 0,34 · 9,81", "0,067 N"],
        ["Gaya dorong total", "F = Fa + Frr", "0,679 N"],
        ["Torsi total di kedua roda", "τ = F · r = 0,679 · 17", "11,54 N·mm"],
        ["Torsi per roda", "τ / 2", "5,77 N·mm"],
        ["**Torsi rancangan per roda**", "**SF · τ / 2 = 2 · 5,77**", "**11,54 N·mm ≈ 0,118 kgf·cm**"],
    ], [4.6, 6.2, 4.2], rata=[None, None, C])
    w.par("", after=0)
    w.par("Dengan 1 kgf·cm = 98,07 N·mm, torsi rancangan setara 0,118 kgf·cm per roda. Torsi rated motor "
          "0,20 kgf·cm adalah 1,7 kali torsi rancangan yang sudah memuat faktor keamanan 2, dan torsi stall "
          "0,45 kgf·cm adalah 3,8 kalinya. Dengan demikian motor N20 500 RPM memenuhi kebutuhan torsi. Saat robot "
          "melaju rata, motor hanya melawan hambatan gulir, sehingga bekerja dekat putaran tanpa bebannya.")

    # ---------------------------------------------------------------- 5. keseimbangan
    w.sub("5. Keseimbangan dan batas percepatan")
    w.par("Baterai diletakkan di belakang poros roda, sedangkan PCB dan sensor berada di depan poros (Gambar 2.3). "
          "Akibatnya titik berat robot hanya sedikit di depan poros roda. Saat robot berakselerasi, gaya inersia "
          "pada titik berat cenderung mengangkat hidung robot. Hidung mulai terangkat bila momen gaya inersia "
          "terhadap titik kontak roda melebihi momen berat robot, sehingga percepatan terbesar sebelum hidung "
          "terangkat (amaks) adalah:")
    w.gambar("docs/laporan/gambar/v19-samping.png", 14, "Gambar 2.3",
             "Model LFM X1 tampak samping: baterai di belakang poros roda, PCB dan sensor di depan")
    w.par("~~m · a · zG > m · g · yG   →   amaks = g · yG / zG~~", align=C)
    w.par("yG adalah jarak titik berat di depan poros roda dan zG adalah tinggi titik berat dari lantai. Keduanya "
          "dihitung dari massa dan letak setiap kelompok komponen, yaitu yG = Σ(m · y) / Σm dan zG = Σ(m · z) / Σm, "
          "dengan rincian pada Tabel 2.8. Massa setiap komponen masih perkiraan dan belum ditimbang.")
    w.caption("Tabel 2.8", "Massa dan letak titik berat kelompok komponen", keep=True)
    w.tabel([
        ["Kelompok komponen", "m (g)", "y (mm)", "z (mm)", "m · y (g·mm)", "m · z (g·mm)"],
        ["Baterai 2 × 18650, holder, strap, baut holder", "109,0", "−41,0", "22,5", "−4.469,0", "2.449,6"],
        ["Charger USB-C, BMS 2S, kabel baterai", "13,0", "−63,4", "26,5", "−824,7", "344,5"],
        ["2 motor N20 dengan encoder dan 2 roda", "36,0", "0,0", "17,0", "0,0", "612,0"],
        ["Sasis cetak 3D (skid plate, dudukan motor, dinding belakang, kantong pemberat)", "55,5", "2,8", "13,6",
         "153,7", "755,8"],
        ["PCB utama, ESP32, TB6612FNG, MP1584, konektor", "48,5", "50,6", "21,0", "2.454,1", "1.017,7"],
        ["Board interface, OLED, tombol, rangka interface", "20,0", "56,2", "37,5", "1.124,0", "749,8"],
        ["PCB sensor dan komponennya", "10,0", "110,0", "5,6", "1.100,0", "56,0"],
        ["Ball caster", "8,0", "72,0", "5,0", "576,0", "40,0"],
        ["Baut, mur, spacer, kabel", "18,0", "50,6", "16,7", "910,0", "300,0"],
        ["**Jumlah tanpa pemberat**", "**318,0**", "**yG = 3,2**", "**zG = 19,9**", "**1.024,1**", "**6.325,4**"],
        ["Pemberat 4 mur M8", "20,8", "91,8", "18,5", "1.908,4", "384,8"],
        ["**Jumlah dengan pemberat**", "**338,8**", "**yG = 8,7**", "**zG = 19,8**", "**2.932,5**", "**6.710,2**"],
    ], [5.4, 1.5, 1.9, 1.9, 2.2, 2.1], rata=[None, R, R, R, R, R], size=9)
    w.par("", after=0)
    w.par("Keterangan: y diukur dari poros roda, positif ke depan; z diukur dari lantai. Letak tiap kelompok adalah "
          "rata-rata berbobot letak komponen penyusunnya pada model 3D.", size=10)
    w.par("Tanpa pemberat diperoleh amaks = 9,81 · 3,2 / 19,9 ≈ 1,6 m/s². Nilai ini lebih kecil daripada "
          "percepatan rancangan 1,8 m/s² pada Tabel 2.6, artinya hidung robot dapat terangkat saat start dan sensor "
          "kehilangan garis. Karena itu ditempuh dua langkah: firmware membatasi percepatan sebesar 0,8 m/s² "
          "(konstanta ACCEL_MAX_MM_S2), dan hidung sasis diberi dua kantong pemberat yang dapat diisi 4 mur M8. "
          "Hasilnya ditunjukkan pada Tabel 2.9, dengan beban tumpuan depan = yG / 72 mm (letak ball caster).")
    w.caption("Tabel 2.9", "Hasil perhitungan keseimbangan robot", keep=True)
    w.tabel([
        ["Kondisi", "Massa", "yG", "zG", "Beban tumpuan depan", "amaks", "Faktor keamanan (amaks / 0,8)"],
        ["Kantong pemberat kosong", "±318 g", "3,2 mm", "19,9 mm", "4,5%", "1,6 m/s²", "2,0"],
        ["Berisi 4 mur M8", "±339 g", "8,7 mm", "19,8 mm", "12,0%", "4,3 m/s²", "5,4"],
    ], [3.6, 1.7, 1.6, 1.7, 2.2, 1.9, 2.3], rata=[None, C, C, C, C, C, C])
    w.par("", after=0)
    w.par("Dengan batas percepatan 0,8 m/s², torsi yang dibutuhkan saat start juga turun menjadi ±2,9 N·mm per "
          "roda (tanpa faktor keamanan). Batas percepatan akan dinaikkan bertahap saat uji sampai hidung mulai "
          "terangkat, lalu diturunkan 20%.")

    # ---------------------------------------------------------------- 6. encoder
    w.sub("6. Encoder dan belok 90°")
    w.par("Sesuai arahan dosen, robot tidak memakai IMU. Belok 90° di persimpangan diukur dari putaran roda oleh "
          "encoder, lalu dikunci kembali ke garis oleh sensor. Resolusi pengukuran jarak dan sudut ditunjukkan "
          "pada Tabel 2.10.")
    w.caption("Tabel 2.10", "Perhitungan resolusi encoder", keep=True)
    w.tabel([
        ["Parameter", "Simbol", "Nilai"],
        ["Pulsa encoder per putaran poros motor (asumsi, menunggu konfirmasi penjual)", "PPR", "7"],
        ["Rasio gearbox (listing)", "i", "30 : 1"],
        ["Hitungan per putaran roda, dibaca kuadratur ×4 (7 · 30 · 4)", "CPR", "840"],
        ["Jarak per hitungan (π · 34 / 840)", "Δs", "0,127 mm"],
        ["Jarak antar tengah ban (model 3D)", "b", "97 mm"],
        ["Busur tiap roda saat putar di tempat 90° ((π / 2) · (97 / 2))", "s90", "76,2 mm"],
        ["Hitungan encoder per belok 90° (76,2 / 0,127)", "N90", "599"],
        ["Resolusi sudut belok (90 / 599)", "–", "0,15° per hitungan"],
        ["Laju hitungan pada 500 RPM (500 / 60 · 840)", "–", "7.000 per detik per roda"],
    ], [9.4, 1.8, 3.8], rata=[None, C, C])
    w.par("", after=0)
    w.par("Resolusi 0,15° jauh lebih halus daripada kebutuhan belok pada simpang T 90°. Laju 7.000 hitungan per "
          "detik dibaca oleh penghitung pulsa perangkat keras ESP32 (PCNT), sehingga tidak membebani prosesor.")

    # ---------------------------------------------------------------- 7. sensor
    w.sub("7. Sensor garis dan posisi garis")
    w.par("Dua belas sensor disusun di sepanjang busur PCB sensor dengan jarak 8 mm. Setiap nilai sensor "
          "dinormalisasi menjadi vi = 0–1000 berdasarkan hasil kalibrasi, lalu posisi garis dihitung sebagai "
          "rata-rata berbobot koordinat x sensor (xi) dan diskalakan terhadap koordinat sensor terluar (x12):")
    w.par("~~p = 1000 · (Σ vi · xi / Σ vi) / x12~~", align=C)
    w.par("Nilai p berada pada rentang −1000 sampai +1000 (positif berarti garis di kanan robot). Parameter "
          "geometri sensor ditunjukkan pada Tabel 2.11.")
    w.caption("Tabel 2.11", "Parameter geometri dan pembacaan sensor garis", keep=True)
    w.tabel([
        ["Parameter", "Simbol", "Nilai"],
        ["Jumlah sensor", "N", "12"],
        ["Jarak antar sensor di sepanjang busur", "–", "8 mm"],
        ["Koordinat x sensor 1–6 (sensor 7–12 simetris, bertanda positif)", "xi",
         "−41,39; −35,26; −28,01; −20,19; −12,22; −4,25 mm"],
        ["Lebar jangkauan baca (2 · 41,39)", "–", "82,8 mm"],
        ["Jarak sensor di depan poros roda", "–", "114,7–126,3 mm"],
        ["Lebar garis (guidebook)", "–", "20 mm"],
        ["Sensor yang melihat garis sekaligus (20 / 8)", "–", "2–3 sensor"],
        ["Satuan posisi (41,39 / 1000)", "–", "0,041 mm"],
        ["Sasaran akurasi 2 mm dalam satuan posisi (2 / 0,041)", "–", "±48"],
        ["Waktu baca 12 sensor lewat multiplexer (12 · ±30 µs)", "–", "±0,36 ms"],
        ["Jarak tempuh per siklus kendali 1 ms pada 0,5 m/s", "–", "0,5 mm"],
    ], [8.2, 1.6, 5.2], rata=[None, C, C])
    w.par("", after=0)
    w.par("Karena garis 20 mm selalu menutupi 2–3 sensor, rata-rata berbobot dapat menentukan posisi di antara "
          "dua sensor, bukan hanya melompat per 8 mm. Pembacaan 12 sensor (±0,36 ms) juga muat dalam satu siklus "
          "kendali 1 ms.")

    # ---------------------------------------------------------------- 8. rangkaian dan daya
    w.sub("8. Rangkaian dan daya")
    w.par("Nilai komponen pasif dihitung dari tegangan kerja masing-masing bagian. Keluaran buck converter MP1584 "
          "diatur 5,35 V supaya rel +5 V setelah dioda pelindung D1 (turun ±0,35 V) bernilai ±5,0 V. Beberapa "
          "resistor dipasang 12 kΩ karena nilai rancangan (10 kΩ dan 33 kΩ) ukuran 0805 tidak tersedia; "
          "perhitungan pada Tabel 2.12 memakai nilai yang dipasang.")
    w.caption("Tabel 2.12", "Perhitungan komponen rangkaian", keep=True)
    w.tabel([
        ["Bagian", "Perhitungan", "Hasil"],
        ["Arus LED IR sensor (R 220 Ω, VF ±1,2 V [4])", "I = (5,0 − 1,2) / 220",
         "17,3 mA per sensor (maks. 50 mA); 207 mA untuk 12 sensor"],
        ["Daya resistor LED (0805, 125 mW)", "P = I² · R = 0,0173² · 220", "66 mW"],
        ["Pull-up fototransistor (12 kΩ)", "I = 3,3 / 12.000", "0,28 mA per sensor"],
        ["Pembagi tegangan baterai (100 kΩ / 12 kΩ)", "VADC = Vbat · 12 / 112",
         "8,4 V → 0,90 V; 7,4 V → 0,79 V; 6,4 V → 0,69 V"],
        ["Resolusi baca tegangan baterai", "3,1 V / 4095 / 0,107", "±7 mV per langkah ADC"],
        ["Tangga resistor 5 tombol (pull-up 12 kΩ; Rk = 1k, 3k9, 10k, 18k, 39k)", "V = 3,3 · Rk / (12k + Rk)",
         "0,25 / 0,81 / 1,50 / 1,98 / 2,52 V"],
        ["Arus basis buzzer (R 1 kΩ, pull-down 12 kΩ, S8050)", "IB = (3,3 − 0,7) / 1k − 0,7 / 12k",
         "2,54 mA, cukup untuk arus kolektor ±216 mA (hFE ≥ 85)"],
    ], [5.4, 4.8, 4.8])
    w.par("", after=0)
    w.par("Kebutuhan arus rel +5 V ditunjukkan pada Tabel 2.13. ESP32, OLED, dan encoder mengambil 3,3 V dari "
          "regulator ESP32 yang dipasok rel +5 V, sehingga arusnya dihitung di rel +5 V.")
    w.caption("Tabel 2.13", "Anggaran arus rel +5 V", keep=True)
    w.tabel([
        ["Beban", "Arus", "Keterangan"],
        ["12 LED IR QRE1113GR", "207 mA", "Tabel 2.12"],
        ["ESP32 dengan Wi-Fi aktif", "150 mA", "Rata-rata (asumsi), puncak ±300 mA"],
        ["OLED 0,96 inci", "15 mA", "Asumsi"],
        ["2 encoder motor", "10 mA", "Asumsi"],
        ["12 pull-up fototransistor", "3,3 mA", "Tabel 2.12"],
        ["**Total**", "**±386 mA**", "Buzzer (±30 mA) hanya sesekali"],
    ], [5.4, 2.6, 7.0], rata=[None, C, None])
    w.par("", after=0)
    w.par("Daya keluaran buck 5,35 V · 0,386 A ≈ 2,06 W; dengan efisiensi 88% (asumsi) diambil ±2,3 W dari "
          "baterai. Motor saat berjalan memakai 1–2 W (asumsi), sehingga daya total ±3,3–4,3 W. Energi baterai "
          "2 × 3000 mAh pada 7,4 V yang dipakai sampai 3,2 V per sel (±90%) adalah ±20,0 Wh; untuk sel yang "
          "kapasitas sebenarnya hanya 2000 mAh menjadi ±13,3 Wh. Lama pakai dihitung dengan t = E / P:")
    w.par("~~t = 13,3 / 4,3 ≈ 3,1 jam (kemungkinan terburuk) sampai t = 20,0 / 3,3 ≈ 6,0 jam (nominal)~~", align=C)
    w.par("Pengisian dengan adaptor 5 V 2 A (10 W, efisiensi charger 85%, asumsi) memberi arus ±1,0 A ke baterai "
          "8,4 V, sehingga baterai penuh dalam ±3–3,5 jam.")

    # ---------------------------------------------------------------- 9. rekap
    w.sub("9. Rekapitulasi hasil perhitungan")
    w.par("Hasil perhitungan rancangan dirangkum pada Tabel 2.14.")
    w.caption("Tabel 2.14", "Rekapitulasi hasil perhitungan rancangan", keep=True)
    w.tabel([
        ["Besaran", "Hasil", "Sasaran / batas", "Keterangan"],
        ["Kecepatan maksimum teoritis", "0,89 m/s", "≥ 0,5 m/s", "Memenuhi"],
        ["Torsi rancangan per roda (SF 2)", "0,118 kgf·cm", "Rated 0,20 kgf·cm", "Memenuhi (1,7×)"],
        ["Dimensi p × l × t", "207,6 × 115 × 51,4 mm", "250 × 200 × 100 mm", "Memenuhi"],
        ["Massa", "±318 g (±339 g berpemberat)", "350 g", "Memenuhi (perkiraan)"],
        ["Percepatan hidung terangkat", "1,6 m/s² (4,3 m/s² berpemberat)", "Batas firmware 0,8 m/s²",
         "Memenuhi"],
        ["Resolusi sudut belok", "0,15° per hitungan", "Belok 90°", "Memenuhi (PPR asumsi)"],
        ["Satuan posisi garis", "0,041 mm", "Akurasi ≤ 2 mm", "Memenuhi"],
        ["Waktu baca 12 sensor", "±0,36 ms", "Siklus kendali 1 ms", "Memenuhi"],
        ["Arus LED sensor", "17,3 mA", "Maks. 50 mA", "Memenuhi"],
        ["Daya total", "±3,3–4,3 W", "–", "–"],
        ["Lama pakai berjalan terus", "±3,1–6,0 jam", "±3 jam (Project Charter)", "Memenuhi"],
    ], [4.4, 4.0, 3.6, 3.0], rata=[None, C, C, C])
    w.par("", after=0)
    w.par("Perhitungan di atas merupakan pendekatan statis dan kuasi-statis dengan beberapa asumsi: massa komponen "
          "belum ditimbang, PPR encoder belum dikonfirmasi penjual, koefisien hambatan gulir, efisiensi buck, dan "
          "arus beban diperkirakan, serta gesekan gearbox, slip ban, dan perubahan arah belum diperhitungkan. "
          "Karena itu hasilnya belum sepenuhnya menggambarkan kondisi kerja robot. Diameter roda, jarak antar ban, "
          "PPR encoder, koreksi pembacaan ADC, dan batas percepatan akan diukur ulang setelah robot dirakit, dan "
          "nilainya diperbarui pada konstanta firmware.")


def isi(T):
    """Seluruh isi laporan. T: adaptor template (TemplateDocx atau adaptor Google Docs)."""
    # ================================================================ sampul
    T.ganti(3, "Semester Gasal 2026/2027")
    T.ganti(5, JUDUL)
    T.ganti(26, "Desember 2026")
    for i in (8, 9, 17):  # judul jadi 3 baris: kurangi baris kosong supaya sampul tetap 1 halaman
        T.hapus(i)

    # ================================================================ lembar pengesahan
    T.pb_depan(29)  # di template page break ada SESUDAH judul, jadi isi pengesahan terlempar
    w = T.penulis(29)
    C = WD_ALIGN_PARAGRAPH.CENTER
    w.par("", after=12)
    w.par("Laporan ~~Project Based Learning~~ dengan judul", align=C)
    w.par(JUDUL, align=C, bold=True, after=12)
    w.par("disusun oleh Kelompok P01 Kel. 5, Program Studi Sarjana Terapan Teknologi Rekayasa Otomasi, Departemen "
          "Teknik Elektro Otomasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember, Semester Gasal 2026/2027, "
          "telah diperiksa dan disetujui.", align=C, after=24)
    w.par("Surabaya, [[tanggal]] Desember 2026", align=C, after=12)
    w.tabel([["Menyetujui,\nDosen Pembimbing", "Project Manager"],
             ["\n\n\n", "\n\n\n"],
             ["**Fira Aulia, S.Tr.T, M.Tr.T**", "**Mararevi Subagyo**"],
             ["NIP. [[isi NIP]]", "NRP. 2040241036"]],
            [7.5, 7.5], kepala=False, size=11, garis=False, rata=[C, C])

    # ================================================================ ringkasan
    T.ganti(34, (
        "Robot line tracer edukasi di pasaran lokal, seperti kit Ichiduino Pro, dijual sekitar Rp2.000.000 per kit "
        "sehingga kurang terjangkau sebagai media belajar siswa sekolah. Proyek ini melakukan reverse engineering "
        "terhadap kit tersebut, lalu merancang ulang dari nol Robot Line Tracer Micro (LFM X1) dengan anggaran "
        "maksimal Rp1.000.000. Robot memakai ESP32 DevKit, 12 sensor reflektif QRE1113GR pada PCB sensor berbentuk "
        "jangkar yang dibaca melalui multiplexer CD74HC4067, dua motor N20 500 RPM dengan encoder yang digerakkan "
        "driver TB6612FNG, baterai Li-ion 2S, serta OLED dan lima tombol sebagai antarmuka. Firmware disusun sebagai "
        "library C++ yang mencakup kalibrasi sensor, kendali PID pada laju tetap 1 kHz, deteksi persimpangan, gerak "
        "terukur encoder, dan path planning dengan peta yang ditentukan di awal (pre-defined map by index), "
        "termasuk pembuatan rute terpendek otomatis pada lintasan grid. Library tersebut dibungkus menjadi 29 blok "
        "extension Mind+ V2 sehingga robot dapat diprogram dengan blok. Pada simulasi CoppeliaSim, robot "
        "menyelesaikan rute contoh dalam 8,30 s dengan titik berhenti 12,6 mm dari tujuan, dan rute terpendek "
        "dengan halangan dalam 5,69 s dengan titik berhenti 11,2 mm dari tujuan, di bawah batas 30 mm. Rencana "
        "anggaran sebesar Rp937.390 berada di bawah batas. Hingga " + TANGGAL_STATUS + ", PCB sensor dan board "
        "interface sudah dicetak, PCB utama sedang dicetak, dan uji perangkat keras tahap awal (ESP32 dan OLED) "
        "berhasil; pengujian sasaran pada robot fisik dilakukan setelah perakitan."))
    T.kata_kunci(36, "Kata Kunci: ", "line tracer, ESP32, kendali PID, path planning, pemrograman blok")

    # ================================================================ BAB I
    for i in (41, 42, 48, 49, 52, 53, 58, 59):
        T.hapus(i)

    # 1.1 Deskripsi Project
    w = T.penulis(40)
    w.par("Robot line tracer banyak dipakai sebagai media belajar robotika karena memadukan sensor, kendali, "
          "dan pemrograman dalam satu alat yang mudah diamati. Produk edukasi di pasaran lokal, seperti kit "
          "Ichiduino Pro, dijual sekitar Rp2.000.000 per kit dengan unit kontrol Ultimate 5 Max seharga Rp825.000 "
          "[1]. Harga dan fiturnya yang ditujukan untuk kompetisi kurang sesuai sebagai media belajar siswa "
          "sekolah.")
    w.par("Sesuai arahan dosen pembimbing (05/10/2026), proyek ini melakukan reverse engineering terhadap kit "
          "Ichiduino Pro, lalu merancang ulang robot dari nol dengan anggaran maksimal Rp900.000 (dinaikkan "
          "menjadi Rp1.000.000 pada 26/10/2026). Kebutuhan minimum robot adalah mengikuti garis secara otomatis "
          "dan memiliki kemampuan path planning [12]. Kit pembanding hanya dianalisis dan diukur, tidak "
          "dimodifikasi; seluruh elektronik, PCB, mekanik, firmware, dan blok pemrograman dikembangkan sendiri. "
          "Robot hasil proyek, Robot Line Tracer Micro (LFM X1), juga disiapkan untuk lomba Industrial and "
          "Automation Robotic Competition (IARC) 2026 kategori Smart Robotics tingkat SD pada 9–10 Januari 2027, "
          "dengan arena garis hitam 2 cm berbentuk tangga dan simpang T 90° [2].")
    w.par("Perangkat lunak disusun dalam tiga lapis: (1) library C++ LineFollower berisi seluruh logika robot "
          "dan diuji lebih dulu; (2) desain blok, dengan prinsip satu blok sama dengan satu fungsi library; dan "
          "(3) extension Mind+ yang mengubah susunan blok menjadi kode C++ pemanggil library. Karena kode blok "
          "dikompilasi native, loop kendali tetap berjalan cepat walaupun robot diprogram dengan blok. Tabel 1.1 "
          "membandingkan kit pembanding dengan hasil rancang ulang.")
    w.caption("Tabel 1.1", "Hasil reverse engineering: Ichiduino Pro dibandingkan dengan LFM X1", keep=True)
    w.tabel([
        ["Bagian", "Ichiduino Pro (pembanding) [1]", "LFM X1 (rancangan)", "Keputusan dan alasan"],
        ["Pengendali", "ATmega2560", "ESP32 DevKit 30 pin, 240 MHz dual-core, Wi-Fi/Bluetooth [3]",
         "Diganti: lebih cepat, lebih murah, siap Wi-Fi; hanya ADC1 yang dipakai"],
        ["Sensor garis", "12 sensor optik", "12× QRE1113GR pada PCB bentuk jangkar, jarak 8 mm, lebar 95 mm [4]; "
         "dibaca lewat multiplexer CD74HC4067 [5]", "Jumlah dipertahankan; 12 sensor cukup 5 pin ESP32"],
        ["Penggerak", "Motor DC 16 mm 12 V 1200 RPM", "2× motor N20 6 V 500 RPM + encoder, roda Ø34 mm, "
         "driver TB6612FNG [6]", "Diganti: encoder untuk belok 90° terukur (tanpa IMU, arahan dosen 09/10)"],
        ["Daya", "LiPo 2S 400 mAh, magnetic charger", "2× Li-ion 18650 (2S, 3000 mAh), BMS 2S, charger USB-C, "
         "buck MP1584 5 V", "Diganti: kapasitas besar, aman dengan BMS, dicas lewat USB-C"],
        ["Antarmuka", "OLED 0,96\", USB-C", "OLED 0,96\" + 5 tombol (satu pin ADC), buzzer",
         "Dipertahankan; bacaan sensor tampil sebagai bar di OLED"],
        ["Pemrograman", "mBlock, Arduino IDE", "29 blok extension Mind+ V2, PlatformIO/Arduino",
         "Dipertahankan konsepnya: blok untuk siswa, C++ untuk lanjutan"],
        ["Dimensi, massa", "12,5 × 14,3 × 5,5 cm", "20,8 × 11,5 × 5,1 cm; ±318 g (perkiraan model)",
         "Mengikuti batas lomba 25 × 20 × 10 cm dan 350 g [2]"],
        ["Harga", "±Rp1.999.999 per kit", "Rp937.390 (RAB 27/10/2026)", "±47% harga kit pembanding"],
    ], [2.4, 3.3, 4.8, 4.5])
    w.par("", after=0)
    w.par("Kendali gerak memakai umpan balik posisi garis dari 12 sensor. Posisi dihitung sebagai rata-rata "
          "berbobot dari nilai ternormalisasi 0–1000 dengan rentang −1000 sampai +1000, lalu kendali PID [7] "
          "mengatur selisih kecepatan motor kiri dan kanan. Diagram blok kendali ditunjukkan pada Gambar 1.1.")
    w.gambar("docs/diagram-blok-kendali.png", 15, "Gambar 1.1", "Diagram blok sistem kendali loop tertutup LFM X1")
    w.par("Path planning memakai peta yang ditentukan di awal (pre-defined map by index), sesuai usulan dosen "
          "pembimbing pada 26/10/2026. Rute ditulis sebagai urutan indeks; tiap indeks berisi pola sensor pemicu "
          "(misalnya persimpangan kiri, kanan, atau perempatan), aksi (maju, belok kiri, belok kanan, berhenti) "
          "yang diukur dengan encoder, lalu perintah mengikuti garis berikutnya. Pada lintasan grid, urutan indeks "
          "dapat dibuat otomatis dari rute terpendek hasil pencarian breadth-first search (BFS) [8]. Robot tidak "
          "menjelajah lintasan sendiri.")

    # 1.2 Target dan Cakupan Project
    T.buang_pb(43)
    w = T.penulis(43)
    w.par("Tujuan proyek sesuai Project Charter revisi 3.4 adalah:")
    w.daftar([
        "melakukan reverse engineering kit Ichiduino Pro dan merancang ulang robot line tracer edukasi berbasis "
        "ESP32 dengan anggaran maksimal Rp1.000.000;",
        "membuat robot yang mengikuti garis hitam di atas putih secara otomatis dengan kendali PID;",
        "menerapkan path planning dengan peta indeks, termasuk rute terpendek otomatis pada lintasan grid;",
        "menerapkan fitur keamanan: berhenti saat garis hilang dan pemutusan saat baterai lemah;",
        "mengembangkan platform pemrograman blok, termasuk blok aksi per indeks dan blok rute terpendek;",
        "menguji performa, keterulangan gerak, dan path planning robot, serta melakukan uji coba kepada siswa.",
    ], angka=True)
    w.par("Sasaran terukur dan cara ujinya ditunjukkan pada Tabel 1.2. Lintasan uji path planning berupa grid "
          "4 × 4 titik persimpangan dengan jarak antartitik 30 cm.")
    w.caption("Tabel 1.2", "Sasaran terukur proyek", keep=True)
    w.tabel([
        ["No", "Sasaran", "Target", "Cara uji"],
        ["1", "Akurasi pembacaan posisi garis", "≤ 2 mm", "Robot diam digeser −20 s.d. +20 mm tiap 5 mm dari "
         "tengah garis, 3 ulangan; kertas milimeter, jangka sorong"],
        ["2", "Kecepatan rata-rata", "≥ 0,5 m/s", "Panjang lintasan dibagi waktu tempuh, 3 ulangan"],
        ["3", "Keterulangan waktu tempuh", "Simpangan baku ≤ 5%", "10 putaran pada lintasan dan baterai yang sama"],
        ["4", "Deteksi persimpangan benar", "≥ 95%", "Minimal 40 persimpangan; log serial dan video"],
        ["5", "Path planning dengan peta indeks", "10 dari 10 percobaan", "10 pasang titik awal–tujuan; rute "
         "otomatis dibandingkan dengan hitungan manual"],
        ["6", "Ketepatan berhenti di titik tujuan", "Error ≤ 30 mm", "Jarak pusat robot ke titik tujuan pada 10 "
         "rute sasaran 5"],
        ["7", "Berhenti setelah garis hilang", "≤ 500 ms", "Garis diputus, video slow-motion 240 fps, 3 ulangan"],
        ["8", "Motor mati saat baterai lemah", "< 3,2 V per sel", "Baterai diganti power supply yang diturunkan "
         "perlahan, 3 ulangan"],
        ["9", "Total biaya proyek", "≤ Rp1.000.000", "Jumlah RAB, tiap harga disertai tautan toko"],
        ["10", "Dokumentasi", "Lengkap", "Laporan mingguan dan laporan akhir"],
    ], [1.0, 4.4, 3.1, 6.5], rata=[C, None, None, None])
    w.par("", after=0)
    w.par("**Cakupan yang dikerjakan:** reverse engineering kit pembanding; robot berbasis ESP32 yang dirancang "
          "dari nol (elektronik, tiga PCB, badan cetak 3D); firmware pembacaan sensor, kalibrasi, PID, deteksi "
          "persimpangan, dan fitur keamanan; path planning per indeks dan rute terpendek pada lintasan grid; "
          "platform pemrograman blok; serta uji performa, uji path planning, dan uji coba kepada siswa.")
    w.par("**Di luar cakupan:** produksi massal dan penjualan; lintasan selain garis kontras; rute terpendek "
          "otomatis pada lintasan selain grid bersudut 90° (rencana per indeks tetap dapat disusun manual); "
          "pemetaan lintasan secara otonom; penghindaran halangan; upload lewat Bluetooth; fitur kecepatan tinggi "
          "lomba seperti kipas penyedot; dan modifikasi kit pembanding.")
    w.page_break()

    # ================================================================ BAB II
    T.hapus(47)
    T.hapus(51)
    w = T.penulis(46)
    w.par("Status tiap sasaran per " + TANGGAL_STATUS + " ditunjukkan pada Tabel 2.1 dengan istilah pedoman "
          "PjBL: LULUS, GAGAL, atau BELUM TERBUKTI [12]. PCB utama masih dalam proses cetak sehingga robot belum "
          "dapat dirakit utuh. Hasil perhitungan dan simulasi dicantumkan sebagai bukti pendukung, bukan pengganti "
          "uji pada robot fisik.")
    w.caption("Tabel 2.1", "Status ketercapaian sasaran terukur per " + TANGGAL_STATUS, keep=True)
    BT = "BELUM TERBUKTI"
    w.tabel([
        ["No", "Sasaran (target)", "Hasil saat ini", "Status"],
        ["1", "Akurasi posisi (≤ 2 mm)", "Belum diuji; menunggu robot terakit. [[isi hasil uji]]", BT],
        ["2", "Kecepatan rata-rata (≥ 0,5 m/s)", "Kecepatan maksimum teoritis 0,89 m/s; simulasi dijalankan pada "
         "0,4 m/s; uji 2D stabil pada 0,3–0,7 m/s. [[isi hasil uji]]", BT],
        ["3", "Keterulangan (simpangan baku ≤ 5%)", "Belum diuji. [[isi hasil uji]]", BT],
        ["4", "Deteksi persimpangan (≥ 95%)", "Simulasi: seluruh persimpangan pada dua rute uji terdeteksi tanpa "
         "salah belok. [[isi hasil uji]]", BT],
        ["5", "Path planning (10 dari 10)", "Simulasi CoppeliaSim: 2 dari 2 skenario lulus; uji 2D: 25 dari 25 "
         "percobaan lulus pada 0,3–0,7 m/s. [[isi hasil uji]]", BT],
        ["6", "Error berhenti (≤ 30 mm)", "Simulasi CoppeliaSim: 12,6 mm dan 11,2 mm. [[isi hasil uji]]", BT],
        ["7", "Berhenti setelah garis hilang (≤ 500 ms)", "Batas waktu di firmware saat ini 1.000 ms (mode ikut "
         "garis) dan 1.500 ms (mode rute); perlu diturunkan sebelum diuji.", BT],
        ["8", "Motor mati (< 3,2 V per sel)", "Firmware baru memberi peringatan pada 3,4 V per sel; pemutusan "
         "dilakukan BMS 2S. Pemutusan oleh firmware belum dibuat.", BT],
        ["9", "Total biaya (≤ Rp1.000.000)", "RAB Rp937.390 (27/10/2026), sisa Rp62.610. Realisasi belanja "
         "[[rekap ulang]].", "LULUS (RAB)"],
        ["10", "Dokumentasi", "Log kerja harian di repositori, laporan mingguan [[cek]], draf laporan ini.", BT],
    ], [1.0, 4.2, 7.2, 2.6], rata=[C, None, None, C])
    w.par("", after=0)
    w.par("Status luaran (deliverable) proyek ditunjukkan pada Tabel 2.2.")
    w.caption("Tabel 2.2", "Status luaran proyek per " + TANGGAL_STATUS, keep=True)
    w.tabel([
        ["Luaran", "Status"],
        ["Analisis reverse engineering", "Selesai (Tabel 1.1 dan Project Charter)"],
        ["Desain PCB (sensor, utama, board interface)", "Selesai; PCB sensor dan board interface sudah dicetak, "
         "PCB utama versi tanpa PTH diajukan cetak ke ELMECH PCB pada 05/12/2026"],
        ["Prototipe", "Perakitan menunggu PCB utama; komponen utama sudah tersedia (03/12/2026)"],
        ["Firmware", "Selesai ditulis dan lolos kompilasi (Arduino-ESP32 core 2.0.17 dan 4.0.0); uji ESP32 dan "
         "OLED berhasil (04/12/2026)"],
        ["Platform pemrograman blok", "Extension Mind+ V2 berisi 29 blok selesai ditulis; belum dicoba di aplikasi "
         "Mind+"],
        ["Simulasi", "Selesai: CoppeliaSim, uji 2D, Wokwi, pratinjau menu OLED"],
        ["Lintasan uji", "[[isi status]]"],
        ["Data pengujian", "Belum ada data robot fisik; data simulasi tersedia"],
        ["Laporan mingguan dan dokumentasi", "[[isi status]]"],
        ["Laporan akhir dan manual", "Draf laporan ini; manual: panduan blok dan panduan uji firmware"],
    ], [5.5, 9.5])

    # 2.2 Project yang Terselesaikan
    w = T.penulis(50)
    perhitungan(w)

    w.sub("B. Elektronik dan PCB")
    w.par("Elektronik dibagi menjadi tiga PCB. **PCB sensor** berbentuk jangkar selebar 95 mm memuat 12 QRE1113GR "
          "dengan jarak 8 mm di sepanjang busur, multiplexer CD74HC4067M, dan konektor JST XH 8 pin ke PCB utama "
          "(Gambar 2.4). Desainnya melewati empat revisi (A sampai D); revisi D mengurangi via dari 72 menjadi 34. "
          "PCB sensor sudah dicetak. **Board interface** berukuran 39 × 45 mm memuat soket OLED dan lima tombol "
          "(KEMBALI, ATAS, OK, BAWAH, LANJUT) yang dibaca lewat tangga resistor pada satu pin ADC (GPIO34), "
          "sudah dicetak.")
    w.gambar("hardware/sensor-garis/revisi/rev-d/rev-d-bawah.png", 12, "Gambar 2.4",
             "Render PCB sensor tampak bawah: 12 QRE1113GR di busur berbentuk jangkar")
    w.par("**PCB utama** berbentuk trapesium 86,6/62 × 58 mm memuat soket ESP32 DevKit, modul TB6612FNG, modul "
          "buck MP1584, konektor motor, sensor, baterai, dan board interface (Gambar 2.5). Karena tempat cetak di "
          "Surabaya (ELMECH PCB) tidak menyediakan plated through hole (PTH), PCB utama dirancang ulang: kaki "
          "komponen yang tertutup badan disolder di sisi bawah, 51 via dibuat dari kawat yang disolder di kedua "
          "sisi, dan R1–R5 diganti SMD 0805 di sisi bawah. Hasil cek desain: DRC 0 error dan 0 sambungan terbuka. "
          "PCB utama diajukan cetak pada 05/12/2026.")
    w.gambar("hardware/pcb-utama/tanpa-pth/jadi/render-atas.png", 11, "Gambar 2.5",
             "Render PCB utama versi tanpa PTH tampak atas")

    w.sub("C. Mekanik")
    w.par("Badan robot dicetak 3D dengan printer Bambu Lab A1: skid plate sebagai sasis, dudukan dan tutup klem "
          "motor, rangka board interface, velg Ø34 × 18 mm, dan ban TPU. Cetak uji pertama (24/11/2026) "
          "menemukan lubang as velg terlalu sesak sehingga ban tidak dapat dipasang; ukuran lubang diperbaiki "
          "menjadi Ø3,4 mm. Konsep terakhir (v19) memakai holder 2× 18650 di belakang motor, charger USB-C dan "
          "BMS di dinding belakang, dan dua kantong pemberat di hidung. Dimensi model 207,6 × 115 × 51,4 mm dengan "
          "massa perkiraan ±318 g (±339 g dengan pemberat), di bawah batas lomba 350 g.")

    w.sub("D. Firmware")
    w.par("Firmware ditulis dengan PlatformIO dan kompatibel dengan Arduino-ESP32 core 2.x dan 3.x. Fitur yang "
          "sudah ditulis:")
    w.daftar([
        "pembacaan 12 sensor lewat multiplexer pada ADC1, kalibrasi min–maks yang disimpan di memori NVS, dan "
        "posisi garis −1000 sampai +1000;",
        "kendali PID pada laju tetap 1 kHz tanpa delay(), kompensasi tegangan baterai, dan batas percepatan untuk "
        "mencegah hidung robot terangkat;",
        "deteksi cabang dan persimpangan, pembacaan encoder dengan PCNT, gerak lurus dan belok terukur encoder, "
        "lalu dikunci kembali ke garis oleh sensor;",
        "rute per indeks dan rute terpendek otomatis (BFS) pada lintasan grid;",
        "menu OLED (Mulai, Pilih rute, Kalibrasi, Lihat sensor, Atur PID, Warna garis, Tes motor, Info robot), "
        "buzzer, pembacaan baterai dan peringatan baterai lemah, serta perintah serial untuk penyetelan.",
    ])
    w.par("Firmware lolos kompilasi tanpa warning pada core 2.0.17 dan 4.0.0. Uji perangkat keras pertama pada "
          "04/12/2026: ESP32 dan OLED berjalan, OLED terdeteksi pada alamat I2C 0x3C. Urutan uji per bagian dan "
          "konstanta yang harus diukur disusun pada dokumen panduan uji firmware (Lampiran D).")

    w.sub("E. Pemrograman blok")
    w.par("Library dibungkus menjadi extension Mind+ V2 [11] berisi 29 blok berbahasa Indonesia, antara lain blok "
          "kalibrasi, ikuti garis, aksi per indeks, dan rute terpendek. Setiap blok menghasilkan kode C++ yang "
          "memanggil library, sehingga program blok dikompilasi native. Contoh program yang dihasilkan blok sudah "
          "dicek kompilasinya. Extension belum dicoba langsung di aplikasi Mind+.")

    w.sub("F. Simulasi")
    w.par("Simulasi memenuhi syarat pitching dosen. Logika kendali (PID, deteksi persimpangan dari sensor lengan, "
          "path planning per indeks, belok encoder lalu kunci sensor, rute terpendek) ditulis sekali dalam Python "
          "dan dipakai bersama oleh uji 2D dan CoppeliaSim Edu 4.10 [9], [10] dengan fisika roda Bullet. Arena "
          "berupa grid 4 × 4 berjarak 30 cm. Hasilnya ditunjukkan pada Tabel 2.15 dan Gambar 2.6.")
    w.caption("Tabel 2.15", "Hasil simulasi path planning", keep=True)
    w.tabel([
        ["Skenario", "Simulator", "Waktu tempuh", "Jarak berhenti ke tujuan", "Hasil"],
        ["Rute contoh per indeks", "Uji 2D", "8,2 s", "9 mm", "LULUS"],
        ["Rute contoh per indeks", "CoppeliaSim", "8,30 s", "12,6 mm", "LULUS"],
        ["Rute terpendek (BFS) dengan halangan", "CoppeliaSim", "5,69 s", "11,2 mm", "LULUS"],
    ], [5.0, 2.6, 2.4, 3.0, 2.0], rata=[None, C, C, C, C])
    w.gambar("simulasi/hasil/coppeliasim_jendela.png", 14, "Gambar 2.6",
             "Simulasi robot pada arena grid 4 × 4 di CoppeliaSim")
    w.par("Selain itu, firmware asli dijalankan di simulator Wokwi dengan chip tiruan robot, dan menu OLED "
          "dijalankan di peramban (WebAssembly) untuk pratinjau tampilan sebelum perangkat keras tersedia.")

    w.sub("G. Anggaran")
    w.caption("Tabel 2.16", "Ringkasan RAB (harga hasil validasi marketplace, 27/10/2026)", keep=True)
    w.tabel([
        ["Kelompok", "Jumlah"],
        ["Electrical (ESP32, sensor, mux, driver, motor, baterai, BMS, charger, buck, konektor, fabrikasi PCB, "
         "komponen pendukung)", "Rp862.390"],
        ["Mechanical (roda, ball caster, baut, mur, spacer)", "Rp50.000"],
        ["Lain-lain (timah solder dan flux)", "Rp25.000"],
        ["**Total**", "**Rp937.390**"],
        ["Sisa dari batas Rp1.000.000", "Rp62.610"],
    ], [11.5, 3.5], rata=[None, WD_ALIGN_PARAGRAPH.RIGHT])
    w.par("", after=0)
    w.par("Sesudah RAB disusun, beberapa barang berubah (holder 18650, resistor SMD PCB utama, tempat cetak PCB). "
          "Realisasi belanja [[direkap ulang dari nota]].")

    w.sub("H. Penyimpangan dari rencana")
    w.caption("Tabel 2.17", "Penyimpangan dari Project Charter", keep=True)
    w.tabel([
        ["Rencana", "Realisasi", "Alasan dan tindak lanjut"],
        ["Platform block coding berbasis web (Blockly)", "Extension Mind+ V2 (aplikasi desktop)",
         "Dipilih 28/11/2026: kode blok dikompilasi native sehingga kendali tetap 1 kHz; versi web menjadi "
         "pengembangan lanjutan"],
        ["PCB dicetak dengan PTH", "PCB utama tanpa PTH", "Tempat cetak di Surabaya tidak menyediakan PTH; via "
         "dibuat dari kawat"],
        ["Lintasan uji grid 4 × 4", "Arena lomba IARC berbentuk tangga, simpang T 90°", "Rute arena dibuat setelah "
         "ukuran arena asli diketahui; logika per indeks sama"],
        ["Berhenti ≤ 500 ms setelah garis hilang", "Firmware 1.000 ms / 1.500 ms", "Diturunkan sebelum uji "
         "sasaran 7"],
        ["Motor mati < 3,2 V per sel", "Peringatan 3,4 V per sel, pemutusan oleh BMS", "Pemutusan oleh firmware "
         "ditambahkan sebelum uji sasaran 8"],
        ["Pembagi baterai 100k/33k; pull-up sensor, pull-down buzzer, pull-up tombol 10k",
         "Pembagi 100k/12k; semua posisi 10k dipasang 12k", "Resistor 0805 33k dan 10k tidak tersedia; konstanta "
         "firmware (pembagi baterai, batas tegangan tombol) sudah disesuaikan"],
    ], [4.2, 4.3, 6.5])

    # ================================================================ BAB III
    T.buang_pb(60)
    w = T.penulis(57)
    w.daftar([
        "Reverse engineering kit Ichiduino Pro menghasilkan rancangan LFM X1 berbasis ESP32 dengan 12 sensor, "
        "motor ber-encoder, dan baterai 2S, dengan rencana anggaran Rp937.390 (di bawah Rp1.000.000, ±47% harga "
        "kit pembanding).",
        "Rancangan elektronik selesai: PCB sensor dan board interface sudah dicetak, dan PCB utama versi tanpa "
        "PTH sedang dicetak.",
        "Firmware dan 29 blok Mind+ selesai ditulis dan lolos kompilasi. Path planning per indeks dan rute "
        "terpendek terbukti pada simulasi CoppeliaSim dengan titik berhenti 11,2–12,6 mm dari tujuan (batas 30 mm).",
        "Hingga " + TANGGAL_STATUS + " belum ada sasaran kinerja yang terbukti pada robot fisik; satu-satunya "
        "sasaran berstatus LULUS adalah biaya (berdasarkan RAB). [[perbarui setelah pengujian menyeluruh]]",
    ], angka=True)
    w = T.penulis(60)
    w.daftar([
        "Menyelesaikan perakitan, lalu menguji sasaran 1–8 mengikuti urutan panduan uji firmware, termasuk "
        "mengukur konstanta robot yang ditandai (UKUR).",
        "Menurunkan batas waktu berhenti saat garis hilang menjadi ≤ 500 ms dan menambahkan pemutusan motor oleh "
        "firmware saat baterai < 3,2 V per sel.",
        "Membuat rute arena IARC setelah ukuran arena asli diketahui, dan menyiapkan program untuk Ardublock yang "
        "wajib dipakai pada hari kedua lomba.",
        "Menambahkan upload program dan pemantauan data lewat Wi-Fi, serta platform blok berbasis web sesuai "
        "rencana awal.",
        "Menambahkan pelindung cahaya sensor dan ball caster, lalu mengukur kinerja kit pembanding di lintasan "
        "yang sama untuk pembandingan berangka.",
        "Mengembangkan versi terintegrasi LFM X2 (full SMD, modul ESP32-WROOM-32E di papan) untuk mengurangi kabel "
        "dan ukuran robot.",
    ])
    w.page_break()

    # ================================================================ daftar pustaka
    for i in range(63, 68):
        T.hapus(i)
    w = T.penulis(62)
    pustaka = [
        "Ichibot, \"Ichiduino Pro,\" Ichibot Store. [Online]. Available: "
        "https://store.ichibot.id/product/new-product-2/",
        "Panitia IARC 2026, ~~Guidebook Industrial and Automation Robotic Competition 2026: Smart Robotics "
        "(Tingkat SD)~~, 2026.",
        "Espressif Systems, \"ESP32 Series Datasheet.\" [Online]. Available: "
        "https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf",
        "onsemi, \"QRE1113, QRE1113GR Miniature Reflective Object Sensor,\" datasheet. [Online]. Available: "
        "https://www.onsemi.com/pdf/datasheet/qre1113-d.pdf",
        "Texas Instruments, \"CD74HC4067, CD74HCT4067 High-Speed CMOS Logic 16-Channel Analog "
        "Multiplexer/Demultiplexer,\" datasheet SCHS209. [Online]. Available: "
        "https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf",
        "Toshiba Electronic Devices & Storage Corporation, \"TB6612FNG Driver IC for Dual DC Motor,\" datasheet. "
        "[Online]. Available: https://toshiba.semicon-storage.com",
        "K. J. Åström and R. M. Murray, ~~Feedback Systems: An Introduction for Scientists and Engineers~~, 2nd "
        "ed. Princeton, NJ, USA: Princeton University Press, 2021.",
        "T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, ~~Introduction to Algorithms~~, 4th ed. "
        "Cambridge, MA, USA: MIT Press, 2022.",
        "E. Rohmer, S. P. N. Singh, and M. Freese, \"V-REP: A versatile and scalable robot simulation framework,\" "
        "in ~~Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS)~~, Tokyo, Japan, 2013, pp. 1321–1326.",
        "Coppelia Robotics, \"CoppeliaSim User Manual.\" [Online]. Available: https://manual.coppeliarobotics.com",
        "DFRobot, \"Mind+ V2 Extensions,\" dokumentasi. [Online]. Available: "
        "https://mindplus.dfrobot.com.cn/mp2/Extensions/",
        "Departemen Teknik Elektro Otomasi, Fakultas Vokasi ITS, ~~Pedoman Pelaksanaan PjBL Semester 5, Proyek 3: "
        "Robot Industri~~, Edisi 1 Rev. 0, Semester Gasal 2026/2027.",
    ]
    for k, s in enumerate(pustaka, 1):
        p = w.par("[%d]\t" % k, indent=1.0, hanging=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, after=4, line=1.15)
        w.runs(p, s, asing=False)

    # ================================================================ lampiran
    lamp = {72: "A. Peran masing-masing anggota", 73: "B. Foto", 74: "C. Gambar", 75: "D. Dokumen SOP"}
    for i, t in lamp.items():
        T.judul_lampiran(i, t)

    w = T.penulis(72)
    w.tabel([
        ["No", "Nama", "NRP", "Peran", "Tugas utama"],
        ["1", "Mararevi Subagyo", "2040241036", "Project Manager, [[isi peran]]", "[[isi]]"],
        ["2", "Fernandy Raditya Wardhana", "2040241007", "[[isi peran]]", "[[isi]]"],
        ["3", "Achmad Iqbal Adiputra", "2040241121", "[[isi peran]]", "[[isi]]"],
        ["4", "Adhityanoval Dewa Mahendra", "2040241085", "[[isi peran]]", "[[isi]]"],
    ], [0.9, 4.3, 2.3, 3.5, 4.0], rata=[C, None, C, None, None])
    w.par("Pilihan peran pada Project Charter: Firmware, Kendali & Path Planning; Elektronik & PCB; Mekanik & "
          "Pengujian; Platform Web, RAB & Dokumentasi.", size=10)

    w = T.penulis(73)
    w.par("[[Tambahkan foto kegiatan dan hasil: uji ESP32 + OLED (04/12/2026), komponen yang sudah datang, PCB "
          "sensor dan board interface hasil cetak, cetak uji velg dan ban (24/11/2026), perakitan robot.]]")

    w = T.penulis(74)
    w.gambar("hardware/board-interface/render-atas.png", 7, "Gambar L.1",
             "Render board interface: OLED dan lima tombol")
    w.gambar("hardware/sensor-garis/revisi/rev-d/rev-d-atas.png", 9, "Gambar L.2",
             "Render PCB sensor tampak atas: multiplexer dan konektor JST XH 8 pin")
    w.gambar("hardware/pcb-utama/tanpa-pth/jadi/render-bawah.png", 9, "Gambar L.3",
             "Render PCB utama tanpa PTH tampak bawah: resistor SMD 0805 dan jalur sisi bawah")
    w.gambar("simulasi/hasil/uji2d_bfs_halangan.png", 9, "Gambar L.4",
             "Uji 2D rute terpendek dengan halangan (kotak oranye = simpul terhalang)")

    w = T.penulis(75)
    w.par("**SOP pengoperasian Robot LFM X1**", keep=True)
    w.daftar([
        "**Persiapan.** Pastikan saklar daya OFF, kedua sel 18650 terpasang dengan polaritas benar di holder "
        "seri, kabel sensor dan motor terpasang, dan roda bebas dari kabel.",
        "**Menyalakan.** Letakkan robot di lintasan, lalu geser saklar ke ON. OLED menampilkan layar utama; "
        "periksa tegangan baterai di Info robot.",
        "**Kalibrasi** (setiap ganti lintasan atau pencahayaan). Menu Kalibrasi: OK = robot berayun sendiri di "
        "atas garis, LANJUT = robot digeser melintasi garis dengan tangan. Data kalibrasi tersimpan otomatis.",
        "**Menjalankan.** Di layar utama, ATAS/BAWAH memilih rute, OK memulai rute setelah hitung mundur 3 s.",
        "**Menghentikan.** Tekan tombol apa pun saat robot berjalan, atau angkat robot lalu matikan saklar.",
        "**Mengisi baterai.** Matikan saklar, sambungkan adaptor 5 V 2 A ke port USB-C di belakang robot, dan "
        "awasi selama pengisian (±3–3,5 jam).",
        "**Upload program.** Hubungkan USB ESP32 ke laptop, upload dari PlatformIO atau Mind+. Bila muncul galat "
        "boot, tahan tombol BOOT saat tulisan \"Connecting...\" muncul.",
        "**Keselamatan.** Jangan menyentuh roda saat robot berjalan; lepas baterai sebelum menyolder; jangan "
        "memakai sel yang penyok atau panas; geser saklar hanya saat robot diam.",
    ], angka=True)
    w.par("Panduan pengujian lengkap per bagian ada pada dokumen panduan uji firmware (docs/firmware-uji.md), dan "
          "panduan blok pada docs/panduan-blok.md di repositori proyek.", size=10)



def main():
    T = TemplateDocx(TPL)
    isi(T)
    T.simpan(OUT)
    print("tersimpan:", OUT)


if __name__ == "__main__":
    main()
