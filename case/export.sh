#!/usr/bin/env bash
# Export every part as a print-ready STL into ./stl (needs OpenSCAD).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p stl
parts=()
for c in 1 2 3 4; do for d in 1 2 3 4 5; do parts+=("cab_${c}_${d}"); done; done
parts+=(back_1 back_2 back_3 back_4 peg grille_panel dial_plate bezel knob knob_ring nameplate foot screen_clamp)
rm -f stl/*.stl
# Several at once: each cabinet piece takes about a minute.
printf '%s\n' "${parts[@]}" | xargs -P "$(nproc)" -I{} \
    openscad -q -D 'part="{}"' -D print_ready=true -o stl/{}.stl musicbox_case.scad "$@"
ls stl
