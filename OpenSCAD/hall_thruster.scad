// Hall-effect thruster assembly (modular alternative arrangement).
// Local origin at the gimbal mount; thruster axis along +X.
// Units: millimetres. Depends on global_parameters.scad.

module hall_thruster(
    radius = PROPULSION_ELECTRIC__HALL_THRUSTER_RADIUS_M,
    length = PROPULSION_ELECTRIC__HALL_THRUSTER_LENGTH_M
) {
    // gimbal
    sphere(r = 150, $fn = 18);

    // thruster body
    translate([0.28 + length / 2, 0, 0]) rotate([0, 90, 0])
        cylinder(h = length, r = radius, center = true, $fn = 28);

    // ceramic discharge channel ring
    translate([0.28 + length + 40, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 100, r = radius * 1.10, center = true, $fn = 28);

    // inner magnetic pole
    translate([0.28 + length + 55, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 80, r = radius * 0.45, center = true, $fn = 20);

    // propellant inlet
    translate([0.28 + length * 0.5, radius + 70, 0]) rotate([90, 0, 0])
        cylinder(h = 160, r = 28, center = true, $fn = 12);
}
