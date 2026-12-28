// Power system: battery modules, PMAD boxes, distribution bus and junction boxes.
// Units: millimetres. Depends on global_parameters.scad.

// Generic equipment module (reusable power enclosure).
module power_module(size = [1000, 900, 700]) {
    difference() {
        cube(size, center = true);
        // shallow connector recess on top
        translate([0, 0, size[2] / 2])
            cube([size[0] * 0.45, size[1] * 0.45, size[2] * 0.12], center = true);
    }
}

module battery_module(size = POWER_SYSTEM_BATTERY__MODULE_SIZE_M) {
    power_module(size);
    // connector block
    translate([0, size[1] * 0.35, size[2] / 2 + 100]) cube([250, 350, 200], center = true);
}

module pmad_module(size = POWER_SYSTEM_PMAD__BOX_SIZE_M) {
    power_module(size);
    // two DC distribution terminals
    for (y = [-350, 350])
        translate([0, y, size[2] / 2 + 120]) cube([160, 250, 240], center = true);
}

module power_modules_assembly() {
    // battery pack below the truss
    for (x = POWER_SYSTEM_BATTERY__MODULE_CENTERS_X_M)
        translate([x, POWER_SYSTEM_BATTERY__OFFSET_Y_M, POWER_SYSTEM_BATTERY__OFFSET_Z_M])
            battery_module();

    // PMAD boxes above the truss
    for (x = POWER_SYSTEM_PMAD__CENTERS_X_M)
        translate([x, 0, POWER_SYSTEM_PMAD__OFFSET_Z_M]) pmad_module();

    // junction boxes
    for (x = [-8000, 4500, 8000, 12000, 16000])
        translate([x, 0, 1280]) cube([550, 450, 400], center = true);

    // high-voltage DC bus conduit
    translate([0, 300, 1320]) rotate([0, 90, 0]) cylinder(h = 40000, r = 55, center = true, $fn = 12);
    // conceptual bus route toward electric propulsion
    translate([12000, 300, 1320]) rotate([0, 90, 0]) cylinder(h = 20000, r = 50, center = true, $fn = 12);
}
