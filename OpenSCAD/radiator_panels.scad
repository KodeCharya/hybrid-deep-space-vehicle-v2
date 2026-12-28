// Thermal radiator wing: modular panels, booms, hinges, heat pipes.
// Units: millimetres. Depends on global_parameters.scad, deployment_hinges.scad.

module radiator_panel(
    length = RADIATOR__WING_LENGTH_X_M,
    span = RADIATOR__WING_SPAN_Y_M,
    thickness = RADIATOR__WING_THICKNESS_M,
    seg_x = RADIATOR__PANEL_SEGMENTS_X,
    seg_y = RADIATOR__PANEL_SEGMENTS_Y,
    heat_pipes = RADIATOR__HEAT_PIPE_COUNT_PER_WING,
    boom_r = RADIATOR__BOOM_RADIUS_M,
    gap = 80
) {
    pw = length / seg_x;
    ph = span / seg_y;

    // under-frame
    translate([0, span / 2, -70]) cube([length, span, 60], center = true);

    // modular panel segments (extends from y = 0 at root to y = span at tip)
    for (i = [0 : seg_x - 1])
        for (j = [0 : seg_y - 1]) {
            px = -length / 2 + (i + 0.5) * pw;
            py = (j + 0.5) * ph;
            translate([px, py, 0]) cube([pw - gap, ph - gap, thickness], center = true);
        }

    // root hinge bar
    translate([0, 100, 120]) rotate([0, 90, 0]) cylinder(h = length * 0.98, r = 120, center = true, $fn = 24);
    // tip rail
    translate([0, span + 60, 0]) rotate([0, 90, 0]) cylinder(h = length, r = 65, center = true, $fn = 20);
    // supporting booms along the span
    for (bx = [-length * 0.345, length * 0.345])
        translate([bx, span / 2 + 100, 0]) rotate([-90, 0, 0]) cylinder(h = span + 300, r = boom_r, center = true, $fn = 16);
    // hinges at segment boundaries
    for (i = [0 : seg_x]) {
        hx = -length / 2 + i * pw;
        translate([hx, 220, 100]) rotate([0, 90, 0]) cylinder(h = 260, r = 100, center = true, $fn = 18);
    }
    // deployment mechanism at root
    translate([0, 350, 220]) deployment_mechanism([700, 450, 350]);
    // heat pipes across panels
    for (k = [0 : heat_pipes - 1]) {
        py = span * (k + 0.5) / heat_pipes;
        translate([0, py, thickness / 2 + 45]) rotate([0, 90, 0]) cylinder(h = length * 0.97, r = 35, center = true, $fn = 10);
    }
}

// One radiator wing placed on the truss side. side = +1 (Left/+Y) or -1 (Right/-Y).
module radiator_wing(side = 1, stowed = false, offset_y = 0, cx = RADIATOR__CENTER_X_M, attach = RADIATOR__ATTACHMENT_OFFSET_Y_M) {
    sc = stowed ? SOLAR__STOWED_SCALE : 1;
    translate([cx, side * (attach + offset_y), 0])
        rotate([0, 0, (side < 0) ? 180 : 0])
            scale([1, sc, 1])
                radiator_panel();
}

module radiator_assembly(stowed = false, wing_offset_y = 0) {
    for (side = [1, -1]) radiator_wing(side, stowed, wing_offset_y);
}
