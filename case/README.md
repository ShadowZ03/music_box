# Case: 1950s tabletop radio

A parametric OpenSCAD model (`musicbox_case.scad`) sized for a **Prusa MINI+**
(180 × 180 × 180 mm bed). The cabinet is about **300 × 170 × 110 mm**. It is cut
into **4 pieces** (left/right, each with a front and a rear section) so that
**no print takes longer than about 9 hours**. A lip on each front section slides
into its rear section for alignment, and everything is glued and screwed together.

> **Version 0.1 draft.** Sizes marked `MEASURE` in the `.scad` file are placeholders.
> Measure your screen, speakers, jack and USB-C extension, update the values, and
> re-export before printing the big parts. **Print `dial_plate` first** as a cheap
> fit test for the screen window and knob holes.

![Exploded view](renders/exploded.png)

## Parts

Print times were measured by slicing each STL in PrusaSlicer with the stock
**Original Prusa MINI & MINI+ / 0.20mm QUALITY / Prusament PLA** profile
(2 perimeters, 15 % gyroid infill). Wood-fill or silk filament may print a bit slower.

| STL | Qty | Filament | Time each | Print notes (all support-free) |
|---|---|---|---|---|
| `cabinet_front_left` | 1 | Wood PLA (or PLA, then stain) | 8 h 41 m | Front face down on the smooth sheet. 5 mm brim |
| `cabinet_front_right` | 1 | Wood PLA | 8 h 03 m | Front face down. 5 mm brim |
| `cabinet_rear_left` / `cabinet_rear_right` | 1 each | Wood PLA | 6 h 42 m | Cut face down (as exported). 5 mm brim |
| `back_left` / `back_right` | 1 each | Wood PLA | 3 h 50 m | Outside face down |
| `grille_panel` | 1 | Gold silk PLA | 1 h 52 m | Back face down |
| `dial_plate` | 1 | Cream / ivory PLA | 1 h 24 m | Already flipped: front face down for a smooth face |
| `bezel` | 1 | Gold silk PLA | 20 m | |
| `nameplate` | 1 | Gold silk PLA | 12 m | Change `name_text` to your kid's name. Paint the letters, or swap filament at the text layer |
| `knob` | 2 | Dark brown PLA | 27 m | |
| `knob_ring` | 2 | Gold silk PLA | 3 m | |
| `foot` | 4 | Dark brown PLA | 11 m | Glue under the corners |
| `screen_clamp` | 4 | Any | 3 m | |

The total is about **43 hours** of printing and roughly **580 g** of filament, about
500 g of it wood-coloured (one 1 kg spool is plenty).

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
2. Glue each front section to its rear section: the lip slides inside, so use epoxy or CA glue around it and tape the pieces while it sets. Then glue the left and right halves together and fit 5 × M3 × 16 screws through the joining posts from the left half.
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

- **Left knob:** power. Wiring a panel button to the PiSugar's power button needs
  checking on the real board. Until then the left knob can be decoration.
- **Volume knob:** a KY-040 encoder needs a few lines of code in the app (not done yet).
