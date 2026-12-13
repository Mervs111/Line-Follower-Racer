"""Membuat docs/wiring-diagram.html: wiring perakitan LFM X1 (versi PCB yang sudah dicetak).

Sumber data (12/12/2026):
- PCB utama tanpa PTH: hardware/pcb-utama/tanpa-pth/jadi/pcb-utama.kicad_pcb (pin TB6612 05/12, AUX diputus)
- Board interface rev B: hardware/board-interface/board-interface.kicad_pcb
- Nilai terpasang (beda dari KiCad): pull-up 12 sensor 10k -> 12k, R2 pembagi 33k -> 10k, R3 tombol 8k2 -> 10k (13/12)
  (lihat firmware/lib/LineFollower/src/RobotConfig.h)
- Pin ESP32: firmware/lib/LineFollower/src/Pins.h

Jalankan: python3 docs/wiring-diagram-src/gen_wiring.py  (gaya di gaya.css di folder yang sama)
"""
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'wiring-diagram.html')


def esc(t):
    return html.escape(str(t), quote=True)


def f(v):
    return f'{v:g}'


class D:
    """Pembuat SVG kecil: kotak modul, pin, kabel berwarna, net label, simbol GND/resistor."""

    def __init__(self, w, h, label):
        self.w, self.h, self.label, self.o = w, h, label, []

    def add(self, s):
        self.o.append(s)

    def zone(self, x, y, w, h, t):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="zone"/>'
                 f'<text x="{x + 14}" y="{y + 22}" class="zl">{esc(t)}</text>')

    def box(self, x, y, w, h, t=None, s=None, cls='mod', ty=None):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>')
        cx = x + w / 2
        if ty is None:
            ty = y + h / 2 + (-2 if s else 5)
        if t:
            self.t(cx, ty, t, 'tt')
        if s:
            self.t(cx, ty + 17, s, 'ts')

    def t(self, x, y, txt, cls='ts', a='middle'):
        self.add(f'<text x="{f(x)}" y="{f(y)}" class="{cls}" text-anchor="{a}">{esc(txt)}</text>')

    def lab(self, x, y, txt, c, a='middle'):
        """teks nama kabel di atas jalur, berwarna sesuai jenis net"""
        self.t(x, y, txt, f'tl halo c-{c}', a)

    def pin(self, x, y):
        self.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" class="pin"/>')

    def dot(self, x, y, c):
        self.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.8" class="f-{c}"/>')

    def wire(self, pts, c, bridge=False):
        p = ' '.join(f'{f(x)},{f(y)}' for x, y in pts)
        if bridge:  # garis bawah selebar 9 px warna latar: tampak melompati kabel lain
            self.add(f'<polyline points="{p}" fill="none" stroke="var(--surface)" stroke-width="9"/>')
        self.add(f'<polyline points="{p}" class="w s-{c}"/>')

    def flag(self, x, y, txt, c, a='middle'):
        w = 7.0 * len(txt) + 14
        x0 = x - w / 2 if a == 'middle' else (x if a == 'start' else x - w)
        self.add(f'<rect x="{f(x0)}" y="{f(y - 9.5)}" width="{f(w)}" height="19" rx="9.5" class="fl s-{c}"/>'
                 f'<text x="{f(x0 + w / 2)}" y="{f(y + 4.2)}" class="tp" text-anchor="middle">{esc(txt)}</text>')
        return x0, x0 + w

    def gnd(self, x, y):
        self.add(f'<path d="M{f(x)} {f(y)}v9M{f(x - 9)} {f(y + 9)}h18M{f(x - 6)} {f(y + 13)}h12M{f(x - 3)} {f(y + 17)}h6" '
                 f'class="gnd"/>')

    def res(self, x, y, vertical=False):
        if vertical:
            self.add(f'<rect x="{f(x - 5.5)}" y="{f(y - 16)}" width="11" height="32" rx="2" class="res"/>')
        else:
            self.add(f'<rect x="{f(x - 16)}" y="{f(y - 5.5)}" width="32" height="11" rx="2" class="res"/>')

    def cap(self, x, y, polar=False):
        """kapasitor tegak: pelat atas di y, pelat bawah di y + 8"""
        self.add(f'<path d="M{f(x - 11)} {f(y)}h22" class="sym thick"/>')
        if polar:
            self.add(f'<path d="M{f(x - 11)} {f(y + 10)}q11 -5 22 0" class="sym thick"/>')
            self.t(x + 17, y - 2, '+', 'tp')
        else:
            self.add(f'<path d="M{f(x - 11)} {f(y + 8)}h22" class="sym thick"/>')

    def nc(self, x, y):
        self.add(f'<path d="M{f(x - 5)} {f(y - 5)}l10 10M{f(x + 5)} {f(y - 5)}l-10 10" class="ncx"/>')

    def diode(self, x, y):
        """dioda mendatar, anoda kiri, katoda (garis) kanan, panjang 20"""
        self.add(f'<polygon points="{f(x)},{f(y - 8)} {f(x)},{f(y + 8)} {f(x + 15)},{f(y)}" class="symf"/>'
                 f'<path d="M{f(x + 15)} {f(y - 8)}v16" class="sym thick"/>')

    def svg(self):
        return (f'<svg class="dg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.label)}" '
                f'xmlns="http://www.w3.org/2000/svg">' + ''.join(self.o) + '</svg>')


# ---------------------------------------------------------------- gambaran besar
def d_besar():
    d = D(960, 510, 'Gambaran besar: baterai lewat BMS ke saklar di PCB utama, VBAT ke buck 5 V, driver motor, dan '
                    'pembagi tegangan; ESP32 di tengah mengatur driver, buzzer, board interface, dan PCB sensor.')
    d.zone(10, 10, 230, 490, 'DI SASIS · KABEL')
    d.zone(255, 10, 470, 490, 'PCB UTAMA')
    d.zone(740, 10, 210, 490, 'PAPAN LAIN')
    d.box(30, 45, 190, 62, 'Holder 2×18650', '2 sel seri, 7,4 V')
    d.box(30, 165, 190, 62, 'BMS 2S 8A', 'proteksi baterai')
    d.box(30, 285, 190, 62, 'Charger USB-C 2S', 'cas dari luar')
    d.box(30, 405, 190, 62, '2 motor N20', '+ encoder')
    d.box(280, 45, 140, 56, 'MP1584', 'buck VBAT → 5 V')
    d.box(280, 170, 140, 64, 'J1 → SW1', 'saklar daya')
    d.box(280, 290, 140, 50, 'R1 / R2', 'baca baterai')
    d.box(280, 405, 140, 62, 'TB6612', 'driver motor')
    d.box(465, 55, 60, 36, 'D1')
    d.box(465, 160, 130, 240, 'ESP32', 'DevKit 30 pin')
    d.box(465, 425, 130, 46, 'Buzzer', 'GPIO12 · S8050', ty=444)
    d.box(755, 45, 180, 62, 'Board interface', 'OLED + 5 tombol')
    d.box(755, 405, 180, 62, 'PCB sensor', '12 QRE1113GR + mux')
    # baterai
    d.wire([(125, 107), (125, 165)], 'bat'); d.lab(135, 140, 'B+, BM, B−', 'bat', 'start')
    d.wire([(125, 227), (125, 285)], 'bat'); d.lab(135, 260, 'P+, P−', 'bat', 'start')
    d.wire([(220, 196), (280, 196)], 'bat'); d.lab(249, 188, 'XH 2', 'bat')
    d.wire([(350, 170), (350, 101)], 'bat'); d.lab(360, 140, 'VBAT 7,4 V', 'bat', 'start')
    d.wire([(350, 234), (350, 290)], 'bat')
    d.wire([(350, 262), (268, 262), (268, 436), (280, 436)], 'bat'); d.dot(350, 262, 'bat')
    # 5 V
    d.wire([(420, 73), (465, 73)], 'v5')
    d.wire([(525, 73), (545, 73), (545, 160)], 'v5'); d.lab(555, 122, '+5V', 'v5', 'start')
    # sinyal
    d.wire([(420, 315), (465, 315)], 'sig')
    d.wire([(465, 380), (440, 380), (440, 428), (420, 428)], 'sig'); d.lab(452, 372, '7', 'sig')
    d.wire([(280, 452), (220, 452)], 'mot'); d.lab(250, 444, 'J2, J3', 'mot')
    d.wire([(125, 467), (125, 486), (455, 486), (455, 392), (465, 392)], 'sig'); d.lab(300, 480, 'encoder', 'sig')
    d.wire([(530, 400), (530, 425)], 'sig')
    d.wire([(595, 190), (845, 190), (845, 107)], 'i2c'); d.lab(668, 182, 'J6: I2C + tombol', 'i2c')
    d.wire([(595, 370), (845, 370), (845, 405)], 'sig'); d.lab(668, 362, 'J5: kabel XH 8', 'sig')
    return d.svg()


# ---------------------------------------------------------------- 1. baterai, BMS, charger
def d_baterai():
    d = D(960, 290, 'Holder dua sel seri ke B+, BM, B− BMS 2S. P+ dan P− BMS ke charger USB-C dan ke steker XH 2 pin '
                    'yang masuk J1 PCB utama.')
    d.box(30, 30, 230, 220, cls='mod')
    d.t(145, 56, 'Holder 2×18650', 'tt')
    d.add('<rect x="58" y="80" width="150" height="44" rx="8" class="res"/>'
          '<rect x="58" y="166" width="150" height="44" rx="8" class="res"/>')
    d.t(133, 107, 'sel atas 3,7 V', 'ts'); d.t(133, 193, 'sel bawah 3,7 V', 'ts')
    d.t(198, 107, '+', 'tt'); d.t(68, 107, '−', 'tt'); d.t(68, 193, '+', 'tt'); d.t(198, 193, '−', 'tt')
    # sambungan seri: − sel atas ke + sel bawah (pelat holder), BM dari sini
    d.wire([(58, 102), (44, 102), (44, 188), (58, 188)], 'v5')
    d.wire([(44, 145), (260, 145)], 'v5'); d.dot(44, 145, 'v5')
    d.wire([(208, 102), (260, 102)], 'bat')
    d.wire([(208, 188), (260, 188)], 'gnd')
    d.box(360, 60, 170, 170, cls='mod')
    d.t(445, 218, 'BMS 2S 8A', 'tt')
    for y, n in ((102, 'B+'), (145, 'BM'), (188, 'B−')):
        d.pin(360, y); d.t(370, y + 4, n, 'tp', 'start')
    for y, n in ((110, 'P−'), (180, 'P+')):
        d.pin(530, y); d.t(520, y + 4, n, 'tp', 'end')
    d.wire([(260, 102), (360, 102)], 'bat'); d.lab(310, 94, 'merah', 'bat')
    d.wire([(260, 145), (360, 145)], 'v5'); d.lab(310, 137, 'BM', 'v5')
    d.wire([(260, 188), (360, 188)], 'gnd'); d.lab(310, 180, 'hitam', 'gnd')
    d.box(700, 25, 220, 90, 'Charger USB-C 2S', '40 × 20 mm, di dinding', ty=78)
    d.pin(700, 50); d.t(708, 54, 'BAT−', 'tp', 'start')
    d.pin(700, 90); d.t(708, 94, 'BAT+', 'tp', 'start')
    d.box(700, 170, 220, 95, 'Steker XH 2 pin', 'ke J1 PCB utama', ty=236)
    d.pin(700, 195); d.t(708, 199, '1 BAT+', 'tp', 'start')
    d.pin(700, 222); d.t(708, 226, '2 GND', 'tp', 'start')
    d.wire([(530, 110), (590, 110), (590, 50), (700, 50)], 'gnd')
    d.wire([(530, 180), (620, 180), (620, 90), (700, 90)], 'bat')
    d.wire([(570, 180), (570, 195), (700, 195)], 'bat'); d.dot(570, 180, 'bat')
    d.wire([(550, 110), (550, 222), (700, 222)], 'gnd', bridge=True); d.dot(550, 110, 'gnd')
    return d.svg()


# ---------------------------------------------------------------- 2. daya di PCB utama
def d_daya():
    d = D(960, 400, 'J1 ke SW1 menjadi VBAT. VBAT ke C1, MP1584, TB6612 VM, dan pembagi R1 100k / R2 10k + C2 ke GPIO39. '
                    'Keluaran MP1584 lewat D1 menjadi +5V ke VIN ESP32; pin 3V3 ESP32 menjadi +3V3.')
    d.zone(10, 10, 940, 380, 'PCB UTAMA')
    d.box(30, 45, 80, 95, 'J1', 'XH 2 pin', ty=112)
    d.pin(110, 72); d.t(102, 76, '1', 'tp', 'end')
    d.pin(110, 104); d.t(102, 108, '2', 'tp', 'end')
    d.wire([(110, 104), (132, 104)], 'gnd'); d.gnd(132, 104)
    d.box(170, 50, 90, 60, 'SW1', None, ty=101)
    d.pin(170, 72); d.pin(260, 72); d.t(178, 76, '1', 'tp', 'start'); d.t(252, 76, '2', 'tp', 'end')
    d.t(215, 128, 'pin 3 kosong', 'ts')
    d.wire([(110, 72), (170, 72)], 'bat'); d.lab(140, 64, 'BAT+', 'bat')
    d.wire([(260, 72), (380, 72)], 'bat'); d.lab(350, 64, 'VBAT', 'bat')
    # C1
    d.wire([(300, 72), (300, 100)], 'bat'); d.dot(300, 72, 'bat')
    d.cap(300, 100, polar=True)
    d.wire([(300, 110), (300, 124)], 'gnd'); d.gnd(300, 124)
    d.t(286, 100, 'C1', 'ts', 'end'); d.t(286, 114, '100 µF', 'ts', 'end')
    # MP1584
    d.box(380, 45, 140, 90, 'MP1584', 'setel ±5,3 V', ty=82)
    d.pin(380, 72); d.t(388, 76, 'IN+', 'tp', 'start')
    d.pin(380, 118); d.t(388, 122, 'IN−', 'tp', 'start')
    d.pin(520, 72); d.t(512, 76, 'OUT+', 'tp', 'end')
    d.pin(520, 118); d.t(512, 122, 'OUT−', 'tp', 'end')
    d.wire([(380, 118), (370, 118), (370, 132)], 'gnd'); d.gnd(370, 132)
    d.wire([(520, 118), (540, 118), (540, 132)], 'gnd'); d.gnd(540, 132)
    d.wire([(520, 72), (575, 72)], 'v5'); d.diode(575, 72); d.wire([(590, 72), (680, 72)], 'v5')
    d.t(585, 52, 'D1 1N5819', 'ts'); d.lab(640, 64, '+5V', 'v5')
    # ESP32
    d.box(680, 40, 250, 130, 'ESP32 DevKit', None, ty=128)
    d.pin(680, 72); d.t(688, 76, 'VIN · pin 15', 'tp', 'start')
    d.pin(680, 104); d.t(688, 108, 'GND · pin 14, 29', 'tp', 'start')
    d.wire([(680, 104), (660, 104), (660, 118)], 'gnd'); d.gnd(660, 118)
    d.pin(880, 170); d.t(880, 160, '3V3 · pin 30', 'tp', 'middle')
    d.wire([(880, 170), (880, 200)], 'v33'); d.flag(880, 210, '+3V3', 'v33')
    # cabang VBAT ke TB6612 dan pembagi
    d.wire([(345, 72), (345, 250)], 'bat'); d.dot(345, 72, 'bat')
    d.wire([(345, 180), (250, 180)], 'bat'); d.dot(345, 180, 'bat')
    d.flag(250, 180, 'VBAT', 'bat', 'end')
    d.t(250, 206, 'ke TB6612 pin 9 (VM)', 'ts', 'end')
    d.res(345, 266, vertical=True); d.t(359, 262, 'R1 100k', 'ts', 'start')
    d.wire([(345, 282), (345, 306)], 'sig'); d.dot(345, 300, 'sig')
    d.res(345, 322, vertical=True); d.t(359, 318, 'R2 10k', 'ts', 'start'); d.t(359, 333, '(KiCad 33k)', 'ts', 'start')
    d.wire([(345, 338), (345, 352)], 'gnd'); d.gnd(345, 352)
    d.wire([(345, 300), (470, 300), (470, 318)], 'sig'); d.cap(470, 318)
    d.wire([(470, 326), (470, 352)], 'gnd'); d.gnd(470, 352)
    d.t(486, 326, 'C2 100 nF', 'ts', 'start')
    d.wire([(345, 300), (250, 300)], 'sig'); d.flag(250, 300, 'GPIO39 · pin 3', 'sig', 'end')
    d.lab(297, 292, 'VBAT_SENSE', 'sig')
    # daftar pemakai rel daya
    d.flag(560, 250, '+5V', 'v5', 'start')
    d.t(610, 254, 'ESP32 VIN, buzzer BZ1 (+), J5 pin 1 (LED 12 QRE)', 'ts', 'start')
    d.flag(560, 290, '+3V3', 'v33', 'start')
    d.t(618, 294, 'TB6612 pin 10 (VCC), encoder J2/J3 pin 2,', 'ts', 'start')
    d.t(618, 310, 'J5 pin 2 (mux + pull-up sensor), J6 pin 1 (OLED +', 'ts', 'start')
    d.t(618, 326, 'tombol), R5 pull-up tombol', 'ts', 'start')
    d.flag(560, 360, 'VBAT', 'bat', 'start')
    d.t(612, 364, 'MP1584 IN+, TB6612 VM, C1, R1', 'ts', 'start')
    return d.svg()


# ---------------------------------------------------------------- 3. driver motor + motor
ESP_TB = [  # kaki ESP32, GPIO, nama net, pin modul TB6612
    (28, 15, 'PWMA', 1), (27, 2, 'AIN2', 2), (26, 4, 'AIN1', 3), (25, 16, 'STBY', 4),
    (24, 17, 'BIN1', 5), (23, 5, 'BIN2', 6), (22, 18, 'PWMB', 7)]


def d_motor():
    d = D(960, 500, 'Tujuh kabel ESP32 ke TB6612 berurutan. Keluaran AO1/AO2 ke J2 motor kiri, BO1/BO2 ke J3 motor '
                    'kanan. Pin 2–5 J2/J3: +3V3, encoder A, encoder B, GND.')
    d.box(30, 40, 150, 215, 'ESP32', None, ty=245)
    d.box(330, 40, 180, 440, 'TB6612', 'modul', ty=410)
    for i, (k, g, n, p) in enumerate(ESP_TB):
        y = 65 + 25 * i
        d.pin(180, y); d.t(172, y + 4, f'GPIO{g} · {k}', 'tp', 'end')
        d.pin(330, y); d.t(338, y + 4, f'{p} {n}', 'tp', 'start')
        d.wire([(180, y), (330, y)], 'sig')
    d.pin(330, 250); d.t(338, 254, '8 GND', 'tp', 'start')
    d.wire([(330, 250), (310, 250), (310, 262)], 'gnd'); d.gnd(310, 262)
    right = [(65, '9 VM'), (90, '10 VCC'), (115, '11 GND'), (150, '12 AO1'), (175, '13 AO2'),
             (335, '15 BO1'), (360, '14 BO2'), (445, '16 GND')]
    for y, n in right:
        d.pin(510, y); d.t(502, y + 4, n, 'tp', 'end')
    d.wire([(510, 65), (530, 65)], 'bat'); d.flag(530, 65, 'VBAT', 'bat', 'start')
    d.wire([(510, 90), (530, 90)], 'v33'); d.flag(530, 90, '+3V3', 'v33', 'start')
    d.wire([(510, 115), (600, 115), (600, 127)], 'gnd'); d.gnd(600, 127)
    d.wire([(510, 445), (530, 445), (530, 452)], 'gnd'); d.gnd(530, 452)
    for (yj, side, enc, nm, refs) in ((150, 'kiri', (13, 14), 'J2', (150, 175)), (335, 'kanan', (23, 19), 'J3', (335, 360))):
        ys = [yj + 25 * i for i in range(6)]
        d.box(650, yj - 15, 110, 155); d.t(705, yj - 23, nm + ' · XH 6 pin', 'tl')
        names = ['1 M+', '2 VCC', '3 A', '4 B', '5 GND', '6 M−']
        for y, n in zip(ys, names):
            d.pin(650, y); d.pin(760, y); d.t(705, y + 4, n, 'tp', 'middle')
        d.wire([(510, refs[0]), (650, ys[0])], 'mot')
        d.wire([(510, refs[1]), (565, refs[1]), (565, ys[5]), (650, ys[5])], 'mot')
        d.flag(645, ys[1], '+3V3', 'v33', 'end')
        d.flag(645, ys[2], f'GPIO{enc[0]}', 'sig', 'end')
        d.flag(645, ys[3], f'GPIO{enc[1]}', 'sig', 'end')
        d.flag(645, ys[4], 'GND', 'gnd', 'end')
        cols = ['mot', 'v33', 'sig', 'sig', 'gnd', 'mot']
        for y, c in zip(ys, cols):
            d.wire([(760, y), (840, y)], c)
        d.box(840, yj - 15, 110, 155); d.t(895, yj - 23, f'Motor {side} N20', 'tl')
        for y, n in zip(ys, ['M1', 'VCC', 'C1 (A)', 'C2 (B)', 'GND', 'M2']):
            d.t(848, y + 4, n, 'tp', 'start')
    return d.svg()


# ---------------------------------------------------------------- 4. board interface
BTN = [  # urutan dari kiri di papan: nama, ref, R terpasang, tegangan (pull-up 10k)
    ('KEMBALI', 'SW3', 'R3 10k', '1,65 V'), ('ATAS', 'SW1', 'R1 1k', '0,30 V'), ('OK', 'SW4', 'R4 18k', '2,12 V'),
    ('BAWAH', 'SW2', 'R2 3,9k', '0,93 V'), ('LANJUT', 'SW5', 'R5 39k', '2,63 V')]


def d_interface():
    d = D(960, 430, 'J6 PCB utama ditumpuk ke J1 board interface: +3V3, GND, SDA, SCL, BTN, pin 6 kosong. OLED di socket '
                    'J2. Lima tombol menghubungkan BTN ke GND lewat resistor berbeda; R5 10k di PCB utama menarik BTN ke +3V3.')
    d.zone(10, 10, 300, 410, 'PCB UTAMA')
    d.zone(325, 10, 625, 410, 'BOARD INTERFACE')
    d.box(190, 50, 90, 180, 'J6', 'socket 1×6', ty=212)
    d.box(360, 50, 90, 180, 'J1', 'header 1×6', ty=212)
    rows = [('1', '+3V3', 'v33'), ('2', 'GND', 'gnd'), ('3', 'SDA', 'i2c'), ('4', 'SCL', 'i2c'), ('5', 'BTN', 'sig'), ('6', '', None)]
    for i, (p, n, c) in enumerate(rows):
        y = 70 + 25 * i
        d.pin(280, y); d.pin(360, y)
        d.t(272, y + 4, f'{p} {n}'.strip(), 'tp', 'end'); d.t(368, y + 4, f'{p} {n}'.strip(), 'tp', 'start')
        if c:
            d.wire([(280, y), (360, y)], c)
        else:
            d.nc(320, y)
    d.t(320, 247, 'ditumpuk', 'ts')
    d.t(320, 262, 'langsung', 'ts')
    # sisi PCB utama
    d.wire([(190, 70), (170, 70)], 'v33'); d.flag(170, 70, '+3V3', 'v33', 'end')
    d.wire([(190, 95), (170, 95), (170, 103)], 'gnd'); d.gnd(170, 103)
    d.wire([(190, 120), (150, 120)], 'i2c'); d.flag(150, 120, 'GPIO21', 'i2c', 'end')
    d.wire([(190, 145), (150, 145)], 'i2c'); d.flag(150, 145, 'GPIO22', 'i2c', 'end')
    d.wire([(190, 170), (100, 170)], 'sig'); d.flag(100, 170, 'GPIO34', 'sig', 'end')
    d.wire([(140, 170), (140, 268)], 'sig'); d.dot(140, 170, 'sig')
    d.res(140, 284, vertical=True); d.t(154, 280, 'R5 10k', 'ts', 'start'); d.t(154, 295, 'pull-up', 'ts', 'start')
    d.wire([(140, 300), (140, 322)], 'v33'); d.flag(140, 332, '+3V3', 'v33')
    # OLED
    d.box(600, 40, 110, 125, 'J2', 'socket OLED', ty=148)
    oled = [('1', 'GND', 'gnd'), ('2', 'VCC', 'v33'), ('3', 'SCL', 'i2c'), ('4', 'SDA', 'i2c')]
    for i, (p, n, c) in enumerate(oled):
        y = 60 + 22 * i
        d.pin(600, y); d.pin(710, y); d.t(608, y + 4, f'{p} {n}', 'tp', 'start')
        d.wire([(710, y), (790, y)], c)
    for y, n, c in ((70, '+3V3', 'v33'), (95, 'GND', 'gnd'), (120, 'SDA', 'i2c'), (145, 'SCL', 'i2c')):
        d.wire([(450, y), (470, y)], c); d.flag(470, y, n, c, 'start')
    for i, (n, c) in enumerate((('GND', 'gnd'), ('+3V3', 'v33'), ('SCL', 'i2c'), ('SDA', 'i2c'))):
        y = 60 + 22 * i
        d.wire([(580, y), (600, y)], c); d.flag(580, y, n, c, 'end')
    d.box(790, 40, 150, 100, 'OLED 0,96"', 'SSD1306 I2C', ty=86)
    for i, n in enumerate(['GND', 'VCC', 'SCL', 'SDA']):
        d.t(798, 64 + 22 * i, n, 'tp', 'start')
    # tangga tombol
    d.wire([(450, 170), (480, 170), (480, 250), (920, 250)], 'sig'); d.lab(500, 200, 'BTN', 'sig', 'start')
    d.wire([(520, 250), (520, 300)], 'sig'); d.dot(520, 250, 'sig'); d.cap(520, 300)
    d.wire([(520, 308), (520, 340)], 'gnd'); d.gnd(520, 340); d.t(520, 378, 'C1 100 nF', 'ts')
    for i, (nm, ref, r, v) in enumerate(BTN):
        x = 600 + 78 * i
        d.dot(x, 250, 'sig')
        d.wire([(x, 250), (x, 268)], 'sig')
        d.add(f'<circle cx="{x}" cy="270" r="2.6" class="symf"/><circle cx="{x}" cy="294" r="2.6" class="symf"/>'
              f'<path d="M{x} 294l-12 -20" class="sym"/>')
        d.wire([(x, 294), (x, 306)], 'sig')
        d.res(x, 322, vertical=True)
        d.wire([(x, 338), (x, 346)], 'gnd'); d.gnd(x, 346)
        d.t(x, 236, nm, 'tl')
        d.t(x + 8, 286, ref, 'ts', 'start')
        d.t(x, 384, r, 'ts')
        d.t(x, 400, v, 'tp')
    return d.svg()


# ---------------------------------------------------------------- 5. buzzer
def d_buzzer():
    d = D(960, 250, 'GPIO12 lewat R3 1k ke basis S8050; R4 10k dari basis ke GND. Kolektor ke kaki minus buzzer, kaki plus '
                    'buzzer ke +5V, emitor ke GND.')
    d.zone(10, 10, 940, 230, 'PCB UTAMA')
    d.flag(160, 130, 'GPIO12 · pin 12', 'sig', 'end')
    d.wire([(160, 130), (234, 130)], 'sig'); d.res(250, 130); d.t(250, 116, 'R3 1k', 'ts')
    d.wire([(266, 130), (400, 130)], 'sig'); d.dot(320, 130, 'sig')
    d.wire([(320, 130), (320, 160)], 'sig'); d.res(320, 176, vertical=True); d.t(334, 180, 'R4 10k', 'ts', 'start')
    d.wire([(320, 192), (320, 206)], 'gnd'); d.gnd(320, 206)
    cx, cy = 425, 130
    d.add(f'<circle cx="{cx}" cy="{cy}" r="28" class="sym"/>'
          f'<path d="M{cx - 9} {cy - 16}v32" class="sym thick"/>'
          f'<path d="M{cx - 25} {cy}h16M{cx - 9} {cy - 7}l18 -16v-17M{cx - 9} {cy + 7}l18 16v17" class="sym"/>'
          f'<polygon points="{cx + 9},{cy + 23} {cx - 1},{cy + 21} {cx + 5},{cy + 14}" class="symf"/>')
    d.t(cx - 33, cy - 7, 'B', 'tp'); d.t(cx + 18, cy - 28, 'C', 'tp', 'start'); d.t(cx + 18, cy + 36, 'E', 'tp', 'start')
    d.t(cx + 40, cy + 4, 'Q1 S8050', 'ts', 'start')
    d.wire([(cx + 9, cy + 40), (cx + 9, cy + 76)], 'gnd'); d.gnd(cx + 9, cy + 76)
    d.wire([(cx + 9, cy - 40), (cx + 9, 60), (600, 60)], 'sig')
    d.box(600, 35, 150, 50, 'BZ1', 'buzzer aktif 5 V', ty=58)
    d.pin(600, 60); d.t(592, 52, '−', 'tt', 'end')
    d.pin(750, 60); d.t(758, 52, '+', 'tt', 'start')
    d.wire([(750, 60), (800, 60)], 'v5'); d.flag(800, 60, '+5V', 'v5', 'start')
    return d.svg()


# ---------------------------------------------------------------- 6. kabel J5 - J1
J5 = [('+5V', 'v5', '+5V', 'LED 12 QRE (R 220 Ω)'), ('+3V3', 'v33', '+3V3', 'mux VCC + pull-up 12k'),
      ('GND', 'gnd', None, 'GND'), ('MUX_S3', 'sig', 'GPIO32', 'mux S3 (kaki 13)'),
      ('MUX_S2', 'sig', 'GPIO33', 'mux S2 (kaki 14)'), ('MUX_S1', 'sig', 'GPIO25', 'mux S1 (kaki 11)'),
      ('MUX_S0', 'sig', 'GPIO26', 'mux S0 (kaki 10)'), ('MUX_SIG', 'sig', 'GPIO36', 'mux COM (kaki 1)')]


def d_kabel():
    d = D(960, 300, 'J5 di PCB utama dan J1 di PCB sensor sama-sama JST XH 8 pin, kabel lurus pin 1 ke pin 1 sampai pin 8 '
                    'ke pin 8.')
    d.box(300, 30, 100, 230, 'J5', 'PCB utama', ty=280 - 6)
    d.box(560, 30, 100, 230, 'J1', 'PCB sensor', ty=280 - 6)
    d.add('<rect x="400" y="40" width="160" height="210" rx="2" class="ribbon"/>')
    d.t(480, 283, 'kabel lurus, pin n ke pin n', 'ts')
    for i, (n, c, src, dst) in enumerate(J5):
        y = 55 + 26 * i
        d.pin(300, y); d.pin(400, y); d.pin(560, y); d.pin(660, y)
        d.t(350, y + 4, f'{i + 1} {n}', 'tp'); d.t(610, y + 4, f'{i + 1} {n}', 'tp')
        d.wire([(400, y), (560, y)], c)
        if src:
            d.wire([(270, y), (300, y)], c); d.flag(270, y, src, c, 'end')
        else:
            d.wire([(270, y), (300, y)], 'gnd'); d.flag(270, y, 'GND', 'gnd', 'end')
        d.wire([(660, y), (690, y)], c); d.t(698, y + 4, dst, 'ts', 'start')
    return d.svg()


# ---------------------------------------------------------------- 7. sensor QRE
def d_sensor():
    d = D(960, 300, 'Satu sensor QRE1113GR: kaki 1 anoda lewat R 220 ohm ke +5V, kaki 2 katoda ke GND, kaki 3 kolektor '
                    'lewat R 12k ke +3V3 dan menjadi keluaran ke mux, kaki 4 emitor ke GND.')
    d.zone(10, 10, 940, 280, 'PCB SENSOR · SISI BAWAH')
    d.box(380, 110, 200, 140, cls='pkg')
    d.t(480, 150, 'U1', 'tt'); d.t(480, 168, 'QRE1113GR', 'ts')
    for x, y, n, a in ((420, 110, '1 A', 'start'), (540, 110, '3 C', 'end'), (420, 250, '2 K', 'start'), (540, 250, '4 E', 'end')):
        d.pin(x, y); d.t(x + (6 if a == 'start' else -6), y + (16 if y == 110 else -8), n, 'tp', a)
    d.add('<polygon points="412,195 428,195 420,209" class="symf"/><path d="M411 210h18" class="sym thick"/>'
          '<path d="M420 110v85M420 210v40" class="sym"/>'
          '<path d="M528 188v28M528 196l12 -10V110M528 208l12 10V250" class="sym"/>'
          '<path d="M432 200q22 -18 44 0q22 18 44 0" class="sym dash"/>')
    d.t(410, 232, 'LED IR', 'ts', 'end'); d.t(550, 232, 'fototransistor', 'ts', 'start')
    d.wire([(420, 110), (420, 60), (356, 60)], 'led'); d.res(340, 60); d.t(340, 48, 'R 220 Ω', 'ts')
    d.wire([(324, 60), (290, 60)], 'v5'); d.flag(290, 60, '+5V', 'v5', 'end')
    d.wire([(420, 250), (420, 262)], 'gnd'); d.gnd(420, 262)
    d.wire([(540, 250), (540, 262)], 'gnd'); d.gnd(540, 262)
    d.wire([(540, 110), (540, 72)], 'sig'); d.res(540, 56, vertical=True); d.t(554, 52, 'R 12k', 'ts', 'start')
    d.wire([(540, 40), (540, 30), (590, 30)], 'v33'); d.flag(590, 30, '+3V3', 'v33', 'start')
    d.wire([(540, 90), (700, 90)], 'sig'); d.dot(540, 90, 'sig'); d.lab(625, 82, 'keluaran', 'sig')
    d.flag(700, 90, 'S1 → mux I2', 'sig', 'start')
    d.t(700, 140, 'Ulangi 12×: U1 … U12', 'tl', 'start')
    d.t(700, 158, 'S1 … S12 → mux I2 … I13', 'ts', 'start')
    d.t(700, 176, 'LED selalu nyala, ±17 mA per sensor', 'ts', 'start')
    return d.svg()


# ---------------------------------------------------------------- tabel
MUX = [(i + 1, i + 2, 7 - i if i < 6 else 23 - (i - 6)) for i in range(12)]

PINS = [  # kaki DevKit, GPIO, nama, ke mana, warna
    (2, 'GPIO36', 'MUX_SIG', 'J5 pin 8 → mux COM', 'sig'), (3, 'GPIO39', 'VBAT_SENSE', 'R1/R2 + C2 (baca baterai)', 'sig'),
    (4, 'GPIO34', 'BTN', 'J6 pin 5 → 5 tombol, R5 10k', 'sig'), (5, 'GPIO35', 'AUX', 'tidak tersambung', None),
    (6, 'GPIO32', 'MUX_S3', 'J5 pin 4', 'sig'), (7, 'GPIO33', 'MUX_S2', 'J5 pin 5', 'sig'),
    (8, 'GPIO25', 'MUX_S1', 'J5 pin 6', 'sig'), (9, 'GPIO26', 'MUX_S0', 'J5 pin 7', 'sig'),
    (10, 'GPIO27', 'IR_EN', 'tidak dipakai', None), (11, 'GPIO14', 'ENC_L_B', 'J2 pin 4', 'sig'),
    (12, 'GPIO12', 'BUZ', 'R3 1k → Q1 (buzzer)', 'sig'), (13, 'GPIO13', 'ENC_L_A', 'J2 pin 3', 'sig'),
    (14, 'GND', 'GND', 'GND', 'gnd'), (15, 'VIN', '+5V', 'D1 dari MP1584', 'v5'),
    (16, 'GPIO23', 'ENC_R_A', 'J3 pin 3', 'sig'), (17, 'GPIO22', 'SCL', 'J6 pin 4 → OLED', 'i2c'),
    (20, 'GPIO21', 'SDA', 'J6 pin 3 → OLED', 'i2c'), (21, 'GPIO19', 'ENC_R_B', 'J3 pin 4', 'sig'),
    (22, 'GPIO18', 'PWMB', 'TB6612 pin 7', 'sig'), (23, 'GPIO5', 'BIN2', 'TB6612 pin 6', 'sig'),
    (24, 'GPIO17', 'BIN1', 'TB6612 pin 5', 'sig'), (25, 'GPIO16', 'STBY', 'TB6612 pin 4', 'sig'),
    (26, 'GPIO4', 'AIN1', 'TB6612 pin 3', 'sig'), (27, 'GPIO2', 'AIN2', 'TB6612 pin 2', 'sig'),
    (28, 'GPIO15', 'PWMA', 'TB6612 pin 1', 'sig'), (29, 'GND', 'GND', 'GND', 'gnd'),
    (30, '3V3', '+3V3', 'rel +3V3 (keluaran regulator ESP32)', 'v33')]


def t_mux():
    rows = []
    for a, b in zip(MUX[:6], MUX[6:]):
        rows.append('<tr>' + ''.join(f'<td class="m">S{s}</td><td class="m">I{c}</td><td class="n">{k}</td>' for s, c, k in (a, b)) + '</tr>')
    return ('<div class="tblwrap"><table class="tbl"><thead><tr><th>Sensor</th><th>Kanal</th><th>Kaki IC</th>'
            '<th>Sensor</th><th>Kanal</th><th>Kaki IC</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def t_pins():
    rows = []
    for k, g, n, to, c in PINS:
        dot = f'<span class="dot" style="background:var(--w-{c})"></span>' if c else ''
        rows.append(f'<tr><td class="n" data-l="Kaki">{k}</td><td class="m" data-l="GPIO">{g}</td>'
                    f'<td data-l="Nama"><span>{dot}{esc(n)}</span></td><td data-l="Ke">{esc(to)}</td></tr>')
    return ('<div class="tblwrap"><table class="tbl"><thead><tr><th>Kaki</th><th>GPIO</th><th>Nama</th><th>Ke</th></tr>'
            '</thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def t_btn():
    rows = ''.join(f'<tr><td data-l="Tombol"><b>{n}</b></td><td class="m" data-l="Saklar">{s}</td><td class="m" data-l="Resistor">{r}</td>'
                   f'<td class="n" data-l="Tegangan BTN">{v}</td></tr>' for n, s, r, v in BTN)
    return ('<div class="tblwrap"><table class="tbl"><thead><tr><th>Tombol</th><th>Saklar</th>'
            '<th>Resistor</th><th>Tegangan</th></tr></thead><tbody>' + rows +
            '<tr><td data-l="Tombol"><b>tidak ditekan</b></td><td data-l="Saklar">–</td><td data-l="Resistor">–</td>'
            '<td class="n" data-l="Tegangan BTN">3,3 V (±3124 mV)</td></tr></tbody></table></div>')


# ---------------------------------------------------------------- halaman
STEPS = [
    ('baterai', 'Baterai, BMS, charger', 'di sasis · disolder', d_baterai,
     'Dua sel 18650 seri di holder jadi 7,4 V (penuh 8,4 V). BMS memutus baterai kalau dicas berlebih, terlalu kosong, '
     'atau korsleting. Charger dan robot sama-sama disambung ke P+/P− BMS, jadi robot bisa dicas tanpa melepas baterai.',
     ['<b>BM</b> = kabel dari sambungan tengah holder (− sel atas ketemu + sel bawah). Solder ke BMS urut <b>B−, BM, '
      'B+</b>, baru pasang sel.',
      'Samakan dulu tegangan kedua sel (selisih &lt; 0,05 V). BMS 2S 8A kemungkinan tanpa balancing.',
      'Charger: <b>BAT+ → P+</b>, <b>BAT− → P−</b>. Steker XH ke J1: <b>pin 1 = BAT+</b> (pad kotak di PCB), '
      'pin 2 = GND.'],
     ['Ukur P+ ke P−: 7,4–8,4 V.',
      'Ukur polaritas steker XH sebelum dicolok ke J1. PCB utama <b>tidak punya proteksi polaritas terbalik</b>.',
      'Cas pertama: ukur tiap sel sesekali, cabut kalau ada sel di atas 4,2 V.']),
    ('daya', 'Daya di PCB utama', 'PCB utama', d_daya,
     'Sesudah SW1 namanya VBAT. VBAT langsung ke driver motor (VM), ke MP1584 yang menurunkan ke ±5 V, dan ke pembagi '
     'R1/R2 supaya ESP32 bisa membaca tegangan baterai di GPIO39. Regulator di ESP32 membuat +3V3 untuk sensor, mux, '
     'encoder, OLED, dan tombol.',
     ['D1: garis di badan (katoda) ke arah +5V / ESP32. C1 elko: kaki bergaris (−) ke GND.',
      '<b>PCB tanpa PTH:</b> jalur kaki 1 D1 (katoda, +5V) hanya ada di sisi atas, jadi kaki itu <b>wajib disolder '
      'dari atas</b> (kaki 2 dari bawah). Via di dekat pin VIN ESP32 dan semua via lain diisi kawat, disolder atas '
      'dan bawah. Kalau tidak, ESP32 hanya nyala dari USB.',
      'R2 terpasang 10k (kode 103, di KiCad 33k): 8,4 V jadi 0,76 V di GPIO39, firmware memakai 110/10.',
      'R4 dan R5 di PCB utama 10k (sesuai KiCad); 12k hanya untuk pull-up 12 sensor di PCB sensor.'],
     ['<b>Sebelum ESP32, TB6612, dan OLED dipasang</b>: colok baterai, SW1 ON, ukur VBAT di C1 (7,4–8,4 V).',
      'Setel trimpot MP1584 sampai OUT+ ±5,3 V. Sesudah D1, VIN ESP32 jadi ±5,0 V.',
      'Ukur titik R1/R2: kira-kira VBAT × 12 / 112 (±0,8 V).',
      'Pasang ESP32, colok USB tanpa baterai: perintah serial <code>bat</code> harus mendekati 0.',
      'Cabut USB, baterai + SW1 ON: VIN ESP32 ke GND ±5 V. Kalau 0: cek solder atas D1 kaki 1 dan kawat via '
      'dekat VIN.']),
    ('motor', 'Driver motor + motor', 'PCB utama · kabel motor', d_motor,
     'Tujuh jalur PCB dari ESP32 ke modul TB6612 (PWM + arah + STBY). Keluaran kanal A ke J2 (motor kiri), kanal B ke '
     'J3 (motor kanan). Kabel motor 6 jalur membawa daya motor sekaligus encoder (+3V3, GND, A, B).',
     ['Pin ESP32 ini versi <b>PCB tanpa PTH</b> (05/12): PWMA 15, AIN1 4, AIN2 2, STBY 16, BIN1 17, BIN2 5, PWMB 18. '
      'Versi PTH lama beda, jangan dipakai.',
      'Urutan pin modul TB6612 dan urutan 6 kabel N20 beda tiap penjual. Cocokkan tulisan di modul (VM, VCC, GND, '
      'AO1, …) dengan sablon PCB.',
      'Kabel motor: susun terminal di housing XH supaya sama dengan J2/J3 (1 M+, 2 VCC, 3 A, 4 B, 5 GND, 6 M−), '
      'jangan ikut urutan bawaan motor.'],
     ['Sebelum colok motor: ukur pin 2 ke pin 5 J2/J3 = 3,3 V. VCC dan GND encoder tertukar bisa merusak sensor hall.',
      'Angkat roda, serial <code>m 100 100</code>: kedua roda maju. Kalau satu mundur, tukar pin 1 dan 6 kabelnya '
      '(atau <code>MOTOR_L/R_INVERT</code>).',
      'Putar roda maju dengan tangan, <code>enc</code>: hitungan kedua sisi naik. Kalau turun, ubah '
      '<code>ENC_L/R_INVERT</code>.']),
    ('ui', 'Layar dan tombol', 'board interface', d_interface,
     'Board interface ditumpuk di atas PCB utama: header J1 masuk socket J6 (6 pin). OLED pakai I2C (SDA, SCL). Lima '
     'tombol cukup 1 pin ADC: tiap tombol menarik BTN ke GND lewat resistor berbeda, jadi tegangannya beda.',
     ['Pin 6 J6/J1 kosong (AUX diputus di PCB tanpa PTH).',
      'R3 (KEMBALI) terpasang 10k, bukan 8,2k di KiCad. Batas tombol di firmware sudah ikut.',
      'Modul OLED harus berurutan <b>GND, VCC, SCL, SDA</b>. Ada modul yang VCC dan GND-nya tertukar: cek sablon '
      'dulu.'],
     ['Serial <code>btn</code> sambil menekan tiap tombol, bandingkan dengan tabel tegangan di bawah.',
      'Kalau satu tombol tidak berubah dari ±3124 mV: cek solderan kaki tombol dan resistornya (kasus BAWAH 11/12).']),
    ('buzzer', 'Buzzer', 'PCB utama', d_buzzer,
     'Pin ESP32 tidak kuat menyalakan buzzer langsung, jadi lewat transistor S8050. R4 menahan GPIO12 tetap LOW saat '
     'ESP32 baru nyala (syarat boot).',
     ['Q1 dilihat dari sisi rata, kaki kiri ke kanan: <b>E, B, C</b> (= pad 1, 2, 3).',
      'Q1 kaki 3 (C, ke buzzer −) jalurnya hanya di sisi atas: <b>solder dari atas</b>. Kaki 1 dan 2 dari bawah.',
      'Buzzer aktif: kaki panjang / tanda + ke +5V.'],
     ['Serial <code>beep</code>: buzzer bunyi sebentar.']),
    ('kabel', 'Kabel sensor J5 ke J1', 'kabel JST XH 8 pin', d_kabel,
     'J5 (PCB utama) dan J1 (PCB sensor) sama-sama JST XH 8 pin dengan urutan sama, disambung kabel lurus: pin 1 ke '
     'pin 1 sampai pin 8 ke pin 8. Pin 1–3 daya, pin 4–8 sinyal mux.',
     ['Pin 4–7 urutannya terbalik dari nama (MUX_S3 dulu). Ikuti nomor pin, bukan nama.',
      'Crimp 2 housing XH 8 + 16 terminal, kabel yang sama masuk pin 1 di kedua ujung.'],
     ['Tes sambung tiap jalur ujung ke ujung, dan pastikan pin 1 (+5V) tidak tersambung ke pin 2 (+3V3).']),
    ('sensor', 'PCB sensor', 'sudah disolder', d_sensor,
     'Tiap sensor: LED IR (kaki 1–2) selalu nyala lewat R 220 Ω, fototransistor (kaki 3–4) ditarik ke +3V3 lewat 12k. '
     'Titik antara 12k dan kaki 3 = keluaran S1–S12 ke mux. Mux CD74HC4067 memilih satu sensor lewat S0–S3, hasilnya '
     'dibaca di COM (GPIO36).',
     ['Pull-up sensor terpasang 12k (KiCad 10k). Mux: E̅ ke GND, VCC +3V3 + C 100 nF, I0/I1/I14/I15 kosong.',
      'LED IR tidak kelihatan mata: cek nyala lewat kamera HP.'],
     ['Serial <code>raw</code>: 12 angka berubah saat sensor digeser dari putih ke garis hitam.',
      'OLED menampilkan 12 bar sensor. Sensor yang diam terus: cek LED (kamera HP) dan solderan kaki 3.']),
]


def page():
    css = open(os.path.join(HERE, 'gaya.css'), encoding='utf-8').read()
    toc = ''.join(f'<li><a href="#{sid}"><span>{i + 1}</span>{esc(t)}</a></li>' for i, (sid, t, *_) in enumerate(STEPS))
    steps = []
    for i, (sid, title, board, fn, cap, notes, cek) in enumerate(STEPS):
        extra = ''
        if sid == 'ui':
            extra = '<p class="cek-h">Tegangan BTN tiap tombol, kiri ke kanan (pull-up 10k)</p>' + t_btn()
        if sid == 'sensor':
            extra = '<p class="cek-h">Sensor ke kanal mux</p>' + t_mux()
        steps.append(f'''<section class="step" id="{sid}">
  <div class="step-head">
    <span class="num">{i + 1}</span>
    <div class="step-title"><h2>{esc(title)}</h2><span class="board">{esc(board)}</span></div>
    <label class="done-lbl" for="done-{sid}"><input type="checkbox" class="done" id="done-{sid}"> Sudah dirakit</label>
  </div>
  <figure><div class="scroll">{fn()}</div><figcaption>{cap}</figcaption></figure>
  <ul class="notes">{''.join(f'<li>{n}</li>' for n in notes)}</ul>
  <p class="cek-h">Cek sebelum lanjut</p>
  <ol class="cek">{''.join(f'<li>{c}</li>' for c in cek)}</ol>
  {extra}
</section>''')
    legend = [('bat', 'VBAT 7,4 V (baterai)'), ('v5', '+5V'), ('v33', '+3V3'), ('gnd', 'GND'), ('sig', 'sinyal ESP32'),
              ('i2c', 'I2C (SDA, SCL)'), ('mot', 'kabel motor'), ('led', 'jalur LED sensor')]
    leg = ''.join(f'<li><span class="sw s-{c}"></span>{esc(t)}</li>' for c, t in legend)
    return f'''<title>Wiring Line Tracer Micro</title>
<meta name="claude:search" content="Panduan wiring perakitan robot line follower LFM X1: baterai 2S dengan BMS dan charger, PCB utama ESP32, driver TB6612, board interface OLED dan 5 tombol, buzzer, kabel ke PCB sensor 12 QRE1113 dengan mux. Tiap blok punya gambar kabel bernomor pin, catatan, daftar cek multimeter, dan centang sudah dirakit. Mirip lembar wiring diagram bengkel atau skematik perakitan.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Semi+Condensed:wght@600;700&family=JetBrains+Mono:wght@500&display=swap">
<style>{css}</style>
<main>
  <header class="top">
    <div>
      <h1>Wiring LFM X1</h1>
      <p class="lead">Urutan merakit dan menyambung kabel, dari baterai sampai sensor, sesuai PCB yang sudah dicetak
        (PCB utama tanpa PTH, board interface rev B, PCB sensor rev D). Nilai resistor yang tertulis = yang
        terpasang. Kerjakan blok 1 dulu, lakukan cek multimeternya, centang <b>Sudah dirakit</b>, lalu lanjut.
        Versi 12/12/2026.</p>
    </div>
    <div class="progress"><span id="prog-text">0 dari {len(STEPS)} blok dirakit</span><div class="bar"><i id="prog-bar"></i></div></div>
    <ol class="toc" id="toc">{toc}<li><a href="#pin"><span>P</span>Tabel pin ESP32</a></li></ol>
    <div class="grid2">
      <div class="panel"><h3>Warna kabel</h3><ul class="legend">{leg}</ul></div>
      <div class="panel tip"><h3>Cara baca</h3>
        <p>Kotak bulat berwarna (misal <b>+3V3</b>) = nama jalur: nama sama berarti tersambung di PCB. Simbol garis
        bertingkat = GND. Tanda X = pin kosong. Garis yang terputus di persilangan = melompat, tidak tersambung. Di HP,
        gambar bisa digeser ke samping.</p></div>
    </div>
  </header>
  <section class="step" id="besar">
    <div class="step-head"><div class="step-title"><h2>Gambaran besar</h2><span class="board">robot utuh</span></div></div>
    <figure><div class="scroll">{d_besar()}</div>
      <figcaption>Listrik dari baterai lewat BMS dan saklar menjadi VBAT: langsung ke driver motor, diturunkan MP1584
      jadi 5 V untuk ESP32 dan LED sensor, dan dibaca ESP32 lewat R1/R2. ESP32 jadi pusat: 7 jalur ke TB6612, 4 jalur
      encoder, I2C + tombol ke board interface lewat J6, dan kabel 8 jalur ke PCB sensor lewat J5.</figcaption></figure>
  </section>
  {''.join(steps)}
  <section class="step" id="pin">
    <div class="step-head"><span class="num">P</span><div class="step-title"><h2>Tabel pin ESP32</h2>
      <span class="board">sama dengan firmware Pins.h</span></div></div>
    <p class="notes" style="padding:0;list-style:none">Dilihat dari atas dengan USB di bawah: kaki 1–15 di sisi kiri
      (EN paling atas), kaki 16–30 di sisi kanan (GPIO23 paling atas). Kaki 1 EN, 18 TX0, 19 RX0 tidak dipakai.</p>
    {t_pins()}
  </section>
</main>
<script>
{{
  const KEY = "lfm-wiring-rakit";
  let done = {{}};
  try {{ done = JSON.parse(localStorage.getItem(KEY) || "{{}}") || {{}}; }} catch (e) {{ done = {{}}; }}
  const boxes = Array.from(document.querySelectorAll("input.done"));
  const update = () => {{
    let n = 0;
    boxes.forEach(cb => {{
      const sid = cb.id.replace("done-", "");
      const link = document.querySelector('#toc a[href="#' + sid + '"]');
      if (cb.checked) n++;
      document.getElementById(sid)?.classList.toggle("is-done", cb.checked);
      link?.classList.toggle("is-done", cb.checked);
    }});
    document.getElementById("prog-text").textContent = n + " dari " + boxes.length + " blok dirakit";
    document.getElementById("prog-bar").style.width = (100 * n / boxes.length) + "%";
  }};
  boxes.forEach(cb => {{
    cb.checked = !!done[cb.id];
    cb.addEventListener("change", () => {{
      done[cb.id] = cb.checked;
      try {{ localStorage.setItem(KEY, JSON.stringify(done)); }} catch (e) {{}}
      update();
    }});
  }});
  update();
}}
</script>
'''


if __name__ == '__main__':
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(page())
    print('ditulis', os.path.normpath(OUT))
