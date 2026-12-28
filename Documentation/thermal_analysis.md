# THERMAL ANALYSIS

**Document:** HDSV-V2-THA-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Heat loads (thermal budget)

| ID | Heat source | kW | Loop |
|---|---|---|---|
| HEAT-REACTOR | Reactor / power conversion waste heat (800 - 200) | 600.0 | Main radiator loop |
| HEAT-PMAD | PMAD conversion losses | 4.0 | Main radiator loop / cold plate |
| HEAT-PUMPS | Primary and thermal loop pump heat | 8.0 | Main radiator loop |
| HEAT-AVIONICS | Avionics electronics heat | 1.5 | Main radiator loop |
| HEAT-COMMS | Communications electronics heat | 0.8 | Main radiator loop |
| HEAT-PAYLOAD | Payload electronics heat | 3.0 | Main radiator loop |
| HEAT-BATTERY | Battery charge/discharge losses | 0.2 | Main radiator loop |
| HEAT-EP | Electric thruster waste heat (170 kWe in - 105.5 kW beam) | 64.5 | Thruster-local rejection (separate from main loop) |
| | **Main loop total** | **617.5** | Main radiator loop |
| | **EP local total** | **64.5** | Thruster-local |
| | **Total heat rejected** | **682.0** | All |

## 2. Radiator sizing - Stefan-Boltzmann model

### Radiator area required

| Item | Content |
|---|---|
| Equation | `Q = eps * sigma * A_eff * (T^4 - T_space^4), A_eff = n_sides * view_factor * A_panel` |
| Inputs | Q = 617.5 kW, eps = 0.90, view_factor = 0.85, T_space = 3 K, n_sides = 2 or 1 |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/thermal_radiator.py -> Physics/results/thermal_radiator.json |
| Assumptions | A-018; no environmental backload; no fin efficiency term |
| Output | At 500 K: 113.9 m2 (two-sided), 227.8 m2 (one-sided); with 20% margin: 136.7 / 273.3 m2 |
| Limitations | Lumped isothermal-surface model; NOT CFD/FE |
| Confidence | Medium |

### Temperature assumptions vs existing 260 m2

| T (K) | Flux 2-sided (W/m2) | Flux 1-sided (W/m2) | Area 2-sided (m2) | Area 1-sided (m2) | Sufficient 2-sided (with 20% margin) | Sufficient 1-sided (with 20% margin) |
|---|---|---|---|---|---|---|
| 350 | 1301.9 | 650.9 | 474.3 | 948.6 | False (False) | False (False) |
| 400 | 2221.0 | 1110.5 | 278.0 | 556.1 | False (False) | False (False) |
| 450 | 3557.6 | 1778.8 | 173.6 | 347.1 | True (True) | False (False) |
| 500 | 5422.3 | 2711.1 | 113.9 | 227.8 | True (True) | True (False) |
| 550 | 7938.8 | 3969.4 | 77.8 | 155.6 | True (True) | True (True) |
| 600 | 11243.7 | 5621.8 | 54.9 | 109.8 | True (True) | True (True) |
| 650 | 15486.6 | 7743.3 | 39.9 | 79.7 | True (True) | True (True) |

### Existing radiator performance

| Metric | Two-sided | One-sided |
|---|---|---|
| Capacity at 500 K (kW) | 1410 | 705 |
| Margin over 617.5 kW | 2.28x | 1.14x |
| Equilibrium T for 617.5 kW (K) | 406.8 | 483.7 |
| Area required at 500 K with 20% margin (m2) | 136.7 | 273.3 |
| Meets 260 m2? (with 20% margin) | True | False |

## 3. Coolant transport and wing temperature distribution

### Coolant loop transport

| Item | Content |
|---|---|
| Equation | `Q = mdot * cp * dT_coolant` |
| Inputs | Q = 617.5 kW, mdot = 2.2 kg/s, cp = 2400 J/(kg K) (placeholder coolant), T_mean = 500 K |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/thermal_radiator.py |
| Assumptions | A-026; constant cp |
| Output | dT = 117.0 K, T_in = 558.5 K, T_out = 441.5 K |
| Limitations | No two-phase or property variation; inlet temperature warning raised |
| Confidence | Low |

First-order wing distribution (12 panels per wing, series flow): heat per panel 25.73 kW, coolant drop per panel 9.75 K, panel mean temperature 553.6 K (root) to 446.4 K (tip).

![Radiator sizing](../Engineering_Analysis/plots/02_radiator_sizing.png)

![Temperature distribution](../Engineering_Analysis/plots/03_radiator_temperature_distribution.png)

![Thermal flow diagram](../Engineering_Analysis/plots/15_thermal_flow_diagram.png)

## 4. Conclusion

- The existing 260 m2 is sufficient at 500 K if both faces radiate (2.28x margin) and is marginal if one face is effective (1.14x, below the 20% margin policy of 273 m2).
- At 400 K the load requires 278 m2 two-sided, so the existing area would be insufficient at that lower rejection temperature.
- The 620 K coolant inlet assumption is not consistent with a 500 K radiator surface; the loop inlet must be lowered or the rejection temperature raised.
- EP waste heat (64.5 kW) is rejected locally and is not part of the 617.5 kW main loop.
- All results are first-order lumped estimates. CFD and detailed FE thermal analyses were **not performed**.