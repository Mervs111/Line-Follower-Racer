# -*- coding: utf-8 -*-
"""Generator 3 diagram Draw.io simpel dengan foto komponen asli tertanam (offline-ready)
plus pratinjau PNG cepat. Pin mengacu pada firmware/lib/LineFollower/src/Pins.h.
"""
import base64
import html
import io
import math
import pathlib
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = pathlib.Path(__file__).resolve().parent
KOMP_DIR = OUT_DIR / "komponen"
PREV_DIR = OUT_DIR / "pratinjau"
KOMP_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# Clean old files if renamed
for old in ("2-diagram-blok-sistem.drawio", "3-arsitektur-sistem.drawio"):
    (OUT_DIR / old).unlink(missing_ok=True)
for old in ("2-diagram-blok-sistem.png", "2-diagram-blok-sistem.svg",
            "3-arsitektur-sistem.png", "3-arsitektur-sistem.svg"):
    (PREV_DIR / old).unlink(missing_ok=True)

# Extract image14 (PCB sensor render) from scratch laporan if not yet present
SCRATCH_LAP = pathlib.Path(r"C:\Users\revis\.gemini\antigravity\brain\b48c3b53-2b23-4c78-a674-a65005bb65c3\scratch\laporan.md")
if SCRATCH_LAP.exists() and not (KOMP_DIR / "pcb_sensor.png").exists():
    src = SCRATCH_LAP.read_text(encoding="utf-8")
    m = re.search(r"\[image14\]:\s*<data:image/(\w+);base64,([^>]+)>", src)
    if m:
        (KOMP_DIR / f"pcb_sensor.{m.group(1)}").write_bytes(base64.b64decode(m.group(2)))


# Mode hitam putih (21/12, permintaan user: gaya laporan polos, tanpa warna).
HITAM_PUTIH = True
DAYA = {"#EA580C", "#DC2626", "#D97706"}  # warna lama jalur daya -> garis tebal


def bw_html(value: str) -> str:
    return re.sub(r"color:#[0-9A-Fa-f]{6}", "color:#000000", value) if HITAM_PUTIH else value


def load_b64(img_path: pathlib.Path, max_px=300) -> tuple[str, Image.Image]:
    im = Image.open(img_path).convert("LA" if HITAM_PUTIH else "RGBA").convert("RGBA")
    im.thumbnail((max_px, max_px), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png,{b64}", im


PHOTOS = {
    "esp32": load_b64(KOMP_DIR / "image7.png"),
    "qre": load_b64(KOMP_DIR / "image8.png"),
    "pcb_sensor": load_b64(KOMP_DIR / "pcb_sensor.png") if (KOMP_DIR / "pcb_sensor.png").exists() else load_b64(KOMP_DIR / "image8.png"),
    "motor": load_b64(KOMP_DIR / "image9.png"),
    "tb6612": load_b64(KOMP_DIR / "image10.png"),
    "baterai": load_b64(KOMP_DIR / "image11.png"),
    "mp1584": load_b64(KOMP_DIR / "image12.png"),
}


class DrawioDiagram:
    def __init__(self, diag_id: str, name: str, width: int, height: int):
        self.diag_id = diag_id
        self.name = name
        self.width = width
        self.height = height
        self.cells = []
        self._next_id = 2

    def _id(self) -> str:
        cid = str(self._next_id)
        self._next_id += 1
        return cid

    def add_box(self, x, y, w, h, value="", fill="#FFFFFF", stroke="#64748B",
                font_color="#0F172A", font_size=12, rounded=True, dashed=False,
                stroke_width=1.5, align="center", valign="middle", bold=False,
                arc_size=10, spacing_top=6):
        if HITAM_PUTIH:
            fill = "none" if fill == "none" else "#FFFFFF"
            stroke, font_color, rounded, value = "#000000", "#000000", False, bw_html(value)
            stroke_width = min(stroke_width, 1.3)
        cid = self._id()
        parts = [
            f"rounded={'1' if rounded else '0'}", "whiteSpace=wrap", "html=1",
            f"fillColor={fill}", f"strokeColor={stroke}", f"strokeWidth={stroke_width}",
            f"fontColor={font_color}", f"fontSize={font_size}", "fontFamily=Helvetica",
            f"align={align}", f"verticalAlign={valign}", f"arcSize={arc_size}",
            f"spacingTop={spacing_top}", "spacingLeft=6", "spacingRight=6",
        ]
        if dashed:
            parts += ["dashed=1", "dashPattern=6 4"]
        if bold:
            parts.append("fontStyle=1")
        self.cells.append({
            "kind": "box", "id": cid, "x": x, "y": y, "w": w, "h": h,
            "value": value, "style": ";".join(parts) + ";",
            "meta": dict(fill=fill, stroke=stroke, font_color=font_color, font_size=font_size,
                         rounded=rounded, dashed=dashed, stroke_width=stroke_width,
                         align=align, valign=valign, bold=bold, arc_size=arc_size,
                         spacing_top=spacing_top, shape="rect"),
        })
        return cid

    def add_ellipse(self, x, y, w, h, value: str, fill="#FFFFFF", stroke="#1E3A5F",
                    font_color="#0F172A", font_size=22, stroke_width=2.0):
        if HITAM_PUTIH:
            fill, stroke, font_color, stroke_width = "#FFFFFF", "#000000", "#000000", 1.3
        cid = self._id()
        style = (
            f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={fill};"
            f"strokeColor={stroke};strokeWidth={stroke_width};fontColor={font_color};"
            f"fontSize={font_size};fontFamily=Helvetica;fontStyle=1;"
        )
        self.cells.append({
            "kind": "box", "id": cid, "x": x, "y": y, "w": w, "h": h,
            "value": value, "style": style,
            "meta": dict(fill=fill, stroke=stroke, font_color=font_color, font_size=font_size,
                         stroke_width=stroke_width, align="center", valign="middle",
                         bold=True, shape="ellipse"),
        })
        return cid

    def add_image(self, x, y, w, h, photo_key: str):
        cid = self._id()
        data_uri, pil_img = PHOTOS[photo_key]
        style = f"shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=1;aspect=fixed;image={data_uri};"
        self.cells.append({
            "kind": "image", "id": cid, "x": x, "y": y, "w": w, "h": h,
            "value": "", "style": style, "pil": pil_img,
        })
        return cid

    def add_photo_card(self, x, y, w, h, photo_key: str, title: str, subtitle: str = "",
                       fill="#FFFFFF", stroke="#64748B", img_h=None, stroke_width=1.6):
        """Card box with embedded component photo on top and clean caption below."""
        self.add_box(x, y, w, h, "", fill=fill, stroke=stroke, stroke_width=stroke_width, rounded=True)
        ih = img_h if img_h is not None else int(h * 0.56)
        self.add_image(x + 10, y + 8, w - 20, ih, photo_key)
        lbl = f"<b>{title}</b>" + (f"<br><span style='font-size:10.5px;color:#475569'>{subtitle}</span>" if subtitle else "")
        self.add_text(x + 6, y + ih + 10, w - 12, h - ih - 14, lbl,
                      font_size=12, font_color="#0F172A", align="center", valign="middle", bg="none")

    def add_text(self, x, y, w, h, value: str, font_size=12, font_color="#0F172A",
                 bold=False, align="left", valign="middle", bg="none"):
        if HITAM_PUTIH:
            if y < 70:  # judul + subjudul tidak digambar: judul ada di caption laporan
                return None
            font_color, value = "#000000", bw_html(value)
            bg = "none" if bg == "none" else "#FFFFFF"
        cid = self._id()
        style = (
            f"text;html=1;strokeColor=none;fillColor={bg};align={align};verticalAlign={valign};"
            f"whiteSpace=wrap;rounded=0;fontColor={font_color};fontSize={font_size};"
            f"fontFamily=Helvetica;fontStyle={'1' if bold else '0'};"
        )
        self.cells.append({
            "kind": "text", "id": cid, "x": x, "y": y, "w": w, "h": h,
            "value": value, "style": style,
            "meta": dict(fill=bg, font_color=font_color, font_size=font_size,
                         align=align, valign=valign, bold=bold),
        })
        return cid

    def add_edge(self, pts, stroke="#1D4ED8", stroke_width=2.0, dashed=False,
                 end_arrow="block", start_arrow="none", label="", label_pos=None,
                 label_w=160, label_bg="#FFFFFF", label_color=None):
        if HITAM_PUTIH:
            stroke_width = 2.6 if stroke.upper() in DAYA else 1.4
            stroke = label_color = "#000000"
        cid = self._id()
        parts = [
            f"endFill={'1' if end_arrow != 'none' else '0'}", f"endArrow={end_arrow}",
            f"startArrow={start_arrow}", f"startFill={'1' if start_arrow != 'none' else '0'}",
            f"strokeColor={stroke}", f"strokeWidth={stroke_width}", "rounded=0", "html=1",
        ]
        if dashed:
            parts += ["dashed=1", "dashPattern=6 4"]
        self.cells.append({
            "kind": "edge", "id": cid, "pts": pts, "style": ";".join(parts) + ";",
            "meta": dict(stroke=stroke, stroke_width=stroke_width, dashed=dashed,
                         end_arrow=end_arrow, start_arrow=start_arrow),
        })
        if label and label_pos:
            lx, ly = label_pos
            lh = 17 * (label.count("<br>") + 1) + 4
            self.add_text(lx - label_w / 2, ly - lh / 2, label_w, lh, label,
                          font_size=10.5, font_color=label_color or stroke,
                          align="center", valign="middle", bg=label_bg, bold=True)
        return cid

    def to_diagram_element(self) -> ET.Element:
        diag = ET.Element("diagram", {"id": self.diag_id, "name": self.name})
        model = ET.SubElement(diag, "mxGraphModel", {
            "dx": "1300", "dy": "800", "grid": "1", "gridSize": "10",
            "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1",
            "fold": "1", "page": "1", "pageScale": "1",
            "pageWidth": str(self.width), "pageHeight": str(self.height),
            "math": "0", "shadow": "0",
        })
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", {"id": "0"})
        ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})

        for c in self.cells:
            if c["kind"] in ("box", "text", "image"):
                cell = ET.SubElement(root, "mxCell", {
                    "id": c["id"], "value": c["value"], "style": c["style"],
                    "vertex": "1", "parent": "1",
                })
                ET.SubElement(cell, "mxGeometry", {
                    "x": str(c["x"]), "y": str(c["y"]),
                    "width": str(c["w"]), "height": str(c["h"]), "as": "geometry",
                })
            elif c["kind"] == "edge":
                cell = ET.SubElement(root, "mxCell", {
                    "id": c["id"], "value": "", "style": c["style"],
                    "edge": "1", "parent": "1",
                })
                geom = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
                ET.SubElement(geom, "mxPoint", {"x": str(c["pts"][0][0]), "y": str(c["pts"][0][1]), "as": "sourcePoint"})
                ET.SubElement(geom, "mxPoint", {"x": str(c["pts"][-1][0]), "y": str(c["pts"][-1][1]), "as": "targetPoint"})
                if len(c["pts"]) > 2:
                    arr = ET.SubElement(geom, "Array", {"as": "points"})
                    for px, py in c["pts"][1:-1]:
                        ET.SubElement(arr, "mxPoint", {"x": str(px), "y": str(py)})
        return diag


# ==============================================================================
# 1. DIAGRAM BLOK KENDALI (SIMPLE & BERSIH)
# ==============================================================================
def build_kendali_simple() -> DrawioDiagram:
    d = DrawioDiagram("kendali-simple", "Diagram Blok Kendali", 1180, 500)
    d.add_text(30, 18, 1120, 30, "Diagram Blok Sistem Kendali Loop Tertutup — LFM X1",
               font_size=20, bold=True)
    d.add_text(30, 48, 1120, 20, "Kendali PD 1 kHz di ESP32 · Umpan balik sensor garis (luar) &amp; encoder motor (dalam)",
               font_size=12, font_color="#475569")

    # Forward path (y center = 225)
    d.add_box(30, 190, 120, 70, "<b>Setpoint</b><br><span style='font-size:11px;color:#475569'>Garis tengah<br>(posisi = 0)</span>",
              fill="#F8FAFC", stroke="#94A3B8")
    d.add_ellipse(196, 201, 48, 48, "Σ")
    d.add_text(174, 192, 22, 18, "+", font_size=14, font_color="#1E3A5F", bold=True, align="center")
    d.add_text(192, 250, 22, 18, "−", font_size=15, font_color="#1E3A5F", bold=True, align="center")

    d.add_box(292, 180, 180, 90,
              "<b>Kontroler PD (ESP32)</b><br><span style='font-size:11px;color:#DBEAFE'>u = Kp·e + Kd·Δe<br>Laju 1 kHz · PWM kiri/kanan</span>",
              fill="#1E3A5F", stroke="#0F172A", font_color="#FFFFFF")

    d.add_box(526, 180, 166, 90,
              "<b>Driver TB6612FNG</b><br><span style='font-size:11px;color:#475569'>2 kanal motor (20 kHz)<br>Kiri &amp; Kanan</span>",
              fill="#FFFFFF", stroke="#1D4ED8")

    d.add_box(746, 180, 166, 90,
              "<b>2× Motor N20 + Roda</b><br><span style='font-size:11px;color:#475569'>6 V 500 RPM<br>Ban silikon Ø36 mm</span>",
              fill="#FFFFFF", stroke="#64748B")

    d.add_box(970, 180, 174, 90,
              "<b>Robot di Lintasan</b><br><span style='font-size:11px;color:#78350F'>Arah &amp; posisi robot<br>mengikuti garis hitam</span>",
              fill="#FEF3C7", stroke="#D97706", font_color="#78350F")

    # Disturbance
    d.add_box(970, 86, 174, 52, "<b>Gangguan</b><br><span style='font-size:10.5px;color:#475569'>Tikungan, selip, cahaya</span>",
              fill="#FFFFFF", stroke="#64748B", dashed=True, font_size=11)

    # Inner loop: Encoder
    d.add_box(746, 86, 166, 52, "<b>2× Encoder Motor</b><br><span style='font-size:10.5px;color:#065F46'>Jarak &amp; sudut belok</span>",
              fill="#ECFDF5", stroke="#059669", font_color="#065F46", font_size=11)

    # Outer loop: Sensor Garis
    d.add_box(560, 356, 260, 72,
              "<b>Sensor Garis (12× QRE1113GR + Mux)</b><br><span style='font-size:11px;color:#475569'>ADC1 GPIO36 → Posisi garis (−1000..+1000)</span>",
              fill="#EFF6FF", stroke="#2563EB")

    # Edges
    d.add_edge([(150, 225), (196, 225)], stroke="#1D4ED8", label="r", label_pos=(172, 210), label_w=24, label_bg="none")
    d.add_edge([(244, 225), (292, 225)], stroke="#1D4ED8", label="e", label_pos=(268, 210), label_w=24, label_bg="none")
    d.add_edge([(472, 225), (526, 225)], stroke="#1D4ED8", label="PWM", label_pos=(499, 210), label_w=46, label_bg="none")
    d.add_edge([(692, 225), (746, 225)], stroke="#1D4ED8", label="A/B", label_pos=(719, 210), label_w=36, label_bg="none")
    d.add_edge([(912, 225), (970, 225)], stroke="#64748B", dashed=True, label="gerak", label_pos=(941, 210), label_w=46, label_bg="none")
    d.add_edge([(1057, 138), (1057, 180)], stroke="#64748B", dashed=True)

    # Encoder inner loop
    d.add_edge([(829, 180), (829, 138)], stroke="#64748B", dashed=True, label="putaran", label_pos=(864, 159), label_w=54, label_bg="none")
    d.add_edge([(746, 112), (382, 112), (382, 180)], stroke="#059669",
               label="Umpan balik encoder (PCNT)", label_pos=(564, 98), label_w=190, label_bg="none")

    # Sensor outer loop
    d.add_edge([(1057, 270), (1057, 392), (820, 392)], stroke="#64748B", dashed=True,
               label="pantulan IR garis", label_pos=(944, 378), label_w=120, label_bg="none")
    d.add_edge([(560, 392), (220, 392), (220, 249)], stroke="#1D4ED8",
               label="y = posisi garis terukur", label_pos=(390, 378), label_w=170, label_bg="none")

    # Simple legend
    d.add_box(30, 448, 1114, 34,
              "<span style='font-size:11px;color:#334155'>"
              "<b>———</b> Sinyal listrik &nbsp;&nbsp;|&nbsp;&nbsp; "
              "<b>- - -</b> Gerak &amp; pantulan fisik &nbsp;&nbsp;|&nbsp;&nbsp; "
              "e = r − y (error posisi)</span>",
              fill="#F8FAFC", stroke="#E2E8F0", font_size=11)
    return d


# ==============================================================================
# 2. ARSITEKTUR SISTEM SIMPLE (DENGAN FOTO KOMPONEN ASLI)
# ==============================================================================
def build_arsitektur_simple() -> DrawioDiagram:
    d = DrawioDiagram("arsitektur-simple", "Arsitektur Sistem (Simple)", 1220, 740)
    d.add_text(30, 16, 1160, 30, "Arsitektur Sistem — Robot Line Follower LFM X1",
               font_size=20, bold=True)
    d.add_text(30, 46, 1160, 20, "Gambaran ringkas komponen utama, alur kendali, komunikasi Wi-Fi/USB, dan catu daya",
               font_size=12, font_color="#475569")

    # Top: User / Laptop
    d.add_box(420, 82, 380, 74,
              "<b>Laptop / HP Pengguna</b><br><span style='font-size:11px;color:#1E40AF'>Halaman Web (192.168.4.1) · Simulator Blockly · Mind+ V2</span>",
              fill="#EFF6FF", stroke="#2563EB", stroke_width=2.0)

    # Center: ESP32 with photo
    d.add_photo_card(490, 224, 240, 178, "esp32",
                     "ESP32 DevKit",
                     "Kendali PD 1 kHz · Path Planning<br>Wi-Fi LFM-X1 · Kotak Hitam",
                     fill="#F8FAFC", stroke="#1E3A5F", img_h=96, stroke_width=2.2)

    # Left: PCB Sensor with photo
    d.add_photo_card(46, 224, 246, 178, "pcb_sensor",
                     "PCB Sensor Garis",
                     "12× QRE1113GR + Mux CD74HC4067<br>Membaca posisi garis &amp; simpang",
                     fill="#FFFFFF", stroke="#0284C7", img_h=96)

    # Right: TB6612 -> Motor N20 with photos
    d.add_photo_card(824, 224, 170, 178, "tb6612",
                     "Driver TB6612FNG",
                     "Penggerak 2 motor<br>PWM 20 kHz",
                     fill="#FFFFFF", stroke="#059669", img_h=96)
    d.add_photo_card(1024, 224, 170, 178, "motor",
                     "2× Motor N20",
                     "500 RPM + Encoder<br>Ban Ø36 × 19 mm",
                     fill="#ECFDF5", stroke="#059669", img_h=96)

    # Bottom-left: Indikator (OLED & Buzzer) — simple clean card
    d.add_box(46, 514, 246, 92,
              "<b>Tampilan &amp; Indikator</b><br><span style='font-size:11px;color:#475569'>• OLED 0,96\" (I2C)<br>• Buzzer Aktif (alarm &amp; beep)</span>",
              fill="#F5F3FF", stroke="#7C3AED")

    # Bottom-center & right: Catu Daya with real component photos!
    d.add_box(366, 480, 828, 198, "<b>Sistem Catu Daya</b>",
              fill="#FEFCE8", stroke="#EAB308", font_color="#854D0E",
              align="left", valign="top", spacing_top=8, font_size=12.5)
    d.add_photo_card(390, 514, 232, 148, "baterai",
                     "Baterai 2S 18650 (7,4 V)",
                     "+ BMS 2S 8A &amp; Charger USB-C",
                     fill="#FFFFFF", stroke="#EA580C", img_h=82)
    d.add_photo_card(682, 514, 226, 148, "mp1584",
                     "Buck MP1584 (5 V)",
                     "Penurun tegangan ke +5 V",
                     fill="#FFFFFF", stroke="#DC2626", img_h=82)
    d.add_box(964, 536, 206, 104,
              "<b>Distribusi Tegangan</b><br><span style='font-size:11px;color:#475569'>"
              "• <b>7,4 V</b> → Driver Motor<br>"
              "• <b>+5 V</b> → ESP32 &amp; LED Sensor<br>"
              "• <b>+3,3 V</b> → Mux, Encoder, OLED</span>",
              fill="#FFFFFF", stroke="#F59E0B", align="left")

    # Clean Arrows!
    # Laptop <-> ESP32
    d.add_edge([(610, 156), (610, 224)], stroke="#2563EB", start_arrow="block", end_arrow="block",
               label="Wi-Fi Hotspot LFM-X1 / USB-C", label_pos=(610, 190), label_w=210)
    # Sensor <-> ESP32
    d.add_edge([(292, 294), (490, 294)], stroke="#0284C7", label="Data 12 sensor (ADC1)", label_pos=(391, 278), label_w=154, label_bg="none")
    d.add_edge([(490, 336), (292, 336)], stroke="#0284C7", label="Pilih kanal S0–S3", label_pos=(391, 352), label_w=134, label_bg="none")
    # ESP32 -> TB6612 -> Motor
    d.add_edge([(730, 313), (824, 313)], stroke="#059669", label="PWM &amp; Arah", label_pos=(777, 296), label_w=84, label_bg="none")
    d.add_edge([(994, 313), (1024, 313)], stroke="#059669")
    # Encoder feedback Motor -> ESP32 cleanly over top!
    d.add_edge([(1109, 224), (1109, 178), (690, 178), (690, 224)], stroke="#059669",
               label="Umpan balik encoder A/B (ke ESP32)", label_pos=(955, 164), label_w=230, label_bg="none")
    # ESP32 -> Indikator
    d.add_edge([(540, 402), (540, 434), (169, 434), (169, 514)], stroke="#7C3AED",
               label="I2C OLED &amp; Buzzer", label_pos=(320, 420), label_w=130, label_bg="none")
    # Power chain inside Catu Daya
    d.add_edge([(622, 588), (682, 588)], stroke="#EA580C", stroke_width=2.2)
    d.add_edge([(908, 588), (964, 588)], stroke="#DC2626", stroke_width=2.2)
    # Power connections UP from Catu Daya to ESP32, TB6612, and Sensor!
    d.add_edge([(506, 514), (506, 456), (909, 456), (909, 402)], stroke="#EA580C", stroke_width=2.2,
               label="VBAT 7,4 V ke Motor &amp; Cek Baterai", label_pos=(652, 444), label_w=210, label_bg="none")
    d.add_edge([(795, 514), (795, 426), (620, 426), (620, 402)], stroke="#DC2626", stroke_width=2.2,
               label="+5 V ke ESP32", label_pos=(716, 415), label_w=96, label_bg="#FFFFFF")

    # Legend
    d.add_box(30, 694, 1164, 32,
              "<span style='font-size:11px;color:#334155'>"
              "Garis tipis: sinyal data dan kendali &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Garis tebal: jalur daya (baterai 7,4 V dan +5 V)</span>",
              fill="#F8FAFC", stroke="#E2E8F0", font_size=11)
    return d


# ==============================================================================
# 3. WIRING DIAGRAM DENGAN FOTO KOMPONEN ASLI (PIN AKURAT Pins.h)
# ==============================================================================
def build_wiring_foto() -> DrawioDiagram:
    d = DrawioDiagram("wiring-foto", "Wiring Diagram (Foto Komponen)", 1360, 820)
    d.add_text(30, 16, 1300, 30, "Wiring Diagram — Robot Line Follower LFM X1",
               font_size=20, bold=True)
    d.add_text(30, 46, 1300, 20, "Sambungan pin aktual sesuai PCB Utama Tanpa PTH &amp; Pins.h (semua GND terhubung bersama)",
               font_size=12, font_color="#475569")

    # CENTER: ESP32 DevKit photo card (large, focal point!)
    d.add_photo_card(520, 250, 300, 224, "esp32",
                     "ESP32 DevKit (30 Pin)",
                     "ADC1: GPIO36 (Sensor), GPIO39 (Baterai)<br>VIN (+5 V) · 3V3 Out · GND",
                     fill="#F8FAFC", stroke="#1E3A5F", img_h=136, stroke_width=2.5)

    # TOP-LEFT: PCB Sensor Garis (photo)
    d.add_photo_card(36, 94, 276, 198, "pcb_sensor",
                     "PCB Sensor Garis (J1 JST 8 Pin)",
                     "12× QRE1113GR + Mux CD74HC4067<br>1:+5V · 2:3V3 · 3:GND · 4-7:S3-S0 · 8:SIG",
                     fill="#FFFFFF", stroke="#0284C7", img_h=112)

    # BOTTOM-LEFT: Baterai 2S + BMS + Saklar (photo) & MP1584 (photo)
    d.add_photo_card(36, 520, 236, 186, "baterai",
                     "Baterai 2S 18650 (7,4 V)",
                     "+ BMS 2S 8A · Charger USB-C<br>+ Saklar Utama ON/OFF",
                     fill="#FEFCE8", stroke="#EA580C", img_h=100)
    d.add_photo_card(322, 520, 212, 186, "mp1584",
                     "Buck MP1584 (5 V Tetap)",
                     "IN+ ← VBAT · OUT+ → +5 V<br>(lewat dioda 1N5819)",
                     fill="#FEF2F2", stroke="#DC2626", img_h=100)

    # Pembagi Tegangan (compact box between Baterai & ESP32)
    d.add_box(194, 344, 174, 72,
              "<b>Pembagi Baterai</b><br><span style='font-size:10.5px;color:#475569'>100 kΩ / 10 kΩ + 100 nF<br>VBAT → ADC GPIO39</span>",
              fill="#FFFBEB", stroke="#D97706")

    # TOP-RIGHT: Driver TB6612FNG (photo)
    d.add_photo_card(1036, 94, 286, 198, "tb6612",
                     "Driver Motor TB6612FNG",
                     "VM ← VBAT (7,4 V) · VCC ← 3,3 V<br>STBY: GPIO16 · AO1/2 (Kiri) · BO1/2 (Kanan)",
                     fill="#FFFFFF", stroke="#059669", img_h=112)

    # BOTTOM-RIGHT: Motor N20 + Encoder (photo)
    d.add_photo_card(1036, 470, 286, 206, "motor",
                     "2× Motor N20 + Encoder (J2 &amp; J3)",
                     "Kabel Motor: M+/M− ke AO1/2 &amp; BO1/2<br>Encoder: VCC 3,3 V · GND · Kanal A &amp; B",
                     fill="#ECFDF5", stroke="#059669", img_h=116)

    # BOTTOM-CENTER: OLED & Buzzer
    d.add_box(588, 566, 166, 74,
              "<b>OLED 0,96\" I2C</b><br><span style='font-size:10.5px;color:#475569'>SDA: GPIO21 · SCL: GPIO22<br>VCC: 3,3 V · GND</span>",
              fill="#F5F3FF", stroke="#7C3AED")
    d.add_box(782, 566, 166, 74,
              "<b>Buzzer Aktif</b><br><span style='font-size:10.5px;color:#475569'>Basis S8050: GPIO12<br>+ Pull-down 10 kΩ</span>",
              fill="#F5F3FF", stroke="#7C3AED")

    # ================= CLEAN COLORED WIRES =================
    # 1. PCB Sensor <-> ESP32
    d.add_edge([(312, 168), (584, 168), (584, 250)], stroke="#0284C7", stroke_width=2.2,
               label="MUX_SIG → GPIO36 (ADC1)", label_pos=(460, 152), label_w=172, label_bg="#FFFFFF")
    d.add_edge([(554, 250), (554, 214), (312, 214)], stroke="#2563EB", stroke_width=2.2,
               label="S0:26 · S1:25 · S2:33 · S3:32", label_pos=(432, 200), label_w=180, label_bg="#FFFFFF")

    # 2. Baterai -> MP1584 -> ESP32 VIN & PCB Sensor (+5V)
    d.add_edge([(272, 613), (322, 613)], stroke="#EA580C", stroke_width=2.6,
               label="VBAT", label_pos=(297, 598), label_w=42, label_bg="none")
    # VBAT -> Pembagi Baterai -> ESP32 GPIO39
    d.add_edge([(154, 520), (154, 380), (194, 380)], stroke="#EA580C", stroke_width=2.2,
               label="VBAT", label_pos=(126, 456), label_w=46, label_bg="none")
    d.add_edge([(368, 380), (520, 380)], stroke="#D97706", stroke_width=2.2,
               label="VBAT_SENSE → GPIO39", label_pos=(444, 364), label_w=148, label_bg="#FFFFFF")
    # MP1584 (+5V) -> ESP32 VIN & PCB Sensor (+5V)
    d.add_edge([(428, 520), (428, 444), (520, 444)], stroke="#DC2626", stroke_width=2.6,
               label="+5 V → ESP32 VIN", label_pos=(486, 496), label_w=108, label_bg="none")
    d.add_edge([(428, 444), (72, 444), (72, 292)], stroke="#DC2626", stroke_width=2.2,
               label="+5 V → LED Sensor", label_pos=(120, 430), label_w=120, label_bg="#FFFFFF")
    # VBAT (7,4V) -> TB6612 VM cleanly along bottom & right edge!
    d.add_edge([(154, 706), (154, 738), (1340, 738), (1340, 193), (1322, 193)], stroke="#EA580C", stroke_width=2.6,
               label="VBAT (6,4–8,4 V) → VM Driver Motor TB6612FNG", label_pos=(740, 726), label_w=310, label_bg="#FFFFFF")

    # 3. ESP32 -> TB6612FNG (Kanal A, Kanal B, STBY)
    d.add_edge([(740, 250), (740, 146), (1036, 146)], stroke="#059669", stroke_width=2.2,
               label="Kanal A (Kiri): PWMA 15 · AIN1 4 · AIN2 2", label_pos=(886, 130), label_w=246, label_bg="#FFFFFF")
    d.add_edge([(774, 250), (774, 192), (1036, 192)], stroke="#059669", stroke_width=2.2,
               label="Kanal B (Kanan): PWMB 18 · BIN1 17 · BIN2 5", label_pos=(902, 176), label_w=256, label_bg="#FFFFFF")
    d.add_edge([(806, 250), (806, 236), (1036, 236)], stroke="#0F766E", stroke_width=2.0,
               label="STBY → GPIO16", label_pos=(920, 222), label_w=114, label_bg="#FFFFFF")

    # 4. TB6612 -> Motors (AO1/2, BO1/2)
    d.add_edge([(1179, 292), (1179, 470)], stroke="#EA580C", stroke_width=2.6,
               label="AO1/2 (Motor Kiri)<br>BO1/2 (Motor Kanan)", label_pos=(1179, 378), label_w=150, label_bg="#FFFFFF")

    # 5. Encoders -> ESP32 (PCNT)
    d.add_edge([(1036, 520), (968, 520), (968, 366), (820, 366)], stroke="#10B981", stroke_width=2.2,
               label="ENC Kiri: GPIO13, 14<br>ENC Kanan: GPIO23, 19", label_pos=(906, 434), label_w=154, label_bg="#FFFFFF")

    # 6. ESP32 -> OLED & Buzzer
    d.add_edge([(670, 474), (670, 566)], stroke="#7C3AED", stroke_width=2.0,
               label="SDA 21 · SCL 22", label_pos=(618, 520), label_w=104, label_bg="#FFFFFF")
    d.add_edge([(746, 474), (746, 514), (865, 514), (865, 566)], stroke="#7C3AED", stroke_width=2.0,
               label="GPIO12", label_pos=(820, 502), label_w=64, label_bg="#FFFFFF")

    # Legend bar
    d.add_box(30, 766, 1300, 36,
              "<span style='font-size:11px;color:#334155'>"
              "Garis tebal: jalur daya (VBAT dan +5 V) &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Garis tipis: jalur sinyal &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Semua GND tersambung ke ground bersama di PCB</span>",
              fill="#F8FAFC", stroke="#E2E8F0", font_size=11)
    return d


def save_drawio(diagrams, out_path: pathlib.Path):
    mxfile = ET.Element("mxfile", {
        "host": "app.diagrams.net", "agent": "LFM-X1 Generator", "version": "24.7.0",
    })
    for d in diagrams:
        mxfile.append(d.to_diagram_element())
    ET.indent(mxfile, space="  ")
    xml_bytes = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(mxfile, encoding="utf-8")
    out_path.write_bytes(xml_bytes)
    print(f"Wrote {out_path.name} ({len(xml_bytes)//1024} KB)")


def _strip_html(val: str):
    parts = re.split(r"<br\s*/?>", val)
    out = []
    for p in parts:
        is_bold = "<b>" in p or "font-weight:700" in p
        m_col = re.search(r"color:(#[0-9A-Fa-f]{6})", p)
        m_sz = re.search(r"font-size:([0-9.]+)px", p)
        txt = html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\xa0", " ")
        out.append((txt, is_bold, m_col.group(1) if m_col else None, float(m_sz.group(1)) if m_sz else None))
    return out


def render_png(d: DrawioDiagram, stem: str):
    png_path = PREV_DIR / f"{stem}.png"
    S = 2
    img = Image.new("RGB", (d.width * S, d.height * S), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    font_cache = {}
    def get_font(sz, bold=False):
        key = (round(sz * S), bold)
        if key not in font_cache:
            path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
            try:
                font_cache[key] = ImageFont.truetype(path, max(10, int(round(sz * S))))
            except Exception:
                font_cache[key] = ImageFont.load_default()
        return font_cache[key]

    def draw_dashed_line(p1, p2, color, width, dash=12, gap=8):
        x1, y1 = p1
        x2, y2 = p2
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 1:
            return
        dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
        pos = 0.0
        while pos < dist:
            seg = min(dash, dist - pos)
            draw.line([(x1 + dx * pos, y1 + dy * pos), (x1 + dx * (pos + seg), y1 + dy * (pos + seg))],
                      fill=color, width=width)
            pos += dash + gap

    def draw_arrowhead(p_from, p_to, color, size=14):
        x1, y1 = p_from
        x2, y2 = p_to
        ang = math.atan2(y2 - y1, x2 - x1)
        poly = [
            (x2, y2),
            (x2 + size * math.cos(ang + math.pi - 0.42), y2 + size * math.sin(ang + math.pi - 0.42)),
            (x2 + size * math.cos(ang + math.pi + 0.42), y2 + size * math.sin(ang + math.pi + 0.42)),
        ]
        draw.polygon(poly, fill=color)

    def draw_lines(x, y, w, h, value, meta):
        if not value:
            return
        lines_info = _strip_html(value)
        base_sz = meta.get("font_size", 12)
        base_col = meta.get("font_color", "#0F172A")
        base_bold = meta.get("bold", False)
        align = meta.get("align", "center")
        valign = meta.get("valign", "middle")
        pt = meta.get("spacing_top", 4) * S

        rendered, total_h = [], 0
        for txt, is_b, col_o, sz_o in lines_info:
            sz = sz_o or base_sz
            f = get_font(sz, bold=(is_b or base_bold))
            col = col_o or base_col
            if txt == "":
                lh = int(sz * S * 0.7)
                rendered.append(("", f, col, 0, lh))
            else:
                bb = draw.textbbox((0, 0), txt, font=f)
                lh = int(sz * S * 1.35)
                rendered.append((txt, f, col, bb[2] - bb[0], lh))
            total_h += lh

        cy = y + pt if valign == "top" else (y + h - total_h - 6 if valign == "bottom" else y + (h - total_h) / 2)
        for txt, f, col, tw, lh in rendered:
            if txt:
                cx = x + 14 if align == "left" else (x + w - tw - 14 if align == "right" else x + (w - tw) / 2)
                draw.text((cx, cy), txt, font=f, fill=col)
            cy += lh

    for c in d.cells:
        if c["kind"] == "box":
            m = c["meta"]
            x, y, w, h = c["x"] * S, c["y"] * S, c["w"] * S, c["h"] * S
            sw = max(1, int(round(m.get("stroke_width", 1.5) * S)))
            fill = None if m["fill"] == "none" else m["fill"]
            stroke = None if m["stroke"] == "none" else m["stroke"]
            if m["shape"] == "ellipse":
                draw.ellipse([x, y, x + w, y + h], fill=fill, outline=stroke, width=sw)
            else:
                rad = min(10, m.get("arc_size", 8)) * S if m.get("rounded") else 0
                if m.get("dashed"):
                    draw.rounded_rectangle([x, y, x + w, y + h], radius=rad, fill=fill)
                    draw_dashed_line((x, y), (x + w, y), stroke, sw)
                    draw_dashed_line((x + w, y), (x + w, y + h), stroke, sw)
                    draw_dashed_line((x + w, y + h), (x, y + h), stroke, sw)
                    draw_dashed_line((x, y + h), (x, y), stroke, sw)
                else:
                    draw.rounded_rectangle([x, y, x + w, y + h], radius=rad, fill=fill, outline=stroke, width=sw)
            draw_lines(x, y, w, h, c["value"], m)

        elif c["kind"] == "image":
            x, y, w, h = int(c["x"] * S), int(c["y"] * S), int(c["w"] * S), int(c["h"] * S)
            im = c["pil"].copy()
            im.thumbnail((w, h), Image.LANCZOS)
            px = x + (w - im.width) // 2
            py = y + (h - im.height) // 2
            img.paste(im, (px, py), im)

        elif c["kind"] == "edge":
            m = c["meta"]
            pts = [(px * S, py * S) for px, py in c["pts"]]
            col = m["stroke"]
            sw = max(2, int(round(m.get("stroke_width", 2.0) * S)))
            for i in range(len(pts) - 1):
                if m.get("dashed"):
                    draw_dashed_line(pts[i], pts[i + 1], col, sw)
                else:
                    draw.line([pts[i], pts[i + 1]], fill=col, width=sw)
            if m["end_arrow"] != "none" and len(pts) >= 2:
                draw_arrowhead(pts[-2], pts[-1], col, size=14)
            if m["start_arrow"] != "none" and len(pts) >= 2:
                draw_arrowhead(pts[1], pts[0], col, size=14)

        elif c["kind"] == "text":
            m = c["meta"]
            x, y, w, h = c["x"] * S, c["y"] * S, c["w"] * S, c["h"] * S
            bg = m.get("fill")
            if bg and bg != "none":
                draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=bg)
            draw_lines(x, y, w, h, c["value"], m)

    if HITAM_PUTIH:
        from PIL import ImageChops
        bb = ImageChops.difference(img, Image.new("RGB", img.size, "#FFFFFF")).getbbox()
        if bb:
            pad = 16 * S
            img = img.crop((max(0, bb[0] - pad), max(0, bb[1] - pad),
                            min(img.width, bb[2] + pad), min(img.height, bb[3] + pad)))
    img.save(png_path, "PNG")
    print(f"Rendered {png_path.name} ({png_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    d1 = build_kendali_simple()
    d2 = build_arsitektur_simple()
    d3 = build_wiring_foto()

    save_drawio([d1], OUT_DIR / "1-diagram-blok-kendali.drawio")
    save_drawio([d2], OUT_DIR / "2-arsitektur-sistem-simple.drawio")
    save_drawio([d3], OUT_DIR / "3-wiring-diagram-foto.drawio")
    save_drawio([d1, d2, d3], OUT_DIR / "LFM-X1-semua-diagram.drawio")

    render_png(d1, "1-diagram-blok-kendali")
    render_png(d2, "2-arsitektur-sistem-simple")
    render_png(d3, "3-wiring-diagram-foto")
