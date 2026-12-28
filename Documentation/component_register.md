# Component Register

Authoritative machine-readable data: `Configuration/component_registry.json`.
Positions are in metres in the spacecraft frame (+X reactor/propulsion end,
−X payload/avionics end, Y lateral, Z vertical).

| ID | Component | Collection | Parent | Position (m) | Key dimensions (m) | Material appearance | Key interfaces |
|---|---|---|---|---|---|---|---|
| R-01 | Nuclear Reactor Module | 02_REACTOR_ASSEMBLY | TR-01 | (26.2, 0, 0) | L 5.4, Ø 2.6 (casing Ø 2.84) | Industrial metallic ceramic / high-temperature alloy | SH-01, PC-01, truss ring, radiator loop (conceptual) |
| SH-01 | Radiation Shielding Assembly | 02_REACTOR_ASSEMBLY | TR-01 | (23.3, 0, 0) | t 0.55, Ø 5.2 | Dense metallic shielding | R-01, truss ring, shadow-cone boundary |
| PC-01 | Power Conversion System | 02_REACTOR_ASSEMBLY | R-01 | (22.0, 0, 0) | 4 units, ring r 1.75, 0.95×0.8×0.8 | Titanium / high-temperature alloy | R-01 thermal loop, PM-01 bus, RD-01 loop |
| PCS-01 | Power Conditioning Electronics | 09_POWER_SYSTEM | TR-01 | (20.4, 0, 0) | 4 boxes, ring r 1.5, 0.9×0.6×0.6 | Aluminum alloy enclosure | PC-01, PM-01 HV bus, EP-01 PPU feed |
| TR-01 | Main Structural Truss | 01_MAIN_STRUCTURE | — | (0, 0, 0) | L 44.0, 2.2 m square, 0.12 m beams | Carbon-fiber composite / aluminum-lithium | R-01, PB-01, RD-01, SA-01, ES-01, PM-01 |
| RD-01 | Thermal Radiator Assembly | 03_RADIATOR_SYSTEM | TR-01 | (15.0, 0, 0) | 2 wings, 13×10 each, t 0.12, 260 m² | Dark high-emissivity coating | PC-01 loop, truss rails, booms/hinges |
| SA-01 | Solar Array Assembly | 04_SOLAR_ARRAYS | TR-01 | (-10.5, 0, 0) | 4 wings, 8×3 each, t 0.06, 96 m² total | Deep blue-black cells / aluminum frame | Truss rails, PCS-01 input, hinges/booms |
| PB-01 | Payload Bus | 05_PAYLOAD_MODULE | TR-01 | (-25.2, 0, 0) | L 6.4, Ø 3.0 | White aerospace finish / gold MLI | Truss aft ring, AN-01, AV-01, platforms |
| AV-01 | Avionics Module | 06_AVIONICS | PB-01 | (-23.4, 0, 0) | 4 modules, 0.9×1.0×0.8 | Aluminum alloy / metallic enclosure | PB-01 data bus, PM-01 feed, sensors |
| AN-01 | High-Gain Dish Antenna | 12_ANTENNAS_AND_SENSORS | PB-01 | (-28.9, 0, 0) | Ø 4.0, depth 0.7 | Metallic reflective surface | PB-01 forward face, RF feed horn |
| EP-01 | Electric Propulsion Assembly | 07_ELECTRIC_PROPULSION | TR-01 | (28.6, 0, 0) | ring r 2.55, 6 ion + 4 Hall, PPU ×4 | Titanium / ceramic / high-temp alloy | Truss fwd ring, PCS-01/PM-01 feed, tanks |
| PT-01 | Electric Propellant Tank Set | 09_POWER_SYSTEM | TR-01 | (19.9, 0, 0) | 4 tanks r 0.75 at X 19.4/20.4 m | Titanium tank representation | EP-01 feed lines, tank frame |
| NTP-01 | Optional Nuclear Thermal Propulsion | 08_NUCLEAR_THERMAL_PROPULSION | — | (32.5, 0, 0) | engine r 0.8 L 2.4, nozzle exit r 1.6 L 1.8, tank r 1.2 | Titanium / high-temp alloy / metallic nozzle | Separate optional interface; not interchangeable with EP |
| ES-01 | Energy Storage System | 09_POWER_SYSTEM | TR-01 | (0.3, 0, -1.45) | 4 modules, 1.0×0.9×0.7, 100 kWh nominal | Aluminum enclosure / Li-ion representation | PM-01 DC bus, PCS-01 charge path (conceptual) |
| PM-01 | Power Management and Distribution | 09_POWER_SYSTEM | TR-01 | (-2.8, 0, 1.45) | 3 boxes, 1.1×0.9×0.7 | Aluminum alloy / HV electronics | PCS-01, ES-01, EP-01 PPU, SA-01 |
| SENS-01 | Star Trackers | 12_ANTENNAS_AND_SENSORS | PB-01 | (-22.5, 0, 0) | 2 units, ~0.3 | Dark optical baffle / metal housing | PB-01 avionics data bus |
| SENS-02 | Optical Cameras | 12_ANTENNAS_AND_SENSORS | PB-01 | (-24.0, 0, 0) | 2 units, r 0.16, L 0.38 | Dark optical glass / metal housing | PB-01 instrument platform |
| SENS-04 | LIDAR Sensor | 12_ANTENNAS_AND_SENSORS | PB-01 | (-26.2, 0, 0) | r 0.22, L 0.35 | Dark optical aperture / metal housing | PB-01 platform, AV-01 |
| AN-02 | Low-Gain Antennas | 12_ANTENNAS_AND_SENSORS | PB-01 | around X ≈ -22.9 | 4 whips, L 1.2 | Metallic reflective surface | PB-01 |

## Component identification system in renders

See `Renders/subsystem_details/annotated_top_view.png` for the annotated layout:
ID + name labels with leader lines, a 15-item legend, title block and overall /
truss dimension indicators. The engineering title block reads:

```
PROJECT: HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE
DESIGN CLASS: CONCEPTUAL SPACECRAFT
REFERENCE ARCHITECTURE: KODECHARYA
PRIMARY MODEL: BLENDER    PARAMETRIC CAD: OPENSCAD
UNITS: METRIC    MODEL STATUS: CONCEPTUAL DESIGN
```

## Material assignment

| Material key | Appearance | Used on |
|---|---|---|
| carbon_fiber | dark composite | truss longerons, diagonals, radiator underframe |
| alu_alloy | light aluminum | truss frames, PMAD, avionics, brackets, dish hub |
| titanium | medium metal | flanges, struts, tanks, booms, hinges |
| reactor_ceramic | light industrial ceramic-metal | reactor casing and end caps |
| shielding | dark dense metal | shield disc, nozzle exit rim |
| radiator_coat | very dark high-emissivity | radiator panels |
| solar_cell | deep blue-black | photovoltaic cells |
| solar_frame | light aluminum | solar panel frames and booms |
| payload_white | white aerospace finish | payload bus shell and caps |
| gold_mli / silver_mli | metallic gold / silver foil | MLI bands, tank bands |
| antenna_metal | reflective metal | high-gain dish, feed horn, low-gain whips |
| cable_black | black insulation | harnesses, conduits, data lines |
| thruster_metal / thruster_ceramic | titanium / dark ceramic | ion, Hall and NTP hardware |
| battery_module | dark module | battery boxes |
| instrument_gray | gray enclosure | sensors, junction boxes, connectors |
| dark_glass | dark optical | camera lenses, LIDAR aperture, tracker baffles |
| annotation / annotation_line | light blue emission | labels, leader lines, dimensions |
