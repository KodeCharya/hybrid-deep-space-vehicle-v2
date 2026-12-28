#!/usr/bin/env python3
"""V2 master engineering database builder (Phase 2).

Single source of truth for masses, power, heat, interfaces and assumptions.
Writes:
  Configuration/master_parameters.json
  Configuration/component_mass_budget.csv
  Configuration/power_budget.csv
  Configuration/thermal_budget.csv
  Configuration/subsystem_interfaces.json
  Configuration/engineering_assumptions.json

Every mass / performance number is either:
  - ARTICLE       : taken from the reference article / V1 configuration
  - LITERATURE    : typical value from open literature range
  - ASSUMPTION    : conceptual estimate by the design team (labelled, with confidence)

No value is a validated analysis result. SI units throughout.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_DIR = os.path.join(ROOT, "Configuration")

with open(os.path.join(CFG_DIR, "spacecraft_parameters.json"), "r", encoding="utf-8") as f:
    V1 = json.load(f)

# ---------------------------------------------------------------------------
# Assumption register (every assumed value carries an ID and a confidence)
# ---------------------------------------------------------------------------
ASSUMPTIONS = [
    dict(id="A-001", text="Gross mass reference range 20-50 t; nominal wet mass target 24.3 t.",
         value="20000-50000", unit="kg", category="requirement", source="Article (KodeCharya)",
         confidence="High", validation="Mass budget reconciliation (Physics/budgets.py)"),
    dict(id="A-002", text="Reactor electrical output range 50-300 kWe; reference point 200 kWe gross.",
         value=200.0, unit="kWe", category="requirement", source="Article", confidence="High",
         validation="Power budget closure"),
    dict(id="A-003", text="Radiator reference ratio about 130 m2 per 100 kWe at 500 K.",
         value=130.0, unit="m2/100kWe", category="requirement", source="Article", confidence="Medium",
         validation="Stefan-Boltzmann recalculation (Physics/thermal_radiator.py)"),
    dict(id="A-004", text="Nominal reactor thermal power 800 kWth and gross conversion efficiency 20-35% (reference 25%).",
         value=0.25, unit="-", category="assumption", source="Conceptual energy balance", confidence="Low",
         validation="Efficiency sensitivity study; requires Brayton cycle specialist model"),
    dict(id="A-005", text="Reactor module dry mass 2200 kg (vessel, reflector housing, support structure).",
         value=2200.0, unit="kg", category="assumption", source="Conceptual estimate", confidence="Low",
         validation="Would need reactor vendor mass data"),
    dict(id="A-006", text="Radiation shield mass 1800 kg (conceptual dense shield disc, 5.2 m diameter).",
         value=1800.0, unit="kg", category="assumption", source="Conceptual estimate", confidence="Low",
         validation="Would need neutron/gamma transport and shield material data"),
    dict(id="A-007", text="Power conversion mass 350 kg per unit (4 units incl. turbo-alternator).",
         value=350.0, unit="kg", category="assumption", source="Conceptual estimate", confidence="Low",
         validation="Brayton component vendor data"),
    dict(id="A-008", text="Radiator areal mass 9 kg/m2 including heat pipes, headers and coating.",
         value=9.0, unit="kg/m2", category="literature", source="Typical space radiator range 5-15 kg/m2",
         confidence="Medium", validation="Hardware survey"),
    dict(id="A-009", text="Truss mass 650 kg (560 kg computed from FE element geometry + 90 kg fittings).",
         value=650.0, unit="kg", category="calculated", source="Physics/structural_fe.py geometry",
         confidence="Medium", validation="FE element geometry, independent mass check"),
    dict(id="A-010", text="Solar array areal mass 4.2 kg/m2 (96 m2 total, 4 wings).",
         value=4.2, unit="kg/m2", category="literature", source="Typical rigid deployable array range 3-6 kg/m2",
         confidence="Medium", validation="Array vendor data"),
    dict(id="A-011", text="Payload bus and instruments mass 1200 kg.",
         value=1200.0, unit="kg", category="assumption", source="Conceptual estimate", confidence="Low",
         validation="Payload definition not fixed"),
    dict(id="A-012", text="Battery specific energy 120 Wh/kg at pack level (100 kWh -> 833 kg).",
         value=120.0, unit="Wh/kg", category="literature", source="Li-ion space cell range 100-175 Wh/kg",
         confidence="Medium", validation="Cell vendor data"),
    dict(id="A-013", text="Xenon storage density 1130 kg/m3 (2000 kg per 1.77 m3 tank).",
         value=1130.0, unit="kg/m3", category="assumption", source="Supercritical Xe storage estimate",
         confidence="Low", validation="Tank pressure/temperature design needed"),
    dict(id="A-014", text="Ion thruster efficiency 0.65 at Isp 3000 s; Hall thruster efficiency 0.55 at Isp 1800 s.",
         value="0.65 / 0.55", unit="-", category="assumption", source="Within published thruster ranges",
         confidence="Low", validation="Generic model, not a qualified thruster"),
    dict(id="A-015", text="EP power allocation: 6 ion x 20 kWe + 4 Hall x 12.5 kWe = 170 kWe.",
         value=170.0, unit="kWe", category="assumption", source="Conceptual allocation", confidence="Low",
         validation="Power budget"),
    dict(id="A-016", text="Optional NTP module: separate engine, 10 kN thrust, Isp 900 s, 7.24 m3 LH2 tank (512 kg).",
         value="10 kN / 900 s", unit="-", category="assumption", source="Conceptual NTR-class estimate",
         confidence="Low", validation="Separate propulsion architecture, not combined with EP"),
    dict(id="A-017", text="Structural load case: 1.0 g axial at reactor-end mass plus 0.2 g lateral.",
         value="1.0 g / 0.2 g", unit="g", category="assumption", source="Conceptual handling limit case",
         confidence="Low", validation="Linear-elastic bar FE (Physics/structural_fe.py)"),
    dict(id="A-018", text="Radiator surface emissivity 0.90, view factor 0.85, two-sided radiation, T_space 3 K.",
         value="0.90 / 0.85", unit="-", category="literature", source="Typical coated radiator surface",
         confidence="Medium", validation="Thermal model sensitivity"),
    dict(id="A-019", text="Mission case: start in circular 1 AU heliocentric orbit, tangential low thrust, no gravity assists.",
         value="1 AU circular", unit="-", category="assumption", source="Conceptual mission case",
         confidence="Low", validation="Planar spiral ODE integration (Simulation/mission_simulation.py)"),
    dict(id="A-020", text="Battery depth of discharge 80%, round-trip efficiency 0.90, emergency reserve 20 kWh.",
         value="80% / 0.90", unit="-", category="assumption", source="Conceptual EPS design", confidence="Low",
         validation="Energy storage calculation"),
    dict(id="A-021", text="Solar cell efficiency 30%, packing factor 0.90, degradation 2.5%/yr, wiring losses 5%, BOL.",
         value="0.30", unit="-", category="assumption", source="Typical III-V multi-junction range",
         confidence="Medium", validation="Solar power model at several distances"),
    dict(id="A-022", text="Component operating temperature windows are conceptual (e.g. PC 600-900 K, radiator 400-600 K).",
         value="see components", unit="K", category="assumption", source="Conceptual estimate", confidence="Low",
         validation="Thermal control specialist review required"),
    dict(id="A-023", text="Dry mass margin 20% on dry mass (conceptual system margin).",
         value=0.20, unit="-", category="assumption", source="Conceptual margin policy", confidence="Medium",
         validation="Mass budget report"),
    dict(id="A-024", text="Electric propellant load 8000 kg Xenon (4 tanks x 2000 kg).",
         value=8000.0, unit="kg", category="assumption", source="Conceptual propellant allocation", confidence="Low",
         validation="Mission simulation propellant budget"),
    dict(id="A-025", text="Primary DC bus voltage 600-1000 VDC (design window, 800 VDC reference).",
         value=800.0, unit="VDC", category="assumption", source="Conceptual PMAD architecture", confidence="Low",
         validation="PMAD design review, not built"),
    dict(id="A-026", text="Radiator loop coolant flow 2.2 kg/s (water-glycol or liquid metal alternative) at 620 K inlet.",
         value=2.2, unit="kg/s", category="assumption", source="First-order heat transport estimate",
         confidence="Low", validation="Heat transport check in thermal model"),
]

# ---------------------------------------------------------------------------
# Component database
# ---------------------------------------------------------------------------
# center: approximate component centre of mass in spacecraft coordinates [m]
# temps: operating temperature range [K]
# mass_source: class of the mass value
COMPONENTS = [
    dict(id="R-01", name="Nuclear Reactor Module", subsystem="Nuclear power", parent="TR-01",
         qty=1, mass_kg=2200.0, mass_source="ASSUMPTION A-005", center_m=[26.2, 0.0, 0.0],
         dimensions_m={"length": 5.4, "diameter": 2.6, "casing_diameter": 2.84},
         material="Refractory alloy / ceramic casing representation",
         temp_range_K=[900.0, 1300.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["PC-01 thermal/electrical interface (conceptual)"],
         mechanical_interfaces=["SH-01 shield mount", "TR-01 forward ring", "PC-01 support structure"],
         fluid_interfaces=["Primary coolant loop -> PC-01 heat exchanger (conceptual)"],
         mounting_location="Forward (+X) truss interface ring at x = +22.0 m",
         status="CONCEPTUAL", source="A-005, V1 configuration", confidence="Low"),
    dict(id="SH-01", name="Radiation Shielding Assembly", subsystem="Nuclear power", parent="R-01",
         qty=1, mass_kg=1800.0, mass_source="ASSUMPTION A-006", center_m=[23.3, 0.0, 0.0],
         dimensions_m={"thickness": 0.55, "diameter": 5.2},
         material="Dense metallic shield representation",
         temp_range_K=[300.0, 700.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=[], mechanical_interfaces=["R-01 mount", "TR-01 forward ring struts"],
         fluid_interfaces=["Conceptual cooling line (not modelled)"],
         mounting_location="Between reactor and power conversion, x = 23.3 m",
         status="CONCEPTUAL", source="A-006, V1 configuration", confidence="Low"),
    dict(id="PC-01", name="Power Conversion System (Brayton units)", subsystem="Nuclear power", parent="R-01",
         qty=4, mass_kg=1400.0, mass_source="ASSUMPTION A-007 (350 kg/unit)", center_m=[22.0, 0.0, 0.0],
         dimensions_m={"unit_length": 0.95, "unit_width": 0.8, "unit_height": 0.8, "ring_radius": 1.75},
         material="Titanium / high-temperature alloy",
         temp_range_K=[600.0, 900.0], power_generation_kwe=200.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["PCS-01 AC/DC conditioning", "PM-01 bus"],
         mechanical_interfaces=["R-01 primary loop", "TR-01 aft ring", "Secondary loop to RD-01"],
         fluid_interfaces=["Primary loop (reactor coolant)", "Secondary loop -> radiator headers"],
         mounting_location="Ring around x = 22.0 m, rho = 1.75 m",
         status="CONCEPTUAL", source="A-004, A-007", confidence="Low"),
    dict(id="PCS-01", name="Power Conditioning Electronics", subsystem="Electrical power", parent="TR-01",
         qty=4, mass_kg=480.0, mass_source="ASSUMPTION (120 kg/box)", center_m=[20.4, 0.0, 0.0],
         dimensions_m={"box_length": 0.9, "box_width": 0.6, "box_height": 0.6},
         material="Aluminium alloy enclosure",
         temp_range_K=[250.0, 350.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=4.0, heat_rejection_kw=4.0,
         electrical_interfaces=["PC-01 input", "PM-01 bus output", "EP-01 PPU feed"],
         mechanical_interfaces=["TR-01 mounting brackets"],
         fluid_interfaces=["Cold plate to thermal loop"],
         mounting_location="x = 20.4 m, rho = 1.5 m",
         status="CONCEPTUAL", source="V1 configuration", confidence="Low"),
    dict(id="TR-01", name="Main Structural Truss", subsystem="Structure", parent=None,
         qty=1, mass_kg=650.0, mass_source="CALCULATED A-009", center_m=[0.0, 0.0, 0.0],
         dimensions_m={"length": 44.0, "cross_section": 2.2, "bay_spacing": 2.5, "bays": 18},
         material="Carbon-fibre composite tubes / titanium fittings",
         temp_range_K=[120.0, 400.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["Cable trays (PM-01 harness)"],
         mechanical_interfaces=["R-01 ring", "PB-01 ring", "RD-01 mounts", "SA-01 mounts", "PT-01 mounts"],
         fluid_interfaces=["Thermal loop line supports"],
         mounting_location="Primary load path x = -22.0 to +22.0 m",
         status="CONCEPTUAL", source="A-009", confidence="Medium"),
    dict(id="RD-01", name="Thermal Radiator Assembly", subsystem="Thermal", parent="TR-01",
         qty=1, mass_kg=2340.0, mass_source="LITERATURE A-008 x 260 m2", center_m=[15.0, 0.0, 0.0],
         dimensions_m={"wing_length": 13.0, "wing_span": 10.0, "wings": 2, "area_m2": 260.0},
         material="Composite panel with high-emissivity coating and embedded heat pipes",
         temp_range_K=[400.0, 600.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=617.5,
         electrical_interfaces=["Temperature sensor harness"],
         mechanical_interfaces=["TR-01 mounting brackets at x = 9-21 m", "Heat transport loop"],
         fluid_interfaces=["Secondary coolant loop, supply/return headers"],
         mounting_location="Two wings at x = 15.0 m, y = +/-1.15 m",
         status="CONCEPTUAL", source="A-003, A-008, A-018", confidence="Medium"),
    dict(id="TH-01", name="Thermal Control Loop Hardware", subsystem="Thermal", parent="TR-01",
         qty=1, mass_kg=280.0, mass_source="ASSUMPTION (pumps, HX, accumulators, pipes)", center_m=[17.0, 0.0, 0.0],
         dimensions_m={"loop_length_est": 60.0, "pump_units": 2},
         material="Titanium / stainless steel",
         temp_range_K=[280.0, 700.0], power_generation_kwe=0.0, power_consumption_kwe=8.0,
         heat_generation_kw=8.0, heat_rejection_kw=8.0,
         electrical_interfaces=["PM-01 auxiliary supply"],
         mechanical_interfaces=["TR-01 mounts", "PC-01 heat exchanger", "RD-01 headers"],
         fluid_interfaces=["Secondary loop coolant"],
         mounting_location="Along truss x = 15-22 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="SA-01", name="Solar Array Assembly", subsystem="Electrical power", parent="TR-01",
         qty=4, mass_kg=403.2, mass_source="LITERATURE A-010 x 96 m2", center_m=[-10.5, 0.0, 0.0],
         dimensions_m={"wing_length": 8.0, "wing_span": 3.0, "wings": 4, "area_m2": 96.0},
         material="III-V multi-junction cells on composite substrate",
         temp_range_K=[150.0, 350.0], power_generation_kwe=30.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["Solar harness to PM-01 (via SADA)", "SADA drive power"],
         mechanical_interfaces=["TR-01 brackets at x = -15.0 and -6.0 m"],
         fluid_interfaces=[],
         mounting_location="4 wings on truss at x = -15.0, -6.0 m",
         status="CONCEPTUAL", source="A-010, A-021", confidence="Medium"),
    dict(id="PB-01", name="Payload Bus and Instruments", subsystem="Payload", parent="TR-01",
         qty=1, mass_kg=1200.0, mass_source="ASSUMPTION A-011", center_m=[-25.2, 0.0, 0.0],
         dimensions_m={"length": 6.4, "diameter": 3.0},
         material="Aluminium honeycomb bus with white coating / MLI",
         temp_range_K=[200.0, 320.0], power_generation_kwe=0.0, power_consumption_kwe=3.0,
         heat_generation_kw=3.0, heat_rejection_kw=3.0,
         electrical_interfaces=["PM-01 bus feed", "AV-01 data bus", "AN-01 RF"],
         mechanical_interfaces=["TR-01 aft ring", "AN-01 dish mount", "SENS mounts"],
         fluid_interfaces=["Payload thermal loop (conceptual)"],
         mounting_location="x = -25.2 m",
         status="CONCEPTUAL", source="A-011", confidence="Low"),
    dict(id="AV-01", name="Avionics Module", subsystem="Avionics", parent="PB-01",
         qty=4, mass_kg=160.0, mass_source="ASSUMPTION (40 kg/module)", center_m=[-23.4, 0.0, 0.0],
         dimensions_m={"module_size": [0.9, 1.0, 0.8], "count": 4},
         material="Aluminium enclosure / electronics",
         temp_range_K=[250.0, 330.0], power_generation_kwe=0.0, power_consumption_kwe=1.5,
         heat_generation_kw=1.5, heat_rejection_kw=1.5,
         electrical_interfaces=["PM-01 feed", "Data bus to payload/sensors/EP"],
         mechanical_interfaces=["PB-01 avionics bay"],
         fluid_interfaces=["Cold plate loop"],
         mounting_location="x = -23.4 m, rho = 1.78 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="AN-01", name="Antennas and Communications", subsystem="Communications", parent="PB-01",
         qty=1, mass_kg=150.0, mass_source="ASSUMPTION (HGA + LGA set)", center_m=[-28.9, 0.0, 0.0],
         dimensions_m={"hga_diameter": 4.0, "hga_depth": 0.7, "lga_count": 4},
         material="Carbon-fibre dish / metallic RF",
         temp_range_K=[150.0, 330.0], power_generation_kwe=0.0, power_consumption_kwe=0.8,
         heat_generation_kw=0.8, heat_rejection_kw=0.8,
         electrical_interfaces=["RF feed", "AV-01 data", "PM-01 power"],
         mechanical_interfaces=["PB-01 forward face gimbal"],
         fluid_interfaces=[],
         mounting_location="x = -28.9 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="SENS-01", name="Star Trackers", subsystem="Sensors", parent="PB-01",
         qty=2, mass_kg=14.0, mass_source="ASSUMPTION", center_m=[-23.0, 0.0, 0.0],
         dimensions_m={"housing": [0.30, 0.34, 0.34], "count": 2},
         material="Titanium housing / optical baffle",
         temp_range_K=[250.0, 320.0], power_generation_kwe=0.0, power_consumption_kwe=0.04,
         heat_generation_kw=0.04, heat_rejection_kw=0.04,
         electrical_interfaces=["AV-01 data", "PM-01 power"],
         mechanical_interfaces=["PB-01 optical bench"],
         fluid_interfaces=[],
         mounting_location="x = -23.0 m, r = 1.72 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="SENS-02", name="Optical Cameras", subsystem="Sensors", parent="PB-01",
         qty=2, mass_kg=12.0, mass_source="ASSUMPTION", center_m=[-27.0, 0.0, 1.88],
         dimensions_m={"diameter": 0.32, "length": 0.46, "count": 2},
         material="Aluminium housing / glass optics",
         temp_range_K=[200.0, 320.0], power_generation_kwe=0.0, power_consumption_kwe=0.08,
         heat_generation_kw=0.08, heat_rejection_kw=0.08,
         electrical_interfaces=["AV-01 data", "PM-01 power"],
         mechanical_interfaces=["PB-01 instrument platform"],
         fluid_interfaces=[],
         mounting_location="Payload top platform x = -27.0 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="SENS-04", name="LIDAR Sensor", subsystem="Sensors", parent="PB-01",
         qty=1, mass_kg=14.0, mass_source="ASSUMPTION", center_m=[-25.4, 0.25, 2.05],
         dimensions_m={"diameter": 0.44, "length": 0.35},
         material="Aluminium housing / optical aperture",
         temp_range_K=[200.0, 320.0], power_generation_kwe=0.0, power_consumption_kwe=0.10,
         heat_generation_kw=0.15, heat_rejection_kw=0.15,
         electrical_interfaces=["AV-01 data", "PM-01 power"],
         mechanical_interfaces=["PB-01 instrument platform"],
         fluid_interfaces=[],
         mounting_location="Payload top platform x = -25.4 m",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="EP-01", name="Electric Propulsion Assembly", subsystem="Electric propulsion", parent="TR-01",
         qty=1, mass_kg=520.0, mass_source="ASSUMPTION (thrusters + PPU + frame)", center_m=[28.0, 0.0, 0.0],
         dimensions_m={"thrust_frame_x": 28.6, "ring_radius": 2.55, "ion_count": 6, "hall_count": 4},
         material="Titanium frame / ceramic discharge chambers / magnetic circuit steel",
         temp_range_K=[300.0, 600.0], power_generation_kwe=0.0, power_consumption_kwe=170.0,
         heat_generation_kw=64.5, heat_rejection_kw=64.5,
         electrical_interfaces=["PPU feed from PM-01 (170 kWe allocation)", "AV-01 throttle command"],
         mechanical_interfaces=["TR-01 forward ring", "PT-01 feed lines"],
         fluid_interfaces=["Xenon feed at low pressure"],
         mounting_location="Thrust frame x = 28.6 m, ring radius 2.55 m",
         status="CONCEPTUAL", source="A-014, A-015", confidence="Low"),
    dict(id="PT-01", name="Electric Propellant Tank Set", subsystem="Electric propulsion", parent="TR-01",
         qty=4, mass_kg=480.0, mass_source="ASSUMPTION (120 kg/tank)", center_m=[19.9, 0.0, 0.0],
         dimensions_m={"tank_radius": 0.75, "tank_volume_m3": 1.767, "count": 4, "propellant_kg": 8000.0},
         material="Titanium tank with MLI blanket",
         temp_range_K=[280.0, 350.0], power_generation_kwe=0.0, power_consumption_kwe=0.05,
         heat_generation_kw=0.05, heat_rejection_kw=0.05,
         electrical_interfaces=["Tank heaters / pressure transducers (AV-01)"],
         mechanical_interfaces=["TR-01 support frame", "EP-01 feed lines"],
         fluid_interfaces=["Xenon feed to EP-01 gas distributors", "Fill/drain service port"],
         mounting_location="x = 19.4, 20.4 m; y = +/-0.78 m",
         status="CONCEPTUAL", source="A-013, A-024", confidence="Low"),
    dict(id="PM-01", name="Power Management and Distribution", subsystem="Electrical power", parent="TR-01",
         qty=3, mass_kg=180.0, mass_source="ASSUMPTION (60 kg/box)", center_m=[-2.8, 0.0, 1.45],
         dimensions_m={"box_size": [1.1, 0.9, 0.7], "count": 3, "bus_voltage_vdc": 800.0},
         material="Aluminium alloy enclosure / high-voltage electronics",
         temp_range_K=[250.0, 350.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=4.0, heat_rejection_kw=4.0,
         electrical_interfaces=["PCS-01 input", "ES-01 battery bus", "EP-01 PPU", "SA-01 solar input",
                                 "AV-01 / payload / thermal auxiliaries"],
         mechanical_interfaces=["TR-01 upper mounting rail"],
         fluid_interfaces=["Cold plate (conceptual)"],
         mounting_location="x = -4.0 to -1.6 m, z = +1.45 m",
         status="CONCEPTUAL", source="A-025", confidence="Low"),
    dict(id="ES-01", name="Energy Storage System", subsystem="Electrical power", parent="TR-01",
         qty=4, mass_kg=833.3, mass_source="LITERATURE A-012 (100 kWh / 120 Wh/kg)", center_m=[0.3, 0.0, -1.45],
         dimensions_m={"module_size": [1.0, 0.9, 0.7], "count": 4, "capacity_kwh": 100.0},
         material="Aluminium enclosure / lithium-ion cells",
         temp_range_K=[250.0, 320.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.2, heat_rejection_kw=0.2,
         electrical_interfaces=["PM-01 battery bus (charge/discharge)", "AV-01 BMS data"],
         mechanical_interfaces=["TR-01 lower mounting rail"],
         fluid_interfaces=[],
         mounting_location="x = -1.5 to 2.1 m, z = -1.45 m",
         status="CONCEPTUAL", source="A-012, A-020", confidence="Medium"),
    dict(id="HAR-01", name="Harness and Electrical Conduits", subsystem="Electrical power", parent="TR-01",
         qty=1, mass_kg=320.0, mass_source="ASSUMPTION (approx. 4% of dry mass)", center_m=[3.0, 0.0, 0.6],
         dimensions_m={"main_bus_length": 40.0, "conduit_diameter": 0.09},
         material="Copper / aluminium conductors, PTFE insulation",
         temp_range_K=[200.0, 400.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["All electrical boxes"],
         mechanical_interfaces=["TR-01 cable trays"],
         fluid_interfaces=[],
         mounting_location="Along truss cable trays",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="MLI-01", name="Thermal Blankets and Insulation", subsystem="Thermal", parent="TR-01",
         qty=1, mass_kg=150.0, mass_source="ASSUMPTION", center_m=[-5.0, 0.0, 0.0],
         dimensions_m={"covered_area_est_m2": 60.0},
         material="Gold / silver multilayer insulation",
         temp_range_K=[120.0, 600.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=[],
         mechanical_interfaces=["Payload bus", "tanks", "reactor/PC surfaces"],
         fluid_interfaces=[],
         mounting_location="Payload, tanks, power conversion",
         status="CONCEPTUAL", source="Assumption", confidence="Low"),
    dict(id="NTP-01", name="Optional Nuclear Thermal Propulsion Module", subsystem="Optional NTP",
         parent=None, qty=1, mass_kg=2500.0, mass_source="ASSUMPTION (separate optional module)",
         center_m=[34.0, 0.0, 0.0],
         dimensions_m={"engine_length": 2.4, "engine_diameter": 1.6, "nozzle_exit_radius": 1.6,
                       "nozzle_length": 1.8, "tank_radius": 1.2, "tank_volume_m3": 7.24},
         material="Titanium / refractory nozzle / MLI",
         temp_range_K=[300.0, 1500.0], power_generation_kwe=0.0, power_consumption_kwe=0.0,
         heat_generation_kw=0.0, heat_rejection_kw=0.0,
         electrical_interfaces=["Separate engine controller (conceptual)"],
         mechanical_interfaces=["Separate optional thrust structure (not combined with EP-01)"],
         fluid_interfaces=["LH2 tank 7.24 m3 (512 kg at 70.8 kg/m3)", "Valves / feed system"],
         mounting_location="Separate optional configuration; hidden by default",
         status="CONCEPTUAL / OPTIONAL", source="A-016", confidence="Low"),
]

# Extra non-structural items that only appear in budgets:
ADDITIONAL_BUDGET_ITEMS = [
    dict(id="GEN-01", name="Xenon Propellant Load", subsystem="Electric propulsion", qty=1,
         mass_kg=8000.0, mass_source="ASSUMPTION A-024", note="Expended propellant, wet mass item"),
]

# ---------------------------------------------------------------------------
# Power architecture (all values kWe)
# ---------------------------------------------------------------------------
POWER_ARCHITECTURE = dict(
    reference=dict(
        reactor_thermal_kwth=800.0,
        conversion_efficiency=0.25,
        reactor_gross_electric_kwe=200.0,
        solar_bol_1au_kwe=30.0,
        solar_at_reference_distance_kwe=30.0,
        reference_distance_au=1.0,
    ),
    auxiliaries_kwe=[
        dict(id="AUX-PUMP-PRIMARY", name="Primary coolant pumps (PC-01 loop)", kwe=6.0, source="assumption"),
        dict(id="AUX-PUMP-THERMAL", name="Thermal control loop pumps (TH-01)", kwe=2.0, source="TH-01"),
        dict(id="AV-01", name="Avionics", kwe=1.5, source="AV-01"),
        dict(id="AN-01", name="Communications (average; 2.5 kWe downlink peak)", kwe=0.8, source="AN-01"),
        dict(id="PB-01", name="Payload instruments", kwe=3.0, source="PB-01"),
        dict(id="ES-01-CHG", name="Battery charging allowance", kwe=2.0, source="ES-01"),
        dict(id="PM-01-LOSS", name="PMAD conversion losses (2% of 200 kWe)", kwe=4.0, source="PM-01"),
    ],
    ep_allocation_kwe=[
        dict(id="EP-ION", name="Ion thruster cluster (6 x 20 kWe)", count=6, kwe_each=20.0, kwe_total=120.0),
        dict(id="EP-HALL", name="Hall thruster cluster (4 x 12.5 kWe)", count=4, kwe_each=12.5, kwe_total=50.0),
    ],
    auxiliaries_total_kwe=19.3,
    propulsion_allocation_kwe=170.0,
    net_available_for_propulsion_kwe=180.7,
)

# ---------------------------------------------------------------------------
# Thermal architecture (all values kW)
# ---------------------------------------------------------------------------
THERMAL_ARCHITECTURE = dict(
    reference=dict(
        reactor_thermal_kwth=800.0,
        gross_electric_kwe=200.0,
        conversion_efficiency=0.25,
        radiator_reference_temperature_k=500.0,
        emissivity=0.90,
        view_factor=0.85,
        space_temperature_k=3.0,
        two_sided=True,
        radiator_area_available_m2=260.0,
    ),
    heat_loads_kw=[
        dict(id="HEAT-REACTOR", name="Reactor / power conversion waste heat (800 - 200)", kw=600.0, loop="Main radiator loop"),
        dict(id="HEAT-PMAD", name="PMAD conversion losses", kw=4.0, loop="Main radiator loop / cold plate"),
        dict(id="HEAT-PUMPS", name="Primary and thermal loop pump heat", kw=8.0, loop="Main radiator loop"),
        dict(id="HEAT-AVIONICS", name="Avionics electronics heat", kw=1.5, loop="Main radiator loop"),
        dict(id="HEAT-COMMS", name="Communications electronics heat", kw=0.8, loop="Main radiator loop"),
        dict(id="HEAT-PAYLOAD", name="Payload electronics heat", kw=3.0, loop="Main radiator loop"),
        dict(id="HEAT-BATTERY", name="Battery charge/discharge losses", kw=0.2, loop="Main radiator loop"),
        dict(id="HEAT-EP", name="Electric thruster waste heat (170 kWe in - 105.5 kW beam)", kw=64.5,
             loop="Thruster-local rejection (separate from main loop)"),
    ],
    main_loop_total_kw=617.5,
    ep_local_total_kw=64.5,
    total_rejected_kw=682.0,
    pump_flow_kg_s=2.2,
    coolant_inlet_k=620.0,
    coolant_specific_heat_j_kg_k=2400.0,
    note="Coolant properties are conceptual placeholders for a first-order transport check.",
)

# ---------------------------------------------------------------------------
# Interfaces
# ---------------------------------------------------------------------------
INTERFACES = dict(
    meta=dict(units="SI", axis_convention=V1["overall"]["axis_convention"],
              note="Interface definitions are conceptual. No ICD-controlled hardware exists."),
    electrical=[
        dict(id="EI-01", from_component="PC-01", to_component="PCS-01", type="AC power", power_kwe=200.0,
             voltage_vdc=None, cables=4, connectors="4 x HV feedthrough", status="conceptual"),
        dict(id="EI-02", from_component="PCS-01", to_component="PM-01", type="HV DC bus", power_kwe=200.0,
             voltage_vdc=800.0, cables=2, connectors="Bus bars + connectors", status="conceptual"),
        dict(id="EI-03", from_component="PM-01", to_component="EP-01", type="HV DC thruster feed", power_kwe=170.0,
             voltage_vdc=800.0, cables=4, connectors="PPU input connectors", status="conceptual"),
        dict(id="EI-04", from_component="SA-01", to_component="PM-01", type="Solar array DC input", power_kwe=30.0,
             voltage_vdc=150.0, cables=2, connectors="SADA slip ring + harness", status="conceptual"),
        dict(id="EI-05", from_component="PM-01", to_component="ES-01", type="Battery bus (bidirectional)", power_kwe=20.0,
             voltage_vdc=800.0, cables=2, connectors="Battery contactor box", status="conceptual"),
        dict(id="EI-06", from_component="PM-01", to_component="AV-01", type="Housekeeping DC", power_kwe=1.5,
             voltage_vdc=28.0, cables=2, connectors="Redundant connectors", status="conceptual"),
        dict(id="EI-07", from_component="PM-01", to_component="AN-01", type="Communications DC", power_kwe=2.5,  # peak
             voltage_vdc=28.0, cables=2, connectors="RF amplifier feed", status="conceptual"),
        dict(id="EI-08", from_component="PM-01", to_component="TH-01", type="Pump auxiliary DC", power_kwe=8.0,
             voltage_vdc=270.0, cables=2, connectors="Pump motor controllers", status="conceptual"),
        dict(id="EI-09", from_component="PM-01", to_component="PB-01", type="Payload DC", power_kwe=3.0,
             voltage_vdc=28.0, cables=2, connectors="Payload junction box", status="conceptual"),
        dict(id="EI-10", from_component="AV-01", to_component="EP-01", type="Throttle / command data", power_kwe=0.0,
             voltage_vdc=None, cables=1, connectors="Data bus", status="conceptual"),
    ],
    mechanical=[
        dict(id="MI-01", a="R-01", b="TR-01", type="Bolted ring interface", location_m=[22.0, 0.0, 0.0],
             fasteners="Ring flange + struts", status="conceptual"),
        dict(id="MI-02", a="SH-01", b="TR-01", type="Strut interface", location_m=[23.0, 0.0, 0.0],
             fasteners="8 struts", status="conceptual"),
        dict(id="MI-03", a="PC-01", b="R-01", type="Support frame + loop", location_m=[22.0, 0.0, 0.0],
             fasteners="4 converter mounts", status="conceptual"),
        dict(id="MI-04", a="RD-01", b="TR-01", type="Bracket + hinge", location_m=[15.0, 1.15, 0.0],
             fasteners="5 brackets per side", status="conceptual"),
        dict(id="MI-05", a="SA-01", b="TR-01", type="Rotary drive (SADA) + bracket", location_m=[-10.5, 1.15, 0.0],
             fasteners="4 wing mounts", status="conceptual"),
        dict(id="MI-06", a="PB-01", b="TR-01", type="Ring interface", location_m=[-22.0, 0.0, 0.0],
             fasteners="16 bolts", status="conceptual"),
        dict(id="MI-07", a="EP-01", b="TR-01", type="Thrust frame struts", location_m=[28.6, 0.0, 0.0],
             fasteners="6 struts", status="conceptual"),
        dict(id="MI-08", a="PT-01", b="TR-01", type="Tank saddle frames", location_m=[19.9, 0.0, 0.0],
             fasteners="2 frames per tank", status="conceptual"),
        dict(id="MI-09", a="PM-01", b="TR-01", type="Equipment mounting plate", location_m=[-2.8, 0.0, 1.45],
             fasteners="Bolted plate", status="conceptual"),
        dict(id="MI-10", a="ES-01", b="TR-01", type="Lower mounting rail", location_m=[0.3, 0.0, -1.45],
             fasteners="Bolted clamps", status="conceptual"),
        dict(id="MI-11", a="AN-01", b="PB-01", type="Gimbal mount", location_m=[-28.9, 0.0, 0.0],
             fasteners="Gimbal bearing ring", status="conceptual"),
        dict(id="MI-12", a="NTP-01", b="TR-01", type="Separate optional interface", location_m=[30.1, 0.0, 0.0],
             fasteners="Not combined with EP configuration", status="conceptual"),
    ],
    fluid=[
        dict(id="FI-01", loop="Primary reactor loop", fluid="Conceptual liquid metal / gas coolant",
             from_component="R-01", to_component="PC-01", temp_hot_k=1200.0, temp_cold_k=900.0,
             flow_note="Not modelled; energy balance only", status="conceptual"),
        dict(id="FI-02", loop="Secondary heat rejection loop", fluid="Conceptual coolant (placeholder cp = 2400 J/kg/K)",
             from_component="PC-01", to_component="RD-01", temp_hot_k=620.0, temp_cold_k=500.0,
             flow_kg_s=2.2, status="conceptual"),
        dict(id="FI-03", loop="Xenon feed", fluid="Xenon", from_component="PT-01", to_component="EP-01",
             pressure_note="Low pressure feed; not sized", status="conceptual"),
        dict(id="FI-04", loop="NTP hydrogen feed (optional)", fluid="Liquid hydrogen",
             from_component="NTP-01 tank", to_component="NTP-01 engine", mass_kg=512.0, status="conceptual"),
    ],
)


def build_mass_budget():
    rows = []
    total_dry = 0.0
    for c in COMPONENTS:
        if c["subsystem"] == "Optional NTP":
            continue  # optional module excluded from primary mass budget
        total_dry += c["mass_kg"]
        rows.append(dict(
            id=c["id"], name=c["name"], subsystem=c["subsystem"], qty=c["qty"],
            unit_mass_kg=round(c["mass_kg"] / c["qty"], 2), total_mass_kg=round(c["mass_kg"], 2),
            mass_source=c["mass_source"], confidence=c["confidence"],
        ))
    propellant = 8000.0
    margin = 0.20 * total_dry
    wet = total_dry + margin + propellant
    summary = dict(
        dry_mass_kg=round(total_dry, 2),
        margin_kg=round(margin, 2),
        propellant_xenon_kg=propellant,
        wet_mass_kg=round(wet, 2),
        reference_range_kg=[20000.0, 50000.0],
        within_range=bool(20000.0 <= wet <= 50000.0),
        optional_ntp_excluded_kg=2500.0,
        note="Dry mass excludes optional NTP module. Propellant is 8000 kg Xenon (A-024).",
    )
    return rows, summary


def build_power_rows():
    ref = POWER_ARCHITECTURE["reference"]
    rows = []
    rows.append(dict(category="GENERATION", id="R-01", name="Reactor gross electric output", kwe=ref["reactor_gross_electric_kwe"],
                     source="P_th 800 kWth x 0.25 (A-004)"))
    rows.append(dict(category="GENERATION", id="SA-01", name="Solar array output at 1 AU (BOL)",
                     kwe=ref["solar_bol_1au_kwe"], source="Physics/solar_battery.py"))
    for a in POWER_ARCHITECTURE["auxiliaries_kwe"]:
        rows.append(dict(category="CONSUMPTION", id=a["id"], name=a["name"], kwe=a["kwe"], source=a["source"]))
    for e in POWER_ARCHITECTURE["ep_allocation_kwe"]:
        rows.append(dict(category="CONSUMPTION", id=e["id"], name=e["name"], kwe=e["kwe_total"], source="A-015"))
    return rows


def main():
    os.makedirs(CFG_DIR, exist_ok=True)
    mass_rows, mass_summary = build_mass_budget()
    power_rows = build_power_rows()
    thermal = THERMAL_ARCHITECTURE

    master = dict(
        meta=dict(
            project="HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE V2",
            version="2.0",
            units="SI (kg, m, K, s, W, N)",
            source_of_truth="Configuration/master_parameters.json",
            geometry_source="Configuration/spacecraft_parameters.json (1 Blender unit = 1 m; OpenSCAD in mm)",
            reference_article=V1["meta"]["reference_article"],
            data_classes=["ARTICLE", "LITERATURE", "ASSUMPTION", "CALCULATED", "VALIDATED"],
            disclaimer="Conceptual engineering demonstrator. Not a validated flight design. "
                       "Values marked ASSUMPTION have low confidence and require specialist analysis.",
            generated_by="Configuration/build_master_database.py",
        ),
        mass_budget=mass_summary,
        power_architecture=POWER_ARCHITECTURE,
        thermal_architecture=thermal,
        components=COMPONENTS,
        optional_budget_items=ADDITIONAL_BUDGET_ITEMS,
        assumptions=ASSUMPTIONS,
        interfaces=INTERFACES,
    )

    with open(os.path.join(CFG_DIR, "master_parameters.json"), "w", encoding="utf-8") as f:
        json.dump(master, f, indent=2)

    # component_mass_budget.csv
    with open(os.path.join(CFG_DIR, "component_mass_budget.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "name", "subsystem", "qty", "unit_mass_kg",
                                          "total_mass_kg", "mass_source", "confidence"])
        w.writeheader()
        w.writerows(mass_rows)
        w.writerow(dict(id="MARGIN", name="Dry mass margin 20%", subsystem="Margin", qty=1,
                        unit_mass_kg=round(mass_summary["margin_kg"], 2),
                        total_mass_kg=round(mass_summary["margin_kg"], 2),
                        mass_source="ASSUMPTION A-023", confidence="Medium"))
        w.writerow(dict(id="GEN-01", name="Xenon propellant load", subsystem="Electric propulsion", qty=1,
                        unit_mass_kg=8000.0, total_mass_kg=8000.0,
                        mass_source="ASSUMPTION A-024", confidence="Low"))
        w.writerow(dict(id="TOTAL", name="WET MASS", subsystem="Total", qty="",
                        unit_mass_kg="", total_mass_kg=round(mass_summary["wet_mass_kg"], 2),
                        mass_source="Sum", confidence=""))
    # power_budget.csv
    with open(os.path.join(CFG_DIR, "power_budget.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["category", "id", "name", "kwe", "source"])
        w.writeheader()
        w.writerows(power_rows)
        w.writerow(dict(category="SUMMARY", id="AUX-TOTAL", name="Auxiliaries total (excl. EP)",
                        kwe=POWER_ARCHITECTURE["auxiliaries_total_kwe"], source="Sum of auxiliaries"))
        w.writerow(dict(category="SUMMARY", id="EP-TOTAL", name="EP allocation",
                        kwe=POWER_ARCHITECTURE["propulsion_allocation_kwe"], source="Sum of EP"))
        w.writerow(dict(category="SUMMARY", id="NET-EP", name="Net available for propulsion (gross - aux)",
                        kwe=POWER_ARCHITECTURE["net_available_for_propulsion_kwe"], source="Derived"))
        w.writerow(dict(category="SUMMARY", id="SPARE", name="Unallocated margin (net avail. - EP alloc.)",
                        kwe=round(POWER_ARCHITECTURE["net_available_for_propulsion_kwe"]
                                  - POWER_ARCHITECTURE["propulsion_allocation_kwe"], 2), source="Derived"))

    # thermal_budget.csv
    with open(os.path.join(CFG_DIR, "thermal_budget.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "name", "kw", "loop"])
        w.writeheader()
        for h in thermal["heat_loads_kw"]:
            w.writerow(dict(id=h["id"], name=h["name"], kw=h["kw"], loop=h["loop"]))
        w.writerow(dict(id="TOTAL-MAIN", name="Main radiator loop heat load", kw=thermal["main_loop_total_kw"],
                        loop="Main radiator loop"))
        w.writerow(dict(id="TOTAL-EP", name="Thruster-local rejection", kw=thermal["ep_local_total_kw"],
                        loop="Thruster-local"))
        w.writerow(dict(id="TOTAL-ALL", name="Total heat rejected", kw=thermal["total_rejected_kw"], loop="All"))

    with open(os.path.join(CFG_DIR, "subsystem_interfaces.json"), "w", encoding="utf-8") as f:
        json.dump(INTERFACES, f, indent=2)
    with open(os.path.join(CFG_DIR, "engineering_assumptions.json"), "w", encoding="utf-8") as f:
        json.dump(dict(meta=dict(note="Assumption register. Confidence: High/Medium/Low."),
                       assumptions=ASSUMPTIONS), f, indent=2)

    print("master_parameters.json: components =", len(COMPONENTS), "assumptions =", len(ASSUMPTIONS))
    print("mass budget: dry = %.1f kg, margin = %.1f kg, propellant = %.1f kg, wet = %.1f kg, in range = %s"
          % (mass_summary["dry_mass_kg"], mass_summary["margin_kg"], mass_summary["propellant_xenon_kg"],
             mass_summary["wet_mass_kg"], mass_summary["within_range"]))
    print("power budget: aux = %.1f kWe, EP = %.1f kWe, net avail = %.1f kWe"
          % (POWER_ARCHITECTURE["auxiliaries_total_kwe"], POWER_ARCHITECTURE["propulsion_allocation_kwe"],
             POWER_ARCHITECTURE["net_available_for_propulsion_kwe"]))
    print("thermal budget: main loop = %.1f kW, EP local = %.1f kW, total = %.1f kW"
          % (thermal["main_loop_total_kw"], thermal["ep_local_total_kw"], thermal["total_rejected_kw"]))


if __name__ == "__main__":
    main()
