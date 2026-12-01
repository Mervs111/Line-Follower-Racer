"""Bangun pratinjau menu OLED LFM X1 untuk browser.

Mengompilasi firmware/src/Ui.cpp + Routes.cpp + lib LineFollower/LfRoute.cpp + U8g2 (dari .pio/libdeps, jadi
`pio run` harus pernah jalan) bersama robot tiruan pratinjau.cpp ke WebAssembly memakai zig, lalu menyisipkannya
ke halaman.html -> oled-pratinjau.html (satu berkas, bisa dibuka langsung di browser). gambar.mjs (Node.js)
menjalankan skenario.json dan menyimpan tiap layar ke gambar/*.png + galeri halaman.

Pakai:  python -m pip install ziglang      (sekali)
        python simulasi/oled-pratinjau/bangun.py
"""
import base64
import concurrent.futures
import shutil
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FW = ROOT / "firmware"
U8G2 = FW / ".pio" / "libdeps" / "x1" / "U8g2" / "src"
BUILD = HERE / "build"

FLAGS = ["-target", "wasm32-wasi", "-Os", "-DARDUINO=10819", "-DU8X8_NO_HW_SPI",
         "-I", str(HERE / "shim"), "-I", str(FW / "lib" / "LineFollower" / "src"), "-I", str(FW / "src"),
         "-I", str(U8G2), "-I", str(U8G2 / "clib")]
CXX = ["-std=gnu++17", "-fno-exceptions", "-fno-rtti", "-Wno-c++11-narrowing"]
CPP_SOURCES = [HERE / "pratinjau.cpp", FW / "src" / "Ui.cpp", FW / "src" / "Routes.cpp",
               FW / "lib" / "LineFollower" / "src" / "LfRoute.cpp"]


def zig(*args, cwd=None):
    cmd = [sys.executable, "-m", "ziglang", *map(str, args)]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout + r.stderr)
        sys.exit(f"gagal: {' '.join(cmd[:6])} ...")
    if r.stderr.strip():
        print(r.stderr)


def main():
    if not U8G2.exists():
        sys.exit(f"U8g2 tidak ada di {U8G2}: jalankan `pio run` di folder firmware dulu")
    BUILD.mkdir(exist_ok=True)
    (BUILD / "c").mkdir(exist_ok=True)
    (BUILD / "cpp").mkdir(exist_ok=True)

    # zig -c hanya menghasilkan satu objek per panggilan: tiap berkas dikompilasi sendiri, paralel
    c_files = [f for f in sorted((U8G2 / "clib").glob("*.c")) if not (BUILD / "c" / (f.stem + ".o")).exists()]
    jobs = [("cc", "-c", *FLAGS, f, "-o", BUILD / "c" / (f.stem + ".o")) for f in c_files]
    if c_files:
        print(f"kompilasi U8g2 ({len(c_files)} berkas C, sekali saja) ...")
    print("kompilasi Ui.cpp, Routes.cpp, LfRoute.cpp, pratinjau.cpp ...")
    jobs += [("c++", "-c", *FLAGS, *CXX, f, "-o", BUILD / "cpp" / (f.stem + ".o")) for f in CPP_SOURCES]
    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        list(ex.map(lambda a: zig(*a), jobs))

    wasm = BUILD / "oled.wasm"
    objs = sorted((BUILD / "c").glob("*.o")) + sorted((BUILD / "cpp").glob("*.o"))
    zig("c++", "-target", "wasm32-wasi", "-Os", "-mexec-model=reactor", "-s", "-o", wasm, *objs)
    print(f"{wasm.name}: {wasm.stat().st_size / 1024:.0f} KB")

    node = shutil.which("node") or r"C:\Program Files\nodejs\node.exe"
    r = subprocess.run([node, str(HERE / "gambar.mjs")], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("gambar.mjs gagal:\n" + r.stdout + r.stderr)
    print(f"gambar/: {len(r.stdout.split())} layar")

    page = (HERE / "halaman.html").read_text(encoding="utf8")
    b64 = base64.b64encode(wasm.read_bytes()).decode()
    galeri = (BUILD / "galeri.json").read_text(encoding="utf8")
    page = page.replace("__WASM_BASE64__", b64).replace("__GALERI__", galeri)
    out = HERE / "oled-pratinjau.html"
    out.write_text(page, encoding="utf8", newline="\n")
    print(f"tulis {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
