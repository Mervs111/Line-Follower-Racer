"""Bangun simulator web LFM X1 -> simulator.html (satu berkas, bisa dibuka langsung di browser / dipublish).

Langkah:
  1. kompilasi library LineFollower asli (firmware/lib/LineFollower/src) + interpreter LfProgram + hal.cpp/sim.cpp
     ke WebAssembly dengan zig (wasm32-wasi, reactor)
  2. tambahkan Asyncify (binaryen, asyncify.mjs): fungsi library yang menunggu (runIndex, forwardMm, ...) bisa
     dijeda tiap bingkai layar lalu dilanjutkan
  3. uji tanpa browser (uji.mjs): semua contoh program tiap lintasan harus lulus
  4. sisipkan dunia.js + Blockly + blok.js + wasm (base64) ke halaman.html -> simulator.html

Pakai (sekali):  python -m pip install ziglang      lalu  npm install   (di folder ini, butuh Node.js)
Bangun:          python simulasi/simulator-web/bangun.py
Jalankan ulang tiap library / RobotConfig.h / halaman / blok berubah.
"""
import base64
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIB = ROOT / "firmware" / "lib" / "LineFollower" / "src"
BUILD = HERE / "build"
NODE_MODULES = HERE / "node_modules"

SOURCES = [HERE / "sim.cpp", HERE / "hal.cpp", LIB / "LineFollower.cpp", LIB / "LfRoute.cpp", LIB / "LfEncoders.cpp",
           LIB / "LfProgram.cpp"]
FLAGS = ["-target", "wasm32-wasi", "-O2", "-std=gnu++17", "-fno-exceptions", "-fno-rtti", "-Wall", "-Wextra",
         "-I", str(HERE / "shim"), "-I", str(LIB), "-I", str(HERE)]


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout + r.stderr)
        sys.exit(f"gagal: {' '.join(map(str, cmd[:5]))} ...")
    return r


def zig(*args):
    r = run([sys.executable, "-m", "ziglang", *args])
    if r.stderr.strip():
        print(r.stderr)  # peringatan kompilasi (harus kosong)
        return False
    return True


def node():
    return shutil.which("node") or r"C:\Program Files\nodejs\node.exe"


def main():
    if not (NODE_MODULES / "blockly").exists() or not (NODE_MODULES / "binaryen").exists():
        npm = shutil.which("npm") or "npm"
        print("npm install (blockly, binaryen) ...")
        run([npm, "install", "--no-audit", "--no-fund"], cwd=HERE, shell=os.name == "nt")
    BUILD.mkdir(exist_ok=True)

    print("kompilasi library + simulator ke WebAssembly ...")
    jobs = [("c++", "-c", *FLAGS, f, "-o", BUILD / (f.stem + ".o")) for f in SOURCES]
    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        clean = all(ex.map(lambda a: zig(*a), jobs))
    if not clean:
        sys.exit("ada peringatan kompilasi: perbaiki dulu")
    raw = BUILD / "sim_raw.wasm"
    zig("c++", "-target", "wasm32-wasi", "-O2", "-mexec-model=reactor", "-s", "-o", raw,
        *[BUILD / (f.stem + ".o") for f in SOURCES])
    wasm = BUILD / "sim.wasm"
    run([node(), HERE / "asyncify.mjs", raw, wasm])
    print(f"{wasm.name}: {wasm.stat().st_size / 1024:.0f} KB")

    print("uji contoh program (uji.mjs) ...")
    r = subprocess.run([node(), str(HERE / "uji.mjs"), str(wasm)], capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode != 0:
        sys.exit("uji gagal: simulator.html tidak dibuat")

    def js(p):
        t = pathlib.Path(p).read_text(encoding="utf8")
        return t.replace("</script", "<\\/script")  # aman disisipkan di dalam <script>

    page = (HERE / "halaman.html").read_text(encoding="utf8")
    parts = {
        "__WASM_BASE64__": base64.b64encode(wasm.read_bytes()).decode(),
        "/*__DUNIA__*/": js(HERE / "dunia.js"),
        "/*__BLOCKLY__*/": js(NODE_MODULES / "blockly" / "blockly_compressed.js"),
        "/*__BLOCKLY_MSG__*/": js(NODE_MODULES / "blockly" / "msg" / "id.js"),
        "/*__BLOK__*/": js(HERE / "blok.js"),
    }
    for k, v in parts.items():
        if k not in page:
            sys.exit(f"penanda {k} tidak ada di halaman.html")
        page = page.replace(k, v)
    out = HERE / "simulator.html"
    out.write_text(page, encoding="utf8", newline="\n")
    print(f"tulis {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
