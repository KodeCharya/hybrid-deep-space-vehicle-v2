#!/usr/bin/env python3
"""Phase 8: truss structural analysis with a linear-elastic 3-D bar-element FE model.

Solver: direct stiffness method implemented with NumPy (no external FEA package
is installed on this machine; CalculiX/Abaqus are not available). This is a real
numerical solve of an idealised pin-jointed bar model, NOT a visual simulation.
It does not model bending stiffness of joints, welds, bolts, buckling modes,
or dynamics.

Model:
  - 4 longerons, 19 frame stations, 4 diagonal faces, 18 bays, 44 m length
  - Material: carbon-fibre composite tube, E = 70 GPa, rho = 1600 kg/m3
  - Boundary condition: station 0 (x = -22 m, payload end) fixed in all DOF
  - Load case A: 1.0 g axial at +X end distributed over 4 corner nodes
  - Load case B: 0.2 g lateral (Z) at +X end distributed over 4 corner nodes
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import G0, master, save_result, save_plot, mpl

E = 70.0e9          # Pa, effective CFRP tube modulus (assumption)
RHO = 1600.0        # kg/m3, CFRP
SIGMA_ALLOW = 250.0e6  # Pa, conceptual compressive allowable (assumption)

LONGERON_X = 44.0
HALF = 1.1
NBAYS = 18
BAY = LONGERON_X / NBAYS
A_LONG = 0.0012     # m2, 100 x 100 x 3 mm CFRP square tube
A_FRAME = 0.0004
A_DIAG = 0.0003
I_LONG = 1.829e-6   # m4, 100 x 100 x 3 mm square tube
K_EFF = 1.0         # effective length factor (pin-pin)


def build_truss():
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    nodes = []
    for i in range(NBAYS + 1):
        x = -LONGERON_X / 2 + i * BAY
        for sy, sz in corners:
            nodes.append([x, sy * HALF, sz * HALF])
    nodes = np.array(nodes, dtype=float)

    def nid(i, c):
        return i * 4 + c

    elements = []
    # longerons
    for i in range(NBAYS):
        for c in range(4):
            elements.append((nid(i, c), nid(i + 1, c), "longeron", A_LONG))
    # frames
    for i in range(NBAYS + 1):
        for c in range(4):
            elements.append((nid(i, c), nid(i, (c + 1) % 4), "frame", A_FRAME))
    # diagonals (alternating zig-zag on 4 faces)
    for i in range(NBAYS):
        s = 1 if i % 2 == 0 else -1
        for c in range(4):
            a, b = (c, (c + 1) % 4) if s > 0 else ((c + 1) % 4, c)
            elements.append((nid(i, a), nid(i + 1, b), "diagonal", A_DIAG))
    return nodes, elements


def solve(nodes, elements, fixed_nodes, loads):
    """3-D bar element direct stiffness solver. Returns displacement, axial force, stress per element."""
    n = len(nodes)
    ndof = 3 * n
    K = np.zeros((ndof, ndof))
    geom = []
    mass = 0.0
    for (i, j, group, area) in elements:
        xi, xj = nodes[i], nodes[j]
        d = xj - xi
        L = float(np.linalg.norm(d))
        c = d / L
        geom.append((i, j, group, area, L, c))
        mass += RHO * area * L
        k = (E * area / L) * np.outer(c, c)
        idx = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
        for a in range(3):
            for b in range(3):
                K[idx[a], idx[b]] += k[a, b]
                K[idx[a], idx[3 + b]] -= k[a, b]
                K[idx[3 + a], idx[b]] -= k[a, b]
                K[idx[3 + a], idx[3 + b]] += k[a, b]
    fixed = []
    for node in fixed_nodes:
        fixed += [3 * node, 3 * node + 1, 3 * node + 2]
    free = [d for d in range(ndof) if d not in set(fixed)]
    F = np.zeros(ndof)
    for node, fvec in loads.items():
        F[3 * node:3 * node + 3] += np.array(fvec, dtype=float)
    u = np.zeros(ndof)
    Kff = K[np.ix_(free, free)]
    uf = np.linalg.solve(Kff, F[free])
    u[free] = uf
    reactions = K @ u - F
    elem = []
    for (i, j, group, area, L, c) in geom:
        du = u[3 * j:3 * j + 3] - u[3 * i:3 * i + 3]
        strain = float(np.dot(c, du) / L)
        stress = E * strain
        force = stress * area
        elem.append(dict(i=int(i), j=int(j), group=group, area=area, length=L,
                         axial_force_N=force, stress_Pa=stress))
    return u, elem, mass, reactions


def compute():
    m = master()
    wet = m["mass_budget"]["wet_mass_kg"]
    nodes, elements = build_truss()
    fixed_nodes = [0, 1, 2, 3]
    tip_nodes = [72, 73, 74, 75]

    f_axial = wet * G0            # 1.0 g axial
    f_lateral = 0.2 * wet * G0    # 0.2 g lateral
    # Engine thrust at the +X end puts the truss in compression: tip load is -X with the
    # payload end (-X) fixed.
    loads_A = {n: [-f_axial / 4.0, 0.0, 0.0] for n in tip_nodes}
    loads_B = {n: [0.0, 0.0, f_lateral / 4.0] for n in tip_nodes}

    results = {}
    for name, loads in (("axial_1g", loads_A), ("lateral_0.2g", loads_B)):
        u, elem, mass, reactions = solve(nodes, elements, fixed_nodes, loads)
        mag = np.linalg.norm(u.reshape(-1, 3), axis=1)
        max_disp = float(mag.max())
        max_disp_node = int(np.argmax(mag))
        stresses = np.array([e["stress_Pa"] for e in elem])
        forces = np.array([e["axial_force_N"] for e in elem])
        idx_max_comp = int(np.argmax(-forces))
        idx_max_tens = int(np.argmax(forces))
        results[name] = dict(
            total_load_N=float(sum(sum(v) for v in loads.values())),
            max_displacement_m=round(max_disp, 5),
            max_displacement_node=max_disp_node,
            max_displacement_mm=round(max_disp * 1000.0, 2),
            max_compressive_force_N=round(float(forces[idx_max_comp]), 1),
            max_compressive_element=idx_max_comp,
            max_compressive_group=elem[idx_max_comp]["group"],
            max_compressive_stress_MPa=round(float(stresses.min()) / 1e6, 2),
            max_tensile_force_N=round(float(forces[idx_max_tens]), 1),
            max_tensile_stress_MPa=round(float(stresses.max()) / 1e6, 2),
            reaction_sum_N=[round(float(x), 1) for x in reactions[:3]],
            within_allowable=bool(np.max(np.abs(stresses)) <= SIGMA_ALLOW),
            allowable_stress_MPa=SIGMA_ALLOW / 1e6,
        )
        results[name]["elements"] = [dict(i=e["i"], j=e["j"], group=e["group"], area_m2=e["area"],
                                          length_m=round(e["length"], 3),
                                          axial_force_kN=round(e["axial_force_N"] / 1000.0, 3),
                                          stress_MPa=round(e["stress_Pa"] / 1e6, 3)) for e in elem]
        results[name]["node_displacements_mm"] = [[round(float(x) * 1000.0, 3) for x in row] for row in u.reshape(-1, 3)]

    # Euler buckling check for a longeron bay (compression from the 1 g axial case)
    p_cr = math.pi ** 2 * E * I_LONG / ((K_EFF * BAY) ** 2)
    comp_force = abs(results["axial_1g"]["max_compressive_force_N"])
    buckling = dict(
        element="Longeron bay (100 x 100 x 3 mm CFRP tube)",
        length_m=BAY, E_GPa=70.0, I_m4=I_LONG, K_eff=K_EFF,
        euler_critical_load_kN=round(p_cr / 1000.0, 1),
        max_longeron_compression_kN=round(comp_force / 1000.0, 2),
        buckling_margin=round(p_cr / comp_force, 2) if comp_force > 0 else None,
        note="Pin-ended Euler column estimate; joint fixity, imperfections and interaction "
             "with lateral loads are not included.",
    )

    design_assessment = dict(
        axial_1g=dict(
            status="PASS" if results["axial_1g"]["within_allowable"] else "FAIL",
            max_stress_MPa=abs(results["axial_1g"]["max_compressive_stress_MPa"]),
            allowable_MPa=SIGMA_ALLOW / 1e6,
            deflection_mm=results["axial_1g"]["max_displacement_mm"],
            buckling_margin=buckling["buckling_margin"],
        ),
        lateral_0p2g=dict(
            status="PASS" if results["lateral_0.2g"]["within_allowable"] else "FAIL",
            max_stress_MPa=results["lateral_0.2g"]["max_tensile_stress_MPa"],
            allowable_MPa=SIGMA_ALLOW / 1e6,
            deflection_mm=results["lateral_0.2g"]["max_displacement_mm"],
            note="The lightweight pin-jointed truss is flexible in bending. A 0.2 g lateral "
                 "cantilever load exceeds the conceptual 250 MPa allowable and gives ~3.5 m tip "
                 "deflection. Limit lateral manoeuvre load to <= 0.1 g, or add bending stiffness / "
                 "launch restraints.",
        ),
    )

    # Truss mass from FE geometry
    truss_mass = sum(RHO * e[3] * float(np.linalg.norm(nodes[e[1]] - nodes[e[0]])) for e in elements)
    mesh = dict(
        node_count=len(nodes), element_count=len(elements),
        element_types={"longeron": sum(1 for e in elements if e[2] == "longeron"),
                       "frame": sum(1 for e in elements if e[2] == "frame"),
                       "diagonal": sum(1 for e in elements if e[2] == "diagonal")},
        dof=3 * len(nodes), fixed_dof=12,
        material=dict(E_Pa=E, density_kg_m3=RHO, allowable_stress_MPa=SIGMA_ALLOW / 1e6,
                      material_class="ASSUMPTION (CFRP tube effective properties)"),
        cross_sections_m2={"longeron": A_LONG, "frame": A_FRAME, "diagonal": A_DIAG},
        boundary_conditions="Station 0 (x = -22 m) four nodes fixed in X, Y, Z",
        load_cases=["1.0 g axial (+X) at tip nodes", "0.2 g lateral (+Z) at tip nodes"],
        truss_mass_from_geometry_kg=round(truss_mass, 1),
        truss_mass_with_fittings_assumed_kg=650.0,
        solver="NumPy direct stiffness method, 3-D pin-jointed bar elements (linear elastic)",
    )

    # Thermal expansion estimates
    alpha_cfrp = 0.5e-6
    alpha_al = 22.0e-6
    dT = 100.0
    thermal = dict(
        dT_k=dT, length_m=LONGERON_X,
        cfrp_axial_expansion_mm=round(alpha_cfrp * LONGERON_X * dT * 1000.0, 2),
        aluminium_expansion_mm=round(alpha_al * LONGERON_X * dT * 1000.0, 2),
        alpha_cfrp_per_k=alpha_cfrp, alpha_al_per_k=alpha_al,
        note="Unrestrained free expansion over uniform 100 K rise. CFRP alpha is a generic "
             "unidirectional value; joints and gradients are not modelled.",
    )

    # Deployment load assumption (hinge actuator torque check placeholder, documented)
    deployment = dict(
        assumption="Radiator wing 10 m span deployed slowly (quasi-static), 0.05 g lateral design "
                   "in addition to 0.2 g manoeuvre load at wing root hinges.",
        root_moment_Nm=round((m["mass_budget"]["dry_mass_kg"] * 0.05 * G0) * 5.0, 1),
        note="First-order estimate only; hinge hardware is not sized. Documented as limitation.",
    )

    out = dict(
        title="Truss structural analysis (idealised bar-element FE)",
        model_class="Linear-elastic 3-D pin-jointed bar FEM solved with NumPy; NOT a "
                    "certified FEA and not validated against test data. No CalculiX/ANSYS installed.",
        mesh=mesh,
        load_cases=results,
        design_assessment=design_assessment,
        buckling_check=buckling,
        thermal_expansion=thermal,
        deployment_load=deployment,
        limitations=[
            "Pin-jointed bar idealisation: no beam bending stiffness, no joint eccentricity, "
            "no bolt/weld detail stress.",
            "Material properties and allowables are assumptions; no knock-down factors or test data.",
            "No modal, dynamic, fatigue or buckling eigenvalue analysis was performed.",
            "Load cases are conceptual (1 g handling and 0.2 g manoeuvre); actual in-space loads "
            "depend on thrust and spin/pointing profiles.",
            "CalculiX/Abaqus are not installed; the in-house bar solver is the documented "
            "lower-fidelity alternative.",
        ],
        confidence="Medium for the numerical method / Low for inputs",
    )
    return out


def plot(res):
    plt = mpl()
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    disp = res["load_cases"]["axial_1g"]["node_displacements_mm"]
    xs = [disp[i][0] for i in range(len(disp))]
    ys = [disp[i][1] for i in range(len(disp))]
    zs = [disp[i][2] for i in range(len(disp))]
    stations = list(range(19))
    ux = [disp[4 * i][0] for i in stations]
    uz = [disp[4 * i][2] for i in stations]
    dispB = res["load_cases"]["lateral_0.2g"]["node_displacements_mm"]
    uzB = [dispB[4 * i][2] for i in stations]
    ax[0].plot(stations, ux, "o-", color="#4fd1c5", label="Axial 1 g, Ux")
    ax[0].plot(stations, uz, "s-", color="#f6ad55", label="Axial 1 g, Uz")
    ax[0].plot(stations, uzB, "^-", color="#fc8181", label="Lateral 0.2 g, Uz")
    ax[0].set_xlabel("Truss station (0 = payload end, 18 = reactor end)")
    ax[0].set_ylabel("Displacement (mm)")
    ax[0].set_title("Bar-FE tip displacement along truss")
    ax[0].grid(True, alpha=0.35)
    ax[0].legend(fontsize=8)
    els = res["load_cases"]["axial_1g"]["elements"]
    groups = ["longeron", "frame", "diagonal"]
    vals = [max(abs(e["stress_MPa"]) for e in els if e["group"] == g) for g in groups]
    ax[1].bar(groups, vals, color=["#4fd1c5", "#90cdf4", "#f6ad55"], alpha=0.85)
    ax[1].set_ylabel("Max |axial stress| (MPa)")
    ax[1].set_title("Axial stress by element group (1 g axial case)")
    ax[1].grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    save_plot(fig, "09_truss_fe_results")
    plt.close(fig)


if __name__ == "__main__":
    result = compute()
    save_result("structural_fe", result)
    plot(result)
    print("MESH:", result["mesh"]["node_count"], "nodes,", result["mesh"]["element_count"], "elements, mass", result["mesh"]["truss_mass_from_geometry_kg"], "kg")
    for k in ("axial_1g", "lateral_0.2g"):
        r = result["load_cases"][k]
        print(k, "max disp mm:", r["max_displacement_mm"], "max comp MPa:", r["max_compressive_stress_MPa"], "max tens MPa:", r["max_tensile_stress_MPa"])
    print("BUCKLING:", result["buckling_check"])
    print("ASSESSMENT:", result["design_assessment"])
    print("THERMAL:", result["thermal_expansion"])
