# VERIFICATION AND VALIDATION REPORT

**Document:** HDSV-V2-VVR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Summary

| PASS | FAIL | ERROR | SKIP | NOT PERFORMED | Overall |
|---|---|---|---|---|---|
| 33 | 0 | 0 | 0 | 9 | **PASS** |

Run command: `python3 Tests/run_validation.py` (8.2 s, 2026-12-27 21:08:00).

## 2. Automated checks by category

### TestConfig

JSON integrity, component database, interfaces, assumptions, CSV consistency

| Test | Status | Detail |
|---|---|---|
| test_assumption_register | PASS |  |
| test_budget_csv_consistency | PASS |  |
| test_component_database_fields | PASS |  |
| test_interface_references_valid | PASS |  |
| test_master_json_integrity | PASS |  |

### TestGeometry

Blender/OpenSCAD mm sync, hierarchy, IDs, envelope separation, LOD counts

| Test | Status | Detail |
|---|---|---|
| test_assembly_hierarchy | PASS |  |
| test_blender_open_scad_consistency | PASS |  |
| test_component_envelope_separation | PASS |  |
| test_component_ids_registered | PASS |  |
| test_no_detail_object_name_collisions | PASS |  |
| test_openscad_sync_dimensions | PASS |  |

### TestBudgets

Mass/power/thermal closure, warnings, CoM and inertia

| Test | Status | Detail |
|---|---|---|
| test_centre_of_mass_and_inertia | PASS |  |
| test_consistency_warnings_present | PASS |  |
| test_mass_budget_closure | PASS |  |
| test_power_budget_closure | PASS |  |
| test_thermal_budget_closure | PASS |  |

### TestPhysics

Independent recomputation of reactor, EP, NTP, radiator, solar, battery, FE results

| Test | Status | Detail |
|---|---|---|
| test_ep_equations_independent | PASS |  |
| test_ep_isp_sensitivity_monotonic | PASS |  |
| test_no_fabricated_results_labelled | PASS |  |
| test_ntp_equations | PASS |  |
| test_radiator_area_calculation | PASS |  |
| test_reactor_energy_balance | PASS |  |
| test_solar_power_calculation | PASS |  |
| test_structural_fe_results | PASS |  |

### TestSimulation

Mission ODE outputs, CSV, independent analytic burn check

| Test | Status | Detail |
|---|---|---|
| test_mission_simulation_results | PASS |  |
| test_mission_timeseries_csv | PASS |  |
| test_simulation_integrates_independently | PASS |  |

### TestExports

STL/OBJ/GLB integrity, 13 watertight detailed STLs, renders, plots

| Test | Status | Detail |
|---|---|---|
| test_detailed_component_stls | PASS |  |
| test_engineering_analysis_files | PASS |  |
| test_exports_integrity | PASS |  |
| test_renders_and_plots_present | PASS |  |

### TestCAD

OpenSCAD compilation and source presence

| Test | Status | Detail |
|---|---|---|
| test_cad_compilation | PASS |  |
| test_openscad_source_files | PASS |  |

## 3. Analyses NOT performed (documented limitations)

| Analysis | Why not performed |
|---|---|
| Neutron transport / criticality / reactor physics | Requires validated specialist code and qualified nuclear data; only 0-D energy balance performed. |
| CFD coolant / radiator flow analysis | No CFD solver installed; first-order coolant transport only. |
| Detailed finite-element stress analysis (CalculiX/Abaqus/ANSYS) | Solvers not installed; an idealised 3-D pin-jointed bar FE was solved with NumPy instead. |
| Brayton cycle off-design performance | No Brayton cycle code; efficiency treated as parameter. |
| Radiation dose / shield transport analysis | Requires radiation transport tool and source term; shield mass is an assumption. |
| Ephemeris / SPICE / Tudat trajectory optimisation | Not available; planar two-body spiral integrated with scipy only. |
| Thruster lifetime, erosion and plume models | Generic algebraic performance model only. |
| Modal, dynamic, fatigue and buckling eigenvalue FEA | Not performed; only Euler column hand check. |
| Physical hardware tests | Conceptual desk study; no hardware exists. |

![Validation dashboard](../Engineering_Analysis/plots/00_validation_dashboard.png)

## 4. Interpretation

- PASS means the automated check ran and its numerical or file assertion held. It does not mean the design is flight qualified.
- Warning-level engineering findings from the analysis (radiator one-sided margin, lateral truss load case, solar at outer planets, coolant inlet temperature, NTP mass exclusion, mission reach) are recorded in the budgets and reports, not hidden.
- External FEA, CFD, neutronics, radiation transport and ephemeris tools were unavailable; lower-fidelity alternatives are documented in each report.
