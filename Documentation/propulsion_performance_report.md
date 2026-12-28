# PROPULSION PERFORMANCE REPORT

**Document:** HDSV-V2-PPR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Electric propulsion cluster

### EP thrust and mass flow

| Item | Content |
|---|---|
| Equation | `F = 2 * eta * P / v_e ; v_e = Isp * g0 ; mdot = F / v_e` |
| Inputs | Ion: 6 x 20 kWe, eta 0.65, Isp 3000 s. Hall: 4 x 12.5 kWe, eta 0.55, Isp 1800 s |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/electric_propulsion.py |
| Assumptions | A-014, A-015, A-024; constant full power |
| Output | Ion 0.884 N each (5.30 N total), Hall 0.779 N each (3.12 N total); total F = 8.418 N; mdot = 3.567e-04 kg/s (30.82 kg/day) |
| Limitations | Generic thruster model; no PPU loss, plume divergence or lifetime |
| Confidence | Low (inputs) / High (algebra) |

### EP delta-v and burn duration

| Item | Content |
|---|---|
| Equation | `dv = v_e_eff * ln(m0 / mf) ; t_burn = m_prop / mdot` |
| Inputs | m0 = 24303.8 kg, m_prop = 8000 kg, v_e_eff = 23597 m/s (Isp_eff 2406 s) |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/electric_propulsion.py |
| Assumptions | Rocket equation; constant thrust |
| Output | Burn 259.5 days, total impulse 1.888e+08 N s, dv = 9420.9 m/s |
| Limitations | Not an impulsive burn or trajectory (see mission analysis) |
| Confidence | Low (inputs) / High (algebra) |

### Single-technology comparison at the same power

| P (kWe) | Ion thrust (N) | Ion mdot (kg/s) | Hall thrust (N) | Hall mdot (kg/s) | Ion dv 8 t (m/s) | Hall dv 8 t (m/s) |
|---|---|---|---|---|---|---|
| 100 | 4.419 | 1.502e-04 | 6.232 | 3.530e-04 | 11745 | 7047 |
| 130 | 5.744 | 1.953e-04 | 8.101 | 4.589e-04 | 11745 | 7047 |
| 150 | 6.628 | 2.253e-04 | 9.347 | 5.295e-04 | 11745 | 7047 |
| 170 | 7.512 | 2.553e-04 | 10.594 | 6.001e-04 | 11745 | 7047 |
| 180 | 7.954 | 2.704e-04 | 11.217 | 6.354e-04 | 11745 | 7047 |

### Specific-impulse sensitivity (170 kWe, eta = 0.60)

| Isp (s) | ve (m/s) | Thrust (N) | mdot (kg/day) | Burn (days) | dv (m/s) | Impulse (N s) |
|---|---|---|---|---|---|---|
| 1000 | 9807 | 20.802 | 183.27 | 43.7 | 3915 | 7.845e+07 |
| 1500 | 14710 | 13.868 | 81.46 | 98.2 | 5873 | 1.177e+08 |
| 1800 | 17652 | 11.557 | 56.57 | 141.4 | 7047 | 1.412e+08 |
| 2400 | 23536 | 8.668 | 31.82 | 251.4 | 9396 | 1.883e+08 |
| 3000 | 29420 | 6.934 | 20.36 | 392.9 | 11745 | 2.354e+08 |
| 3500 | 34323 | 5.943 | 14.96 | 534.7 | 13703 | 2.746e+08 |
| 4000 | 39227 | 5.201 | 11.45 | 698.4 | 15661 | 3.138e+08 |
| 5000 | 49033 | 4.160 | 7.33 | 1091.3 | 19576 | 3.923e+08 |

![EP performance](../Engineering_Analysis/plots/04_ep_performance.png)

## 2. Optional nuclear thermal propulsion (separate configuration)

### NTP idealised performance

| Item | Content |
|---|---|
| Equation | `F = mdot * v_e ; Isp = F / (mdot * g0) ; dv = v_e * ln(m0 / mf)` |
| Inputs | F = 10 kN, Isp = 900 s, LH2 7.24 m3 x 70.8 kg/m3 = 512.6 kg, module 2500 kg, separate stack 19316.4 kg |
| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |
| Source | Physics/ntp_propulsion.py |
| Assumptions | A-016; separate module excluded from primary mass |
| Output | mdot 1.133 kg/s, burn 452.4 s, impulse 4.524e+06 N s, dv 237.4 m/s, jet power 44.1 MW |
| Limitations | Not combined with EP; no reactor internals, fuel geometry or startup procedures |
| Confidence | Low |

| Thrust (kN) | Isp (s) | mdot (kg/s) | Burn (s) | dv (m/s) | Jet power (MW) |
|---|---|---|---|---|---|
| 10 | 900 | 1.133 | 452.4 | 237.4 | 44.1 |
| 10 | 800 | 1.275 | 402.1 | 211.0 | 39.2 |
| 10 | 1000 | 1.020 | 502.7 | 263.8 | 49.0 |
| 25 | 900 | 2.833 | 181.0 | 237.4 | 110.3 |
| 50 | 900 | 5.665 | 90.5 | 237.4 | 220.7 |
| 100 | 900 | 11.330 | 45.2 | 237.4 | 441.3 |

The 7.24 m3 tank holds only ~513 kg of LH2, so the optional module gives only ~237 m/s by itself. It is an architecture demonstrator, not a sized NTP stage.

![NTP performance](../Engineering_Analysis/plots/05_ntp_performance.png)

## 3. Limitations

- Thruster efficiency and Isp are generic assumptions; no qualified thruster data sheet is represented.
- NTP performance is idealised and separate; it must not be added to the EP thrust model.