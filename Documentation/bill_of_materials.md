# BILL OF MATERIALS (BOM)

**Document:** HDSV-V2-BOM-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Primary vehicle components (from master database)

| ID | Name | Qty | Mass (kg) | Material | Data status |
|---|---|---|---|---|---|
| R-01 | Nuclear Reactor Module | 1 | 2200.0 | Refractory alloy / ceramic casing representation | Low |
| SH-01 | Radiation Shielding Assembly | 1 | 1800.0 | Dense metallic shield representation | Low |
| PC-01 | Power Conversion System (Brayton units) | 4 | 1400.0 | Titanium / high-temperature alloy | Low |
| PCS-01 | Power Conditioning Electronics | 4 | 480.0 | Aluminium alloy enclosure | Low |
| TR-01 | Main Structural Truss | 1 | 650.0 | Carbon-fibre composite tubes / titanium fittings | Medium |
| RD-01 | Thermal Radiator Assembly | 1 | 2340.0 | Composite panel with high-emissivity coating and embedded heat pipes | Medium |
| TH-01 | Thermal Control Loop Hardware | 1 | 280.0 | Titanium / stainless steel | Low |
| SA-01 | Solar Array Assembly | 4 | 403.2 | III-V multi-junction cells on composite substrate | Medium |
| PB-01 | Payload Bus and Instruments | 1 | 1200.0 | Aluminium honeycomb bus with white coating / MLI | Low |
| AV-01 | Avionics Module | 4 | 160.0 | Aluminium enclosure / electronics | Low |
| AN-01 | Antennas and Communications | 1 | 150.0 | Carbon-fibre dish / metallic RF | Low |
| SENS-01 | Star Trackers | 2 | 14.0 | Titanium housing / optical baffle | Low |
| SENS-02 | Optical Cameras | 2 | 12.0 | Aluminium housing / glass optics | Low |
| SENS-04 | LIDAR Sensor | 1 | 14.0 | Aluminium housing / optical aperture | Low |
| EP-01 | Electric Propulsion Assembly | 1 | 520.0 | Titanium frame / ceramic discharge chambers / magnetic circuit steel | Low |
| PT-01 | Electric Propellant Tank Set | 4 | 480.0 | Titanium tank with MLI blanket | Low |
| PM-01 | Power Management and Distribution | 3 | 180.0 | Aluminium alloy enclosure / high-voltage electronics | Low |
| ES-01 | Energy Storage System | 4 | 833.3 | Aluminium enclosure / lithium-ion cells | Medium |
| HAR-01 | Harness and Electrical Conduits | 1 | 320.0 | Copper / aluminium conductors, PTFE insulation | Low |
| MLI-01 | Thermal Blankets and Insulation | 1 | 150.0 | Gold / silver multilayer insulation | Low |
| MARGIN | Dry mass margin 20% | - | 2717.3 | - | Medium |
| GEN-01 | Xenon propellant load | - | 8000.0 | Xenon | Low |
| | **TOTAL WET MASS** | | **24303.8** | | |

## 2. Optional NTP module (separate, excluded from wet mass)

| ID | Name | Mass (kg) | Status |
|---|---|---|---|
| NTP-01 | Optional Nuclear Thermal Propulsion Module | 2500.0 | CONCEPTUAL / OPTIONAL |
| - | LH2 propellant (7.24 m3) | 512.6 | ASSUMPTION A-016 |

## 3. Detailed printable / OpenSCAD component library

| Part | File | Export |
|---|---|---|
| truss_joint | OpenSCAD/engineering_components.scad (module `truss_joint`) | Detailed_Components/STL/v2_truss_joint.stl |
| structural_bracket | OpenSCAD/engineering_components.scad (module `structural_bracket`) | Detailed_Components/STL/v2_structural_bracket.stl |
| equipment_plate | OpenSCAD/engineering_components.scad (module `equipment_plate`) | Detailed_Components/STL/v2_equipment_plate.stl |
| radiator_hinge | OpenSCAD/engineering_components.scad (module `radiator_hinge`) | Detailed_Components/STL/v2_radiator_hinge.stl |
| radiator_panel_frame | OpenSCAD/engineering_components.scad (module `radiator_panel_frame`) | Detailed_Components/STL/v2_radiator_panel_frame.stl |
| pipe_fitting | OpenSCAD/engineering_components.scad (module `pipe_fitting`) | Detailed_Components/STL/v2_pipe_fitting.stl |
| cable_bracket | OpenSCAD/engineering_components.scad (module `cable_bracket`) | Detailed_Components/STL/v2_cable_bracket.stl |
| tank_saddle | OpenSCAD/engineering_components.scad (module `tank_saddle`) | Detailed_Components/STL/v2_tank_saddle.stl |
| thruster_mount | OpenSCAD/engineering_components.scad (module `thruster_mount`) | Detailed_Components/STL/v2_thruster_mount.stl |
| antenna_mount | OpenSCAD/engineering_components.scad (module `antenna_mount`) | Detailed_Components/STL/v2_antenna_mount.stl |
| equipment_housing | OpenSCAD/engineering_components.scad (module `equipment_housing`) | Detailed_Components/STL/v2_equipment_housing.stl |
| access_panel | OpenSCAD/engineering_components.scad (module `access_panel`) | Detailed_Components/STL/v2_access_panel.stl |
| electrical_box | OpenSCAD/engineering_components.scad (module `electrical_box`) | Detailed_Components/STL/v2_electrical_box.stl |

## 4. Component register (geometry IDs)

| ID | Name | Collection | Position (m) |
|---|---|---|---|
| R-01 | Nuclear Reactor Module | 02_REACTOR_ASSEMBLY | [26.2, 0.0, 0.0] |
| SH-01 | Radiation Shielding Assembly | 02_REACTOR_ASSEMBLY | [23.3, 0.0, 0.0] |
| PC-01 | Power Conversion System | 02_REACTOR_ASSEMBLY | [22.0, 0.0, 0.0] |
| PCS-01 | Power Conditioning Electronics | 09_POWER_SYSTEM | [20.4, 0.0, 0.0] |
| TR-01 | Main Structural Truss | 01_MAIN_STRUCTURE | [0.0, 0.0, 0.0] |
| RD-01 | Thermal Radiator Assembly | 03_RADIATOR_SYSTEM | [15.0, 0.0, 0.0] |
| SA-01 | Solar Array Assembly | 04_SOLAR_ARRAYS | [-10.5, 0.0, 0.0] |
| PB-01 | Payload Bus | 05_PAYLOAD_MODULE | [-25.2, 0.0, 0.0] |
| AV-01 | Avionics Module | 06_AVIONICS | [-23.4, 0.0, 0.0] |
| AN-01 | High-Gain Dish Antenna | 12_ANTENNAS_AND_SENSORS | [-28.9, 0.0, 0.0] |
| EP-01 | Electric Propulsion Assembly | 07_ELECTRIC_PROPULSION | [28.6, 0.0, 0.0] |
| PT-01 | Electric Propellant Tank Set | 09_POWER_SYSTEM | [19.9, 0.0, 0.0] |
| NTP-01 | Optional Nuclear Thermal Propulsion | 08_NUCLEAR_THERMAL_PROPULSION | [32.5, 0.0, 0.0] |
| ES-01 | Energy Storage System | 09_POWER_SYSTEM | [0.3, 0.0, -1.45] |
| PM-01 | Power Management and Distribution | 09_POWER_SYSTEM | [-2.8, 0.0, 1.45] |
| SENS-01 | Star Trackers | 12_ANTENNAS_AND_SENSORS | [-22.5, 0.0, 0.0] |
| SENS-02 | Optical Cameras | 12_ANTENNAS_AND_SENSORS | [-24.0, 0.0, 0.0] |
| SENS-04 | LIDAR Sensor | 12_ANTENNAS_AND_SENSORS | [-26.2, 0.0, 0.0] |