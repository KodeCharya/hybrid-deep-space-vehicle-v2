# Subsystem Architecture

This document describes the conceptual architecture implemented in the model.
All connections are geometric representations; no circuit, fluid or thermal
analysis is implied.

## 1. Section map (X axis)

```
-29 m            -22 m                         +22 m           +29 m
 | payload bus     |  main truss (44 m)          | reactor/shield   | EP ring
 | -25.2 m         |  solar wings @ -15, -6 m    | @ 23.3 / 26.2 m  | @ 28.6 m
 | dish @ -28.9    |  radiator wings @ +15 m     | PC @ 22.0 m      |
 |                 |  batteries/PMAD @ 0..-4 m   | PCS @ 20.4 m     |
```

The optional NTP module (collection `08_NUCLEAR_THERMAL_PROPULSION`) sits
co-axially beyond the EP ring when enabled (X ≈ 29.5 … 36.6 m), and is shown
offset beside the spacecraft in `optional_ntp_module.png` to make clear it is
a separate architecture. It is hidden in the default model and renders.

## 2. Section A — Reactor and power generation

- Reactor pressure-vessel **representation** `R-01`: casing cylinder, rounded
  end caps, three bolted flange rings, ten longitudinal ribs, service panels
  and an external high-voltage junction box.
- Shielding assembly `SH-01`: dense disc with rim and conical backing,
  mounted on the forward truss ring. The 10° shadow cone from the article is a
  conceptual value, not a radiation transport result.
- Power conversion `PC-01`: four Brayton/Stirling converter representations on
  a ring at X = 22.0 m, each with a thermal pipe stub toward the radiator loop.
- Power conditioning `PCS-01`: four electronics boxes at X = 20.4 m feeding the
  distribution bus.
- No fuel internals, control drums or reactor physics are modeled. The inner
  cylinder is a non-physical "core representation" used only for the schematic
  cutaway render.

## 3. Section B — Thermal radiator system

- Two deployable wings, each 13 m (X) × 10 m (Y), at X center 15.0 m, directly
  aft of the reactor/shielding/power-conversion group.
- Each wing: 6 × 2 = 12 modular panels, under-frame, root hinge bar, tip rail,
  2 support booms, hinges at segment boundaries, a deployment mechanism and
  12 heat pipes across the panels.
- Total nominal panel area = 2 × 13 × 10 = **260 m²** (article ratio: 130 m²
  per 100 kWe at 500 K, reference 200 kWe).
- Thermal transport piping is shown conceptually between the power-conversion
  region and the radiator roots. No coolant, pump or temperature drop is modeled.

## 4. Section C — Central structural truss

- Space-frame truss from X = −22 m to +22 m (44 m), square 2.2 m section.
- Four 0.12 m longerons, frames every ≈ 2.44 m (18 bays), alternating
  diagonal bracing on all four faces, and node spheres at each frame corner.
- Interface rings at both ends (payload ring and forward reactor/shield ring).
- Routed cable conduits and thermal pipes along the truss; payload mount rails.
- Load paths: payload → aft ring → longerons → forward ring → reactor/shield/
  power-conversion frame. Radiator and solar wings attach to truss side rails
  through bracket and hinge frames.

## 5. Section D — Solar array system

- Four wings: two per side on the central truss at X = −15 m and −6 m, each
  8 m × 3 m with 4 × 3 cell segments on a frame plate.
- Each wing has a central boom, root hinge, spherical rotation joint, harness
  and a truss mounting bracket.
- Total array area = 4 × 8 × 3 = 96 m²; nominal output assumed 30 kWe for
  presentation only (not a calculated value).
- Stowed state = wings folded via the local span scale; deployed state = full
  span. See `stowed_configuration.png` and `deployed_configuration.png`.

## 6. Section E — Payload and avionics

- Payload bus `PB-01`: 6.4 m × Ø 3.0 m white shell with rounded caps, three
  gold MLI bands, two silver bands, four service panels, top/bottom instrument
  platforms and thermal-control equipment.
- `AN-01` high-gain dish (Ø 4.0 m) at the −X end with feed horn and three feed
  struts; four low-gain whip antennas around the payload/truss joint.
- Star trackers (2), optical cameras (2) and LIDAR (1) on the payload bus.
- `AV-01` avionics: four external compartments around the payload/truss joint
  plus a data-bus box. Payload is separated from the reactor by the full truss.

## 7. Section F — Nuclear electric propulsion

- Thrust frame ring (8 segments) at X = 28.6 m, supported from the reactor end.
- 6 ion thrusters on the main ring (gimbal, body, ceramic isolator, two grid
  rings, feed inlet) and 4 Hall thrusters on an outer ring (gimbal, body,
  ceramic channel, inner pole) → modular 6 + 4 arrangement.
- 4 power-processing unit (PPU) housings and 4 spherical propellant tanks with
  bands, support frame and feed lines.
- Thin lines behind the thrusters are **exhaust direction indicators**, not
  flames. No plasma effects are rendered in the static views.

## 8. Section G — Optional nuclear thermal propulsion

- Separate collection and optional module: H2 tank, mounting ring and struts,
  feed lines, external engine housing with flanges, turbopump representation
  and expanding nozzle.
- External geometry only. No internal reactor geometry, no qualification claim.
- Kept separate from the electric thruster system (separate collection, own
  support structure, shown detached in its detail render).

## 9. Section H — Energy storage and power distribution

- `ES-01`: four battery modules on a rail below the truss, connector blocks,
  mounting brackets.
- `PM-01`: three PMAD boxes above the truss, DC terminals, junction boxes,
  high-voltage bus conduits, harness runs to the solar region and toward the
  propulsion section.

Conceptual electrical relationship (not a wiring diagram):

```
R-01 reactor ──thermal──▶ PC-01 power conversion ──▶ PCS-01 conditioning ──┐
SA-01 solar arrays ────────────────────────────────────────────────────────┼──▶ PM-01
ES-01 batteries ──(charge/discharge)──────────────────────────────────────┘     │
                                                                                 ├──▶ EP-01 PPUs
                                                                                 ├──▶ EP-01 thrusters
                                                                                 └──▶ avionics/payload
```

Conceptual thermal relationship:

```
R-01 / PC-01 heat sources ──▶ thermal transport lines ──▶ RD-01 radiator wings ──▶ space
```

Distribution voltage: 600–1000 VDC (assumption). No losses, efficiencies or
battery chemistry details are modeled.

## 10. Collections

| Collection | Contents |
|---|---|
| 01_MAIN_STRUCTURE | truss, frames, diagonals, nodes, conduits, rails |
| 02_REACTOR_ASSEMBLY | R-01, SH-01, PC-01, struts |
| 03_RADIATOR_SYSTEM | 2 wings + mounts + fluid loop stubs |
| 04_SOLAR_ARRAYS | 4 wings + brackets |
| 05_PAYLOAD_MODULE | PB-01 bus, platforms, MLI, service panels |
| 06_AVIONICS | AV-01 modules and data bus |
| 07_ELECTRIC_PROPULSION | EP-01 frame, thrusters, PPUs, feed lines |
| 08_NUCLEAR_THERMAL_PROPULSION | NTP-01 (hidden by default) |
| 09_POWER_SYSTEM | batteries, PMAD, junction boxes, bus, tanks, PCS-01, PT-01 |
| 10_THERMAL_SYSTEM | radiator heat pipes, thermal lines, interface plates |
| 11_STRUCTURAL_CONNECTIONS | shield struts, radiator/solar brackets, frame struts |
| 12_ANTENNAS_AND_SENSORS | dish, low-gain whips, trackers, cameras, LIDAR |
| 13_LABELS_AND_ANNOTATIONS | 15 labels, leaders, legend, title block, dimensions |
| 14_LIGHTING_AND_CAMERAS | sun, 4 area lights, 15 cameras |
| 15_ANIMATION | section empties and deployable wing empties |
