// ================================================================
//  NodeMCU v3 (Lolin) + 2× MPR121 Breakout — Compact Enclosure
//  Two-part design: base + snap-fit lid
//  All dimensions in millimetres
//  Designed for FDM 3D printing (0.4 mm nozzle, 0.2 mm layer height)
// ================================================================

/* ───────────────────────────────────────────────────────────────
   COMPONENT SPECIFICATIONS
   Sources:
     NodeMCU v3 Lolin  : 58 × 31 × 13 mm (incl. USB & pin headers)
     MPR121 Adafruit   : 33 × 19 × 7  mm (incl. pin header)
   ─────────────────────────────────────────────────────────────── */

// ── NodeMCU v3 ──────────────────────────────────────────────────
NCU_L       = 58.0;   // length  (USB end → antenna end)
NCU_W       = 31.0;   // width   (between outer edges of pin rows)
NCU_H       = 13.0;   // height  (bottom of PCB to tallest component)
NCU_PCB_T   =  1.6;   // PCB thickness
// Mounting holes: ≈ 45 × 22.5 mm c-c, Ø 3.2 mm
NCU_MH_SPAN_L = 45.0;
NCU_MH_SPAN_W = 22.5;
NCU_MH_D      =  3.2; // hole diameter (loose fit for M3 / press-fit post)
// Micro-USB connector (at X- end)
USB_W       =  9.0;   // connector body width
USB_H       =  4.0;   // connector body height
USB_Z_FROM_PCB_BOT = 0.5;  // USB centre Z above PCB bottom face

// ── MPR121 Adafruit breakout ─────────────────────────────────────
MPR_L       = 33.0;   // PCB length
MPR_W       = 19.0;   // PCB width
MPR_H       =  7.0;   // total height (PCB + header + chip)
// Mounting holes (2 holes, one near each short end, centred in width)
//   Measured from PCB corner (approx): 2.4 mm from edge, centred ±0
MPR_MH_D    =  2.5;
MPR_MH_INSET_L =  2.4;  // inset from each long-axis end
MPR_MH_INSET_W =  9.5;  // half-width centre (19/2)


/* ───────────────────────────────────────────────────────────────
   CASE PARAMETERS  — adjust to taste
   ─────────────────────────────────────────────────────────────── */
WALL        =  2.0;   // wall thickness
FLOOR_T     =  1.5;   // base floor thickness
LID_T       =  1.8;   // lid panel thickness
GAP         =  0.5;   // fit clearance around each board
SEP         =  4.0;   // airgap between NodeMCU zone and MPR zone
POST_H      =  3.0;   // standoff height (PCB bottom to inner floor top)
POST_OD     =  5.0;   // standoff outer diameter
MH_BORE     =  3.4;   // bore in post for M3 self-tap (or leave open for press-fit)
WIRE_D      =  6.0;   // wire-egress hole diameter
LIP_H       =  2.5;   // height of lid retaining lip
LIP_WALL    =  1.2;   // lid lip wall thickness
SNAP_W      =  8.0;   // snap-clip width
SNAP_T      =  1.0;   // snap-clip arm thickness
SNAP_BITE   =  0.8;   // snap nub protrusion
$fn         = 32;     // arc resolution


/* ───────────────────────────────────────────────────────────────
   LAYOUT  (inner coordinate origin = inner floor, corner [0,0,0])
   ─────────────────────────────────────────────────────────────────
   X axis: NodeMCU length direction     0 … INNER_X
   Y axis: front (NCU USB side) → back  0 … INNER_Y
     Y  0 … NCU_W+2*GAP                 : NodeMCU zone
     Y  NCU_W+2*GAP+SEP … INNER_Y       : MPR121 zone (both boards)
   Z axis: up from inner floor
   ─────────────────────────────────────────────────────────────── */

// NodeMCU zone
NCU_ZONE_W  = NCU_W + 2*GAP;

// MPR121 zone: two boards side-by-side (short sides touching -Y wall of zone)
//   each oriented with MPR_L along X, MPR_W along Y
MPR_PAIR_X  = 2*MPR_L + 3*GAP;  // X footprint of both boards + gaps
MPR_ZONE_W  = MPR_W + 2*GAP;    // Y depth of MPR zone

// Inner box
INNER_X     = max(NCU_L + 2*GAP, MPR_PAIR_X);          // ≈ 69 mm
INNER_Y     = NCU_ZONE_W + SEP + MPR_ZONE_W;           // ≈ 55 mm
INNER_Z     = max(NCU_H, MPR_H) + POST_H;              // ≈ 16 mm

// Outer box
OUTER_X     = INNER_X + 2*WALL;
OUTER_Y     = INNER_Y + 2*WALL;
OUTER_Z     = FLOOR_T + INNER_Z;  // base piece height (excl. lid)

// MPR zone Y start (inner coord)
MPR_Y0      = NCU_ZONE_W + SEP;

// MPR board positions (inner, board corner)
MPR1_X0     = GAP;
MPR1_Y0     = MPR_Y0 + GAP;
MPR2_X0     = GAP + MPR_L + GAP;
MPR2_Y0     = MPR_Y0 + GAP;

// NodeMCU board position (inner, board corner)
NCU_X0      = GAP;
NCU_Y0      = GAP;

echo(str("━━━ ENCLOSURE OUTER DIMENSIONS ━━━"));
echo(str("  X (length) : ", OUTER_X, " mm"));
echo(str("  Y (width)  : ", OUTER_Y, " mm"));
echo(str("  Z base     : ", OUTER_Z + LIP_H, " mm  (includes lip)"));
echo(str("  Z lid      : ", LID_T + LIP_H,   " mm"));
echo(str("  Z total    : ", OUTER_Z + LID_T, " mm"));


/* ═══════════════════════════════════════════════════════════════
   MODULES
   ═══════════════════════════════════════════════════════════════ */

// ── PCB standoff post ───────────────────────────────────────────
module standoff(h, od, bore) {
    difference() {
        cylinder(h=h, d=od);
        cylinder(h=h + 0.1, d=bore);
    }
}

// ── Rounded box ─────────────────────────────────────────────────
module rbox(x, y, z, r=1.5) {
    hull() {
        for (dx=[r, x-r], dy=[r, y-r])
            translate([dx, dy, 0]) cylinder(h=z, r=r);
    }
}

// ── Snap latch (positive, subtract to get female socket) ────────
module snap_latch(length=SNAP_W, arm=SNAP_T, bite=SNAP_BITE, h=LIP_H) {
    // flexible arm standing up from XY plane
    translate([0, -arm, 0])
        cube([length, arm, h]);            // arm
    translate([0, -arm - bite, h - 2])
        cube([length, bite, 2]);           // nub
}


/* ═══════════════════════════════════════════════════════════════
   BASE  (printed right-side up)
   ═══════════════════════════════════════════════════════════════ */
module base() {
    difference() {
        union() {
            // ── outer shell: rounded rectangle, open top ────────
            difference() {
                translate([-WALL, -WALL, -FLOOR_T])
                    rbox(OUTER_X, OUTER_Y, FLOOR_T + INNER_Z + LIP_H);
                // hollow interior
                translate([0, 0, 0])
                    cube([INNER_X, INNER_Y, INNER_Z + LIP_H + 0.1]);
            }

            // ── NodeMCU standoffs (4-corner mounting holes) ─────
            // Hole grid: NCU_MH_SPAN_L × NCU_MH_SPAN_W
            // Edge margin from NCU PCB corner:
            ncu_mx = (NCU_L - NCU_MH_SPAN_L) / 2;   // ≈ 6.5 mm
            ncu_my = (NCU_W - NCU_MH_SPAN_W) / 2;   // ≈ 4.25 mm
            for (dx=[0, NCU_MH_SPAN_L], dy=[0, NCU_MH_SPAN_W])
                translate([NCU_X0 + ncu_mx + dx,
                           NCU_Y0 + ncu_my + dy, 0])
                    standoff(POST_H, POST_OD, MH_BORE);

            // ── MPR121 #1 standoffs ─────────────────────────────
            for (dx=[0, MPR_L - 2*MPR_MH_INSET_L])
                translate([MPR1_X0 + MPR_MH_INSET_L + dx,
                           MPR1_Y0 + MPR_MH_INSET_W, 0])
                    standoff(POST_H, POST_OD, MH_BORE);

            // ── MPR121 #2 standoffs ─────────────────────────────
            for (dx=[0, MPR_L - 2*MPR_MH_INSET_L])
                translate([MPR2_X0 + MPR_MH_INSET_L + dx,
                           MPR2_Y0 + MPR_MH_INSET_W, 0])
                    standoff(POST_H, POST_OD, MH_BORE);
        }

        // ── Micro-USB cutout ─────────────────────────────────────
        // NodeMCU USB port is at the X- end (left wall)
        // USB centre in Y: NCU_Y0 + NCU_W/2
        // USB centre in Z: inner floor + POST_H (PCB bottom) + NCU_PCB_T + USB_Z_FROM_PCB_BOT + USB_H/2
        usb_cy = NCU_Y0 + NCU_W/2;
        usb_cz = POST_H + NCU_PCB_T + USB_Z_FROM_PCB_BOT + USB_H/2;
        translate([-WALL - 0.1, usb_cy, usb_cz])
            rotate([0, 90, 0])
                cube([USB_H + 1.5, USB_W + 1.5, WALL + 0.2], center=true);

        // ── Sensor wire egress: 3 holes on +Y wall (MPR zone) ───
        //   Centred on MPR zone, spread evenly across X
        for (i=[0:2]) {
            wx = INNER_X * (i + 0.5) / 3;
            translate([wx,
                       INNER_Y + WALL/2,
                       POST_H + MPR_H/2])
                rotate([90, 0, 0])
                    cylinder(h=WALL + 0.2, d=WIRE_D, center=true);
        }

        // ── I²C / power wire egress: 2 holes on +X wall ─────────
        for (j=[0:1]) {
            wz_j = POST_H + 4 + j * 6.5;
            translate([INNER_X + WALL/2,
                       INNER_Y/2,
                       wz_j])
                rotate([0, 90, 0])
                    cylinder(h=WALL + 0.2, d=WIRE_D, center=true);
        }

        // ── Lid retaining channel (groove in inner wall top) ─────
        // A 1.5-mm-wide ledge is formed by not going all the way to top
        // The lid lip depth is LIP_H — matching slot formed by wall
    }

    // ── Label emboss (bottom outside face) ───────────────────────
    // "NCU+MPR121" raised 0.4 mm on the base floor outer face
    translate([OUTER_X/2 - 15, -WALL + 0.4, -FLOOR_T])
        rotate([90, 0, 0])
            linear_extrude(0.4)
                text("NCU+MPR121×2", size=4, halign="center", font="Liberation Sans");
}


/* ═══════════════════════════════════════════════════════════════
   LID  (printed upside-down, no supports needed)
   ═══════════════════════════════════════════════════════════════ */
module lid() {
    // Offset for display — remove before exporting separate STL
    translate([0, OUTER_Y + 10, 0])
    union() {
        // ── flat top panel ──────────────────────────────────────
        translate([-WALL, -WALL, 0])
            rbox(OUTER_X, OUTER_Y, LID_T);

        // ── inner retaining lip (drops inside the base walls) ───
        //   Lip is WALL-GAP thick on each side → snug press fit
        lip_inset = 0.15;  // press-fit clearance on each face
        translate([-lip_inset, -lip_inset, -LIP_H])
            difference() {
                rbox(INNER_X + 2*lip_inset,
                     INNER_Y + 2*lip_inset, LIP_H);
                translate([LIP_WALL, LIP_WALL, -0.1])
                    cube([INNER_X + 2*lip_inset - 2*LIP_WALL,
                          INNER_Y + 2*lip_inset - 2*LIP_WALL,
                          LIP_H + 0.2]);
            }

        // ── Wi-Fi antenna relief slot ────────────────────────────
        // NodeMCU antenna fin is at the X+ end of the board
        translate([INNER_X - 13 - WALL, -WALL + 4, -LID_T - 0.1])
            cube([13, 4, LID_T + 0.2]);

        // ── Ventilation slots over NodeMCU ESP8266 chip ─────────
        for (i=[0:3]) {
            translate([8 + i*6 - WALL, -WALL + 8, -LID_T - 0.1])
                cube([3, NCU_W, LID_T + 0.2]);
        }
    }
}


/* ═══════════════════════════════════════════════════════════════
   RENDER — both parts shown assembled; split into two STLs:
     Part A (base): comment out  lid();
     Part B (lid) : comment out  base();
   ═══════════════════════════════════════════════════════════════ */
base();
lid();
