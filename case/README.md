# Case: 1950s tabletop radio

A parametric OpenSCAD model (`musicbox_case.scad`) sized for a **Prusa MINI+**
(180 × 180 × 180 mm bed). The cabinet is about **300 × 170 × 110 mm**. So that
**no print takes longer than 2 hours**, it is cut into a grid of **20 pieces**:
4 columns (left to right, `cab_1_*` … `cab_4_*`) × 5 depth slices (front to back,
`cab_*_1` … `cab_*_5`). Pads inside the walls carry **4 mm pegs** that line the
pieces up, and everything is glued. The back is 4 panels, each held by 2 screws.

> **Sized for the measured parts:** the 5" 800×480 HDMI screen (glass 120.8 × 76.2,
> red board 121.26 × 95.10), 53 mm speakers, an unthreaded 5-pin PCB headphone
> jack, a 10.1 × 8 mm USB-C extension and EC11 encoders. **Print `dial_plate` first**
> as a cheap fit test for the screen window and knob holes.

![Exploded view](renders/exploded.png)

## Parts

Print times were measured by slicing each STL in PrusaSlicer with the stock
**Original Prusa MINI & MINI+ / 0.20mm SPEED / Prusament PLA** profile
(2 perimeters, 15 % gyroid infill). Use that profile: with 0.20mm QUALITY several
cabinet pieces go over 2 hours. Wood-fill or silk filament may print a bit slower.

| STL | Qty | Filament | Time each | Print notes (all support-free) |
|---|---|---|---|---|
| `cab_1_1`, `cab_4_1` (front, outer columns) | 1 each | Wood PLA (or PLA, then stain) | 1 h 47 m – 1 h 51 m | Front face down, as exported |
| `cab_2_1`, `cab_3_1` (front, middle columns) | 1 each | Wood PLA | 1 h 41 m – 1 h 44 m | Front face down |
| `cab_1_2` … `cab_1_5`, `cab_4_2` … `cab_4_5` (outer columns) | 1 each | Wood PLA | 1 h 52 m – 1 h 57 m | Front side down, as exported. `cab_1_3` holds the jack |
| `cab_2_2` … `cab_2_5`, `cab_3_2` … `cab_3_5` (middle columns) | 1 each | Wood PLA | 1 h 16 m – 1 h 20 m | Front side down |
| `back_1` … `back_4` | 1 each | Wood PLA | 1 h 38 m – 1 h 47 m | Outside face down. `back_4` holds the Pi and the USB-C port |
| `peg` | 90 | Any PLA | 1 h 11 m per 45 | Or cut 4 mm wooden dowel into 11 mm lengths |
| `grille_panel` | 1 | Gold silk PLA | 1 h 39 m | Back face down |
| `dial_plate` | 1 | Cream / ivory PLA | 1 h 14 m | Already flipped: front face down for a smooth face |
| `bezel` | 1 | Gold silk PLA | 17 m | |
| `nameplate` | 1 | Gold silk PLA | 11 m | Change `name_text` to your kid's name. Paint the letters, or swap filament at the text layer |
| `knob` | 2 | Dark brown PLA | 24 m | |
| `knob_ring` | 2 | Gold silk PLA | 2 m | |
| `foot` | 4 | Dark brown PLA | 10 m | Glue under the corners |
| `screen_clamp` | 4 | Any | 3 m | Press on the red board above and below the glass |

The total is about **46 hours** of printing over about 40 prints (fewer if you put
small parts on one plate), and roughly **615 g** of filament, about 530 g of it
wood-coloured (one 1 kg spool is plenty).
Each cabinet piece is short (10–28 mm tall on the bed), so no brim is needed.

**Label each piece as it comes off the printer** (e.g. pencil "2-3" inside): the
middle-column slices `cab_2_2` … `cab_2_4` look almost the same as `cab_3_2` … `cab_3_4`.

## Hardware

| Item | Qty | For |
|---|---|---|
| M3 × 8 screws | 18 | Back panels (8), speaker clamps (6), screen clamps (4) |
| 4 mm wooden dowel, ~1 m (optional) | 1 | Instead of printed pegs: 90 × 11 mm |
| Wood glue or CA glue, plus masking tape | | Joining the pieces |
| M3 washers, large | 6 | Clamping the speaker rims |
| M2.5 screws or PiSugar's own standoffs | 4 | Pi + PiSugar stack onto the back panel |
| Speaker grille cloth, ~140 × 140 mm | 1 | Glued behind the gold grille. **Needed:** the front wall behind the grille is open |
| Panel-mount USB-C extension (short) | 1 | Charging port on the back |
| KY-040 rotary encoder (7 mm thread) | 1–2 | Right knob = volume. Left knob: a second encoder, a 7 mm push button, or just decoration |

All M3 screws thread straight into the printed posts (2.6 mm pilot holes). For
stronger threads, widen the holes for heat-set inserts (`screw_pilot`).

## Assembly

Dry-fit first: push the pegs in without glue and check that the pieces line up.
If a peg is tight, run a 4.5 mm drill bit through its hole.

1. **Glue each column.** For each column, glue the 5 slices together front to back
   (`cab_1_1` + `cab_1_2` + … `cab_1_5`), with a peg in every pad. Tape across the
   seams while the glue sets. Keep the column on a flat table so it stays straight.
2. **Glue the columns together**, left to right, with pegs in the seam pads. The
   seams between columns 1–2 and 3–4 are hidden by the front panels; only the
   centre seam shows on the front.
3. Glue the cloth behind the grille panel. Glue the grille panel onto its ledge in
   the left pocket and the nameplate onto the grille.
4. Mount the speakers on the rings behind the grille with washers and screws.
   Glue the headphone jack into its cradle inside the left wall, pins up, with
   its round nose pushed into the hole in the wall. Check a plug goes in first.
5. Glue the dial plate into the right pocket and the bezel around the window. Fit
   the encoders through the knob holes with their nuts, then the rings and knobs.
6. Lay the screen face-down against the window. Put the 4 clamps on the posts above
   and below the red board, turned so each one presses on the board next to a
   corner hole, and screw them down gently.
7. Mount the Pi + PiSugar on `back_4`'s posts and the USB-C extension in its
   cutout. Fix the DAC and amp inside with double-sided foam tape.
8. Wire as in [`../docs/wiring.svg`](../docs/wiring.svg), then screw on the 4 back panels.

Sanding and wood filler on the seams, then stain or paint, hides the joins.

## Changing the design

Open `musicbox_case.scad` in OpenSCAD and use the Customizer, or edit the values at
the top of the file. Set `part = "assembly"` or `"exploded"` to preview. Then run:

```bash
./export.sh
```

It writes print-ready STLs to `stl/`. Where the cuts go is set by `xcuts` and
`ycuts`; after changing them, re-check the print times.

## Still to decide

- **Left knob:** power. Wiring a panel button to the PiSugar's power button needs
  checking on the real board. Until then the left knob can be decoration.
- **Volume knob:** a KY-040 encoder needs a few lines of code in the app (not done yet).
