// Payload bus, instrument platforms, service panels and avionics compartments.
// Units: millimetres. Depends on global_parameters.scad.

module payload_bus(
    cx = PAYLOAD__CENTER_X_M,
    len = PAYLOAD__LENGTH_M,
    radius = PAYLOAD__RADIUS_M
) {
    // main bus shell
    translate([cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = len, r = radius, center = true, $fn = 64);

    // rounded end caps
    translate([cx - len / 2 - 100, 0, 0]) rotate([0, 90, 0]) cylinder(h = 550, r1 = radius, r2 = 1050, center = true, $fn = 64);
    translate([cx + len / 2 - 100, 0, 0]) rotate([0, 90, 0]) cylinder(h = 550, r1 = 1050, r2 = radius, center = true, $fn = 64);

    // gold MLI bands
    for (x = [-27400, -25200, -23000])
        translate([x, 0, 0]) rotate([0, 90, 0]) cylinder(h = 450, r = radius + 30, center = true, $fn = 64);
    // silver MLI bands
    for (x = [-26300, -24100])
        translate([x, 0, 0]) rotate([0, 90, 0]) cylinder(h = 220, r = radius + 25, center = true, $fn = 64);

    // service access panels
    for (a = [0, 90, 180, 270])
        translate([cx, (radius + 50) * cos(a), (radius + 50) * sin(a)])
            rotate([a, 0, 0]) cube([1400, 100, 1000], center = true);

    // instrument platforms
    translate([-26400, 0, radius + 180]) cube([1700, 1100, 280], center = true);
    translate([-26400, 0, -(radius + 180)]) cube([1700, 1100, 280], center = true);

    // thermal control equipment
    translate([-24100, 0, radius + 160]) cube([1000, 700, 220], center = true);
    translate([-24100, 0, -(radius + 160)]) cube([1000, 700, 220], center = true);
}

module avionics_module(
    cx = AVIONICS__CENTER_X_M,
    count = AVIONICS__MODULE_COUNT,
    size = AVIONICS__BOX_SIZE_M,
    ring_r = 1780
) {
    for (k = [0 : count - 1]) {
        a = k * (360 / count) + 45;
        translate([cx, ring_r * cos(a), ring_r * sin(a)])
            rotate([a, 0, 0])
                cube([size[0], 600, size[2]], center = true);
    }
    translate([-21800, 0, 1350]) cube([500, 600, 300], center = true);
}
