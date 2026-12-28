# ENGINEERING ASSUMPTIONS REGISTER

**Document:** HDSV-V2-EAR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

Source of truth: `Configuration/engineering_assumptions.json` (26 assumptions).

| ID | Category | Source | Confidence | Value | Unit | Assumption | Validation method |
|---|---|---|---|---|---|---|---|
| A-001 | requirement | Article (KodeCharya) | High | 20000-50000 | kg | Gross mass reference range 20-50 t; nominal wet mass target 24.3 t. | Mass budget reconciliation (Physics/budgets.py) |
| A-002 | requirement | Article | High | 200.0 | kWe | Reactor electrical output range 50-300 kWe; reference point 200 kWe gross. | Power budget closure |
| A-003 | requirement | Article | Medium | 130.0 | m2/100kWe | Radiator reference ratio about 130 m2 per 100 kWe at 500 K. | Stefan-Boltzmann recalculation (Physics/thermal_radiator.py) |
| A-004 | assumption | Conceptual energy balance | Low | 0.25 | - | Nominal reactor thermal power 800 kWth and gross conversion efficiency 20-35% (reference 25%). | Efficiency sensitivity study; requires Brayton cycle specialist model |
| A-005 | assumption | Conceptual estimate | Low | 2200.0 | kg | Reactor module dry mass 2200 kg (vessel, reflector housing, support structure). | Would need reactor vendor mass data |
| A-006 | assumption | Conceptual estimate | Low | 1800.0 | kg | Radiation shield mass 1800 kg (conceptual dense shield disc, 5.2 m diameter). | Would need neutron/gamma transport and shield material data |
| A-007 | assumption | Conceptual estimate | Low | 350.0 | kg | Power conversion mass 350 kg per unit (4 units incl. turbo-alternator). | Brayton component vendor data |
| A-008 | literature | Typical space radiator range 5-15 kg/m2 | Medium | 9.0 | kg/m2 | Radiator areal mass 9 kg/m2 including heat pipes, headers and coating. | Hardware survey |
| A-009 | calculated | Physics/structural_fe.py geometry | Medium | 650.0 | kg | Truss mass 650 kg (560 kg computed from FE element geometry + 90 kg fittings). | FE element geometry, independent mass check |
| A-010 | literature | Typical rigid deployable array range 3-6 kg/m2 | Medium | 4.2 | kg/m2 | Solar array areal mass 4.2 kg/m2 (96 m2 total, 4 wings). | Array vendor data |
| A-011 | assumption | Conceptual estimate | Low | 1200.0 | kg | Payload bus and instruments mass 1200 kg. | Payload definition not fixed |
| A-012 | literature | Li-ion space cell range 100-175 Wh/kg | Medium | 120.0 | Wh/kg | Battery specific energy 120 Wh/kg at pack level (100 kWh -> 833 kg). | Cell vendor data |
| A-013 | assumption | Supercritical Xe storage estimate | Low | 1130.0 | kg/m3 | Xenon storage density 1130 kg/m3 (2000 kg per 1.77 m3 tank). | Tank pressure/temperature design needed |
| A-014 | assumption | Within published thruster ranges | Low | 0.65 / 0.55 | - | Ion thruster efficiency 0.65 at Isp 3000 s; Hall thruster efficiency 0.55 at Isp 1800 s. | Generic model, not a qualified thruster |
| A-015 | assumption | Conceptual allocation | Low | 170.0 | kWe | EP power allocation: 6 ion x 20 kWe + 4 Hall x 12.5 kWe = 170 kWe. | Power budget |
| A-016 | assumption | Conceptual NTR-class estimate | Low | 10 kN / 900 s | - | Optional NTP module: separate engine, 10 kN thrust, Isp 900 s, 7.24 m3 LH2 tank (512 kg). | Separate propulsion architecture, not combined with EP |
| A-017 | assumption | Conceptual handling limit case | Low | 1.0 g / 0.2 g | g | Structural load case: 1.0 g axial at reactor-end mass plus 0.2 g lateral. | Linear-elastic bar FE (Physics/structural_fe.py) |
| A-018 | literature | Typical coated radiator surface | Medium | 0.90 / 0.85 | - | Radiator surface emissivity 0.90, view factor 0.85, two-sided radiation, T_space 3 K. | Thermal model sensitivity |
| A-019 | assumption | Conceptual mission case | Low | 1 AU circular | - | Mission case: start in circular 1 AU heliocentric orbit, tangential low thrust, no gravity assists. | Planar spiral ODE integration (Simulation/mission_simulation.py) |
| A-020 | assumption | Conceptual EPS design | Low | 80% / 0.90 | - | Battery depth of discharge 80%, round-trip efficiency 0.90, emergency reserve 20 kWh. | Energy storage calculation |
| A-021 | assumption | Typical III-V multi-junction range | Medium | 0.30 | - | Solar cell efficiency 30%, packing factor 0.90, degradation 2.5%/yr, wiring losses 5%, BOL. | Solar power model at several distances |
| A-022 | assumption | Conceptual estimate | Low | see components | K | Component operating temperature windows are conceptual (e.g. PC 600-900 K, radiator 400-600 K). | Thermal control specialist review required |
| A-023 | assumption | Conceptual margin policy | Medium | 0.2 | - | Dry mass margin 20% on dry mass (conceptual system margin). | Mass budget report |
| A-024 | assumption | Conceptual propellant allocation | Low | 8000.0 | kg | Electric propellant load 8000 kg Xenon (4 tanks x 2000 kg). | Mission simulation propellant budget |
| A-025 | assumption | Conceptual PMAD architecture | Low | 800.0 | VDC | Primary DC bus voltage 600-1000 VDC (design window, 800 VDC reference). | PMAD design review, not built |
| A-026 | assumption | First-order heat transport estimate | Low | 2.2 | kg/s | Radiator loop coolant flow 2.2 kg/s (water-glycol or liquid metal alternative) at 620 K inlet. | Heat transport check in thermal model |

## Confidence policy

- **High:** requirement or value taken directly from the reference article / given configuration.
- **Medium:** typical literature range or a computed value from working code with clear inputs.
- **Low:** conceptual estimate with no vendor or test data. Must be replaced before any real design decision.
