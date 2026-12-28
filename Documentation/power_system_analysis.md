# POWER SYSTEM ANALYSIS

**Document:** HDSV-V2-PSA-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Reactor and conversion energy balance

### Reactor energy balance (reference)

| Item | Content |
|---|---|
| Equation | `P_thermal = P_electric / eta ; P_waste = P_thermal - P_electric ; P_net = P_electric - P_aux` |
| Inputs | P_th = 800 kWth, eta = 0.25, P_aux = 19.3 kWe |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/reactor_power.py -> Physics/results/reactor_power.json |
| Assumptions | A-004, A-005; constant auxiliaries |
| Output | P_e = 200.0 kWe, waste = 600.0 kWth, net available = 180.7 kWe, EP allocated = 170.0 kWe, spare = 10.7 kWe |
| Limitations | 0-D balance; no neutronics or Brayton off-design |
| Confidence | Low (inputs) / Medium (algebra) |

### Efficiency sensitivity (800 kWth)

| eta | Gross electric (kWe) | Waste heat (kWth) | Net available (kWe) | EP used (kWe) | Spare (kWe) |
|---|---|---|---|---|---|
| 0.20 | 160.0 | 640 | 140.7 | 140.7 | 0.0 |
| 0.25 | 200.0 | 600 | 180.7 | 170.0 | 10.7 |
| 0.30 | 240.0 | 560 | 220.7 | 170.0 | 50.7 |
| 0.35 | 280.0 | 520 | 260.7 | 170.0 | 90.7 |
| 0.40 | 320.0 | 480 | 300.7 | 170.0 | 130.7 |

![Reactor power balance](../Engineering_Analysis/plots/01_reactor_power_balance.png)

## 2. Power budget (reference, 200 kWe gross)

| Item | kWe |
|---|---|
| Primary coolant pumps (PC-01 loop) (AUX-PUMP-PRIMARY) | 6.0 |
| Thermal control loop pumps (TH-01) (AUX-PUMP-THERMAL) | 2.0 |
| Avionics (AV-01) | 1.5 |
| Communications (average; 2.5 kWe downlink peak) (AN-01) | 0.8 |
| Payload instruments (PB-01) | 3.0 |
| Battery charging allowance (ES-01-CHG) | 2.0 |
| PMAD conversion losses (2% of 200 kWe) (PM-01-LOSS) | 4.0 |
| **Auxiliaries total** | **19.3** |
| EP ion cluster (6 x 20 kWe) | 120.0 |
| EP Hall cluster (4 x 12.5 kWe) | 50.0 |
| **EP allocation** | **170.0** |
| **Spare margin** | **10.7** |

Balance check: 200.0 - 19.3 - 170.0 - 10.7 = 0.000 kWe (closes).

## 3. Solar array and battery

### Solar array power

| Item | Content |
|---|---|
| Equation | `P = S0 / r^2 * A * eta_cell * packing * degradation * losses * cos(theta)` |
| Inputs | A = 96 m2, eta = 0.30, packing = 0.90, losses = 0.95, degradation 2.5%/yr, S0 = 1361 W/m2 |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/solar_battery.py |
| Assumptions | A-021; no shadowing |
| Output | 1 AU: 33.5 kWe BOL, 29.3 kWe EOL(5 yr); Jupiter 5.204 AU: 1.24 kWe; Saturn 9.58 AU: 0.365 kWe |
| Limitations | Algebraic; no cell thermal or radiation dose model |
| Confidence | Medium (model) / Low (inputs) |

| Location | r (AU) | Irradiance (W/m2) | BOL (kWe) | EOL 5 yr (kWe) | Fraction of 1 AU |
|---|---|---|---|---|---|
| Earth 1.0 AU | 1.000 | 1361.00 | 33.513 | 29.324 | 100.0% |
| Mars 1.524 AU | 1.524 | 585.99 | 14.429 | 12.626 | 43.1% |
| Ceres 2.77 AU | 2.770 | 177.38 | 4.368 | 3.822 | 13.0% |
| Jupiter 5.204 AU | 5.204 | 50.26 | 1.237 | 1.083 | 3.7% |
| Saturn 9.58 AU | 9.580 | 14.83 | 0.365 | 0.320 | 1.1% |
| Uranus 19.2 AU | 19.200 | 3.69 | 0.091 | 0.080 | 0.3% |
| Neptune 30.1 AU | 30.100 | 1.50 | 0.037 | 0.032 | 0.1% |

| Battery metric | Value |
|---|---|
| Nominal capacity | 100 kWh |
| Usable (DOD 80%) | 80 kWh |
| Delivered (RTE 0.90) | 72 kWh |
| Mass at 120 Wh/kg | 833.3 kg |
| Critical-load endurance (2.3 kWe) | 31.3 h |
| Emergency reserve 20 kWh | 7.8 h |
| Max charge power / time | 20 kW / 4.0 h |

![Solar and battery](../Engineering_Analysis/plots/06_solar_battery.png)

![Power flow diagram](../Engineering_Analysis/plots/14_power_flow_diagram.png)

## 4. Findings and limitations

- Power balance closes with 10.7 kWe spare.
- Solar 30 kWe applies at 1 AU only. At Jupiter it is ~1.24 kWe. Do not include solar in outer-planet margin.
- Reactor thermal power, efficiency and auxiliary loads are assumptions (A-004). Neutronics and Brayton off-design were not performed.