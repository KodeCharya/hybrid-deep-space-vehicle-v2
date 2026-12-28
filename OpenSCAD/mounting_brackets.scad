// Mounting brackets, supports and shared strut helper.
// Units: millimetres. Depends on global_parameters.scad.

// A simple structural strut between two points (hull of two spheres).
module support_strut(p1, p2, radius = 30) {
    hull() {
        translate(p1) sphere(r = radius, $fn = 10);
        translate(p2) sphere(r = radius, $fn = 10);
    }
}

// Corner gusset / node fitting.
module structural_node(size = 120) {
    difference() {
        cube([size, size, size], center = true);
        // bolt holes on each face
        for (ax = [0, 90, 180, 270]) {
            rotate([0, 0, ax])
                translate([size / 2, 0, 0])
                    rotate([0, 90, 0])
                        cylinder(h = size * 0.6, r = size * 0.11, center = true, $fn = 12);
        }
    }
}

// Mounting bracket with two bolt holes (printable).
module mounting_bracket(size = [300, 250, 120], hole_d = 40, thickness = 30) {
    difference() {
        cube(size, center = true);
        // bolt holes through the thin dimension
        for (sx = [-1, 1]) {
            translate([sx * size[0] * 0.28, 0, 0])
                cylinder(h = size[2] * 1.2, d = hole_d, center = true, $fn = 20);
        }
        // lightening slot
        translate([0, 0, 0])
            cube([size[0] * 0.28, size[1] * 0.4, size[2] * 1.2], center = true);
    }
}

// Clamp that attaches a boom or conduit to the truss rail.
module rail_clamp(boom_d = 90, clamp_w = 160, clamp_h = 120, clearance = 0.4) {
    difference() {
        cube([clamp_w, clamp_w, clamp_h], center = true);
        rotate([0, 90, 0])
            cylinder(h = clamp_w * 1.3, d = boom_d + 2 * clearance, center = true, $fn = 24);
        translate([0, 0, -clamp_h * 0.35])
            cube([clamp_w * 0.4, clamp_w * 1.3, clamp_h * 0.5], center = true);
    }
}

// Small fastener block / bolt head (visual only).
module bolt_head(d = 30, h = 18) {
    cylinder(h = h, d = d, $fn = 6);
}
