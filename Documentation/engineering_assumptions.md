# Engineering Assumptions and Limitations

## 1. Purpose of this model

This project is a **conceptual design and visualization model** of a hybrid
nuclear-solar deep-space vehicle based on the reference article. It generates
editable 3D geometry, parametric CAD and presentation material. It is **not**
flight hardware, a certified pressure vessel, a nuclear design, or a validated
engineering analysis.

## 2. What is article-derived

- Hybrid nuclear + solar power architecture.
- Nuclear electric propulsion as main propulsion, ion/Hall thrusters.
- Optional nuclear thermal propulsion as a separate architecture.
- 20–50 t gross mass; 50–300 kWe reactor range; ~130 m² radiator per 100 kWe
  at 500 K; 10° radiation shadow-cone concept; carbon-fiber / aluminum-lithium
  / titanium structural materials; in-space assembly; multi-year mission.

## 3. Visualization assumptions made in this project

- Nominal mass 30 t and nominal reactor power 200 kWe (reference point).
- Overall structural length ~58 m; truss span 44 m; 2.2 m truss section.
- All component dimensions, positions, counts, thicknesses and gaps.
- Solar array nominal output 30 kWe; battery nominal capacity 100 kWh.
- 600–1000 VDC distribution bus.
- Radiator area 260 m² (exactly 2 × 13 m × 10 m, before any margin).
- All the geometry in `Configuration/spacecraft_parameters.json`.

Changing these values changes the model; they are assumptions, not results.

## 4. What this project does NOT calculate or claim

- **No** reactor physics, core geometry, fuel internals, control or decay heat.
- **No** radiation transport or shielding dose calculation. The 10° shadow cone
  is a conceptual statement from the article, not a substitute for analysis.
- **No** thermal equilibrium, radiator performance or coolant loop analysis.
- **No** structural load rating, stiffness, modal or stress analysis.
- **No** thrust, specific impulse, propellant mass, burn time or trajectory.
- **No** power balance, efficiency, losses or conversion performance.
- **No** mass budget closure by subsystem.
- **No** mission feasibility, lifetime, reliability or redundancy analysis.
- **No** NTP qualification or internal engine design.

No values for the above are invented in this project.

## 5. Modeling simplifications

- Components are represented by simplified primitives (boxes, cylinders,
  cones, spheres, hulls) with small bevels; not production CAD details.
- Bolts, hinges, brackets, connectors, harnesses and pipes are visual
  representations to show subsystem identity, not fastener-level designs.
- The "cutaway" render hides outer solid casings (objects flagged
  `cutaway_hide`) to expose an inner core representation. It is a schematic
  cutaway, not a true section cut.
- Deployable wings (radiator and solar) unfold in the animation by scaling
  along their span. This is a plausible-looking conceptual deployment, not a
  multi-body hinge/fold kinematics simulation. Stowed state uses the same
  span-scale fold.
- The optional NTP module is stored as displayed external geometry only; it is
  hidden by default (`08_NUCLEAR_THERMAL_PROPULSION` collection, `hide_render`)
  and shown offset beside the vehicle in its detail render.
- Exhaust direction indicators are thin lines; no thruster plume physics or
  realistic flames are modeled.

## 6. Cross-platform consistency rules

- Blender reads `Configuration/spacecraft_parameters.json` in metres.
- OpenSCAD parameters come from the same JSON through
  `Configuration/sync_openscad.py` (multiplied by 1000 to mm).
- Do not edit `OpenSCAD/global_parameters.scad` by hand; edit the JSON and
  re-run the sync script. This prevents Blender/OpenSCAD dimension mismatch.
- The OpenSCAD assembly mirrors the Blender section positions (with the same
  exploded/stowed switches). Some fine details in Blender (bolts, individual
  cables, labels) are simplified in OpenSCAD by design.

## 7. Known CAD/export notes

- The full OpenSCAD assembly STL export reports a 2-manifold warning because it
  is a visual assembly of overlapping conceptual solids, not a boolean-merged
  single solid. Individual component STLs are intended for printing and use
  simple manifold geometry; check tolerances before printing.
- The OpenSCAD full assembly at true scale (58 m) is large for FDM printing;
  scale uniformly (e.g. 1:100) for a desktop model. Use the single-part exports
  in `Exports/STL/` for printable component checks.
- Blender glTF export requires numpy. Blender's bundled Python may not see the
  user site-packages; `Blender/export.py` adds `~/.local/lib/python3.14/
  site-packages` when present.

## 8. Verification performed

`Blender/verify_model.py` checks collection presence, object counts, overall
bounding extents, radiator area, section ordering and config/registry
consistency. Results are written to `Configuration/validation_report.txt`.

The checks confirm geometric consistency with the master configuration. They
do not validate engineering performance.
