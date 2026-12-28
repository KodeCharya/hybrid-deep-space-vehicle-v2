#!/usr/bin/env python3
"""Phase 7: solar array and battery energy storage model.

Equations:
  S(r)   = S0 / r_AU^2
  P      = S * A * eta_cell * packing * degradation * losses * cos(theta)
  E_use  = E_nom * DOD ;  t = E_use / P_load
  P_charge = E_nom / t_charge ;  mass = E_nom / specific_energy
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SOLAR_CONSTANT, master, save_result, save_plot, mpl


def array_power_kwe(r_au, area_m2, eta=0.30, packing=0.90, deg_rate=0.025, years=0.0,
                    losses=0.95, cos_theta=1.0):
    s = SOLAR_CONSTANT / (r_au ** 2)
    deg = max(0.0, 1.0 - deg_rate * years)
    p = s * area_m2 * eta * packing * deg * losses * cos_theta
    return s, p / 1000.0


def compute():
    m = master()
    v1 = master()  # geometry from JSON config
    area = 96.0  # 4 wings x 8 m x 3 m
    eta = 0.30
    packing = 0.90
    losses = 0.95
    deg_rate = 0.025
    years = 5.0

    distances = [("Earth 1.0 AU", 1.0), ("Mars 1.524 AU", 1.524), ("Ceres 2.77 AU", 2.77),
                 ("Jupiter 5.204 AU", 5.204), ("Saturn 9.58 AU", 9.58),
                 ("Uranus 19.2 AU", 19.2), ("Neptune 30.1 AU", 30.1)]
    distance_rows = []
    for label, r in distances:
        s, p_bol = array_power_kwe(r, area, eta, packing, deg_rate, 0.0, losses)
        _, p_eol = array_power_kwe(r, area, eta, packing, deg_rate, years, losses)
        distance_rows.append(dict(
            location=label, r_au=r, irradiance_w_m2=round(s, 2),
            power_bol_kwe=round(p_bol, 3), power_eol_5y_kwe=round(p_eol, 3),
            fraction_of_1au=round(p_bol / array_power_kwe(1.0, area, eta, packing, deg_rate, 0.0, losses)[1], 4),
        ))

    # Pointing sensitivity at 1 AU, EOL 5 year
    pointing = []
    for theta_deg in [0.0, 15.0, 30.0, 45.0, 60.0]:
        _, p = array_power_kwe(1.0, area, eta, packing, deg_rate, years, losses, math.cos(math.radians(theta_deg)))
        pointing.append(dict(theta_deg=theta_deg, cos_theta=round(math.cos(math.radians(theta_deg)), 4),
                             power_eol_kwe=round(p, 2)))

    # Battery
    b = dict(nominal_capacity_kwh=100.0, dod=0.80, rte=0.90, specific_energy_wh_kg=120.0)
    usable = b["nominal_capacity_kwh"] * b["dod"]
    delivered = usable * b["rte"]
    critical_load_kw = 1.5 + 0.8  # avionics + comms
    reserve_kwh = 20.0
    charge_power_kw = 20.0  # assumed max charge power (from PM-01)
    battery = dict(
        nominal_capacity_kwh=b["nominal_capacity_kwh"], depth_of_discharge=b["dod"],
        usable_energy_kwh=round(usable, 1), round_trip_efficiency=b["rte"],
        delivered_energy_kwh=round(delivered, 1),
        specific_energy_wh_kg=b["specific_energy_wh_kg"],
        mass_kg=round(b["nominal_capacity_kwh"] * 1000.0 / b["specific_energy_wh_kg"], 1),
        max_charge_power_kw=charge_power_kw,
        min_charge_time_h=round(usable / charge_power_kw, 1),
        critical_load_kw=critical_load_kw,
        critical_endurance_h=round(delivered / critical_load_kw, 1),
        emergency_reserve_kwh=reserve_kwh,
        reserve_endurance_h=round(reserve_kwh * b["rte"] / critical_load_kw, 1),
        full_load_endurance_h=round(usable * b["rte"] / 19.3, 2),
        note="Critical load = avionics 1.5 kW + average comms 0.8 kW. Full load = 19.3 kW auxiliaries.",
    )

    # Consistency: configured nominal solar output (30 kWe) vs calculated BOL/EOL at 1 AU
    configured_nominal = 30.0
    _, p_bol_1au = array_power_kwe(1.0, area, eta, packing, deg_rate, 0.0, losses)
    _, p_eol_1au = array_power_kwe(1.0, area, eta, packing, deg_rate, years, losses)

    out = dict(
        title="Solar array and battery model",
        model_class="Algebraic first-order model with conceptual parameters",
        equations=["S(r) = S0 / r_AU^2 with S0 = 1361 W/m2",
                   "P = S * A * eta_cell * packing * degradation * losses * cos(theta)",
                   "E_usable = E_nom * DOD", "t_endurance = E_usable * RTE / P_load"],
        inputs=dict(area_m2=area, cell_efficiency=eta, packing_factor=packing,
                    wiring_loss_factor=losses, degradation_per_year=deg_rate,
                    mission_years=years, source="A-021, A-010; Geometry from spacecraft_parameters.json"),
        distance_cases=distance_rows,
        pointing_cases=pointing,
        battery=battery,
        consistency=dict(
            configured_nominal_kwe=configured_nominal,
            calculated_bol_1au_kwe=round(p_bol_1au, 2),
            calculated_eol_5y_1au_kwe=round(p_eol_1au, 2),
            comment="Configured 30 kWe lies between BOL (%.1f kWe) and EOL (%.1f kWe) 1 AU values."
                    % (p_bol_1au, p_eol_1au),
        ),
        findings=[
            "Solar output at 1 AU is %.1f kWe BOL and %.1f kWe after 5 years." % (p_bol_1au, p_eol_1au),
            "At Jupiter (5.204 AU) the array gives only %.2f kWe BOL (%.1f%% of 1 AU)." %
            (distance_rows[3]["power_bol_kwe"], distance_rows[3]["fraction_of_1au"] * 100),
            "At Saturn (9.58 AU) output is %.3f kWe; solar power is negligible for outer-planet operation." %
            distance_rows[4]["power_bol_kwe"],
            "Solar power must not be counted as available at outer-planet distances; it is a 1 AU / "
            "inner-system supplement.",
            "Battery provides %.0f kWh usable (%.0f kWh delivered) and about %.1f h at the critical load."
            % (usable, delivered, battery["critical_endurance_h"]),
        ],
        limitations=[
            "Cell efficiency, packing and degradation are assumptions (A-021).",
            "No launch vibration, radiation degradation model beyond linear yearly factor, or "
            "temperature-dependent cell model is included.",
            "No shadowing analysis from the spacecraft body or radiators (cos(theta) only).",
            "Battery model is energy-based, not an electro-thermal cell model.",
        ],
        confidence="Medium (model) / Low (inputs)",
    )
    return out


def plot(res):
    plt = mpl()
    rows = res["distance_cases"]
    r = [x["r_au"] for x in rows]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3))
    ax[0].plot(r, [x["power_bol_kwe"] for x in rows], "o-", color="#4fd1c5", label="BOL")
    ax[0].plot(r, [x["power_eol_5y_kwe"] for x in rows], "s--", color="#90cdf4", label="5 yr EOL")
    ax[0].axhline(30, color="#fc8181", ls=":", label="Configured nominal 30 kWe")
    ax[0].set_xscale("log")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("Heliocentric distance (AU, log)")
    ax[0].set_ylabel("Array output (kWe, log)")
    ax[0].set_title("Solar array output vs distance")
    ax[0].grid(True, which="both", alpha=0.3)
    ax[0].legend(fontsize=8)

    labels = [x["location"] for x in rows]
    vals = [x["power_bol_kwe"] for x in rows]
    colors = ["#4fd1c5" if v > 5 else "#f6ad55" if v > 0.5 else "#fc8181" for v in vals]
    ax[1].barh(labels, vals, color=colors, alpha=0.85)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("Array output BOL (kWe, log)")
    ax[1].set_title("Solar contribution by mission distance")
    ax[1].grid(True, which="both", alpha=0.3, axis="x")
    fig.tight_layout()
    save_plot(fig, "06_solar_battery")
    plt.close(fig)


if __name__ == "__main__":
    result = compute()
    save_result("solar_battery", result)
    plot(result)
    for f in result["findings"]:
        print(" -", f)
