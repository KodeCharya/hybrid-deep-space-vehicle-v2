// Main longitudinal space-frame truss.
// Units: millimetres. Depends on global_parameters.scad, mounting_brackets.scad.

module structural_truss(
    x0 = OVERALL__TRUSS_START_X_M,
    x1 = OVERALL__TRUSS_END_X_M,
    cross_section = OVERALL__TRUSS_CROSS_SECTION_M,
    beam = OVERALL__TRUSS_BEAM_SIZE_M,
    bay_spacing = OVERALL__TRUSS_BAY_SPACING_M,
    include_diagonals = true,
    include_conduits = true,
    include_rails = true
) {
    h = cross_section / 2;
    L = x1 - x0;
    xc = (x0 + x1) / 2;
    nbays = round(L / bay_spacing);
    sp = L / nbays;

    // 4 primary longitudinal longerons
    for (sy = [-1, 1])
        for (sz = [-1, 1])
            translate([xc, sy * h, sz * h])
                cube([L, beam, beam], center = true);

    // transverse frames
    for (i = [0 : nbays]) {
        xi = x0 + i * sp;
        translate([xi, 0, h])  cube([beam * 0.8, 2 * h, beam * 0.72], center = true);
        translate([xi, 0, -h]) cube([beam * 0.8, 2 * h, beam * 0.72], center = true);
        translate([xi, h, 0])  cube([beam * 0.8, beam * 0.72, 2 * h], center = true);
        translate([xi, -h, 0]) cube([beam * 0.8, beam * 0.72, 2 * h], center = true);
    }

    // diagonal bracing on the 4 faces (alternating zig-zag)
    if (include_diagonals) {
        drad = beam * 0.30;
        for (i = [0 : nbays - 1]) {
            xa = x0 + i * sp;
            xb = xa + sp;
            s = (i % 2 == 0) ? 1 : -1;
            for (sy = [-1, 1])
                support_strut([xa, sy * h, s * h], [xb, sy * h, -s * h], drad);
            for (sz = [-1, 1])
                support_strut([xa, s * h, sz * h], [xb, -s * h, sz * h], drad);
        }
    }

    // interface rings at both ends
    translate([x0, 0, 0]) rotate([0, 90, 0]) cylinder(h = 160, r = 1650, center = true, $fn = 48);
    translate([x1, 0, 0]) rotate([0, 90, 0]) cylinder(h = 160, r = 1650, center = true, $fn = 48);

    // routed cable conduits and thermal pipes
    if (include_conduits) {
        translate([xc, 500, h - 20]) rotate([0, 90, 0]) cylinder(h = L - 1000, r = 45, center = true, $fn = 12);
        translate([xc, -500, h - 20]) rotate([0, 90, 0]) cylinder(h = L - 1000, r = 45, center = true, $fn = 12);
        translate([xc, 0, h - 30]) rotate([0, 90, 0]) cylinder(h = L - 1000, r = 55, center = true, $fn = 12);
        translate([xc, 850, -h + 50]) rotate([0, 90, 0]) cylinder(h = L - 1000, r = 50, center = true, $fn = 12);
    }

    // payload / equipment mount rails
    if (include_rails) {
        for (xi = [-18000 : 3000 : 12000]) {
            translate([xi, h + 150, -h]) cube([140, 300, 140], center = true);
        }
    }
}
