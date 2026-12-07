#!/bin/sh
# Slice all printable parts on one plate with PrusaSlicer CLI -> .3mf project + G-code (time/filament estimate)
cd "$(dirname "$0")/../export"
PS="/c/Program Files/Prusa3D/PrusaSlicer/prusa-slicer-console.exe"
"$PS" --export-3mf --merge \
  --bed-shape 0x0,250x0,250x210,0x210 --max-print-height 220 \
  --nozzle-diameter 0.4 --filament-diameter 1.75 --filament-type PLA \
  --temperature 215 --bed-temperature 60 \
  --layer-height 0.2 --first-layer-height 0.2 --perimeters 4 \
  --top-solid-layers 5 --bottom-solid-layers 4 \
  --fill-density 30% --fill-pattern gyroid --brim-width 0 \
  -o skyhook_plate.3mf \
  skyhook_spine.stl skyhook_collar_wine_32mm.stl skyhook_collar_soda_27mm.stl
"$PS" --export-gcode --merge \
  --bed-shape 0x0,250x0,250x210,0x210 --max-print-height 220 \
  --nozzle-diameter 0.4 --filament-diameter 1.75 --filament-type PLA \
  --temperature 215 --bed-temperature 60 \
  --layer-height 0.2 --first-layer-height 0.2 --perimeters 4 \
  --top-solid-layers 5 --bottom-solid-layers 4 \
  --fill-density 30% --fill-pattern gyroid --brim-width 0 \
  -o skyhook_plate.gcode \
  skyhook_spine.stl skyhook_collar_wine_32mm.stl skyhook_collar_soda_27mm.stl
grep -E "estimated printing time|filament used \[g\]|filament used \[mm\]" skyhook_plate.gcode
