#!/usr/bin/env python3
"""Phase 9: integrated mass, power and thermal budgets with inconsistency checks.

Also computes centre of mass and inertia tensor from the component database
(point-mass approximation; component own inertia not included).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import G0, master, save_result, save_plot, mpl


def compute():
    m = master()
    comps = [c for c in m["components"] if c["subsystem"] != "Optional NTP"]
    mb = m["mass_budget"]
    pa = m["power_architecture"]
    ta = m["thermal_architecture"]
    ref = pa["reference"]

    # Mass checks
    comp_sum = sum(c["mass_kg"] for c in comps)
    margin = mb["margin_kg"]
    prop = mb["propellant_xenon_kg"]
    wet = comp_sum + margin + prop
    mass = dict(
        component_sum_kg=round(comp_sum, 2),
        recorded_dry_kg=mb["dry_mass_kg"],
        closure_delta_kg=round(comp_sum - mb["dry_mass_kg"], 3),
        margin_kg=round(margin, 2),
        propellant_kg=prop,
        wet_mass_kg=round(wet, 2),
        wet_mass_t=round(wet / 1000.0, 2),
        reference_range_t=[20.0, 50.0],
        within_range=bool(20.0 <= wet / 1000.0 <= 50.0),
        position_in_range=round((wet / 1000.0 - 20.0) / 30.0, 2),
        dry_mass_fraction=round((comp_sum + margin) / wet, 3),
        propellant_fraction=round(prop / wet, 3),
        optional_ntp_excluded_kg=2500.0,
    )

    # Centre of mass and inertia (dry components + propellant at tank centres)
    items = [(c["mass_kg"], c["center_m"], c["id"]) for c in comps]
    items.append((prop, [19.9, 0.0, 0.0], "GEN-01 propellant"))
    items.append((margin, [0.0, 0.0, 0.0], "MARGIN"))
    total = sum(i[0] for i in items)
    com = [sum(mass_i * pos[k] for mass_i, pos, _ in items) / total for k in range(3)]
    inertia = [[0.0] * 3 for _ in range(3)]
    for mass_i, pos, _ in items:
        r = [pos[k] - com[k] for k in range(3)]
        r2 = sum(x * x for x in r)
        for a in range(3):
            for b in range(3):
                inertia[a][b] += mass_i * ((r2 if a == b else 0.0) - r[a] * r[b])
    # Mass distribution along X for plot
    bins = [(-30 + 2.0 * i) for i in range(31)]
    x_dist = []
    for i in range(len(bins) - 1):
        lo, hi = bins[i], bins[i + 1]
        m_bin = 0.0
        for mass_i, pos, _ in items:
            if lo <= pos[0] < hi:
                m_bin += mass_i
        x_dist.append(dict(x_center=(lo + hi) / 2.0, mass_kg=round(m_bin, 1)))
    com_data = dict(
        total_included_mass_kg=round(total, 2),
        com_m=[round(c, 3) for c in com],
        com_note="Point-mass approximation, wet mass with margin. Component own inertia neglected.",
        inertia_tensor_kg_m2=[[round(v, 1) for v in row] for row in inertia],
        inertia_principal_diag_kg_m2=[round(inertia[i][i], 1) for i in range(3)],
        mass_along_x=x_dist,
    )

    # Power checks
    gross = ref["reactor_gross_electric_kwe"]
    aux = pa["auxiliaries_total_kwe"]
    net = pa["net_available_for_propulsion_kwe"]
    ep = pa["propulsion_allocation_kwe"]
    spare = net - ep
    power = dict(
        reactor_gross_kwe=gross,
        auxiliaries_kwe=aux,
        net_available_for_propulsion_kwe=net,
        ep_allocation_kwe=ep,
        spare_kwe=round(spare, 2),
        residual_kwe=round(gross - aux - ep - spare, 3),
        ep_share_of_gross=round(ep / gross * 100.0, 1),
        aux_share_of_gross=round(aux / gross * 100.0, 1),
        spare_share_of_gross=round(spare / gross * 100.0, 1),
        checks=dict(
            balance_closes=bool(abs(gross - aux - ep - spare) < 1e-6),
            net_covers_ep=bool(net >= ep),
            aux_below_10pct=bool(aux / gross < 0.10),
        ),
        solar_note="30 kWe solar nominal is a 1 AU BOL supplement and is NOT included in the "
                   "200 kWe reactor balance. At Jupiter the array gives about 1.2 kWe.",
    )

    # Thermal checks
    main_loop = ta["main_loop_total_kw"]
    ep_local = ta["ep_local_total_kw"]
    total_heat = ta["total_rejected_kw"]
    heat_sum = sum(h["kw"] for h in ta["heat_loads_kw"])
    tr = dict(
        main_loop_kw=main_loop,
        ep_local_kw=ep_local,
        total_rejected_kw=total_heat,
        heat_load_sum_kw=round(heat_sum, 2),
        closure_delta_kw=round(heat_sum - total_heat, 3),
        share_of_reactor_heat_pct=round(main_loop / (ta["reference"]["reactor_thermal_kwth"]) * 100.0, 1),
        checks=dict(balance_closes=bool(abs(heat_sum - total_heat) < 1e-6)),
    )

    # Inconsistency detection (simple rule-based)
    issues = []
    if not mass["within_range"]:
        issues.append(dict(severity="ERROR", id="INC-MASS-RANGE", text="Wet mass outside 20-50 t reference."))
    else:
        issues.append(dict(severity="INFO", id="INC-MASS-RANGE",
                           text="Wet mass %.2f t is within the 20-50 t reference range (%.0f%% of range)."
                                % (mass["wet_mass_t"], mass["position_in_range"] * 100)))
    if not power["checks"]["net_covers_ep"]:
        issues.append(dict(severity="ERROR", id="INC-POWER-EP", text="Net power does not cover EP allocation."))
    else:
        issues.append(dict(severity="INFO", id="INC-POWER-EP",
                           text="Power balance closes: %0.1f gross = %0.1f aux + %0.1f EP + %0.1f spare kWe."
                                % (gross, aux, ep, spare)))
    if abs(mass["closure_delta_kg"]) > 0.01 or abs(tr["closure_delta_kw"]) > 0.01:
        issues.append(dict(severity="ERROR", id="INC-CLOSURE", text="Budget closure mismatch detected."))
    # Known design warnings
    issues.append(dict(severity="WARNING", id="INC-SOLAR-OUTER",
                       text="Solar array 30 kWe applies at 1 AU only. At Jupiter it is ~1.2 kWe; "
                            "do not include solar power in outer-planet power margin."))
    try:
        import os as _os
        trj = __import__("json").load(open(_os.path.join(_os.path.dirname(__file__), "results",
                                                         "thermal_radiator.json"), encoding="utf-8"))
        er = trj["existing_radiator"]
        issues.append(dict(severity="WARNING", id="INC-RADIATOR-ONESIDED",
                           text="Radiator 260 m2 at 500 K has %.2fx margin if two-sided, but %.2fx if "
                                "effectively one-sided. One-sided radiation with 20%% margin needs %.0f m2."
                                % (er["margin_two_sided"], er["margin_one_sided"],
                                   er["area_required_one_sided_margin20_m2"])))
    except Exception:
        issues.append(dict(severity="WARNING", id="INC-RADIATOR-ONESIDED",
                           text="Radiator 260 m2 at 500 K is sufficient if two faces radiate; one-sided "
                                "radiation has only small margin. Run thermal_radiator.py for exact values."))
    issues.append(dict(severity="WARNING", id="INC-COOLANT-TEMP",
                       text="Coolant inlet 600-620 K is above a 500 K radiator surface; the loop inlet "
                            "temperature must be reduced or the radiator temperature raised."))
    issues.append(dict(severity="WARNING", id="INC-NTP-MASS",
                       text="Optional NTP module (2500 kg) is excluded from the primary mass budget; "
                            "it cannot be added without re-opening the mass margin."))
    issues.append(dict(severity="WARNING", id="INC-CONFIDENCE",
                       text="Most component masses and all temperatures are low-confidence assumptions; "
                            "mass and thermal closure are only as good as those assumptions."))

    # Component status summary
    conf_counts = {}
    class_counts = {}
    for c in comps:
        conf_counts[c["confidence"]] = conf_counts.get(c["confidence"], 0) + 1
        cls = c["mass_source"].split()[0]
        class_counts[cls] = class_counts.get(cls, 0) + 1

    out = dict(
        title="Integrated mass, power and thermal budgets",
        model_class="Budget reconciliation and rule-based consistency checks",
        mass_budget=mass,
        power_budget=power,
        thermal_budget=tr,
        centre_of_mass=com_data,
        consistency_checks=issues,
        component_confidence_counts=conf_counts,
        mass_class_counts=class_counts,
        limitations=[
            "Mass values are dominated by low-confidence conceptual estimates. This is a bookkeeping "
            "closure, not a validated mass properties analysis.",
            "No detailed structural mass (brackets, bolts, harness routing) is estimated beyond "
            "lumped allowances.",
            "Point-mass CoM and inertia neglect component own inertia.",
        ],
        confidence="Medium (bookkeeping) / Low (input masses)",
    )
    return out


def plot(res):
    plt = mpl()
    m = master()
    comps = [c for c in m["components"] if c["subsystem"] != "Optional NTP"]
    by_sub = {}
    for c in comps:
        by_sub[c["subsystem"]] = by_sub.get(c["subsystem"], 0.0) + c["mass_kg"]
    by_sub["Dry margin (20%)"] = m["mass_budget"]["margin_kg"]
    by_sub["Xenon propellant"] = m["mass_budget"]["propellant_xenon_kg"]
    items = sorted(by_sub.items(), key=lambda kv: kv[1])
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    ax[0].barh([k for k, _ in items], [v for _, v in items], color="#4fd1c5", alpha=0.85)
    ax[0].set_xlabel("Mass (kg)")
    ax[0].set_title("Mass distribution by subsystem")
    ax[0].grid(True, alpha=0.3, axis="x")

    pb = res["power_budget"]
    labels = ["Reactor gross", "Auxiliaries", "EP allocation", "Spare margin"]
    vals = [pb["reactor_gross_kwe"], -pb["auxiliaries_kwe"], -pb["ep_allocation_kwe"], -pb["spare_kwe"]]
    colors = ["#4fd1c5", "#f6ad55", "#90cdf4", "#a0aec0"]
    ax[1].bar(labels, [pb["reactor_gross_kwe"], pb["auxiliaries_kwe"], pb["ep_allocation_kwe"], pb["spare_kwe"]],
              color=colors, alpha=0.85)
    ax[1].set_ylabel("Power (kWe)")
    ax[1].set_title("Power budget (200 kWe gross)")
    ax[1].tick_params(axis="x", rotation=20, labelsize=8)
    ax[1].grid(True, alpha=0.3, axis="y")

    ta = m["thermal_architecture"]["heat_loads_kw"]
    ax[2].barh([h["name"] for h in ta], [h["kw"] for h in ta],
               color=["#f6ad55" if h["id"] == "HEAT-REACTOR" else "#4fd1c5" if h["loop"].startswith("Main") else "#fc8181" for h in ta],
               alpha=0.85)
    ax[2].set_xlabel("Heat load (kW)")
    ax[2].set_title("Thermal budget heat loads (682 kW total)")
    ax[2].tick_params(axis="y", labelsize=7)
    ax[2].grid(True, alpha=0.3, axis="x")
    fig.tight_layout()
    save_plot(fig, "07_mass_power_thermal_budgets")
    plt.close(fig)

    # CoM diagram
    com = res["centre_of_mass"]
    xs = [d["x_center"] for d in com["mass_along_x"]]
    ms = [d["mass_kg"] for d in com["mass_along_x"]]
    fig2, ax2 = plt.subplots(figsize=(11, 3.4))
    ax2.bar(xs, ms, width=1.8, color="#90cdf4", alpha=0.8, label="Mass per 2 m bin")
    ax2.axvline(com["com_m"][0], color="#fc8181", lw=2,
                label="CoM x = %.2f m (y = %.2f, z = %.2f m)" % (com["com_m"][0], com["com_m"][1], com["com_m"][2]))
    ax2.axhline(0, color="#a0aec0", lw=0.8)
    ax2.set_xlabel("Spacecraft X position (m)   [-X payload | +X reactor]")
    ax2.set_ylabel("Mass (kg)")
    ax2.set_title("Mass distribution along vehicle and centre of mass (wet, point-mass model)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8)
    fig2.tight_layout()
    save_plot(fig2, "08_mass_distribution_com")
    plt.close(fig2)


if __name__ == "__main__":
    result = compute()
    save_result("budgets", result)
    plot(result)
    print("MASS:", result["mass_budget"])
    print("POWER:", result["power_budget"]["checks"], "spare", result["power_budget"]["spare_kwe"])
    print("THERMAL:", result["thermal_budget"]["checks"])
    print("CoM:", result["centre_of_mass"]["com_m"], "inertia diag:", result["centre_of_mass"]["inertia_principal_diag_kg_m2"])
    for i in result["consistency_checks"]:
        print(" ", i["severity"], i["id"], "-", i["text"])
