// ============================================================================
// HYBRID NUCLEAR-SOLAR DEEP SPACE EXPLORATION VEHICLE
// Parametric OpenSCAD master model (conceptual design, units: millimetres)
//
// Usage:
//   openscad main_spacecraft.scad                 -> deployed full assembly
//   openscad -D 'CONFIG="stowed"' main_spacecraft.scad
//   openscad -D 'CONFIG="exploded"' main_spacecraft.scad
//   openscad -D 'SHOW_NTP=true' main_spacecraft.scad
//   openscad -D 'PART="ion_thruster"' main_spacecraft.scad
//   openscad -D 'PART="radiator_panel"' main_spacecraft.scad
//
// Edit Configuration/spacecraft_parameters.json, then run
// Configuration/sync_openscad.py to regenerate global_parameters.scad.
// ============================================================================

include <global_parameters.scad>
include <deployment_hinges.scad>
include <mounting_brackets.scad>
include <structural_truss.scad>
include <reactor_housing.scad>
include <radiator_panels.scad>
include <solar_array.scad>
include <payload_bus.scad>
include <antenna_system.scad>
include <propellant_tanks.scad>
include <ion_thruster.scad>
include <hall_thruster.scad>
include <power_modules.scad>
include <propulsion.scad>
include <assembly.scad>

// ---- User configuration (override with -D on the command line) ----
CONFIG = "deployed";   // "deployed" | "stowed" | "exploded"
PART = "full";         // "full" or a single component name (see below)
SHOW_NTP = false;      // include the separate optional NTP module

if (PART == "full") {
    spacecraft_assembly(
        stowed = (CONFIG == "stowed"),
        exploded = (CONFIG == "exploded"),
        show_ntp = SHOW_NTP
    );
} else if (PART == "ion_thruster") {
    ion_thruster();
} else if (PART == "hall_thruster") {
    hall_thruster();
} else if (PART == "radiator_panel") {
    radiator_panel();
} else if (PART == "solar_array") {
    solar_array();
} else if (PART == "payload_bus") {
    payload_bus();
} else if (PART == "reactor_housing") {
    reactor_housing();
} else if (PART == "shielding") {
    shielding_assembly();
} else if (PART == "power_conversion") {
    power_conversion();
} else if (PART == "antenna_system") {
    antenna_system();
} else if (PART == "deployment_hinge") {
    deployment_hinge();
} else if (PART == "mounting_bracket") {
    mounting_bracket();
} else if (PART == "propellant_tank") {
    propellant_tank();
} else if (PART == "power_module") {
    power_module();
} else if (PART == "ntp_module") {
    ntp_module();
} else if (PART == "structural_truss") {
    structural_truss();
} else {
    // unknown part: render the full assembly
    spacecraft_assembly();
}
