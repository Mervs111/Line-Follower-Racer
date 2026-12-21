"""Bahan laporan dari isi kotak hitam robot LFM X1 (hasil ambil_kotak.ps1) -> satu berkas Excel.

Pakai:
    python bahan_kotak.py <folder kotak-...> [--tabel <tabel-hasil-uji.md>] [--keluar <berkas.xlsx>]

Isi berkas:
    Keterangan      sumber data dan arti tiap sheet / kolom
    Tabel N         (kalau --tabel) tabel markdown dari dokumen hasil uji, apa adanya
    Jalan           satu baris per rekaman jalan jNNNN (dihitung dari sheet jNNNN), ringkasan pakai rumus
    Program         hasil "prog jalan" dan rute dari log konsol, keterulangan waktu pakai rumus
    Baterai         catatan baterai tiap 60 s dari log konsol
    Menyala         tiap kali robot menyala ulang + sebabnya
    jNNNN / sNNNN   data mentah tiap rekaman jalan / rekam simpang, tanpa diubah

Angka tidak dikarang: semua dibaca dari berkas ekspor kotak hitam.
"""
import argparse
import csv
import glob
import io
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding="utf-8")
MM_PER_POS = 41.39 / 1000  # 1000 satuan posisi = 41,39 mm (x sensor terluar, RobotConfig.h)

HURUF = "Arial"
F_BIASA = Font(name=HURUF, size=10)
F_TEBAL = Font(name=HURUF, size=10, bold=True)
F_JUDUL = Font(name=HURUF, size=12, bold=True)
F_CATAT = Font(name=HURUF, size=9, italic=True, color="555555")
ABU = PatternFill("solid", fgColor="D9D9D9")


def angka(s):
    s = s.strip()
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s


def header(ws, baris, kolom_judul):
    for i, h in enumerate(kolom_judul, 1):
        c = ws.cell(row=baris, column=i, value=h)
        c.font = F_TEBAL
        c.fill = ABU
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def lebar(ws, daftar):
    for i, w in enumerate(daftar, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def huruf_biasa(ws):
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None and c.font == Font():
                c.font = F_BIASA


def baca_ringkasan(folder):
    hasil = {}
    p = os.path.join(folder, "ringkasan-jalan.txt")
    if not os.path.exists(p):
        return hasil
    for l in io.open(p, encoding="utf-8"):
        m = re.match(r"([js]\d{4}): (.*)$", l.strip())
        if m:
            hasil[m.group(1)] = m.group(2)
    return hasil


def baca_csv(f):
    catatan, judul, baris = [], None, []
    for r in csv.reader(io.open(f, encoding="utf-8")):
        if not r:
            continue
        if r[0].startswith("#"):
            catatan.append(",".join(r))
        elif judul is None:
            judul = r
        else:
            baris.append([angka(x) for x in r])
    return catatan, judul, baris


def sheet_mentah(wb, nama, f, ket):
    catatan, judul, baris = baca_csv(f)
    ws = wb.create_sheet(nama)
    ws.cell(row=1, column=1, value=f"{nama}: {ket}").font = F_TEBAL
    r0 = 2
    for c in catatan:
        ws.cell(row=r0, column=1, value=c).font = F_CATAT
        r0 += 1
    header(ws, r0, judul)
    for i, b in enumerate(baris, r0 + 1):
        for j, v in enumerate(b, 1):
            ws.cell(row=i, column=j, value=v)
    ws.freeze_panes = ws.cell(row=r0 + 1, column=2)
    lebar(ws, [9] * len(judul))
    return judul, baris


def olah_jalan(judul, baris, ket):
    """Angka per jalan, cara hitungnya sama dengan Tabel 2 di dokumen hasil uji."""
    m = re.search(r"menyala ke-(\d+), (.*?), (\d+\.\d+) s, baterai (\d+) -> min (\d+) mV, alasan: (.*?)(?: \(|$)", ket)
    if not m:
        return None
    boot, mode, lama, va, vm, why = int(m.group(1)), m.group(2), float(m.group(3)), int(m.group(4)), int(m.group(5)), m.group(6).strip()
    k = {n: i for i, n in enumerate(judul)}
    t = [b[k["t_ms"]] for b in baris]
    pos = [b[k["posisi"]] for b in baris]
    pola = [int(str(b[k["pola"]]), 16) for b in baris]
    pl = [b[k["pwm_kiri"]] for b in baris]
    pr = [b[k["pwm_kanan"]] for b in baris]
    jalan = [i for i in range(len(baris)) if pl[i] != 0 or pr[i] != 0]
    lihat = [i for i in jalan if pola[i] != 0]
    pct = len(lihat) / max(1, len(jalan))
    ap = [abs(pos[i]) * MM_PER_POS for i in lihat]
    rata = sum(ap) / len(ap) if ap else None
    pwm = sum((pl[i] + pr[i]) / 2 for i in jalan) / len(jalan) if jalan else None
    hilang = None
    if lihat and "garis hilang" in why:
        hilang = round(lama * 1000 - t[max(lihat)])
    return dict(boot=boot, mode=mode, lama=lama, va=va / 1000, vm=vm / 1000, why=why, pct=pct,
                rata=None if rata is None else round(rata, 1), pwm=None if pwm is None else round(pwm), hilang=hilang,
                n=len(baris))


def sheet_jalan(wb, data):
    ws = wb.create_sheet("Jalan")
    ws["A1"] = "Rekaman jalan dari kotak hitam (25 sampel per detik). Angka per baris dihitung dari sheet jNNNN."
    ws["A1"].font = F_TEBAL
    kol = ["Jalan", "Menyala ke-", "Mode", "Lama (s)", "Berhenti karena", "Baterai awal (V)", "Baterai terendah (V)",
           "Garis terlihat", "Simpangan rata-rata (mm)", "PWM jalan rata-rata (0-255)", "Garis hilang -> berhenti (ms)", "Jumlah sampel"]
    header(ws, 2, kol)
    r = 3
    for nama, d in data:
        nilai = [nama, d["boot"], d["mode"], d["lama"], d["why"], d["va"], d["vm"], d["pct"], d["rata"], d["pwm"], d["hilang"], d["n"]]
        for j, v in enumerate(nilai, 1):
            ws.cell(row=r, column=j, value=v)
        ws.cell(row=r, column=8).number_format = "0%"
        ws.cell(row=r, column=4).number_format = "0.0"
        ws.cell(row=r, column=6).number_format = "0.00"
        ws.cell(row=r, column=7).number_format = "0.00"
        r += 1
    a, z = 3, r - 1
    r += 1
    ringkas = [
        ("Jumlah jalan ikut garis", f'=COUNTIF(C{a}:C{z},"ikut garis")', "0"),
        ("Total lama ikut garis (s)", f'=SUMIF(C{a}:C{z},"ikut garis",D{a}:D{z})', "0.0"),
        ("Rata-rata lama ikut garis (s)", f'=AVERAGEIF(C{a}:C{z},"ikut garis",D{a}:D{z})', "0.0"),
        ("Berhenti karena garis hilang (jalan)", f'=COUNTIF(E{a}:E{z},"garis hilang*")', "0"),
        ("Garis hilang -> berhenti tercepat (ms)", f"=MIN(K{a}:K{z})", "0"),
        ("Garis hilang -> berhenti terlama (ms)", f"=MAX(K{a}:K{z})", "0"),
        ("Garis hilang -> berhenti rata-rata (ms)", f"=AVERAGE(K{a}:K{z})", "0"),
        ("Baterai terendah selama jalan (V)", f"=MIN(G{a}:G{z})", "0.00"),
        ("Baterai terendah per sel (V)", f"=MIN(G{a}:G{z})/2", "0.00"),
        ("Garis terlihat terendah / tertinggi", f'=TEXT(MIN(H{a}:H{z}),"0%")&" / "&TEXT(MAX(H{a}:H{z}),"0%")', "@"),
    ]
    for lab, f, fmt in ringkas:
        ws.cell(row=r, column=1, value=lab).font = F_TEBAL
        c = ws.cell(row=r, column=4, value=f)
        c.number_format = fmt
        r += 1
    r += 1
    for t in [
        "Garis terlihat = persen sampel saat motor jalan (PWM kiri atau kanan bukan 0) yang pola sensornya bukan 000.",
        "Simpangan rata-rata = rata-rata |posisi| x 41,39 mm / 1000, hanya sampel yang melihat garis.",
        "Garis hilang -> berhenti = lama jalan dikurangi waktu sampel terakhir yang melihat garis (ketelitian +-40 ms, 25 sampel/s).",
        "Berhenti karena 'web' = dihentikan sendiri dari halaman web, bukan kegagalan robot.",
    ]:
        ws.cell(row=r, column=1, value=t).font = F_CATAT
        r += 1
    ws.freeze_panes = "B3"
    lebar(ws, [34, 11, 12, 10, 26, 13, 15, 12, 15, 15, 17, 11])


def baca_konsol(folder):
    p = os.path.join(folder, "konsol.txt")
    return io.open(p, encoding="utf-8").read().splitlines() if os.path.exists(p) else []


def sheet_program(wb, konsol):
    ws = wb.create_sheet("Program")
    ws["A1"] = "Hasil program index (prog jalan) dan rute, dibaca dari log konsol robot."
    ws["A1"].font = F_TEBAL
    header(ws, 2, ["No", "Menyala ke-", "Jenis", "Hasil", "Lama (s)", "Baris log asli", "Ikut hitung keterulangan (s)"])
    boot, r, no = 0, 3, 1
    for l in konsol:
        m = re.match(r"===== menyala ke-(\d+)", l)
        if m:
            boot = int(m.group(1))
            continue
        m1 = re.match(r"program (selesai|berhenti) dalam ([\d.]+) s: (.*)$", l)
        m2 = re.match(r"((?:Selesai|Gagal)[^,]*), ([\d.]+) s, indeks (.*)$", l)
        if not (m1 or m2):
            continue
        if m1:
            jenis, hasil, lama = "program index", m1.group(3), float(m1.group(2))
        else:
            jenis, hasil, lama = "rute", f"{m2.group(1)}, indeks {m2.group(3)}", float(m2.group(2))
        for j, v in enumerate([no, boot, jenis, hasil, lama, l], 1):
            ws.cell(row=r, column=j, value=v)
        ws.cell(row=r, column=7, value=f'=IF(AND(C{r}="program index",LEFT(D{r},7)="Selesai"),E{r},"")')
        ws.cell(row=r, column=5).number_format = "0.00"
        ws.cell(row=r, column=7).number_format = "0.00"
        r += 1
        no += 1
    a, z = 3, max(3, r - 1)
    r += 1
    for lab, f, fmt in [
        ("Jumlah percobaan", f"=COUNTA(C{a}:C{z})", "0"),
        ("Selesai", f'=COUNTIF(D{a}:D{z},"Selesai*")', "0"),
        ("Persen selesai", f'=COUNTIF(D{a}:D{z},"Selesai*")/COUNTA(C{a}:C{z})', "0%"),
        ("Keterulangan: rata-rata waktu (s)", f"=AVERAGE(G{a}:G{z})", "0.00"),
        ("Keterulangan: simpangan baku (s)", f"=STDEV(G{a}:G{z})", "0.00"),
        ("Keterulangan: simpangan baku / rata-rata", f"=STDEV(G{a}:G{z})/AVERAGE(G{a}:G{z})", "0.0%"),
    ]:
        ws.cell(row=r, column=1, value=lab).font = F_TEBAL
        ws.cell(row=r, column=5, value=f).number_format = fmt
        r += 1
    ws.cell(row=r + 1, column=1,
            value="Keterulangan hanya memakai program index yang selesai. Log tidak mencatat apakah belokan terjadi di simpang yang benar.").font = F_CATAT
    lebar(ws, [38, 11, 14, 42, 10, 70, 18])


def sheet_baterai(wb, konsol):
    ws = wb.create_sheet("Baterai")
    ws["A1"] = "Baterai tiap 60 s dan saat mulai/selesai jalan, dari log konsol robot."
    ws["A1"].font = F_TEBAL
    header(ws, 2, ["Menyala ke-", "Detik sejak menyala", "Kejadian", "Baterai (V)", "Per sel (V)"])
    boot, r = 0, 3
    for l in konsol:
        m = re.match(r"===== menyala ke-(\d+).*baterai ([\d.]+) V", l)
        if m:
            boot = int(m.group(1))
            v, t, kej = float(m.group(2)), 0, "menyala"
        else:
            m = re.match(r"\[(\d+) s\] baterai ([\d.]+) V", l)
            if m:
                t, v, kej = int(m.group(1)), float(m.group(2)), "catatan 60 s"
            else:
                m = re.match(r"\[kotak\] (mulai .*?), baterai ([\d.]+) V", l)
                if not m:
                    continue
                t, v, kej = None, float(m.group(2)), m.group(1)
        for j, val in enumerate([boot, t, kej, v], 1):
            ws.cell(row=r, column=j, value=val)
        ws.cell(row=r, column=5, value=f'=IF(D{r}>0,D{r}/2,"")')
        ws.cell(row=r, column=4).number_format = "0.00"
        ws.cell(row=r, column=5).number_format = "0.00"
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Baterai 0,00 V = robot hanya dari USB (saklar baterai mati).").font = F_CATAT
    ws.freeze_panes = "A3"
    lebar(ws, [12, 18, 24, 12, 12])


def sheet_menyala(wb, konsol):
    ws = wb.create_sheet("Menyala")
    ws["A1"] = "Tiap kali robot menyala ulang, dari log konsol robot."
    ws["A1"].font = F_TEBAL
    header(ws, 2, ["Menyala ke-", "Sebab", "Baterai (V)", "Kotak terpakai (KB)", "Baris log asli"])
    r = 3
    for l in konsol:
        m = re.match(r"===== menyala ke-(\d+), sebab: (\w+).*?baterai ([\d.]+) V, kotak (\d+)/(\d+) KB", l)
        if not m:
            continue
        for j, v in enumerate([int(m.group(1)), m.group(2), float(m.group(3)), int(m.group(4)), l], 1):
            ws.cell(row=r, column=j, value=v)
        r += 1
    ws.cell(row=r + 1, column=1, value="Nomor yang melompat = robot menyala tanpa sempat menulis log (mis. menyala sangat singkat).").font = F_CATAT
    lebar(ws, [12, 12, 12, 18, 100])


def sheet_tabel_md(wb, md):
    teks = io.open(md, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(teks):
        m = re.match(r"##\s+(Tabel\s+\d+)\.?\s*(.*)$", teks[i])
        if m:
            judul_sheet, judul = m.group(1), f"{m.group(1)}. {m.group(2)}"
            j = i + 1
            while j < len(teks) and not teks[j].startswith("|"):
                j += 1
            baris = []
            while j < len(teks) and teks[j].startswith("|"):
                sel = [s.strip().replace("**", "") for s in teks[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", s) for s in sel):
                    baris.append(sel)
                j += 1
            if baris:
                ws = wb.create_sheet(judul_sheet)
                ws["A1"] = judul
                ws["A1"].font = F_JUDUL
                header(ws, 2, baris[0])
                for r, b in enumerate(baris[1:], 3):
                    for c, v in enumerate(b, 1):
                        cell = ws.cell(row=r, column=c, value=v)
                        cell.alignment = Alignment(wrap_text=True, vertical="top")
                ws.cell(row=len(baris) + 3, column=1, value=f"Disalin apa adanya dari {os.path.basename(md)}.").font = F_CATAT
                lebar(ws, [max(8, min(60, max(len(str(b[c])) for b in baris if c < len(b)) + 2)) for c in range(len(baris[0]))])
            i = j
        else:
            i += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--tabel", default="")
    ap.add_argument("--keluar", default="")
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    nama_folder = os.path.basename(folder.rstrip("\\/"))
    keluar = a.keluar or os.path.join(folder, f"bahan-{nama_folder}.xlsx")
    ringkas = baca_ringkasan(folder)
    konsol = baca_konsol(folder)

    wb = Workbook()
    ws = wb.active
    ws.title = "Keterangan"

    berkas = sorted(glob.glob(os.path.join(folder, "[js][0-9][0-9][0-9][0-9].csv")))
    data_jalan, mentah = [], []
    for f in berkas:
        nama = os.path.basename(f)[:5]
        ket = ringkas.get(nama, "")
        _, judul, baris = baca_csv(f)
        mentah.append((nama, ket, len(baris)))
        if nama.startswith("j"):
            d = olah_jalan(judul, baris, ket)
            if d:
                data_jalan.append((nama, d))
    if a.tabel:
        sheet_tabel_md(wb, a.tabel)
    sheet_jalan(wb, data_jalan)
    sheet_program(wb, konsol)
    sheet_baterai(wb, konsol)
    sheet_menyala(wb, konsol)
    for f, (nama, ket, _) in zip(berkas, mentah):
        sheet_mentah(wb, nama, f, ket)

    ws["A1"] = f"Bahan data uji LFM X1 dari kotak hitam robot ({nama_folder})"
    ws["A1"].font = F_JUDUL
    isi = [
        ("Sumber", f"Ekspor kotak hitam ESP32 lewat USB (firmware/tools/ambil_kotak.ps1), folder docs/data-uji/{nama_folder}."),
        ("Dibuat oleh", "firmware/tools/bahan_kotak.py; angka tidak diubah, hanya dibaca dan dihitung dari berkas ekspor."),
        ("", ""),
        ("Sheet", "Isi"),
    ]
    if a.tabel:
        isi.append(("Tabel N", f"Tabel dari {os.path.basename(a.tabel)} (dipakai di laporan 2.2.20, Tabel 2.26-2.28)."))
    isi += [
        ("Jalan", "Satu baris per rekaman jalan (ikut garis / rute), ringkasan di bawahnya pakai rumus."),
        ("Program", "Hasil 'prog jalan' dan rute dari log konsol; keterulangan waktu pakai rumus STDEV/AVERAGE."),
        ("Baterai", "Tegangan baterai tiap 60 s, saat menyala, dan saat mulai jalan."),
        ("Menyala", "Tiap kali robot menyala ulang + sebabnya."),
        ("jNNNN", "Data mentah jalan: t_ms, vbat_mv, posisi (-1000..1000), pola (hex 3 cabang), koreksi PID, PWM kiri/kanan, S1-S12 mentah (ADC 0-4095)."),
        ("sNNNN", "Data mentah rekam simpang: jarak encoder, posisi, cabang kiri/kanan, fase rute, PWM, S1-S12 ternormalisasi 0-1000."),
        ("", ""),
        ("Rekaman di berkas ini", ""),
    ]
    for nama, ket, n in mentah:
        isi.append((nama, f"{ket} [{n} baris]"))
    for r, (k, v) in enumerate(isi, 3):
        ws.cell(row=r, column=1, value=k).font = F_TEBAL if k in ("Sheet", "Rekaman di berkas ini") or r <= 4 else F_BIASA
        ws.cell(row=r, column=2, value=v).font = F_TEBAL if k == "Sheet" else F_BIASA
    lebar(ws, [24, 130])

    for s in wb.worksheets:
        huruf_biasa(s)
    wb.calculation.fullCalcOnLoad = True  # rumus dihitung Excel / Google Sheets saat dibuka
    wb.save(keluar)
    print(keluar)
    print("sheet:", ", ".join(wb.sheetnames))


if __name__ == "__main__":
    main()
