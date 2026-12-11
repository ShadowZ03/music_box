#!/usr/bin/env bash
# Export every part as a print-ready STL into ./stl (needs OpenSCAD).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p stl
parts=(cabinet_front_left cabinet_front_right cabinet_rear_left cabinet_rear_right back_left back_right grille_panel dial_plate bezel
       knob knob_ring nameplate foot screen_clamp)
for p in "${parts[@]}"; do
    echo "==> $p"
    openscad -q -D "part=\"$p\"" -D print_ready=true -o "stl/$p.stl" musicbox_case.scad "$@"
done
