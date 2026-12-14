#!/bin/bash
# Ekspor berkas cetak PCB sensor THT: Gerber + bor, PDF hitam-putih 1:1 tanpa mirror, peta rakit, gambar.
# Jalankan dari folder repo (Git Bash) sesudah DRC dan cek_tanpa_pth_sensor.py bersih.
set -e
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; P=hardware/sensor-tht; B=$P/sensor-tht.kicad_pcb
mkdir -p $P/gerber $P/pdf-cetak $P/gambar
"$K" pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts --no-protel-ext -o $P/gerber/ $B
"$K" pcb export drill --format excellon --excellon-units mm --generate-map --map-format pdf -o $P/gerber/ $B
for L in F_Cu B_Cu; do
  "$K" pcb export pdf --mode-single --black-and-white --scale 1 --drill-shape-opt 2 --layers ${L/_/.},Edge.Cuts \
      -o $P/pdf-cetak/sensor-tht-$L.pdf $B
done
"$K" pcb export pdf --mode-single --black-and-white --scale 1 --layers F.Fab,F.SilkS,F.Mask,Edge.Cuts -o $P/pdf-cetak/peta-rakit-atas.pdf $B
"$K" pcb export pdf --mode-single --black-and-white --scale 1 --mirror --layers B.Fab,B.SilkS,B.Mask,Edge.Cuts -o $P/pdf-cetak/peta-rakit-bawah.pdf $B
"$K" sch export pdf -o $P/sensor-tht-skematik.pdf $P/sensor-tht.kicad_sch
for A in top:atas bottom:bawah; do
  "$K" pcb render --side ${A%%:*} -w 1900 --height 1150 --zoom 1.3 -o $P/gambar/sensor-tht-${A##*:}.png $B
done
