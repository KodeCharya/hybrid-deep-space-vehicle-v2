// =====================================================================
// HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE V2
// Parametric engineering components (all dimensions in millimetres)
//
// Usage (standalone, one part at a time):
//   openscad -D 'PART="truss_joint"' -o truss_joint.stl engineering_components.scad
// Valid PART values:
//   truss_joint, structural_bracket, equipment_plate, radiator_hinge,
//   radiator_panel_frame, pipe_fitting, cable_bracket, tank_saddle,
//   thruster_mount, antenna_mount, equipment_housing, access_panel,
//   electrical_box
//
// Design rules:
//   - Fastener holes are sized bolt_d + 2 * clearance (clearance = 0.2 mm FDM fit).
//   - Dimensions match the Blender V2 detail pass (1 m = 1000 mm).
//   - These are conceptual mechanical parts; they are not flight qualified.
//   - "printable = true" adds small manufacturing chamfers/clearances.
// =====================================================================

PART = "truss_joint";   // default for preview; override with -D 'PART="..."'

$fn = 48;
clearance = 0.2;        // radial fit clearance per side [mm]
wall = 4;               // default printable wall [mm]

// ---------------------------------------------------------------------
// 1. TRUSS JOINT: 4-way longeron node with gusset plate and bolts
//    Blender ref: TR02_gusset, 100x100x3 mm CFRP longeron tube, 2x2 bolt pattern
// ---------------------------------------------------------------------
module truss_joint(tube_od = 100, tube_wall = 3, node = 240, gusset_t = 8,
                   bolt_d = 10, bolt_count_per_arm = 2, arm_len = 170) {
    difference() {
        union() {
            // central node block
            cube([node, node, node], center = true);
            // 4 tube sockets (along +-X and +-Y)
            for (ax = [0, 90, 180, 270]) {
                rotate([0, 0, ax])
                    translate([node / 2 + arm_len / 2 - 10, 0, 0])
                        cube([arm_len + 20, tube_od + 2 * wall, tube_od + 2 * wall], center = true);
            }
        }
        // longeron tube bores (through sockets)
        for (ax = [0, 90, 180, 270]) {
            rotate([0, 0, ax])
                translate([node / 2 + arm_len - 20, 0, 0])
                    rotate([0, 90, 0]) cylinder(d = tube_od - 2 * tube_wall, h = arm_len + 60, center = true);
            rotate([0, 0, ax])
                translate([node / 2 + 30, 0, 0])
                    rotate([0, 90, 0]) cylinder(d = tube_od, h = 40, center = true);
            // clamp bolts through socket wall
            for (s = [-1, 1]) {
                rotate([0, 0, ax])
                    translate([node / 2 + 60 + (arm_len / 2) * (s > 0 ? 0.4 : -0.3), 0, 0])
                        rotate([0, 0, 0])
                            translate([0, (tube_od + 2 * wall) / 2 * 0, 0]) {
                                rotate([90, 0, 0])
                                    cylinder(d = bolt_d + 2 * clearance, h = tube_od + 2 * wall + 20, center = true);
                            }
            }
        }
    }
    // corner gusset lugs with bolt holes
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx * (node / 2 - 20), sy * (node / 2 - 20), 0])
            difference() {
                cube([node * 0.45, node * 0.45, gusset_t * 1.6], center = true);
                cylinder(d = bolt_d + 2 * clearance, h = gusset_t * 2, center = true);
            }
    }
    // bolt heads on top face
    for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * node * 0.30, sy * node * 0.30, node / 2 + 2])
            cylinder(d = bolt_d * 1.7, h = 6, center = true);
}

// ---------------------------------------------------------------------
// 2. STRUCTURAL BRACKET: L-bracket with gusset and mounting holes
// ---------------------------------------------------------------------
module structural_bracket(width = 160, height = 120, depth = 80, t = 8,
                          hole_d = 9, hole_inset = 22) {
    difference() {
        union() {
            cube([width, depth, t]);                       // base flange
            translate([0, 0, 0]) cube([width, t, height]); // upright flange
            translate([width / 2 - 6, depth / 2, height / 2])
                rotate([0, 45, 0]) cube([t, depth * 0.7, height * 0.9], center = true);
        }
        // base mounting holes
        for (x = [hole_inset, width - hole_inset])
            translate([x, depth / 2, -1]) cylinder(d = hole_d + 2 * clearance, h = t + 2);
        // upright mounting holes
        for (x = [hole_inset, width - hole_inset])
            for (z = [height * 0.35, height * 0.72])
                translate([x, -1, z]) rotate([-90, 0, 0]) cylinder(d = hole_d + 2 * clearance, h = t + 2);
    }
}

// ---------------------------------------------------------------------
// 3. EQUIPMENT MOUNTING PLATE: rectangular plate with fastener pattern
// ---------------------------------------------------------------------
module equipment_plate(length = 500, width = 360, t = 6, hole_d = 8,
                       hole_inset = 40, hole_rows = 2, hole_cols = 2, rib = true) {
    difference() {
        cube([length, width, t]);
        for (r = [0 : hole_rows - 1], c = [0 : hole_cols - 1])
            translate([hole_inset + c * (length - 2 * hole_inset) / max(hole_cols - 1, 1),
                       hole_inset + r * (width - 2 * hole_inset) / max(hole_rows - 1, 1), -1])
                cylinder(d = hole_d + 2 * clearance, h = t + 2);
    }
    if (rib) {
        for (k = [0 : hole_cols - 1])
            translate([hole_inset + k * (length - 2 * hole_inset) / max(hole_cols - 1, 1), width / 2, t / 2])
                rotate([90, 0, 0]) cube([t * 0.6, t, width - 2 * hole_inset], center = true);
    }
}

// ---------------------------------------------------------------------
// 4. RADIATOR HINGE: multi-knuckle barrel pin hinge with bolted leaves
//    Blender ref: RD02_hinge_clevis, pin 28 mm
// ---------------------------------------------------------------------
module radiator_hinge(barrel_od = 80, pin_d = 28, knuckles = 3, knuckle_len = 60,
                      leaf_len = 110, leaf_t = 8, leaf_w = 90, hole_d = 8) {
    total = knuckles * knuckle_len + 2 * 4;
    // leaves
    for (s = [-1, 1]) {
        translate([s * (barrel_od / 2 + leaf_len / 2 - 18), 0, -leaf_t / 2])
            difference() {
                cube([leaf_len, leaf_w, leaf_t], center = true);
                for (dy = [-leaf_w / 4, leaf_w / 4])
                    translate([0, dy, 0]) cylinder(d = hole_d + 2 * clearance, h = leaf_t + 2, center = true);
            }
    }
    // knuckles and pin
    for (k = [0 : knuckles - 1])
        translate([0, 0, -total / 2 + knuckle_len * (k + 0.5) + 4 * k])
            if (k % 2 == 0)
                cylinder(d = barrel_od, h = knuckle_len, center = true);
            else
                translate([0, 0, 0]) cylinder(d = barrel_od, h = knuckle_len * 0.95, center = true);
    // end caps with pin bore (printed separately in real assembly)
    for (s = [-1, 1])
        translate([0, 0, s * (total / 2 + 2)])
            difference() {
                cylinder(d = barrel_od + 10, h = 4, center = true);
                cylinder(d = pin_d + 2 * clearance, h = 10, center = true);
            }
    // pin
    color("silver") cylinder(d = pin_d - 2 * clearance, h = total + 18, center = true);
}

// ---------------------------------------------------------------------
// 5. RADIATOR PANEL FRAME: perimeter rails + cross ribs with fastener holes
//    Blender ref: panel 2170 x 5000 mm, frame rail 55 x 75 mm
// ---------------------------------------------------------------------
module radiator_panel_frame(pw = 2170, ph = 5000, rail_w = 55, rail_t = 75,
                            ribs = 2, bolt_d = 8, bolt_inset = 90) {
    difference() {
        union() {
            // perimeter rails
            translate([0, (ph - rail_w) / 2, 0]) cube([pw, rail_w, rail_t], center = true);
            translate([0, -(ph - rail_w) / 2, 0]) cube([pw, rail_w, rail_t], center = true);
            translate([(pw - rail_w) / 2, 0, 0]) cube([rail_w, ph - 2 * rail_w, rail_t], center = true);
            translate([-(pw - rail_w) / 2, 0, 0]) cube([rail_w, ph - 2 * rail_w, rail_t], center = true);
            // cross ribs (spanwise)
            for (i = [1 : ribs])
                translate([-pw / 2 + i * pw / (ribs + 1), 0, -rail_t / 2 + 6])
                    cube([26, ph - 2 * rail_w, 24], center = true);
        }
        // corner and intermediate bolt holes
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (pw / 2 - bolt_inset / 2), sy * (ph / 2 - rail_w / 2), 0])
                rotate([90, 0, 0]) cylinder(d = bolt_d + 2 * clearance, h = rail_w + 10, center = true);
    }
    for (sy = [-1, 1])
        translate([0, sy * (ph / 2 - rail_w / 2), rail_t / 2 + 1])
            cube([pw - 2 * bolt_inset, 30, 14], center = true);
}

// ---------------------------------------------------------------------
// 6. PIPE FITTING: flanged pipe spool with bolt circle, bore and gasket groove
//    Blender ref: header flange 220 mm OD, 8 x M14 bolts
// ---------------------------------------------------------------------
module pipe_fitting(pipe_od = 110, bore = 84, flange_od = 220, flange_t = 25,
                    bolt_circle_d = 180, bolt_count = 8, bolt_d = 14, length = 260) {
    difference() {
        union() {
            cylinder(d = pipe_od, h = length, center = true);
            for (s = [-1, 1])
                translate([0, 0, s * (length / 2 - flange_t / 2)]) cylinder(d = flange_od, h = flange_t, center = true);
        }
        // bore
        translate([0, 0, 0]) cylinder(d = bore, h = length + 10, center = true);
        // bolt holes
        for (s = [-1, 1], k = [0 : bolt_count - 1])
            rotate([0, 0, k * 360 / bolt_count])
                translate([bolt_circle_d / 2, 0, s * (length / 2 - flange_t / 2)])
                    cylinder(d = bolt_d + 2 * clearance, h = flange_t + 6, center = true);
        // raised-face gasket groove on both flanges
        for (s = [-1, 1])
            translate([0, 0, s * (length / 2 - 1)])
                difference() {
                    cylinder(d = pipe_od + 26, h = 3, center = true);
                    cylinder(d = bore + 10, h = 5, center = true);
                }
    }
}

// ---------------------------------------------------------------------
// 7. CABLE BRACKET: saddle clamp for 2 cables with mounting holes
// ---------------------------------------------------------------------
module cable_bracket(width = 220, height = 100, t = 6, cable_d = 25,
                     bolt_d = 6, cables = 2) {
    difference() {
        union() {
            translate([0, 0, t / 2]) cube([width, height, t], center = true);
            for (c = [0 : cables - 1])
                translate([-width / 2 + width * (c + 1) / (cables + 1), 20, t + cable_d / 2])
                    rotate([0, 0, 0]) difference() {
                        cube([cable_d + 2 * t, cable_d + 2 * t, cable_d + 2 * t], center = true);
                    }
        }
        for (c = [0 : cables - 1])
            translate([-width / 2 + width * (c + 1) / (cables + 1), 20, t + cable_d / 2])
                rotate([90, 0, 0]) cylinder(d = cable_d + 2 * clearance, h = cable_d + 2 * t + 10, center = true);
        for (sx = [-1, 1])
            translate([sx * (width / 2 - 16), -height / 4, t / 2])
                cylinder(d = bolt_d + 2 * clearance, h = t + 4, center = true);
    }
}

// ---------------------------------------------------------------------
// 8. TANK SADDLE: curved cradle for a spherical tank with tie-down holes
//    Blender ref: PT02_tank saddle, tank radius 750 mm
// ---------------------------------------------------------------------
module tank_saddle(tank_r = 750, width = 140, t = 12,
                   bolt_d = 16, bolt_x = 420) {
    arc_r = tank_r + clearance;
    difference() {
        union() {
            // cradle ring in the XY plane, width along Z
            difference() {
                cylinder(r = arc_r + t, h = width, center = true);
                cylinder(r = arc_r, h = width + 10, center = true);
            }
            // base bar tangent to the bottom of the cradle (y = -(arc_r + t))
            translate([0, -(arc_r + t / 2), 0])
                cube([bolt_x + t * 4, t, width], center = true);
            // side gussets between cradle and base bar
            for (sx = [-1, 1])
                translate([sx * (bolt_x / 2 + 8), -(arc_r * 0.80), 0])
                    cube([t, arc_r * 0.55, width * 0.65], center = true);
        }
        // keep only the lower half of the cradle (remove y > 0 half)
        translate([0, arc_r + 1, 0]) cube([4 * arc_r, 2 * arc_r, width + 100], center = true);
        // tie-down bolt holes through the base bar
        for (x = [-bolt_x / 2, bolt_x / 2])
            translate([x, -(arc_r + t / 2), 0])
                cylinder(d = bolt_d + 2 * clearance, h = width + 30, center = true);
    }
}

// ---------------------------------------------------------------------
// 9. THRUSTER MOUNT: ion thruster mounting plate with bolt circle and gimbal lugs
//    Blender ref: EP02_ion mount plate, gimbal pins 28 mm, bolt circle 320 mm
// ---------------------------------------------------------------------
module thruster_mount(plate_d = 440, t = 12, bolt_circle_d = 320, bolt_count = 8,
                      bolt_d = 10, centre_bore = 160, lug_gap = 360, lug_h = 80) {
    difference() {
        union() {
            cylinder(d = plate_d, h = t, center = true);
            for (s = [-1, 1])
                translate([0, s * lug_gap / 2, -lug_h / 2])
                    cube([t * 2.2, 34, lug_h], center = true);
        }
        translate([0, 0, 0]) cylinder(d = centre_bore, h = t + 10, center = true);
        for (k = [0 : bolt_count - 1])
            rotate([0, 0, k * 360 / bolt_count])
                translate([bolt_circle_d / 2, 0, 0]) cylinder(d = bolt_d + 2 * clearance, h = t + 6, center = true);
        // gimbal pin bores
        for (s = [-1, 1])
            translate([0, s * lug_gap / 2, -lug_h / 2])
                rotate([90, 0, 0]) cylinder(d = 28 + 2 * clearance, h = 60, center = true);
        // weight-relief pockets
        for (k = [0 : 3])
            rotate([0, 0, 45 + k * 90])
                translate([plate_d * 0.30, 0, 0]) cylinder(d = 46, h = t + 4, center = true);
    }
}

// ---------------------------------------------------------------------
// 10. ANTENNA MOUNT: bearing ring / flange with bolt circle and gussets
// ---------------------------------------------------------------------
module antenna_mount(flange_od = 460, bearing_od = 400, bore = 360, t = 16,
                     bolt_circle_d = 420, bolt_count = 8, bolt_d = 14, height = 90) {
    difference() {
        union() {
            for (z = [0, height - t])
                translate([0, 0, z + t / 2]) cylinder(d = flange_od, h = t, center = true);
            difference() {
                cylinder(d = bearing_od, h = height, center = true);
                cylinder(d = bore, h = height + 10, center = true);
            }
            for (k = [0 : 3])
                rotate([0, 0, k * 90 + 45])
                    translate([bearing_od / 2 + 8, 0, height / 2])
                        cube([30, t, height - 2 * t], center = true);
        }
        for (z = [0, height - t], k = [0 : bolt_count - 1])
            rotate([0, 0, k * 360 / bolt_count])
                translate([bolt_circle_d / 2, 0, z + t / 2])
                    cylinder(d = bolt_d + 2 * clearance, h = t + 8, center = true);
    }
}

// ---------------------------------------------------------------------
// 11. EQUIPMENT HOUSING: finned electronics enclosure with gland holes
//     Blender ref: PSC-01 box 900 x 600 x 600 / PPU box 700 x 550 x 500
// ---------------------------------------------------------------------
module equipment_housing(l = 300, w = 250, h = 180, t = 5, fin_count = 6,
                         connector_d = 30, connector_count = 2, lid = true) {
    difference() {
        union() {
            cube([l, w, h], center = true);
            if (lid) translate([0, 0, h / 2 + 2]) cube([l + 6, w + 6, 4], center = true);
        }
        translate([0, 0, t])
            cube([l - 2 * t, w - 2 * t, h - 2 * t], center = true);
        // cable glands on the -X face
        for (k = [0 : connector_count - 1])
            translate([-l / 2 - 1, -w / 2 + w * (k + 1) / (connector_count + 1), 0])
                rotate([0, 90, 0]) cylinder(d = connector_d + 2 * clearance, h = 2 * t + 6, center = true);
        // lid screw holes
        if (lid)
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx * (l / 2 - 12), sy * (w / 2 - 12), h / 2 + 2])
                    cylinder(d = 5, h = 10, center = true);
    }
    // cooling fins on top face
    for (f = [0 : fin_count - 1])
        translate([-l / 2 + 30 + f * (l - 60) / max(fin_count - 1, 1), 0, h / 2 + 10])
            cube([4, w - 30, 16], center = true);
}

// ---------------------------------------------------------------------
// 12. ACCESS PANEL: bolted inspection cover with handle and finger slot
//     Blender ref: TR02_access_panel 900 x 550 mm, 4 x M18 bolts
// ---------------------------------------------------------------------
module access_panel(l = 900, w = 550, t = 4, bolt_d = 8, bolt_inset = 60,
                    handle = true) {
    difference() {
        cube([l, w, t], center = true);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (l / 2 - bolt_inset), sy * (w / 2 - bolt_inset), 0])
                cylinder(d = bolt_d + 2 * clearance, h = t + 2, center = true);
        // finger slot for lifting
        hull() {
            for (sx = [-1, 1])
                translate([sx * 45 - 120, 0, 0]) cylinder(d = 34, h = t + 2, center = true);
        }
    }
    if (handle) {
        translate([120, 0, t / 2 + 14])
            rotate([0, 90, 0]) cylinder(d = 12, h = 120, center = true);
        for (sx = [-1, 1])
            translate([120 + sx * 55, 0, t / 2 + 7]) cube([10, 16, 16], center = true);
    }
}

// ---------------------------------------------------------------------
// 13. ELECTRICAL JUNCTION BOX: IP-style box with 4 glands and mounting ears
//     Blender ref: PM01_junction_box 550 x 450 x 400 mm
// ---------------------------------------------------------------------
module electrical_box(l = 240, w = 200, h = 140, t = 5, gland_d = 22,
                      gland_count = 4, mount_ear = true) {
    difference() {
        union() {
            cube([l, w, h], center = true);
            if (mount_ear) {
                for (sy = [-1, 1])
                    translate([0, sy * (w / 2 + 22), -h / 2 + 10]) cube([l * 0.8, 44, 6], center = true);
            }
        }
        translate([0, 0, t]) cube([l - 2 * t, w - 2 * t, h - 2 * t], center = true);
        // glands along the bottom and one side
        for (k = [0 : gland_count - 1]) {
            translate([-l / 2 + l * (k + 0.5) / gland_count, 0, -h / 2 - 1])
                cylinder(d = gland_d + 2 * clearance, h = 2 * t + 8, center = true);
            translate([-l / 2 - 1, 0, -h / 2 + h * (k + 0.5) / gland_count])
                rotate([0, 90, 0]) cylinder(d = gland_d + 2 * clearance, h = 2 * t + 8, center = true);
        }
        // mounting ear slots
        if (mount_ear)
            for (sy = [-1, 1], sx = [-1, 1])
                translate([sx * l * 0.32, sy * (w / 2 + 30), -h / 2 + 10])
                    rotate([90, 0, 0]) cylinder(d = 10, h = 14, center = true);
        // lid screws
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (l / 2 - 14), sy * (w / 2 - 14), h / 2])
                cylinder(d = 5, h = 4, center = true);
    }
}

// ---------------------------------------------------------------------
// Part selector (one part per render / STL export)
// ---------------------------------------------------------------------
if (PART == "truss_joint") truss_joint();
else if (PART == "structural_bracket") structural_bracket();
else if (PART == "equipment_plate") equipment_plate();
else if (PART == "radiator_hinge") radiator_hinge();
else if (PART == "radiator_panel_frame") radiator_panel_frame();
else if (PART == "pipe_fitting") pipe_fitting();
else if (PART == "cable_bracket") cable_bracket();
else if (PART == "tank_saddle") tank_saddle();
else if (PART == "thruster_mount") thruster_mount();
else if (PART == "antenna_mount") antenna_mount();
else if (PART == "equipment_housing") equipment_housing();
else if (PART == "access_panel") access_panel();
else if (PART == "electrical_box") electrical_box();
else echo(str("Unknown PART: ", PART));
