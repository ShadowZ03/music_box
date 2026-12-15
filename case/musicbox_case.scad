// Music Box case: 1950s tabletop radio (concept A)
// Units: mm. Sized for a Prusa MINI+ (180 x 180 x 180 bed). To keep every print
// under 2 hours, the cabinet is cut into a grid: 4 columns (left to right) x
// 5 depth slices (front to back). Pads inside the walls carry 4 mm pegs that
// line the pieces up; the pegs and seams are glued. The back is 4 screwed panels.
//
// Export one part:  openscad -D 'part="cab_1_1"' -o cab_1_1.stl musicbox_case.scad
// or run ./export.sh to export them all, already turned for printing.
//
// Values marked MEASURE are placeholders: check them against your parts
// before printing.

part = "assembly"; // [assembly, exploded, cab_1_1, cab_1_2, cab_1_3, cab_1_4, cab_1_5, cab_2_1, cab_2_2, cab_2_3, cab_2_4, cab_2_5, cab_3_1, cab_3_2, cab_3_3, cab_3_4, cab_3_5, cab_4_1, cab_4_2, cab_4_3, cab_4_4, cab_4_5, back_1, back_2, back_3, back_4, peg, grille_panel, dial_plate, bezel, knob, knob_ring, nameplate, foot, screen_clamp]
print_ready = false; // true = turn the part flat-side-down for printing

/* [Cabinet] */
W = 300;          // width
H = 170;          // height (without feet)
D = 110;          // depth
R = 28;           // front corner radius
wall = 3;         // top/bottom/side walls
front_t = 4;      // front wall
pocket_d = 2.5;   // depth of the pockets the front panels sit in
fit = 0.3;        // clearance for parts that drop into pockets

/* [Cutting into pieces] */
xcuts = [78, 150, 222];   // column seams (78 and 222 hide behind the front panels)
ycuts = [10, 34, 58, 82]; // depth seams, front to back
pad_t = 6;                // joint pads stand this far in from the wall
pad_len = 10;             // pad length each side of a depth seam
pad_w = 10;               // width of a pad on a depth seam
seam_pad_w = 16;          // width of a pad across a column seam
side_pad_z = 85;          // height of the pads on the side walls
front_pad_zs = [40, 135]; // pads on the front wall at the centre seam
peg_d = 4;                // pegs: printed, or cut from 4 mm wooden dowel
peg_len = 11;
peg_hole_d = 4.4;
peg_hole_depth = 6;
peg_in = (wall + pad_t) / 2;   // peg centre, measured in from the outside

/* [Grille opening] */
grille_open = true;       // open the front wall behind the grille (cloth covers it)
grille_ledge = 7;         // the grille panel rests on this ledge
spk_ring_w = 11;          // material kept around each speaker hole

/* [Front panels] */
panel_w = 130;
panel_h = 126;
panel_z = 22;                 // bottom edge of both panels
panel_t = pocket_d;           // panels sit flush with the front
grille_x = 13;                // left edge of grille panel
dial_x = W - 13 - panel_w;    // left edge of dial plate

/* [Screen: measured] */
scr_w = 120.8;    // LCD glass outer width
scr_h = 76.2;     // LCD glass outer height
scr_t = 6.06;     // glass front to the front face of the red board
pcb_w = 121.26;   // red board
pcb_h = 95.10;
pcb_t = 1.6;
pcb_depth = 14;   // glass front to the back of the tallest connector
glass_left = 6.06;    // board left edge to glass left edge (CHECK: glass then overhangs the right edge)
glass_top = 5.4;      // board top edge to glass top edge
pcb_hole_dx = 113.25; // corner hole spacing, left to right (clamps press next to these holes)
view_w = 108.94;  // visible picture width
view_h = 66.05;   // visible picture height
view_dx = 0;      // picture centre offset from module centre (+ = right)
view_dz = 1.85;   // picture centre offset from module centre (+ = up): 2.88 top / 6.57 bottom border
win_top = 12;     // dial plate top edge to window top
win_chamfer = 1.5;
bezel_border = 5;
bezel_t = 2.5;

/* [Knobs: EC11 encoder, measured] */
knob_hole_d = 7.4;    // EC11 bushing is 7.1 mm
knob_spacing = 60;
knob_z = 41;          // knob centre height from cabinet bottom
knob_d = 28;
knob_h = 16;
shaft_d = 6.1;        // encoder D-shaft
shaft_flat = 4.6;     // across the flat
shaft_depth = 11;
nut_recess_d = 13;    // room under the knob for the encoder's nut and washer
nut_recess_h = 2.6;

/* [Speakers: measured] */
spk_frame_d = 53;     // speaker outer diameter
spk_hole_d = 46;      // sound hole (a bit smaller than the 51 mm cone)
spk_spacing = 62;     // centre to centre (keeps the bosses clear of the seam at x = 78)
spk_z = 85;           // centre height
spk_boss_h = 6;

/* [Back and fixings] */
back_t = 3;
rebate = 2;           // back panel sits this far into the walls
screw_pilot = 2.6;    // M3 self-tapping into plastic
screw_clear = 3.4;
usbc_w = 10.4;        // panel-mount USB-C extension: 10.11 x 8 measured
usbc_h = 8.3;
usbc_screw_spacing = 0;   // 0 = no screw holes
jack_d = 6.3;         // hole for the jack's 6.02 mm nose (left side wall)
jack_body = [25.17, 16, 7];  // unthreaded PCB jack: length (into the box) x width x height
jack_y = 46;          // centre, kept inside one depth slice
jack_z = 40;
pi_holes = [58, 23];  // Pi Zero mounting holes
pi_center = [258, 100];  // on back panel 4
pi_standoff_h = 6;

/* [Nameplate] */
name_text = "Melody";
name_font = "DejaVu Serif:style=Bold";
name_size = 8.5;

$fn = 72;

// ----------------------------------------------------------- derived
grille_cx = grille_x + panel_w / 2;
dial_cx = dial_x + panel_w / 2;
win_w = view_w + 1;
win_h = view_h + 1;
win_cx = dial_cx;
win_cz = panel_z + panel_h - win_top - win_h / 2;
plate_win_w = win_w + 2 * win_chamfer;   // window size in the dial plate
plate_win_h = win_h + 2 * win_chamfer;
scr_cx = win_cx - view_dx;
scr_cz = win_cz - view_dz;
EPS = 0.01;

WOOD = "#7a4520";
GOLD = "#c9a24a";
CREAM = "#efe2c2";
DARK = "#2a1a0e";

// ----------------------------------------------------------- helpers
module rrect(w, h, r) {
    if (r > 0) offset(r = r) offset(delta = -r) square([w, h]);
    else square([w, h]);
}

module profile(inset = 0) {
    offset(r = -inset) rrect(W, H, R);
}

// Front-view 2D shape (x, z) extruded along depth y0..y1.
module prism(y0, y1, inset = 0) {
    translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) profile(inset);
}

// Thin slab in the front plane centred on (cx, cz).
module slab(cx, cz, w, h, y, t) {
    translate([cx - w / 2, y, cz - h / 2]) cube([w, t, h]);
}

// Hole along +y starting at y.
module ycyl(x, y, z, d, h) {
    translate([x, y, z]) rotate([-90, 0, 0]) cylinder(d = d, h = h);
}

// Hole along -y ending at y (bosses fixed at the back).
module ycyl_back(x, y, z, d, h) {
    translate([x, y - h, z]) rotate([-90, 0, 0]) cylinder(d = d, h = h);
}

// Front-up part (made in XY, front = +z) placed into the cabinet front.
module place_front(x0, z0, y_back = pocket_d) {
    translate([x0, y_back, z0]) rotate([90, 0, 0]) children();
}

// ----------------------------------------------------------- cabinet
col_edges = concat([0], xcuts, [W]);
sec_edges = concat([0], ycuts, [D]);
rib_y1 = D - back_t - 0.3;  // pads stop short of the back panels

back_boss_d = 9;
back_boss_len = 12;
// one boss top and bottom in the middle of each column
function back_boss_xs() = [for (i = [0:len(xcuts)]) (col_edges[i] + col_edges[i + 1]) / 2];
function back_boss_zs() = [wall + back_boss_d / 2 - 1, H - wall - back_boss_d / 2 + 1];

module back_bosses() {
    for (x = back_boss_xs(), zi = [0, 1]) {
        z = back_boss_zs()[zi];
        wall_z = zi == 0 ? wall - 1 : H - wall + 1 - EPS;
        // hull down to the wall gives a 45 degree underside: no supports
        hull() {
            ycyl_back(x, D - back_t, z, back_boss_d, back_boss_len);
            translate([x - back_boss_d / 2, D - back_t - back_boss_len - back_boss_d, wall_z])
                cube([back_boss_d, back_boss_len + back_boss_d, EPS]);
        }
    }
}

module back_boss_holes() {
    for (x = back_boss_xs(), z = back_boss_zs())
        ycyl_back(x, D - back_t + EPS, z, screw_pilot, 10);
}

// Joint pads sit on the inside of the walls at every seam and hold the pegs.
// A pad's front end is chamfered at 45 degrees so it prints without support.
function col_mids() = [for (i = [0:len(xcuts)]) (col_edges[i] + col_edges[i + 1]) / 2];
function is_seam(x) = search(x, xcuts) != [];

// [x, z, width, on top/bottom wall?]
function pad_list() = concat(
    [for (x = concat(xcuts, col_mids()), top = [0, 1])
        [x, top == 0 ? 0 : H, is_seam(x) ? seam_pad_w : pad_w, true]],
    [for (side = [0, 1]) [side == 0 ? 0 : W, side_pad_z, pad_w, false]]
);

module pad(r, y0, y1) {
    x = r[0]; z = r[1]; w = r[2];
    hull() {
        if (r[3]) {
            zb = z == 0 ? wall - EPS : H - wall - pad_t;
            translate([x - w / 2, y0, zb]) cube([w, y1 - y0, pad_t + EPS]);
            translate([x - w / 2, y0 - pad_t, z == 0 ? wall - EPS : H - wall])
                cube([w, EPS, EPS]);
        } else {
            xb = x == 0 ? wall - EPS : W - wall - pad_t;
            translate([xb, y0, z - w / 2]) cube([pad_t + EPS, y1 - y0, w]);
            translate([x == 0 ? wall - EPS : W - wall, y0 - pad_t, z - w / 2])
                cube([EPS, EPS, w]);
        }
    }
}

module pads() {
    for (y = ycuts, r = pad_list())
        pad(r, y - pad_len, min(y + pad_len, rib_y1));
    // centre seam: pads on the inside of the front wall
    for (z = front_pad_zs)
        translate([xcuts[1] - seam_pad_w / 2, front_t - EPS, z - pad_w / 2])
            cube([seam_pad_w, pad_t + EPS, pad_w]);
}

// Peg holes. Depth seams: one peg front to back in each plain pad.
// Column seams: pegs across the seam in each half of a seam pad.
module peg_holes() {
    hl = 2 * peg_hole_depth;
    for (y = ycuts, r = pad_list()) {
        x = r[0]; z = r[1];
        if (!r[3])
            ycyl(x == 0 ? peg_in : W - peg_in, y - peg_hole_depth, z, peg_hole_d, hl);
        else if (!is_seam(x))
            ycyl(x, y - peg_hole_depth, z == 0 ? peg_in : H - peg_in, peg_hole_d, hl);
        else
            for (dy = [-pad_len / 2, pad_len / 2])
                translate([x - peg_hole_depth, y + dy, z == 0 ? peg_in : H - peg_in])
                    rotate([0, 90, 0]) cylinder(d = peg_hole_d, h = hl);
    }
    for (z = front_pad_zs)
        translate([xcuts[1] - peg_hole_depth, front_t + pad_t / 2 - 0.5, z])
            rotate([0, 90, 0]) cylinder(d = peg_hole_d, h = hl);
}

// Behind the grille: open the wall, keeping a ledge, two speaker rings and bars.
module grille_opening() {
    difference() {
        translate([grille_x + grille_ledge, -1, panel_z + grille_ledge])
            cube([panel_w - 2 * grille_ledge, front_t + 2, panel_h - 2 * grille_ledge]);
        for (s = [-1, 1]) {
            ycyl(grille_cx + s * spk_spacing / 2, -2, spk_z, spk_hole_d + 2 * spk_ring_w, front_t + 4);
            translate([grille_cx - panel_w / 2, -2, spk_z - 4]) cube([panel_w, front_t + 4, 8]);
            translate([grille_cx + s * spk_spacing / 2 - 4, -2, panel_z]) cube([8, front_t + 4, panel_h]);
        }
    }
}

module speaker_bosses() {
    for (s = [-1, 1], a = [90, 210, 330]) {
        cx = grille_cx + s * spk_spacing / 2;
        r = spk_frame_d / 2 + 3.5;
        ycyl(cx + r * cos(a), front_t - EPS, spk_z + r * sin(a), 7, spk_boss_h);
    }
}

module speaker_boss_holes() {
    for (s = [-1, 1], a = [90, 210, 330]) {
        cx = grille_cx + s * spk_spacing / 2;
        r = spk_frame_d / 2 + 3.5;
        ycyl(cx + r * cos(a), front_t, spk_z + r * sin(a), screw_pilot, spk_boss_h + 1);
    }
}

// The screen's red board is held by 4 clamps on posts just above and below
// it, in line with its corner holes. The posts stop at the board's back face.
// (Posts in the holes themselves would hit the glass: it is 1.2 mm away.)
pcb_x0 = scr_cx - scr_w / 2 - glass_left;   // board left edge
pcb_z1 = scr_cz + scr_h / 2 + glass_top;    // board top edge
scr_boss_h = scr_t + pcb_t;

function screen_boss_pos() = [
    for (sx = [-1, 1], z = [pcb_z1 - pcb_h - 4.5, pcb_z1 + 4.5])
        [pcb_x0 + pcb_w / 2 + sx * pcb_hole_dx / 2, z]
];

module screen_bosses() {
    for (p = screen_boss_pos()) ycyl(p[0], front_t - EPS, p[1], 8, scr_boss_h);
}

module screen_boss_holes() {
    for (p = screen_boss_pos()) ycyl(p[0], front_t, p[1], screw_pilot, scr_boss_h + 1);
}

// Cradle for the unthreaded jack on the inside of the left wall: a floor, a
// front wall and a back lip. Glue the jack in with its pins up.
module jack_cradle() {
    L = 14;  // supports the front of the jack (the full body is jack_body[0] long)
    Wd = jack_body[1]; Hh = jack_body[2];
    y0 = jack_y - Wd / 2 - 0.2;
    y1 = jack_y + Wd / 2 + 0.2;
    zf = jack_z - Hh / 2;  // floor top
    translate([wall - EPS, y0 - 2, zf - 1.6]) cube([L + EPS, y1 - y0 + 4, 1.6]);  // floor
    translate([wall - EPS, y0 - 2, zf - EPS]) cube([L + EPS, 2, Hh]);         // front wall
    translate([wall - EPS, y1, zf - EPS]) cube([L + EPS, 2, 3]);              // back lip
}

module window_cut_wall() {
    hull() {
        slab(win_cx, win_cz, win_w, win_h, front_t - EPS, 1);
        slab(win_cx, win_cz, plate_win_w, plate_win_h, pocket_d - EPS, EPS);
    }
}

module cabinet() {
    difference() {
        union() {
            difference() {
                prism(0, D);
                prism(front_t, D + 1, wall);
                prism(D - back_t, D + 1, rebate);
            }
            intersection() {
                prism(0, D - back_t, EPS);  // keep internal features inside the shell
                union() {
                    pads();
                    back_bosses();
                    speaker_bosses();
                    screen_bosses();
                    jack_cradle();
                }
            }
        }
        for (x = [grille_x, dial_x])
            translate([x - fit, -1, panel_z - fit])
                cube([panel_w + 2 * fit, pocket_d + 1, panel_h + 2 * fit]);
        for (s = [-1, 1])
            ycyl(grille_cx + s * spk_spacing / 2, -1, spk_z, spk_hole_d, front_t + 2);
        window_cut_wall();
        if (grille_open) grille_opening();
        for (s = [-1, 1])
            ycyl(dial_cx + s * knob_spacing / 2, -1, knob_z, knob_hole_d, front_t + 2);
        translate([-1, jack_y, jack_z]) rotate([0, 90, 0]) cylinder(d = jack_d, h = wall + 2);
        back_boss_holes();
        speaker_boss_holes();
        screen_boss_holes();
        peg_holes();
    }
}

// col 1..4 (left to right), sec 1..4 (front to back)
module cab_piece(col, sec) {
    intersection() {
        cabinet();
        translate([col_edges[col - 1], sec_edges[sec - 1], -1])
            cube([col_edges[col] - col_edges[col - 1], sec_edges[sec] - sec_edges[sec - 1], H + 2]);
    }
}

module peg() {
    // chamfered both ends so it starts easily; a 4 mm dowel works too
    cylinder(d1 = peg_d - 0.8, d2 = peg_d, h = 0.4);
    translate([0, 0, 0.4]) cylinder(d = peg_d, h = peg_len - 0.8);
    translate([0, 0, peg_len - 0.4]) cylinder(d1 = peg_d, d2 = peg_d - 0.8, h = 0.4);
}

// ----------------------------------------------------------- back panels
// Four panels, one per column, each held by two screws.
module back_panel(col) {
    gap = 0.25;
    x0 = col_edges[col - 1];
    x1 = col_edges[col];
    cx = (x0 + x1) / 2;
    difference() {
        translate([0, D, 0]) rotate([90, 0, 0]) linear_extrude(back_t)
            intersection() {
                profile(rebate + gap);
                translate([x0 + (col > 1 ? gap : -1), -1])
                    square([x1 - x0 - (col > 1 ? gap : -1) - (col < 4 ? gap : -1), H + 2]);
            }
        for (z = back_boss_zs())
            ycyl(cx, D - back_t - 1, z, screw_clear, back_t + 2);
        // vents (above the Pi on panel 4)
        vz0 = col == 4 ? 125 : 60;
        vh = col == 4 ? 22 : 50;
        n = floor((x1 - x0 - 24) / 8);
        for (i = [0:n - 1])
            translate([cx + (i - (n - 1) / 2) * 8, D - back_t - 1, vz0]) hull() {
                ycyl(0, 0, 0, 3.2, back_t + 2);
                ycyl(0, 0, vh, 3.2, back_t + 2);
            }
        if (col == 4) {
            ux = W - 45;
            uz = 25;
            translate([ux - usbc_w / 2, D - back_t - 1, uz - usbc_h / 2])
                cube([usbc_w, back_t + 2, usbc_h]);
            if (usbc_screw_spacing > 0)
                for (s = [-1, 1])
                    ycyl(ux + s * usbc_screw_spacing / 2, D - back_t - 1, uz, 3.2, back_t + 2);
        }
    }
    if (col == 4)  // Raspberry Pi standoffs
        for (sx = [-1, 1], sz = [-1, 1])
            difference() {
                ycyl_back(pi_center[0] + sx * pi_holes[0] / 2, D - back_t + EPS,
                          pi_center[1] + sz * pi_holes[1] / 2, 6, pi_standoff_h);
                ycyl_back(pi_center[0] + sx * pi_holes[0] / 2, D - back_t + 1,
                          pi_center[1] + sz * pi_holes[1] / 2, 2.2, pi_standoff_h + 2);
            }
}

// ----------------------------------------------------------- front parts
// Made lying flat in XY, front face up (+z), origin at the bottom-left corner.

module plate2d(w, h, r) { rrect(w, h, r); }

module grille_panel() {
    frame = 6;
    bars = 7;
    bar_w = 5;
    relief = 1.5;  // bars stand proud of the frame
    open_w = panel_w - 2 * frame;
    pitch = (open_w - bar_w) / (bars - 1);
    difference() {
        linear_extrude(panel_t) plate2d(panel_w, panel_h, 4);
        translate([frame, frame, -1]) linear_extrude(panel_t + 2) plate2d(open_w, panel_h - 2 * frame, 3);
    }
    // raised frame lip
    difference() {
        linear_extrude(panel_t + relief) plate2d(panel_w, panel_h, 4);
        translate([frame - 2, frame - 2, -1]) linear_extrude(panel_t + relief + 2)
            plate2d(open_w + 4, panel_h - 2 * frame + 4, 4);
    }
    for (i = [0:bars - 1])
        translate([frame + i * pitch, frame - 1, 0]) hull() {
            cube([bar_w, panel_h - 2 * frame + 2, panel_t]);
            translate([1, 0, 0]) cube([bar_w - 2, panel_h - 2 * frame + 2, panel_t + relief]);
        }
}

module dial_plate() {
    difference() {
        linear_extrude(panel_t) plate2d(panel_w, panel_h, 4);
        translate([panel_w / 2 - plate_win_w / 2, panel_h - win_top - win_h / 2 - plate_win_h / 2, -1])
            cube([plate_win_w, plate_win_h, panel_t + 2]);
        for (s = [-1, 1])
            translate([panel_w / 2 + s * knob_spacing / 2, knob_z - panel_z, -1])
                cylinder(d = knob_hole_d, h = panel_t + 2);
    }
}

module bezel() {
    ow = plate_win_w + 2 * bezel_border;
    oh = plate_win_h + 2 * bezel_border;
    difference() {
        hull() {
            linear_extrude(EPS) plate2d(ow, oh, 6);
            translate([0.8, 0.8, bezel_t - EPS]) linear_extrude(EPS) plate2d(ow - 1.6, oh - 1.6, 5.2);
        }
        hull() {
            translate([bezel_border, bezel_border, -1]) linear_extrude(EPS) plate2d(plate_win_w, plate_win_h, 2);
            translate([bezel_border - 1, bezel_border - 1, bezel_t + EPS])
                linear_extrude(EPS) plate2d(plate_win_w + 2, plate_win_h + 2, 3);
        }
    }
}

module knob() {
    skirt = 3;
    difference() {
        union() {
            cylinder(d = knob_d + 4, h = skirt);
            cylinder(d = knob_d, h = knob_h - 3);
            translate([0, 0, knob_h - 3]) cylinder(d1 = knob_d, d2 = knob_d - 5, h = 3);
        }
        for (i = [0:23])
            rotate(i * 15) translate([knob_d / 2 + 0.5, 0, skirt + 1]) cylinder(d = 2.4, h = knob_h);
        // nut recess, then the D-shaft bore from below
        translate([0, 0, -EPS]) cylinder(d = nut_recess_d, h = nut_recess_h);
        translate([0, 0, -EPS]) intersection() {
            cylinder(d = shaft_d, h = shaft_depth);
            translate([-shaft_d / 2, -shaft_d / 2, 0]) cube([shaft_d, shaft_flat, shaft_depth]);
        }
        // pointer groove
        translate([-0.8, 2, knob_h - 1]) cube([1.6, knob_d / 2 - 4, 2]);
    }
}

module knob_ring() {
    difference() {
        cylinder(d = knob_d + 8, h = 1.6);
        translate([0, 0, -1]) cylinder(d = knob_d + 4.6, h = 4);
    }
}

module nameplate() {
    w = 56;
    h = 16;
    translate([-w / 2, -h / 2, 0]) linear_extrude(2) plate2d(w, h, h / 2 - 0.01);
    translate([-w / 2 + 2, -h / 2 + 2, 2 - EPS]) difference() {
        linear_extrude(0.6) plate2d(w - 4, h - 4, h / 2 - 2.01);
        translate([0.8, 0.8, -1]) linear_extrude(3) plate2d(w - 5.6, h - 5.6, h / 2 - 2.81);
    }
    translate([0, 0, 2 - EPS]) linear_extrude(0.8)
        text(name_text, size = name_size, font = name_font, halign = "center", valign = "center");
}

module foot() {
    linear_extrude(6) hull() {
        translate([6, 6]) circle(r = 6);
        translate([44, 6]) circle(r = 6);
    }
}

module screen_clamp() {
    difference() {
        hull() {
            cylinder(d = 8, h = 3);
            translate([9, -4, 0]) cube([1, 8, 3]);
        }
        translate([0, 0, -1]) cylinder(d = screw_clear, h = 5);
    }
}

// ----------------------------------------------------------- stand-ins (assembly only)
module stand_ins() {
    color("#111", 0.9) translate([scr_cx - scr_w / 2, front_t, scr_cz - scr_h / 2]) cube([scr_w, scr_t, scr_h]);
    color("#a22", 0.7) translate([pcb_x0, front_t + scr_t, pcb_z1 - pcb_h]) cube([pcb_w, pcb_t, pcb_h]);
    color("#336", 0.6) translate([pcb_x0 + 10, front_t + scr_t + pcb_t, pcb_z1 - pcb_h + 10])
        cube([pcb_w - 20, pcb_depth - scr_t - pcb_t, pcb_h - 20]);
    for (s = [-1, 1]) color("#333", 0.9) ycyl(grille_cx + s * spk_spacing / 2, front_t, spk_z, spk_frame_d, 29);
    color("#444", 0.9) translate([wall, jack_y - jack_body[1] / 2, jack_z - jack_body[2] / 2]) cube(jack_body);
    color("#0a6", 0.8) translate([pi_center[0] - 32.5, D - back_t - pi_standoff_h - 16, pi_center[1] - 15])
        cube([65, 16, 30]);
}

// ----------------------------------------------------------- assembly
module assembly(explode = 0) {
    e = explode;
    for (col = [1:4], sec = [1:4])
        color(WOOD) translate([(col - 2.5) * e * 0.6, (sec - 1) * e * 0.6, 0]) cab_piece(col, sec);
    for (col = [1:4])
        color(WOOD) translate([(col - 2.5) * e * 0.6, 3.6 * e, 0]) back_panel(col);
    translate([-e, -e, 0]) {
        color(GOLD) place_front(grille_x, panel_z) grille_panel();
        color(GOLD) place_front(grille_cx, panel_z + 16, pocket_d - panel_t - 1.5 - e / 2) nameplate();
    }
    translate([e, -e, 0]) {
        color(CREAM) place_front(dial_x, panel_z) dial_plate();
        color(GOLD) place_front(win_cx - plate_win_w / 2 - bezel_border,
                                win_cz - plate_win_h / 2 - bezel_border, -panel_t + pocket_d - e / 2) bezel();
        for (s = [-1, 1]) {
            color(DARK) place_front(dial_cx + s * knob_spacing / 2, knob_z, -1.6 - e) knob();
            color(GOLD) place_front(dial_cx + s * knob_spacing / 2, knob_z, -e / 2) knob_ring();
        }
    }
    for (x = [25, W - 75], y = [12, D - 24])
        color(DARK) translate([x, y, -6 - e]) foot();
    if (e == 0) %stand_ins();
}

// ----------------------------------------------------------- output
module print_turn(r = [0, 0, 0]) {
    if (print_ready) rotate(r) children();
    else children();
}

// "cab_2_3" -> [2, 3]
function piece_id(name) = [ord(name[4]) - 48, ord(name[6]) - 48];
function starts(name, prefix) = len(name) >= len(prefix)
    && [for (i = [0:len(prefix) - 1]) name[i]] == [for (i = [0:len(prefix) - 1]) prefix[i]];

if (part == "assembly") assembly(0);
else if (part == "exploded") assembly(40);
// Cabinet pieces print front side down, so every wall, rib and boss grows straight up.
else if (starts(part, "cab_")) {
    id = piece_id(part);
    print_turn([90, 0, 0]) translate([-col_edges[id[0] - 1], -sec_edges[id[1] - 1], 0])
        cab_piece(id[0], id[1]);
}
// Back panels print outside face down.
else if (starts(part, "back_")) {
    col = ord(part[5]) - 48;
    print_turn([-90, 0, 0]) translate([-col_edges[col - 1], -D, 0]) back_panel(col);
}
else if (part == "peg") peg();
// Flat parts: grille prints back-down; plate, bezel, nameplate, knob as modelled.
else if (part == "grille_panel") grille_panel();
else if (part == "dial_plate") print_turn([180, 0, 0]) dial_plate();
else if (part == "bezel") bezel();
else if (part == "knob") knob();
else if (part == "knob_ring") knob_ring();
else if (part == "nameplate") nameplate();
else if (part == "foot") foot();
else if (part == "screen_clamp") screen_clamp();
