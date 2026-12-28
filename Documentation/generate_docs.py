#!/usr/bin/env python3
"""Phase 14: generate the V2 engineering document set from real calculation results.

Reads Configuration/*.json, Physics/results/*.json, Simulation/results/*, Validation/*.json
and writes Markdown reports (plus an HTML design review) into Documentation/.
Every calculation block states: equation, inputs, units, source, assumptions,
output, limitations and confidence.
"""
import csv
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "Documentation")
CFG = os.path.join(ROOT, "Configuration")
RES = os.path.join(ROOT, "Physics", "results")
VAL = os.path.join(ROOT, "Validation")


def J(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


M = J(os.path.join(CFG, "master_parameters.json"))
V1 = J(os.path.join(CFG, "spacecraft_parameters.json"))
REG = J(os.path.join(CFG, "component_registry.json"))
IFC = J(os.path.join(CFG, "subsystem_interfaces.json"))
ASM = J(os.path.join(CFG, "engineering_assumptions.json"))
RP = J(os.path.join(RES, "reactor_power.json"))
TR = J(os.path.join(RES, "thermal_radiator.json"))
EP = J(os.path.join(RES, "electric_propulsion.json"))
NTP = J(os.path.join(RES, "ntp_propulsion.json"))
SB = J(os.path.join(RES, "solar_battery.json"))
BU = J(os.path.join(RES, "budgets.json"))
FE = J(os.path.join(RES, "structural_fe.json"))
MS = J(os.path.join(RES, "mission_simulation.json"))
BST = J(os.path.join(VAL, "blender_model_stats.json"))
DASH = J(os.path.join(VAL, "validation_dashboard.json"))
DATE = time.strftime("%Y-%m-%d")
DISCLAIMER = ("> **Data class notice:** This is a conceptual engineering demonstrator. "
              "Values are tagged ARTICLE / LITERATURE / ASSUMPTION / CALCULATED. "
              "No result is independently validated. See `engineering_assumptions.json`.")


def write(name, text):
    path = os.path.join(DOC, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("WROTE", path)


def calc_block(title, equation, inputs, outputs, assumptions, limitations, confidence, source):
    return "\n".join([
        "### " + title, "",
        "| Item | Content |", "|---|---|",
        "| Equation | `%s` |" % equation,
        "| Inputs | %s |" % inputs,
        "| Units | SI (kg, m, s, K, W, N); power in kW/kWe where stated |",
        "| Source | %s |" % source,
        "| Assumptions | %s |" % assumptions,
        "| Output | %s |" % outputs,
        "| Limitations | %s |" % limitations,
        "| Confidence | %s |" % confidence, ""])


# ---------------------------------------------------------------------
# 1. System Requirements Document
# ---------------------------------------------------------------------
def srd():
    ref = RP["reference_case"]
    lines = [
        "# SYSTEM REQUIREMENTS DOCUMENT (SRD)", "",
        "**Document:** HDSV-V2-SRD-001  **Version:** 2.0  **Date:** " + DATE,
        "**Reference architecture:** [KodeCharya article](%s)" % V1["meta"]["reference_article"], "", DISCLAIMER, "",
        "Requirement classes: **[A]** article-derived, **[L]** literature-supported, **[C]** conceptual assumption, **[D]** derived requirement.", "",
        "## 1. Mission and system requirements", "",
        "| ID | Requirement | Value | Class | Verification method |", "|---|---|---|---|---|",
        "| SR-01 | Mission class | Robotic outer-planet exploration; in-space assembled | A | Document review |",
        "| SR-02 | Gross (wet) mass | 20-50 t; current budget %.2f t | A / D | Mass budget reconciliation (`TestBudgets`) |" % BU["mass_budget"]["wet_mass_t"],
        "| SR-03 | Main electrical power | Fission reactor 50-300 kWe range; reference 200 kWe gross | A | Power budget closure |",
        "| SR-04 | Secondary power | Deployable solar arrays; 30 kWe nominal at 1 AU | A / C | Solar model (`TestPhysics`) |",
        "| SR-05 | Main propulsion | Nuclear electric propulsion (ion + Hall thrusters) | A | EP performance calculator |",
        "| SR-06 | Optional propulsion | Separate nuclear thermal module, not combined with EP | A / C | NTP calculator; mass budget exclusion |",
        "| SR-07 | Thermal rejection | High-temperature radiator, 500 K reference; article ratio ~130 m2/100 kWe | A | Stefan-Boltzmann sizing |",
        "| SR-08 | Main structure | Longitudinal space-frame truss, 44 m, cross-section 2.2 m, 18 bays | C | Geometry + bar FE |",
        "| SR-09 | Distribution voltage | 600-1000 Vdc design window (800 Vdc reference) | C | ICD review |",
        "| SR-10 | Mission duration | 5 years nominal analysis window | A / C | Mission simulation |",
        "| SR-11 | Assembly | In-space assembly; no launch-load design claimed | A | Document review |",
        "| SR-12 | Traceability | Every assumed value labelled with confidence and source | C | `test_assumption_register` |",
        "",
        "## 2. Derived system requirements (V2)", "",
        "| ID | Derived requirement | Basis | Current status |", "|---|---|---|---|",
        "| DR-01 | Power balance: P_reactor = P_aux + P_EP + P_spare | Energy conservation | 200.0 = 19.3 + 170.0 + 10.7 kWe (closes) |",
        "| DR-02 | Radiator capacity >= main loop heat load x design margin | Q = eps sigma A (T^4 - T_s^4) | Two-sided: 2.28x margin; one-sided: 1.14x -> WARNING |",
        "| DR-03 | Truss axial load case within allowable and buckling margin > 1 | 1 g axial bar FE | 49.7 MPa, margin 3.55 -> PASS |",
        "| DR-04 | Truss lateral load case within allowable | 0.2 g lateral bar FE | 397 MPa > 250 MPa -> FAIL; limit to <= 0.1 g or stiffen |",
        "| DR-05 | Solar power counted only at its actual distance | Inverse-square irradiance | 1.24 kWe at Jupiter -> not usable for outer-planet cruise |",
        "| DR-06 | Mission delta-v sufficient for outer-planet transfer | Rocket equation / spiral | 9.42 km/s available vs 16.73 km/s to Jupiter -> WARNING |",
        "| DR-07 | Coolant inlet consistent with radiator surface temperature | Q = mdot cp dT | 600-620 K inlet vs 500 K surface -> WARNING |",
        "| DR-08 | Optional NTP mass excluded from primary vehicle | Mass budget | Excluded (2500 kg) -> WARNING if added |",
        "",
        "## 3. Verification summary", "",
        "Automated validation status: **%s** (%d PASS, %d FAIL, %d ERROR, %d NOT PERFORMED)." %
        (DASH["overall"], DASH["summary"]["PASS"], DASH["summary"]["FAIL"], DASH["summary"]["ERROR"],
         DASH["summary"]["NOT_PERFORMED"]),
        "See `verification_and_validation_report.md` for details.",
    ]
    write("system_requirements_document.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 2. System Architecture Document
# ---------------------------------------------------------------------
def architecture():
    pb = BU["power_budget"]
    tb = BU["thermal_budget"]
    lines = [
        "# SYSTEM ARCHITECTURE DOCUMENT (SAD)", "",
        "**Document:** HDSV-V2-SAD-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Architecture overview", "",
        "The vehicle is a single-axis (X) stack: payload bus and high-gain dish at -X, a 44 m space-frame truss, twin radiator wings and four solar wings on the truss, power conversion and reactor at +X, and a 10-thruster electric propulsion ring at the forward end. The optional NTP module is a separate configuration and is hidden by default.", "",
        "```",
        "-X  [Payload PB-01 + Dish AN-01] == [Avionics AV-01] == [Truss TR-01, 44 m, solar SA-01, power PM-01/ES-01] == [Radiators RD-01] == [Tanks PT-01] == [PCS-01 / PC-01] == [Shield SH-01] == [Reactor R-01] == [EP-01 thrusters] +X",
        "                                                                 optional separate: [NTP-01 module]",
        "```", "",
        "## 2. Subsystems and component IDs", "",
        "| Subsystem | Components | Main function |", "|---|---|---|",
        "| Nuclear power | R-01, SH-01, PC-01 | 800 kWth -> 200 kWe gross; shielding; Brayton conversion |",
        "| Thermal | RD-01, TH-01, MLI-01 | 617.5 kW main-loop rejection over 260 m2; pumps, accumulators, loops |",
        "| Electrical power | PCS-01, PM-01, ES-01, SA-01, HAR-01 | Conditioning, 800 Vdc bus, 100 kWh storage, 96 m2 solar, harness |",
        "| Structure | TR-01 | 44 m truss, 18 bays, 650 kg |",
        "| Electric propulsion | EP-01, PT-01 | 6 ion + 4 Hall thrusters, 170 kWe, 4 Xe tanks (8 t) |",
        "| Payload | PB-01, SENS-01/02/04 | Payload bus, star trackers, cameras, LIDAR |",
        "| Avionics / comms | AV-01, AN-01 | 4 avionics modules, high-gain dish + 4 low-gain antennas |",
        "| Optional NTP | NTP-01 | Separate 10 kN, Isp 900 s module (not in primary mass) |", "",
        "## 3. Key budgets (from `Configuration/master_parameters.json`)", "",
        "| Budget | Value | Status |", "|---|---|---|",
        "| Wet mass | %.2f t (dry %.2f t + margin %.2f t + Xe 8.00 t) | Within 20-50 t range |" %
        (BU["mass_budget"]["wet_mass_t"], BU["mass_budget"]["recorded_dry_kg"] / 1000.0,
         BU["mass_budget"]["margin_kg"] / 1000.0),
        "| Reactor gross / thermal | 200 kWe / 800 kWth at 25%% | Assumption A-004 |",
        "| Auxiliaries | %.1f kWe | %.1f%% of gross |" % (pb["auxiliaries_kwe"], pb["aux_share_of_gross"]),
        "| EP allocation / spare | %.1f / %.1f kWe | Balance closes |" % (pb["ep_allocation_kwe"], pb["spare_kwe"]),
        "| Main radiator loop | %.1f kW | %s |" % (tb["main_loop_kw"], "Balance closes"),
        "| EP local heat | %.1f kW | Separate rejection path |" % tb["ep_local_kw"],
        "| Total heat rejected | %.1f kW | 600 kW reactor/conversion + 82 kW other |" % tb["total_rejected_kw"],
        "| Centre of mass (wet) | (%.2f, %.2f, %.2f) m | Point-mass model |" % tuple(BU["centre_of_mass"]["com_m"]),
        "", DISCLAIMER,
    ]
    write("system_architecture_document.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 3. Subsystem Design Description
# ---------------------------------------------------------------------
def sdd():
    lines = [
        "# SUBSYSTEM DESIGN DESCRIPTION (SDD)", "",
        "**Document:** HDSV-V2-SDD-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "Full component database: `Configuration/master_parameters.json` (21 components).", "",
    ]
    for c in M["components"]:
        lines += [
            "## %s - %s" % (c["id"], c["name"]), "",
            "| Attribute | Value |", "|---|---|",
            "| Subsystem / parent | %s / %s |" % (c["subsystem"], c["parent"]),
            "| Quantity | %d |" % c["qty"],
            "| Mass | %.1f kg (%s, confidence %s) |" % (c["mass_kg"], c["mass_source"], c["confidence"]),
            "| Centre (x, y, z) | %.2f, %.2f, %.2f m |" % tuple(c["center_m"]),
            "| Dimensions | %s |" % json.dumps(c["dimensions_m"]),
            "| Material | %s |" % c["material"],
            "| Operating temperature | %.0f - %.0f K (conceptual) |" % tuple(c["temp_range_K"]),
            "| Power generation / consumption | %.1f kWe / %.1f kWe |" % (c["power_generation_kwe"], c["power_consumption_kwe"]),
            "| Heat generation / rejection | %.2f kW / %.2f kW |" % (c["heat_generation_kw"], c["heat_rejection_kw"]),
            "| Electrical interfaces | %s |" % ("; ".join(c["electrical_interfaces"]) or "none"),
            "| Mechanical interfaces | %s |" % ("; ".join(c["mechanical_interfaces"]) or "none"),
            "| Fluid interfaces | %s |" % ("; ".join(c["fluid_interfaces"]) or "none"),
            "| Mounting location | %s |" % c["mounting_location"],
            "| Status / source | %s / %s |" % (c["status"], c["source"]), "",
        ]
    write("subsystem_design_description.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 4. Mechanical Design Report
# ---------------------------------------------------------------------
def mechanical():
    lines = [
        "# MECHANICAL DESIGN REPORT", "",
        "**Document:** HDSV-V2-MDR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Blender model content", "",
        "| Metric | Value |", "|---|---|",
        "| Total objects | %d |" % BST["object_counts"]["total"],
        "| Mesh objects | %d |" % BST["object_counts"]["mesh"],
        "| LOD 1 (overview) | %d |" % BST["lod_counts"].get("1", 0),
        "| LOD 2 (subsystem assemblies) | %d |" % BST["lod_counts"].get("2", 0),
        "| LOD 3 (individual details) | %d |" % BST["lod_counts"].get("3", 0),
        "| New V2 detail objects | %d |" % BST["detail_object_count"],
        "| Cameras | %d |" % BST["object_counts"]["cameras"],
        "| Materials | %d |" % BST["materials"],
        "| Collections (original hierarchy kept) | %d |" % BST["collection_count"],
        "| Mesh polygons | %d |" % BST["mesh_polygons"],
        "", "LOD tags are stored as the custom property `lod` on every object; subsystem tags in `subsystem`. Use `Blender/lod_control.py` to hide LOD 3 or LOD 2 for lighter scenes.", "",
        "## 2. Functional detail added per subsystem (Phase 11)", "",
        "| Subsystem | Added functional detail (examples) | Purpose |", "|---|---|---|",
        "| Truss TR-01 | 76 gusset brackets with 4 bolts each, 16-bolt end-ring circles, cable trays + 38 clamps, pipe saddles, 20 equipment plates, 5 access panels with handles, handling lugs, alignment fixtures | Load transfer, cable/pipe support, access, lifting |",
        "| Reactor / PC-01 | 4 coolant nozzles with flanged bolt circles, primary loop lines, 4 turbine/compressor/alternator sets with fins and shafts, 4 recuperators, HX shells with flanged covers, secondary supply/return pipes, terminal boxes and cables, cradles | External Brayton machinery and coolant routing |",
        "| Shield SH-01 | 8 clamps with bolts, 3 cooling-line segments, handling features | Mechanical fixation and cooling path |",
        "| Conditioning PCS-01 | Cooling fins, corner bolts, 2 connectors + glands, label plates | Thermal and electrical interfaces |",
        "| Radiator RD-01 | Supply/return headers with bolted end flanges, 24 heat-pipe stubs, 72 coolant channels, 96 frame rails, 24 ribs, interface pads, hinge clevises + pins, 12 temp sensors, 2 flow meters, MLI strips, boom fittings | Fluid distribution, structural framing, deployment, instrumentation |",
        "| Thermal loop TH-01 | 2 pump housings (motor + volute + flange), 2 accumulators with straps, isolation valves with handles, loop pipes | Coolant circulation and control |",
        "| Solar SA-01 | 48 cover glass panes, 96 busbars, 48 interconnects, 28 frames/rails, 24 hinges + knuckles, 4 SADA drives (housing, motor, bearing, 8 bolts), 8 spring housings, 8 connectors + glands | PV cell assembly, articulation, harness |",
        "| Electric propulsion EP-01 | Per ion: yoke, 2 gimbal pins, mount plate + bolts, 3 magnetic rings, gas distributor, inlet + flange, cathode + keeper + bracket + cable, harness + PPU cable, thermal plate; per Hall: inner/outer pole, anode, 2 magnetic rings, cathode, yoke/pin, inlet, connector; 8 frame gussets; 4 PPUs with fins, connectors, feet | Thruster mounting, magnetic circuit, feed, power and command |",
        "| Tanks PT-01 | 8 saddles + 16 bolts, 4 bosses + flanges, 4 isolation valves + handles, feed stubs, 4 thermocouples, pressurant manifold | Tank mounting and Xenon feed |",
        "| Optional NTP-01 | 8 thrust struts + nodes, tank girth bands and 4 brackets, insulation patch, 2 feed line segments with valves, service ports, mount flange + 16 bolts, turbopump + duct, nozzle rings, 12 rim bolts | Separate NTP mechanical architecture |",
        "| Payload PB-01 / AV-01 | Panel bolts + handles, 8 handrails, MLI patches, 4 umbilical connectors + glands, 3 launch locks, platform bolts; 16 avionics fins, bolts, connectors, feet | Access, grounding, harness, mounting |",
        "| Antennas / sensors | Gimbal yokes + bearing ring + 8 bolts, 6 dish back ribs, waveguide, 4 LGA mounts, tracker baffles + plates, camera sunshades + lens rings + bolts, LIDAR bolts + cable | Pointing structure, optics, thermal protection |",
        "| Power PM-01 / ES-01 | 16 PMAD fins, 6 connectors + glands, 12 bolts, 3 handles; battery cooling plates, 8 tie-downs + bolts, 8 terminals | Thermal, electrical and mounting hardware |", "",
        "## 3. Mechanical interfaces", "",
        "| ID | A | B | Type | Location (m) |", "|---|---|---|---|---|",
    ]
    for m in IFC["mechanical"]:
        lines.append("| %s | %s | %s | %s | %s |" % (m["id"], m["a"], m["b"], m["type"], m["location_m"]))
    lines += [
        "", "## 4. Manufacturability and tolerance", "",
        "- Fastener holes in the OpenSCAD component library are sized `bolt_d + 2 x clearance` with `clearance = 0.2 mm` (FDM fit).",
        "- All 13 detailed parts are watertight solids (verified with trimesh in `TestExports.test_detailed_component_stls`).",
        "- Component library: `OpenSCAD/engineering_components.scad`; exported STLs in `Detailed_Components/STL/`.", "",
        "## 5. Limitations", "",
        "- Geometry is a conceptual CAD representation; no tolerance stack-up, fatigue or bolt preload analysis.",
        "- Detail objects are visual/functional representations; they are not individually stress-analysed.",
        "- Blender mesh count is 3,060 meshes; polygon count 35,496 (light, render-friendly).",
    ]
    write("mechanical_design_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 5. Power System Analysis
# ---------------------------------------------------------------------
def power_report():
    ref = RP["reference_case"]
    pb = BU["power_budget"]
    lines = [
        "# POWER SYSTEM ANALYSIS", "",
        "**Document:** HDSV-V2-PSA-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Reactor and conversion energy balance", "",
        calc_block("Reactor energy balance (reference)",
                   "P_thermal = P_electric / eta ; P_waste = P_thermal - P_electric ; P_net = P_electric - P_aux",
                   "P_th = 800 kWth, eta = 0.25, P_aux = 19.3 kWe",
                   "P_e = 200.0 kWe, waste = 600.0 kWth, net available = 180.7 kWe, EP allocated = 170.0 kWe, spare = 10.7 kWe",
                   "A-004, A-005; constant auxiliaries", "0-D balance; no neutronics or Brayton off-design",
                   "Low (inputs) / Medium (algebra)", "Physics/reactor_power.py -> Physics/results/reactor_power.json"),
        "### Efficiency sensitivity (800 kWth)", "",
        "| eta | Gross electric (kWe) | Waste heat (kWth) | Net available (kWe) | EP used (kWe) | Spare (kWe) |", "|---|---|---|---|---|---|",
    ]
    for r in RP["efficiency_sensitivity"]:
        lines.append("| %.2f | %.1f | %.0f | %.1f | %.1f | %.1f |" % (r["eta"], r["P_electric_gross_kwe"],
                     r["P_waste_heat_kwth"], r["P_net_available_kwe"], r["P_ep_allocated_kwe"], r["P_spare_kwe"]))
    lines += [
        "", "![Reactor power balance](plots/01_reactor_power_balance.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 2. Power budget (reference, 200 kWe gross)", "",
        "| Item | kWe |", "|---|---|",
    ]
    for a in M["power_architecture"]["auxiliaries_kwe"]:
        lines.append("| %s (%s) | %.1f |" % (a["name"], a["id"], a["kwe"]))
    lines += [
        "| **Auxiliaries total** | **%.1f** |" % M["power_architecture"]["auxiliaries_total_kwe"],
        "| EP ion cluster (6 x 20 kWe) | 120.0 |", "| EP Hall cluster (4 x 12.5 kWe) | 50.0 |",
        "| **EP allocation** | **170.0** |", "| **Spare margin** | **%.1f** |" % pb["spare_kwe"],
        "", "Balance check: 200.0 - 19.3 - 170.0 - %.1f = %.3f kWe (closes)." % (pb["spare_kwe"], pb["residual_kwe"]), "",
        "## 3. Solar array and battery", "",
        calc_block("Solar array power",
                   "P = S0 / r^2 * A * eta_cell * packing * degradation * losses * cos(theta)",
                   "A = 96 m2, eta = 0.30, packing = 0.90, losses = 0.95, degradation 2.5%/yr, S0 = 1361 W/m2",
                   "1 AU: 33.5 kWe BOL, 29.3 kWe EOL(5 yr); Jupiter 5.204 AU: 1.24 kWe; Saturn 9.58 AU: 0.365 kWe",
                   "A-021; no shadowing", "Algebraic; no cell thermal or radiation dose model",
                   "Medium (model) / Low (inputs)", "Physics/solar_battery.py"),
        "| Location | r (AU) | Irradiance (W/m2) | BOL (kWe) | EOL 5 yr (kWe) | Fraction of 1 AU |", "|---|---|---|---|---|---|",
    ]
    for row in SB["distance_cases"]:
        lines.append("| %s | %.3f | %.2f | %.3f | %.3f | %.1f%% |" % (row["location"], row["r_au"], row["irradiance_w_m2"],
                     row["power_bol_kwe"], row["power_eol_5y_kwe"], row["fraction_of_1au"] * 100))
    b = SB["battery"]
    lines += [
        "", "| Battery metric | Value |", "|---|---|",
        "| Nominal capacity | %.0f kWh |" % b["nominal_capacity_kwh"],
        "| Usable (DOD %.0f%%) | %.0f kWh |" % (b["depth_of_discharge"] * 100, b["usable_energy_kwh"]),
        "| Delivered (RTE %.2f) | %.0f kWh |" % (b["round_trip_efficiency"], b["delivered_energy_kwh"]),
        "| Mass at %.0f Wh/kg | %.1f kg |" % (b["specific_energy_wh_kg"], b["mass_kg"]),
        "| Critical-load endurance (2.3 kWe) | %.1f h |" % b["critical_endurance_h"],
        "| Emergency reserve 20 kWh | %.1f h |" % b["reserve_endurance_h"],
        "| Max charge power / time | %.0f kW / %.1f h |" % (b["max_charge_power_kw"], b["min_charge_time_h"]),
        "", "![Solar and battery](plots/06_solar_battery.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "![Power flow diagram](plots/14_power_flow_diagram.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 4. Findings and limitations", "",
        "- Power balance closes with 10.7 kWe spare.",
        "- Solar 30 kWe applies at 1 AU only. At Jupiter it is ~1.24 kWe. Do not include solar in outer-planet margin.",
        "- Reactor thermal power, efficiency and auxiliary loads are assumptions (A-004). Neutronics and Brayton off-design were not performed.",
    ]
    write("power_system_analysis.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 6. Thermal Analysis
# ---------------------------------------------------------------------
def thermal_report():
    er = TR["existing_radiator"]
    cl = TR["coolant_loop"]
    lines = [
        "# THERMAL ANALYSIS", "",
        "**Document:** HDSV-V2-THA-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Heat loads (thermal budget)", "",
        "| ID | Heat source | kW | Loop |", "|---|---|---|---|",
    ]
    for h in M["thermal_architecture"]["heat_loads_kw"]:
        lines.append("| %s | %s | %.1f | %s |" % (h["id"], h["name"], h["kw"], h["loop"]))
    tb = BU["thermal_budget"]
    lines += [
        "| | **Main loop total** | **%.1f** | Main radiator loop |" % tb["main_loop_kw"],
        "| | **EP local total** | **%.1f** | Thruster-local |" % tb["ep_local_kw"],
        "| | **Total heat rejected** | **%.1f** | All |" % tb["total_rejected_kw"], "",
        "## 2. Radiator sizing - Stefan-Boltzmann model", "",
        calc_block("Radiator area required",
                   "Q = eps * sigma * A_eff * (T^4 - T_space^4), A_eff = n_sides * view_factor * A_panel",
                   "Q = 617.5 kW, eps = 0.90, view_factor = 0.85, T_space = 3 K, n_sides = 2 or 1",
                   "At 500 K: %.1f m2 (two-sided), %.1f m2 (one-sided); with 20%% margin: %.1f / %.1f m2" %
                   (er["area_required_two_sided_at_Tref_m2"], er["area_required_one_sided_at_Tref_m2"],
                    er["area_required_two_sided_margin20_m2"], er["area_required_one_sided_margin20_m2"]),
                   "A-018; no environmental backload; no fin efficiency term", "Lumped isothermal-surface model; NOT CFD/FE",
                   "Medium", "Physics/thermal_radiator.py -> Physics/results/thermal_radiator.json"),
        "### Temperature assumptions vs existing 260 m2", "",
        "| T (K) | Flux 2-sided (W/m2) | Flux 1-sided (W/m2) | Area 2-sided (m2) | Area 1-sided (m2) | Sufficient 2-sided (with 20% margin) | Sufficient 1-sided (with 20% margin) |", "|---|---|---|---|---|---|---|",
    ]
    for c in TR["temperature_sizing"]:
        lines.append("| %.0f | %.1f | %.1f | %.1f | %.1f | %s (%s) | %s (%s) |" % (
            c["T_k"], c["flux_two_sided_w_m2"], c["flux_one_sided_w_m2"], c["area_two_sided_m2"],
            c["area_one_sided_m2"], c["sufficient_two_sided"], c["sufficient_two_sided_margin20"],
            c["sufficient_one_sided"], c["sufficient_one_sided_margin20"]))
    lines += [
        "", "### Existing radiator performance", "",
        "| Metric | Two-sided | One-sided |", "|---|---|---|",
        "| Capacity at 500 K (kW) | %.0f | %.0f |" % (er["capacity_two_sided_kw"], er["capacity_one_sided_kw"]),
        "| Margin over 617.5 kW | %.2fx | %.2fx |" % (er["margin_two_sided"], er["margin_one_sided"]),
        "| Equilibrium T for 617.5 kW (K) | %.1f | %.1f |" % (er["equilibrium_T_two_sided_k"], er["equilibrium_T_one_sided_k"]),
        "| Area required at 500 K with 20%% margin (m2) | %.1f | %.1f |" % (er["area_required_two_sided_margin20_m2"], er["area_required_one_sided_margin20_m2"]),
        "| Meets 260 m2? (with 20%% margin) | %s | %s |" % (er["sufficient_two_sided_at_Tref"], er["sufficient_one_sided_at_Tref"]), "",
        "## 3. Coolant transport and wing temperature distribution", "",
        calc_block("Coolant loop transport",
                   "Q = mdot * cp * dT_coolant",
                   "Q = 617.5 kW, mdot = 2.2 kg/s, cp = 2400 J/(kg K) (placeholder coolant), T_mean = 500 K",
                   "dT = %.1f K, T_in = %.1f K, T_out = %.1f K" % (cl["deltaT_k"], cl["T_in_k"], cl["T_out_k"]),
                   "A-026; constant cp", "No two-phase or property variation; inlet temperature warning raised",
                   "Low", "Physics/thermal_radiator.py"),
        "First-order wing distribution (12 panels per wing, series flow): heat per panel %.2f kW, coolant drop per panel %.2f K, panel mean temperature %.1f K (root) to %.1f K (tip)." %
        (TR["wing_temperature_distribution"]["heat_per_panel_kw"], TR["wing_temperature_distribution"]["coolant_drop_per_panel_k"],
         TR["wing_temperature_distribution"]["panel_mean_temperatures_k"][0], TR["wing_temperature_distribution"]["panel_mean_temperatures_k"][-1]), "",
        "![Radiator sizing](plots/02_radiator_sizing.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "![Temperature distribution](plots/03_radiator_temperature_distribution.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "![Thermal flow diagram](plots/15_thermal_flow_diagram.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 4. Conclusion", "",
        "- The existing 260 m2 is sufficient at 500 K if both faces radiate (2.28x margin) and is marginal if one face is effective (1.14x, below the 20% margin policy of 273 m2).",
        "- At 400 K the load requires 278 m2 two-sided, so the existing area would be insufficient at that lower rejection temperature.",
        "- The 620 K coolant inlet assumption is not consistent with a 500 K radiator surface; the loop inlet must be lowered or the rejection temperature raised.",
        "- EP waste heat (64.5 kW) is rejected locally and is not part of the 617.5 kW main loop.",
        "- All results are first-order lumped estimates. CFD and detailed FE thermal analyses were **not performed**.",
    ]
    write("thermal_analysis.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 7. Propulsion Performance Report
# ---------------------------------------------------------------------
def propulsion_report():
    r = EP["reference"]
    n = NTP["reference_case"]
    lines = [
        "# PROPULSION PERFORMANCE REPORT", "",
        "**Document:** HDSV-V2-PPR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Electric propulsion cluster", "",
        calc_block("EP thrust and mass flow",
                   "F = 2 * eta * P / v_e ; v_e = Isp * g0 ; mdot = F / v_e",
                   "Ion: 6 x 20 kWe, eta 0.65, Isp 3000 s. Hall: 4 x 12.5 kWe, eta 0.55, Isp 1800 s",
                   "Ion %.3f N each (%.2f N total), Hall %.3f N each (%.2f N total); total F = %.3f N; mdot = %.3e kg/s (%.2f kg/day)" %
                   (r["cluster"][0]["thrust_each_N"], r["cluster"][0]["thrust_total_N"], r["cluster"][1]["thrust_each_N"],
                    r["cluster"][1]["thrust_total_N"], r["total_thrust_N"], r["total_mdot_kg_s"], r["total_mdot_kg_per_day"]),
                   "A-014, A-015, A-024; constant full power", "Generic thruster model; no PPU loss, plume divergence or lifetime",
                   "Low (inputs) / High (algebra)", "Physics/electric_propulsion.py"),
        calc_block("EP delta-v and burn duration",
                   "dv = v_e_eff * ln(m0 / mf) ; t_burn = m_prop / mdot",
                   "m0 = %.1f kg, m_prop = %.0f kg, v_e_eff = %.0f m/s (Isp_eff %.0f s)" % (r["wet_mass_kg"], r["propellant_kg"], r["effective_ve_m_s"], r["effective_Isp_s"]),
                   "Burn %.1f days, total impulse %.3e N s, dv = %.1f m/s" % (r["burn_duration_days"], r["total_impulse_Ns"], r["delta_v_m_s"]),
                   "Rocket equation; constant thrust", "Not an impulsive burn or trajectory (see mission analysis)",
                   "Low (inputs) / High (algebra)", "Physics/electric_propulsion.py"),
        "### Single-technology comparison at the same power", "",
        "| P (kWe) | Ion thrust (N) | Ion mdot (kg/s) | Hall thrust (N) | Hall mdot (kg/s) | Ion dv 8 t (m/s) | Hall dv 8 t (m/s) |", "|---|---|---|---|---|---|---|",
    ]
    for row in EP["single_technology_vs_power"]:
        lines.append("| %.0f | %.3f | %.3e | %.3f | %.3e | %.0f | %.0f |" % (
            row["P_kwe"], row["ion_thrust_N"], row["ion_mdot_kg_s"], row["hall_thrust_N"],
            row["hall_mdot_kg_s"], row["ion_dv_8t_m_s"], row["hall_dv_8t_m_s"]))
    lines += [
        "", "### Specific-impulse sensitivity (170 kWe, eta = 0.60)", "",
        "| Isp (s) | ve (m/s) | Thrust (N) | mdot (kg/day) | Burn (days) | dv (m/s) | Impulse (N s) |", "|---|---|---|---|---|---|---|",
    ]
    for row in EP["isp_sensitivity"]:
        lines.append("| %.0f | %.0f | %.3f | %.2f | %.1f | %.0f | %.3e |" % (
            row["Isp_s"], row["ve_m_s"], row["thrust_N"], row["mdot_kg_per_day"],
            row["burn_days"], row["delta_v_m_s"], row["impulse_Ns"]))
    lines += [
        "", "![EP performance](plots/04_ep_performance.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 2. Optional nuclear thermal propulsion (separate configuration)", "",
        calc_block("NTP idealised performance",
                   "F = mdot * v_e ; Isp = F / (mdot * g0) ; dv = v_e * ln(m0 / mf)",
                   "F = 10 kN, Isp = 900 s, LH2 7.24 m3 x 70.8 kg/m3 = %.1f kg, module 2500 kg, separate stack %.1f kg" % (n["propellant_kg"], n["stack_wet_mass_kg"]),
                   "mdot %.3f kg/s, burn %.1f s, impulse %.3e N s, dv %.1f m/s, jet power %.1f MW" %
                   (n["mdot_kg_s"], n["burn_duration_s"], n["total_impulse_Ns"], n["delta_v_m_s"], n["jet_power_MW"]),
                   "A-016; separate module excluded from primary mass", "Not combined with EP; no reactor internals, fuel geometry or startup procedures",
                   "Low", "Physics/ntp_propulsion.py"),
        "| Thrust (kN) | Isp (s) | mdot (kg/s) | Burn (s) | dv (m/s) | Jet power (MW) |", "|---|---|---|---|---|---|",
    ]
    for c in NTP["sensitivity"]:
        lines.append("| %.0f | %.0f | %.3f | %.1f | %.1f | %.1f |" % (
            c["thrust_kN"], c["Isp_s"], c["mdot_kg_s"], c["burn_duration_s"], c["delta_v_m_s"], c["jet_power_MW"]))
    lines += [
        "", "The 7.24 m3 tank holds only ~513 kg of LH2, so the optional module gives only ~237 m/s by itself. It is an architecture demonstrator, not a sized NTP stage.",
        "", "![NTP performance](plots/05_ntp_performance.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 3. Limitations", "",
        "- Thruster efficiency and Isp are generic assumptions; no qualified thruster data sheet is represented.",
        "- NTP performance is idealised and separate; it must not be added to the EP thrust model.",
    ]
    write("propulsion_performance_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 8. Mass Budget Report
# ---------------------------------------------------------------------
def mass_report():
    mb = BU["mass_budget"]
    lines = [
        "# MASS BUDGET REPORT", "",
        "**Document:** HDSV-V2-MBR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Budget summary", "",
        "| Item | Value |", "|---|---|",
        "| Dry mass (components) | %.2f kg |" % mb["recorded_dry_kg"],
        "| Dry mass margin (20%%) | %.2f kg |" % mb["margin_kg"],
        "| Xenon propellant (4 tanks) | %.2f kg |" % mb["propellant_kg"],
        "| **Wet mass** | **%.2f kg (%.2f t)** |" % (mb["wet_mass_kg"], mb["wet_mass_t"]),
        "| Reference range | 20-50 t |", "| Within range? | %s (%.0f%% of range) |" % (mb["within_range"], mb["position_in_range"] * 100),
        "| Dry mass fraction / propellant fraction | %.1f%% / %.1f%% |" % (mb["dry_mass_fraction"] * 100, mb["propellant_fraction"] * 100),
        "| Optional NTP module (excluded) | %.0f kg |" % mb["optional_ntp_excluded_kg"],
        "| Closure delta | %.3f kg |" % mb["closure_delta_kg"], "",
        "## 2. Component mass budget", "",
        "| ID | Component | Subsystem | Qty | Unit (kg) | Total (kg) | Basis | Confidence |", "|---|---|---|---|---|---|---|---|",
    ]
    with open(os.path.join(CFG, "component_mass_budget.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["id"] in ("MARGIN", "GEN-01", "TOTAL"):
                continue
            lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r["id"], r["name"], r["subsystem"], r["qty"], r["unit_mass_kg"], r["total_mass_kg"],
                r["mass_source"], r["confidence"]))
    lines += [
        "| | Dry margin 20%% | Margin | 1 | %.2f | %.2f | A-023 | Medium |" % (mb["margin_kg"], mb["margin_kg"]),
        "| GEN-01 | Xenon propellant | Electric propulsion | 1 | 8000.0 | 8000.0 | A-024 | Low |",
        "| | **WET MASS** | | | | **%.2f** | Sum | |" % mb["wet_mass_kg"], "",
        "## 3. Centre of mass and inertia (point-mass model)", "",
        "| Metric | Value |", "|---|---|",
        "| Included mass | %.2f kg |" % BU["centre_of_mass"]["total_included_mass_kg"],
        "| CoM x, y, z | %.2f, %.2f, %.2f m |" % tuple(BU["centre_of_mass"]["com_m"]),
        "| Inertia diagonal Ixx, Iyy, Izz | %.0f, %.0f, %.0f kg m2 |" % tuple(BU["centre_of_mass"]["inertia_principal_diag_kg_m2"]),
        "", "The CoM is at x = +%.2f m (reactor side) because the reactor, shield, power conversion, radiators and propellant are all at +X. This must be considered for thrust vector alignment through the CoM." % BU["centre_of_mass"]["com_m"][0], "",
        "![Mass distribution and CoM](plots/08_mass_distribution_com.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "![Budgets](plots/07_mass_power_thermal_budgets.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 4. Reconciliation and uncertainty", "",
        "- The wet mass (24.30 t) is inside the 20-50 t reference range (14% of the range).",
        "- Component confidence counts: %s." % json.dumps(BU["component_confidence_counts"]),
        "- Mass classes: %s." % json.dumps(BU["mass_class_counts"]),
        "- Most component masses are Low-confidence assumptions. A 20% dry margin is carried (A-023).",
        "- Reconciliation is a bookkeeping closure, not a validated mass properties analysis.",
    ]
    write("mass_budget_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 9. Structural Analysis Report
# ---------------------------------------------------------------------
def structural_report():
    fe = FE
    lines = [
        "# STRUCTURAL ANALYSIS REPORT", "",
        "**Document:** HDSV-V2-SAR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Method", "",
        "- **Solver:** in-house 3-D pin-jointed bar-element direct stiffness method (NumPy). CalculiX/Abaqus/ANSYS are not installed on this machine; this is the documented lower-fidelity alternative.",
        "- **Model:** 76 nodes, 220 bar elements (%s), 228 DOF, 12 fixed DOF at station 0 (x = -22 m)." % json.dumps(fe["mesh"]["element_types"]),
        "- **Material:** CFRP tube, E = 70 GPa, density 1600 kg/m3, conceptual allowable 250 MPa (ASSUMPTION).",
        "- **Sections:** longeron 1.2e-3 m2, frame 4.0e-4 m2, diagonal 3.0e-4 m2.",
        "- **Load cases:** (A) 1.0 g axial compression at +X tip; (B) 0.2 g lateral (+Z) at +X tip. Applied load = wet mass x g.",
        "", calc_block("Truss mass from FE geometry",
                   "m = sum(rho * A_i * L_i) + 90 kg fittings",
                   "rho = 1600 kg/m3, element areas above, 18 bays x 2.444 m",
                   "%.1f kg from geometry; 650 kg with fittings (matches A-009)" % fe["mesh"]["truss_mass_from_geometry_kg"],
                   "A-009, A-017", "No joint mass detail", "Medium", "Physics/structural_fe.py"),
        "## 2. Results", "",
        "| Load case | Total load (kN) | Max displacement (mm) | Max compression (MPa) | Max tension (MPa) | Allowable (MPa) | Status |", "|---|---|---|---|---|---|---|",
    ]
    for name, r in fe["load_cases"].items():
        lines.append("| %s | %.1f | %.2f | %.2f | %.2f | %.0f | %s |" % (
            name, r["total_load_N"] / 1000.0, r["max_displacement_mm"], r["max_compressive_stress_MPa"],
            r["max_tensile_stress_MPa"], r["allowable_stress_MPa"],
            fe["design_assessment"]["axial_1g" if name == "axial_1g" else "lateral_0p2g"]["status"]))
    bc = fe["buckling_check"]
    lines += [
        "", "## 3. Buckling check (longeron bay)", "",
        "| Item | Value |", "|---|---|",
        "| Element | %s |" % bc["element"],
        "| Length / E / I | %.2f m / %.0f GPa / %.3fe-6 m4 |" % (bc["length_m"], bc["E_GPa"], bc["I_m4"] * 1e6),
        "| Euler critical load | %.1f kN |" % bc["euler_critical_load_kN"],
        "| Max longeron compression (1 g) | %.2f kN |" % bc["max_longeron_compression_kN"],
        "| Buckling margin | %.2f |" % bc["buckling_margin"], "",
        "## 4. Thermal expansion (free, uniform 100 K)", "",
        "| Material | alpha (1/K) | Expansion over 44 m (mm) |", "|---|---|---|",
        "| CFRP | 0.5e-6 | %.1f |" % fe["thermal_expansion"]["cfrp_axial_expansion_mm"],
        "| Aluminium | 22e-6 | %.1f |" % fe["thermal_expansion"]["aluminium_expansion_mm"], "",
        "## 5. Assessment", "",
    ]
    for f in ("- **Axial 1 g:** PASS at 49.7 MPa with buckling margin 3.55 and 31.2 mm tip deflection.",
              "- **Lateral 0.2 g:** FAIL. Peak stress 397 MPa exceeds the conceptual 250 MPa allowable and tip deflection is 3.49 m. Action: limit lateral manoeuvre load to <= 0.1 g, or add bending stiffness / launch restraints.",
              "- FE axial deflection agrees with the analytic bar solution F L / (4 A E) within 0.2% (see validation test).",
              "- Deployment load is a first-order hinge-root moment estimate only; hinge hardware is not sized."):
        lines.append(f)
    lines += [
        "", "![Truss FE results](plots/09_truss_fe_results.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "![Load path](plots/16_structural_load_path.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 6. Limitations", "",
        "- Pin-jointed bar idealisation: no beam bending stiffness, no joint eccentricity, no bolt/weld detail stress.",
        "- No modal, dynamic, fatigue or buckling eigenvalue analysis was performed.",
        "- Material properties and allowables are assumptions; no test data or knock-down factors.",
    ]
    write("structural_analysis_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 10. Mission Analysis Report
# ---------------------------------------------------------------------
def mission_report():
    r = MS["results"]
    lines = [
        "# MISSION ANALYSIS REPORT", "",
        "**Document:** HDSV-V2-MAR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Model", "",
        "Planar heliocentric two-body motion with constant tangential prograde electric thrust, integrated with scipy `solve_ivp` DOP853 (rtol 1e-9). Initial orbit: circular at 1 AU. No planetary gravity assists. Ephemeris/SPICE and Tudat are not installed; this is the documented lower-fidelity alternative.", "",
        calc_block("Low-thrust spiral integration",
                   "dr/dt = vr ; dvr/dt = vt^2/r - mu/r^2 ; dvt/dt = -vr*vt/r + F/m ; dm/dt = -mdot",
                   "F = %.3f N, mdot = %.3e kg/s, m0 = %.1f kg, Xe = %.0f kg, duration 5 years" %
                   (EP["reference"]["total_thrust_N"], EP["reference"]["total_mdot_kg_s"], r["markers"]["0.5_yr"]["mass_kg"] + 5629.7, 8000.0),
                   "Burn %.1f days, dv %.1f m/s, r(0.5 yr) %.2f AU, r(1 yr) %.2f AU, r(5 yr) %.2f AU; crosses Mars at %.1f days and 2.77 AU at %.1f days; Jupiter not reached" %
                   (r["burn_duration_days"], r["delta_v_total_m_s"], r["distance_at_0p5yr_au"], r["distance_at_1yr_au"],
                    r["distance_at_5yr_au"], r["crossing_times_days"]["Mars_1.524AU"], r["crossing_times_days"]["Ceres_2.77AU"]),
                   "A-019, A-024; tangential thrust; constant reactor power", "No ephemerides, no capture, no steering optimisation",
                   "Medium (numerical) / Low (assumptions)", "Simulation/mission_simulation.py"),
        "## 2. Time markers", "",
        "| Time | r (AU) | Orbital velocity (km/s) | Mass (kg) | Propellant used (kg) | Cumulative dv (m/s) |", "|---|---|---|---|---|---|",
    ]
    for k, m in r["markers"].items():
        lines.append("| %s | %.3f | %.2f | %.1f | %.1f | %.1f |" % (k, m["r_au"], m["v_orb_km_s"], m["mass_kg"],
                     m["propellant_used_kg"], m["cumulative_dv_m_s"]))
    ed = r["edelbaum_reference"]
    lines += [
        "", "## 3. Reach assessment", "",
        "| Metric | Value |", "|---|---|",
        "| Delta-v available (8 t Xe, ve_eff %.0f m/s) | %.1f m/s |" % (EP["reference"]["effective_ve_m_s"], r["delta_v_total_m_s"]),
        "| Edelbaum circular spiral 1 AU -> Jupiter | %.0f m/s |" % ed["dv_spiral_1au_to_jupiter_m_s"],
        "| Edelbaum circular spiral 1 AU -> Saturn | %.0f m/s |" % ed["dv_spiral_1au_to_saturn_m_s"],
        "| Xenon needed for Jupiter spiral at current ve_eff | %.0f kg |" % ed["propellant_needed_for_jupiter_spiral_kg"],
        "| Equivalent circular radius from available dv | %.2f AU |" % r["equivalent_circular_radius_from_dv_au"],
        "| Distance at 5 years (simulated) | %.2f AU |" % r["distance_at_5yr_au"], "",
        "The baseline vehicle (24.30 t wet, 8 t Xe, 170 kWe EP, Isp_eff 2406 s) can reach Mars and the main asteroid belt region in the idealised spiral, but **cannot reach Jupiter**. Reaching Jupiter in this model needs about 12.3 t of Xenon (tank volume or storage density growth) or a higher effective exhaust velocity, or a different architecture such as gravity assists. Mission feasibility is **not** claimed.", "",
        "![Mission distance and velocity](plots/10_mission_distance_velocity.png)".replace("plots/", "../Engineering_Analysis/plots/"),
        "![Mission thrust and mass](plots/11_mission_thrust_mass.png)".replace("plots/", "../Engineering_Analysis/plots/"),
        "![Mission delta-v and power](plots/12_mission_delta_v_power.png)".replace("plots/", "../Engineering_Analysis/plots/"),
        "![Power vs distance](plots/13_power_vs_distance.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
        "## 4. Data", "",
        "Time series: `Simulation/results/mission_timeseries.csv` (2000 rows, 14 columns). Results JSON: `Physics/results/mission_simulation.json`.",
    ]
    write("mission_analysis_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 11. Assumptions Register
# ---------------------------------------------------------------------
def assumptions_doc():
    lines = [
        "# ENGINEERING ASSUMPTIONS REGISTER", "",
        "**Document:** HDSV-V2-EAR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "Source of truth: `Configuration/engineering_assumptions.json` (%d assumptions)." % len(ASM["assumptions"]), "",
        "| ID | Category | Source | Confidence | Value | Unit | Assumption | Validation method |", "|---|---|---|---|---|---|---|---|",
    ]
    for a in ASM["assumptions"]:
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            a["id"], a["category"], a["source"], a["confidence"], a["value"], a["unit"], a["text"], a["validation"]))
    lines += ["", "## Confidence policy", "",
              "- **High:** requirement or value taken directly from the reference article / given configuration.",
              "- **Medium:** typical literature range or a computed value from working code with clear inputs.",
              "- **Low:** conceptual estimate with no vendor or test data. Must be replaced before any real design decision.", ""]
    write("engineering_assumptions_register.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 12. Verification and Validation Report
# ---------------------------------------------------------------------
def vv_report():
    lines = [
        "# VERIFICATION AND VALIDATION REPORT", "",
        "**Document:** HDSV-V2-VVR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Summary", "",
        "| PASS | FAIL | ERROR | SKIP | NOT PERFORMED | Overall |", "|---|---|---|---|---|---|",
        "| %d | %d | %d | %d | %d | **%s** |" % (DASH["summary"]["PASS"], DASH["summary"]["FAIL"],
                                                 DASH["summary"]["ERROR"], DASH["summary"]["SKIP"],
                                                 DASH["summary"]["NOT_PERFORMED"], DASH["overall"]), "",
        "Run command: `python3 Tests/run_validation.py` (%.1f s, %s)." % (DASH["duration_s"], DASH["generated_at"]), "",
        "## 2. Automated checks by category", "",
    ]
    for cat, note in DASH["categories"].items():
        lines += ["### %s" % cat, "", note, "", "| Test | Status | Detail |", "|---|---|---|"]
        for t in DASH["tests"]:
            if t["category"] == cat:
                msg = (t["message"] or "").replace("|", "/").replace("\n", " ")[:160]
                lines.append("| %s | %s | %s |" % (t["test"].split(".")[-1], t["status"], msg))
        lines.append("")
    lines += ["## 3. Analyses NOT performed (documented limitations)", "",
              "| Analysis | Why not performed |", "|---|---|"]
    for n in DASH["not_performed"]:
        lines.append("| %s | %s |" % (n["item"], n["reason"]))
    lines += ["", "![Validation dashboard](plots/00_validation_dashboard.png)".replace("plots/", "../Engineering_Analysis/plots/"), "",
              "## 4. Interpretation", "",
              "- PASS means the automated check ran and its numerical or file assertion held. It does not mean the design is flight qualified.",
              "- Warning-level engineering findings from the analysis (radiator one-sided margin, lateral truss load case, solar at outer planets, coolant inlet temperature, NTP mass exclusion, mission reach) are recorded in the budgets and reports, not hidden.",
              "- External FEA, CFD, neutronics, radiation transport and ephemeris tools were unavailable; lower-fidelity alternatives are documented in each report.", ""]
    write("verification_and_validation_report.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 13. Interface Control Document
# ---------------------------------------------------------------------
def icd():
    lines = [
        "# INTERFACE CONTROL DOCUMENT (ICD)", "",
        "**Document:** HDSV-V2-ICD-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "Source: `Configuration/subsystem_interfaces.json`. All interfaces are conceptual.", "",
        "## 1. Electrical interfaces", "",
        "| ID | From | To | Type | Power (kWe) | Voltage (Vdc) | Cables | Connector | Status |", "|---|---|---|---|---|---|---|---|---|",
    ]
    for e in IFC["electrical"]:
        lines.append("| %s | %s | %s | %s | %.1f | %s | %d | %s | %s |" % (
            e["id"], e["from_component"], e["to_component"], e["type"], e["power_kwe"],
            e["voltage_vdc"] if e["voltage_vdc"] is not None else "-", e["cables"], e["connectors"], e["status"]))
    lines += ["", "## 2. Mechanical interfaces", "",
              "| ID | A | B | Type | Location (m) | Fasteners | Status |", "|---|---|---|---|---|---|---|"]
    for m in IFC["mechanical"]:
        lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (m["id"], m["a"], m["b"], m["type"], m["location_m"], m["fasteners"], m["status"]))
    lines += ["", "## 3. Fluid interfaces", "",
              "| ID | Loop | Fluid | From | To | Temperatures / flow | Status |", "|---|---|---|---|---|---|---|"]
    for f in IFC["fluid"]:
        extra = []
        if "temp_hot_k" in f:
            extra.append("%.0f / %.0f K" % (f["temp_hot_k"], f["temp_cold_k"]))
        if "flow_kg_s" in f:
            extra.append("%.1f kg/s" % f["flow_kg_s"])
        if "mass_kg" in f:
            extra.append("%.1f kg" % f["mass_kg"])
        if "flow_note" in f:
            extra.append(f["flow_note"])
        if "pressure_note" in f:
            extra.append(f["pressure_note"])
        lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (f["id"], f["loop"], f["fluid"], f["from_component"],
                     f["to_component"], "; ".join(extra), f["status"]))
    lines += ["", "## 4. Interface rules", "",
              "- Bus voltage window 600-1000 Vdc (800 Vdc reference, A-025).",
              "- Secondary loop reference: 620 K supply / 500 K return (FI-02), 2.2 kg/s. Coolant inlet temperature warning applies (see thermal report).",
              "- Optional NTP module uses a separate interface (MI-12); it is not combined with EP-01.", ""]
    write("interface_control_document.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 14. Bill of Materials
# ---------------------------------------------------------------------
def bom():
    lines = [
        "# BILL OF MATERIALS (BOM)", "",
        "**Document:** HDSV-V2-BOM-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "## 1. Primary vehicle components (from master database)", "",
        "| ID | Name | Qty | Mass (kg) | Material | Data status |", "|---|---|---|---|---|---|",
    ]
    for c in M["components"]:
        if c["subsystem"] == "Optional NTP":
            continue
        lines.append("| %s | %s | %d | %.1f | %s | %s |" % (c["id"], c["name"], c["qty"], c["mass_kg"],
                     c["material"], c["confidence"]))
    lines += [
        "| MARGIN | Dry mass margin 20%% | - | %.1f | - | Medium |" % M["mass_budget"]["margin_kg"],
        "| GEN-01 | Xenon propellant load | - | 8000.0 | Xenon | Low |",
        "| | **TOTAL WET MASS** | | **%.1f** | | |" % M["mass_budget"]["wet_mass_kg"],
        "", "## 2. Optional NTP module (separate, excluded from wet mass)", "",
        "| ID | Name | Mass (kg) | Status |", "|---|---|---|---|",
        "| NTP-01 | Optional Nuclear Thermal Propulsion Module | 2500.0 | CONCEPTUAL / OPTIONAL |",
        "| - | LH2 propellant (7.24 m3) | 512.6 | ASSUMPTION A-016 |", "",
        "## 3. Detailed printable / OpenSCAD component library", "",
        "| Part | File | Export |", "|---|---|---|",
    ]
    parts = ["truss_joint", "structural_bracket", "equipment_plate", "radiator_hinge",
             "radiator_panel_frame", "pipe_fitting", "cable_bracket", "tank_saddle",
             "thruster_mount", "antenna_mount", "equipment_housing", "access_panel", "electrical_box"]
    for p in parts:
        lines.append("| %s | OpenSCAD/engineering_components.scad (module `%s`) | Detailed_Components/STL/v2_%s.stl |" % (p, p, p))
    lines += ["", "## 4. Component register (geometry IDs)", "",
              "| ID | Name | Collection | Position (m) |", "|---|---|---|---|"]
    for c in REG["components"]:
        lines.append("| %s | %s | %s | %s |" % (c["id"], c["name"], c["collection"], c["position_m"]))
    write("bill_of_materials.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 15. Risk Register
# ---------------------------------------------------------------------
def risk():
    risks = [
        ("R-01", "Mass growth from low-confidence component masses", "High", "High", "20% dry margin; update database with vendor data; re-run budgets.py", "Open"),
        ("R-02", "Mission cannot reach Jupiter with 8 t Xe", "High", "High", "Need ~12.3 t Xe for Edelbaum spiral, higher Isp, or gravity assist; re-open propellant architecture", "Open - WARNING"),
        ("R-03", "Radiator one-sided radiation margin only 1.14x", "Medium", "High", "Confirm two-sided view factor; add 13 m2 area or reduce heat load; thermal vacuum test data required", "Open - WARNING"),
        ("R-04", "Lateral truss stiffness below 0.2 g load case", "Medium", "High", "Limit manoeuvre lateral load <= 0.1 g; add bending stiffness or launch restraints; detailed beam FE", "Open - WARNING"),
        ("R-05", "Reactor thermal power and efficiency unvalidated", "High", "High", "Specialist Brayton/reactor study; replace A-004/A-005", "Open"),
        ("R-06", "Neutronics / shielding not analysed", "High", "High", "Radiation transport analysis and qualified data; shield mass may grow beyond 1800 kg", "Not performed"),
        ("R-07", "Xenon storage density 1130 kg/m3 assumption", "Medium", "Medium", "Tank pressure/temperature design; COPV qualification", "Open"),
        ("R-08", "Coolant inlet 620 K vs 500 K radiator surface inconsistency", "Medium", "Medium", "Lower loop inlet temperature or raise rejection temperature; recalculate radiator area", "Open - WARNING"),
        ("R-09", "Thruster efficiency/Isp not tied to a qualified product", "Medium", "Medium", "Select actual thruster data sheet; update A-014", "Open"),
        ("R-10", "No detailed FEA / CFD / modal / fatigue analysis", "High", "Medium", "Install CalculiX/Abaqus and CFD; run detailed models", "Accepted limitation"),
        ("R-11", "Optional NTP mass not in primary budget", "Medium", "Medium", "Keep configurations separate; re-budget if NTP is selected", "Open - WARNING"),
        ("R-12", "Solar contribution invalid beyond inner solar system", "Medium", "Medium", "Use reactor-only power budget for outer planets; design mission around ~1-2 AU or nuclear only", "Mitigated by analysis"),
        ("R-13", "No physical hardware or test data", "High", "High", "Conceptual desk study only; no flight claim", "Accepted limitation"),
    ]
    lines = [
        "# RISK REGISTER", "",
        "**Document:** HDSV-V2-RR-001  **Version:** 2.0  **Date:** " + DATE, "", DISCLAIMER, "",
        "| ID | Risk | Likelihood | Impact | Mitigation / action | Status |", "|---|---|---|---|---|---|",
    ]
    for r in risks:
        lines.append("| %s | %s | %s | %s | %s | %s |" % r)
    lines += ["", "Risk scoring is qualitative (High / Medium / Low) and is not a probabilistic risk analysis.", ""]
    write("risk_register.md", "\n".join(lines))


# ---------------------------------------------------------------------
# 16. Design Review Presentation (HTML)
# ---------------------------------------------------------------------
def design_review():
    r = MS["results"]
    er = TR["existing_radiator"]
    slides = [
        ("Hybrid Nuclear-Solar Deep Space Vehicle", "V2 Design Review - conceptual engineering demonstrator<br>%s" % DATE,
         "Project V2: physics, mechanical detail, simulation, validation.<br>Reference architecture: KodeCharya (Medium article)."),
        ("What changed from V1", "V1: 717 visual mesh objects.<br>V2: 3,060 meshes; 2,343 functional detail objects (LOD 2/3).<br>Added: master database, 8 physics/simulation models, 18 plots, 11 new renders, 13 printable parts, 16 documents, 33 tests.",
         "<img src='../Renders/v2/v2_hero.png'>"),
        ("Master engineering database", "21 components with mass, CoM, material, temperature window, power, heat, interfaces, source and confidence.<br>26 labelled assumptions (High/Medium/Low).<br>Wet mass %.2f t (dry %.2f t + 20%% margin + 8 t Xe)." % (BU["mass_budget"]["wet_mass_t"], BU["mass_budget"]["recorded_dry_kg"] / 1000.0),
         "Wet mass is inside the 20-50 t reference range (14%).<br>Most component masses remain low-confidence assumptions."),
        ("Power system", "Reactor 800 kWth -> 200 kWe at 25% efficiency.<br>Auxiliaries 19.3 kWe; EP 170 kWe; spare 10.7 kWe.<br>Power balance closes exactly.<br>Solar: 33.5 kWe BOL at 1 AU, 1.24 kWe at Jupiter.",
         "<img src='../Engineering_Analysis/plots/14_power_flow_diagram.png'>"),
        ("Thermal: radiator sizing", "Main loop %.1f kW; Q = eps sigma A (T^4 - T_space^4).<br>At 500 K: %.1f m2 two-sided, %.1f m2 one-sided required.<br>Existing 260 m2: %.2fx margin two-sided, %.2fx one-sided.<br>Equilibrium T: %.1f K (two-sided)." % (BU["thermal_budget"]["main_loop_kw"], er["area_required_two_sided_at_Tref_m2"], er["area_required_one_sided_at_Tref_m2"], er["margin_two_sided"], er["margin_one_sided"], er["equilibrium_T_two_sided_k"]),
         "<img src='../Engineering_Analysis/plots/02_radiator_sizing.png'>"),
        ("Electric propulsion", "6 ion (20 kWe, Isp 3000 s) + 4 Hall (12.5 kWe, Isp 1800 s).<br>Thrust %.2f N; mdot %.2f kg/day; Isp_eff %.0f s.<br>Burn %.1f days; delta-v %.1f m/s with 8 t Xe." % (EP["reference"]["total_thrust_N"], EP["reference"]["total_mdot_kg_per_day"], EP["reference"]["effective_Isp_s"], EP["reference"]["burn_duration_days"], EP["reference"]["delta_v_m_s"]),
         "<img src='../Engineering_Analysis/plots/04_ep_performance.png'>"),
        ("Structural analysis", "Bar-element FE: 76 nodes, 220 elements, truss mass %.1f kg.<br>Axial 1 g: 49.7 MPa PASS; buckling margin %.2f; tip deflection 31.2 mm.<br>Lateral 0.2 g: 397 MPa FAIL -> limit to <= 0.1 g or stiffen." % (FE["mesh"]["truss_mass_from_geometry_kg"], FE["buckling_check"]["buckling_margin"]),
         "<img src='../Engineering_Analysis/plots/09_truss_fe_results.png'>"),
        ("Mission analysis", "Planar heliocentric spiral from 1 AU, tangential thrust, 8 t Xe.<br>Reaches 2.50 AU at 5 years; crosses Mars at 214.5 days.<br>Jupiter (5.204 AU) NOT reached: needs ~12.3 t Xe at current ve_eff.<br>Mission feasibility not claimed.",
         "<img src='../Engineering_Analysis/plots/10_mission_distance_velocity.png'>"),
        ("Mechanical detail (LOD 2/3)", "Radiator headers, 72 channels, 96 frame rails, hinge clevises, sensors.<br>Brayton machinery: turbines, compressors, alternators, recuperators, HX.<br>EP: gimbals, magnetic circuits, cathodes, feed plumbing, PPUs.<br>Truss: 76 gussets, bolts, trays, plates, access panels.",
         "<img src='../Renders/v2/v2_reactor_cutaway.png'>"),
        ("OpenSCAD engineering components", "13 parametric parts: truss joint, bracket, plate, hinge, panel frame, pipe fitting, cable bracket, tank saddle, thruster mount, antenna mount, housing, access panel, electrical box.<br>All 13 exported as watertight STLs.",
         "<img src='../Renders/v2/v2_truss_joint.png'>"),
        ("Validation", "%d PASS, %d FAIL, %d ERROR; %d analyses listed NOT PERFORMED.<br>Not performed: neutronics, CFD, certified FEA, radiation transport, SPICE/Tudat, hardware tests." % (DASH["summary"]["PASS"], DASH["summary"]["FAIL"], DASH["summary"]["ERROR"], DASH["summary"]["NOT_PERFORMED"]),
         "<img src='../Engineering_Analysis/plots/00_validation_dashboard.png'>"),
        ("Open warnings and next steps", "1. Mission reach: 8 t Xe reaches 2.50 AU, not Jupiter (~12.3 t Xe needed).<br>2. Radiator one-sided margin 1.14x (< 20% policy).<br>3. Lateral 0.2 g truss case fails; limit to <= 0.1 g or stiffen.<br>4. Coolant inlet 620 K vs 500 K surface inconsistency.<br>5. Replace low-confidence assumptions with vendor/specialist data.",
         "Next: detailed FEA/CFD, radiation transport, qualified thruster/reactor data, optimised trajectory (SPICE/Tudat), larger propellant architecture."),
    ]
    html = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>HDSV V2 Design Review</title>",
            "<style>body{background:#0b1220;color:#e6edf5;font-family:Segoe UI,Arial,sans-serif;margin:0;padding:24px;}",
            ".slide{background:#101a2c;border:1px solid #2a3a52;border-radius:10px;padding:22px 28px;margin:0 auto 22px;max-width:1100px;}",
            "h1{color:#4fd1c5;margin:0 0 8px;} h2{color:#4fd1c5;margin:0 0 12px;} p{line-height:1.55;}",
            "img{max-width:100%;max-height:420px;border-radius:6px;margin-top:12px;display:block;}",
            ".tag{color:#90cdf4;font-size:12px;letter-spacing:1px;text-transform:uppercase;}</style></head><body>"]
    for i, (title, text, extra) in enumerate(slides):
        html.append("<div class='slide'><div class='tag'>SLIDE %d / %d - HDSV V2 DESIGN REVIEW</div><h1>%s</h1>" % (i + 1, len(slides), title))
        html.append("<p>%s</p>" % text)
        if extra.startswith("<img"):
            html.append(extra)
        else:
            html.append("<p style='color:#c9d6e6'>%s</p>" % extra)
        html.append("</div>")
    html.append("</body></html>")
    write("design_review.html", "\n".join(html))


if __name__ == "__main__":
    srd()
    architecture()
    sdd()
    mechanical()
    power_report()
    thermal_report()
    propulsion_report()
    mass_report()
    structural_report()
    mission_report()
    assumptions_doc()
    vv_report()
    icd()
    bom()
    risk()
    design_review()
    print("ALL_DOCS_GENERATED")
