# BUILD INSTRUCTIONS - Hybrid Deep Space Vehicle V2

## 0. Environment used
- Linux, Python 3.14 with numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, trimesh 5.2.5
- Blender 5.0.1 (headless, CPU EEVEE)
- OpenSCAD 2021.01
- ffmpeg 8.0.1
- CalculiX / Abaqus / ANSYS / gmsh / SPICE / Tudat: **not installed** (documented lower-fidelity alternatives used)

## 1. Directory layout
```
~/Documents/project-01/
├── Hybrid_Deep_Space_Vehicle/               # V1 original, DO NOT MODIFY
├── Hybrid_Deep_Space_Vehicle_V1_BACKUP.zip  # V1 archive
├── V1_BACKUP.sha256, V1_SOURCE_FILES.sha256
├── Hybrid_Deep_Space_Vehicle_V2/            # this project
└── Hybrid_Deep_Space_Vehicle_V2_COMPLETE.zip
```

## 2. Full rebuild sequence (from the V2 folder)

```bash
cd ~/Documents/project-01/Hybrid_Deep_Space_Vehicle_V2

# --- configuration ---
python3 Configuration/sync_openscad.py               # JSON (m) -> OpenSCAD global_parameters.scad (mm)
python3 Configuration/build_master_database.py       # master_parameters.json + 3 budget CSVs + interfaces + assumptions

# --- physics, simulation, plots ---
python3 Physics/run_all_physics.py                   # reactor, thermal, EP, NTP, solar/battery, budgets, structural FE, mission sim
python3 Engineering_Analysis/generate_diagrams.py    # flow / load-path diagrams (plots 14-17)

# --- Blender model ---
blender --background --factory-startup --python Blender/build_spacecraft.py
# -> writes Blender/hybrid_spacecraft.blend (3,060 meshes, 15 collections, LOD tags, 23 cameras)

blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/verify_v2.py
# -> Validation/blender_model_stats.json

blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_v2.py
# optional: add -- --only hero,reactor_cutaway,ep  ; output Renders/v2/

blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/export.py
# -> Exports/STL, Exports/OBJ, Exports/glTF

# --- OpenSCAD ---
cd OpenSCAD
openscad main_spacecraft.scad                          # full assembly preview (V1 modules + NTP switch)
for p in truss_joint structural_bracket equipment_plate radiator_hinge radiator_panel_frame \
         pipe_fitting cable_bracket tank_saddle thruster_mount antenna_mount equipment_housing \
         access_panel electrical_box; do
  openscad -D "PART=\"$p\"" -o "../Detailed_Components/STL/v2_${p}.stl" engineering_components.scad
done
cd ..

# --- documentation and validation ---
python3 Documentation/generate_docs.py               # 16 documents from live results
python3 Tests/run_validation.py                      # 33 tests + Validation/validation_dashboard.*
```

## 3. Useful Blender helpers

```bash
# Render only selected V2 views
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/render_v2.py -- --only hero,radiator,truss

# Hide LOD 3 (or LOD 2) objects for a lighter render (must be run on a .blend)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/lod_control.py -- --lod 2

# Re-render the V1 60 s animation (slow, CPU)
blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py -- --encode
```

## 4. OpenSCAD part selector

`PART` values: `truss_joint`, `structural_bracket`, `equipment_plate`, `radiator_hinge`,
`radiator_panel_frame`, `pipe_fitting`, `cable_bracket`, `tank_saddle`, `thruster_mount`,
`antenna_mount`, `equipment_housing`, `access_panel`, `electrical_box`.
All dimensions in mm; fastener holes = `bolt_d + 2 x 0.2 mm` clearance.

## 5. Where to change inputs
- Geometry (metres): `Configuration/spacecraft_parameters.json`; then run `sync_openscad.py` and rebuild Blender.
- Component masses, power, heat, assumptions, interfaces: `Configuration/build_master_database.py` (edit and re-run it, then re-run physics + docs + validation).
- Thruster / radiator / solar parameters: the assumption entries in `build_master_database.py` and constants at the top of each `Physics/*.py`.

## 6. Known limitations / reproducibility notes
- Reactor model is a 0-D energy balance; neutronics and Brayton off-design are NOT modelled.
- Thermal model is first-order lumped; NOT CFD/FE.
- Truss FEA is an in-house 3-D pin-jointed bar solver (NumPy); CalculiX/ANSYS not available. Lateral 0.2 g case fails the conceptual allowable.
- Mission simulation is a planar two-body spiral (scipy); no ephemerides or gravity assists.
- Blender mesh count is 3,060; polygon count 35,496; `.blend` is built from the JSON, not edited by hand.
- The 60 s animation in `Animation/` is the V1 video (unchanged); V2 detail close-ups are in `Renders/v2/`.
- OpenSCAD full-assembly STL export may warn "Object may not be a valid 2-manifold" because visual solids overlap; single-part STLs are watertight.
