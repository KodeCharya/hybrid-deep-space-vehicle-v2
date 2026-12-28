# Assembly Guide

## 1. Requirements

- Blender 5.x (tested with Blender 5.0.1, EEVEE on CPU, no GPU required).
- OpenSCAD (tested with 2021.01).
- Python 3 (for the JSON → OpenSCAD sync and validation).
- ffmpeg (for encoding the animation mp4; `libx264` support).

## 2. Project workflow

1. Edit `Configuration/spacecraft_parameters.json` (units: metres).
2. (If component identity/positions change) update
   `Configuration/component_registry.json`.
3. Run the sync script to regenerate OpenSCAD millimetre parameters:
   ```bash
   python3 Configuration/sync_openscad.py
   ```
4. Rebuild the Blender model:
   ```bash
   blender --background --factory-startup --python Blender/build_spacecraft.py
   ```
   This overwrites `Blender/hybrid_spacecraft.blend`.
5. Render views, export files, render animation, and verify:
   see commands below.

## 3. Blender commands

All commands are run from the `Hybrid_Deep_Space_Vehicle/` root.

```bash
# Build the model (717 mesh objects in 15 collections)
blender --background --factory-startup --python Blender/build_spacecraft.py

# Render all views (15 required views + close-ups)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_views.py
#   Only selected groups:  ... --python Blender/render_views.py -- --only hero,exploded,details

# Export STL/OBJ/glTF (visible meshes, labels and NTP excluded)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/export.py

# Verify geometry and configuration
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/verify_model.py

# Animation (60 s, 12 fps, 720 frames, 960x540)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py
# Parallel chunks (example):
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py -- --start 1   --end 180 --outdir Animation/frames
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py -- --start 181 --end 360 --outdir Animation/frames
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py -- --encode
```

### Scene state in the saved .blend

- All 15 collections are present.
- `13_LABELS_AND_ANNOTATIONS` and `08_NUCLEAR_THERMAL_PROPULSION` have
  `hide_render = true` by default; enable them in the Outliner to see labels or
  the optional NTP module.
- Deployable wing empties (in `15_ANIMATION`):
  - `RD01_wing_empty_L/R` — radiator wings.
  - `SA01_wing_empty_L1/L0/R1/R0` — solar wings.
  - Scale the empty's local Y from 0.04 (stowed) to 1.0 (deployed).
- Section empties `SEC_*` have an `explode_offset` custom property; the exploded
  render translates them by that offset and moves wing empties 4 m (radiator)
  or 3.5 m (solar) outward.

## 4. OpenSCAD commands

Run from `OpenSCAD/`:

```bash
# Full deployed assembly (STL export, CGAL)
openscad -o ../Exports/STL/spacecraft_assembly.stl main_spacecraft.scad

# Configurations
openscad -D 'CONFIG="stowed"' main_spacecraft.scad
openscad -D 'CONFIG="exploded"' -D 'SHOW_NTP=true' main_spacecraft.scad
openscad -D 'SHOW_NTP=true' main_spacecraft.scad

# Individual components
for p in ion_thruster hall_thruster radiator_panel solar_array payload_bus \
         reactor_housing shielding power_conversion antenna_system \
         deployment_hinge mounting_bracket propellant_tank power_module \
         ntp_module structural_truss; do
  openscad -o ../Exports/STL/${p}.stl -D "PART=\"${p}\"" main_spacecraft.scad
done
```

Notes:
- Full assembly CGAL STL export takes about 1–2 minutes and reports a
  non-manifold warning (visual assembly of overlapping solids). That is
  expected; see `engineering_assumptions.md`.
- OpenSCAD parameters are in millimetres; the assembly matches the Blender
  layout. For printing, scale uniformly (e.g. 1:100).

## 5. Renders and exports produced

- `Renders/`: `hero_view.png`, `top_view.png`, `side_view.png`,
  `front_view.png`, `exploded_view.png`, `cutaway_view.png`.
- `Renders/subsystem_details/`: `reactor_closeup.png`,
  `radiator_closeup.png`, `solar_array_closeup.png`,
  `payload_avionics_closeup.png`, `electric_propulsion_closeup.png`,
  `power_distribution_architecture.png`,
  `thermal_management_architecture.png`, `structural_truss_detail.png`,
  `stowed_configuration.png`, `deployed_configuration.png`,
  `annotated_top_view.png`, `optional_ntp_module.png`.
- `Exports/STL/`: `spacecraft_assembly.stl` (OpenSCAD assembly),
  `hybrid_spacecraft_blender.stl` (Blender, metres→STL units), and 15
  single-part STLs.
- `Exports/OBJ/hybrid_spacecraft.obj` + `.mtl`.
- `Exports/glTF/hybrid_spacecraft.glb`.
- `Animation/spacecraft_presentation.mp4` (60 s, 12 fps, 960x540).

## 6. Customizing

- **Change power level / radiator area:** edit `reactor`/`radiator` values in
  the JSON (e.g. `wing_length_x_m`, `wing_span_y_m`), re-sync and rebuild.
- **Add solar wings or move them:** edit `solar.wing_centers_x_m` list.
- **Show the NTP module in Blender renders:** set
  `08_NUCLEAR_THERMAL_PROPULSION.hide_render = False`, or run the `ntp` render
  group in `render_views.py`.
- **Change thrusters:** `propulsion_electric.ion_thruster_count` /
  `hall_thruster_count` in the JSON (both Blender and OpenSCAD read these via
  the config/sync path).
- **Labels and title block:** edit `build_labels()` in
  `Blender/build_spacecraft.py`.

## 7. Troubleshooting

- `ModuleNotFoundError: No module named 'numpy'` during glTF export: the export
  script appends `~/.local/lib/python3.14/site-packages` if it exists. If numpy
  is elsewhere, add its site-packages path to `Blender/export.py`.
- EEVEE renders on CPU take ~1–5 s per 1280x720 frame here. Use
  `--only <groups>` to re-render selected views.
- Animation: 720 frames take ~15 min single-process on 8 CPU cores; render
  4 chunks with `--start/--end` in parallel and then `--encode`.
- OpenSCAD: run from the `OpenSCAD/` directory so `include <...>` resolves.
