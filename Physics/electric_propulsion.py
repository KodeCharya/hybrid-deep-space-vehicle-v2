#!/usr/bin/env python3
"""Phase 5: physics-based electric propulsion performance calculator.

Equations:
  F    = 2 * eta * P / v_e
  v_e  = Isp * g0
  mdot = F / v_e
  dv   = v_e * ln(m_initial / m_final)

Inputs are conceptual assumptions (A-014, A-015, A-024). The model does not
represent any specific qualified thruster.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import G0, master, save_result, save_plot, mpl


def thruster(P_kwe, eta, isp_s):
    ve = isp_s * G0
    F = 2.0 * eta * P_kwe * 1000.0 / ve
    mdot = F / ve
    return dict(P_kwe=P_kwe, eta=eta, Isp_s=isp_s, ve_m_s=ve, thrust_N=F, mdot_kg_s=mdot)


def compute():
    m = master()
    mb = m["mass_budget"]
    m_wet = mb["wet_mass_kg"]
    m_prop = mb["propellant_xenon_kg"]
    m_dry = m_wet - m_prop
    p_total = m["power_architecture"]["propulsion_allocation_kwe"]

    ion = thruster(20.0, 0.65, 3000.0)
    hall = thruster(12.5, 0.55, 1800.0)
    ion_total = {k: ion[k] * 6 for k in ("thrust_N", "mdot_kg_s", "P_kwe")}
    hall_total = {k: hall[k] * 4 for k in ("thrust_N", "mdot_kg_s", "P_kwe")}
    F = ion_total["thrust_N"] + hall_total["thrust_N"]
    mdot = ion_total["mdot_kg_s"] + hall_total["mdot_kg_s"]
    ve_eff = F / mdot
    isp_eff = ve_eff / G0
    burn_s = m_prop / mdot
    total_impulse = F * burn_s
    dv = ve_eff * math.log(m_wet / (m_wet - m_prop))
    accel = F / m_wet

    reference = dict(
        cluster=[
            dict(name="Ion thruster cluster", count=6, P_each_kwe=20.0, eta=0.65, Isp_s=3000.0,
                 ve_m_s=round(ion["ve_m_s"], 1), thrust_each_N=round(ion["thrust_N"], 4),
                 mdot_each_kg_s=round(ion["mdot_kg_s"], 7), P_total_kwe=120.0,
                 thrust_total_N=round(ion_total["thrust_N"], 4),
                 mdot_total_kg_s=round(ion_total["mdot_kg_s"], 7)),
            dict(name="Hall thruster cluster", count=4, P_each_kwe=12.5, eta=0.55, Isp_s=1800.0,
                 ve_m_s=round(hall["ve_m_s"], 1), thrust_each_N=round(hall["thrust_N"], 4),
                 mdot_each_kg_s=round(hall["mdot_kg_s"], 7), P_total_kwe=50.0,
                 thrust_total_N=round(hall_total["thrust_N"], 4),
                 mdot_total_kg_s=round(hall_total["mdot_kg_s"], 7)),
        ],
        total_P_kwe=p_total,
        total_thrust_N=round(F, 4),
        total_mdot_kg_s=round(mdot, 7),
        total_mdot_kg_per_day=round(mdot * 86400.0, 2),
        effective_ve_m_s=round(ve_eff, 1),
        effective_Isp_s=round(isp_eff, 1),
        wet_mass_kg=m_wet,
        dry_mass_with_margin_kg=round(m_dry, 1),
        propellant_kg=m_prop,
        burn_duration_s=round(burn_s, 0),
        burn_duration_days=round(burn_s / 86400.0, 1),
        total_impulse_Ns=round(total_impulse, 0),
        delta_v_m_s=round(dv, 1),
        initial_acceleration_m_s2=round(accel, 6),
        initial_acceleration_mg=round(accel / G0 * 1000.0, 3),
    )

    # Single-technology comparison at the same electrical power
    tech_power = [100.0, 130.0, 150.0, 170.0, 180.0]
    tech_rows = []
    for p in tech_power:
        ion_f = thruster(p, 0.65, 3000.0)
        hall_f = thruster(p, 0.55, 1800.0)
        tech_rows.append(dict(
            P_kwe=p,
            ion_thrust_N=round(ion_f["thrust_N"], 3), ion_mdot_kg_s=round(ion_f["mdot_kg_s"], 7),
            hall_thrust_N=round(hall_f["thrust_N"], 3), hall_mdot_kg_s=round(hall_f["mdot_kg_s"], 7),
            ion_dv_8t_m_s=round(ion_f["ve_m_s"] * math.log(m_wet / (m_wet - m_prop)), 0),
            hall_dv_8t_m_s=round(hall_f["ve_m_s"] * math.log(m_wet / (m_wet - m_prop)), 0),
        ))

    # Isp sensitivity at fixed 170 kWe and eta = 0.60
    isp_rows = []
    for isp in [1000.0, 1500.0, 1800.0, 2400.0, 3000.0, 3500.0, 4000.0, 5000.0]:
        t = thruster(p_total, 0.60, isp)
        isp_rows.append(dict(
            Isp_s=isp, ve_m_s=round(t["ve_m_s"], 1), thrust_N=round(t["thrust_N"], 3),
            mdot_kg_s=round(t["mdot_kg_s"], 7),
            mdot_kg_per_day=round(t["mdot_kg_s"] * 86400.0, 2),
            burn_days=round(m_prop / t["mdot_kg_s"] / 86400.0, 1),
            delta_v_m_s=round(t["ve_m_s"] * math.log(m_wet / (m_wet - m_prop)), 0),
            impulse_Ns=round(t["thrust_N"] * (m_prop / t["mdot_kg_s"]), 0),
        ))

    out = dict(
        title="Electric propulsion performance",
        model_class="Physics-based performance calculator (algebraic); conceptual thrusters",
        equations=["F = 2 * eta * P / v_e", "v_e = Isp * g0", "mdot = F / v_e",
                   "dv = v_e * ln(m0 / mf)"],
        inputs=dict(P_allocation_kwe=p_total, wet_mass_kg=m_wet, propellant_kg=m_prop,
                    source="A-014, A-015, A-024"),
        reference=reference,
        single_technology_vs_power=tech_rows,
        isp_sensitivity=isp_rows,
        limitations=[
            "Efficiency and Isp values are generic assumptions, not a specific thruster data sheet.",
            "Input power is assumed constant at the full 170 kWe allocation; no part-load or "
            "throttling map is included.",
            "No power-processing-unit efficiency (<100%), plume divergence or lifetime limit is modelled.",
            "Delta-v uses the rocket equation for impulsive-equivalent burn, not a trajectory.",
        ],
        confidence="Low (inputs) / High (algebra)",
    )
    return out


def plot(res):
    plt = mpl()
    ref = res["reference"]
    isp = res["isp_sensitivity"]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].plot([r["Isp_s"] for r in isp], [r["thrust_N"] for r in isp], "o-", color="#4fd1c5", label="Thrust (N)")
    ax[0].set_xlabel("Specific impulse (s)")
    ax[0].set_ylabel("Thrust (N)")
    ax[0].set_title("Thrust vs Isp at 170 kWe, eta = 0.60")
    ax[0].grid(True, alpha=0.35)
    ax0b = ax[0].twinx()
    ax0b.plot([r["Isp_s"] for r in isp], [r["mdot_kg_per_day"] for r in isp], "s--", color="#f6ad55",
              label="Propellant (kg/day)")
    ax0b.set_ylabel("Propellant flow (kg/day)")
    ax[1].plot([r["Isp_s"] for r in isp], [r["delta_v_m_s"] for r in isp], "o-", color="#90cdf4")
    ax[1].axhline(ref["delta_v_m_s"], color="#fc8181", ls="--", label="Cluster reference: %.0f m/s" % ref["delta_v_m_s"])
    ax[1].set_xlabel("Specific impulse (s)")
    ax[1].set_ylabel("Delta-v with 8 t propellant (m/s)")
    ax[1].set_title("Delta-v vs Isp (170 kWe, eta = 0.60)")
    ax[1].grid(True, alpha=0.35)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    save_plot(fig, "04_ep_performance")
    plt.close(fig)


if __name__ == "__main__":
    result = compute()
    save_result("electric_propulsion", result)
    plot(result)
    r = result["reference"]
    print("EP: F=%.3f N, mdot=%.3e kg/s (%.2f kg/day), ve_eff=%.0f m/s, Isp_eff=%.0f s"
          % (r["total_thrust_N"], r["total_mdot_kg_s"], r["total_mdot_kg_per_day"],
             r["effective_ve_m_s"], r["effective_Isp_s"]))
    print("EP: burn=%.1f days, delta-v=%.1f m/s with %.0f kg propellant" % (r["burn_duration_days"], r["delta_v_m_s"], r["propellant_kg"]))
