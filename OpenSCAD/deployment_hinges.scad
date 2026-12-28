// Deployment hinges, rotation joints and release mechanisms.
// Units: millimetres. Depends on global_parameters.scad.

// Hinge knuckle with pin and mounting lug (printable, clearance for a pin).
module deployment_hinge(hinge_radius = 120, length = 260, lug_size = [0.75, 0.9, 1.2], clearance = 0.4) {
    // knuckle barrel
    rotate([0, 90, 0])
        cylinder(h = length * 0.62, r = hinge_radius, center = true, $fn = 28);
    // mounting lug
    translate([0, hinge_radius * 1.35, 0])
        cube([length * lug_size[0], hinge_radius * lug_size[1], hinge_radius * lug_size[2]], center = true);
    // hinge pin (separate slice friendly, with clearance)
    rotate([0, 90, 0])
        cylinder(h = length * 1.15, r = hinge_radius * 0.30 + clearance, center = true, $fn = 16);
    // pin head
    translate([length * 0.60, 0, 0])
        rotate([0, 90, 0])
            cylinder(h = 24, r = hinge_radius * 0.45, center = true, $fn = 16);
}

// Articulated rotation joint for a solar array boom.
module rotation_joint(radius = 170, pin_d = 90, clearance = 0.4) {
    difference() {
        sphere(r = radius, $fn = 24);
        rotate([0, 90, 0])
            cylinder(h = radius * 3, d = pin_d + 2 * clearance, center = true, $fn = 18);
    }
}

// Spring-driven release / deployment actuator housing.
module deployment_mechanism(size = [700, 450, 350]) {
    difference() {
        cube(size, center = true);
        // actuator barrel recess
        translate([0, 0, size[2] * 0.18])
            cylinder(h = size[2] * 0.8, d = size[1] * 0.42, center = true, $fn = 20);
        // mounting holes
        for (sx = [-1, 1]) {
            translate([sx * size[0] * 0.36, 0, 0])
                cylinder(h = size[2] * 1.2, d = 38, center = true, $fn = 14);
        }
    }
}

// Generic clevis bracket used at boom roots.
module clevis_bracket(width = 260, height = 220, pin_d = 60, clearance = 0.4) {
    difference() {
        cube([width, width * 0.6, height], center = true);
        rotate([0, 90, 0])
            cylinder(h = width * 1.3, d = pin_d + 2 * clearance, center = true, $fn = 18);
    }
}
