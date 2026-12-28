#!/usr/bin/env python3
"""Phase 4: first-order thermal radiator model.

Stefan-Boltzmann:  Q = eps * sigma * A_eff * (T^4 - T_space^4)
with A_eff = n_sides * view_factor * A_panel (n_sides = 2 for two-sided panels).

Also checks the coolant transport relation Q = mdot * cp * dT and produces a
first-order coolant temperature distribution along each radiator wing.
This is NOT a finite-element or CFD result.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SIGMA, master, save_result, save_plot, mpl


def area_required(q_kw, t_k, eps, f_view, t_space, two_sided, margin=0.0):
    q = q_kw * 1000.0 * (1.0 + margin)
    n = 2.0 if two_sided else 1.0
    q_flux = n * eps * f_view * SIGMA * (t_k ** 4 - t_space ** 4)
    return q / q_flux, q_flux


def equilibrium_temperature(q_kw, area_m2, eps, f_view, t_space, two_sided):
    n = 2.0 if two_sided else 1.0
    t4 = (q_kw * 1000.0) / (n * eps * f_view * SIGMA * area_m2) + t_space ** 4
    return t4 ** 0.25


def compute():
    m = master()
    ref = m["thermal_architecture"]["reference"]
    q_main = m["thermal_architecture"]["main_loop_total_kw"]
    q_ep = m["thermal_architecture"]["ep_local_total_kw"]
    eps = ref["emissivity"]
    f_view = ref["view_factor"]
    t_space = ref["space_temperature_k"]
    area_avail = ref["radiator_area_available_m2"]
    t_ref = ref["radiator_reference_temperature_k"]

    temps = [350.0, 400.0, 450.0, 500.0, 550.0, 600.0, 650.0]
    temp_cases = []
    for t in temps:
        a2, f2 = area_required(q_main, t, eps, f_view, t_space, True)
        a2m, _ = area_required(q_main, t, eps, f_view, t_space, True, margin=0.20)
        a1, f1 = area_required(q_main, t, eps, f_view, t_space, False)
        a1m, _ = area_required(q_main, t, eps, f_view, t_space, False, margin=0.20)
        temp_cases.append(dict(
            T_k=t,
            flux_two_sided_w_m2=round(f2, 1),
            flux_one_sided_w_m2=round(f1, 1),
            area_two_sided_m2=round(a2, 1),
            area_two_sided_margin20_m2=round(a2m, 1),
            area_one_sided_m2=round(a1, 1),
            area_one_sided_margin20_m2=round(a1m, 1),
            sufficient_two_sided=bool(a2 <= area_avail),
            sufficient_two_sided_margin20=bool(a2m <= area_avail),
            sufficient_one_sided=bool(a1 <= area_avail),
            sufficient_one_sided_margin20=bool(a1m <= area_avail),
        ))

    # Capacity of the existing 260 m2 radiator at the reference temperature
    q_cap_two = area_avail * 2.0 * eps * f_view * SIGMA * (t_ref ** 4 - t_space ** 4) / 1000.0
    q_cap_one = area_avail * 1.0 * eps * f_view * SIGMA * (t_ref ** 4 - t_space ** 4) / 1000.0
    t_eq_two = equilibrium_temperature(q_main, area_avail, eps, f_view, t_space, True)
    t_eq_one = equilibrium_temperature(q_main, area_avail, eps, f_view, t_space, False)

    a_req_ref_two, _ = area_required(q_main, t_ref, eps, f_view, t_space, True)
    a_req_ref_one, _ = area_required(q_main, t_ref, eps, f_view, t_space, False)
    a_req_ref_two_m, _ = area_required(q_main, t_ref, eps, f_view, t_space, True, margin=0.20)
    a_req_ref_one_m, _ = area_required(q_main, t_ref, eps, f_view, t_space, False, margin=0.20)

    # Coolant transport check
    mdot = m["thermal_architecture"]["pump_flow_kg_s"]
    cp = m["thermal_architecture"]["coolant_specific_heat_j_kg_k"]
    dt_coolant = q_main * 1000.0 / (mdot * cp)  # K
    t_mean = t_ref
    t_in = t_mean + dt_coolant / 2.0
    t_out = t_mean - dt_coolant / 2.0

    # Wing coolant distribution (first-order, series flow through 12 panels per wing)
    n_panels_per_wing = 12
    wings = 2
    q_panel = q_main / (n_panels_per_wing * wings)  # kW per panel
    mdot_wing = mdot / wings
    dt_panel = q_panel * 1000.0 / (mdot_wing * cp)
    panel_temps = [t_in - (i + 0.5) * dt_panel for i in range(n_panels_per_wing)]
    # Panel area = 130/12 = 10.83 m2; radiation at local coolant temperature (upper bound, surface slightly cooler)
    panel_area = area_avail / (n_panels_per_wing * wings)
    panel_rad_kw = []
    for tp in panel_temps:
        panel_rad_kw.append(2.0 * eps * f_view * SIGMA * panel_area * (tp ** 4 - t_space ** 4) / 1000.0)

    out = dict(
        title="Radiator sizing and thermal balance",
        model_class="First-order lumped Stefan-Boltzmann model; NOT FE/CFD",
        equations=["Q = eps * sigma * A_eff * (T^4 - T_space^4)",
                   "A_eff = n_sides * view_factor * A_panel",
                   "T_eq = (Q / (n_sides * eps * view_factor * sigma * A))^0.25",
                   "Q = mdot * cp * dT_coolant"],
        inputs=dict(Q_main_kw=q_main, Q_ep_local_kw=q_ep, emissivity=eps, view_factor=f_view,
                    T_space_k=t_space, area_available_m2=area_avail,
                    T_reference_k=t_ref, pump_flow_kg_s=mdot, cp_j_kg_k=cp,
                    source="A-003, A-008, A-018; thermal_budget.csv"),
        temperature_sizing=temp_cases,
        existing_radiator=dict(
            area_m2=area_avail,
            T_ref_k=t_ref,
            capacity_two_sided_kw=round(q_cap_two, 1),
            capacity_one_sided_kw=round(q_cap_one, 1),
            margin_two_sided=round(q_cap_two / q_main, 3),
            margin_one_sided=round(q_cap_one / q_main, 3),
            equilibrium_T_two_sided_k=round(t_eq_two, 1),
            equilibrium_T_one_sided_k=round(t_eq_one, 1),
            area_required_two_sided_at_Tref_m2=round(a_req_ref_two, 1),
            area_required_two_sided_margin20_m2=round(a_req_ref_two_m, 1),
            area_required_one_sided_at_Tref_m2=round(a_req_ref_one, 1),
            area_required_one_sided_margin20_m2=round(a_req_ref_one_m, 1),
            sufficient_two_sided_at_Tref=bool(a_req_ref_two_m <= area_avail),
            sufficient_one_sided_at_Tref=bool(a_req_ref_one_m <= area_avail),
            sufficient_two_sided_with_margin=bool(a_req_ref_two <= area_avail),
            sufficient_one_sided_with_margin=bool(a_req_ref_one <= area_avail),
        ),
        coolant_loop=dict(
            Q_kw=q_main, mdot_kg_s=mdot, cp_j_kg_k=cp,
            deltaT_k=round(dt_coolant, 1),
            T_in_k=round(t_in, 1), T_out_k=round(t_out, 1),
            note="Coolant mean temperature set to the 500 K reference; a real design "
                 "needs a radiator-to-coolant approach temperature margin.",
        ),
        wing_temperature_distribution=dict(
            model="First-order series flow, 12 panels per wing, 2 wings",
            panels_per_wing=n_panels_per_wing,
            heat_per_panel_kw=round(q_panel, 2),
            coolant_drop_per_panel_k=round(dt_panel, 2),
            panel_mean_temperatures_k=[round(t, 1) for t in panel_temps],
            panel_radiation_estimate_kw=[round(q, 1) for q in panel_rad_kw],
            note="Panel radiation estimate uses local coolant temperature as an upper bound; "
                 "panel surface temperature is lower by the heat-pipe/fin drop (not modelled).",
        ),
        findings=[
            "At 500 K the 260 m2 radiator rejects about %.0f kW if both faces radiate with "
            "view factor 0.85 (margin %.2fx over %.1f kW)." % (q_cap_two, q_cap_two / q_main, q_main),
            "If only one face is effective (F=0.85), capacity falls to %.0f kW; the 260 m2 area "
            "then covers the load without margin (%.2fx)." % (q_cap_one, q_cap_one / q_main),
            "Equilibrium surface temperature for 260 m2 at %.1f kW is %.1f K (two-sided) or %.1f K "
            "(one-sided)." % (q_main, t_eq_two, t_eq_one),
            "Two-sided area required at 500 K is %.1f m2 (%.1f m2 with 20%% margin). "
            "One-sided: %.1f m2 (%.1f m2 with margin)." % (a_req_ref_two, a_req_ref_two_m,
                                                            a_req_ref_one, a_req_ref_one_m),
            "At 400 K the load needs %.0f m2 two-sided, so the existing 260 m2 area would be "
            "insufficient at that lower rejection temperature." % area_required(q_main, 400.0, eps, f_view, t_space, True)[0],
            "EP thruster waste heat (%.1f kW) is rejected locally and is not part of the main loop." % q_ep,
        ],
        limitations=[
            "View factor 0.85, emissivity 0.90 and two-sided radiation are assumptions (A-018).",
            "No orbital environment heat load, albedo, IR backload, fin efficiency or panel-to-panel "
            "shadowing is modelled.",
            "The wing temperature map is a 1-D series-flow coolant estimate, not FE/CFD.",
            "No transient warm-up, freeze or coolant property variation is modelled.",
        ],
        confidence="Medium",
    )
    return out


def plot(res):
    plt = mpl()
    cases = res["temperature_sizing"]
    T = [c["T_k"] for c in cases]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.4))
    ax[0].plot(T, [c["area_two_sided_m2"] for c in cases], "o-", color="#4fd1c5",
               label="Required area, two-sided")
    ax[0].plot(T, [c["area_two_sided_margin20_m2"] for c in cases], "o--", color="#4fd1c5", alpha=0.6,
               label="Two-sided + 20% margin")
    ax[0].plot(T, [c["area_one_sided_m2"] for c in cases], "s-", color="#f6ad55",
               label="Required area, one-sided")
    ax[0].plot(T, [c["area_one_sided_margin20_m2"] for c in cases], "s--", color="#f6ad55", alpha=0.6,
               label="One-sided + 20% margin")
    ax[0].axhline(260, color="#fc8181", ls="--", lw=1.4, label="Existing area 260 m2")
    ax[0].axvline(500, color="#a0aec0", ls=":", lw=1, label="Reference 500 K")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("Radiator surface temperature (K)")
    ax[0].set_ylabel("Area required for 617.5 kW (m2, log)")
    ax[0].set_title("Radiator area vs temperature")
    ax[0].grid(True, which="both", alpha=0.3)
    ax[0].legend(fontsize=7)

    dist = res["wing_temperature_distribution"]
    tp = dist["panel_mean_temperatures_k"]
    ax[1].plot(range(1, len(tp) + 1), tp, "o-", color="#90cdf4", label="Panel mean coolant T (K)")
    ax[1].axhline(500, color="#a0aec0", ls=":", label="500 K reference")
    ax[1].set_xlabel("Panel number along wing (root to tip)")
    ax[1].set_ylabel("Temperature (K)")
    ax[1].set_title("First-order coolant temperature along radiator wing")
    ax[1].grid(True, alpha=0.35)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    save_plot(fig, "02_radiator_sizing")

    # 2D temperature map (2 wings x 12 panels)
    import numpy as np
    fig2, axm = plt.subplots(figsize=(10, 3.4))
    grid = np.array([tp, tp])
    im = axm.imshow(grid, aspect="auto", cmap="inferno", origin="lower")
    axm.set_yticks([0, 1])
    axm.set_yticklabels(["Wing R", "Wing L"])
    axm.set_xticks(range(len(tp)))
    axm.set_xticklabels([str(i + 1) for i in range(len(tp))])
    axm.set_xlabel("Panel position along wing (root -> tip)")
    axm.set_title("First-order radiator coolant temperature distribution (K) - not FE/CFD")
    cbar = fig2.colorbar(im, ax=axm, label="Temperature (K)")
    fig2.tight_layout()
    save_plot(fig2, "03_radiator_temperature_distribution")
    plt.close(fig)
    plt.close(fig2)


if __name__ == "__main__":
    result = compute()
    save_result("thermal_radiator", result)
    plot(result)
    for f in result["findings"]:
        print(" -", f)
