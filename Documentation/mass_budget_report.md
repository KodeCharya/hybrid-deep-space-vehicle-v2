# MASS BUDGET REPORT

**Document:** HDSV-V2-MBR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Budget summary

| Item | Value |
|---|---|
| Dry mass (components) | 13586.50 kg |
| Dry mass margin (20%) | 2717.30 kg |
| Xenon propellant (4 tanks) | 8000.00 kg |
| **Wet mass** | **24303.80 kg (24.30 t)** |
| Reference range | 20-50 t |
| Within range? | True (14% of range) |
| Dry mass fraction / propellant fraction | 67.1% / 32.9% |
| Optional NTP module (excluded) | 2500 kg |
| Closure delta | 0.000 kg |

## 2. Component mass budget

| ID | Component | Subsystem | Qty | Unit (kg) | Total (kg) | Basis | Confidence |
|---|---|---|---|---|---|---|---|
| R-01 | Nuclear Reactor Module | Nuclear power | 1 | 2200.0 | 2200.0 | ASSUMPTION A-005 | Low |
| SH-01 | Radiation Shielding Assembly | Nuclear power | 1 | 1800.0 | 1800.0 | ASSUMPTION A-006 | Low |
| PC-01 | Power Conversion System (Brayton units) | Nuclear power | 4 | 350.0 | 1400.0 | ASSUMPTION A-007 (350 kg/unit) | Low |
| PCS-01 | Power Conditioning Electronics | Electrical power | 4 | 120.0 | 480.0 | ASSUMPTION (120 kg/box) | Low |
| TR-01 | Main Structural Truss | Structure | 1 | 650.0 | 650.0 | CALCULATED A-009 | Medium |
| RD-01 | Thermal Radiator Assembly | Thermal | 1 | 2340.0 | 2340.0 | LITERATURE A-008 x 260 m2 | Medium |
| TH-01 | Thermal Control Loop Hardware | Thermal | 1 | 280.0 | 280.0 | ASSUMPTION (pumps, HX, accumulators, pipes) | Low |
| SA-01 | Solar Array Assembly | Electrical power | 4 | 100.8 | 403.2 | LITERATURE A-010 x 96 m2 | Medium |
| PB-01 | Payload Bus and Instruments | Payload | 1 | 1200.0 | 1200.0 | ASSUMPTION A-011 | Low |
| AV-01 | Avionics Module | Avionics | 4 | 40.0 | 160.0 | ASSUMPTION (40 kg/module) | Low |
| AN-01 | Antennas and Communications | Communications | 1 | 150.0 | 150.0 | ASSUMPTION (HGA + LGA set) | Low |
| SENS-01 | Star Trackers | Sensors | 2 | 7.0 | 14.0 | ASSUMPTION | Low |
| SENS-02 | Optical Cameras | Sensors | 2 | 6.0 | 12.0 | ASSUMPTION | Low |
| SENS-04 | LIDAR Sensor | Sensors | 1 | 14.0 | 14.0 | ASSUMPTION | Low |
| EP-01 | Electric Propulsion Assembly | Electric propulsion | 1 | 520.0 | 520.0 | ASSUMPTION (thrusters + PPU + frame) | Low |
| PT-01 | Electric Propellant Tank Set | Electric propulsion | 4 | 120.0 | 480.0 | ASSUMPTION (120 kg/tank) | Low |
| PM-01 | Power Management and Distribution | Electrical power | 3 | 60.0 | 180.0 | ASSUMPTION (60 kg/box) | Low |
| ES-01 | Energy Storage System | Electrical power | 4 | 208.32 | 833.3 | LITERATURE A-012 (100 kWh / 120 Wh/kg) | Medium |
| HAR-01 | Harness and Electrical Conduits | Electrical power | 1 | 320.0 | 320.0 | ASSUMPTION (approx. 4% of dry mass) | Low |
| MLI-01 | Thermal Blankets and Insulation | Thermal | 1 | 150.0 | 150.0 | ASSUMPTION | Low |
| | Dry margin 20% | Margin | 1 | 2717.30 | 2717.30 | A-023 | Medium |
| GEN-01 | Xenon propellant | Electric propulsion | 1 | 8000.0 | 8000.0 | A-024 | Low |
| | **WET MASS** | | | | **24303.80** | Sum | |

## 3. Centre of mass and inertia (point-mass model)

| Metric | Value |
|---|---|
| Included mass | 24303.80 kg |
| CoM x, y, z | 13.16, 0.00, -0.03 m |
| Inertia diagonal Ixx, Iyy, Izz | 2327, 4586371, 4584046 kg m2 |

The CoM is at x = +13.16 m (reactor side) because the reactor, shield, power conversion, radiators and propellant are all at +X. This must be considered for thrust vector alignment through the CoM.

![Mass distribution and CoM](../Engineering_Analysis/plots/08_mass_distribution_com.png)

![Budgets](../Engineering_Analysis/plots/07_mass_power_thermal_budgets.png)

## 4. Reconciliation and uncertainty

- The wet mass (24.30 t) is inside the 20-50 t reference range (14% of the range).
- Component confidence counts: {"Low": 16, "Medium": 4}.
- Mass classes: {"ASSUMPTION": 16, "CALCULATED": 1, "LITERATURE": 3}.
- Most component masses are Low-confidence assumptions. A 20% dry margin is carried (A-023).
- Reconciliation is a bookkeeping closure, not a validated mass properties analysis.