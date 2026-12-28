# Engineering Specifications

## 1. Purpose and data classification

This document defines the reference configuration of the Hybrid Nuclear-Solar
Deep Space Exploration Vehicle. Values are separated into three classes:

1. **Article-derived** — taken from the reference article.
2. **Visualization assumption** — chosen to produce a coherent, editable model.
3. **Requires validation** — engineering quantities that this concept model
   does not calculate or prove.

| Value | Design figure | Class |
|---|---|---|
| Spacecraft type | Hybrid nuclear-solar deep-space vehicle | Article |
| Mission | Robotic outer-planet exploration | Article |
| Gross mass | 20–50 t | Article |
| Nominal mass (visualization) | 30 t | Visualization assumption |
| Structural length | ~58 m | Visualization assumption |
| Reactor output | 50–300 kWe, reference 200 kWe | Article range; 200 kWe assumption |
| Secondary power | Deployable solar arrays | Article concept |
| Solar nominal output | 30 kWe | Visualization assumption |
| Main propulsion | Nuclear electric propulsion | Article |
| Secondary/optional propulsion | Nuclear thermal propulsion (separate module) | Article optional |
| Radiator ratio | ~130 m² per 100 kWe at 500 K | Article |
| Radiator nominal area | 260 m² (at 200 kWe, before margins) | Derived from article ratio |
| Radiation shadow cone | 10° | Article concept value (not analysis) |
| Distribution voltage | 600–1000 VDC | Visualization assumption |
| Structure | Longitudinal space-frame truss | Article |
| Materials | Carbon-fiber composite, aluminum-lithium, titanium | Article |
| Assembly | In-space assembly | Article |
| Mission duration | Multi-year (5 years nominal) | Article / assumption |

## 2. Coordinate system and units

- **X axis** — longitudinal. **+X = reactor and propulsion end**.
  **−X = payload and avionics end**.
- **Y axis** — horizontal lateral deployment (radiator and solar wings).
- **Z axis** — vertical.
- Blender: 1 unit = 1 m. OpenSCAD: 1 unit = 1 mm (1 m = 1000 mm).

## 3. Overall geometry (reference configuration)

| Item | Value |
|---|---|
| Overall structural length | ~58 m (X = −29 … +29 m) |
| Truss span | X = −22 … +22 m (44 m) |
| Truss cross-section | 2.2 m square |
| Truss beam size | 0.12 m; bay spacing ≈ 2.44 m (18 bays) |
| Payload bus | centered X = −25.2 m, length 6.4 m, Ø 3.0 m |
| High-gain dish | X = −28.9 m, Ø 4.0 m (aperture faces −X) |
| Solar wings | 4 × (8 m × 3 m), X centers −15 m and −6 m, span from Y = ±1.15 m |
| Radiator wings | 2 × (13 m × 10 m), X center 15 m, span from Y = ±1.15 m |
| Reactor module | centered X = +26.2 m, length 5.4 m, Ø 2.6 m (casing Ø 2.84 m) |
| Shielding disc | X = +23.3 m, Ø 5.2 m, thickness 0.55 m |
| Power conversion | 4 units on Ø 3.5 m ring at X = +22.0 m |
| Power conditioning | 4 boxes on Ø 3.0 m ring at X = +20.4 m |
| Electric propulsion | thrust frame X = +28.6 m, ring Ø 5.1 m |
| Ion / Hall thrusters | 6 ion (Ø 0.68 m), 4 Hall (Ø 0.52 m) |
| Propellant tanks | 4 spheres Ø 1.5 m at X = 19.4 / 20.4 m |
| Batteries | 4 modules below truss at X = −1.5 … +2.1 m |
| PMAD | 3 boxes above truss at X = −4.0 … −1.6 m |
| Optional NTP module | separate, X = +29.5 … +36.6 m when shown |

## 4. Subsystem mass/geometry allocation (visualization assumptions)

No mass budget closure is claimed. The 30 t nominal mass is a single number
used for presentation only; subsystem masses are not allocated or verified.

## 5. Radiator area check

Nominal radiator area per wing = 13.0 m × 10.0 m = 130 m².
Two wings = **260 m²**, matching the article ratio of 130 m² per 100 kWe at
200 kWe before any design margin. The model does not add margin; adding margin
requires increasing wing span/length in `spacecraft_parameters.json`
(`radiator.wing_length_x_m` or `radiator.wing_span_y_m`).

## 6. Geometry items that require validation

- Reactor geometry, shielding mass and radiation transport (the 10° shadow
  cone is a conceptual article statement, not a transport calculation).
- Thermal equilibrium and radiator performance at 500 K.
- Structural loads, truss stiffness and load paths.
- Thrust, propellant mass and burn duration for ion/Hall/NTP systems.
- Power balance, battery capacity and distribution losses.
- Mass budget closure and launch/assembly feasibility.
- NTP qualification and any internal reactor geometry (not modeled).

## 7. File and script references

- Master parameters: `Configuration/spacecraft_parameters.json`
- Component registry: `Configuration/component_registry.json`
- Blender builder: `Blender/build_spacecraft.py`
- OpenSCAD generator: `Configuration/sync_openscad.py`
