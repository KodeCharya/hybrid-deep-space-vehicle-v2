# DETAILED COMPONENTS - Printable / Parametric Parts

Source: `OpenSCAD/engineering_components.scad` (all dimensions in millimetres).
STL exports in `STL/` are generated with:

```bash
openscad -D 'PART="<name>"' -o STL/v2_<name>.stl ../OpenSCAD/engineering_components.scad
```

All 13 STLs are watertight solids (checked with trimesh in
`Tests/run_validation.py :: TestExports.test_detailed_component_stls`).
Fastener holes are `bolt_d + 2 x 0.2 mm` clearance (FDM fit).

| Part (PART=) | Function | Reference in Blender V2 | STL |
|---|---|---|---|
| `truss_joint` | 4-way longeron node with gusset plate and clamp bolts | TR02_gusset, 100 x 100 x 3 mm tube | `v2_truss_joint.stl` |
| `structural_bracket` | L-bracket with gusset and mounting holes | equipment/pipe brackets | `v2_structural_bracket.stl` |
| `equipment_plate` | Rectangular mounting plate with fastener pattern and ribs | TR02_equip_plate 500 x 360 mm | `v2_equipment_plate.stl` |
| `radiator_hinge` | Multi-knuckle barrel pin hinge with bolted leaves | RD02_hinge_clevis, pin 28 mm | `v2_radiator_hinge.stl` |
| `radiator_panel_frame` | Perimeter rails and cross ribs for one radiator panel | RD02_frame, panel 2170 x 5000 mm | `v2_radiator_panel_frame.stl` |
| `pipe_fitting` | Flanged pipe spool with bolt circle, bore and gasket groove | RD02_header flange 220 mm OD, 8 x M14 | `v2_pipe_fitting.stl` |
| `cable_bracket` | Two-cable saddle clamp with mounting holes | TR02_tray_clamp | `v2_cable_bracket.stl` |
| `tank_saddle` | Lower-half cradle for a spherical tank with tie-down holes | PT02_tank saddle, tank R 750 mm | `v2_tank_saddle.stl` |
| `thruster_mount` | Thruster mounting plate with bolt circle and gimbal lugs | EP02_ion mount plate, 28 mm pins | `v2_thruster_mount.stl` |
| `antenna_mount` | Bearing ring / flange with bolt circle and gussets | AN02_gimbal bearing | `v2_antenna_mount.stl` |
| `equipment_housing` | Finned electronics enclosure with gland holes and lid | PCS-01 / PPU box | `v2_equipment_housing.stl` |
| `access_panel` | Bolted inspection cover with handle and finger slot | TR02_access_panel 900 x 550 mm | `v2_access_panel.stl` |
| `electrical_box` | Junction box with 4 glands, mounting ears and lid screws | PM01_junction_box | `v2_electrical_box.stl` |

These are conceptual parts for demonstration and printing. They are not flight
hardware and have not been stress-analysed.
