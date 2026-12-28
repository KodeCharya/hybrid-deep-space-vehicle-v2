// Electric propulsion assembly (ion + Hall thrusters, frame, PPUs) and the
// separate optional Nuclear Thermal Propulsion module.
// Units: millimetres. Depends on global_parameters.scad, ion_thruster.scad,
// hall_thruster.scad, propellant_tanks.scad, mounting_brackets.scad.

module electric_propulsion(
    frame_x = PROPULSION_ELECTRIC__THRUST_FRAME_X_M,
    ring_r = PROPULSION_ELECTRIC__RING_RADIUS_M,
    ion_count = PROPULSION_ELECTRIC__ION_THRUSTER_COUNT,
    hall_count = PROPULSION_ELECTRIC__HALL_THRUSTER_COUNT
) {
    // thrust frame ring (8 tangential segments)
    nseg = 8;
    chord = 2 * PI * ring_r / nseg * 0.97;
    for (k = [0 : nseg - 1]) {
        a = k * (360 / nseg) + 22.5;
        translate([frame_x, ring_r * cos(a), ring_r * sin(a)])
            rotate([a, 0, 0]) cube([180, 140, chord], center = true);
    }

    // frame support struts to reactor end
    for (k = [0 : 5]) {
        a = k * 60 + 30;
        support_strut([26900, 1450 * cos(a), 1450 * sin(a)],
                      [frame_x, (ring_r - 100) * cos(a), (ring_r - 100) * sin(a)], 60);
    }

    // ion thruster modules
    for (k = [0 : ion_count - 1]) {
        a = k * (360 / ion_count);
        translate([frame_x, ring_r * cos(a), ring_r * sin(a)]) ion_thruster();
    }

    // Hall thruster modules (modular alternative arrangement, outer ring)
    hr = ring_r + 420;
    for (k = [0 : hall_count - 1]) {
        a = k * (360 / hall_count) + 45;
        translate([frame_x, hr * cos(a), hr * sin(a)]) hall_thruster();
        support_strut([frame_x, (ring_r + 50) * cos(a), (ring_r + 50) * sin(a)],
                      [frame_x + 100, hr * cos(a), hr * sin(a)], 50);
    }

    // power processing unit (PPU) housings
    for (k = [0 : PROPULSION_ELECTRIC__PPU_COUNT - 1]) {
        a = k * (360 / PROPULSION_ELECTRIC__PPU_COUNT) + 45;
        translate([27600, 2000 * cos(a), 2000 * sin(a)])
            rotate([a, 0, 0]) cube(PROPULSION_ELECTRIC__PPU_BOX_SIZE_M, center = true);
    }

    // propellant tanks and feed lines
    propellant_tank_set();
    for (y = [-780, 780]) {
        support_strut([20900, y, 0], [28500, y * 1.15, 0], 40);
    }
}

// Optional Nuclear Thermal Propulsion: external conceptual representation only.
// Separate optional propulsion architecture - not interchangeable with EP.
module ntp_module(
    tank_cx = PROPULSION_NTP__TANK_CENTER_X_M,
    tank_r = PROPULSION_NTP__TANK_RADIUS_M,
    engine_cx = PROPULSION_NTP__ENGINE_CENTER_X_M,
    engine_r = PROPULSION_NTP__ENGINE_RADIUS_M,
    engine_len = PROPULSION_NTP__ENGINE_LENGTH_M,
    nozzle_x = PROPULSION_NTP__NOZZLE_X_M,
    nozzle_len = PROPULSION_NTP__NOZZLE_LENGTH_M,
    nozzle_r = PROPULSION_NTP__NOZZLE_EXIT_RADIUS_M
) {
    // H2 propellant tank
    translate([tank_cx, 0, 0]) sphere(r = tank_r, $fn = 32);
    translate([tank_cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = 200, r = tank_r + 30, center = true, $fn = 32);

    // mounting frame ring
    for (k = [0 : 7]) {
        a = k * 45 + 22.5;
        translate([30100, 1400 * cos(a), 1400 * sin(a)])
            rotate([a, 0, 0]) cube([220, 140, 1200], center = true);
    }
    for (k = [0 : 3]) {
        a = k * 90 + 45;
        support_strut([30100, 1350 * cos(a), 1350 * sin(a)],
                      [tank_cx + 600, 900 * cos(a), 900 * sin(a)], 60);
        support_strut([30600, 1200 * cos(a), 1200 * sin(a)],
                      [engine_cx - 1000, engine_r * 0.9 * cos(a), engine_r * 0.9 * sin(a)], 50);
    }

    // feed lines
    for (y = [-450, 450]) {
        support_strut([tank_cx + 900, y, 0], [33000, y, 0], 60);
    }

    // engine housing (external representation)
    translate([engine_cx, 0, 0]) rotate([0, 90, 0]) cylinder(h = engine_len, r = engine_r, center = true, $fn = 48);
    for (dx = [-900, 0, 900])
        translate([engine_cx + dx, 0, 0]) rotate([0, 90, 0]) cylinder(h = 160, r = engine_r + 80, center = true, $fn = 48);
    translate([engine_cx - 200, engine_r + 350, 0]) cube([700, 500, 500], center = true);

    // nozzle (open cone expanding toward +X exit)
    translate([nozzle_x - nozzle_len / 2, 0, 0]) rotate([0, 90, 0])
        cylinder(h = nozzle_len, r1 = 400, r2 = nozzle_r, center = true, $fn = 64);
}
