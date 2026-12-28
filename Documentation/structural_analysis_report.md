# STRUCTURAL ANALYSIS REPORT

**Document:** HDSV-V2-SAR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Method

- **Solver:** in-house 3-D pin-jointed bar-element direct stiffness method (NumPy). CalculiX/Abaqus/ANSYS are not installed on this machine; this is the documented lower-fidelity alternative.
- **Model:** 76 nodes, 220 bar elements ({"longeron": 72, "frame": 76, "diagonal": 72}), 228 DOF, 12 fixed DOF at station 0 (x = -22 m).
- **Material:** CFRP tube, E = 70 GPa, density 1600 kg/m3, conceptual allowable 250 MPa (ASSUMPTION).
- **Sections:** longeron 1.2e-3 m2, frame 4.0e-4 m2, diagonal 3.0e-4 m2.
- **Load cases:** (A) 1.0 g axial compression at +X tip; (B) 0.2 g lateral (+Z) at +X tip. Applied load = wet mass x g.

### Truss mass from FE geometry

| Item | Content |
|---|---|
| Equation | `m = sum(rho * A_i * L_i) + 90 kg fittings` |
| Inputs | rho = 1600 kg/m3, element areas above, 18 bays x 2.444 m |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/structural_fe.py |
| Assumptions | A-009, A-017 |
| Output | 558.6 kg from geometry; 650 kg with fittings (matches A-009) |
| Limitations | No joint mass detail |
| Confidence | Medium |

## 2. Results

| Load case | Total load (kN) | Max displacement (mm) | Max compression (MPa) | Max tension (MPa) | Allowable (MPa) | Status |
|---|---|---|---|---|---|---|
| axial_1g | -238.3 | 31.21 | -49.65 | 0.00 | 250 | PASS |
| lateral_0.2g | 47.7 | 3487.61 | -397.23 | 397.23 | 250 | FAIL |

## 3. Buckling check (longeron bay)

| Item | Value |
|---|---|
| Element | Longeron bay (100 x 100 x 3 mm CFRP tube) |
| Length / E / I | 2.44 m / 70 GPa / 1.829e-6 m4 |
| Euler critical load | 211.5 kN |
| Max longeron compression (1 g) | 59.58 kN |
| Buckling margin | 3.55 |

## 4. Thermal expansion (free, uniform 100 K)

| Material | alpha (1/K) | Expansion over 44 m (mm) |
|---|---|---|
| CFRP | 0.5e-6 | 2.2 |
| Aluminium | 22e-6 | 96.8 |

## 5. Assessment

- **Axial 1 g:** PASS at 49.7 MPa with buckling margin 3.55 and 31.2 mm tip deflection.
- **Lateral 0.2 g:** FAIL. Peak stress 397 MPa exceeds the conceptual 250 MPa allowable and tip deflection is 3.49 m. Action: limit lateral manoeuvre load to <= 0.1 g, or add bending stiffness / launch restraints.
- FE axial deflection agrees with the analytic bar solution F L / (4 A E) within 0.2% (see validation test).
- Deployment load is a first-order hinge-root moment estimate only; hinge hardware is not sized.

![Truss FE results](../Engineering_Analysis/plots/09_truss_fe_results.png)

![Load path](../Engineering_Analysis/plots/16_structural_load_path.png)

## 6. Limitations

- Pin-jointed bar idealisation: no beam bending stiffness, no joint eccentricity, no bolt/weld detail stress.
- No modal, dynamic, fatigue or buckling eigenvalue analysis was performed.
- Material properties and allowables are assumptions; no test data or knock-down factors.