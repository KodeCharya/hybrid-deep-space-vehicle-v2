# RISK REGISTER

**Document:** HDSV-V2-RR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

| ID | Risk | Likelihood | Impact | Mitigation / action | Status |
|---|---|---|---|---|---|
| R-01 | Mass growth from low-confidence component masses | High | High | 20% dry margin; update database with vendor data; re-run budgets.py | Open |
| R-02 | Mission cannot reach Jupiter with 8 t Xe | High | High | Need ~12.3 t Xe for Edelbaum spiral, higher Isp, or gravity assist; re-open propellant architecture | Open - WARNING |
| R-03 | Radiator one-sided radiation margin only 1.14x | Medium | High | Confirm two-sided view factor; add 13 m2 area or reduce heat load; thermal vacuum test data required | Open - WARNING |
| R-04 | Lateral truss stiffness below 0.2 g load case | Medium | High | Limit manoeuvre lateral load <= 0.1 g; add bending stiffness or launch restraints; detailed beam FE | Open - WARNING |
| R-05 | Reactor thermal power and efficiency unvalidated | High | High | Specialist Brayton/reactor study; replace A-004/A-005 | Open |
| R-06 | Neutronics / shielding not analysed | High | High | Radiation transport analysis and qualified data; shield mass may grow beyond 1800 kg | Not performed |
| R-07 | Xenon storage density 1130 kg/m3 assumption | Medium | Medium | Tank pressure/temperature design; COPV qualification | Open |
| R-08 | Coolant inlet 620 K vs 500 K radiator surface inconsistency | Medium | Medium | Lower loop inlet temperature or raise rejection temperature; recalculate radiator area | Open - WARNING |
| R-09 | Thruster efficiency/Isp not tied to a qualified product | Medium | Medium | Select actual thruster data sheet; update A-014 | Open |
| R-10 | No detailed FEA / CFD / modal / fatigue analysis | High | Medium | Install CalculiX/Abaqus and CFD; run detailed models | Accepted limitation |
| R-11 | Optional NTP mass not in primary budget | Medium | Medium | Keep configurations separate; re-budget if NTP is selected | Open - WARNING |
| R-12 | Solar contribution invalid beyond inner solar system | Medium | Medium | Use reactor-only power budget for outer planets; design mission around ~1-2 AU or nuclear only | Mitigated by analysis |
| R-13 | No physical hardware or test data | High | High | Conceptual desk study only; no flight claim | Accepted limitation |

Risk scoring is qualitative (High / Medium / Low) and is not a probabilistic risk analysis.
