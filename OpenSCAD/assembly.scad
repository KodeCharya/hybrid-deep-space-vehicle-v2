// Top-level spacecraft assembly (deployed, stowed or exploded configuration).
// Units: millimetres. All modules and parameters must be included before this file.

module spacecraft_assembly(stowed = false, exploded = false, show_ntp = false) {
    // Main longitudinal truss
    structural_truss();

    // Reactor, shielding and power conversion (+X end)
    translate([exploded ? 6000 : 0, 0, 0]) reactor_housing();
    translate([exploded ? 3000 : 0, 0, 0]) shielding_assembly();
    translate([exploded ? 1000 : 0, 0, 0]) power_conversion();
    power_conditioning();

    // Thermal radiator wings
    radiator_assembly(stowed = stowed, wing_offset_y = exploded ? 4000 : 0);

    // Solar array wings
    solar_assemblies(stowed = stowed, wing_offset_y = exploded ? 3500 : 0);

    // Payload bus, antenna and sensor suite (-X end)
    translate([exploded ? -7000 : 0, 0, 0]) {
        payload_bus();
        antenna_system();
    }

    // Avionics compartments
    translate([exploded ? -3500 : 0, 0, 0]) avionics_module();

    // Electric propulsion (+X end)
    translate([exploded ? 8000 : 0, 0, 0]) electric_propulsion();

    // Power storage and distribution
    power_modules_assembly();

    // Optional, separate Nuclear Thermal Propulsion module
    if (show_ntp) {
        translate([exploded ? 8000 : 0, 0, 0]) ntp_module();
    }
}
