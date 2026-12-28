// Deployable solar array wings with photovoltaic panel grids and deployment hardware.
// Units: millimetres. Depends on global_parameters.scad, deployment_hinges.scad.

module solar_array(
    length = SOLAR__WING_LENGTH_X_M,
    span = SOLAR__WING_SPAN_Y_M,
    thickness = SOLAR__WING_THICKNESS_M,
    seg_x = SOLAR__PANEL_SEGMENTS_X,
    seg_y = SOLAR__PANEL_SEGMENTS_Y,
    gap = 60
) {
    pw = length / seg_x;
    ph = span / seg_y;

    // panel frame plate
    translate([0, span / 2, -45]) cube([length, span, 30], center = true);

    // individual photovoltaic cell grids
    for (i = [0 : seg_x - 1])
        for (j = [0 : seg_y - 1]) {
            px = -length / 2 + (i + 0.5) * pw;
            py = (j + 0.5) * ph;
            translate([px, py, 0]) cube([pw - gap, ph - gap, thickness], center = true);
        }

    // central boom along the span
    translate([0, span / 2 + 120, -100]) rotate([-90, 0, 0]) cylinder(h = span + 250, r = SOLAR__BOOM_RADIUS_M, center = true, $fn = 16);
    // root hinge and rotation joint
    translate([0, 120, -50]) rotate([0, 90, 0]) cylinder(h = 550, r = SOLAR__HINGE_RADIUS_M, center = true, $fn = 22);
    translate([0, 60, 0]) sphere(r = 170, $fn = 20);
    // electrical harness along the boom
    translate([160, span / 2, -90]) rotate([-90, 0, 0]) cylinder(h = span * 0.95, r = 25, center = true, $fn = 10);
}

module solar_wing(side = 1, cx = -15000, stowed = false, offset_y = 0, attach = SOLAR__ATTACHMENT_OFFSET_Y_M) {
    sc = stowed ? SOLAR__STOWED_SCALE : 1;
    translate([cx, side * (attach + offset_y), 0])
        rotate([0, 0, (side < 0) ? 180 : 0])
            scale([1, sc, 1])
                solar_array();
}

module solar_assemblies(stowed = false, wing_offset_y = 0) {
    for (cx = SOLAR__WING_CENTERS_X_M)
        for (side = [1, -1])
            solar_wing(side, cx, stowed, wing_offset_y);
}
