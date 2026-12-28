# CHANGELOG - V1 to V2

All modifications from V1 (`Hybrid_Deep_Space_Vehicle`, commit `8e1524a`) to V2
(`Hybrid_Deep_Space_Vehicle_V2`). V1 was never modified; it was archived first.

## Phase 0 - Backup and version control
- Created `../Hybrid_Deep_Space_Vehicle_V1_BACKUP.zip` (27 MB, 85 files) from V1 without `.git`.
- Wrote `../V1_BACKUP.sha256` (archive SHA-256) and `../V1_SOURCE_FILES.sha256` (SHA-256 of all 74 V1 source files).
- Created V2 tree: `Blender, OpenSCAD, Configuration, Physics, Simulation, Engineering_Analysis, Detailed_Components, Renders, Animation, Exports, Documentation, Validation, Tests, Backups`.
- Copied V1 working tree into V2 as a baseline (Renders, Animation, Exports, docs, Blender, OpenSCAD, Configuration).
- Milestone archives stored in `Backups/`.

## Phase 1 - Engineering audit
- Added `Engineering_Analysis/audit_report.md`: 18 subsystems reviewed, 20 prioritised findings (P1-P3), 9 residual risks.
- Audit findings with WARNING status: radiator one-sided margin, lateral truss load case, solar at outer planets, coolant inlet temperature, NTP mass exclusion, mission reach, fuel/tank storage density.

## Phase 2 - Master systems engineering model
- Added `Configuration/build_master_database.py` and generated:
  - `master_parameters.json` (21 components with mass, CoM, dimensions, material, temperature window, power, heat, interfaces, mounting, status, source, confidence; 26 assumptions; interfaces; budgets).
  - `component_mass_budget.csv`, `power_budget.csv`, `thermal_budget.csv`.
  - `subsystem_interfaces.json` (10 electrical, 12 mechanical, 4 fluid interfaces).
  - `engineering_assumptions.json` (26 assumptions with confidence).

## Phase 3 - Reactor and power system
- Added `Physics/reactor_power.py`: P_th = P_e/eta, waste heat, auxiliaries, net propulsion power; efficiency sensitivity 20-40%.
- Reference: 800 kWth -> 200 kWe, 600 kW waste, 19.3 kWe aux, 180.7 kWe net, 170 kWe EP, 10.7 kWe spare.
- Blender: added coolant nozzles with bolt circles, primary loop lines, 4 Brayton machinery sets (turbine, compressor, alternator with fins, shaft, recuperator, ducts), HX shells with flanges, secondary piping, terminal boxes, cradles, relief valves, instrumentation ports.

## Phase 4 - Thermal engineering
- Added `Physics/thermal_radiator.py`: Stefan-Boltzmann sizing for 350-650 K, two-sided vs one-sided, 20% margin, equilibrium temperature, coolant dT, wing temperature distribution; 2 plots.
- Finding: 260 m2 sufficient at 500 K two-sided (2.28x); one-sided margin 1.14x -> insufficient with 20% policy (needs 273 m2); equilibrium T 406.8 K / 483.7 K; at 400 K needs 278 m2.
- Blender: headers with bolted flanges, 24 heat-pipe stubs, 72 coolant channels, panel frames, ribs, interface pads, hinge clevises/pins, 12 temp sensors, 2 flow meters, MLI strips, pumps, accumulators, isolation valves.

## Phase 5 - Electric propulsion
- Added `Physics/electric_propulsion.py`: F = 2 eta P / v_e, mdot = F/v_e, rocket equation, power and Isp sensitivity, single-technology comparison.
- Reference: 8.418 N, 3.567e-4 kg/s (30.82 kg/day), Isp_eff 2406 s, burn 259.5 days, 9421 m/s.
- Blender: gimbal yokes/pins, mount plates/bolts, magnetic rings, gas distributors, inlets, cathodes with keepers/brackets/cables, harness/PPU cables, thermal plates; Hall inner/outer poles, anodes, cathodes; frame gussets; PPU fins/connectors/feet; tank saddles, bosses, valves, feed stubs, thermocouples, pressurant manifold.

## Phase 6 - Optional NTP
- Added `Physics/ntp_propulsion.py`: F = mdot v_e, Isp, burn, impulse, jet power; sensitivity.
- Reference: 10 kN, Isp 900 s, 1.133 kg/s, 512.6 kg LH2, 452 s burn, 237.4 m/s.
- Blender: thrust struts, mount flange with 16 bolts, turbopump + duct, feed segments, valves, service ports, nozzle stiffening rings, rim bolts, tank brackets and bands, insulation patch.

## Phase 7 - Solar array and battery
- Added `Physics/solar_battery.py`: P = S A eta packing degradation losses cos(theta); 7 distances; pointing cases; battery energy model.
- Reference: 33.5 kWe BOL / 29.3 kWe EOL at 1 AU; 1.24 kWe at Jupiter; 0.365 kWe at Saturn; battery 80 kWh usable, 72 kWh delivered, 833 kg, 31.3 h critical endurance.
- Blender: cell cover glass, busbars, interconnect strips, perimeter/cross frames, hinges/knuckles, SADA housing/motor/bearing and bolt circle, spring housings, connectors/glands.

## Phase 8 - Structural and mechanical engineering
- Added `Physics/structural_fe.py`: 3-D pin-jointed bar FE (76 nodes, 220 elements) solved with NumPy direct stiffness; axial 1 g and lateral 0.2 g load cases; Euler buckling; thermal expansion; deployment estimate.
- Results: truss mass 558.6 kg; axial PASS (49.65 MPa, 31.2 mm, buckling margin 3.55); lateral FAIL (397 MPa, 3.49 m); CFRP expansion 2.2 mm vs Al 96.8 mm.
- Blender: 76 gusset brackets with bolts, end-ring bolt circles, cable trays and clamps, pipe saddles, equipment plates, 5 access panels, handling lugs, alignment fixtures.

## Phase 9 - Integrated budgets
- Added `Physics/budgets.py`: mass/power/thermal closure, point-mass CoM and inertia, mass distribution, rule-based inconsistency detection (5 warnings, 0 errors).
- Mass 24.30 t wet; CoM (13.16, 0.00, -0.03) m; inertia diag (2327, 4.586e6, 4.584e6) kg m2.
- Plots 07 (budgets) and 08 (mass distribution + CoM).

## Phase 10 - Orbital mechanics and mission physics
- Added `Simulation/mission_simulation.py`: planar heliocentric two-body ODE with tangential thrust and propellant exhaustion event, scipy DOP853, 5-year window.
- Outputs: `Simulation/results/mission_timeseries.csv` (2000 rows) and 4 plots (10-13).
- Results: burn 259.6 days, dv 9420.9 m/s, 2.50 AU at 5 years, Mars crossed at 214.5 days, 2.77 AU at 455.5 days, Jupiter not reached; Edelbaum Jupiter dv 16728 m/s -> 12.3 t Xe needed.

## Phase 11 - Extreme Blender detailing
- Added `Blender/detail_pass.py`: **2,343 new objects** (LOD 2: 112, LOD 3: 2,231) with functional purpose, plus 8 detail cameras.
- Blender V2: **3,060 mesh objects**, 3,128 total, 23 cameras, 15 collections preserved, 35,496 polygons.
- Every object carries `lod` and `subsystem` custom properties; added `Blender/lod_control.py`.
- Renders: 11 new views in `Renders/v2/`; exports regenerated (STL 4.9 MB, OBJ 5.6 MB, GLB 4.3 MB).

## Phase 12 - Advanced OpenSCAD engineering
- Added `OpenSCAD/engineering_components.scad`: 13 parametric modules (truss_joint, structural_bracket, equipment_plate, radiator_hinge, radiator_panel_frame, pipe_fitting, cable_bracket, tank_saddle, thruster_mount, antenna_mount, equipment_housing, access_panel, electrical_box) with tolerances, fastener patterns and clearance.
- Exported all 13 to `Detailed_Components/STL/v2_*.stl`; all watertight (trimesh check).
- V1 OpenSCAD modules kept unchanged and compiling.

## Phase 13 - Simulation and visualisation
- 18 plots in `Engineering_Analysis/plots/`: validation dashboard, reactor balance, radiator sizing, radiator temperature map, EP performance, NTP performance, solar/battery, budgets, mass/CoM, truss FE, 4 mission plots, power flow diagram, thermal flow diagram, structural load path, solar electrical architecture.
- 11 V2 Blender renders in `Renders/v2/`: hero, reactor cutaway, Brayton detail, EP cluster, radiator loop, solar detail, truss joint, payload detail, exploded, annotated top, optional NTP.
- Animation: V1 60 s presentation kept (not re-rendered in V2).

## Phase 14 - Documentation and traceability
- Added `Documentation/generate_docs.py` and 16 V2 documents:
  SRD, SAD, SDD, Mechanical Design Report, Power System Analysis, Thermal Analysis,
  Propulsion Performance Report, Mass Budget Report, Structural Analysis Report,
  Mission Analysis Report, Assumptions Register, V&V Report, ICD, BOM, Risk Register,
  Design Review (HTML).
- Each calculation states equation, inputs, units, source, assumptions, output, limitations, confidence.

## Phase 15 - Automated validation
- Added `Tests/run_validation.py` (33 tests, unittest) and dashboard outputs in `Validation/`.
- Result: 33 PASS, 0 FAIL, 0 ERROR, 9 NOT PERFORMED.
- Added `Blender/verify_v2.py` -> `Validation/blender_model_stats.json`.

## Phase 16 - Final deliverables
- `../Hybrid_Deep_Space_Vehicle_V2_COMPLETE.zip` contains the V2 project and the V1 backup archive.
- README, BUILD_INSTRUCTIONS, CHANGELOG added.

## Known differences / not done in V2
- Animation video was not re-rendered with V2 detail (V1 60 s video retained).
- No neutronics, CFD, certified FEA, radiation transport, SPICE/Tudat trajectory or hardware tests.
- V2 is not committed/pushed to GitHub unless the user asks.
