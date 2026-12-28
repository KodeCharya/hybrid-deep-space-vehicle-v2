# SYSTEM REQUIREMENTS DOCUMENT (SRD)

**Document:** HDSV-V2-SRD-001  **Version:** 2.0  **Date:** 2026-12-27
**Reference architecture:** [KodeCharya article](https://medium.com/@kodecharya/systems-engineering-review-subsystem-trade-offs-for-a-hybrid-power-deep-space-vehicle-6ca55e4535ae)

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

Requirement classes: **[A]** article-derived, **[L]** literature-supported, **[C]** conceptual assumption, **[D]** derived requirement.

## 1. Mission and system requirements

| ID | Requirement | Value | Class | Verification method |
|---|---|---|---|---|
| SR-01 | Mission class | Robotic outer-planet exploration; in-space assembled | A | Document review |
| SR-02 | Gross (wet) mass | 20-50 t; current budget 24.30 t | A / D | Mass budget reconciliation (`TestBudgets`) |
| SR-03 | Main electrical power | Fission reactor 50-300 kWe range; reference 200 kWe gross | A | Power budget closure |
| SR-04 | Secondary power | Deployable solar arrays; 30 kWe nominal at 1 AU | A / C | Solar model (`TestPhysics`) |
| SR-05 | Main propulsion | Nuclear electric propulsion (ion + Hall thrusters) | A | EP performance calculator |
| SR-06 | Optional propulsion | Separate nuclear thermal module, not combined with EP | A / C | NTP calculator; mass budget exclusion |
| SR-07 | Thermal rejection | High-temperature radiator, 500 K reference; article ratio ~130 m2/100 kWe | A | Stefan-Boltzmann sizing |
| SR-08 | Main structure | Longitudinal space-frame truss, 44 m, cross-section 2.2 m, 18 bays | C | Geometry + bar FE |
| SR-09 | Distribution voltage | 600-1000 Vdc design window (800 Vdc reference) | C | ICD review |
| SR-10 | Mission duration | 5 years nominal analysis window | A / C | Mission simulation |
| SR-11 | Assembly | In-space assembly; no launch-load design claimed | A | Document review |
| SR-12 | Traceability | Every assumed value labelled with confidence and source | C | `test_assumption_register` |

## 2. Derived system requirements (V2)

| ID | Derived requirement | Basis | Current status |
|---|---|---|---|
| DR-01 | Power balance: P_reactor = P_aux + P_EP + P_spare | Energy conservation | 200.0 = 19.3 + 170.0 + 10.7 kWe (closes) |
| DR-02 | Radiator capacity >= main loop heat load x design margin | Q = eps sigma A (T^4 - T_s^4) | Two-sided: 2.28x margin; one-sided: 1.14x -> WARNING |
| DR-03 | Truss axial load case within allowable and buckling margin > 1 | 1 g axial bar FE | 49.7 MPa, margin 3.55 -> PASS |
| DR-04 | Truss lateral load case within allowable | 0.2 g lateral bar FE | 397 MPa > 250 MPa -> FAIL; limit to <= 0.1 g or stiffen |
| DR-05 | Solar power counted only at its actual distance | Inverse-square irradiance | 1.24 kWe at Jupiter -> not usable for outer-planet cruise |
| DR-06 | Mission delta-v sufficient for outer-planet transfer | Rocket equation / spiral | 9.42 km/s available vs 16.73 km/s to Jupiter -> WARNING |
| DR-07 | Coolant inlet consistent with radiator surface temperature | Q = mdot cp dT | 600-620 K inlet vs 500 K surface -> WARNING |
| DR-08 | Optional NTP mass excluded from primary vehicle | Mass budget | Excluded (2500 kg) -> WARNING if added |

## 3. Verification summary

Automated validation status: **PASS** (33 PASS, 0 FAIL, 0 ERROR, 9 NOT PERFORMED).
See `verification_and_validation_report.md` for details.