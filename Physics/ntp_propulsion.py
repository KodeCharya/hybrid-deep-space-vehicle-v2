#!/usr/bin/env python3
"""Phase 6: optional nuclear thermal propulsion (NTP) high-level performance.

Separate optional propulsion architecture. It is NOT combined with the electric
propulsion operating model. No reactor internals, fuel loading or startup
procedures are modelled.

Equations:  F = mdot * v_e ;  Isp = F / (mdot * g0) ;  v_e = Isp * g0
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import G0, master, save_result, save_plot, mpl


def compute():
    m = master()
    dry = m["mass_budget"]["dry_mass_kg"] + m["mass_budget"]["margin_kg"]
    ntp_mass = 2500.0
    tank_vol = 7.24                       # m3, from 1.2 m radius sphere (4/3 pi r^3)
    lh2_density = 70.8                    # kg/m3 liquid hydrogen at ~20 K
    prop = tank_vol * lh2_density

    cases = []
    for (thrust_kn, isp) in [(10.0, 900.0), (10.0, 800.0), (10.0, 1000.0),
                             (25.0, 900.0), (50.0, 900.0), (100.0, 900.0)]:
        ve = isp * G0
        F = thrust_kn * 1000.0
        mdot = F / ve
        burn = prop / mdot
        m0 = dry + ntp_mass + prop
        mf = m0 - prop
        dv = ve * math.log(m0 / mf)
        impulse = F * burn
        thermal_power_mw = 0.5 * mdot * ve ** 2 / 1e6  # jet power, lower bound on thermal power
        cases.append(dict(
            thrust_kN=thrust_kn, Isp_s=isp, ve_m_s=round(ve, 1), mdot_kg_s=round(mdot, 4),
            propellant_kg=round(prop, 1), burn_duration_s=round(burn, 1),
            total_impulse_Ns=round(impulse, 0),
            stack_wet_mass_kg=round(m0, 1), delta_v_m_s=round(dv, 1),
            jet_power_MW=round(thermal_power_mw, 2),
        ))

    ref = cases[0]
    out = dict(
        title="Optional NTP module performance (separate configuration)",
        model_class="High-level idealised performance calculator",
        equations=["F = mdot * v_e", "Isp = F / (mdot * g0)", "v_e = Isp * g0",
                   "dv = v_e * ln(m0 / mf)"],
        inputs=dict(
            module_dry_mass_kg=ntp_mass,
            primary_vehicle_dry_with_margin_kg=round(dry, 1),
            tank_volume_m3=tank_vol, lh2_density_kg_m3=lh2_density,
            propellant_kg=round(prop, 1),
            note="NTP module is separate and excluded from primary wet mass. Not combined with EP.",
        ),
        reference_case=ref,
        sensitivity=cases,
        limitations=[
            "Thrust, Isp and tank assumptions are conceptual (A-016).",
            "Jet power is a lower bound on reactor thermal power; no thermal-hydraulic engine model.",
            "The 7.24 m3 tank holds only ~513 kg LH2, which gives a very small delta-v by itself; "
            "the optional module is shown as an architecture demonstrator only.",
            "No reactor internals, fuel geometry, neutronics or operational procedures are generated.",
        ],
        confidence="Low",
    )
    return out


def plot(res):
    plt = mpl()
    cases = res["sensitivity"]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].plot([c["Isp_s"] for c in cases[:3]], [c["delta_v_m_s"] for c in cases[:3]], "o-", color="#4fd1c5")
    ax[0].set_xlabel("Specific impulse (s)")
    ax[0].set_ylabel("Delta-v (m/s)")
    ax[0].set_title("NTP delta-v vs Isp (10 kN, 513 kg LH2)")
    ax[0].grid(True, alpha=0.35)
    ax[1].plot([c["thrust_kN"] for c in cases[2:]], [c["burn_duration_s"] for c in cases[2:]], "s-", color="#f6ad55")
    ax[1].set_xlabel("Thrust (kN)")
    ax[1].set_ylabel("Burn duration (s)")
    ax[1].set_title("NTP burn duration vs thrust (Isp = 900 s)")
    ax[1].grid(True, alpha=0.35)
    fig.tight_layout()
    save_plot(fig, "05_ntp_performance")
    plt.close(fig)


if __name__ == "__main__":
    result = compute()
    save_result("ntp_propulsion", result)
    plot(result)
    print("NTP reference:", result["reference_case"])
