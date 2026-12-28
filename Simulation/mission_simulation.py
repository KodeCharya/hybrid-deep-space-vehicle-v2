#!/usr/bin/env python3
"""Phase 10: heliocentric low-thrust spiral mission simulation (separate environment).

Model: planar heliocentric two-body motion with tangential prograde electric thrust.
State: [r, vr, vt, m] in SI units.
  dr/dt  = vr
  dvr/dt = vt^2 / r - mu_sun / r^2
  dvt/dt = -vr * vt / r + F / m
  dm/dt  = -mdot              (F, mdot constant while propellant remains)
Integration: scipy.integrate.solve_ivp (DOP853, rtol 1e-9).
Initial condition: circular 1 AU heliocentric orbit, wet mass, 8000 kg Xenon.
No planetary gravity assists. This is a conceptual spiral, not an optimised trajectory.
"""
import csv
import math
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Physics"))
from common import AU_M, MU_SUN, SOLAR_CONSTANT, G0, master, save_result, save_plot, mpl, load_json

RES_DIR = os.path.join(ROOT, "Simulation", "results")
os.makedirs(RES_DIR, exist_ok=True)

YEAR_S = 365.25 * 86400.0
V1_AU = math.sqrt(MU_SUN / AU_M)  # 29,784.7 m/s


def ep_parameters():
    ep = load_json(os.path.join(ROOT, "Physics", "results", "electric_propulsion.json"))
    r = ep["reference"]
    return r["total_thrust_N"], r["total_mdot_kg_s"], r["effective_ve_m_s"]


def simulate():
    m = master()
    mb = m["mass_budget"]
    wet = mb["wet_mass_kg"]
    prop = mb["propellant_xenon_kg"]
    m_dry = wet - prop
    F, mdot, ve_eff = ep_parameters()
    t_end = 5.0 * YEAR_S
    r0 = AU_M
    vt0 = math.sqrt(MU_SUN / r0)

    def rhs(t, y):
        r, vr, vt, mass = y
        thrust = F if mass > m_dry + 1e-9 else 0.0
        flow = mdot if mass > m_dry + 1e-9 else 0.0
        a = thrust / mass
        dr = vr
        dvr = vt * vt / r - MU_SUN / (r * r)
        dvt = -vr * vt / r + a
        dm = -flow
        return [dr, dvr, dvt, dm]

    def prop_empty(t, y):
        return y[3] - m_dry

    # Non-terminal: after propellant exhaustion the integrator continues the heliocentric
    # coast with zero thrust to the end of the 5-year window.
    prop_empty.terminal = False
    prop_empty.direction = -1

    def hit(r_target):
        def ev(t, y):
            return y[0] - r_target * AU_M
        ev.terminal = False
        ev.direction = 1
        return ev

    events = [prop_empty] + [hit(r) for r in (1.524, 2.77, 5.204, 9.58, 19.2)]
    t_eval = np.linspace(0, t_end, 4000)
    sol = solve_ivp(rhs, [0, t_end], [r0, 0.0, vt0, wet], method="DOP853",
                    t_eval=t_eval, events=events, rtol=1e-9, atol=[1e-2, 1e-8, 1e-8, 1e-8])
    if not sol.success:
        raise RuntimeError("integration failed: " + sol.message)

    t = sol.t
    r, vr, vt, mass = sol.y
    # Clamp tiny numerical overshoot below the dry mass so propellant use closes exactly.
    mass = np.maximum(mass, m_dry)
    prop_left = np.maximum(mass - m_dry, 0.0)
    prop_used = prop - prop_left
    thrust_hist = np.where(mass > m_dry + 1e-9, F, 0.0)
    dv_cum = ve_eff * np.log(wet / mass)
    r_au = r / AU_M
    v_orb = np.sqrt(vr ** 2 + vt ** 2)
    solar_flux = SOLAR_CONSTANT / r_au ** 2
    # Solar array output (same model as Physics/solar_battery.py: 96 m2, eta 0.30, packing 0.90, losses 0.95, cos=1)
    area = 96.0
    solar_kwe = solar_flux * area * 0.30 * 0.90 * 0.95 / 1000.0
    reactor_net_kwe = m["power_architecture"]["net_available_for_propulsion_kwe"]

    burn = prop_empty
    burn_time_s = float(sol.t_events[0][0]) if len(sol.t_events[0]) else None
    burn_idx = int(np.searchsorted(t, burn_time_s)) if burn_time_s else len(t) - 1
    burn_idx = min(burn_idx, len(t) - 1)

    crossings = {}
    labels = ["Mars_1.524AU", "Ceres_2.77AU", "Jupiter_5.204AU", "Saturn_9.58AU", "Uranus_19.2AU"]
    for lab, ev_t in zip(labels, sol.t_events[1:]):
        crossings[lab] = round(float(ev_t[0]) / 86400.0, 1) if len(ev_t) else None

    # Time markers
    markers = {}
    for yr in (0.5, 1.0, 2.0, 3.0, 5.0):
        idx = int(np.argmin(np.abs(t - yr * YEAR_S)))
        markers["%.1f_yr" % yr] = dict(r_au=round(float(r_au[idx]), 3),
                                      v_orb_km_s=round(float(v_orb[idx]) / 1000.0, 2),
                                      mass_kg=round(float(mass[idx]), 1),
                                      propellant_used_kg=round(float(prop_used[idx]), 1),
                                      cumulative_dv_m_s=round(float(dv_cum[idx]), 1))

    final_dv = float(dv_cum[-1])
    final_r = float(r_au[-1])

    # Edelbaum circular-spiral delta-v reference: dv = |v1 - v2|
    dv_edelbaum_jupiter = V1_AU - math.sqrt(MU_SUN / (5.204 * AU_M))
    dv_edelbaum_saturn = V1_AU - math.sqrt(MU_SUN / (9.58 * AU_M))
    # Propellant needed to match the Edelbaum spiral to Jupiter (rocket equation)
    ratio = math.exp(-dv_edelbaum_jupiter / ve_eff)
    prop_needed_jupiter = wet * (1.0 - ratio)
    # Equivalent circular radius reachable with the available delta-v
    r_equivalent_au = (V1_AU / (V1_AU - final_dv)) ** 2 if final_dv < V1_AU else None

    # CSV timeseries (subsample 1500 points)
    csv_path = os.path.join(RES_DIR, "mission_timeseries.csv")
    step = max(1, len(t) // 1500)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_days", "time_years", "r_au", "r_m", "v_radial_m_s", "v_tangential_m_s",
                    "v_orbital_km_s", "solar_flux_w_m2", "solar_array_kwe", "thrust_N",
                    "mass_kg", "propellant_remaining_kg", "propellant_used_kg", "cumulative_dv_m_s"])
        for i in range(0, len(t), step):
            w.writerow([round(t[i] / 86400.0, 2), round(t[i] / YEAR_S, 4), round(float(r_au[i]), 5),
                        round(float(r[i]), 1), round(float(vr[i]), 2), round(float(vt[i]), 2),
                        round(float(v_orb[i]) / 1000.0, 3), round(float(solar_flux[i]), 3),
                        round(float(solar_kwe[i]), 4), round(float(thrust_hist[i]), 4),
                        round(float(mass[i]), 2), round(float(prop_left[i]), 2),
                        round(float(prop_used[i]), 2), round(float(dv_cum[i]), 2)])

    result = dict(
        title="Heliocentric low-thrust spiral mission simulation",
        model_class="Planar heliocentric two-body ODE with constant tangential EP thrust; "
                    "numerically integrated (DOP853). Not an optimised trajectory.",
        equations=["dr/dt = vr", "dvr/dt = vt^2/r - mu/r^2", "dvt/dt = -vr*vt/r + F/m",
                   "dm/dt = -mdot", "v_circular = sqrt(mu/r)", "dv_edelbaum_spiral = v1 - v2"],
        inputs=dict(initial_orbit="circular heliocentric at 1.0 AU", wet_mass_kg=wet,
                    dry_mass_kg=round(m_dry, 1), propellant_kg=prop, thrust_N=F,
                    mdot_kg_s=mdot, effective_ve_m_s=ve_eff, reactor_net_kwe=reactor_net_kwe,
                    solar_array_area_m2=area, duration_years=5.0,
                    source="Physics/electric_propulsion.json, A-014, A-015, A-019, A-024"),
        integration=dict(method="scipy solve_ivp DOP853", rtol=1e-9, points_returned=len(t)),
        results=dict(
            burn_duration_days=round(burn_time_s / 86400.0, 1) if burn_time_s else None,
            delta_v_total_m_s=round(final_dv, 1),
            propellant_used_kg=round(float(prop_used[-1]), 1),
            final_mass_kg=round(float(mass[-1]), 1),
            distance_at_0p5yr_au=markers["0.5_yr"]["r_au"],
            distance_at_1yr_au=markers["1.0_yr"]["r_au"],
            distance_at_2yr_au=markers["2.0_yr"]["r_au"],
            distance_at_5yr_au=markers["5.0_yr"]["r_au"],
            equivalent_circular_radius_from_dv_au=round(r_equivalent_au, 2) if r_equivalent_au else None,
            crossing_times_days=crossings,
            markers=markers,
            edelbaum_reference=dict(
                dv_spiral_1au_to_jupiter_m_s=round(dv_edelbaum_jupiter, 0),
                dv_spiral_1au_to_saturn_m_s=round(dv_edelbaum_saturn, 0),
                propellant_needed_for_jupiter_spiral_kg=round(prop_needed_jupiter, 0),
            ),
        ),
        findings=[
            "With 8000 kg Xenon at 170 kWe the EP cluster burns for %.0f days and delivers %.0f m/s."
            % ((burn_time_s or 0) / 86400.0, final_dv),
            "After 5 years the spacecraft reaches %.2f AU. Jupiter (5.204 AU) is not reached." % final_r,
            "A circular low-thrust spiral to Jupiter needs about %.0f m/s (Edelbaum reference). "
            "That needs about %.0f kg of Xenon at the current effective exhaust velocity, "
            "not 8000 kg." % (dv_edelbaum_jupiter, prop_needed_jupiter),
            "Outer-planet reach requires more propellant (larger tanks or a tanker), higher Isp, "
            "or a different mission architecture (e.g. gravity assist). Mission feasibility is NOT claimed.",
        ],
        limitations=[
            "Two-body heliocentric dynamics only; no planetary ephemerides, gravity assists, "
            "launch/assembly orbit or planetary capture modelling.",
            "Thrust is always tangential prograde; no steering law optimisation.",
            "Reactor power is assumed constant; solar power is computed for comparison only and is "
            "not used to drive the thrusters.",
            "Ephemeris/SPICE and Tudat were not available in this environment; scipy solve_ivp is the "
            "implemented lower-fidelity alternative.",
        ],
        confidence="Medium (numerical method) / Low (assumptions)",
    )
    save_result("mission_simulation", result)
    save_result("mission_simulation", result)
    return result, dict(t=t, r_au=r_au, v_orb=v_orb, mass=mass, prop_left=prop_left, prop_used=prop_used,
                        thrust=thrust_hist, dv=dv_cum, solar_kwe=solar_kwe, solar_flux=solar_flux,
                        reactor_net=reactor_net_kwe, csv_path=csv_path, burn_time=burn_time_s)


def plots(res, ts):
    plt = mpl()
    t_days = ts["t"] / 86400.0
    # 1. distance + orbital velocity
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3))
    ax[0].plot(t_days, ts["r_au"], color="#4fd1c5", lw=2)
    for r_mark, lab in ((1.524, "Mars"), (5.204, "Jupiter"), (9.58, "Saturn")):
        ax[0].axhline(r_mark, ls=":", lw=1, color="#a0aec0")
        ax[0].text(10, r_mark + 0.12, lab, fontsize=8, color="#c2cede")
    ax[0].set_xlabel("Time (days)")
    ax[0].set_ylabel("Heliocentric distance (AU)")
    ax[0].set_title("Solar distance vs time (spiral, 8 t Xe, 170 kWe)")
    ax[0].grid(True, alpha=0.35)
    if ts["burn_time"]:
        ax[0].axvline(ts["burn_time"] / 86400.0, color="#fc8181", ls="--", lw=1, label="Propellant exhausted")
        ax[0].legend(fontsize=8)
    ax[1].plot(t_days, ts["v_orb"] / 1000.0, color="#90cdf4", lw=2)
    ax[1].set_xlabel("Time (days)")
    ax[1].set_ylabel("Orbital velocity (km/s)")
    ax[1].set_title("Heliocentric orbital velocity vs time")
    ax[1].grid(True, alpha=0.35)
    fig.tight_layout()
    save_plot(fig, "10_mission_distance_velocity")
    plt.close(fig)

    # 2. thrust, propellant, mass
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3))
    ax[0].plot(t_days, ts["thrust"], color="#f6ad55", lw=1.8, label="Thrust (N)")
    ax[0].set_xlabel("Time (days)")
    ax[0].set_ylabel("Thrust (N)")
    ax[0].set_title("Electric propulsion thrust vs time")
    ax[0].grid(True, alpha=0.35)
    ax0b = ax[0].twinx()
    ax0b.plot(t_days, ts["prop_left"], color="#4fd1c5", lw=1.8, label="Xenon remaining (kg)")
    ax0b.set_ylabel("Propellant remaining (kg)")
    ax[1].plot(t_days, ts["mass"], color="#90cdf4", lw=2)
    ax[1].set_xlabel("Time (days)")
    ax[1].set_ylabel("Spacecraft mass (kg)")
    ax[1].set_title("Spacecraft mass vs time")
    ax[1].grid(True, alpha=0.35)
    fig.tight_layout()
    save_plot(fig, "11_mission_thrust_mass")
    plt.close(fig)

    # 3. cumulative delta-v and power vs distance
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3))
    ax[0].plot(t_days, ts["dv"] / 1000.0, color="#4fd1c5", lw=2)
    ax[0].set_xlabel("Time (days)")
    ax[0].set_ylabel("Cumulative delta-v (km/s)")
    ax[0].set_title("Cumulative delta-v from rocket equation (ve_eff = 23.6 km/s)")
    ax[0].grid(True, alpha=0.35)
    r_sorted = np.argsort(ts["solar_flux"])[::-1]
    ax[1].plot(ts["solar_flux"], ts["solar_kwe"], color="#f6ad55", lw=2, label="Solar array (kWe)")
    ax[1].axhline(ts["reactor_net"], color="#4fd1c5", ls="--", lw=1.4, label="Reactor net electric 180.7 kWe")
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("Solar irradiance at spacecraft (W/m2, log)")
    ax[1].set_ylabel("Power (kWe, log)")
    ax[1].set_title("Power available vs solar distance")
    ax[1].grid(True, which="both", alpha=0.3)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    save_plot(fig, "12_mission_delta_v_power")
    plt.close(fig)

    # 4. Power vs distance curve (solar vs reactor constant) as required
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    r_grid = np.linspace(1.0, 10.0, 200)
    solar = (SOLAR_CONSTANT / r_grid ** 2) * 96.0 * 0.30 * 0.90 * 0.95 / 1000.0
    ax.plot(r_grid, solar, color="#f6ad55", lw=2, label="Solar array output")
    ax.axhline(ts["reactor_net"], color="#4fd1c5", lw=2, label="Reactor net electric (constant)")
    ax.set_yscale("log")
    ax.set_xlabel("Heliocentric distance (AU)")
    ax.set_ylabel("Power (kWe, log)")
    ax.set_title("Solar vs nuclear power with distance")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    save_plot(fig, "13_power_vs_distance")
    plt.close(fig)


if __name__ == "__main__":
    res, ts = simulate()
    plots(res, ts)
    r = res["results"]
    print("MISSION: burn %.1f d, dv %.1f m/s, r(1yr)=%.2f AU, r(5yr)=%.2f AU"
          % (r["burn_duration_days"], r["delta_v_total_m_s"], r["distance_at_1yr_au"], r["distance_at_5yr_au"]))
    print("crossings:", r["crossing_times_days"])
    print("Edelbaum:", r["edelbaum_reference"])
    for f in res["findings"]:
        print(" -", f)
