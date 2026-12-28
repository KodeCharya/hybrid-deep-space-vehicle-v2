#!/usr/bin/env python3
"""Phase 3: simplified reactor / power-conversion thermodynamic model.

Equation:  P_thermal = P_electric / eta
           P_waste   = P_thermal - P_electric
           P_net_prop = P_electric - P_auxiliaries   (capped by EP allocation)

This is a 0-D energy balance only. It does not model neutron transport,
criticality, fuel geometry or a validated Brayton cycle.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import master, save_result, save_plot, mpl


def compute():
    m = master()
    ref = m["power_architecture"]["reference"]
    p_th = ref["reactor_thermal_kwth"]
    eta_ref = ref["conversion_efficiency"]
    aux = m["power_architecture"]["auxiliaries_total_kwe"]
    ep_alloc = m["power_architecture"]["propulsion_allocation_kwe"]

    eta_cases = [0.20, 0.25, 0.30, 0.35, 0.40]
    rows = []
    for eta in eta_cases:
        p_e = p_th * eta
        waste = p_th - p_e
        net = p_e - aux
        ep_used = min(ep_alloc, max(net, 0.0))
        rows.append(dict(
            eta=eta,
            P_thermal_kwth=p_th,
            P_electric_gross_kwe=round(p_e, 2),
            P_waste_heat_kwth=round(waste, 2),
            P_aux_kwe=aux,
            P_net_available_kwe=round(net, 2),
            P_ep_allocated_kwe=round(ep_used, 2),
            P_spare_kwe=round(net - ep_used, 2),
            meets_200kwe_target=bool(p_e >= 200.0),
        ))

    # Reverse sizing: thermal power needed for a target gross electric output.
    targets = [50.0, 100.0, 150.0, 200.0, 250.0, 300.0]
    size_rows = []
    for target in targets:
        size_rows.append(dict(
            P_electric_target_kwe=target,
            P_thermal_required_kwth={"eta_0.20": round(target / 0.20, 1),
                                     "eta_0.25": round(target / 0.25, 1),
                                     "eta_0.30": round(target / 0.30, 1),
                                     "eta_0.35": round(target / 0.35, 1)},
        ))

    # Reference case result
    p_e_ref = p_th * eta_ref
    waste_ref = p_th - p_e_ref
    net_ref = p_e_ref - aux

    out = dict(
        title="Reactor and power conversion energy balance",
        model_class="0-D energy balance (first-order); NOT a reactor physics analysis",
        equations=["P_thermal = P_electric / eta", "P_waste = P_thermal - P_electric",
                   "P_net_available = P_electric - P_auxiliaries"],
        inputs=dict(P_thermal_kwth=p_th, eta_reference=eta_ref, P_aux_kwe=aux,
                    EP_allocation_kwe=ep_alloc, source="A-004, power_budget.csv"),
        reference_case=dict(P_electric_gross_kwe=round(p_e_ref, 2),
                            P_waste_heat_kwth=round(waste_ref, 2),
                            P_aux_kwe=aux,
                            P_net_available_kwe=round(net_ref, 2),
                            P_ep_allocated_kwe=min(ep_alloc, net_ref),
                            P_spare_kwe=round(net_ref - min(ep_alloc, net_ref), 2)),
        efficiency_sensitivity=rows,
        thermal_sizing=size_rows,
        limitations=[
            "Reactor thermal power and efficiency are conceptual assumptions (A-004).",
            "No neutronics, criticality, fuel geometry or decay heat model is included.",
            "Brayton cycle part-load performance, recuperator effectiveness and radiator temperature "
            "coupling are not modelled. A validated Brayton code is required for real design.",
            "Auxiliary load is assumed constant and independent of operating point.",
        ],
        confidence="Low (inputs) / Medium (algebra)",
    )
    return out


def plot(res):
    plt = mpl()
    rows = res["efficiency_sensitivity"]
    etas = [r["eta"] * 100 for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].plot(etas, [r["P_electric_gross_kwe"] for r in rows], "o-", color="#4fd1c5", label="Gross electric")
    ax[0].plot(etas, [r["P_waste_heat_kwth"] for r in rows], "s-", color="#f6ad55", label="Waste heat")
    ax[0].plot(etas, [r["P_net_available_kwe"] for r in rows], "^-", color="#90cdf4", label="Net available")
    ax[0].axhline(170, color="#fc8181", ls="--", lw=1, label="EP allocation 170 kWe")
    ax[0].set_xlabel("Conversion efficiency (%)")
    ax[0].set_ylabel("Power (kW)")
    ax[0].set_title("800 kWth reactor: power split vs efficiency")
    ax[0].grid(True, alpha=0.35)
    ax[0].legend(fontsize=8)

    ax[1].bar([str(r["eta"]) for r in rows], [r["P_waste_heat_kwth"] for r in rows],
              color="#f6ad55", alpha=0.85, label="Waste heat (kW)")
    ax2 = ax[1].twinx()
    ax2.plot([str(r["eta"]) for r in rows], [r["P_net_available_kwe"] for r in rows],
             "o-", color="#4fd1c5", label="Net avail (kWe)")
    ax2.set_ylabel("Net available (kWe)")
    ax[1].set_xlabel("Conversion efficiency")
    ax[1].set_ylabel("Waste heat (kWth)")
    ax[1].set_title("Waste heat and useful electric power")
    ax[1].grid(True, alpha=0.35, axis="y")
    fig.tight_layout()
    save_plot(fig, "01_reactor_power_balance")
    plt.close(fig)


if __name__ == "__main__":
    result = compute()
    save_result("reactor_power", result)
    plot(result)
    print("Reactor reference:", result["reference_case"])
