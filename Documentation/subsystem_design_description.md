# SUBSYSTEM DESIGN DESCRIPTION (SDD)

**Document:** HDSV-V2-SDD-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

Full component database: `Configuration/master_parameters.json` (21 components).

## R-01 - Nuclear Reactor Module

| Attribute | Value |
|---|---|
| Subsystem / parent | Nuclear power / TR-01 |
| Quantity | 1 |
| Mass | 2200.0 kg (ASSUMPTION A-005, confidence Low) |
| Centre (x, y, z) | 26.20, 0.00, 0.00 m |
| Dimensions | {"length": 5.4, "diameter": 2.6, "casing_diameter": 2.84} |
| Material | Refractory alloy / ceramic casing representation |
| Operating temperature | 900 - 1300 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | PC-01 thermal/electrical interface (conceptual) |
| Mechanical interfaces | SH-01 shield mount; TR-01 forward ring; PC-01 support structure |
| Fluid interfaces | Primary coolant loop -> PC-01 heat exchanger (conceptual) |
| Mounting location | Forward (+X) truss interface ring at x = +22.0 m |
| Status / source | CONCEPTUAL / A-005, V1 configuration |

## SH-01 - Radiation Shielding Assembly

| Attribute | Value |
|---|---|
| Subsystem / parent | Nuclear power / R-01 |
| Quantity | 1 |
| Mass | 1800.0 kg (ASSUMPTION A-006, confidence Low) |
| Centre (x, y, z) | 23.30, 0.00, 0.00 m |
| Dimensions | {"thickness": 0.55, "diameter": 5.2} |
| Material | Dense metallic shield representation |
| Operating temperature | 300 - 700 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | none |
| Mechanical interfaces | R-01 mount; TR-01 forward ring struts |
| Fluid interfaces | Conceptual cooling line (not modelled) |
| Mounting location | Between reactor and power conversion, x = 23.3 m |
| Status / source | CONCEPTUAL / A-006, V1 configuration |

## PC-01 - Power Conversion System (Brayton units)

| Attribute | Value |
|---|---|
| Subsystem / parent | Nuclear power / R-01 |
| Quantity | 4 |
| Mass | 1400.0 kg (ASSUMPTION A-007 (350 kg/unit), confidence Low) |
| Centre (x, y, z) | 22.00, 0.00, 0.00 m |
| Dimensions | {"unit_length": 0.95, "unit_width": 0.8, "unit_height": 0.8, "ring_radius": 1.75} |
| Material | Titanium / high-temperature alloy |
| Operating temperature | 600 - 900 K (conceptual) |
| Power generation / consumption | 200.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | PCS-01 AC/DC conditioning; PM-01 bus |
| Mechanical interfaces | R-01 primary loop; TR-01 aft ring; Secondary loop to RD-01 |
| Fluid interfaces | Primary loop (reactor coolant); Secondary loop -> radiator headers |
| Mounting location | Ring around x = 22.0 m, rho = 1.75 m |
| Status / source | CONCEPTUAL / A-004, A-007 |

## PCS-01 - Power Conditioning Electronics

| Attribute | Value |
|---|---|
| Subsystem / parent | Electrical power / TR-01 |
| Quantity | 4 |
| Mass | 480.0 kg (ASSUMPTION (120 kg/box), confidence Low) |
| Centre (x, y, z) | 20.40, 0.00, 0.00 m |
| Dimensions | {"box_length": 0.9, "box_width": 0.6, "box_height": 0.6} |
| Material | Aluminium alloy enclosure |
| Operating temperature | 250 - 350 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 4.00 kW / 4.00 kW |
| Electrical interfaces | PC-01 input; PM-01 bus output; EP-01 PPU feed |
| Mechanical interfaces | TR-01 mounting brackets |
| Fluid interfaces | Cold plate to thermal loop |
| Mounting location | x = 20.4 m, rho = 1.5 m |
| Status / source | CONCEPTUAL / V1 configuration |

## TR-01 - Main Structural Truss

| Attribute | Value |
|---|---|
| Subsystem / parent | Structure / None |
| Quantity | 1 |
| Mass | 650.0 kg (CALCULATED A-009, confidence Medium) |
| Centre (x, y, z) | 0.00, 0.00, 0.00 m |
| Dimensions | {"length": 44.0, "cross_section": 2.2, "bay_spacing": 2.5, "bays": 18} |
| Material | Carbon-fibre composite tubes / titanium fittings |
| Operating temperature | 120 - 400 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | Cable trays (PM-01 harness) |
| Mechanical interfaces | R-01 ring; PB-01 ring; RD-01 mounts; SA-01 mounts; PT-01 mounts |
| Fluid interfaces | Thermal loop line supports |
| Mounting location | Primary load path x = -22.0 to +22.0 m |
| Status / source | CONCEPTUAL / A-009 |

## RD-01 - Thermal Radiator Assembly

| Attribute | Value |
|---|---|
| Subsystem / parent | Thermal / TR-01 |
| Quantity | 1 |
| Mass | 2340.0 kg (LITERATURE A-008 x 260 m2, confidence Medium) |
| Centre (x, y, z) | 15.00, 0.00, 0.00 m |
| Dimensions | {"wing_length": 13.0, "wing_span": 10.0, "wings": 2, "area_m2": 260.0} |
| Material | Composite panel with high-emissivity coating and embedded heat pipes |
| Operating temperature | 400 - 600 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 617.50 kW |
| Electrical interfaces | Temperature sensor harness |
| Mechanical interfaces | TR-01 mounting brackets at x = 9-21 m; Heat transport loop |
| Fluid interfaces | Secondary coolant loop, supply/return headers |
| Mounting location | Two wings at x = 15.0 m, y = +/-1.15 m |
| Status / source | CONCEPTUAL / A-003, A-008, A-018 |

## TH-01 - Thermal Control Loop Hardware

| Attribute | Value |
|---|---|
| Subsystem / parent | Thermal / TR-01 |
| Quantity | 1 |
| Mass | 280.0 kg (ASSUMPTION (pumps, HX, accumulators, pipes), confidence Low) |
| Centre (x, y, z) | 17.00, 0.00, 0.00 m |
| Dimensions | {"loop_length_est": 60.0, "pump_units": 2} |
| Material | Titanium / stainless steel |
| Operating temperature | 280 - 700 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 8.0 kWe |
| Heat generation / rejection | 8.00 kW / 8.00 kW |
| Electrical interfaces | PM-01 auxiliary supply |
| Mechanical interfaces | TR-01 mounts; PC-01 heat exchanger; RD-01 headers |
| Fluid interfaces | Secondary loop coolant |
| Mounting location | Along truss x = 15-22 m |
| Status / source | CONCEPTUAL / Assumption |

## SA-01 - Solar Array Assembly

| Attribute | Value |
|---|---|
| Subsystem / parent | Electrical power / TR-01 |
| Quantity | 4 |
| Mass | 403.2 kg (LITERATURE A-010 x 96 m2, confidence Medium) |
| Centre (x, y, z) | -10.50, 0.00, 0.00 m |
| Dimensions | {"wing_length": 8.0, "wing_span": 3.0, "wings": 4, "area_m2": 96.0} |
| Material | III-V multi-junction cells on composite substrate |
| Operating temperature | 150 - 350 K (conceptual) |
| Power generation / consumption | 30.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | Solar harness to PM-01 (via SADA); SADA drive power |
| Mechanical interfaces | TR-01 brackets at x = -15.0 and -6.0 m |
| Fluid interfaces | none |
| Mounting location | 4 wings on truss at x = -15.0, -6.0 m |
| Status / source | CONCEPTUAL / A-010, A-021 |

## PB-01 - Payload Bus and Instruments

| Attribute | Value |
|---|---|
| Subsystem / parent | Payload / TR-01 |
| Quantity | 1 |
| Mass | 1200.0 kg (ASSUMPTION A-011, confidence Low) |
| Centre (x, y, z) | -25.20, 0.00, 0.00 m |
| Dimensions | {"length": 6.4, "diameter": 3.0} |
| Material | Aluminium honeycomb bus with white coating / MLI |
| Operating temperature | 200 - 320 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 3.0 kWe |
| Heat generation / rejection | 3.00 kW / 3.00 kW |
| Electrical interfaces | PM-01 bus feed; AV-01 data bus; AN-01 RF |
| Mechanical interfaces | TR-01 aft ring; AN-01 dish mount; SENS mounts |
| Fluid interfaces | Payload thermal loop (conceptual) |
| Mounting location | x = -25.2 m |
| Status / source | CONCEPTUAL / A-011 |

## AV-01 - Avionics Module

| Attribute | Value |
|---|---|
| Subsystem / parent | Avionics / PB-01 |
| Quantity | 4 |
| Mass | 160.0 kg (ASSUMPTION (40 kg/module), confidence Low) |
| Centre (x, y, z) | -23.40, 0.00, 0.00 m |
| Dimensions | {"module_size": [0.9, 1.0, 0.8], "count": 4} |
| Material | Aluminium enclosure / electronics |
| Operating temperature | 250 - 330 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 1.5 kWe |
| Heat generation / rejection | 1.50 kW / 1.50 kW |
| Electrical interfaces | PM-01 feed; Data bus to payload/sensors/EP |
| Mechanical interfaces | PB-01 avionics bay |
| Fluid interfaces | Cold plate loop |
| Mounting location | x = -23.4 m, rho = 1.78 m |
| Status / source | CONCEPTUAL / Assumption |

## AN-01 - Antennas and Communications

| Attribute | Value |
|---|---|
| Subsystem / parent | Communications / PB-01 |
| Quantity | 1 |
| Mass | 150.0 kg (ASSUMPTION (HGA + LGA set), confidence Low) |
| Centre (x, y, z) | -28.90, 0.00, 0.00 m |
| Dimensions | {"hga_diameter": 4.0, "hga_depth": 0.7, "lga_count": 4} |
| Material | Carbon-fibre dish / metallic RF |
| Operating temperature | 150 - 330 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.8 kWe |
| Heat generation / rejection | 0.80 kW / 0.80 kW |
| Electrical interfaces | RF feed; AV-01 data; PM-01 power |
| Mechanical interfaces | PB-01 forward face gimbal |
| Fluid interfaces | none |
| Mounting location | x = -28.9 m |
| Status / source | CONCEPTUAL / Assumption |

## SENS-01 - Star Trackers

| Attribute | Value |
|---|---|
| Subsystem / parent | Sensors / PB-01 |
| Quantity | 2 |
| Mass | 14.0 kg (ASSUMPTION, confidence Low) |
| Centre (x, y, z) | -23.00, 0.00, 0.00 m |
| Dimensions | {"housing": [0.3, 0.34, 0.34], "count": 2} |
| Material | Titanium housing / optical baffle |
| Operating temperature | 250 - 320 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.04 kW / 0.04 kW |
| Electrical interfaces | AV-01 data; PM-01 power |
| Mechanical interfaces | PB-01 optical bench |
| Fluid interfaces | none |
| Mounting location | x = -23.0 m, r = 1.72 m |
| Status / source | CONCEPTUAL / Assumption |

## SENS-02 - Optical Cameras

| Attribute | Value |
|---|---|
| Subsystem / parent | Sensors / PB-01 |
| Quantity | 2 |
| Mass | 12.0 kg (ASSUMPTION, confidence Low) |
| Centre (x, y, z) | -27.00, 0.00, 1.88 m |
| Dimensions | {"diameter": 0.32, "length": 0.46, "count": 2} |
| Material | Aluminium housing / glass optics |
| Operating temperature | 200 - 320 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.1 kWe |
| Heat generation / rejection | 0.08 kW / 0.08 kW |
| Electrical interfaces | AV-01 data; PM-01 power |
| Mechanical interfaces | PB-01 instrument platform |
| Fluid interfaces | none |
| Mounting location | Payload top platform x = -27.0 m |
| Status / source | CONCEPTUAL / Assumption |

## SENS-04 - LIDAR Sensor

| Attribute | Value |
|---|---|
| Subsystem / parent | Sensors / PB-01 |
| Quantity | 1 |
| Mass | 14.0 kg (ASSUMPTION, confidence Low) |
| Centre (x, y, z) | -25.40, 0.25, 2.05 m |
| Dimensions | {"diameter": 0.44, "length": 0.35} |
| Material | Aluminium housing / optical aperture |
| Operating temperature | 200 - 320 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.1 kWe |
| Heat generation / rejection | 0.15 kW / 0.15 kW |
| Electrical interfaces | AV-01 data; PM-01 power |
| Mechanical interfaces | PB-01 instrument platform |
| Fluid interfaces | none |
| Mounting location | Payload top platform x = -25.4 m |
| Status / source | CONCEPTUAL / Assumption |

## EP-01 - Electric Propulsion Assembly

| Attribute | Value |
|---|---|
| Subsystem / parent | Electric propulsion / TR-01 |
| Quantity | 1 |
| Mass | 520.0 kg (ASSUMPTION (thrusters + PPU + frame), confidence Low) |
| Centre (x, y, z) | 28.00, 0.00, 0.00 m |
| Dimensions | {"thrust_frame_x": 28.6, "ring_radius": 2.55, "ion_count": 6, "hall_count": 4} |
| Material | Titanium frame / ceramic discharge chambers / magnetic circuit steel |
| Operating temperature | 300 - 600 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 170.0 kWe |
| Heat generation / rejection | 64.50 kW / 64.50 kW |
| Electrical interfaces | PPU feed from PM-01 (170 kWe allocation); AV-01 throttle command |
| Mechanical interfaces | TR-01 forward ring; PT-01 feed lines |
| Fluid interfaces | Xenon feed at low pressure |
| Mounting location | Thrust frame x = 28.6 m, ring radius 2.55 m |
| Status / source | CONCEPTUAL / A-014, A-015 |

## PT-01 - Electric Propellant Tank Set

| Attribute | Value |
|---|---|
| Subsystem / parent | Electric propulsion / TR-01 |
| Quantity | 4 |
| Mass | 480.0 kg (ASSUMPTION (120 kg/tank), confidence Low) |
| Centre (x, y, z) | 19.90, 0.00, 0.00 m |
| Dimensions | {"tank_radius": 0.75, "tank_volume_m3": 1.767, "count": 4, "propellant_kg": 8000.0} |
| Material | Titanium tank with MLI blanket |
| Operating temperature | 280 - 350 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.1 kWe |
| Heat generation / rejection | 0.05 kW / 0.05 kW |
| Electrical interfaces | Tank heaters / pressure transducers (AV-01) |
| Mechanical interfaces | TR-01 support frame; EP-01 feed lines |
| Fluid interfaces | Xenon feed to EP-01 gas distributors; Fill/drain service port |
| Mounting location | x = 19.4, 20.4 m; y = +/-0.78 m |
| Status / source | CONCEPTUAL / A-013, A-024 |

## PM-01 - Power Management and Distribution

| Attribute | Value |
|---|---|
| Subsystem / parent | Electrical power / TR-01 |
| Quantity | 3 |
| Mass | 180.0 kg (ASSUMPTION (60 kg/box), confidence Low) |
| Centre (x, y, z) | -2.80, 0.00, 1.45 m |
| Dimensions | {"box_size": [1.1, 0.9, 0.7], "count": 3, "bus_voltage_vdc": 800.0} |
| Material | Aluminium alloy enclosure / high-voltage electronics |
| Operating temperature | 250 - 350 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 4.00 kW / 4.00 kW |
| Electrical interfaces | PCS-01 input; ES-01 battery bus; EP-01 PPU; SA-01 solar input; AV-01 / payload / thermal auxiliaries |
| Mechanical interfaces | TR-01 upper mounting rail |
| Fluid interfaces | Cold plate (conceptual) |
| Mounting location | x = -4.0 to -1.6 m, z = +1.45 m |
| Status / source | CONCEPTUAL / A-025 |

## ES-01 - Energy Storage System

| Attribute | Value |
|---|---|
| Subsystem / parent | Electrical power / TR-01 |
| Quantity | 4 |
| Mass | 833.3 kg (LITERATURE A-012 (100 kWh / 120 Wh/kg), confidence Medium) |
| Centre (x, y, z) | 0.30, 0.00, -1.45 m |
| Dimensions | {"module_size": [1.0, 0.9, 0.7], "count": 4, "capacity_kwh": 100.0} |
| Material | Aluminium enclosure / lithium-ion cells |
| Operating temperature | 250 - 320 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.20 kW / 0.20 kW |
| Electrical interfaces | PM-01 battery bus (charge/discharge); AV-01 BMS data |
| Mechanical interfaces | TR-01 lower mounting rail |
| Fluid interfaces | none |
| Mounting location | x = -1.5 to 2.1 m, z = -1.45 m |
| Status / source | CONCEPTUAL / A-012, A-020 |

## HAR-01 - Harness and Electrical Conduits

| Attribute | Value |
|---|---|
| Subsystem / parent | Electrical power / TR-01 |
| Quantity | 1 |
| Mass | 320.0 kg (ASSUMPTION (approx. 4% of dry mass), confidence Low) |
| Centre (x, y, z) | 3.00, 0.00, 0.60 m |
| Dimensions | {"main_bus_length": 40.0, "conduit_diameter": 0.09} |
| Material | Copper / aluminium conductors, PTFE insulation |
| Operating temperature | 200 - 400 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | All electrical boxes |
| Mechanical interfaces | TR-01 cable trays |
| Fluid interfaces | none |
| Mounting location | Along truss cable trays |
| Status / source | CONCEPTUAL / Assumption |

## MLI-01 - Thermal Blankets and Insulation

| Attribute | Value |
|---|---|
| Subsystem / parent | Thermal / TR-01 |
| Quantity | 1 |
| Mass | 150.0 kg (ASSUMPTION, confidence Low) |
| Centre (x, y, z) | -5.00, 0.00, 0.00 m |
| Dimensions | {"covered_area_est_m2": 60.0} |
| Material | Gold / silver multilayer insulation |
| Operating temperature | 120 - 600 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | none |
| Mechanical interfaces | Payload bus; tanks; reactor/PC surfaces |
| Fluid interfaces | none |
| Mounting location | Payload, tanks, power conversion |
| Status / source | CONCEPTUAL / Assumption |

## NTP-01 - Optional Nuclear Thermal Propulsion Module

| Attribute | Value |
|---|---|
| Subsystem / parent | Optional NTP / None |
| Quantity | 1 |
| Mass | 2500.0 kg (ASSUMPTION (separate optional module), confidence Low) |
| Centre (x, y, z) | 34.00, 0.00, 0.00 m |
| Dimensions | {"engine_length": 2.4, "engine_diameter": 1.6, "nozzle_exit_radius": 1.6, "nozzle_length": 1.8, "tank_radius": 1.2, "tank_volume_m3": 7.24} |
| Material | Titanium / refractory nozzle / MLI |
| Operating temperature | 300 - 1500 K (conceptual) |
| Power generation / consumption | 0.0 kWe / 0.0 kWe |
| Heat generation / rejection | 0.00 kW / 0.00 kW |
| Electrical interfaces | Separate engine controller (conceptual) |
| Mechanical interfaces | Separate optional thrust structure (not combined with EP-01) |
| Fluid interfaces | LH2 tank 7.24 m3 (512 kg at 70.8 kg/m3); Valves / feed system |
| Mounting location | Separate optional configuration; hidden by default |
| Status / source | CONCEPTUAL / OPTIONAL / A-016 |
