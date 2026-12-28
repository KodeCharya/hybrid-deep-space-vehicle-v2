# INTERFACE CONTROL DOCUMENT (ICD)

**Document:** HDSV-V2-ICD-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

Source: `Configuration/subsystem_interfaces.json`. All interfaces are conceptual.

## 1. Electrical interfaces

| ID | From | To | Type | Power (kWe) | Voltage (Vdc) | Cables | Connector | Status |
|---|---|---|---|---|---|---|---|---|
| EI-01 | PC-01 | PCS-01 | AC power | 200.0 | - | 4 | 4 x HV feedthrough | conceptual |
| EI-02 | PCS-01 | PM-01 | HV DC bus | 200.0 | 800.0 | 2 | Bus bars + connectors | conceptual |
| EI-03 | PM-01 | EP-01 | HV DC thruster feed | 170.0 | 800.0 | 4 | PPU input connectors | conceptual |
| EI-04 | SA-01 | PM-01 | Solar array DC input | 30.0 | 150.0 | 2 | SADA slip ring + harness | conceptual |
| EI-05 | PM-01 | ES-01 | Battery bus (bidirectional) | 20.0 | 800.0 | 2 | Battery contactor box | conceptual |
| EI-06 | PM-01 | AV-01 | Housekeeping DC | 1.5 | 28.0 | 2 | Redundant connectors | conceptual |
| EI-07 | PM-01 | AN-01 | Communications DC | 2.5 | 28.0 | 2 | RF amplifier feed | conceptual |
| EI-08 | PM-01 | TH-01 | Pump auxiliary DC | 8.0 | 270.0 | 2 | Pump motor controllers | conceptual |
| EI-09 | PM-01 | PB-01 | Payload DC | 3.0 | 28.0 | 2 | Payload junction box | conceptual |
| EI-10 | AV-01 | EP-01 | Throttle / command data | 0.0 | - | 1 | Data bus | conceptual |

## 2. Mechanical interfaces

| ID | A | B | Type | Location (m) | Fasteners | Status |
|---|---|---|---|---|---|---|
| MI-01 | R-01 | TR-01 | Bolted ring interface | [22.0, 0.0, 0.0] | Ring flange + struts | conceptual |
| MI-02 | SH-01 | TR-01 | Strut interface | [23.0, 0.0, 0.0] | 8 struts | conceptual |
| MI-03 | PC-01 | R-01 | Support frame + loop | [22.0, 0.0, 0.0] | 4 converter mounts | conceptual |
| MI-04 | RD-01 | TR-01 | Bracket + hinge | [15.0, 1.15, 0.0] | 5 brackets per side | conceptual |
| MI-05 | SA-01 | TR-01 | Rotary drive (SADA) + bracket | [-10.5, 1.15, 0.0] | 4 wing mounts | conceptual |
| MI-06 | PB-01 | TR-01 | Ring interface | [-22.0, 0.0, 0.0] | 16 bolts | conceptual |
| MI-07 | EP-01 | TR-01 | Thrust frame struts | [28.6, 0.0, 0.0] | 6 struts | conceptual |
| MI-08 | PT-01 | TR-01 | Tank saddle frames | [19.9, 0.0, 0.0] | 2 frames per tank | conceptual |
| MI-09 | PM-01 | TR-01 | Equipment mounting plate | [-2.8, 0.0, 1.45] | Bolted plate | conceptual |
| MI-10 | ES-01 | TR-01 | Lower mounting rail | [0.3, 0.0, -1.45] | Bolted clamps | conceptual |
| MI-11 | AN-01 | PB-01 | Gimbal mount | [-28.9, 0.0, 0.0] | Gimbal bearing ring | conceptual |
| MI-12 | NTP-01 | TR-01 | Separate optional interface | [30.1, 0.0, 0.0] | Not combined with EP configuration | conceptual |

## 3. Fluid interfaces

| ID | Loop | Fluid | From | To | Temperatures / flow | Status |
|---|---|---|---|---|---|---|
| FI-01 | Primary reactor loop | Conceptual liquid metal / gas coolant | R-01 | PC-01 | 1200 / 900 K; Not modelled; energy balance only | conceptual |
| FI-02 | Secondary heat rejection loop | Conceptual coolant (placeholder cp = 2400 J/kg/K) | PC-01 | RD-01 | 620 / 500 K; 2.2 kg/s | conceptual |
| FI-03 | Xenon feed | Xenon | PT-01 | EP-01 | Low pressure feed; not sized | conceptual |
| FI-04 | NTP hydrogen feed (optional) | Liquid hydrogen | NTP-01 tank | NTP-01 engine | 512.0 kg | conceptual |

## 4. Interface rules

- Bus voltage window 600-1000 Vdc (800 Vdc reference, A-025).
- Secondary loop reference: 620 K supply / 500 K return (FI-02), 2.2 kg/s. Coolant inlet temperature warning applies (see thermal report).
- Optional NTP module uses a separate interface (MI-12); it is not combined with EP-01.
