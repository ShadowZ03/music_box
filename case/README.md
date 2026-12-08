# Case: 1950s tabletop radio

A parametric OpenSCAD model (`musicbox_case.scad`) sized for a **Prusa MINI+**
(180 × 180 × 180 mm bed). The cabinet is about **300 × 170 × 120 mm**. It is too
wide for the bed, so it prints as two halves that are glued and screwed together.

> **Version 0.1 draft.** Sizes marked `MEASURE` in the `.scad` file are placeholders.
> Measure your screen, speakers, jack and USB-C extension, update the values, and
> re-export before printing the big parts. **Print `dial_plate` first** as a cheap
> fit test for the screen window and knob holes.

## Parts

| STL | Qty | Filament | Print notes (all support-free) |
|---|---|---|---|
| `cabinet_left` / `cabinet_right` | 1 each | Wood PLA (or PLA, then stain) | Front face down on the smooth sheet. 3 perimeters, 15 % infill, 5 mm brim. About 10–14 h each |
| `back_left` / `back_right` | 1 each | Wood PLA | Outside face down |
| `grille_panel` | 1 | Gold silk PLA | Back face down |
| `dial_plate` | 1 | Cream / ivory PLA | Already flipped: front face down for a smooth face |
| `bezel` | 1 | Gold silk PLA | |
| `nameplate` | 1 | Gold silk PLA | Change `name_text` to your kid's name. Paint the letters, or swap filament at the text layer |
| `knob` | 2 | Dark brown PLA | |
| `knob_ring` | 2 | Gold silk PLA | |
| `foot` | 4 | Dark brown PLA | Glue under the corners |
| `screen_clamp` | 4 | Any | |

Use 0.2 mm layers for the big parts and 0.15 mm for the knobs and nameplate.

## Hardware

| Item | Qty | For |
|---|---|---|
| M3 × 16 screws | 5 | Joining the two cabinet halves (plus glue) |
| M3 × 8 screws | 18 | Back panels (8), speaker clamps (6), screen clamps (4) |
| M3 washers, large | 6 | Clamping the speaker rims |
| M2.5 screws or PiSugar's own standoffs | 4 | Pi + PiSugar stack onto the back panel |
| Speaker grille cloth, ~140 × 140 mm | 1 | Glued behind the gold grille |
| Panel-mount USB-C extension (short) | 1 | Charging port on the back |
| KY-040 rotary encoder (7 mm thread) | 1–2 | Right knob = volume. Left knob: a second encoder, a 7 mm push button, or just decoration |

All M3 screws thread straight into the printed posts (2.6 mm pilot holes). For
stronger threads, widen the holes for heat-set inserts (`screw_pilot`).

## Assembly

1. Glue the cloth behind the grille panel. Glue the grille panel into the left pocket and the nameplate onto the grille.
2. Join the halves: glue the seam (CA glue or epoxy), then fit 5 × M3 × 16 screws through the joining posts from the left half.
3. Mount the speakers behind their holes with washers and screws. Mount the headphone jack through the left side wall with its nut.
4. Glue the dial plate into the right pocket and the bezel around the window. Fit the encoders through the knob holes with their nuts, then the rings and knobs.
5. Lay the screen face-down against the window and hold it with the 4 clamps.
6. Mount the Pi + PiSugar on the right back panel's posts and the USB-C extension in its cutout. Fix the DAC and amp inside with double-sided foam tape.
7. Wire as in [`../docs/wiring.svg`](../docs/wiring.svg), then screw on both back panels.

## Changing the design

Open `musicbox_case.scad` in OpenSCAD and use the Customizer, or edit the values at
the top of the file. Set `part = "assembly"` or `"exploded"` to preview. Then run:

```bash
./export.sh
```

It writes print-ready STLs to `stl/`.

## Still to decide

![Exploded view](renders/exploded.png)

- **Left knob:** power. Wiring a panel button to the PiSugar's power button needs
  checking on the real board. Until then the left knob can be decoration.
- **Volume knob:** a KY-040 encoder needs a few lines of code in the app (not done yet).
