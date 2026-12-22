# -*- coding: utf-8 -*-
"""Generator 5 diagram Draw.io + pratinjau PNG beresolusi tinggi (<=2048 px, 300+ DPI)
agar mudah dibaca pada kertas A4 (lebar cetak 15 cm).
Pin mengacu pada firmware/lib/LineFollower/src/Pins.h.
"""
import base64
import html
import io
import math
import pathlib
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops, ImageDraw, ImageFont

OUT_DIR = pathlib.Path(__file__).resolve().parent
KOMP_DIR = OUT_DIR / "komponen"
PREV_DIR = OUT_DIR / "pratinjau"
KOMP_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# Mode hitam putih untuk garis & kotak; foto komponen tetap berwarna.
HITAM_PUTIH = True
DAYA = {"#EA580C", "#DC2626", "#D97706"}  # jalur daya -> garis tebal


def bw_html(value: str) -> str:
    return re.sub(r"color:#[0-9A-Fa-f]{6}", "color:#000000", value) if HITAM_PUTIH else value


def load_b64(img_path: pathlib.Path, max_px=480) -> tuple[str, Image.Image]:
    im = Image.open(img_path).convert("RGBA")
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
    def __init__(self, diag_id: str, name: str, width: int, height: int, bw_mode: bool = None):
        self.diag_id = diag_id
        self.name = name
        self.width = width
        self.height = height
        self.bw_mode = HITAM_PUTIH if bw_mode is None else bw_mode
        self.cells = []
        self._next_id = 2

    def _id(self) -> str:
        cid = str(self._next_id)
        self._next_id += 1
        return cid

    def add_box(self, x, y, w, h, value="", fill="#FFFFFF", stroke="#000000",
                font_color="#000000", font_size=16, rounded=False, dashed=False,
                stroke_width=1.8, align="center", valign="middle", bold=False,
                arc_size=10, spacing_top=6, shape="rect"):
        if self.bw_mode:
            fill = "none" if fill == "none" else "#FFFFFF"
            stroke, font_color, value = "#000000", "#000000", bw_html(value)
            if shape == "rect":
                rounded = False
        cid = self._id()

        shape_prefix = {
            "rect": f"rounded={'1' if rounded else '0'}",
            "stadium": "rounded=1;arcSize=50",
            "ellipse": "ellipse;aspect=fixed",
            "hexagon": "shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size=22",
            "parallelogram": "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=18",
            "diamond": "rhombus",
            "predefined": "shape=process;backgroundOutline=1;size=0.12",
            "offpage": "shape=offPageConnector;size=0.35",
        }[shape]

        parts = [
            shape_prefix, "whiteSpace=wrap", "html=1",
            f"fillColor={fill}", f"strokeColor={stroke}", f"strokeWidth={stroke_width}",
            f"fontColor={font_color}", f"fontSize={font_size}", "fontFamily=Helvetica",
            f"align={align}", f"verticalAlign={valign}",
            f"spacingTop={spacing_top}", "spacingLeft=6", "spacingRight=6",
        ]
        if shape == "rect" and rounded:
            parts.append(f"arcSize={arc_size}")
        if dashed:
            parts += ["dashed=1", "dashPattern=8 5"]
        if bold:
            parts.append("fontStyle=1")

        self.cells.append({
            "kind": "box", "id": cid, "x": x, "y": y, "w": w, "h": h,
            "value": value, "style": ";".join(parts) + ";",
            "meta": dict(fill=fill, stroke=stroke, font_color=font_color, font_size=font_size,
                         rounded=rounded, dashed=dashed, stroke_width=stroke_width,
                         align=align, valign=valign, bold=bold, arc_size=arc_size,
                         spacing_top=spacing_top, shape=shape),
        })
        return cid

    def add_ellipse(self, x, y, w, h, value: str, fill="#FFFFFF", stroke="#000000",
                    font_color="#000000", font_size=26, stroke_width=2.0, bold=True):
        return self.add_box(x, y, w, h, value, fill=fill, stroke=stroke,
                            font_color=font_color, font_size=font_size,
                            stroke_width=stroke_width, bold=bold, shape="ellipse")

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
                       fill="#FFFFFF", stroke="#000000", img_h=None, stroke_width=1.8,
                       title_size=17.5, sub_size=14.5):
        self.add_box(x, y, w, h, "", fill=fill, stroke=stroke, stroke_width=stroke_width)
        ih = img_h if img_h is not None else int(h * 0.48)
        self.add_image(x + 10, y + 8, w - 20, ih, photo_key)
        lbl = f"<b>{title}</b>" + (
            f"<br><span style='font-size:{sub_size}px;color:#000000'>{subtitle}</span>" if subtitle else ""
        )
        self.add_text(x + 6, y + ih + 10, w - 12, h - ih - 14, lbl,
                      font_size=title_size, font_color="#000000", align="center", valign="middle", bg="none")

    def add_text(self, x, y, w, h, value: str, font_size=16, font_color="#000000",
                 bold=False, align="left", valign="middle", bg="none"):
        if self.bw_mode:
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

    def add_edge(self, pts, stroke="#1D4ED8", stroke_width=1.8, dashed=False,
                 line_style=None, end_arrow="block", start_arrow="none", label="", label_pos=None,
                 label_w=180, label_bg="#FFFFFF", label_color=None,
                 label_size=15.5, label_bold=True):
        if line_style is None:
            line_style = "dashed" if dashed else "solid"
        if self.bw_mode:
            stroke_width = 3.0 if stroke.upper() in DAYA else 1.8
            stroke = label_color = "#000000"
        cid = self._id()

        def _arrow_xml(kind, prefix):
            if kind == "none":
                return [f"{prefix}Arrow=none", f"{prefix}Fill=0"]
            if kind == "open":
                return [f"{prefix}Arrow=open", f"{prefix}Fill=0", f"{prefix}Size=7"]
            if kind == "block_hollow":
                return [f"{prefix}Arrow=block", f"{prefix}Fill=0", f"{prefix}Size=7"]
            return [f"{prefix}Arrow={kind}", f"{prefix}Fill=1", f"{prefix}Size=7"]

        parts = _arrow_xml(end_arrow, "end") + _arrow_xml(start_arrow, "start") + [
            f"strokeColor={stroke}", f"strokeWidth={stroke_width}", "rounded=0", "html=1",
        ]
        if line_style == "dashed":
            parts += ["dashed=1", "dashPattern=10 5"]
        elif line_style == "dashdot":
            parts += ["dashed=1", "dashPattern=10 4 2 4"]
        self.cells.append({
            "kind": "edge", "id": cid, "pts": pts, "style": ";".join(parts) + ";",
            "meta": dict(stroke=stroke, stroke_width=stroke_width,
                         dashed=(line_style != "solid"), line_style=line_style,
                         end_arrow=end_arrow, start_arrow=start_arrow),
        })
        if label and label_pos:
            lx, ly = label_pos
            n_lines = label.count("<br>") + 1
            lh = int(label_size * 1.45 * n_lines + 6)
            self.add_text(lx - label_w / 2, ly - lh / 2, label_w, lh, label,
                          font_size=label_size, font_color=label_color or stroke,
                          align="center", valign="middle", bg=label_bg, bold=label_bold)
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
# 1. DIAGRAM BLOK KENDALI (GAMBAR 1.1) — SINGLE-LOOP PD MURNI (TANPA ENCODER)
# ==============================================================================
def build_kendali_simple() -> DrawioDiagram:
    d = DrawioDiagram("kendali-simple", "Diagram Blok Kendali", 1060, 496, bw_mode=True)

    # Forward path (y center = 200)
    d.add_box(16, 148, 120, 104,
              "<b>Setpoint</b><br><span style='font-size:15px'>Garis tengah<br>(posisi = 0)</span>",
              font_size=18)
    d.add_ellipse(174, 174, 52, 52, "Σ", font_size=28)
    d.add_text(156, 158, 22, 22, "+", font_size=19, bold=True, align="center")
    d.add_text(170, 226, 22, 22, "−", font_size=22, bold=True, align="center")

    d.add_box(258, 140, 188, 120,
              "<b>Kontroler PD</b><br><span style='font-size:15px'>(ESP32)<br>u = Kp·e + Kd·Δe<br>1 kHz · PWM motor</span>",
              font_size=18)

    d.add_box(492, 144, 160, 112,
              "<b>Driver Motor</b><br><span style='font-size:15px'>TB6612FNG<br>2 kanal (20 kHz)<br>Kiri &amp; Kanan</span>",
              font_size=18)

    d.add_box(690, 144, 156, 112,
              "<b>2× Motor N20</b><br><span style='font-size:15px'>+ Roda Silikon<br>6 V · 500 RPM<br>Ban Ø36 mm</span>",
              font_size=18)

    d.add_box(896, 144, 148, 112,
              "<b>Robot di<br>Lintasan</b><br><span style='font-size:15px'>Arah &amp; posisi<br>ikut garis hitam</span>",
              font_size=18)

    # Top-right: Gangguan (masuk ke plant Robot di Lintasan)
    d.add_box(884, 18, 160, 76,
              "<b>Gangguan</b><br><span style='font-size:15px'>Tikungan, selip,<br>cahaya luar</span>",
              dashed=True, font_size=17.5)

    # Bottom row: Sensor Garis (umpan balik posisi ke Σ)
    d.add_box(454, 326, 344, 92,
              "<b>Sensor Garis (12× QRE1113GR + Mux)</b><br>"
              "<span style='font-size:15px'>ADC1 GPIO36 → Posisi garis (−1000..+1000)</span>",
              font_size=17.5)

    # Forward edges
    d.add_edge([(136, 200), (174, 200)], label="r", label_pos=(150, 184), label_w=24, label_bg="none", label_size=15.5)
    d.add_edge([(226, 200), (258, 200)], label="e", label_pos=(242, 182), label_w=24, label_bg="none", label_size=15.5)
    d.add_edge([(446, 200), (492, 200)], label="PWM", label_pos=(469, 182), label_w=54, label_bg="none", label_size=15)
    d.add_edge([(652, 200), (690, 200)], label="A/B", label_pos=(671, 182), label_w=42, label_bg="none", label_size=15)
    d.add_edge([(846, 200), (896, 200)], dashed=True, label="gerak", label_pos=(871, 182), label_w=54, label_bg="none", label_size=14.5)
    d.add_edge([(970, 94), (970, 144)], dashed=True)

    # Feedback loop: Robot -> Sensor Garis -> Σ (-)
    d.add_edge([(970, 256), (970, 372), (798, 372)], dashed=True,
               label="pantulan IR garis", label_pos=(884, 350), label_w=155, label_bg="none", label_size=15)
    d.add_edge([(454, 372), (200, 372), (200, 226)],
               label="y = posisi garis terukur", label_pos=(328, 350), label_w=215, label_bg="none", label_size=15.5)

    # Legend
    d.add_box(16, 440, 1028, 42,
              "<span style='font-size:15px'>"
              "Garis utuh: sinyal listrik &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Garis putus-putus: gerak &amp; pantulan fisik &nbsp;&nbsp;|&nbsp;&nbsp; "
              "e = r − y (error posisi)</span>",
              font_size=15)
    return d


# ==============================================================================
# 2. ARSITEKTUR SISTEM (GAMBAR 1.2) — BEDA WARNA, GARIS, & BENTUK/ARAH PANAH
#    Merah tebal utuh (block)      = Aliran Daya (7,4 V & +5 V)
#    Biru putus-putus (open V)     = Sinyal Kendali (output ESP32)
#    Hijau titik-putus (hollow)    = Sinyal Data / Umpan Balik (↔ dua arah)
# ==============================================================================
def build_arsitektur_simple() -> DrawioDiagram:
    d = DrawioDiagram("arsitektur-simple", "Arsitektur Sistem (Simple)", 1072, 856, bw_mode=False)

    COL_PWR = "#C62828"   # Merah tua tegas — Aliran Daya
    COL_CTL = "#1565C0"   # Biru tua tegas  — Sinyal Kendali (output ESP32)
    COL_FB  = "#2E7D32"   # Hijau tua tegas — Data / Umpan Balik & Komunikasi

    # Top: Laptop / HP
    d.add_box(252, 18, 520, 86,
              "<b>Laptop / HP Pengguna</b><br>"
              "<span style='font-size:15px'>Halaman Web (192.168.4.1) · Simulator Blockly · Mind+ V2</span>",
              stroke="#1E293B", font_size=18.5, stroke_width=2.0)

    # Middle row: 4 photo cards
    d.add_photo_card(16, 206, 228, 210, "pcb_sensor",
                     "PCB Sensor Garis",
                     "12× QRE1113GR + Mux<br>Baca garis &amp; simpang",
                     stroke="#1E293B", img_h=102, title_size=17.5, sub_size=14.5)

    d.add_photo_card(376, 206, 230, 210, "esp32",
                     "ESP32 DevKit",
                     "Kendali PD 1 kHz · Rute<br>Wi-Fi · Data Logger",
                     stroke="#1E293B", img_h=102, stroke_width=2.3, title_size=17.5, sub_size=14.5)

    d.add_photo_card(684, 206, 156, 210, "tb6612",
                     "TB6612FNG",
                     "Driver 2 motor<br>PWM 20 kHz",
                     stroke="#1E293B", img_h=102, title_size=17.5, sub_size=14.5)

    d.add_photo_card(896, 206, 160, 210, "motor",
                     "2× Motor N20",
                     "500 RPM + Enc<br>Ban Ø36 mm",
                     stroke="#1E293B", img_h=102, title_size=17.5, sub_size=14.5)

    # Bottom-left: Indikator
    d.add_box(16, 546, 228, 140,
              "<b>Tampilan &amp; Indikator</b><br>"
              "<span style='font-size:15px'>• OLED 0,96\" (I2C)<br>• Buzzer Aktif<br>&nbsp;&nbsp;(alarm &amp; beep)</span>",
              stroke="#1E293B", font_size=17.5)

    # Bottom-right: Sistem Catu Daya container
    d.add_box(282, 506, 774, 240, "<b>Sistem Catu Daya</b>",
              stroke="#991B1B", align="left", valign="top", spacing_top=8, font_size=17.5, stroke_width=1.8)

    d.add_photo_card(300, 548, 210, 182, "mp1584",
                     "Buck MP1584",
                     "Penurun ke +5 V",
                     stroke="#991B1B", img_h=96, title_size=17, sub_size=14.5)

    d.add_photo_card(560, 548, 218, 182, "baterai",
                     "Baterai 2S 18650",
                     "7,4 V + BMS 2S 8A<br>&amp; Charger USB-C",
                     stroke="#991B1B", img_h=86, title_size=17, sub_size=14)

    d.add_box(804, 554, 236, 170,
              "<b>Distribusi Tegangan</b><br><span style='font-size:14px'>"
              "• 7,4 V → Driver Motor<br>"
              "• +5 V → ESP32 &amp; Sensor<br>"
              "• +3,3 V → Mux, Encoder,<br>&nbsp;&nbsp;dan OLED</span>",
              stroke="#64748B", dashed=True, align="left", font_size=16.5, stroke_width=1.4)

    # ================= 1. ALIRAN DAYA (MERAH TEBAL UTUH, PANAH PENUH) =================
    # Baterai -> Buck MP1584 (7,4 V)
    d.add_edge([(560, 639), (510, 639)], stroke=COL_PWR, stroke_width=3.6,
               line_style="solid", end_arrow="block",
               label="7,4 V", label_pos=(535, 617), label_w=46, label_bg="none", label_color=COL_PWR, label_size=13.5)
    # Buck MP1584 -> ESP32 (+5 V)
    d.add_edge([(488, 548), (488, 416)], stroke=COL_PWR, stroke_width=3.6,
               line_style="solid", end_arrow="block",
               label="+5 V ke ESP32", label_pos=(556, 466), label_w=124, label_bg="none", label_color=COL_PWR, label_size=14.5)
    # Baterai -> TB6612FNG (VBAT 7,4 V)
    d.add_edge([(732, 548), (732, 416)], stroke=COL_PWR, stroke_width=3.6,
               line_style="solid", end_arrow="block",
               label="VBAT 7,4 V<br>ke driver motor", label_pos=(808, 464), label_w=136, label_bg="none", label_color=COL_PWR, label_size=14.5)
    # ESP32 -> PCB Sensor (+5 V & 3,3 V) — parallel lower track
    d.add_edge([(376, 384), (244, 384)], stroke=COL_PWR, stroke_width=3.6,
               line_style="solid", end_arrow="block",
               label="+5 V &amp; 3,3 V", label_pos=(310, 404), label_w=118, label_bg="none", label_color=COL_PWR, label_size=13.5)
    # TB6612FNG -> 2x Motor N20 (daya motor PWM 7,4 V)
    d.add_edge([(840, 312), (896, 312)], stroke=COL_PWR, stroke_width=3.6,
               line_style="solid", end_arrow="block",
               label="Daya<br>motor", label_pos=(868, 282), label_w=56, label_bg="none", label_color=COL_PWR, label_size=13.5)

    # ================= 2. SINYAL KENDALI (BIRU PUTUS-PUTUS, PANAH TERBUKA V) =================
    # ESP32 -> TB6612FNG (PWM & Arah)
    d.add_edge([(606, 312), (684, 312)], stroke=COL_CTL, stroke_width=2.3,
               line_style="dashed", end_arrow="open",
               label="PWM &amp;<br>Arah", label_pos=(645, 282), label_w=72, label_bg="none", label_color=COL_CTL, label_size=14.5)
    # ESP32 -> PCB Sensor (Pilih kanal S0-S3) — middle track
    d.add_edge([(376, 318), (244, 318)], stroke=COL_CTL, stroke_width=2.3,
               line_style="dashed", end_arrow="open",
               label="Pilih kanal S0–S3", label_pos=(310, 338), label_w=126, label_bg="none", label_color=COL_CTL, label_size=13.5)
    # ESP32 -> Indikator (I2C OLED & Buzzer)
    d.add_edge([(410, 416), (410, 464), (130, 464), (130, 546)], stroke=COL_CTL, stroke_width=2.3,
               line_style="dashed", end_arrow="open",
               label="I2C OLED &amp; Buzzer", label_pos=(264, 446), label_w=172, label_bg="none", label_color=COL_CTL, label_size=14.5)

    # ================= 3. DATA / UMPAN BALIK & KOMUNIKASI (HIJAU TITIK-PUTUS, PANAH BERONGGA) =================
    # PCB Sensor -> ESP32 (Data 12 sensor ADC1) — top track
    d.add_edge([(244, 250), (376, 250)], stroke=COL_FB, stroke_width=2.3,
               line_style="dashdot", end_arrow="block_hollow",
               label="Data 12 sensor<br>(ADC1)", label_pos=(310, 224), label_w=124, label_bg="none", label_color=COL_FB, label_size=13.5)
    # Motor Encoder -> ESP32 (Umpan balik encoder A/B)
    d.add_edge([(976, 206), (976, 156), (566, 156), (566, 206)], stroke=COL_FB, stroke_width=2.3,
               line_style="dashdot", end_arrow="block_hollow",
               label="Umpan balik encoder A/B (ke ESP32)", label_pos=(788, 136), label_w=295, label_bg="none", label_color=COL_FB, label_size=14.5)
    # Laptop / HP <-> ESP32 (Komunikasi 2 arah Wi-Fi / USB-C)
    d.add_edge([(450, 104), (450, 206)], stroke=COL_FB, stroke_width=2.3,
               line_style="dashdot", start_arrow="block_hollow", end_arrow="block_hollow",
               label="Wi-Fi Hotspot / USB-C<br>(dua arah)", label_pos=(330, 154), label_w=204, label_bg="none", label_color=COL_FB, label_size=14.5)

    # ================= LEGENDA VISUAL LENGKAP =================
    d.add_box(16, 766, 1040, 74, "", stroke="#1E293B", stroke_width=1.6)
    # Item 1: Aliran Daya
    d.add_edge([(36, 803), (104, 803)], stroke=COL_PWR, stroke_width=3.6, line_style="solid", end_arrow="block")
    d.add_text(114, 774, 240, 58,
               "<b>Aliran Daya</b><br><span style='font-size:13.5px'>Garis tebal utuh · 7,4 V &amp; +5 V</span>",
               font_size=15, font_color=COL_PWR, align="left")
    # Item 2: Sinyal Kendali
    d.add_edge([(374, 803), (442, 803)], stroke=COL_CTL, stroke_width=2.3, line_style="dashed", end_arrow="open")
    d.add_text(452, 774, 246, 58,
               "<b>Sinyal Kendali</b><br><span style='font-size:13.5px'>Garis putus-putus · output ESP32</span>",
               font_size=15, font_color=COL_CTL, align="left")
    # Item 3: Data / Umpan Balik
    d.add_edge([(714, 803), (782, 803)], stroke=COL_FB, stroke_width=2.3, line_style="dashdot",
               start_arrow="block_hollow", end_arrow="block_hollow")
    d.add_text(792, 774, 256, 58,
               "<b>Data &amp; Umpan Balik</b><br><span style='font-size:13.5px'>Titik-putus · sensor &amp; dua arah</span>",
               font_size=15, font_color=COL_FB, align="left")
    return d


# ==============================================================================
# 3. WIRING DIAGRAM DENGAN FOTO KOMPONEN (GAMBAR L.6) — PORTRAIT-BALANCED!
#    Mengisi 15 x 16,9 cm di halaman A4 -> huruf 2x lebih besar (>6.5-7.5 pt)
# ==============================================================================
def build_wiring_foto() -> DrawioDiagram:
    d = DrawioDiagram("wiring-foto", "Wiring Diagram (Foto Komponen)", 1044, 1172)

    # TIER 1 (TOP): PCB Sensor & Driver TB6612
    d.add_photo_card(18, 18, 424, 214, "pcb_sensor",
                     "PCB Sensor Garis (J1 JST 8 Pin)",
                     "12× QRE1113GR + Mux CD74HC4067<br>1:+5V · 2:3V3 · 3:GND · 4-7:S3-S0 · 8:SIG",
                     img_h=102, title_size=17.5, sub_size=14.5)

    d.add_photo_card(580, 18, 426, 214, "tb6612",
                     "Driver Motor TB6612FNG",
                     "VM ← VBAT (7,4 V) · VCC ← 3,3 V<br>STBY: GPIO16 · AO1/2 (Kiri) · BO1/2 (Kanan)",
                     img_h=102, title_size=17.5, sub_size=14.5)

    # TIER 2 (MIDDLE): Pembagi Baterai, ESP32 DevKit, 2x Motor N20
    d.add_box(18, 504, 214, 126,
              "<b>Pembagi Baterai</b><br><span style='font-size:14.5px'>"
              "100 kΩ / 10 kΩ<br>+ 100 nF<br>VBAT → GPIO39</span>",
              font_size=17.5)

    d.add_photo_card(352, 434, 336, 250, "esp32",
                     "ESP32 DevKit (30 Pin)",
                     "ADC1: GPIO36 (Sensor), GPIO39 (Baterai)<br>VIN (+5 V) · 3V3 Out · GND",
                     img_h=136, stroke_width=2.3, title_size=18, sub_size=14.5)

    d.add_photo_card(766, 444, 240, 240, "motor",
                     "2× Motor N20 + Encoder",
                     "Motor: M+/M− ← AO1/2, BO1/2<br>Enc: 3,3 V · GND · Kanal A &amp; B",
                     img_h=120, title_size=17, sub_size=13.5)

    # TIER 3 (BOTTOM): Baterai, Buck MP1584, OLED, Buzzer
    d.add_photo_card(18, 824, 232, 230, "baterai",
                     "Baterai 2S 18650 (7,4 V)",
                     "+ BMS 2S 8A · USB-C<br>+ Saklar Utama ON/OFF",
                     img_h=112, title_size=17, sub_size=14.5)

    d.add_photo_card(314, 824, 224, 230, "mp1584",
                     "Buck MP1584 (5 V)",
                     "IN+ ← VBAT · OUT+ → +5 V<br>(lewat dioda 1N5819)",
                     img_h=112, title_size=17, sub_size=14)

    d.add_box(570, 884, 206, 126,
              "<b>OLED 0,96\" I2C</b><br><span style='font-size:14.5px'>"
              "SDA: GPIO21<br>SCL: GPIO22<br>VCC: 3,3 V · GND</span>",
              font_size=17)

    d.add_box(800, 884, 206, 126,
              "<b>Buzzer Aktif</b><br><span style='font-size:14.5px'>"
              "Basis S8050: GPIO12<br>+ Pull-down 10 kΩ<br>VCC: 5 V · GND</span>",
              font_size=17)

    # ================= PLANAR WIRES (ZERO CROSSINGS, ZERO TEXT OVERLAP!) =================
    # 1. PCB Sensor <-> ESP32 (nested cleanly in Corridor 1 Left: 80 < 165 < 250 < 374 < 424 < 474)
    d.add_edge([(250, 232), (250, 278), (474, 278), (474, 434)],
               label="MUX_SIG → GPIO36 (ADC1)", label_pos=(364, 260), label_w=218, label_bg="none", label_size=14.5)
    d.add_edge([(424, 434), (424, 332), (165, 332), (165, 232)],
               label="S0:26 · S1:25 · S2:33 · S3:32", label_pos=(294, 314), label_w=245, label_bg="none", label_size=14.5)
    d.add_edge([(374, 434), (374, 386), (80, 386), (80, 232)], stroke="#DC2626",
               label="+5 V &amp; 3,3 V → Sensor", label_pos=(227, 368), label_w=195, label_bg="none", label_size=14.5)

    # 2. ESP32 -> TB6612FNG (nested cleanly in Corridor 1 Right: 524 < 576 < 628 < 775 < 825 < 875)
    d.add_edge([(524, 434), (524, 278), (775, 278), (775, 232)],
               label="Kiri: PWMA 15 · AIN1 4 · AIN2 2", label_pos=(650, 260), label_w=246, label_bg="none", label_size=14.5)
    d.add_edge([(576, 434), (576, 332), (825, 332), (825, 232)],
               label="Kanan: PWMB 18 · BIN1 17 · BIN2 5", label_pos=(700, 314), label_w=246, label_bg="none", label_size=14)
    d.add_edge([(628, 434), (628, 386), (875, 386), (875, 232)],
               label="STBY → GPIO16", label_pos=(750, 368), label_w=145, label_bg="none", label_size=14.5)

    # 3. TB6612 -> Motor (far-right of Corridor 1: x=944 > 875!)
    d.add_edge([(944, 232), (944, 444)], stroke="#EA580C",
               label="AO1/2 (Kiri)<br>BO1/2 (Kanan)", label_pos=(944, 360), label_w=124, label_bg="#FFFFFF", label_size=14)

    # 4. Pembagi Baterai -> ESP32 GPIO39
    d.add_edge([(232, 567), (352, 567)],
               label="VBAT_SENSE<br>→ GPIO39", label_pos=(292, 536), label_w=112, label_bg="none", label_size=14)

    # 5. Baterai -> Pembagi, Buck, & TB6612 VM (outer bottom-right rail)
    d.add_edge([(125, 824), (125, 630)], stroke="#EA580C",
               label="VBAT", label_pos=(88, 728), label_w=60, label_bg="none", label_size=15)
    d.add_edge([(250, 939), (314, 939)], stroke="#EA580C",
               label="VBAT", label_pos=(282, 916), label_w=58, label_bg="none", label_size=15)
    d.add_edge([(134, 1054), (134, 1088), (1026, 1088), (1026, 125), (1006, 125)], stroke="#EA580C",
               label="VBAT (6,4–8,4 V) → VM Driver Motor TB6612FNG", label_pos=(580, 1088), label_w=410, label_bg="#FFFFFF", label_size=15)

    # 6. Buck MP1584 (+5 V) -> ESP32 VIN
    d.add_edge([(426, 824), (426, 684)], stroke="#DC2626",
               label="+5 V →<br>ESP32 VIN", label_pos=(366, 756), label_w=108, label_bg="none", label_size=14.5)

    # 7. Encoders -> ESP32 (Corridor 2 Upper, y=730)
    d.add_edge([(886, 684), (886, 730), (656, 730), (656, 684)],
               label="ENC Kiri: GPIO13, 14 · ENC Kanan: GPIO23, 19", label_pos=(800, 752), label_w=365, label_bg="none", label_size=14.5)

    # 8. ESP32 -> Buzzer (Corridor 2 Mid, y=804) & OLED (Corridor 2 Low, y=844)
    d.add_edge([(604, 684), (604, 804), (903, 804), (903, 884)],
               label="GPIO12", label_pos=(848, 822), label_w=76, label_bg="none", label_size=14.5)
    d.add_edge([(544, 684), (544, 844), (673, 844), (673, 884)],
               label="SDA 21 · SCL 22", label_pos=(612, 862), label_w=148, label_bg="none", label_size=14.5)

    # Legend bar
    d.add_box(18, 1116, 1008, 40,
              "<span style='font-size:15px'>"
              "Garis tebal: jalur daya (VBAT &amp; +5 V) &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Garis tipis: jalur sinyal &nbsp;&nbsp;|&nbsp;&nbsp; "
              "Semua GND terhubung bersama di PCB</span>",
              font_size=15)
    return d


# ==============================================================================
# 4. FLOWCHART LTM — DIAGRAM 1 (GAMBAR 1.3a) — TAJAM 350+ DPI (ASPEK ASLI 0.85)
# ==============================================================================
def build_flowchart_1a() -> DrawioDiagram:
    d = DrawioDiagram("flowchart-1a", "Flowchart LTM (Diagram 1)", 600, 686)

    # Main vertical spine centered at x=210
    d.add_box(150, 14, 120, 44, "START", shape="stadium", font_size=16, bold=True)
    d.add_box(126, 84, 168, 62, "Inisialisasi<br>Sistem", shape="hexagon", font_size=15.5)

    # Off-page connector '2' on left
    d.add_box(36, 114, 52, 54, "2", shape="offpage", font_size=16, bold=True)

    d.add_box(122, 184, 176, 60, "Display OLED", shape="parallelogram", font_size=15.5)
    d.add_box(122, 276, 176, 58, "Push Button", shape="parallelogram", font_size=15.5)
    d.add_box(100, 362, 220, 112, "Tombol Navigasi", shape="diamond", font_size=15.5)
    d.add_box(126, 514, 168, 64, "Aktifkan Sensor Garis", shape="rect", font_size=15.5)
    d.add_box(126, 610, 168, 60, "Loop Control", shape="predefined", font_size=15.5)

    # Off-page connector '1' at bottom right of Loop Control
    d.add_box(340, 614, 52, 54, "1", shape="offpage", font_size=16, bold=True)

    # Right branch: Kalibrasi Sensor & Kalibrasi Berhasil? (more breathing room!)
    d.add_box(396, 386, 158, 64, "Kalibrasi Sensor", shape="rect", font_size=15.5)
    d.add_box(398, 250, 154, 96, "Kalibrasi<br>Berhasil?", shape="diamond", font_size=15)

    # Edges
    d.add_edge([(210, 58), (210, 84)])
    d.add_edge([(210, 146), (210, 184)])
    d.add_edge([(62, 168), (62, 198), (134, 198)])  # connector 2 -> Display OLED
    d.add_edge([(210, 244), (210, 276)])
    d.add_edge([(210, 334), (210, 362)])

    # Tidak ditekan: left of diamond -> up -> Display OLED
    d.add_edge([(100, 418), (62, 418), (62, 222), (128, 222)],
               label="Tidak<br>ditekan", label_pos=(36, 312), label_w=64, label_bg="none", label_size=14, label_bold=False)

    # Tombol Kalibrasi -> Kalibrasi Sensor
    d.add_edge([(320, 418), (396, 418)],
               label="Tombol<br>Kalibrasi", label_pos=(358, 388), label_w=76, label_bg="none", label_size=13.5, label_bold=False)

    # Kalibrasi Sensor -> Kalibrasi Berhasil?
    d.add_edge([(475, 386), (475, 346)])

    # Berhasil -> Simpan hasil kalibrasi -> Display OLED
    d.add_edge([(475, 250), (475, 214), (288, 214)],
               label="Simpan hasil kalibrasi", label_pos=(404, 194), label_w=172, label_bg="none", label_size=14, label_bold=False)
    d.add_text(394, 240, 74, 22, "Berhasil", font_size=14, align="right")

    # Gagal, ulangi -> loop back to Kalibrasi Sensor
    d.add_edge([(552, 298), (582, 298), (582, 418), (554, 418)])
    d.add_text(520, 336, 60, 42, "Gagal,<br>ulangi", font_size=13.5, align="center")

    # Tombol start -> Aktifkan Sensor Garis -> Loop Control -> 1
    d.add_edge([(210, 474), (210, 514)],
               label="Tombol<br>start", label_pos=(252, 492), label_w=66, label_bg="none", label_size=14, label_bold=False)
    d.add_edge([(210, 578), (210, 610)])
    d.add_edge([(294, 640), (340, 640)])
    return d


# ==============================================================================
# 5. FLOWCHART LTM — DIAGRAM 2 (GAMBAR 1.3b) — TAJAM 350+ DPI (ASPEK ASLI 1.13)
# ==============================================================================
def build_flowchart_1b() -> DrawioDiagram:
    d = DrawioDiagram("flowchart-1b", "Flowchart LTM (Diagram 2)", 740, 654)

    # Top-left connector '1'
    d.add_box(102, 16, 52, 54, "1", shape="offpage", font_size=16, bold=True)

    # Top row (y center = 140)
    d.add_box(50, 106, 156, 68, "Baca Sensor<br>Garis", shape="parallelogram", font_size=16)
    d.add_box(246, 106, 162, 68, "Hitung Posisi<br>&amp; Error", shape="rect", font_size=16)
    d.add_box(444, 92, 132, 96, "Kondisi<br>Garis?", shape="diamond", font_size=15.5)

    # 3 condition connectors (H, S, T)
    d.add_ellipse(362, 274, 42, 42, "H", font_size=16, bold=False)
    d.add_text(294, 274, 64, 42, "Garis<br>hilang", font_size=14.5, align="right")

    d.add_ellipse(489, 274, 42, 42, "S", font_size=16, bold=False)
    d.add_text(448, 320, 124, 24, "Persimpangan", font_size=14.5, align="center")

    d.add_ellipse(610, 274, 42, 42, "T", font_size=16, bold=False)
    d.add_text(656, 274, 70, 42, "Titik<br>Tujuan", font_size=14.5, align="left")

    # Lower loop row (y center = 446)
    d.add_box(578, 412, 144, 68, "Hitung PID", shape="rect", font_size=16)
    d.add_box(416, 412, 134, 68, "Baca<br>Encoder", shape="parallelogram", font_size=15.5)
    d.add_box(248, 412, 136, 68, "Hitung PWM", shape="rect", font_size=16)
    d.add_box(66, 412, 150, 68, "Kirim ke<br>Driver", shape="parallelogram", font_size=16)

    # Bottom row (y center = 562)
    d.add_box(66, 528, 150, 68, "Baca Baterai", shape="parallelogram", font_size=16)
    d.add_box(252, 514, 150, 96, "Stop atau<br>Baterai Low?", shape="diamond", font_size=14.5)
    d.add_box(454, 528, 156, 68, "Matikan<br>Motor", shape="parallelogram", font_size=16)
    d.add_box(646, 535, 52, 54, "2", shape="offpage", font_size=16, bold=True)

    # Edges
    d.add_edge([(128, 70), (128, 106)])
    d.add_edge([(198, 140), (246, 140)])
    d.add_edge([(408, 140), (444, 140)])

    # Kondisi Garis? -> H, S, T
    d.add_edge([(510, 188), (510, 274)])  # S
    d.add_edge([(510, 224), (383, 224), (383, 274)])  # H
    d.add_edge([(510, 224), (631, 224), (631, 274)])  # T

    # Normal -> Hitung PID
    d.add_edge([(576, 140), (650, 140), (650, 412)],
               label="Normal", label_pos=(618, 120), label_w=72, label_bg="none", label_size=15, label_bold=False)

    # Hitung PID -> Baca Encoder -> Hitung PWM -> Kirim ke Driver
    d.add_edge([(578, 446), (542, 446)])
    d.add_edge([(424, 446), (384, 446)])
    d.add_edge([(248, 446), (208, 446)])

    # Kirim ke Driver -> Baca Baterai -> Stop atau Baterai Low?
    d.add_edge([(141, 480), (141, 528)])
    d.add_edge([(208, 562), (252, 562)])

    # Ya -> Matikan Motor -> 2
    d.add_edge([(402, 562), (462, 562)],
               label="Ya", label_pos=(430, 542), label_w=36, label_bg="none", label_size=15, label_bold=False)
    d.add_edge([(602, 562), (646, 562)])

    # tidak, ulangi -> outer left loop back to Baca Sensor Garis
    d.add_edge([(327, 610), (327, 636), (20, 636), (20, 140), (58, 140)],
               label="tidak, ulangi", label_pos=(176, 620), label_w=110, label_bg="none", label_size=14.5, label_bold=False)
    return d


# ==============================================================================
# 6. FLOWCHART LTM GABUNGAN (GAMBAR 1.3) — TANPA KONEKTOR [1] & [2] (REVISI DOSEN)
# ==============================================================================
def build_flowchart_gabungan() -> DrawioDiagram:
    # Unified vertical flowchart: Top = Inisialisasi & Menu, Bottom = Control Loop
    # Direct connection: Loop Control -> Baca Sensor Garis (no connector 1)
    # Direct outer-left return: Matikan Motor -> Display OLED (no connector 2)
    d = DrawioDiagram("flowchart-gabungan", "Flowchart LTM (Gabungan)", 760, 1270, bw_mode=True)

    # --- TOP HALF: INISIALISASI & MENU (center spine x=230) ---
    d.add_box(170, 14, 120, 44, "START", shape="stadium", font_size=16, bold=True)
    d.add_box(146, 82, 168, 60, "Inisialisasi<br>Sistem", shape="hexagon", font_size=15.5)
    d.add_box(142, 174, 176, 58, "Display OLED", shape="parallelogram", font_size=15.5)
    d.add_box(142, 260, 176, 56, "Push Button", shape="parallelogram", font_size=15.5)
    d.add_box(120, 344, 220, 108, "Tombol Navigasi", shape="diamond", font_size=15.5)
    d.add_box(146, 488, 168, 60, "Aktifkan Sensor Garis", shape="rect", font_size=15.5)
    d.add_box(146, 576, 168, 56, "Loop Control", shape="predefined", font_size=15.5)

    # Right calibration branch
    d.add_box(426, 366, 162, 64, "Kalibrasi Sensor", shape="rect", font_size=15.5)
    d.add_box(430, 236, 154, 94, "Kalibrasi<br>Berhasil?", shape="diamond", font_size=15)

    # Top edges
    d.add_edge([(230, 58), (230, 82)])
    d.add_edge([(230, 142), (230, 174)])
    d.add_edge([(230, 232), (230, 260)])
    d.add_edge([(230, 316), (230, 344)])

    # Tidak ditekan -> Display OLED (inner-left at x=84)
    d.add_edge([(120, 398), (84, 398), (84, 214), (146, 214)],
               label="Tidak<br>ditekan", label_pos=(52, 306), label_w=64, label_bg="none", label_size=13.5, label_bold=False)

    # Tombol Kalibrasi -> Kalibrasi Sensor -> Kalibrasi Berhasil?
    d.add_edge([(340, 398), (426, 398)],
               label="Tombol<br>Kalibrasi", label_pos=(383, 368), label_w=78, label_bg="none", label_size=13.5, label_bold=False)
    d.add_edge([(507, 366), (507, 330)])
    d.add_edge([(507, 236), (507, 203), (308, 203)],
               label="Simpan hasil kalibrasi", label_pos=(426, 184), label_w=172, label_bg="none", label_size=14, label_bold=False)
    d.add_text(426, 224, 74, 22, "Berhasil", font_size=14, align="right")
    d.add_edge([(584, 283), (620, 283), (620, 398), (588, 398)])
    d.add_text(552, 320, 62, 42, "Gagal,<br>ulangi", font_size=13.5, align="center")

    # Tombol start -> Aktifkan Sensor Garis -> Loop Control -> DIRECTLY to Baca Sensor Garis!
    d.add_edge([(230, 452), (230, 488)],
               label="Tombol<br>start", label_pos=(272, 469), label_w=66, label_bg="none", label_size=14, label_bold=False)
    d.add_edge([(230, 548), (230, 576)])
    d.add_edge([(230, 632), (230, 672)])

    # --- BOTTOM HALF: CONTROL LOOP (shifted cleanly down by dy=570, x shifted +80 for clean outer return rail!) ---
    # Row 1 of loop (y center = 706)
    d.add_box(152, 672, 156, 68, "Baca Sensor<br>Garis", shape="parallelogram", font_size=16)
    d.add_box(344, 672, 162, 68, "Hitung Posisi<br>&amp; Error", shape="rect", font_size=16)
    d.add_box(540, 658, 132, 96, "Kondisi<br>Garis?", shape="diamond", font_size=15.5)

    # 3 condition nodes (H, S, T) — shifted cleanly left of Normal vertical rail (x=726) for ZERO crossings!
    d.add_ellipse(422, 830, 42, 42, "H", font_size=16, bold=False)
    d.add_text(354, 830, 64, 42, "Garis<br>hilang", font_size=14, align="right")

    d.add_ellipse(522, 830, 42, 42, "S", font_size=16, bold=False)
    d.add_text(481, 876, 124, 24, "Persimpangan", font_size=14, align="center")

    d.add_ellipse(622, 830, 42, 42, "T", font_size=16, bold=False)
    d.add_text(600, 876, 86, 40, "Titik<br>Tujuan", font_size=13.5, align="center")

    # Lower loop row (y center = 984)
    d.add_box(602, 950, 146, 68, "Hitung PD", shape="rect", font_size=16)
    d.add_box(446, 950, 130, 68, "Baca<br>Encoder", shape="parallelogram", font_size=15.5)
    d.add_box(286, 950, 134, 68, "Hitung PWM", shape="rect", font_size=16)
    d.add_box(112, 950, 148, 68, "Kirim ke<br>Driver", shape="parallelogram", font_size=16)

    # Bottom row (y center = 1102)
    d.add_box(112, 1068, 148, 68, "Baca Baterai", shape="parallelogram", font_size=16)
    d.add_box(306, 1054, 152, 96, "Stop atau<br>Baterai Low?", shape="diamond", font_size=14.5)
    d.add_box(516, 1068, 156, 68, "Matikan<br>Motor", shape="parallelogram", font_size=16)

    # Loop edges
    d.add_edge([(298, 706), (344, 706)])
    d.add_edge([(506, 706), (540, 706)])
    d.add_edge([(606, 754), (606, 788), (543, 788), (543, 830)])  # S
    d.add_edge([(606, 788), (443, 788), (443, 830)])  # H
    d.add_edge([(606, 788), (643, 788), (643, 830)])  # T

    # Normal -> Hitung PD (routes cleanly at x=716 completely OUTSIDE H/S/T — ZERO CROSSINGS!)
    d.add_edge([(672, 706), (716, 706), (716, 950)],
               label="Normal", label_pos=(716, 686), label_w=68, label_bg="none", label_size=14.5, label_bold=False)

    # Hitung PD -> Baca Encoder -> Hitung PWM -> Kirim ke Driver
    d.add_edge([(602, 984), (566, 984)])
    d.add_edge([(456, 984), (420, 984)])
    d.add_edge([(286, 984), (250, 984)])

    # Kirim ke Driver -> Baca Baterai -> Stop atau Baterai Low?
    d.add_edge([(186, 1018), (186, 1068)])
    d.add_edge([(250, 1102), (306, 1102)])

    # Ya -> Matikan Motor
    d.add_edge([(458, 1102), (524, 1102)],
               label="Ya", label_pos=(486, 1082), label_w=36, label_bg="none", label_size=15, label_bold=False)

    # tidak, ulangi -> inner-left return at x=64 back to Baca Sensor Garis!
    d.add_edge([(382, 1150), (382, 1184), (64, 1184), (64, 706), (160, 706)],
               label="tidak, ulangi", label_pos=(224, 1166), label_w=112, label_bg="none", label_size=14.5, label_bold=False)

    # Matikan Motor -> outer-most left rail at x=20 ALL THE WAY UP directly to Display OLED (NO connector 2!)
    d.add_edge([(594, 1136), (594, 1236), (20, 1236), (20, 194), (154, 194)],
               label="kembali ke menu utama", label_pos=(320, 1218), label_w=200, label_bg="none", label_size=14, label_bold=False)
    return d


def build_pcb_interface_composite():
    """Gabungkan render tampak atas & tampak bawah PCB Board Interface rev B dalam 1 gambar 300 DPI."""
    bi_dir = OUT_DIR.parent.parent / "hardware" / "board-interface"
    top_im = Image.open(bi_dir / "render-atas.png").convert("RGBA")
    bot_im = Image.open(bi_dir / "render-bawah.png").convert("RGBA")

    # Normalize both to identical height ~760 px
    th = 760
    def fit_h(im):
        w = int(round(im.width * th / im.height))
        return im.resize((w, th), Image.LANCZOS)

    top_im, bot_im = fit_h(top_im), fit_h(bot_im)
    gap, pad, cap_h = 80, 48, 56
    W = pad * 2 + top_im.width + gap + bot_im.width
    H = pad * 2 + th + cap_h
    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    canvas.paste(top_im, (pad, pad), top_im)
    canvas.paste(bot_im, (pad + top_im.width + gap, pad), bot_im)

    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34)
    except Exception:
        font = ImageFont.load_default()

    for label, cx in [("(a) Tampak Atas (OLED & 5 Tombol)", pad + top_im.width // 2),
                      ("(b) Tampak Bawah (Konektor J1)", pad + top_im.width + gap + bot_im.width // 2)]:
        bb = draw.textbbox((0, 0), label, font=font)
        tw = bb[2] - bb[0]
        draw.text((cx - tw // 2, pad + th + 12), label, font=font, fill="#000000")

    if max(canvas.size) > 1800:
        canvas.thumbnail((1800, 1800), Image.LANCZOS)
    out = PREV_DIR / "pcb-board-interface.png"
    canvas.save(out, "PNG", dpi=(300, 300), optimize=True)
    print(f"Rendered {out.name:36s} | {canvas.size[0]:4d}x{canvas.size[1]:<4d} px | {out.stat().st_size // 1024:3d} KB")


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
    """Parse multi-line HTML labels, preserving open <b> and <span style=...> across <br>."""
    parts = re.split(r"<br\s*/?>", val)
    out = []
    bold_open = False
    cur_col = None
    cur_sz = None
    for p in parts:
        line_bold = bold_open or ("<b>" in p) or ("font-weight:700" in p)
        m_col = re.search(r"color:(#[0-9A-Fa-f]{6})", p)
        m_sz = re.search(r"font-size:([0-9.]+)px", p)
        line_col = m_col.group(1) if m_col else cur_col
        line_sz = float(m_sz.group(1)) if m_sz else cur_sz
        txt = html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\xa0", " ")
        out.append((txt, line_bold, line_col, line_sz))
        # Update carry-over state for next line
        if "<b>" in p and "</b>" not in p:
            bold_open = True
        if "</b>" in p:
            bold_open = False
        if "<span" in p and "</span>" not in p:
            cur_col = line_col
            cur_sz = line_sz
        if "</span>" in p:
            cur_col = None
            cur_sz = None
    return out


def render_png(d: DrawioDiagram, stem: str, target_max_px: int = 2048):
    png_path = PREV_DIR / f"{stem}.png"

    # Compute exact scale so final cropped image has longest side == target_max_px (no Google Docs blur!)
    pad_u = 14
    S = target_max_px / float(max(d.width, d.height))
    img = Image.new("RGB", (int(round(d.width * S)), int(round(d.height * S))), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    font_cache = {}

    def get_font(sz, bold=False):
        key = (round(sz * S, 1), bold)
        if key not in font_cache:
            path = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
            try:
                font_cache[key] = ImageFont.truetype(path, max(10, int(round(sz * S))))
            except Exception:
                font_cache[key] = ImageFont.load_default()
        return font_cache[key]

    def draw_patterned_line(p1, p2, color, width, pattern_u=(10, 6)):
        x1, y1 = p1
        x2, y2 = p2
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 1:
            return
        dx, dy = (x2 - x1) / dist, (y2 - y1) / dist
        pat = [v * S for v in pattern_u]
        pos, idx = 0.0, 0
        while pos < dist:
            seg = min(pat[idx % len(pat)], dist - pos)
            if idx % 2 == 0:
                draw.line([(x1 + dx * pos, y1 + dy * pos), (x1 + dx * (pos + seg), y1 + dy * (pos + seg))],
                          fill=color, width=width)
            pos += seg
            idx += 1

    def draw_dashed_line(p1, p2, color, width, dash=10, gap=6):
        draw_patterned_line(p1, p2, color, width, (dash, gap))

    def draw_arrowhead(p_from, p_to, color, kind="block", sw=3, size_u=8.5):
        if kind == "none":
            return
        size = size_u * S
        x1, y1 = p_from
        x2, y2 = p_to
        ang = math.atan2(y2 - y1, x2 - x1)
        left = (x2 + size * math.cos(ang + math.pi - 0.44), y2 + size * math.sin(ang + math.pi - 0.44))
        right = (x2 + size * math.cos(ang + math.pi + 0.44), y2 + size * math.sin(ang + math.pi + 0.44))
        if kind == "open":
            # Open V-chevron arrowhead (distinct for control signals)
            w_arr = max(2, sw)
            draw.line([left, (x2, y2)], fill=color, width=w_arr)
            draw.line([right, (x2, y2)], fill=color, width=w_arr)
        elif kind == "block_hollow":
            # Hollow white-filled triangle with crisp colored outline (distinct for data/feedback)
            poly = [(x2, y2), left, right]
            draw.polygon(poly, fill="#FFFFFF")
            w_arr = max(2, int(round(sw * 0.9)))
            draw.line([(x2, y2), left], fill=color, width=w_arr)
            draw.line([left, right], fill=color, width=w_arr)
            draw.line([right, (x2, y2)], fill=color, width=w_arr)
        else:
            # Filled solid triangle (distinct for power flow / standard)
            draw.polygon([(x2, y2), left, right], fill=color)

    def draw_poly_outline(pts, fill, outline, width):
        if fill:
            draw.polygon(pts, fill=fill)
        if outline:
            for i in range(len(pts)):
                draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=width)

    overflows = []

    def draw_lines(x, y, w, h, value, meta, check_fit=True):
        if not value:
            return
        lines_info = _strip_html(value)
        base_sz = meta.get("font_size", 16)
        base_col = meta.get("font_color", "#000000")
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
                lh = int(sz * S * 0.65)
                rendered.append(("", f, col, 0, lh))
            else:
                bb = draw.textbbox((0, 0), txt, font=f)
                tw = bb[2] - bb[0]
                lh = int(sz * S * 1.32)
                if check_fit and tw > w - 8 * S:
                    overflows.append((stem, txt, round(tw / S, 1), round(w / S, 1)))
                rendered.append((txt, f, col, tw, lh))
            total_h += lh

        cy = y + pt if valign == "top" else (y + h - total_h - 4 * S if valign == "bottom" else y + (h - total_h) / 2)
        for txt, f, col, tw, lh in rendered:
            if txt:
                cx = x + 10 * S if align == "left" else (x + w - tw - 10 * S if align == "right" else x + (w - tw) / 2)
                draw.text((cx, cy), txt, font=f, fill=col)
            cy += lh

    for c in d.cells:
        if c["kind"] == "box":
            m = c["meta"]
            x, y, w, h = c["x"] * S, c["y"] * S, c["w"] * S, c["h"] * S
            sw = max(2, int(round(m.get("stroke_width", 1.8) * S)))
            fill = None if m["fill"] == "none" else m["fill"]
            stroke = None if m["stroke"] == "none" else m["stroke"]
            sh = m["shape"]

            if sh == "ellipse":
                draw.ellipse([x, y, x + w, y + h], fill=fill, outline=stroke, width=sw)
            elif sh == "stadium":
                draw.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=fill, outline=stroke, width=sw)
            elif sh == "hexagon":
                dx = 22 * S
                pts = [(x + dx, y), (x + w - dx, y), (x + w, y + h / 2),
                       (x + w - dx, y + h), (x + dx, y + h), (x, y + h / 2)]
                draw_poly_outline(pts, fill, stroke, sw)
            elif sh == "parallelogram":
                sk = 18 * S
                pts = [(x + sk, y), (x + w, y), (x + w - sk, y + h), (x, y + h)]
                draw_poly_outline(pts, fill, stroke, sw)
            elif sh == "diamond":
                pts = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
                draw_poly_outline(pts, fill, stroke, sw)
            elif sh == "predefined":
                draw.rectangle([x, y, x + w, y + h], fill=fill, outline=stroke, width=sw)
                bar = w * 0.12
                draw.line([(x + bar, y), (x + bar, y + h)], fill=stroke, width=sw)
                draw.line([(x + w - bar, y), (x + w - bar, y + h)], fill=stroke, width=sw)
            elif sh == "offpage":
                cut = h * 0.65
                pts = [(x, y), (x + w, y), (x + w, y + cut), (x + w / 2, y + h), (x, y + cut)]
                draw_poly_outline(pts, fill, stroke, sw)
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

            # Adjust text box slightly for offpage pentagon
            ty, th = (y, h * 0.72) if sh == "offpage" else (y, h)
            draw_lines(x, ty, w, th, c["value"], m, check_fit=(sh == "rect"))

        elif c["kind"] == "image":
            x, y, w, h = int(round(c["x"] * S)), int(round(c["y"] * S)), int(round(c["w"] * S)), int(round(c["h"] * S))
            im = c["pil"].copy()
            # Scale cleanly to fit box (both downscale and mild upscale for crisp layout)
            scale_im = min(w / im.width, h / im.height)
            nw, nh = max(1, int(round(im.width * scale_im))), max(1, int(round(im.height * scale_im)))
            im = im.resize((nw, nh), Image.LANCZOS)
            px = x + (w - im.width) // 2
            py = y + (h - im.height) // 2
            img.paste(im, (px, py), im)

        elif c["kind"] == "edge":
            m = c["meta"]
            pts = [(px * S, py * S) for px, py in c["pts"]]
            col = m["stroke"]
            sw = max(2, int(round(m.get("stroke_width", 1.8) * S)))
            ls = m.get("line_style", "dashed" if m.get("dashed") else "solid")
            for i in range(len(pts) - 1):
                if ls == "dashed":
                    draw_patterned_line(pts[i], pts[i + 1], col, sw, (11, 6))
                elif ls == "dashdot":
                    draw_patterned_line(pts[i], pts[i + 1], col, sw, (11, 4.5, 2.5, 4.5))
                else:
                    draw.line([pts[i], pts[i + 1]], fill=col, width=sw)
            sz_u = 10.5 if m.get("stroke_width", 1.8) >= 3.2 else 9.5
            if m["end_arrow"] != "none" and len(pts) >= 2:
                draw_arrowhead(pts[-2], pts[-1], col, kind=m["end_arrow"], sw=sw, size_u=sz_u)
            if m["start_arrow"] != "none" and len(pts) >= 2:
                draw_arrowhead(pts[1], pts[0], col, kind=m["start_arrow"], sw=sw, size_u=sz_u)

        elif c["kind"] == "text":
            m = c["meta"]
            x, y, w, h = c["x"] * S, c["y"] * S, c["w"] * S, c["h"] * S
            bg = m.get("fill")
            if bg and bg != "none":
                draw.rectangle([x, y, x + w, y + h], fill=bg)
            draw_lines(x, y, w, h, c["value"], m, check_fit=True)

    # Tight auto-crop with clean padding, guaranteed <= target_max_px
    bb = ImageChops.difference(img, Image.new("RGB", img.size, "#FFFFFF")).getbbox()
    if bb:
        pad = int(round(pad_u * S))
        img = img.crop((max(0, bb[0] - pad), max(0, bb[1] - pad),
                        min(img.width, bb[2] + pad), min(img.height, bb[3] + pad)))
    if max(img.size) > target_max_px:
        img.thumbnail((target_max_px, target_max_px), Image.LANCZOS)

    img.save(png_path, "PNG", dpi=(300, 300), optimize=True)
    # Report effective printed font size on A4 (15 cm = 425 pt for wide diagrams)
    print(f"Rendered {png_path.name:36s} | {img.size[0]:4d}x{img.size[1]:<4d} px | {png_path.stat().st_size // 1024:3d} KB")
    for ov in overflows:
        print(f"  [OVERFLOW] {ov[0]}: '{ov[1]}' width={ov[2]} > box={ov[3]}")


if __name__ == "__main__":
    d1 = build_kendali_simple()
    d2 = build_arsitektur_simple()
    d3 = build_wiring_foto()
    d4 = build_flowchart_1a()
    d5 = build_flowchart_1b()
    d6 = build_flowchart_gabungan()

    save_drawio([d1], OUT_DIR / "1-diagram-blok-kendali.drawio")
    save_drawio([d2], OUT_DIR / "2-arsitektur-sistem-simple.drawio")
    save_drawio([d3], OUT_DIR / "3-wiring-diagram-foto.drawio")
    save_drawio([d4], OUT_DIR / "4-flowchart-ltm-a.drawio")
    save_drawio([d5], OUT_DIR / "5-flowchart-ltm-b.drawio")
    save_drawio([d6], OUT_DIR / "4-flowchart-ltm-gabungan.drawio")
    save_drawio([d1, d2, d3, d6], OUT_DIR / "LFM-X1-semua-diagram.drawio")

    render_png(d1, "1-diagram-blok-kendali", target_max_px=2048)
    render_png(d2, "2-arsitektur-sistem-simple", target_max_px=2048)
    render_png(d3, "3-wiring-diagram-foto", target_max_px=2048)
    render_png(d4, "4-flowchart-ltm-a", target_max_px=1600)
    render_png(d5, "5-flowchart-ltm-b", target_max_px=1600)
    render_png(d6, "4-flowchart-ltm-gabungan", target_max_px=2048)
    build_pcb_interface_composite()
