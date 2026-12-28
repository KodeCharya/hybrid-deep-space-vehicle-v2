# HYBRID NUCLEAR-SOLAR DEEP SPACE VEHICLE - V2

**Conceptual engineering demonstrator** of a hybrid nuclear-solar deep-space
exploration vehicle, upgraded from the V1 visual prototype (Phase 0-16 of the
V2 master prompt).

- **Reference article:** [KodeCharya - Systems Engineering Review: Subsystem Trade-offs for a Hybrid Power Deep Space Vehicle](https://medium.com/@kodecharya/systems-engineering-review-subsystem-trade-offs-for-a-hybrid-power-deep-space-vehicle-6ca55e4535ae)
- **V1 original (unchanged):** `../Hybrid_Deep_Space_Vehicle`
- **V1 backup archive:** `../Hybrid_Deep_Space_Vehicle_V1_BACKUP.zip` (+ SHA-256 in `../V1_BACKUP.sha256`)
- **Final archive:** `../Hybrid_Deep_Space_Vehicle_V2_COMPLETE.zip`
- **Units:** SI; Blender 1 unit = 1 m; OpenSCAD 1 m = 1000 mm
- **Status:** conceptual, not flight-qualified. Most masses and temperatures are labelled ASSUMPTIONS.

> Every number is tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED.
> Analyses not performed (neutronics, CFD, certified FEA, radiation transport,
> SPICE/Tudat trajectory, hardware tests) are listed in
> `Validation/validation_dashboard.md`.

## Headline results (from the actual code runs)

| Area | Result | Note |
|---|---|---|
| Wet mass | **24.30 t** (dry 13.59 t + 20% margin 2.72 t + 8.00 t Xe) | Inside 20-50 t reference range |
| Centre of mass | **x = +13.16 m** (wet, point-mass model) | Reactor-heavy stack |
| Reactor balance | 800 kWth -> **200 kWe** at 25%; aux **19.3 kWe**; EP **170 kWe**; spare 10.7 kWe | Balance closes |
| Thermal | Main loop **617.5 kW**; 260 m2 at 500 K: **2.28x margin two-sided**, **1.14x one-sided** | One-sided margin < 20% policy -> WARNING; needs 273 m2 one-sided |
| Radiator equilibrium T | 406.8 K (two-sided) / 483.7 K (one-sided) at 260 m2, 617.5 kW | Below the 500 K reference |
| Electric propulsion | **8.42 N**, 30.8 kg/day, Isp_eff **2406 s**, burn 259.6 days, **9.42 km/s** with 8 t Xe | Generic thrusters, not qualified |
| Solar | 33.5 kWe BOL at 1 AU; **1.24 kWe at Jupiter**; 0.365 kWe at Saturn | Solar is a 1 AU supplement only |
| Battery | 100 kWh, 80 kWh usable, 833 kg, 31.3 h at critical load | 72 kWh delivered (RTE 0.90) |
| Truss bar FE | 76 nodes, 220 elements, mass 558.6 kg; axial 1 g **PASS** (49.7 MPa, buckling margin 3.55, 31.2 mm tip) | Lateral 0.2 g **FAIL** (397 MPa, 3.49 m) |
| Mission spiral | 1 AU -> **2.50 AU at 5 years**; Jupiter **not reached** | Needs ~12.3 t Xe for an Edelbaum spiral to Jupiter |
| NTP (optional, separate) | 10 kN, Isp 900 s, 513 kg LH2 -> 452 s burn, 237 m/s | Architecture demonstrator only |
| Validation | **33 PASS / 0 FAIL / 0 ERROR**, 9 NOT PERFORMED | `Validation/validation_dashboard.md` |
| Blender | **3,060 meshes** (717 V1 + 2,343 V2 detail; LOD 1/2/3 = 717/112/2,231), 23 cameras, 15 collections | Original hierarchy preserved |
| OpenSCAD | 13 new parametric engineering parts, all 13 STLs watertight | `Detailed_Components/STL/` |

## Repository structure

```
Hybrid_Deep_Space_Vehicle_V2/
├── Blender/
│   ├── hybrid_spacecraft.blend       # V2 model (built from JSON, 15 collections)
│   ├── build_spacecraft.py           # V1 builder + calls detail_pass
│   ├── detail_pass.py                # V2 LOD 2/3 detail pass (2,343 objects) + cameras
│   ├── materials.py, render_settings.py, animation.py, export.py, verify_model.py
│   ├── render_v2.py                  # V2 renders -> Renders/v2/
│   ├── verify_v2.py                  # -> Validation/blender_model_stats.json
│   └── lod_control.py                # hide LOD 3 / LOD 2 objects
├── OpenSCAD/
│   ├── main_spacecraft.scad, assembly.scad, global_parameters.scad (generated)
│   ├── 15 V1 modules (truss, reactor, radiator, solar, propulsion, ...)
│   └── engineering_components.scad   # V2: 13 parametric engineering parts
├── Detailed_Components/
│   ├── STL/                          # 13 watertight part STLs (v2_*.stl)
│   └── README.md
├── Configuration/
│   ├── master_parameters.json        # V2 single source of truth (components, budgets, assumptions, interfaces)
│   ├── spacecraft_parameters.json    # geometry config (m); sync -> OpenSCAD mm
│   ├── component_registry.json, subsystem_interfaces.json, engineering_assumptions.json
│   ├── component_mass_budget.csv, power_budget.csv, thermal_budget.csv
│   ├── build_master_database.py      # generates the V2 database + CSVs
│   └── sync_openscad.py
├── Physics/
│   ├── common.py
│   ├── reactor_power.py, thermal_radiator.py, electric_propulsion.py,
│   │   ntp_propulsion.py, solar_battery.py, budgets.py, structural_fe.py
│   ├── run_all_physics.py
│   └── results/*.json                # 8 result files
├── Simulation/
│   ├── mission_simulation.py         # planar low-thrust spiral (scipy ODE)
│   └── results/mission_timeseries.csv
├── Engineering_Analysis/
│   ├── audit_report.md               # Phase 1 engineering audit
│   ├── generate_diagrams.py
│   └── plots/                        # 18 PNGs (00 dashboard, 01-13 analysis plots, 14-17 flow/load diagrams)
├── Renders/
│   ├── v2/                           # 11 V2 renders (hero, cutaway, close-ups, exploded, annotated, NTP)
│   └── (V1 views and subsystem_details copied from V1)
├── Animation/spacecraft_presentation.mp4   # V1 60 s presentation reused; not re-rendered in V2
├── Exports/STL|OBJ|glTF              # V2 Blender exports + V1 OpenSCAD STLs
├── Documentation/                    # 16 V2 documents + 5 V1 documents + generate_docs.py
├── Validation/                       # test_results.json, validation_dashboard.md/.json/.png, blender_model_stats.json
├── Tests/run_validation.py           # 33 automated checks + dashboard
├── Backups/                          # milestone ZIP archives
├── CHANGELOG.md, BUILD_INSTRUCTIONS.md, README.md, README_V1.md
```

## Quick start

```bash
cd ~/Documents/project-01/Hybrid_Deep_Space_Vehicle_V2

# 1. Build V2 database and run all physics / simulation (about 15 s)
python3 Configuration/build_master_database.py
python3 Physics/run_all_physics.py

# 2. Rebuild the Blender V2 model (reads the JSON; 1 unit = 1 m)
blender --background --factory-startup --python Blender/build_spacecraft.py

# 3. Verify the model and render V2 views
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/verify_v2.py
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_v2.py

# 4. Export STL / OBJ / glTF
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/export.py

# 5. OpenSCAD detailed parts
cd OpenSCAD
openscad -D 'PART="truss_joint"' -o ../Detailed_Components/STL/v2_truss_joint.stl engineering_components.scad

# 6. Plots, diagrams, documents, validation dashboard
cd ..
python3 Engineering_Analysis/generate_diagrams.py
python3 Documentation/generate_docs.py
python3 Tests/run_validation.py
```

See `BUILD_INSTRUCTIONS.md` for full details and known limitations.

## Key deliverables map (Phase 16)

| Required deliverable | Location |
|---|---|
| Original V1 backup | `../Hybrid_Deep_Space_Vehicle_V1_BACKUP.zip` (also copied to `Backups/`) |
| Upgraded Blender source + scripts | `Blender/` |
| Upgraded OpenSCAD source | `OpenSCAD/` |
| Shared engineering configuration | `Configuration/` |
| Detailed component models | `Detailed_Components/`, `OpenSCAD/engineering_components.scad`, `Blender/detail_pass.py` |
| Physics calculation scripts | `Physics/` |
| Simulation outputs | `Simulation/results/`, `Physics/results/` |
| Engineering analysis | `Engineering_Analysis/` |
| Renders | `Renders/`, `Renders/v2/` |
| Animation | `Animation/spacecraft_presentation.mp4` |
| STL / OBJ / GLB exports | `Exports/` |
| Documentation | `Documentation/` (start with `design_review.html`, `system_requirements_document.md`, `verification_and_validation_report.md`) |
| Validation reports | `Validation/` |
| Build instructions | `BUILD_INSTRUCTIONS.md` |
| Changelog V1 -> V2 | `CHANGELOG.md` |
| Complete archive | `../Hybrid_Deep_Space_Vehicle_V2_COMPLETE.zip` |

## License / use

Portfolio and design-review demonstrator. Do not use as a real nuclear, thermal,
structural or propulsion design. Reactor physics beyond the 0-D energy balance,
neutronics, CFD, certified FEA and trajectory optimisation were not performed.
