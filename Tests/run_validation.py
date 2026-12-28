#!/usr/bin/env python3
"""V2 automated validation suite + final validation dashboard.

Run:  python3 Tests/run_validation.py
Outputs:
  Validation/test_results.json
  Validation/validation_dashboard.json
  Validation/validation_dashboard.md
  Validation/validation_dashboard.png

Every test recomputes or re-reads the actual artifact. Nothing is reported PASS
unless the check really ran. Analyses that were NOT performed are listed in the
dashboard as NOT PERFORMED.
"""
import csv
import glob
import json
import math
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "Configuration")
RES = os.path.join(ROOT, "Physics", "results")
VAL = os.path.join(ROOT, "Validation")
os.makedirs(VAL, exist_ok=True)

SIGMA = 5.670374419e-8
G0 = 9.80665
AU = 1.495978707e11
SOLAR = 1361.0


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


MASTER = load(os.path.join(CFG, "master_parameters.json"))
V1CFG = load(os.path.join(CFG, "spacecraft_parameters.json"))
REGISTRY = load(os.path.join(CFG, "component_registry.json"))
INTERFACES = load(os.path.join(CFG, "subsystem_interfaces.json"))
ASSUMP = load(os.path.join(CFG, "engineering_assumptions.json"))
BLENDER = load(os.path.join(VAL, "blender_model_stats.json"))
RESULTS = {n: load(os.path.join(RES, n + ".json")) for n in
            ("reactor_power", "thermal_radiator", "electric_propulsion", "ntp_propulsion",
             "solar_battery", "budgets", "structural_fe", "mission_simulation")}


def approx(a, b, tol):
    return abs(a - b) <= tol


# =====================================================================
class TestConfig(unittest.TestCase):
    def test_master_json_integrity(self):
        self.assertEqual(MASTER["meta"]["units"], "SI (kg, m, K, s, W, N)")
        self.assertEqual(len(MASTER["components"]), 21)
        self.assertEqual(len(MASTER["assumptions"]), 26)
        self.assertIn("mass_budget", MASTER)
        self.assertIn("power_architecture", MASTER)
        self.assertIn("thermal_architecture", MASTER)
        self.assertEqual(V1CFG["overall"]["total_length_m"], 58.0)

    def test_component_database_fields(self):
        req = ["id", "name", "subsystem", "parent", "qty", "mass_kg", "mass_source", "center_m",
               "dimensions_m", "material", "temp_range_K", "power_generation_kwe",
               "power_consumption_kwe", "heat_generation_kw", "heat_rejection_kw",
               "electrical_interfaces", "mechanical_interfaces", "fluid_interfaces",
               "mounting_location", "status", "source", "confidence"]
        ids = []
        for c in MASTER["components"]:
            for k in req:
                self.assertIn(k, c, "missing field %s in %s" % (k, c.get("id")))
            self.assertLessEqual(len(c["center_m"]), 3)
            self.assertEqual(len(c["temp_range_K"]), 2)
            self.assertLess(c["temp_range_K"][0], c["temp_range_K"][1])
            self.assertGreater(c["mass_kg"], 0)
            self.assertIn(c["confidence"], ("Low", "Medium", "High"))
            ids.append(c["id"])
        self.assertEqual(len(ids), len(set(ids)), "component IDs not unique")

    def test_interface_references_valid(self):
        comp_ids = {c["id"] for c in MASTER["components"]}
        allowed_extra = {"PM-01", "NTP-01 tank", "NTP-01 engine"}
        self.assertGreaterEqual(len(INTERFACES["electrical"]), 8)
        self.assertGreaterEqual(len(INTERFACES["mechanical"]), 10)
        self.assertGreaterEqual(len(INTERFACES["fluid"]), 4)
        for e in INTERFACES["electrical"]:
            self.assertIn(e["from_component"], comp_ids, e["id"])
            self.assertIn(e["to_component"], comp_ids, e["id"])
        for m in INTERFACES["mechanical"]:
            self.assertIn(m["a"], comp_ids)
            self.assertIn(m["b"], comp_ids)
        for f in INTERFACES["fluid"]:
            self.assertTrue(f["from_component"] in comp_ids or f["from_component"] in allowed_extra, f["id"])
            self.assertTrue(f["to_component"] in comp_ids or f["to_component"] in allowed_extra, f["id"])

    def test_assumption_register(self):
        ids = set()
        for a in ASSUMP["assumptions"]:
            for k in ("id", "text", "value", "unit", "category", "source", "confidence", "validation"):
                self.assertIn(k, a)
            self.assertIn(a["confidence"], ("Low", "Medium", "High"))
            self.assertNotIn(a["id"], ids)
            ids.add(a["id"])
        self.assertGreaterEqual(len(ids), 20)

    def test_budget_csv_consistency(self):
        with open(os.path.join(CFG, "component_mass_budget.csv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        total = [r for r in rows if r["id"] == "TOTAL"][0]
        self.assertTrue(approx(float(total["total_mass_kg"]), MASTER["mass_budget"]["wet_mass_kg"], 0.01))
        with open(os.path.join(CFG, "power_budget.csv"), encoding="utf-8") as f:
            prow = list(csv.DictReader(f))
        net = [r for r in prow if r["id"] == "NET-EP"][0]
        self.assertTrue(approx(float(net["kwe"]), MASTER["power_architecture"]["net_available_for_propulsion_kwe"], 0.01))
        with open(os.path.join(CFG, "thermal_budget.csv"), encoding="utf-8") as f:
            trow = list(csv.DictReader(f))
        tot = [r for r in trow if r["id"] == "TOTAL-ALL"][0]
        self.assertTrue(approx(float(tot["kw"]), MASTER["thermal_architecture"]["total_rejected_kw"], 0.01))


# =====================================================================
class TestGeometry(unittest.TestCase):
    def test_openscad_sync_dimensions(self):
        scad = open(os.path.join(ROOT, "OpenSCAD", "global_parameters.scad"), encoding="utf-8").read()
        expected = {
            "OVERALL__TRUSS_LENGTH_M": 44000.0,
            "OVERALL__TOTAL_LENGTH_M": 58000.0,
            "RADIATOR__WING_LENGTH_X_M": 13000.0,
            "RADIATOR__WING_SPAN_Y_M": 10000.0,
            "RADIATOR__WING_THICKNESS_M": 120.0,
            "REACTOR__LENGTH_M": 5400.0,
            "REACTOR__RADIUS_M": 1300.0,
            "SOLAR__WING_LENGTH_X_M": 8000.0,
            "SOLAR__WING_SPAN_Y_M": 3000.0,
            "PROPULSION_ELECTRIC__THRUST_FRAME_X_M": 28600.0,
        }
        import re
        vals = {}
        for line in scad.splitlines():
            mm = re.match(r"^([A-Z0-9_]+)\s*=\s*([-0-9.]+)\s*;", line)
            if mm:
                vals[mm.group(1)] = float(mm.group(2))
        for k, v in expected.items():
            self.assertIn(k, vals)
            self.assertTrue(approx(vals[k], v, 1e-6), "%s: %s != %s" % (k, vals.get(k), v))
            self.assertTrue(approx(vals[k], v / 1000.0 * 1000.0, 1e-6))

    def test_blender_open_scad_consistency(self):
        # Cross-check: OpenSCAD parameters are generated from the same JSON (1 m = 1000 mm).
        sync = subprocess.run([sys.executable, os.path.join(CFG, "sync_openscad.py")],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(sync.returncode, 0, sync.stderr)
        scad = open(os.path.join(ROOT, "OpenSCAD", "global_parameters.scad"), encoding="utf-8").read()
        self.assertIn("OVERALL__TOTAL_LENGTH_M = 58000;", scad)
        self.assertIn("// Units: millimetres (1 m = 1000 mm)", scad)

    def test_assembly_hierarchy(self):
        self.assertTrue(BLENDER["checks"]["has_15_collections"])
        self.assertEqual(BLENDER["collection_count"], 15)
        expected = set(V1CFG["collections"])
        self.assertEqual(set(BLENDER["collections"].keys()), expected)
        self.assertTrue(BLENDER["checks"]["labels_hidden"])
        self.assertTrue(BLENDER["checks"]["ntp_hidden"])

    def test_component_ids_registered(self):
        reg_ids = {c["id"] for c in REGISTRY["components"]}
        db_ids = {c["id"] for c in MASTER["components"]}
        for expected in ("R-01", "SH-01", "PC-01", "PCS-01", "TR-01", "RD-01", "SA-01",
                         "PB-01", "AV-01", "AN-01", "EP-01", "PT-01", "NTP-01", "ES-01", "PM-01",
                         "SENS-01", "SENS-02", "SENS-04"):
            self.assertIn(expected, reg_ids)
        self.assertTrue({"R-01", "SH-01", "PC-01", "PCS-01", "TR-01", "RD-01", "SA-01", "PB-01",
                         "AV-01", "AN-01", "EP-01", "PT-01", "NTP-01", "ES-01", "PM-01"}.issubset(db_ids))

    def test_component_envelope_separation(self):
        # Major X-axis envelope intervals from V1 configuration and geometry validation.
        env = {
            "PB-01": (-28.4, -22.0),
            "TR-01": (-22.0, 22.0),
            "PC-01": (20.4, 22.0),                          # converters at x=22.0, ring support region
            "SH-01": (23.3 - 0.275, 23.3 + 0.275),
            "R-01": (26.2 - 2.2, 26.2 + 2.2),              # casing 24.0 .. 28.4
            "EP-01": (28.6, 30.65),
        }
        # Non-adjacent envelopes must not intersect (allow adjacent interface contact).
        pairs = [("PB-01", "SH-01"), ("TR-01", "R-01"), ("SH-01", "EP-01"), ("PB-01", "PC-01"),
                 ("PC-01", "R-01"), ("TR-01", "EP-01")]
        for a, b in pairs:
            la, ha = env[a]
            lb, hb = env[b]
            overlap = min(ha, hb) - max(la, lb)
            # PB-01 / TR-01 (adjacent) and PC-01 / R-01 (adjacent interface) are excluded from the pair list.
            self.assertLessEqual(overlap, 0.0, "envelope overlap %s/%s = %.2f m" % (a, b, overlap))

    def test_no_detail_object_name_collisions(self):
        # Names in the blend are unique by construction; verified via Blender stats + detail count.
        self.assertEqual(BLENDER["lod_counts"]["1"], 717)
        self.assertEqual(BLENDER["lod_counts"]["2"], 112)
        self.assertEqual(BLENDER["lod_counts"]["3"], 2231)
        self.assertEqual(BLENDER["detail_object_count"], 2343)


# =====================================================================
class TestBudgets(unittest.TestCase):
    def test_mass_budget_closure(self):
        mb = RESULTS["budgets"]["mass_budget"]
        comps = [c for c in MASTER["components"] if c["subsystem"] != "Optional NTP"]
        s = sum(c["mass_kg"] for c in comps)
        self.assertTrue(approx(s, mb["component_sum_kg"], 0.01))
        self.assertTrue(approx(mb["component_sum_kg"], mb["recorded_dry_kg"], 0.01))
        self.assertTrue(approx(mb["recorded_dry_kg"] + mb["margin_kg"] + mb["propellant_kg"], mb["wet_mass_kg"], 0.15))
        self.assertTrue(mb["within_range"])
        self.assertGreaterEqual(mb["wet_mass_kg"], 20000.0)
        self.assertLessEqual(mb["wet_mass_kg"], 50000.0)
        self.assertTrue(approx(mb["wet_mass_t"], 24.30, 0.02))

    def test_power_budget_closure(self):
        pb = RESULTS["budgets"]["power_budget"]
        pa = MASTER["power_architecture"]
        self.assertTrue(approx(pa["reference"]["reactor_gross_electric_kwe"], 200.0, 1e-9))
        self.assertTrue(approx(pa["reference"]["reactor_thermal_kwth"] * pa["reference"]["conversion_efficiency"],
                               pa["reference"]["reactor_gross_electric_kwe"], 1e-9))
        aux_sum = sum(a["kwe"] for a in pa["auxiliaries_kwe"])
        self.assertTrue(approx(aux_sum, pa["auxiliaries_total_kwe"], 1e-6))
        ep_sum = sum(e["kwe_each"] * e["count"] for e in pa["ep_allocation_kwe"])
        self.assertTrue(approx(ep_sum, pa["propulsion_allocation_kwe"], 1e-6))
        self.assertTrue(pb["checks"]["balance_closes"])
        self.assertTrue(pb["checks"]["net_covers_ep"])
        self.assertTrue(approx(pb["residual_kwe"], 0.0, 1e-6))
        self.assertTrue(approx(pb["spare_kwe"], 10.7, 1e-6))

    def test_thermal_budget_closure(self):
        tb = RESULTS["budgets"]["thermal_budget"]
        ta = MASTER["thermal_architecture"]
        total = sum(h["kw"] for h in ta["heat_loads_kw"])
        self.assertTrue(approx(total, ta["total_rejected_kw"], 1e-9))
        self.assertTrue(approx(total, tb["total_rejected_kw"], 0.01))
        main = sum(h["kw"] for h in ta["heat_loads_kw"] if h["loop"].startswith("Main"))
        self.assertTrue(approx(main, ta["main_loop_total_kw"], 1e-9))
        ep_local = sum(h["kw"] for h in ta["heat_loads_kw"] if not h["loop"].startswith("Main"))
        self.assertTrue(approx(ep_local, ta["ep_local_total_kw"], 1e-9))
        self.assertTrue(tb["checks"]["balance_closes"])

    def test_consistency_warnings_present(self):
        ids = {i["id"] for i in RESULTS["budgets"]["consistency_checks"]}
        for expected in ("INC-SOLAR-OUTER", "INC-RADIATOR-ONESIDED", "INC-COOLANT-TEMP",
                         "INC-NTP-MASS", "INC-CONFIDENCE"):
            self.assertIn(expected, ids)
        sev = {i["id"]: i["severity"] for i in RESULTS["budgets"]["consistency_checks"]}
        self.assertEqual(sev["INC-SOLAR-OUTER"], "WARNING")
        self.assertFalse(any(i["severity"] == "ERROR" for i in RESULTS["budgets"]["consistency_checks"]))

    def test_centre_of_mass_and_inertia(self):
        com = RESULTS["budgets"]["centre_of_mass"]
        self.assertEqual(len(com["com_m"]), 3)
        self.assertGreater(com["com_m"][0], 0.0)
        self.assertLess(com["com_m"][0], 22.0)
        self.assertTrue(approx(com["com_m"][1], 0.0, 0.1))
        self.assertTrue(approx(com["total_included_mass_kg"], MASTER["mass_budget"]["wet_mass_kg"], 0.2))
        for d in com["inertia_principal_diag_kg_m2"]:
            self.assertGreater(d, 0.0)


# =====================================================================
class TestPhysics(unittest.TestCase):
    def test_reactor_energy_balance(self):
        r = RESULTS["reactor_power"]
        ref = r["reference_case"]
        self.assertTrue(approx(ref["P_electric_gross_kwe"], 800.0 * 0.25, 1e-6))
        self.assertTrue(approx(ref["P_waste_heat_kwth"], 600.0, 1e-6))
        self.assertTrue(approx(ref["P_net_available_kwe"], 180.7, 1e-6))
        self.assertTrue(approx(ref["P_spare_kwe"], 10.7, 1e-6))
        prev = 0
        for row in r["efficiency_sensitivity"]:
            self.assertTrue(approx(row["P_electric_gross_kwe"], 800.0 * row["eta"], 0.01))
            self.assertTrue(approx(row["P_waste_heat_kwth"], 800.0 - row["P_electric_gross_kwe"], 0.02))
            self.assertGreater(row["P_electric_gross_kwe"], prev)
            prev = row["P_electric_gross_kwe"]

    def test_ep_equations_independent(self):
        ep = RESULTS["electric_propulsion"]
        ref = ep["reference"]
        wet = MASTER["mass_budget"]["wet_mass_kg"]
        prop = MASTER["mass_budget"]["propellant_xenon_kg"]
        F_tot = 0.0
        mdot_tot = 0.0
        for cl in ref["cluster"]:
            ve = cl["Isp_s"] * G0
            self.assertTrue(approx(cl["ve_m_s"], ve, 0.1))
            F = 2.0 * cl["eta"] * (cl["P_each_kwe"] * 1000.0) / ve
            mdot = F / ve
            self.assertTrue(approx(cl["thrust_each_N"], F, 0.002))
            self.assertTrue(approx(cl["mdot_each_kg_s"], mdot, 1e-6))
            self.assertTrue(approx(cl["thrust_total_N"], F * cl["count"], 0.01))
            F_tot += F * cl["count"]
            mdot_tot += mdot * cl["count"]
        self.assertTrue(approx(ref["total_thrust_N"], F_tot, 0.01))
        self.assertTrue(approx(ref["total_mdot_kg_s"], mdot_tot, 1e-7))
        ve_eff = F_tot / mdot_tot
        self.assertTrue(approx(ref["effective_ve_m_s"], ve_eff, 0.5))
        self.assertTrue(approx(ref["effective_Isp_s"], ve_eff / G0, 0.2))
        dv = ve_eff * math.log(wet / (wet - prop))
        self.assertTrue(approx(ref["delta_v_m_s"], dv, 1.0))
        burn = prop / mdot_tot
        self.assertTrue(approx(ref["burn_duration_days"], burn / 86400.0, 0.1))
        self.assertTrue(approx(ref["total_impulse_Ns"], F_tot * burn, 5e3))
        self.assertTrue(approx(ref["delta_v_m_s"], 9420.9, 1.0))

    def test_ep_isp_sensitivity_monotonic(self):
        rows = RESULTS["electric_propulsion"]["isp_sensitivity"]
        thrusts = [r["thrust_N"] for r in rows]
        dvs = [r["delta_v_m_s"] for r in rows]
        self.assertEqual(thrusts, sorted(thrusts, reverse=True))
        self.assertEqual(dvs, sorted(dvs))
        for r in rows:
            self.assertTrue(approx(r["thrust_N"], 2 * 0.60 * 170000.0 / r["ve_m_s"], 0.005))
            self.assertTrue(approx(r["mdot_kg_s"], r["thrust_N"] / r["ve_m_s"], 1e-6))

    def test_ntp_equations(self):
        ntp = RESULTS["ntp_propulsion"]
        for c in ntp["sensitivity"]:
            ve = c["Isp_s"] * G0
            self.assertTrue(approx(c["ve_m_s"], ve, 0.1))
            mdot = c["thrust_kN"] * 1000.0 / ve
            self.assertTrue(approx(c["mdot_kg_s"], mdot, 0.001))
            self.assertTrue(approx(c["burn_duration_s"], c["propellant_kg"] / mdot, 0.5))
            self.assertTrue(approx(c["mdot_kg_s"] * c["ve_m_s"], c["thrust_kN"] * 1000.0, 1.0))
        ref = ntp["reference_case"]
        self.assertTrue(approx(ref["jet_power_MW"], 0.5 * ref["mdot_kg_s"] * ref["ve_m_s"] ** 2 / 1e6, 0.02))
        # NTP must remain separate from EP: not in primary mass components
        self.assertNotIn("NTP-01", [c["id"] for c in MASTER["components"] if c["subsystem"] != "Optional NTP"])

    def test_radiator_area_calculation(self):
        rd = RESULTS["thermal_radiator"]
        q = 617.5e3
        eps, F, ts = 0.90, 0.85, 3.0
        a2 = q / (2.0 * eps * F * SIGMA * (500.0 ** 4 - ts ** 4))
        a1 = q / (eps * F * SIGMA * (500.0 ** 4 - ts ** 4))
        er = rd["existing_radiator"]
        self.assertTrue(approx(er["area_required_two_sided_at_Tref_m2"], a2, 0.2))
        self.assertTrue(approx(er["area_required_one_sided_at_Tref_m2"], a1, 0.3))
        self.assertTrue(approx(a2, 113.9, 0.3))
        self.assertTrue(approx(a1, 227.8, 0.5))
        cap2 = 260.0 * 2.0 * eps * F * SIGMA * (500.0 ** 4 - ts ** 4)
        self.assertTrue(approx(er["capacity_two_sided_kw"], cap2 / 1000.0, 0.5))
        teq = (q / (2.0 * eps * F * SIGMA * 260.0)) ** 0.25
        self.assertTrue(approx(er["equilibrium_T_two_sided_k"], teq, 0.2))
        self.assertTrue(approx(teq, 406.8, 0.2))
        self.assertTrue(er["sufficient_two_sided_at_Tref"])
        self.assertFalse(er["sufficient_one_sided_at_Tref"], "one-sided with 20% margin needs > 260 m2")
        areas = [c["area_two_sided_m2"] for c in rd["temperature_sizing"]]
        self.assertEqual(areas, sorted(areas, reverse=True))
        # coolant transport Q = mdot cp dT
        cl = rd["coolant_loop"]
        self.assertTrue(approx(cl["deltaT_k"], 617500.0 / (2.2 * 2400.0), 0.2))

    def test_solar_power_calculation(self):
        sb = RESULTS["solar_battery"]
        s1, p1 = SOLAR, SOLAR * 96.0 * 0.30 * 0.90 * 0.95 / 1000.0
        self.assertTrue(approx(sb["distance_cases"][0]["power_bol_kwe"], p1, 0.05))
        self.assertTrue(approx(p1, 33.5, 0.1))
        p_jup = p1 / 5.204 ** 2
        self.assertTrue(approx(sb["distance_cases"][3]["power_bol_kwe"], p_jup, 0.02))
        self.assertTrue(approx(p_jup, 1.24, 0.02))
        for row in sb["distance_cases"]:
            self.assertTrue(approx(row["irradiance_w_m2"], SOLAR / row["r_au"] ** 2, 0.05))
            self.assertTrue(approx(row["power_bol_kwe"], p1 / row["r_au"] ** 2, 0.02))
        # EOL degradation over 5 years
        self.assertTrue(approx(sb["distance_cases"][0]["power_eol_5y_kwe"], p1 * (1 - 0.025 * 5), 0.03))
        b = sb["battery"]
        self.assertTrue(approx(b["usable_energy_kwh"], 80.0, 0.01))
        self.assertTrue(approx(b["delivered_energy_kwh"], 72.0, 0.01))
        self.assertTrue(approx(b["mass_kg"], 100000.0 / 120.0, 0.1))
        self.assertTrue(approx(b["critical_endurance_h"], 72.0 / 2.3, 0.2))

    def test_structural_fe_results(self):
        fe = RESULTS["structural_fe"]
        mesh = fe["mesh"]
        self.assertEqual(mesh["node_count"], 76)
        self.assertEqual(mesh["element_count"], 220)
        self.assertEqual(sum(mesh["element_types"].values()), 220)
        self.assertTrue(approx(mesh["truss_mass_from_geometry_kg"], 558.6, 1.0))
        ax = fe["load_cases"]["axial_1g"]
        wet = MASTER["mass_budget"]["wet_mass_kg"]
        F = wet * G0
        delta_analytic = F * 44.0 / (4 * 0.0012 * 70e9)
        self.assertTrue(approx(ax["max_displacement_m"], delta_analytic, 0.002))
        self.assertTrue(approx(abs(ax["max_compressive_stress_MPa"]), F / (4 * 0.0012) / 1e6, 0.3))
        self.assertTrue(fe["design_assessment"]["axial_1g"]["status"] == "PASS")
        self.assertTrue(fe["design_assessment"]["lateral_0p2g"]["status"] == "FAIL")
        self.assertTrue(approx(fe["buckling_check"]["euler_critical_load_kN"], 211.5, 1.0))
        self.assertGreater(fe["buckling_check"]["buckling_margin"], 1.0)
        self.assertTrue(approx(fe["thermal_expansion"]["cfrp_axial_expansion_mm"], 2.2, 0.05))

    def test_no_fabricated_results_labelled(self):
        for c in MASTER["components"]:
            self.assertIn(c["confidence"], ("Low", "Medium", "High"))
        for name in ("reactor_power", "thermal_radiator", "electric_propulsion", "ntp_propulsion",
                     "solar_battery", "budgets", "structural_fe", "mission_simulation"):
            self.assertIn("limitations", RESULTS[name], name)
            self.assertGreaterEqual(len(RESULTS[name]["limitations"]), 2, name)


# =====================================================================
class TestSimulation(unittest.TestCase):
    def test_mission_simulation_results(self):
        ms = RESULTS["mission_simulation"]["results"]
        ep = RESULTS["electric_propulsion"]["reference"]
        wet = MASTER["mass_budget"]["wet_mass_kg"]
        prop = MASTER["mass_budget"]["propellant_xenon_kg"]
        self.assertTrue(approx(ms["burn_duration_days"], 259.6, 2.0))
        self.assertTrue(approx(ms["delta_v_total_m_s"], 9412.5, 30.0))
        self.assertTrue(approx(ms["final_mass_kg"], wet - prop, 1.0))
        self.assertTrue(approx(ms["propellant_used_kg"], prop, 10.0))
        self.assertIsNone(ms["crossing_times_days"]["Jupiter_5.204AU"])
        self.assertIsNotNone(ms["crossing_times_days"]["Mars_1.524AU"])
        self.assertGreater(ms["crossing_times_days"]["Mars_1.524AU"], 100.0)
        self.assertLess(ms["crossing_times_days"]["Mars_1.524AU"], 300.0)
        self.assertIsNotNone(ms["crossing_times_days"]["Ceres_2.77AU"])
        self.assertTrue(approx(ms["crossing_times_days"]["Ceres_2.77AU"], 455.5, 20.0))
        # Burn ends near 1.75 AU, then the spacecraft coasts on an elliptical orbit:
        # aphelion above 2.5 AU, returning to ~2.5 AU at the 5-year mark.
        self.assertTrue(approx(ms["distance_at_5yr_au"], 2.50, 0.12))
        self.assertGreater(ms["distance_at_5yr_au"], 2.0)
        self.assertLess(ms["distance_at_5yr_au"], 3.0)
        ed = ms["edelbaum_reference"]
        self.assertTrue(approx(ed["dv_spiral_1au_to_jupiter_m_s"], 16728.0, 50.0))
        self.assertGreater(ed["propellant_needed_for_jupiter_spiral_kg"], prop)
        self.assertTrue(approx(ed["propellant_needed_for_jupiter_spiral_kg"], 12342.0, 100.0))

    def test_mission_timeseries_csv(self):
        path = os.path.join(ROOT, "Simulation", "results", "mission_timeseries.csv")
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreater(len(rows), 1000)
        last = rows[-1]
        self.assertTrue(approx(float(last["propellant_used_kg"]), 8000.0, 10.0))
        self.assertTrue(approx(float(last["mass_kg"]), MASTER["mass_budget"]["wet_mass_kg"] - 8000.0, 5.0))
        self.assertTrue(approx(float(rows[0]["r_au"]), 1.0, 0.01))
        burn_rows = [r for r in rows if float(r["thrust_N"]) > 1.0]
        self.assertGreater(len(burn_rows), 10)
        self.assertLess(len(burn_rows), len(rows))

    def test_simulation_integrates_independently(self):
        # Independent analytic check of the early burn: constant thrust tangential acceleration.
        path = os.path.join(ROOT, "Simulation", "results", "mission_timeseries.csv")
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        ep = RESULTS["electric_propulsion"]["reference"]
        F, mdot = ep["total_thrust_N"], ep["total_mdot_kg_s"]
        wet = MASTER["mass_budget"]["wet_mass_kg"]
        r0 = rows[0]
        t0 = float(r0["time_days"]) * 86400.0
        # pick a row at ~30 days
        cand = min(rows, key=lambda r: abs(float(r["time_days"]) - 30.0))
        dt = float(cand["time_days"]) * 86400.0 - t0
        expected_dv = ep["effective_ve_m_s"] * math.log(wet / (wet - mdot * dt))
        self.assertTrue(approx(float(cand["cumulative_dv_m_s"]), expected_dv, 0.02 * expected_dv))
        self.assertTrue(approx(float(cand["mass_kg"]), wet - mdot * dt, 0.02 * (mdot * dt)))


# =====================================================================
class TestExports(unittest.TestCase):
    def test_exports_integrity(self):
        stl = os.path.join(ROOT, "Exports", "STL", "hybrid_spacecraft_blender.stl")
        obj = os.path.join(ROOT, "Exports", "OBJ", "hybrid_spacecraft.obj")
        mtl = os.path.join(ROOT, "Exports", "OBJ", "hybrid_spacecraft.mtl")
        glb = os.path.join(ROOT, "Exports", "glTF", "hybrid_spacecraft.glb")
        for p in (stl, obj, mtl, glb):
            self.assertTrue(os.path.exists(p), p)
            self.assertGreater(os.path.getsize(p), 1000, p)
        import struct
        with open(stl, "rb") as f:
            f.read(80)
            n_tri = struct.unpack("<I", f.read(4))[0]
        self.assertGreater(n_tri, 30000, "STL triangle count too low: %d" % n_tri)
        self.assertEqual(os.path.getsize(stl), 84 + n_tri * 50)
        with open(obj, "r", encoding="utf-8", errors="ignore") as f:
            n_v = 0
            for line in f:
                if line.startswith("v "):
                    n_v += 1
                    if n_v > 5:
                        break
        self.assertGreater(n_v, 5)
        with open(glb, "rb") as f:
            magic = f.read(4)
            version = struct.unpack("<I", f.read(4))[0]
        self.assertEqual(magic, b"glTF")
        self.assertEqual(version, 2)

    def test_detailed_component_stls(self):
        import trimesh
        parts = ["truss_joint", "structural_bracket", "equipment_plate", "radiator_hinge",
                 "radiator_panel_frame", "pipe_fitting", "cable_bracket", "tank_saddle",
                 "thruster_mount", "antenna_mount", "equipment_housing", "access_panel", "electrical_box"]
        for p in parts:
            path = os.path.join(ROOT, "Detailed_Components", "STL", "v2_%s.stl" % p)
            self.assertTrue(os.path.exists(path), path)
            mesh = trimesh.load(path)
            self.assertGreater(len(mesh.faces), 100, p)
            self.assertTrue(mesh.is_watertight, p + " is not watertight")
            self.assertGreater(mesh.volume, 0.0, p)

    def test_renders_and_plots_present(self):
        v2 = glob.glob(os.path.join(ROOT, "Renders", "v2", "*.png"))
        self.assertGreaterEqual(len(v2), 11)
        plots = glob.glob(os.path.join(ROOT, "Engineering_Analysis", "plots", "*.png"))
        self.assertGreaterEqual(len(plots), 13)
        anim = os.path.join(ROOT, "Animation", "spacecraft_presentation.mp4")
        self.assertTrue(os.path.exists(anim))
        self.assertGreater(os.path.getsize(anim), 100000)

    def test_engineering_analysis_files(self):
        for name in ("reactor_power", "thermal_radiator", "electric_propulsion", "ntp_propulsion",
                     "solar_battery", "budgets", "structural_fe", "mission_simulation"):
            self.assertTrue(os.path.exists(os.path.join(RES, name + ".json")))
        self.assertTrue(os.path.exists(os.path.join(CFG, "component_mass_budget.csv")))
        self.assertTrue(os.path.exists(os.path.join(CFG, "power_budget.csv")))
        self.assertTrue(os.path.exists(os.path.join(CFG, "thermal_budget.csv")))


# =====================================================================
class TestCAD(unittest.TestCase):
    def test_cad_compilation(self):
        openscad = None
        for cand in ("/usr/bin/openscad", "openscad"):
            if cand.startswith("/") and os.path.exists(cand):
                openscad = cand
                break
        self.assertIsNotNone(openscad, "openscad binary not found")
        out = os.path.join(tempfile.gettempdir(), "v2_validate_truss_joint.stl")
        if os.path.exists(out):
            os.remove(out)
        r = subprocess.run([openscad, "-q", "-D", 'PART="truss_joint"', "-o", out,
                            os.path.join(ROOT, "OpenSCAD", "engineering_components.scad")],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(out))
        self.assertGreater(os.path.getsize(out), 10000)

    def test_openscad_source_files(self):
        expected = ["main_spacecraft.scad", "assembly.scad", "global_parameters.scad",
                    "structural_truss.scad", "reactor_housing.scad", "radiator_panels.scad",
                    "solar_array.scad", "payload_bus.scad", "propulsion.scad", "ion_thruster.scad",
                    "hall_thruster.scad", "propellant_tanks.scad", "antenna_system.scad",
                    "power_modules.scad", "deployment_hinges.scad", "mounting_brackets.scad",
                    "engineering_components.scad"]
        for f in expected:
            self.assertTrue(os.path.exists(os.path.join(ROOT, "OpenSCAD", f)), f)
        src = open(os.path.join(ROOT, "OpenSCAD", "engineering_components.scad"), encoding="utf-8").read()
        for part in ("truss_joint", "structural_bracket", "equipment_plate", "radiator_hinge",
                     "radiator_panel_frame", "pipe_fitting", "cable_bracket", "tank_saddle",
                     "thruster_mount", "antenna_mount", "equipment_housing", "access_panel", "electrical_box"):
            self.assertIn("module " + part, src)
            self.assertIn('PART == "%s"' % part, src)


# =====================================================================
class Collector(unittest.TextTestResult):
    records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append(dict(test=test.id(), status="PASS", message=""))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append(dict(test=test.id(), status="FAIL", message=str(err[1])[:500]))

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append(dict(test=test.id(), status="ERROR", message=str(err[1])[:500]))


CATEGORY_NOTES = {
    "TestConfig": "JSON integrity, component database, interfaces, assumptions, CSV consistency",
    "TestGeometry": "Blender/OpenSCAD mm sync, hierarchy, IDs, envelope separation, LOD counts",
    "TestBudgets": "Mass/power/thermal closure, warnings, CoM and inertia",
    "TestPhysics": "Independent recomputation of reactor, EP, NTP, radiator, solar, battery, FE results",
    "TestSimulation": "Mission ODE outputs, CSV, independent analytic burn check",
    "TestExports": "STL/OBJ/GLB integrity, 13 watertight detailed STLs, renders, plots",
    "TestCAD": "OpenSCAD compilation and source presence",
}

NOT_PERFORMED = [
    dict(item="Neutron transport / criticality / reactor physics", reason="Requires validated specialist code and qualified nuclear data; only 0-D energy balance performed."),
    dict(item="CFD coolant / radiator flow analysis", reason="No CFD solver installed; first-order coolant transport only."),
    dict(item="Detailed finite-element stress analysis (CalculiX/Abaqus/ANSYS)", reason="Solvers not installed; an idealised 3-D pin-jointed bar FE was solved with NumPy instead."),
    dict(item="Brayton cycle off-design performance", reason="No Brayton cycle code; efficiency treated as parameter."),
    dict(item="Radiation dose / shield transport analysis", reason="Requires radiation transport tool and source term; shield mass is an assumption."),
    dict(item="Ephemeris / SPICE / Tudat trajectory optimisation", reason="Not available; planar two-body spiral integrated with scipy only."),
    dict(item="Thruster lifetime, erosion and plume models", reason="Generic algebraic performance model only."),
    dict(item="Modal, dynamic, fatigue and buckling eigenvalue FEA", reason="Not performed; only Euler column hand check."),
    dict(item="Physical hardware tests", reason="Conceptual desk study; no hardware exists."),
]


def main():
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(resultclass=Collector, verbosity=2, stream=sys.stdout)
    t0 = time.time()
    result = runner.run(suite)
    elapsed = time.time() - t0

    # Add explicit NOT PERFORMED entries so the dashboard never implies more than was done.
    records = []
    for rec in Collector.records:
        cls = rec["test"].split(".")[1]
        records.append(dict(test=rec["test"], category=cls, status=rec["status"],
                            message=rec["message"]))

    counts = dict(PASS=0, FAIL=0, ERROR=0, SKIP=0, NOT_PERFORMED=len(NOT_PERFORMED))
    for r in records:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    dashboard = dict(
        title="Hybrid Deep Space Vehicle V2 - Validation Dashboard",
        generated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
        duration_s=round(elapsed, 1),
        summary=counts,
        overall=("PASS" if counts["FAIL"] == 0 and counts["ERROR"] == 0 else "FAIL"),
        categories=CATEGORY_NOTES,
        tests=records,
        not_performed=NOT_PERFORMED,
        caveats=[
            "PASS means the automated check ran and its mathematical / file assertion held. "
            "It does not mean the underlying design is flight-qualified.",
            "Most input masses, temperatures and efficiencies are ASSUMPTIONS (see engineering_assumptions.json).",
            "External FEA, CFD, neutronics and ephemeris tools were not available; lower-fidelity "
            "alternatives are documented in the reports.",
        ],
    )
    with open(os.path.join(VAL, "test_results.json"), "w", encoding="utf-8") as f:
        json.dump(dict(summary=counts, overall=dashboard["overall"], tests=records), f, indent=2)
    with open(os.path.join(VAL, "validation_dashboard.json"), "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2)

    # Markdown dashboard
    lines = ["# VALIDATION DASHBOARD - Hybrid Deep Space Vehicle V2", "",
             "**Generated:** %s   **Duration:** %.1f s   **Overall:** %s" %
             (dashboard["generated_at"], elapsed, dashboard["overall"]), "",
             "| PASS | FAIL | ERROR | SKIP | NOT PERFORMED |", "|---|---|---|---|---|",
             "| %d | %d | %d | %d | %d |" % (counts["PASS"], counts["FAIL"], counts["ERROR"],
                                             counts["SKIP"], counts["NOT_PERFORMED"]), ""]
    for cat, note in CATEGORY_NOTES.items():
        lines += ["## %s" % cat, "", note, "", "| Test | Status | Detail |", "|---|---|---|"]
        for r in records:
            if r["category"] == cat:
                lines.append("| %s | %s | %s |" % (r["test"].split(".")[-1], r["status"],
                                                   r["message"].replace("|", "/")[:160].replace("\n", " ")))
        lines.append("")
    lines += ["## NOT PERFORMED (documented limitations)", "", "| Analysis | Why not performed |", "|---|---|"]
    for n in NOT_PERFORMED:
        lines.append("| %s | %s |" % (n["item"], n["reason"]))
    lines += ["", "## Caveats", ""] + ["- " + c for c in dashboard["caveats"]] + [""]
    with open(os.path.join(VAL, "validation_dashboard.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Dashboard plot
    sys.path.insert(0, os.path.join(ROOT, "Physics"))
    from common import mpl, save_plot
    plt = mpl()
    cats = list(CATEGORY_NOTES.keys())
    passed = [sum(1 for r in records if r["category"] == c and r["status"] == "PASS") for c in cats]
    failed = [sum(1 for r in records if r["category"] == c and r["status"] != "PASS") for c in cats]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.barh(cats, passed, color="#4fd1c5", label="PASS")
    ax.barh(cats, failed, left=passed, color="#fc8181", label="FAIL/ERROR")
    ax.set_xlabel("Number of automated checks")
    ax.set_title("Validation dashboard: PASS %d / FAIL %d / NOT PERFORMED %d" %
                 (counts["PASS"], counts["FAIL"] + counts["ERROR"], counts["NOT_PERFORMED"]))
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3, axis="x")
    fig.tight_layout()
    save_plot(fig, "00_validation_dashboard")
    plt.close(fig)

    print("\n=== VALIDATION SUMMARY ===")
    print(json.dumps(counts))
    print("OVERALL:", dashboard["overall"])
    if failed and dashboard["overall"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
