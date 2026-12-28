// High-gain dish, low-gain antennas, star trackers, cameras and LIDAR.
// Units: millimetres. Depends on global_parameters.scad, mounting_brackets.scad.

module antenna_system(
    cx = ANTENNA_HG_DISH__CENTER_X_M,
    radius = ANTENNA_HG_DISH__RADIUS_M,
    depth = ANTENNA_HG_DISH__DEPTH_M
) {
    // open dish frustum, aperture toward -X
    translate([cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = depth, r1 = radius, r2 = 220, center = true, $fn = 64);
    // dish hub
    translate([cx + depth / 2 - 50, 0, 0]) rotate([0, 90, 0]) cylinder(h = 300, r = 320, center = true, $fn = 32);
    // feed horn
    fx = cx - depth / 2 - 750;
    translate([fx, 0, 0]) rotate([0, 90, 0]) cylinder(h = 400, r1 = 220, r2 = 70, center = true, $fn = 24);
    // feed struts
    for (k = [0 : 2]) {
        a = k * 120 + 30;
        support_strut([cx - depth / 2 + 50, (radius - 150) * cos(a), (radius - 150) * sin(a)],
                      [fx, 0, 0], 30);
    }

    // low gain whip antennas
    for (k = [0 : ANTENNA__LOW_GAIN_COUNT - 1]) {
        a = k * (360 / ANTENNA__LOW_GAIN_COUNT) + 20;
        r0 = 1650;
        r1 = r0 + ANTENNA__LOW_GAIN_LENGTH_M;
        support_strut([-22900, r0 * cos(a), r0 * sin(a)],
                      [-22900, r1 * cos(a), r1 * sin(a)], 28);
    }

    // star trackers
    for (a = [35, -35]) {
        translate([-23000, 1720 * cos(a), 1720 * sin(a)]) rotate([a, 0, 0]) {
            cube([300, 340, 340], center = true);
            translate([0, 220, 0]) sphere(r = 150, $fn = 16);
        }
    }

    // optical cameras on top platform, pointing -X
    for (y = [-550, 550]) {
        translate([-27000, y, 1880]) rotate([0, 90, 0]) cylinder(h = 460, r = 160, center = true, $fn = 24);
        translate([-27420, y, 1880]) rotate([0, 90, 0]) cylinder(h = 40, r = 135, center = true, $fn = 24);
        translate([-27000, y, 1680]) cube([350, 300, 150], center = true);
    }

    // LIDAR
    lx = -25400;
    lz = 2050;
    translate([lx, 250, lz]) cube([500, 500, 120], center = true);
    translate([lx, 250, lz + 220]) cylinder(h = 340, r = 220, center = true, $fn = 28);
    translate([lx, 250, lz + 405]) cylinder(h = 30, r = 190, center = true, $fn = 28);
}
