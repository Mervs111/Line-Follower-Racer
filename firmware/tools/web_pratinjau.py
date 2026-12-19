"""Pratinjau halaman kontrol robot (firmware/src/WebPage.h) TANPA robot: server tiruan di laptop.

Halaman yang dikirim sama persis dengan yang ada di firmware (diambil dari WebPage.h). Alamat /i /s /e /c /d /x dijawab
robot tiruan sederhana: sensor bergerak, kalibrasi 3 s, rute 6 indeks (1,4 s per indeks), ikut garis sampai STOP,
kemudi manual, PID/kecepatan, log konsol. Bentuk JSON-nya mengikuti WebUi.cpp; kalau WebUi.cpp berubah, samakan.

Pakai:  python firmware/tools/web_pratinjau.py [port]     lalu buka http://localhost:8080
"""
import json
import math
import pathlib
import re
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
PAGE_H = HERE.parent / "src" / "WebPage.h"
ROUTES = ["Contoh: lurus-kiri-kanan", "Rute terpendek grid (BFS)"]
RLEN = [6, 9]
# min/max kalibrasi tiruan = angka mentah robot asli 14/12 (putih / hitam, foto user); S10 sengaja lemah
CMIN = [621, 42, 5, 47, 629, 50, 64, 50, 45, 2293, 75, 42]
CMAX = [4049, 4094, 3346, 3233, 4053, 4074, 3900, 3850, 3700, 3090, 3800, 3880]
CMIN0, CMAX0 = list(CMIN), list(CMAX)
N = 12

lock = threading.Lock()
t0 = time.time()
log = []  # potongan teks
log_total = 0
s = dict(mode="idle", cal=1, kp=0.070, kd=3.5, spd=120, acc=800, rem=70, blk=1, rt=0, btn=0, enc=[0.0, 0.0],
         drive=(0, 0), drive_until=0.0, mode_t=0.0, cal_dur=3.0, route_n=6, res=None, th=500, nf=150, sar=10, zon=15, cpr=840, roda=36.0, jarakban=98.0, trim=0.0,
         inv=[1, 0, 0, 1], et=None, cek=None)


def page():
    src = PAGE_H.read_text(encoding="utf-8")
    m = re.search(r'R"lfm\((.*)\)lfm"', src, re.S)
    return m.group(1).encode("utf-8")


def out(text):
    global log_total
    log.append(text)
    log_total += len(text.encode("utf-8"))


def now():
    return time.time() - t0


def step():
    """Majukan robot tiruan (dipanggil tiap permintaan)."""
    t = now()
    if s["mode"] == "calib" and t - s["mode_t"] >= s["cal_dur"] and s.get("part"):
        # tiruan kalibrasi sebagian (cal 1-6): hanya sensor di rentang yang berubah, sisanya tetap
        a, b = s["part"]
        s["mode"] = "idle"
        if not s["cal"] and not s.get("have"):
            CMIN[:], CMAX[:] = [0] * N, [0] * N
        s["have"] = True
        for i in range(a - 1, b):
            CMIN[i], CMAX[i] = CMIN0[i], s["black"] if s.get("cw") else CMAX0[i]
        bad = [i for i in range(N) if CMAX[i] - CMIN[i] < 100]
        s["cal"] = int(len(bad) <= 2 and 5 not in bad and 6 not in bad)
        out(f"Kalibrasi {'putih ' if s.get('cw') else ''}S{a}-S{b} berhasil, disimpan ke NVS" +
            (f" (hitam dianggap {s['black']})" if s.get("cw") else "") + "." +
            (" Bagian lain belum/gagal:" + "".join(f" S{i + 1}" for i in bad) + "." if bad else "") +
            (" Robot bisa jalan.\n" if s["cal"] else " Robot belum bisa jalan.\n"))
    if s["mode"] == "calib" and t - s["mode_t"] >= s["cal_dur"]:
        s["mode"], s["cal"], s["have"] = "idle", 1, True
        if s.get("cw"):  # tiruan meniru library: putih = CMIN, hitam = angka dari halaman, S10 terlalu gelap kalau < 500
            CMAX[:] = [s["black"]] * N
            bad = [i for i in range(N) if CMAX[i] - CMIN0[i] < 500]
            CMIN[:] = [0 if i in bad else CMIN0[i] for i in range(N)]
            for i in bad:
                CMAX[i] = 0
            if bad:
                out("Kalibrasi putih GAGAL di" + "".join(f" S{i + 1} (terlalu gelap)" for i in bad) +
                    ": sensor itu tidak dipakai, robot tetap bisa jalan.\n")
            else:
                out(f"Kalibrasi putih berhasil, disimpan ke NVS (hitam dianggap {s['black']})\n")
        else:
            out("Kalibrasi berhasil, disimpan ke NVS\n")
    if s["mode"] == "route":
        idx = int((t - s["mode_t"]) / 1.4) + 1
        if idx > s["route_n"]:
            ms = int((t - s["mode_t"]) * 1000)
            s["mode"] = "idle"
            s["res"] = dict(t=ms, i=s["route_n"], n=s["route_n"], msg="Selesai")
            out(f"Selesai, {ms / 1000:.2f} s, indeks {s['route_n']}/{s['route_n']}\n")
    if s["cek"] and t >= s["cek"]:  # hasil tiruan: S1 = S5 dan S2 = S6 seperti jalur MUX_S2 mati
        s["cek"] = None
        for i in range(N):
            b = CMAX0[i] - CMIN0[i]
            out(f"  S{i + 1:<2d} putih {CMIN0[i]:4d}  hitam {CMAX0[i]:4d}  beda {b:4d}  {'OK' if b >= 1000 else 'LEMAH'}\n")
        out("  KEMBAR: S1 = S5, S2 = S6. Cek GND kabel sensor (kaki 12 IC mux harus 0 V), lalu jalur MUX_S2 "
            "(kaki 14 IC mux)\ncek sensor selesai: ADA MASALAH\n")
    if s["mode"] == "motor" and t > s["drive_until"]:
        s["mode"], s["drive"] = "idle", (0, 0)
    if s["mode"] in ("motor", "route", "follow"):
        l, r = s["drive"] if s["mode"] == "motor" else (s["spd"], s["spd"])
        s["enc"][0] += l * 0.4
        s["enc"][1] += r * 0.4


def sensors(t):
    c = 9 * math.sin(t * 1.3) + 4 * math.sin(t * 3.1)  # tengah garis (mm), + = kanan
    xs = [-41.4, -35.3, -28.0, -20.2, -12.2, -4.25, 4.25, 12.2, 20.2, 28.0, 35.3, 41.4]
    v = []
    for x in xs:
        cover = 0.5 * (math.erf((x - (c - 10)) / 4.2) - math.erf((x - (c + 10)) / 4.2))
        v.append(max(0, min(1000, int(cover * 1000))))
    raw = [260 + k * 284 // 100 for k in v]
    tot = sum(v)
    pos = int(sum(vi * x for vi, x in zip(v, xs)) / tot / 41.4 * 1000) if tot else 1000
    return v, raw, pos, tot > 0, v[0] + v[1] + v[2] > 900, v[9] + v[10] + v[11] > 900


def status(q):
    step()
    t = now()
    v, raw, pos, line, bl, br = sensors(t)
    mm = (s["enc"][0] + s["enc"][1]) / 2 * 0.0785
    d = {"m": s["mode"], "up": int(t * 1000), "bat": 7620, "low": 0, "cal": s["cal"], "s": v, "pos": pos,
         "line": int(line), "bl": int(bl), "br": int(br), "el": int(s["enc"][0]), "er": int(s["enc"][1]),
         "mm": round(mm, 1), "deg": round((s["enc"][1] - s["enc"][0]) * 0.0785 / 98 * 57.3, 1),
         "kp": s["kp"], "kd": s["kd"], "spd": s["spd"], "acc": s["acc"], "rem": s["rem"], "blk": s["blk"], "rt": s["rt"],
         "wf": {"st": "Hotspot", "ap": "LFM-X1", "apip": "192.168.4.1", "apn": 1, "ssid": "", "ip": "-", "rssi": 0},
         "btn": s["btn"], "oled": 0}
    if s["mode"] == "calib":
        d.update(ct=int((t - s["mode_t"]) * 1000), cd=int(s["cal_dur"] * 1000), cw=int(s.get("cw", 0)))
    if s["mode"] == "route":
        d.update(ri=min(s["route_n"], int((t - s["mode_t"]) / 1.4) + 1), rn=s["route_n"],
                 rms=int((t - s["mode_t"]) * 1000))
    if s["res"]:
        d["res"] = s["res"]
    if s.get("ad") is not None:
        d.update(ad=s["ad"], adt=["S1 gelap di luar garis: cek lantai, bayangan, atau sensornya",
                                   "sudah disesuaikan dengan lantai dan cahaya sekarang"][s["ad"]])
    if s["mode"] in ("idle", "motor"):
        d["bmv"] = 3108
        if q.get("raw") == ["1"]:
            d["r"] = raw
    if s.get("mux", -1) >= 0 and s["mode"] == "idle":
        c = s["mux"]
        d.update(mx=c, mv=raw[c - 2] if 2 <= c <= 13 else 1800)
    if q.get("cal") == ["1"]:
        ada = s["cal"] or s.get("have")
        d.update(cmin=CMIN if ada else [0] * N, cmax=CMAX if ada else [4095] * N)
    d.update(th=s["th"], nf=s["nf"], sar=s["sar"], zon=s["zon"])
    if q.get("enc") == ["1"]:
        d["et"] = enc_test()
        d["mc"] = {"cpr": s["cpr"], "d": s["roda"], "tr": s["jarakban"], "tm": s["trim"],
                   "k": round(math.pi * s["roda"] / s["cpr"], 4), "inv": s["inv"]}
    text = "".join(log).encode("utf-8")
    n = int(q.get("n", ["-1"])[0])
    start = 0 if n < 0 or n > log_total else n
    chunk = text[start:start + 2000]
    d.update(lg=chunk.decode("utf-8", "ignore"), ln=start + len(chunk), more=int(start + len(chunk) < log_total))
    return d


def enc_test():
    """Uji encoder tiruan: roda berputar sendiri, encoder KIRI sengaja hanya kanal A yang hidup."""
    n = int((now() - s["et"]) * 40) if s["et"] is not None else 0
    w = [dict(n=n % 2, a=n % 2, b=1, ga=n, gb=0, v=3, t="kanal B mati (GPIO14): cek solder/via/kabel"),
         dict(n=n * 2, a=n % 2, b=(n + 1) // 2 % 2, ga=n, gb=n - n // 40, v=1, t="baik")]
    if n <= 4:
        for x in w:
            x.update(v=0, t="belum ada pulsa. Kalau roda sudah diputar: cek daya encoder (VCC/GND), kabel, magnet")
    return {"on": int(s["et"] is not None), "w": w}


def print_motor():
    out(f"cpr {s['cpr']} | roda {s['roda']:.2f} mm | jarakban {s['jarakban']:.2f} mm\n")


def command(line):
    out(f"> {line}\n")
    w = line.split()
    c = w[0]
    if c == "cal":  # cal [putih] 1-6 ...: rentang sensor dikeluarkan dulu dari daftar kata
        part = next((x for x in w[1:] if re.fullmatch(r"\d+-\d+", x)), None)
        s["part"] = tuple(int(x) for x in part.split("-")) if part else None
        w = [x for x in w if x != part]
    if c == "enc" and w[1:2] == ["pin"]:
        sub = w[2] if len(w) > 2 else ""
        s["et"] = None if sub == "off" or (sub == "" and s["et"] is not None) else now()
    elif c in ("ambang", "derau"):
        if len(w) > 1:
            s["th" if c == "ambang" else "nf"] = int(w[1])
        out(f"ambang {s['th']} | derau {s['nf']}\n")
    elif c in ("saring", "zona"):
        if len(w) > 1:
            s[c[:3]] = int(w[1])
        out(f"saring D {s['sar']} ms | zona mati {s['zon']} (0 = mati)\n")
    elif c in ("cpr", "roda", "jarakban", "trim"):
        if len(w) > 1:
            s[c] = int(w[1]) if c == "cpr" else float(w[1])
        print_motor()
    elif c == "motor":
        print_motor()
    elif c == "balik" and len(w) > 2:
        k = (2 if w[1] == "enc" else 0) + (w[2] == "kanan")
        s["inv"][k] ^= 1
        print_motor()
    elif c == "cek":
        s["cek"] = now() + (float(w[2]) if len(w) > 2 else 8)
        out("cek sensor 8 detik: garis searah robot, geser robot kiri-kanan sampai S1..S12 semua lewat garis...\n")
    elif c == "help":
        out("--- (pratinjau) perintah sama dengan serial: info, m, stop, cal, kp, kd, spd, acc, simpan, jalan, rute ...\n")
    elif c == "cal" and len(w) > 1 and w[1] == "putih":
        s.update(mode="calib", mode_t=now(), cal_dur=int(w[2]) / 1000 if len(w) > 2 else 2.0, cw=1,
                 black=int(w[3]) if len(w) > 3 else 3200)
        out(f"kalibrasi putih {int(s['cal_dur'] * 1000)} ms, robot jangan digeser...\n")
    elif c == "cal":
        s["cw"] = 0
        s.update(mode="calib", mode_t=now(), cal_dur=int(w[1]) / 1000 if len(w) > 1 else 10.0)
        out(f"kalibrasi {int(s['cal_dur'] * 1000)} ms{' (robot berayun)' if 'putar' in w else ', geser robot melintasi garis'}...\n")
    elif c == "mux":
        s["mux"] = -1 if len(w) < 2 or w[1] == "off" else max(0, min(15, int(w[1])))
        out("uji mux selesai\n" if s["mux"] < 0 else f"mux kanal {s['mux']}\n")
    elif c == "rute" and len(w) > 2 and w[1] == "pilih":
        s["rt"] = int(w[2]) - 1
        out(f"rute dipilih + disimpan: {w[2]}. {ROUTES[s['rt']]}\n")
    elif c == "rute" and len(w) > 1:
        s.update(mode="route", mode_t=now(), route_n=6, ad=0)  # contoh penyesuaian sensor yang gagal
        out(f"Rute {w[1]} \"{ROUTES[int(w[1]) - 1]}\", 6 indeks:\n")
    elif c == "jalan":
        out(f"kp {s['kp']:.3f}  kd {s['kd']:.1f}  spd {s['spd']}  acc {s['acc']} mm/s2\n")
        s.update(mode="follow", mode_t=now(), ad=1)
        out("Sensor: sudah disesuaikan dengan lantai dan cahaya sekarang\n")
    elif c in ("kp", "kd", "spd", "acc", "rem") and len(w) > 1:
        s[c] = float(w[1]) if c in ("kp", "kd") else int(float(w[1]))
        out(f"kp {s['kp']:.3f}  kd {s['kd']:.1f}  spd {s['spd']}  acc {s['acc']} mm/s2 (simpan = tulis ke NVS)\n")
    elif c == "warna" and len(w) > 1:
        s["blk"] = int(w[1] != "putih")
        out("garis hitam\n" if s["blk"] else "garis putih\n")
    elif c == "simpan":
        out("pengaturan disimpan\n")
    elif c == "m" and len(w) > 2:
        ms = int(w[3]) if len(w) > 3 else 1500
        s.update(mode="motor", drive=(int(w[1]), int(w[2])), drive_until=now() + ms / 1000)
        out(f"motor kiri {w[1]} kanan {w[2]}\n")
    elif c == "tombol":
        if len(w) > 1:
            s["btn"] = int(w[1] != "off")
        out(f"tombol board interface {'NYALA' if s['btn'] else 'MATI'} (tombol on|off)\n")
    elif c == "enc" and w[1:] == ["0"]:
        s["enc"] = [0.0, 0.0]
        out("encoder direset\n")
    elif c == "beep":
        pass
    elif c == "info":
        out("LFM X1 firmware 0.1.0 (pratinjau), kalibrasi ada, baterai 7.62 V, tombol mati, OLED tidak ada\n")
    else:
        out(f"(pratinjau: \"{c}\" tidak ditiru)\n")


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def live(self):
        """Siaran sensor seperti /e di WebUi.cpp: 12 mentah, 12 nilai, posisi, tanda, ms, us per baca."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b"retry: 500\n\n")
        try:
            while True:
                with lock:
                    step()
                    t = now()
                    v, raw, pos, line, bl, br = sensors(t)
                    diam = s.get("mux", -1) >= 0
                    if s["mode"] == "calib":
                        pos, line, bl, br = 0, False, False, False
                    jeda = 0.05 if s["mode"] in ("route", "follow") else 0.03
                if not diam:
                    isi = raw + v + [pos, line + 2 * bl + 4 * br, int(t * 1000), 800]
                    self.wfile.write(("data:" + ",".join(str(int(x)) for x in isi) + "\n\n").encode())
                    self.wfile.flush()
                time.sleep(jeda)
        except OSError:
            pass  # halaman ditutup

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/e":
            return self.live()
        with lock:
            if u.path == "/":
                return self.send(page(), "text/html; charset=utf-8")
            if u.path == "/i":
                d = {"v": "0.1.0", "host": "lfm-x1", "ap": "LFM-X1", "routes": ROUTES, "rlen": RLEN}
            elif u.path == "/s":
                d = status(q)
            elif u.path == "/c":
                for line in q.get("q", [""])[0].split("\n"):
                    if line.strip():
                        command(line.strip())
                d = {"ok": 1}
            elif u.path == "/d":
                l, r = int(q.get("l", ["0"])[0]), int(q.get("r", ["0"])[0])
                ok = s["mode"] in ("idle", "motor")
                if ok and (l or r):
                    s.update(mode="motor", drive=(l, r), drive_until=now() + 0.4)
                elif ok:
                    s.update(mode="idle", drive=(0, 0))
                d = {"ok": int(ok)}
            elif u.path == "/x":
                if s["mode"] == "route":
                    ms = int((now() - s["mode_t"]) * 1000)
                    s["res"] = dict(t=ms, i=int((now() - s["mode_t"]) / 1.4), n=s["route_n"], msg="Dibatalkan")
                s["mode"] = "idle"
                out("stop (web)\n")
                d = {"ok": 1}
            else:
                self.send_response(404)
                self.end_headers()
                return
        self.send(json.dumps(d).encode("utf-8"))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    out("\nLFM X1 firmware 0.1.0 siap. Kalibrasi: ada. Tombol: mati. Ketik help.\n")
    out('Wi-Fi: hotspot "LFM-X1" (sandi lfmx1234), buka http://192.168.4.1 di laptop\n')
    print(f"Pratinjau halaman kontrol: http://localhost:{port}  (Ctrl+C = berhenti)")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    main()
