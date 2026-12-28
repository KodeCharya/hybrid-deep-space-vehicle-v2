// Ion thruster assembly (gimbal, discharge chamber, grid rings).
// Local origin at the gimbal mount; thruster axis along +X.
// Units: millimetres. Depends on global_parameters.scad.

module ion_thruster(
    radius = PROPULSION_ELECTRIC__ION_THRUSTER_RADIUS_M,
    length = PROPULSION_ELECTRIC__ION_THRUSTER_LENGTH_M,
    gimbal_r = PROPULSION_ELECTRIC__GIMBAL_RADIUS_M
) {
    // gimbal
    sphere(r = gimbal_r, $fn = 20);

    // thruster body (discharge chamber)
    translate([0.3 + length / 2, 0, 0]) rotate([0, 90, 0])
        cylinder(h = length, r = radius, center = true, $fn = 32);

    // rear cap
    translate([0.25, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 120, r1 = gimbal_r, r2 = radius, center = true, $fn = 28);

    // ceramic isolator ring
    translate([0.3 + length + 50, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 140, r = radius * 1.08, center = true, $fn = 32);

    // ion optics grid rings
    translate([0.3 + length + 130, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 45, r = radius * 1.18, center = true, $fn = 32);
    translate([0.3 + length + 200, 0, 0]) rotate([0, 90, 0])
        cylinder(h = 45, r = radius * 1.18, center = true, $fn = 32);

    // propellant feed inlet
    translate([0.3 + length * 0.45, radius + 90, 0]) rotate([90, 0, 0])
        cylinder(h = 200, r = 35, center = true, $fn = 12);
}
