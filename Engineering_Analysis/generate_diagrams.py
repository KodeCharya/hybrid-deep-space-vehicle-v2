#!/usr/bin/env python3
"""Phase 13: engineering flow diagrams (matplotlib schematics with real numbers).

Outputs to Engineering_Analysis/plots/:
  14_power_flow_diagram.png
  15_thermal_flow_diagram.png
  16_structural_load_path.png
  17_solar_electrical_architecture.png
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Physics"))
from common import mpl, save_plot, load_json

RES = os.path.join(ROOT, "Physics", "results")
M = load_json(os.path.join(ROOT, "Configuration", "master_parameters.json"))
RP = load_json(os.path.join(RES, "reactor_power.json"))
TR = load_json(os.path.join(RES, "thermal_radiator.json"))
EP = load_json(os.path.join(RES, "electric_propulsion.json"))
SB = load_json(os.path.join(RES, "solar_battery.json"))
FE = load_json(os.path.join(RES, "structural_fe.json"))
BU = load_json(os.path.join(RES, "budgets.json"))
MS = load_json(os.path.join(RES, "mission_simulation.json"))


def box(ax, xy, w, h, title, sub="", color="#1c3350", edge="#4fd1c5", fs=9):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((xy[0], xy[1]), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec=edge, lw=1.4))
    ax.text(xy[0] + w / 2, xy[1] + h * 0.62, title, ha="center", va="center", fontsize=fs,
            color="#ffffff", fontweight="bold")
    if sub:
        ax.text(xy[0] + w / 2, xy[1] + h * 0.30, sub, ha="center", va="center", fontsize=fs - 1.5,
                color="#c9d6e6")


def arrow(ax, p1, p2, label="", color="#4fd1c5", rad=0.0, ls="-", fs=8):
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14, lw=1.6,
                                 color=color, connectionstyle="arc3,rad=%.2f" % rad, ls=ls))
    if label:
        ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.12, label, ha="center", va="bottom",
                fontsize=fs, color=color)


def power_flow():
    plt = mpl()
    fig, ax = plt.subplots(figsize=(13, 6.2))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.set_title("ELECTRICAL POWER FLOW - reference point (200 kWe gross, 800 kWth reactor)", fontsize=12)
    box(ax, (0.2, 4.6), 2.0, 1.1, "FISSION REACTOR", "R-01\n800 kWth (assumption)", edge="#f6ad55")
    box(ax, (2.7, 4.6), 2.1, 1.1, "POWER CONVERSION", "PC-01 Brayton x4\neta = 25% -> 200 kWe", edge="#f6ad55")
    box(ax, (2.7, 2.6), 2.1, 1.0, "WASTE HEAT", "600 kW -> radiator\nRD-01, 260 m2", edge="#fc8181", color="#3a1f24")
    box(ax, (5.4, 4.6), 1.9, 1.1, "CONDITIONING", "PCS-01 x4", edge="#4fd1c5")
    box(ax, (7.8, 4.2), 2.0, 1.9, "PMAD BUS", "PM-01, 800 VDC\n(600-1000 Vdc design window)", edge="#4fd1c5")
    box(ax, (10.4, 5.2), 2.8, 1.1, "ELECTRIC PROPULSION", "EP-01: 170 kWe allocated\nIon 120 + Hall 50 kWe\nF=%.2f N, Isp_eff=%.0f s"
        % (EP["reference"]["total_thrust_N"], EP["reference"]["effective_Isp_s"]), edge="#90cdf4", fs=8)
    box(ax, (10.4, 3.4), 2.8, 1.3, "AUXILIARIES 19.3 kWe", "pumps 8.0 | PMAD loss 4.0\npayload 3.0 | batt chg 2.0\navionics 1.5 | comms 0.8",
        edge="#a0aec0", fs=7.5)
    box(ax, (10.4, 1.9), 2.8, 1.0, "SPARE MARGIN 10.7 kWe", "unallocated", edge="#a0aec0", fs=8)
    box(ax, (7.8, 1.2), 2.0, 1.3, "SOLAR ARRAY", "SA-01, 96 m2, 4 wings\n33.5 kWe BOL at 1 AU\n1.24 kWe at Jupiter",
        edge="#f6ad55", fs=7.5)
    box(ax, (5.4, 1.2), 1.9, 1.3, "BATTERY", "ES-01 100 kWh\n80 kWh usable, RTE 0.90\n2.0 kWe charge allowance",
        edge="#4fd1c5", fs=7.5)
    arrow(ax, (2.2, 5.15), (2.7, 5.15), "800 kWth", color="#f6ad55")
    arrow(ax, (3.75, 4.6), (3.75, 3.6), "600 kWth", color="#fc8181")
    arrow(ax, (4.8, 5.15), (5.4, 5.15), "200 kWe", color="#4fd1c5")
    arrow(ax, (7.3, 5.15), (7.8, 5.15), "", color="#4fd1c5")
    arrow(ax, (9.8, 5.45), (10.4, 5.75), "170 kWe", color="#90cdf4")
    arrow(ax, (9.8, 5.0), (10.4, 4.05), "19.3 kWe", color="#a0aec0")
    arrow(ax, (9.8, 4.6), (10.4, 2.5), "10.7 kWe", color="#a0aec0", ls="--")
    arrow(ax, (8.8, 2.5), (8.8, 4.2), "1 AU only (dashed)", color="#f6ad55", ls="--")
    arrow(ax, (7.3, 1.85), (7.8, 1.85), "bi-directional", color="#4fd1c5", ls="--")
    ax.text(0.2, 0.25,
            "Energy balance: 200 kWe gross = 19.3 aux + 170.0 EP + 10.7 spare kWe (closes, residual 0).\n"
            "Solar power is NOT available at outer-planet distance: use reactor balance only beyond ~2 AU.\n"
            "Sources: Physics/results/reactor_power.json, budgets.json, solar_battery.json, master_parameters.json",
            fontsize=8, color="#c9d6e6")
    fig.tight_layout()
    save_plot(fig, "14_power_flow_diagram")
    plt.close(fig)


def thermal_flow():
    plt = mpl()
    fig, ax = plt.subplots(figsize=(13, 6.0))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    tr = TR["existing_radiator"]
    cl = TR["coolant_loop"]
    ax.set_title("THERMAL FLOW - heat sources, loops and rejection (682 kW total; 617.5 kW main loop)", fontsize=12)
    box(ax, (0.2, 4.4), 2.2, 1.2, "REACTOR + CONVERSION", "800 kWth -> 200 kWe\nwaste heat 600 kW", edge="#f6ad55")
    box(ax, (3.0, 4.4), 2.4, 1.2, "SECONDARY LOOP", "FI-02: %.0f K in / %.0f K out\nmdot %.1f kg/s, cp 2400 J/kgK\ndT %.0f K"
        % (cl["T_in_k"], cl["T_out_k"], cl["mdot_kg_s"], cl["deltaT_k"]), edge="#4fd1c5", fs=7.5)
    box(ax, (6.0, 4.2), 2.6, 1.6, "RADIATOR RD-01", "260 m2, eps 0.90, F 0.85\n617.5 kW main loop\nT_eq %.0f K (2-sided) / %.0f K (1-sided)"
        % (tr["equilibrium_T_two_sided_k"], tr["equilibrium_T_one_sided_k"]), edge="#f6ad55", fs=7.5)
    box(ax, (9.6, 4.2), 3.5, 1.6, "SPACE SINK 3 K", "Q = eps * sigma * A * (T^4 - T_space^4)\nCapacity at 500 K: %.0f kW (2-sided), %.0f kW (1-sided)\nArea needed at 500 K: %.1f m2 (2-sided), %.1f m2 (1-sided)"
        % (tr["capacity_two_sided_kw"], tr["capacity_one_sided_kw"],
           tr["area_required_two_sided_at_Tref_m2"], tr["area_required_one_sided_at_Tref_m2"]),
        edge="#90cdf4", fs=7)
    box(ax, (0.2, 2.2), 2.2, 1.3, "ELECTRONICS HEAT", "PMAD 4.0 | pumps 8.0\npayload 3.0 | avionics 1.5\ncomms 0.8 | battery 0.2 kW",
        edge="#4fd1c5", fs=7.5)
    box(ax, (3.0, 2.2), 2.4, 1.3, "EP THRUSTER HEAT", "64.5 kW local waste\n(170 kWe in, beam 105.5 kW)\nrejected at thrusters,\nnot in main loop",
        edge="#fc8181", color="#3a1f24", fs=7.5)
    box(ax, (6.0, 2.2), 2.6, 1.3, "THRUSTER LOCAL RADIATION", "64.5 kW via thruster mounts /\nvehicle skin (not modelled in detail)",
        edge="#fc8181", color="#3a1f24", fs=7.5)
    arrow(ax, (2.4, 5.0), (3.0, 5.0), "600 kW", color="#f6ad55")
    arrow(ax, (5.4, 5.0), (6.0, 5.0), "617.5 kW", color="#4fd1c5")
    arrow(ax, (8.6, 5.0), (9.6, 5.0), "radiation", color="#90cdf4")
    arrow(ax, (2.4, 2.85), (5.6, 4.4), "17.5 kW", color="#4fd1c5", rad=-0.15)
    arrow(ax, (2.4, 3.0), (3.0, 3.0), "beam 105.5 kWe", color="#90cdf4")
    arrow(ax, (5.4, 2.85), (6.0, 2.85), "64.5 kW", color="#fc8181")
    ax.text(0.2, 0.55,
            "First-order lumped model only - NOT CFD/FE. Assumptions A-018 (eps 0.90, F 0.85, 3 K sink, two-sided).\n"
            "Findings: 260 m2 is sufficient at 500 K two-sided (2.28x margin). One-sided margin is only 1.14x, and 20% margin\n"
            "policy would need 273 m2. Below ~407 K (two-sided) the 260 m2 area is insufficient for 617.5 kW.",
            fontsize=8, color="#c9d6e6")
    fig.tight_layout()
    save_plot(fig, "15_thermal_flow_diagram")
    plt.close(fig)


def load_path():
    plt = mpl()
    fig, ax = plt.subplots(figsize=(13, 5.6))
    ax.set_xlim(-30, 40)
    ax.set_ylim(-5, 5.5)
    ax.set_title("STRUCTURAL LOAD PATH - 44 m truss bar-FE model (76 nodes, 220 bar elements)", fontsize=12)
    # truss schematic
    x0, x1 = -22.0, 22.0
    h = 1.1
    for y in (h, -h):
        ax.plot([x0, x1], [y, y], color="#c2cede", lw=3)
    for i in range(19):
        xi = x0 + 44.0 / 18 * i
        ax.plot([xi, xi], [-h, h], color="#7f93ad", lw=1.2)
        if i < 18:
            xj = x0 + 44.0 / 18 * (i + 1)
            s = 1 if i % 2 == 0 else -1
            ax.plot([xi, xj], [-s * h, s * h], color="#4a5f7a", lw=0.8, alpha=0.7)
    # vehicle blocks
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    def blk(x, w, hgt, label, color):
        ax.add_patch(FancyBboxPatch((x - w / 2, -hgt / 2), w, hgt, boxstyle="round,pad=0.02",
                                    fc=color, ec="#e6edf5", alpha=0.85))
        ax.text(x, 0, label, ha="center", va="center", fontsize=7.5, color="#0b1220", fontweight="bold")
    blk(-25.2, 6.2, 3.0, "PAYLOAD BUS\n(-X fixed end)", "#90cdf4")
    blk(21.0, 2.6, 2.4, "PC/SHIELD", "#f6ad55")
    blk(26.2, 4.8, 2.6, "REACTOR", "#f6ad55")
    blk(30.0, 2.4, 2.2, "EP RING", "#4fd1c5")
    blk(10.5, 8.0, 1.2, "RADIATORS x2", "#fc8181")
    blk(-10.5, 6.0, 1.0, "SOLAR x4", "#a0aec0")
    # forces
    ax.add_patch(FancyArrowPatch((33.0, 0), (37.0, 0), arrowstyle="-|>", mutation_scale=20, lw=2.5, color="#4fd1c5"))
    ax.text(33.2, 0.9, "Engine thrust / 1 g axial load case\nF = %.0f kN at +X tip (compression in truss)" % (FE["load_cases"]["axial_1g"]["total_load_N"] / 1000.0),
            fontsize=8, color="#4fd1c5")
    ax.add_patch(FancyArrowPatch((-27.0, -2.8), (-27.0, -4.4), arrowstyle="-|>", mutation_scale=16, lw=2, color="#90cdf4"))
    ax.text(-27.0, -5.0, "reaction at payload interface", fontsize=8, color="#90cdf4", ha="center")
    # CoM marker
    ax.axvline(BU["centre_of_mass"]["com_m"][0], color="#fc8181", ls="--", lw=1.4)
    ax.text(BU["centre_of_mass"]["com_m"][0] + 0.5, 4.3,
            "CoM x = %.2f m (wet mass %.2f t)" % (BU["centre_of_mass"]["com_m"][0], BU["mass_budget"]["wet_mass_t"]),
            color="#fc8181", fontsize=9)
    ax.text(-29.5, -4.3,
            "Axial 1 g case: max compression %.0f MPa (allowable %.0f MPa) -> PASS; tip deflection %.1f mm; Euler buckling margin %.2f\n"
            "Lateral 0.2 g case: %.0f MPa -> FAIL vs conceptual allowable; %.2f m tip deflection -> limit lateral manoeuvre load or stiffen truss\n"
            "Thermal expansion (100 K, free): CFRP %.1f mm, aluminium %.0f mm over 44 m. Solver: NumPy bar FEM (not certified FEA)."
            % (FE["design_assessment"]["axial_1g"]["max_stress_MPa"], FE["design_assessment"]["axial_1g"]["allowable_MPa"],
               FE["design_assessment"]["axial_1g"]["deflection_mm"], FE["buckling_check"]["buckling_margin"],
               FE["design_assessment"]["lateral_0p2g"]["max_stress_MPa"], FE["design_assessment"]["lateral_0p2g"]["deflection_mm"] / 1000.0,
               FE["thermal_expansion"]["cfrp_axial_expansion_mm"], FE["thermal_expansion"]["aluminium_expansion_mm"]),
            fontsize=7.5, color="#c9d6e6")
    ax.set_xlabel("Spacecraft X (m)   [-X payload | +X reactor and propulsion]")
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    save_plot(fig, "16_structural_load_path")
    plt.close(fig)


def solar_arch():
    plt = mpl()
    fig, ax = plt.subplots(figsize=(13, 5.8))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("SOLAR ARRAY ELECTRICAL ARCHITECTURE (96 m2, 4 wings x 24 m2)", fontsize=12)
    box(ax, (0.2, 4.4), 2.5, 1.3, "SOLAR CELLS", "III-V multi-junction\neta 30%, packing 0.90\n4 wings x (4 x 3 panels)", edge="#f6ad55")
    box(ax, (3.1, 4.4), 2.4, 1.3, "STRINGS / BUSBARS", "cover glass, 2 busbars/cell\ninterconnect strips, harness\nloss factor 0.95",
        edge="#90cdf4", fs=8)
    box(ax, (5.9, 4.4), 2.2, 1.3, "SADA", "rotary drive per wing\nslip ring, bearing, motor", edge="#4fd1c5", fs=8)
    box(ax, (8.5, 4.4), 2.0, 1.3, "PMAD BUS", "PM-01 800 VDC\nsolar input 150 Vdc\nassumed", edge="#4fd1c5", fs=8)
    box(ax, (8.5, 2.2), 2.0, 1.3, "BATTERY ES-01", "100 kWh, 80% DOD\nRTE 0.90, 120 Wh/kg\n833 kg", edge="#4fd1c5", fs=8)
    box(ax, (11.0, 4.4), 2.3, 1.3, "HOUSEKEEPING", "avionics 1.5\ncomms 0.8 (2.5 peak)\npayload 3.0 kWe", edge="#a0aec0", fs=8)
    box(ax, (0.2, 1.4), 5.5, 2.1, "POWER VS HELIOCENTRIC DISTANCE  P = S0/r^2 * A * eta * packing * degradation * losses * cos(theta)",
        "1 AU: 33.5 kWe BOL, 29.3 kWe after 5 yr (2.5%/yr degradation)\n"
        "1.524 AU Mars: 14.4 kWe | 2.77 AU Ceres: 4.4 kWe | 5.204 AU Jupiter: 1.24 kWe\n"
        "9.58 AU Saturn: 0.365 kWe | 30.1 AU Neptune: 0.037 kWe\n"
        "Configured nominal 30 kWe lies between BOL and EOL at 1 AU.",
        edge="#f6ad55", fs=7.5)
    box(ax, (6.2, 1.4), 4.1, 2.1, "BATTERY ENERGY BUDGET",
        "Nominal 100 kWh; usable 80 kWh (DOD 80%)\nDelivered 72 kWh (RTE 0.90)\n"
        "Critical load 2.3 kWe -> 31.3 h endurance\nReserve 20 kWh -> 7.8 h at critical load\n"
        "Charge time at 20 kW: 4.0 h\nMission reach (8 t Xe, 170 kWe): 2.50 AU at 5 yr",
        edge="#4fd1c5", fs=7.5)
    box(ax, (10.6, 1.4), 2.7, 2.1, "LIMITATIONS",
        "No shadowing analysis\nNo radiation dose model\nNo cell thermal model\n"
        "Solar is a 1 AU / inner-system\nsupplement only - not usable\nfor Jupiter/Saturn cruise",
        edge="#fc8181", color="#3a1f24", fs=7.5)
    arrow(ax, (2.7, 5.05), (3.1, 5.05), color="#f6ad55")
    arrow(ax, (5.5, 5.05), (5.9, 5.05), color="#90cdf4")
    arrow(ax, (8.1, 5.05), (8.5, 5.05), color="#4fd1c5")
    arrow(ax, (9.5, 4.4), (9.5, 3.5), "charge", color="#4fd1c5")
    arrow(ax, (10.5, 5.05), (11.0, 5.05), color="#a0aec0")
    fig.tight_layout()
    save_plot(fig, "17_solar_electrical_architecture")
    plt.close(fig)


if __name__ == "__main__":
    power_flow()
    thermal_flow()
    load_path()
    solar_arch()
    print("DIAGRAMS_DONE")
