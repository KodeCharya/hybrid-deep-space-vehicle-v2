# MECHANICAL DESIGN REPORT

**Document:** HDSV-V2-MDR-001  **Version:** 2.0  **Date:** 2026-12-27

> **Data class notice:** This is a conceptual engineering demonstrator. Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. No result is independently validated. See `engineering_assumptions.json`.

## 1. Blender model content

| Metric | Value |
|---|---|
| Total objects | 3128 |
| Mesh objects | 3060 |
| LOD 1 (overview) | 717 |
| LOD 2 (subsystem assemblies) | 112 |
| LOD 3 (individual details) | 2231 |
| New V2 detail objects | 2343 |
| Cameras | 23 |
| Materials | 20 |
| Collections (original hierarchy kept) | 15 |
| Mesh polygons | 35496 |

LOD tags are stored as the custom property `lod` on every object; subsystem tags in `subsystem`. Use `Blender/lod_control.py` to hide LOD 3 or LOD 2 for lighter scenes.

## 2. Functional detail added per subsystem (Phase 11)

| Subsystem | Added functional detail (examples) | Purpose |
|---|---|---|
| Truss TR-01 | 76 gusset brackets with 4 bolts each, 16-bolt end-ring circles, cable trays + 38 clamps, pipe saddles, 20 equipment plates, 5 access panels with handles, handling lugs, alignment fixtures | Load transfer, cable/pipe support, access, lifting |
| Reactor / PC-01 | 4 coolant nozzles with flanged bolt circles, primary loop lines, 4 turbine/compressor/alternator sets with fins and shafts, 4 recuperators, HX shells with flanged covers, secondary supply/return pipes, terminal boxes and cables, cradles | External Brayton machinery and coolant routing |
| Shield SH-01 | 8 clamps with bolts, 3 cooling-line segments, handling features | Mechanical fixation and cooling path |
| Conditioning PCS-01 | Cooling fins, corner bolts, 2 connectors + glands, label plates | Thermal and electrical interfaces |
| Radiator RD-01 | Supply/return headers with bolted end flanges, 24 heat-pipe stubs, 72 coolant channels, 96 frame rails, 24 ribs, interface pads, hinge clevises + pins, 12 temp sensors, 2 flow meters, MLI strips, boom fittings | Fluid distribution, structural framing, deployment, instrumentation |
| Thermal loop TH-01 | 2 pump housings (motor + volute + flange), 2 accumulators with straps, isolation valves with handles, loop pipes | Coolant circulation and control |
| Solar SA-01 | 48 cover glass panes, 96 busbars, 48 interconnects, 28 frames/rails, 24 hinges + knuckles, 4 SADA drives (housing, motor, bearing, 8 bolts), 8 spring housings, 8 connectors + glands | PV cell assembly, articulation, harness |
| Electric propulsion EP-01 | Per ion: yoke, 2 gimbal pins, mount plate + bolts, 3 magnetic rings, gas distributor, inlet + flange, cathode + keeper + bracket + cable, harness + PPU cable, thermal plate; per Hall: inner/outer pole, anode, 2 magnetic rings, cathode, yoke/pin, inlet, connector; 8 frame gussets; 4 PPUs with fins, connectors, feet | Thruster mounting, magnetic circuit, feed, power and command |
| Tanks PT-01 | 8 saddles + 16 bolts, 4 bosses + flanges, 4 isolation valves + handles, feed stubs, 4 thermocouples, pressurant manifold | Tank mounting and Xenon feed |
| Optional NTP-01 | 8 thrust struts + nodes, tank girth bands and 4 brackets, insulation patch, 2 feed line segments with valves, service ports, mount flange + 16 bolts, turbopump + duct, nozzle rings, 12 rim bolts | Separate NTP mechanical architecture |
| Payload PB-01 / AV-01 | Panel bolts + handles, 8 handrails, MLI patches, 4 umbilical connectors + glands, 3 launch locks, platform bolts; 16 avionics fins, bolts, connectors, feet | Access, grounding, harness, mounting |
| Antennas / sensors | Gimbal yokes + bearing ring + 8 bolts, 6 dish back ribs, waveguide, 4 LGA mounts, tracker baffles + plates, camera sunshades + lens rings + bolts, LIDAR bolts + cable | Pointing structure, optics, thermal protection |
| Power PM-01 / ES-01 | 16 PMAD fins, 6 connectors + glands, 12 bolts, 3 handles; battery cooling plates, 8 tie-downs + bolts, 8 terminals | Thermal, electrical and mounting hardware |

## 3. Mechanical interfaces

| ID | A | B | Type | Location (m) |
|---|---|---|---|---|
| MI-01 | R-01 | TR-01 | Bolted ring interface | [22.0, 0.0, 0.0] |
| MI-02 | SH-01 | TR-01 | Strut interface | [23.0, 0.0, 0.0] |
| MI-03 | PC-01 | R-01 | Support frame + loop | [22.0, 0.0, 0.0] |
| MI-04 | RD-01 | TR-01 | Bracket + hinge | [15.0, 1.15, 0.0] |
| MI-05 | SA-01 | TR-01 | Rotary drive (SADA) + bracket | [-10.5, 1.15, 0.0] |
| MI-06 | PB-01 | TR-01 | Ring interface | [-22.0, 0.0, 0.0] |
| MI-07 | EP-01 | TR-01 | Thrust frame struts | [28.6, 0.0, 0.0] |
| MI-08 | PT-01 | TR-01 | Tank saddle frames | [19.9, 0.0, 0.0] |
| MI-09 | PM-01 | TR-01 | Equipment mounting plate | [-2.8, 0.0, 1.45] |
| MI-10 | ES-01 | TR-01 | Lower mounting rail | [0.3, 0.0, -1.45] |
| MI-11 | AN-01 | PB-01 | Gimbal mount | [-28.9, 0.0, 0.0] |
| MI-12 | NTP-01 | TR-01 | Separate optional interface | [30.1, 0.0, 0.0] |

## 4. Manufacturability and tolerance

- Fastener holes in the OpenSCAD component library are sized `bolt_d + 2 x clearance` with `clearance = 0.2 mm` (FDM fit).
- All 13 detailed parts are watertight solids (verified with trimesh in `TestExports.test_detailed_component_stls`).
- Component library: `OpenSCAD/engineering_components.scad`; exported STLs in `Detailed_Components/STL/`.

## 5. Limitations

- Geometry is a conceptual CAD representation; no tolerance stack-up, fatigue or bolt preload analysis.
- Detail objects are visual/functional representations; they are not individually stress-analysed.
- Blender mesh count is 3,060 meshes; polygon count 35,496 (light, render-friendly).