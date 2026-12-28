# HYBRID NUCLEAR-SOLAR DEEP SPACE EXPLORATION VEHICLE

Conceptual engineering model of a hybrid nuclear-solar deep-space exploration
vehicle, built from the reference architecture described in:

> KodeCharya — *Systems Engineering Review: Subsystem Trade-offs for a Hybrid
> Power Deep Space Vehicle*
> https://medium.com/@kodecharya/systems-engineering-review-subsystem-trade-offs-for-a-hybrid-power-deep-space-vehicle-6ca55e4535ae

**Design class:** conceptual spacecraft · **Model status:** conceptual design ·
**Units:** metric · **Primary model:** Blender · **Parametric CAD:** OpenSCAD

> This is a conceptual visualization and CAD study. It is not a validated
> reactor design, pressure-vessel design, thermal solution, structural analysis
> or flight-qualified hardware. See `Documentation/engineering_assumptions.md`.

## Reference configuration

| Parameter | Value | Class |
|---|---|---|
| Spacecraft type | Hybrid nuclear-solar deep-space vehicle | Article |
| Mission | Robotic outer-planet exploration | Article |
| Gross mass | 20–50 t (nominal visualization mass 30 t) | Article range / assumption |
| Reference structural length | ~58 m | Visualization assumption |
| Main power | Nuclear fission reactor | Article |
| Reactor electrical output | 50–300 kWe (nominal 200 kWe) | Article range / assumption |
| Secondary power | Deployable solar arrays (nominal 30 kWe) | Article concept / assumption |
| Main propulsion | Nuclear Electric Propulsion (ion + Hall thrusters) | Article |
| Optional propulsion | Nuclear Thermal Propulsion (separate module) | Article optional |
| Thermal management | High-temperature radiator panels, 500 K reference | Article |
| Radiator area | ~130 m² per 100 kWe → **260 m²** at 200 kWe | Article ratio / check value |
| Main structure | Longitudinal space-frame truss | Article |
| Distribution voltage | 600–1000 VDC conceptual bus | Assumption |
| Assembly | In-space assembly | Article |
| Mission duration | Multi-year (5 years nominal) | Article / assumption |

## Repository structure

```
Hybrid_Deep_Space_Vehicle/
├── README.md
├── Blender/
│   ├── hybrid_spacecraft.blend      # generated master model (15 collections)
│   ├── build_spacecraft.py          # procedural builder from the JSON config
│   ├── materials.py                 # material library
│   ├── animation.py                 # 60 s presentation animation
│   ├── render_settings.py           # EEVEE render, world and lights
│   ├── render_views.py              # all required renders
│   ├── export.py                    # STL / OBJ / glTF export
│   └── verify_model.py              # geometry consistency checks
├── OpenSCAD/
│   ├── main_spacecraft.scad         # entry point (config + part switch)
│   ├── assembly.scad                # full / stowed / exploded assembly
│   ├── global_parameters.scad       # AUTO-GENERATED in mm from JSON
│   ├── structural_truss.scad
│   ├── reactor_housing.scad
│   ├── radiator_panels.scad
│   ├── solar_array.scad
│   ├── payload_bus.scad
│   ├── propulsion.scad
│   ├── ion_thruster.scad
│   ├── hall_thruster.scad
│   ├── propellant_tanks.scad
│   ├── antenna_system.scad
│   ├── power_modules.scad
│   ├── deployment_hinges.scad
│   └── mounting_brackets.scad
├── Configuration/
│   ├── spacecraft_parameters.json   # single source of truth (metres)
│   ├── component_registry.json      # IDs, positions, materials, interfaces
│   ├── sync_openscad.py             # JSON → global_parameters.scad (mm)
│   └── validation_report.txt        # output of geometry checks
├── Exports/
│   ├── STL/                         # assembly + printable component STLs
│   ├── OBJ/                         # OBJ + MTL
│   └── glTF/                        # GLB
├── Renders/
│   ├── hero_view.png, top_view.png, side_view.png, front_view.png
│   ├── exploded_view.png, cutaway_view.png
│   └── subsystem_details/           # close-ups, stowed, deployed, annotated
├── Animation/
│   └── spacecraft_presentation.mp4  # 60 s, 12 fps, 960x540
└── Documentation/
    ├── engineering_specifications.md
    ├── component_register.md
    ├── subsystem_architecture.md
    ├── engineering_assumptions.md
    └── assembly_guide.md
```

## Quick start

```bash
cd Hybrid_Deep_Space_Vehicle

# 1. Edit the master configuration, then regenerate the OpenSCAD parameters
python3 Configuration/sync_openscad.py

# 2. Rebuild the Blender model (1 Blender unit = 1 metre)
blender --background --factory-startup --python Blender/build_spacecraft.py

# 3. Render all views
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_views.py

# 4. Export STL / OBJ / glTF
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/export.py

# 5. Render the animation (about 15 min on CPU; use chunks to parallelize)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py
```

OpenSCAD:

```bash
cd OpenSCAD
openscad main_spacecraft.scad                                  # deployed
openscad -D 'CONFIG="stowed"' main_spacecraft.scad             # stowed
openscad -D 'CONFIG="exploded"' -D 'SHOW_NTP=true' main_spacecraft.scad
openscad -D 'PART="ion_thruster"' main_spacecraft.scad         # single part
```

## Scale and cross-platform consistency

- Blender: **1 Blender unit = 1 metre**.
- OpenSCAD: **millimetres** (**1 m = 1000 mm**).
- `Configuration/spacecraft_parameters.json` is the single source of truth.
  Blender reads it directly. `Configuration/sync_openscad.py` generates
  `OpenSCAD/global_parameters.scad` from the same file, so dimensions,
  positions and component counts stay identical.
- Component IDs and names follow `Configuration/component_registry.json`.

## Model content at a glance

- ~717 mesh objects in 15 collections.
- 44 m space-frame truss (cross-section 2.2 m) with 18 bays, zig-zag
  diagonals, node spheres, interface rings, conduits and mount rails.
- Reactor module (+X): casing, end caps, flanges with bolts, ribs, service
  panels, shielding disc, 4 power-conversion units, power-conditioning boxes.
- Two 13 m × 10 m radiator wings = **260 m²** nominal area, 12 panels per wing,
  heat pipes, support booms, hinges, deployment mechanism.
- Four 8 m × 3 m solar wings (4-panel × 3-panel cell grids) on the truss.
- Payload bus with instrument platforms, gold/silver MLI, service panels.
- High-gain dish, low-gain whips, star trackers, cameras, LIDAR.
- Electric propulsion: 6 ion thrusters + 4 Hall thrusters on a ring frame,
  gimbals, PPUs, 4 propellant tanks, feed lines.
- Optional NTP module in its own collection (hidden by default).
- Energy storage batteries, PMAD boxes, distribution bus, junction boxes.
- 41 annotation objects (labels, leaders, legend, title block, dimensions).
- 15 cameras and a 5-light studio rig.

See `Documentation/` for details and the assumptions/limitations.
