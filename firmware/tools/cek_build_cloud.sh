#!/usr/bin/env bash
# cek_build_cloud.sh — cek build firmware LFM X1 TANPA PlatformIO (sesi Claude cloud: registry PlatformIO dan
# downloads.arduino.cc diblokir, GitHub boleh). Memakai arduino-cli + Arduino-ESP32 core dari rilis GitHub.
# Hasil sama dengan env x1 (core 2.0.17) dan x1_terbaru (core 4.0.0); peringatan -Wall -Wextra hanya untuk
# firmware/src + library LineFollower (U8g2 dan core disaring), sama dengan build_src_flags PlatformIO.
#
#   bash firmware/tools/cek_build_cloud.sh          # core 2.0.17 (unduh ±230 MB sekali)
#   bash firmware/tools/cek_build_cloud.sh 4        # core 4.0.0  (unduh ±1,2 GB sekali, 2,1 GB terpasang)
#
# Unduhan disimpan di $LFM_BUILD (bawaan /tmp/lfm-build), dipakai ulang di jalan berikutnya. Dibuat 13/12/2026.
set -euo pipefail
CORE=${1:-2}
REPO=$(cd "$(dirname "$0")/../.." && pwd)
E=${LFM_BUILD:-/tmp/lfm-build}
GH=https://github.com
mkdir -p "$E" && cd "$E"

get() { [ -s "$2" ] || curl -sSfL -o "$2" "$1"; }

# --- alat bersama: arduino-cli, ctags tiruan (.ino kosong), indeks kosong, U8g2, pyserial (esptool)
get $GH/arduino/arduino-cli/releases/download/v1.1.1/arduino-cli_1.1.1_Linux_64bit.tar.gz cli.tgz
[ -x arduino-cli ] || tar xzf cli.tgz arduino-cli
mkdir -p fakectags && printf '#!/bin/sh\nexit 0\n' > fakectags/ctags && chmod +x fakectags/ctags
[ -d U8g2 ] || GIT_LFS_SKIP_SMUDGE=1 git -c advice.detachedHead=false clone -q --depth 1 --branch 2.35.30 https://github.com/olikraus/u8g2_arduino U8g2
python3 -c "import serial" 2>/dev/null || pip install -q pyserial

SB=$E/sb$CORE
P=$SB/hardware/espressif/esp32
# penanda .lfm-siap ditulis paling akhir: jalan yang terputus (mis. kena batas waktu) dipasang ulang dari awal,
# bukan dilewati setengah jadi (14/12: platform.local.txt hilang -> "{runtime.tools.ctags.path}/ctags")
if [ ! -f "$P/.lfm-siap" ]; then
  rm -rf "$SB/hardware"
  mkdir -p "$SB/hardware/espressif" "$SB/libraries"
  if [ "$CORE" = 2 ]; then
    get $GH/espressif/arduino-esp32/releases/download/2.0.17/esp32-2.0.17.zip core2.zip
    get $GH/espressif/crosstool-NG/releases/download/esp-2021r2-patch5/xtensa-esp32-elf-gcc8_4_0-esp-2021r2-patch5-linux-amd64.tar.gz gcc2.tgz
    get $GH/espressif/arduino-esp32/releases/download/2.0.7/esptool-v4.5.1-src.tar.gz esptool2.tgz
    unzip -q core2.zip -d "$SB/hardware/espressif" && mv "$SB/hardware/espressif/esp32-2.0.17" "$P"
    tar xzf gcc2.tgz -C "$P/tools" && tar xzf esptool2.tgz -C "$P/tools"
    printf '%s\n' 'runtime.tools.xtensa-esp32-elf-gcc.path={runtime.platform.path}/tools/xtensa-esp32-elf' \
      'runtime.tools.esptool_py.path={runtime.platform.path}/tools/esptool' > "$P/platform.local.txt"
  else
    # rilis 4.0.0 tidak punya zip core: ambil dari git, alat dari rilis (versi sesuai package_esp32_index 4.0.0)
    GIT_LFS_SKIP_SMUDGE=1 git -c advice.detachedHead=false clone -q --depth 1 --branch 4.0.0 https://github.com/espressif/arduino-esp32 "$P"
    get $GH/espressif/crosstool-NG/releases/download/esp-15.2.0_20251204/xtensa-esp-elf-15.2.0_20251204-x86_64-linux-gnu.tar.gz gcc4.tgz
    get $GH/espressif/esptool/releases/download/v5.3.1/esptool-v5.3.1-linux-amd64.tar.gz esptool4.tgz
    get $GH/espressif/esp32-arduino-lib-builder/releases/download/idf-release_v6.1/esp32-arduino-libs-idf-release_v6.1-051e4c4e-v2.zip libs4.zip
    tar xzf gcc4.tgz -C "$P/tools"
    mkdir -p "$P/tools/esptool" && tar xzf esptool4.tgz -C "$P/tools/esptool" --strip-components=1
    # hanya chip esp32 (zip berisi semua chip, ±800 MB)
    unzip -q libs4.zip -x '*/esp32s2/*' '*/esp32s3/*' '*/esp32c2/*' '*/esp32c3/*' '*/esp32c5/*' '*/esp32c6/*' \
      '*/esp32c61/*' '*/esp32h2/*' '*/esp32p4/*' -d "$P/tools"
  fi
  echo "runtime.tools.ctags.path=$E/fakectags" >> "$P/platform.local.txt"
  touch "$P/.lfm-siap"
fi
mkdir -p "$SB/libraries" "$E/data$CORE"
ln -sfn "$E/U8g2" "$SB/libraries/U8g2"
ln -sfn "$REPO/firmware/lib/LineFollower" "$SB/libraries/LineFollower"
[ -f "$E/data$CORE/package_index.json" ] || echo '{"packages":[]}' > "$E/data$CORE/package_index.json"
[ -f "$E/data$CORE/library_index.json" ] || echo '{"libraries":[]}' > "$E/data$CORE/library_index.json"
printf 'directories:\n  data: %s\n  user: %s\n  downloads: %s\n' "$E/data$CORE" "$SB" "$E/dl" > "$E/cli$CORE.yaml"

# --- sketch = salinan firmware/src (setup/loop di main.cpp, .ino kosong)
rm -rf "$E/lfm" && mkdir -p "$E/lfm" && cp "$REPO"/firmware/src/* "$E/lfm/"
echo "// kosong: setup()/loop() di main.cpp" > "$E/lfm/lfm.ino"
LOG=$E/build$CORE.log
if ./arduino-cli --config-file "$E/cli$CORE.yaml" compile -b espressif:esp32:esp32 --warnings all \
    --build-path "$E/build$CORE" "$E/lfm" > "$LOG" 2>&1; then
  echo "core $CORE: BERHASIL"
else
  echo "core $CORE: GAGAL (log lengkap: $LOG)"
fi
grep -E "warning|error" "$LOG" | grep -v "U8g2/src/clib\|/hardware/espressif\|discovery" || echo "tanpa warning di firmware"
grep -E "Sketch uses|Global variables" "$LOG" || true
