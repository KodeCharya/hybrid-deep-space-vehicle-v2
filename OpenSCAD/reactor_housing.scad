// Nuclear reactor housing, shielding, power conversion and power conditioning.
// Conceptual external geometry only - not a validated reactor design.
// Units: millimetres. Depends on global_parameters.scad, mounting_brackets.scad.

module reactor_housing(
    cx = REACTOR__CENTER_X_M,
    len = REACTOR__LENGTH_M,
    casing_r = REACTOR__CASING_RADIUS_M,
    ring_r = REACTOR__CENTER_RING_RADIUS_M,
    radius = REACTOR__RADIUS_M
) {
    body_len = len - 1000;

    // main casing
    translate([cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = body_len, r = casing_r, center = true, $fn = 64);

    // end caps
    translate([cx - body_len / 2 - 275, 0, 0]) rotate([0, 90, 0]) cylinder(h = 550, r1 = 950, r2 = casing_r, center = true, $fn = 64);
    translate([cx + body_len / 2 + 275, 0, 0]) rotate([0, 90, 0]) cylinder(h = 550, r1 = casing_r, r2 = 950, center = true, $fn = 64);

    // central flanges (bolted rings)
    for (dx = [-1600, 0, 1600]) {
        translate([cx + dx, 0, 0]) rotate([0, 90, 0]) cylinder(h = 180, r = ring_r, center = true, $fn = 64);
    }

    // longitudinal ribs
    for (k = [0 : 9]) {
        a = k * 36 + 8;
        translate([cx, (casing_r + 50) * cos(a), (casing_r + 50) * sin(a)])
            rotate([a, 0, 0])
                cube([body_len - 400, 130, 160], center = true);
    }

    // conceptual core representation (visible when casing is cut in CAD)
    %translate([cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = len - 1500, r = radius * 0.52, center = true, $fn = 48);

    // support struts to forward truss ring
    for (k = [0 : REACTOR__SUPPORT_STRUT_COUNT - 1]) {
        a = k * (360 / REACTOR__SUPPORT_STRUT_COUNT) + 30;
        support_strut([22150, 1450 * cos(a), 1450 * sin(a)],
                      [23900, (casing_r + 100) * cos(a), (casing_r + 100) * sin(a)], 65);
    }

    // service panels
    for (a = [20, 160, 250]) {
        translate([cx + 300, (casing_r + 60) * cos(a), (casing_r + 60) * sin(a)])
            rotate([a, 0, 0])
                cube([1500, 100, 1100], center = true);
    }
    // high-voltage junction box
    translate([cx - 2000, 0, casing_r + 250]) cube([600, 800, 600], center = true);
}

module shielding_assembly(
    cx = SHIELDING__CENTER_X_M,
    radius = SHIELDING__RADIUS_M,
    thickness = SHIELDING__THICKNESS_M
) {
    // main shield disc
    translate([cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = thickness, r = radius, center = true, $fn = 64);
    // rim
    translate([cx - 280, 0, 0]) rotate([0, 90, 0]) cylinder(h = 140, r = radius + 100, center = true, $fn = 64);
    // aft conical backing
    translate([cx - 450, 0, 0]) rotate([0, 90, 0]) cylinder(h = 350, r1 = radius * 0.72, r2 = radius * 0.90, center = true, $fn = 56);
    // shield-to-truss struts
    for (k = [0 : 7]) {
        a = k * 45 + 22.5;
        support_strut([22050, 1500 * cos(a), 1500 * sin(a)],
                      [cx - 300, radius * 0.85 * cos(a), radius * 0.85 * sin(a)], 55);
    }
}

module power_conversion(
    cx = POWER_CONVERSION__CENTER_X_M,
    ring_r = POWER_CONVERSION__RING_RADIUS_M,
    count = POWER_CONVERSION__UNIT_COUNT,
    size = POWER_CONVERSION__UNIT_SIZE_M
) {
    for (k = [0 : count - 1]) {
        a = k * (360 / count) + 45;
        translate([cx, ring_r * cos(a), ring_r * sin(a)])
            rotate([a, 0, 0]) {
                cube(size, center = true);
                // converter barrel
                rotate([0, 90, 0]) cylinder(h = size[0] + 120, r = 320, center = true, $fn = 24);
            }
    }
}

module power_conditioning(
    cx = POWER_CONDITIONING__CENTER_X_M,
    ring_r = POWER_CONDITIONING__RING_RADIUS_M,
    count = POWER_CONDITIONING__BOX_COUNT,
    size = POWER_CONDITIONING__BOX_SIZE_M
) {
    for (k = [0 : count - 1]) {
        a = k * (360 / count);
        translate([cx, ring_r * cos(a), ring_r * sin(a)])
            rotate([a, 0, 0]) cube(size, center = true);
    }
}
