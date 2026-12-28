// Electric propellant tank representations and tank frame.
// Units: millimetres. Depends on global_parameters.scad.

module propellant_tank(radius = PROPULSION_ELECTRIC__PROPELLANT_TANK_RADIUS_M) {
    // spherical tank
    sphere(r = radius, $fn = 32);
    // equatorial band
    rotate([0, 90, 0]) cylinder(h = 140, r = radius + 30, center = true, $fn = 32);
    // fill / vent valve
    translate([0, 0, radius + 120]) cylinder(h = 200, r = 70, center = true, $fn = 16);
}

module propellant_tank_set(
    xs = PROPULSION_ELECTRIC__PROPELLANT_TANK_CENTERS_X_M,
    radius = PROPULSION_ELECTRIC__PROPELLANT_TANK_RADIUS_M
) {
    for (x = xs)
        for (y = [-780, 780]) {
            translate([x, y, 0]) propellant_tank(radius);
        }
    // support frame rails
    for (x = xs)
        translate([x, 0, 780]) cube([180, 1800, 140], center = true);
}
