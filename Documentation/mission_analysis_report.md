# MISSION ANALYSIS REPORT

**Document:** HDSV-V2-MAR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Model

Planar heliocentric two-body motion with constant tangential prograde electric thrust, integrated with scipy `solve_ivp` DOP853 (rtol 1e-9). Initial orbit: circular at 1 AU. No planetary gravity assists. Ephemeris/SPICE and Tudat are not installed; this is the documented lower-fidelity alternative.

### Low-thrust spiral integration

| Item | Content |
|---|---|
| Equation | `dr/dt = vr ; dvr/dt = vt^2/r - mu/r^2 ; dvt/dt = -vr*vt/r + F/m ; dm/dt = -mdot` |
| Inputs | F = 8.418 N, mdot = 3.567e-04 kg/s, m0 = 24303.8 kg, Xe = 8000 kg, duration 5 years |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Simulation/mission_simulation.py |
| Assumptions | A-019, A-024; tangential thrust; constant reactor power |
| Output | Burn 259.6 days, dv 9420.9 m/s, r(0.5 yr) 1.38 AU, r(1 yr) 2.34 AU, r(5 yr) 2.50 AU; crosses Mars at 214.5 days and 2.77 AU at 455.5 days; Jupiter not reached |
| Limitations | No ephemerides, no capture, no steering optimisation |
| Confidence | Medium (numerical) / Low (assumptions) |

## 2. Time markers

| Time | r (AU) | Orbital velocity (km/s) | Mass (kg) | Propellant used (kg) | Cumulative dv (m/s) |
|---|---|---|---|---|---|
| 0.5_yr | 1.376 | 27.77 | 18674.1 | 5629.7 | 6217.8 |
| 1.0_yr | 2.337 | 20.05 | 16303.8 | 8000.0 | 9420.9 |
| 2.0_yr | 3.536 | 12.02 | 16303.8 | 8000.0 | 9420.9 |
| 3.0_yr | 3.312 | 13.35 | 16303.8 | 8000.0 | 9420.9 |
| 5.0_yr | 2.502 | 18.76 | 16303.8 | 8000.0 | 9420.9 |

## 3. Reach assessment

| Metric | Value |
|---|---|
| Delta-v available (8 t Xe, ve_eff 23597 m/s) | 9420.9 m/s |
| Edelbaum circular spiral 1 AU -> Jupiter | 16728 m/s |
| Edelbaum circular spiral 1 AU -> Saturn | 20162 m/s |
| Xenon needed for Jupiter spiral at current ve_eff | 12342 kg |
| Equivalent circular radius from available dv | 2.14 AU |
| Distance at 5 years (simulated) | 2.50 AU |

The baseline vehicle (24.30 t wet, 8 t Xe, 170 kWe EP, Isp_eff 2406 s) can reach Mars and the main asteroid belt region in the idealised spiral, but **cannot reach Jupiter**. Reaching Jupiter in this model needs about 12.3 t of Xenon (tank volume or storage density growth) or a higher effective exhaust velocity, or a different architecture such as gravity assists. Mission feasibility is **not** claimed.

![Mission distance and velocity](../Engineering_Analysis/plots/10_mission_distance_velocity.png)
![Mission thrust and mass](../Engineering_Analysis/plots/11_mission_thrust_mass.png)
![Mission delta-v and power](../Engineering_Analysis/plots/12_mission_delta_v_power.png)
![Power vs distance](../Engineering_Analysis/plots/13_power_vs_distance.png)

## 4. Data

Time series: `Simulation/results/mission_timeseries.csv` (2000 rows, 14 columns). Results JSON: `Physics/results/mission_simulation.json`.