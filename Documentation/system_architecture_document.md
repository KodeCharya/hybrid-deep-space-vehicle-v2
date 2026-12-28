# SYSTEM ARCHITECTURE DOCUMENT (SAD)

**Document:** HDSV-V2-SAD-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Architecture overview

The vehicle is a single-axis (X) stack: payload bus and high-gain dish at -X, a 44 m space-frame truss, twin radiator wings and four solar wings on the truss, power conversion and reactor at +X, and a 10-thruster electric propulsion ring at the forward end. The optional NTP module is a separate configuration and is hidden by default.

```
-X  [Payload PB-01 + Dish AN-01] == [Avionics AV-01] == [Truss TR-01, 44 m, solar SA-01, power PM-01/ES-01] == [Radiators RD-01] == [Tanks PT-01] == [PCS-01 / PC-01] == [Shield SH-01] == [Reactor R-01] == [EP-01 thrusters] +X
                                                                 optional separate: [NTP-01 module]
```

## 2. Subsystems and component IDs

| Subsystem | Components | Main function |
|---|---|---|
| Nuclear power | R-01, SH-01, PC-01 | 800 kWth -> 200 kWe gross; shielding; Brayton conversion |
| Thermal | RD-01, TH-01, MLI-01 | 617.5 kW main-loop rejection over 260 m2; pumps, accumulators, loops |
| Electrical power | PCS-01, PM-01, ES-01, SA-01, HAR-01 | Conditioning, 800 Vdc bus, 100 kWh storage, 96 m2 solar, harness |
| Structure | TR-01 | 44 m truss, 18 bays, 650 kg |
| Electric propulsion | EP-01, PT-01 | 6 ion + 4 Hall thrusters, 170 kWe, 4 Xe tanks (8 t) |
| Payload | PB-01, SENS-01/02/04 | Payload bus, star trackers, cameras, LIDAR |
| Avionics / comms | AV-01, AN-01 | 4 avionics modules, high-gain dish + 4 low-gain antennas |
| Optional NTP | NTP-01 | Separate 10 kN, Isp 900 s module (not in primary mass) |

## 3. Key budgets (from `Configuration/master_parameters.json`)

| Budget | Value | Status |
|---|---|---|
| Wet mass | 24.30 t (dry 13.59 t + margin 2.72 t + Xe 8.00 t) | Within 20-50 t range |
| Reactor gross / thermal | 200 kWe / 800 kWth at 25%% | Assumption A-004 |
| Auxiliaries | 19.3 kWe | 9.7% of gross |
| EP allocation / spare | 170.0 / 10.7 kWe | Balance closes |
| Main radiator loop | 617.5 kW | Balance closes |
| EP local heat | 64.5 kW | Separate rejection path |
| Total heat rejected | 682.0 kW | 600 kW reactor/conversion + 82 kW other |
| Centre of mass (wet) | (13.16, 0.00, -0.03) m | Point-mass model |

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.