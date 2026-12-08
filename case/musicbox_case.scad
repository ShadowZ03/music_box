// Music Box case: 1950s tabletop radio (concept A)
// Units: mm. Sized for a Prusa MINI+ (180 x 180 x 180 bed). To keep every print
// under ~12 h, the cabinet is cut into 4 pieces: left/right halves, each split
// into a front and a rear section. A lip on each front section slides into its
// rear section; the halves screw and glue together.
//
// Export one part:  openscad -D 'part="cabinet_front_left"' -o cabinet_front_left.stl musicbox_case.scad
// or run ./export.sh to export them all, already turned for printing.
//
// Values marked MEASURE are placeholders: check them against your parts
// before printing.

part = "assembly"; // [assembly, exploded, cabinet_front_left, cabinet_front_right, cabinet_rear_left, cabinet_rear_right, back_left, back_right, grille_panel, dial_plate, bezel, knob, knob_ring, nameplate, foot, screen_clamp]
print_ready = false; // true = turn the part flat-side-down for printing

/* [Cabinet] */
W = 300;          // width
H = 170;          // height (without feet)
D = 110;          // depth
R = 28;           // front corner radius
wall = 3;         // top/bottom/side walls
front_t = 5;      // front wall
pocket_d = 2.5;   // depth of the pockets the front panels sit in
split_x = W / 2;  // where the left and right halves meet
split_y = 45;     // where the front and rear sections meet
lip_h = 6;        // alignment lip on the front sections
lip_t = 1.6;
lip_gap = 0.2;
fit = 0.3;        // clearance for parts that drop into pockets

/* [Front panels] */
panel_w = 130;
panel_h = 126;
panel_z = 22;                 // bottom edge of both panels
panel_t = pocket_d;           // panels sit flush with the front
grille_x = 13;                // left edge of grille panel
dial_x = W - 13 - panel_w;    // left edge of dial plate

/* [Screen: MEASURE] */
scr_w = 121;      // LCD module outer width (glass + metal frame)
scr_h = 78;       // LCD module outer height
scr_t = 6;        // LCD module edge thickness (clamped part)
view_w = 110;     // visible picture width
view_h = 66;      // visible picture height
view_dx = 0;      // picture centre offset from module centre (+ = right)
view_dz = 0;      // picture centre offset from module centre (+ = up)
win_top = 12;     // dial plate top edge to window top
win_chamfer = 1.5;
bezel_border = 5;
bezel_t = 2.5;

/* [Knobs: MEASURE] */
knob_hole_d = 7.4;    // M7 bushing: KY-040 / EC11 encoder or 7 mm push button
knob_spacing = 60;
knob_z = 41;          // knob centre height from cabinet bottom
knob_d = 28;
knob_h = 16;
shaft_d = 6.1;        // encoder D-shaft
shaft_flat = 4.6;     // across the flat
shaft_depth = 11;

/* [Speakers: MEASURE] */
spk_frame_d = 50;     // speaker outer diameter
spk_hole_d = 44;      // sound hole (a bit smaller than the cone)
spk_spacing = 58;     // centre to centre
spk_z = 85;           // centre height
spk_boss_h = 6;

/* [Back and fixings] */
back_t = 3;
rebate = 2;           // back panel sits this far into the walls
screw_pilot = 2.6;    // M3 self-tapping into plastic
screw_clear = 3.4;
usbc_w = 12.5;        // panel-mount USB-C extension: MEASURE
usbc_h = 6.5;
usbc_screw_spacing = 0;   // 0 = no screw holes
jack_d = 6.2;         // headphone jack thread (left side wall)
jack_y = 28;
jack_z = 40;
pi_holes = [58, 23];  // Pi Zero mounting holes
pi_center = [215, 100];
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
back_boss_d = 9;
back_boss_len = 12;
function back_boss_xs() = [40, split_x - 14, split_x + 14, W - 40];
function back_boss_zs() = [wall + back_boss_d / 2 - 1, H - wall - back_boss_d / 2 + 1];

module back_bosses() {
    for (x = back_boss_xs(), zi = [0, 1]) {
        z = back_boss_zs()[zi];
        wall_z = zi == 0 ? wall - 1 : H - wall + 1 - EPS;
        difference() {
            // hull down to the wall gives a 45 degree underside: no supports
            hull() {
                ycyl_back(x, D - back_t, z, back_boss_d, back_boss_len);
                translate([x - back_boss_d / 2, D - back_t - back_boss_len - back_boss_d, wall_z])
                    cube([back_boss_d, back_boss_len + back_boss_d, EPS]);
            }
            ycyl_back(x, D - back_t + EPS, z, screw_pilot, 10);
        }
    }
}

joint = [10, 12, 12];  // joiner block size (x, y, z)
function joiners() = [
    // [y, z, attached to: 0 = floor, 1 = top, 2 = front wall]
    [25, wall, 0], [25, H - wall - joint[2], 1],
    [D - 45, wall, 0], [D - 45, H - wall - joint[2], 1],
    [front_t, 45 - joint[2] / 2, 2],
];

module joiner_blocks(side) {  // side: -1 = left half, 1 = right half
    for (j = joiners()) {
        y = j[0];
        z = j[1];
        x0 = side < 0 ? split_x - joint[0] : split_x;
        difference() {
            hull() {
                translate([x0, y, z]) cube(joint);
                if (j[2] != 2)  // sloped underside toward the front (print direction)
                    translate([x0, y - joint[2], j[2] == 0 ? z : z + joint[2] - EPS])
                        cube([joint[0], joint[1] + joint[2], EPS]);
            }
            translate([split_x - joint[0] - 1, y + joint[1] / 2, z + joint[2] / 2])
                rotate([0, 90, 0])
                    cylinder(d = side < 0 ? screw_clear : screw_pilot, h = joint[0] * 2 + 2);
        }
    }
}

module speaker_bosses() {
    for (s = [-1, 1], a = [90, 210, 330]) {
        cx = grille_cx + s * spk_spacing / 2;
        r = spk_frame_d / 2 + 3.5;
        difference() {
            ycyl(cx + r * cos(a), front_t - EPS, spk_z + r * sin(a), 7, spk_boss_h);
            ycyl(cx + r * cos(a), front_t, spk_z + r * sin(a), screw_pilot, spk_boss_h + 1);
        }
    }
}

function screen_boss_pos() = [
    for (sx = [-1, 1], sz = [-1, 1]) [scr_cx + sx * (scr_w / 2 + 4.5), scr_cz + sz * scr_h / 4]
];

module screen_bosses() {
    for (p = screen_boss_pos())
        difference() {
            ycyl(p[0], front_t - EPS, p[1], 8, scr_t);
            ycyl(p[0], front_t, p[1], screw_pilot, scr_t + 1);
        }
}

module window_cut_wall() {
    hull() {
        slab(win_cx, win_cz, win_w, win_h, front_t - EPS, 1);
        slab(win_cx, win_cz, plate_win_w, plate_win_h, pocket_d - EPS, EPS);
    }
}

module cabinet() {
    difference() {
        prism(0, D);
        prism(front_t, D + 1, wall);
        prism(D - back_t, D + 1, rebate);
        for (x = [grille_x, dial_x])
            translate([x - fit, -1, panel_z - fit])
                cube([panel_w + 2 * fit, pocket_d + 1, panel_h + 2 * fit]);
        for (s = [-1, 1])
            ycyl(grille_cx + s * spk_spacing / 2, -1, spk_z, spk_hole_d, front_t + 2);
        window_cut_wall();
        for (s = [-1, 1])
            ycyl(dial_cx + s * knob_spacing / 2, -1, knob_z, knob_hole_d, front_t + 2);
        translate([-1, jack_y, jack_z]) rotate([0, 90, 0]) cylinder(d = jack_d, h = wall + 2);
    }
    intersection() {
        prism(0, D, EPS);  // keep internal features inside the shell
        union() {
            back_bosses();
            speaker_bosses();
            screen_bosses();
        }
    }
}

module cabinet_half(side) {
    intersection() {
        cabinet();
        translate([side < 0 ? -1 : split_x, -1, -1]) cube([split_x + 1, D + 2, H + 2]);
    }
    joiner_blocks(side);
}

// section: 0 = front (with alignment lip), 1 = rear
module cabinet_piece(side, section) {
    intersection() {
        cabinet_half(side);
        translate([-1, section == 0 ? -1 : split_y, -1]) cube([W + 2, section == 0 ? split_y + 1 : D, H + 2]);
    }
    if (section == 0)
        intersection() {
            difference() {
                union() {
                    prism(split_y - 3, split_y, wall - 0.5);  // collar bonded to the wall
                    prism(split_y - EPS, split_y + lip_h, wall + lip_gap);
                }
                prism(split_y - 4, split_y + lip_h + 1, wall + lip_gap + lip_t);
            }
            translate([side < 0 ? -1 : split_x + lip_gap, -1, -1])
                cube([split_x - lip_gap + 1, D + 2, H + 2]);
        }
}

// ----------------------------------------------------------- back panels
module back_panel(side) {
    gap = 0.25;
    difference() {
        translate([0, D, 0]) rotate([90, 0, 0]) linear_extrude(back_t)
            intersection() {
                profile(rebate + gap);
                translate([side < 0 ? -1 : split_x + gap, -1])
                    square([split_x - gap + 1, H + 2]);
            }
        for (x = back_boss_xs(), z = back_boss_zs())
            ycyl(x, D - back_t - 1, z, screw_clear, back_t + 2);
        // vents
        vx0 = side < 0 ? 30 : 175;
        vz0 = side < 0 ? 85 : 120;
        vh = side < 0 ? 50 : 30;
        for (i = [0:11])
            translate([vx0 + i * 8, D - back_t - 1, vz0]) hull() {
                ycyl(0, 0, 0, 3.2, back_t + 2);
                ycyl(0, 0, vh, 3.2, back_t + 2);
            }
        if (side > 0) {
            ux = W - 45;
            uz = 25;
            translate([ux - usbc_w / 2, D - back_t - 1, uz - usbc_h / 2])
                cube([usbc_w, back_t + 2, usbc_h]);
            if (usbc_screw_spacing > 0)
                for (s = [-1, 1])
                    ycyl(ux + s * usbc_screw_spacing / 2, D - back_t - 1, uz, 3.2, back_t + 2);
        }
    }
    if (side > 0)  // Raspberry Pi standoffs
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
        // D-shaft bore from below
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
    color("#336", 0.6) translate([scr_cx - scr_w / 2 + 5, front_t + scr_t, scr_cz - scr_h / 2 + 5])
        cube([scr_w - 10, 12, scr_h - 10]);
    for (s = [-1, 1]) color("#333", 0.9) ycyl(grille_cx + s * spk_spacing / 2, front_t, spk_z, spk_frame_d, 22);
    color("#0a6", 0.8) translate([pi_center[0] - 32.5, D - back_t - pi_standoff_h - 16, pi_center[1] - 15])
        cube([65, 16, 30]);
}

// ----------------------------------------------------------- assembly
module assembly(explode = 0) {
    e = explode;
    for (side = [-1, 1], section = [0, 1])
        color(WOOD) translate([side * e, section * e, 0]) cabinet_piece(side, section);
    color(WOOD) translate([-e, 2.5 * e, 0]) back_panel(-1);
    color(WOOD) translate([e, 2.5 * e, 0]) back_panel(1);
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

if (part == "assembly") assembly(0);
else if (part == "exploded") assembly(40);
// Cabinet halves print front-face-down; back panels print outside-face-down.
// Front sections print front-face down; rear sections print with the cut face down.
else if (part == "cabinet_front_left") print_turn([90, 0, 0]) cabinet_piece(-1, 0);
else if (part == "cabinet_front_right") print_turn([90, 0, 0]) translate([-split_x, 0, 0]) cabinet_piece(1, 0);
else if (part == "cabinet_rear_left") print_turn([90, 0, 0]) translate([0, -split_y, 0]) cabinet_piece(-1, 1);
else if (part == "cabinet_rear_right") print_turn([90, 0, 0]) translate([-split_x, -split_y, 0]) cabinet_piece(1, 1);
else if (part == "back_left") print_turn([-90, 0, 0]) translate([0, -D, 0]) back_panel(-1);
else if (part == "back_right") print_turn([-90, 0, 0]) translate([-split_x, -D, 0]) back_panel(1);
// Flat parts: grille prints back-down; plate, bezel, nameplate, knob as modelled.
else if (part == "grille_panel") grille_panel();
else if (part == "dial_plate") print_turn([180, 0, 0]) dial_plate();
else if (part == "bezel") bezel();
else if (part == "knob") knob();
else if (part == "knob_ring") knob_ring();
else if (part == "nameplate") nameplate();
else if (part == "foot") foot();
else if (part == "screen_clamp") screen_clamp();
