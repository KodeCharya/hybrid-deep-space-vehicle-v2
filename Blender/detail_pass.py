"""V2 detail pass for the Hybrid Nuclear-Solar Deep Space Vehicle.

Adds LOD 2 (subsystem mechanical assemblies) and LOD 3 (individual engineering
components and interfaces) objects to the existing 15 collections. Every added
object has a function: fasteners, flanges, hinges, heat pipes, coolant headers,
pumps, sensors, connectors, gimbals, cathode/inlet hardware, etc.

Custom properties set on every object:
  lod       : 1 = vehicle overview (V1 objects), 2 = subsystem assembly, 3 = detail part
  subsystem : component ID (R-01, RD-01, ...)

Called from build_spacecraft.main() as detail_pass.apply(module, CFG, MAT, COLL, SEC).
"""
import math

D = math.radians


def apply(m, CFG, MAT, COLL, SEC):
    created = []

    # ------------------------------------------------------------------
    # Tagging and local wrapper helpers
    # ------------------------------------------------------------------
    def tag(ob, lod, sub):
        if ob is not None:
            ob["lod"] = lod
            ob["subsystem"] = sub
            created.append(ob)
        return ob

    def B(name, size, loc, coll, mat, lod=3, sub="", **kw):
        return tag(m.box(name, size, loc, coll, mat, **kw), lod, sub)

    def C(name, radius, depth, loc, coll, mat, axis="X", lod=3, sub="", **kw):
        return tag(m.cyl(name, radius, depth, loc, coll, mat, axis=axis, **kw), lod, sub)

    def L(name, p1, p2, radius, coll, mat, lod=3, sub="", **kw):
        return tag(m.line(name, p1, p2, radius, coll, mat, **kw), lod, sub)

    def S(name, radius, loc, coll, mat, lod=3, sub="", **kw):
        return tag(m.sphere(name, radius, loc, coll, mat, **kw), lod, sub)

    def bolt_circle(prefix, center, axis, radius, count, coll, mat, parent=None,
                    br=0.016, bl=0.034, phase=0.0, lod=3, sub="", smooth=False):
        cx, cy, cz = center
        for k in range(count):
            a = phase + 2.0 * math.pi * k / count
            if axis == "X":
                loc = (cx, cy + radius * math.cos(a), cz + radius * math.sin(a))
            elif axis == "Y":
                loc = (cx + radius * math.cos(a), cy, cz + radius * math.sin(a))
            else:
                loc = (cx + radius * math.cos(a), cy + radius * math.sin(a), cz)
            C(f"{prefix}_bolt_{k:02d}", br, bl, loc, coll, mat, axis=axis, segments=6,
              parent=parent, lod=lod, sub=sub, smooth=smooth)

    def ringpos(x, rho, a, dr=0.0, dt=0.0):
        y = (rho + dr) * math.cos(a) - dt * math.sin(a)
        z = (rho + dr) * math.sin(a) + dt * math.cos(a)
        return (x, y, z)

    C1 = "01_MAIN_STRUCTURE"
    C2 = "02_REACTOR_ASSEMBLY"
    C3 = "03_RADIATOR_SYSTEM"
    C4 = "04_SOLAR_ARRAYS"
    C5 = "05_PAYLOAD_MODULE"
    C6 = "06_AVIONICS"
    C7 = "07_ELECTRIC_PROPULSION"
    C8 = "08_NUCLEAR_THERMAL_PROPULSION"
    C9 = "09_POWER_SYSTEM"
    C10 = "10_THERMAL_SYSTEM"
    C11 = "11_STRUCTURAL_CONNECTIONS"
    C12 = "12_ANTENNAS_AND_SENSORS"

    ov = CFG["overall"]
    x0 = ov["truss_start_x_m"]
    x1 = ov["truss_end_x_m"]
    L_truss = ov["truss_length_m"]
    h = ov["truss_cross_section_m"] / 2.0
    nbay = 18
    spacing = L_truss / nbay

    # ==================================================================
    # 1. TRUSS: gusset brackets, bolted joints, cable trays, pipe clamps,
    #    equipment plates, access panels, alignment fixtures, handling points
    # ==================================================================
    par = SEC["SEC_truss"]
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for i in range(nbay + 1):
        xi = x0 + i * spacing
        for ci, (sy, sz) in enumerate(corners):
            # bolted node gusset bracket at each longeron/frame joint
            B(f"TR02_gusset_s{i:02d}_c{ci}", (0.26, 0.24, 0.24), (xi, sy * h, sz * h),
              C1, "alu_alloy", lod=3, sub="TR-01", parent=par)
            # 2 longeron sleeve bolts + 2 frame bolts
            for k, dx in enumerate((-0.17, 0.17)):
                C(f"TR02_gusset_s{i:02d}_c{ci}_bolt_x{k}", 0.02, 0.03,
                  (xi + dx, sy * h, sz * h), C1, "titanium", axis="X", segments=6,
                  parent=par, lod=3, sub="TR-01")
            for k, dy in enumerate((-0.17, 0.17)):
                C(f"TR02_gusset_s{i:02d}_c{ci}_bolt_y{k}", 0.02, 0.03,
                  (xi, sy * h + dy * sy, sz * h), C1, "titanium", axis="Y", segments=6,
                  parent=par, lod=3, sub="TR-01")

    # cable trays along both upper sides with clamps at every station
    for side in (1, -1):
        tag_lbl = "L" if side > 0 else "R"
        B(f"TR02_cable_tray_{tag_lbl}", (L_truss - 0.6, 0.24, 0.05),
          (0.0, side * 0.62, h + 0.15), C1, "alu_alloy", lod=2, sub="TR-01", parent=par)
        for i in range(nbay + 1):
            xi = x0 + i * spacing
            B(f"TR02_tray_clamp_{tag_lbl}_{i:02d}", (0.07, 0.30, 0.11),
              (xi, side * 0.62, h + 0.11), C1, "titanium", lod=3, sub="TR-01", parent=par)
            C(f"TR02_tray_clamp_bolt_{tag_lbl}_{i:02d}", 0.018, 0.025,
              (xi, side * 0.62, h + 0.18), C1, "titanium", axis="Z", segments=6,
              parent=par, lod=3, sub="TR-01")

    # thermal pipe saddles at each station
    for i in range(nbay + 1):
        xi = x0 + i * spacing
        B(f"TR02_pipe_saddle_top_{i:02d}", (0.09, 0.20, 0.07), (xi, 0.0, h - 0.09),
          C1, "titanium", lod=3, sub="TR-01", parent=par)
        B(f"TR02_pipe_saddle_bot_{i:02d}", (0.09, 0.16, 0.07), (xi, 0.85, -h + 0.12),
          C1, "titanium", lod=3, sub="TR-01", parent=par)

    # equipment mounting plates with 4 corner bolts
    plate_x = [-18.0, -15.0, -12.0, -9.0, -6.0, -3.0, 3.0, 6.0, 9.0, 12.0]
    for i, xi in enumerate(plate_x):
        for side in (1, -1):
            s = "L" if side > 0 else "R"
            B(f"TR02_equip_plate_{i:02d}_{s}", (0.50, 0.035, 0.36),
              (xi, side * (h + 0.035), -h * 0.25), C1, "alu_alloy", lod=3,
              sub="TR-01", parent=par)
            for k, dx in enumerate((-0.19, 0.19)):
                for j, dz in enumerate((-0.13, 0.13)):
                    C(f"TR02_equip_plate_{i:02d}_{s}_bolt_{k}{j}", 0.016, 0.02,
                      (xi + dx, side * (h + 0.055), -h * 0.25 + dz), C1, "titanium",
                      axis="Y", segments=6, parent=par, lod=3, sub="TR-01")

    # access panels on the lower faces
    for i, xi in enumerate((-16.0, -8.0, 0.0, 8.0, 16.0)):
        B(f"TR02_access_panel_{i}", (0.9, 0.55, 0.035), (xi, 0.0, -h - 0.025),
          C1, "alu_alloy", lod=2, sub="TR-01", parent=par, bevel=0.01)
        for k, dx in enumerate((-0.36, 0.36)):
            for j, dy in enumerate((-0.20, 0.20)):
                C(f"TR02_access_panel_{i}_bolt_{k}{j}", 0.018, 0.022,
                  (xi + dx, dy, -h - 0.048), C1, "titanium", axis="Z", segments=6,
                  parent=par, lod=3, sub="TR-01")
        B(f"TR02_access_panel_{i}_handle", (0.22, 0.035, 0.03),
          (xi, 0.0, -h - 0.065), C1, "titanium", lod=3, sub="TR-01", parent=par)

    # interface ring bolts (16 per end ring) and alignment fixtures
    for end, xe in (("aft", x0), ("fwd", x1)):
        bolt_circle(f"TR02_ring_{end}", (xe, 0.0, 0.0), "X", 1.50, 16, C1, "titanium",
                    parent=par, br=0.022, bl=0.20, phase=D(11.25), lod=3, sub="TR-01")
        for k in range(4):
            a = k * D(90) + D(45)
            C(f"TR02_align_fixture_{end}_{k}", 0.07, 0.05,
              (xe + (0.12 if end == "aft" else -0.12), 1.75 * math.cos(a), 1.75 * math.sin(a)),
              C1, "titanium", axis="X", segments=12, parent=par, lod=3, sub="TR-01")
    # handling points (lifting lugs) at four stations
    for i, xi in enumerate((-20.0, -2.5, 12.5, 20.0)):
        for sz in (1, -1):
            B(f"TR02_handling_lug_{i}_{'t' if sz > 0 else 'b'}", (0.16, 0.05, 0.14),
              (xi, 0.0, sz * (h + 0.10)), C1, "titanium", lod=3, sub="TR-01", parent=par)
            C(f"TR02_handling_pin_{i}_{'t' if sz > 0 else 'b'}", 0.022, 0.18,
              (xi, 0.0, sz * (h + 0.18)), C1, "titanium", axis="Y", segments=8,
              parent=par, lod=3, sub="TR-01")

    # ==================================================================
    # 2. REACTOR / POWER CONVERSION / CONDITIONING
    # ==================================================================
    r = CFG["reactor"]
    pc = CFG["power_conversion"]
    pcs = CFG["power_conditioning"]
    cx = r["center_x_m"]
    cr = r["casing_radius_m"]
    par = SEC["SEC_reactor"]

    # coolant nozzles with flanges and bolts on the reactor casing
    for k in range(4):
        a = D(45) + k * D(90)
        xnoz = cx + (0.9 if k < 2 else -0.9)
        C(f"R02_coolant_nozzle_{k}", 0.11, 0.34, ringpos(xnoz, cr, a, dr=0.14), C2,
          "titanium", axis="Y", rot=(a, 0, 0), segments=14, parent=par, lod=2, sub="R-01")
        C(f"R02_coolant_nozzle_flange_{k}", 0.17, 0.05, ringpos(xnoz, cr, a, dr=0.31), C2,
          "titanium", axis="Y", rot=(a, 0, 0), segments=16, parent=par, lod=3, sub="R-01")
        # bolts around the nozzle flange
        base = ringpos(xnoz, cr, a, dr=0.31)
        for b in range(8):
            ab = b * D(45)
            dy = 0.135 * math.cos(ab)
            dz = 0.135 * math.sin(ab)
            C(f"R02_coolant_nozzle_bolt_{k}_{b}", 0.014, 0.03,
              (base[0], base[1] + dy * math.cos(a), base[2] + dy * math.sin(a) + dz * 0.0),
              C2, "titanium", axis="Y", segments=6, parent=par, lod=3, sub="R-01")
        # primary heat transport line to the matching PC-01 unit
        p1 = ringpos(xnoz, cr, a, dr=0.33)
        apc = k * D(90) + D(45)
        p2 = ringpos(pc["center_x_m"] - 0.45, pc["ring_radius_m"], apc, dr=0.0)
        L(f"R02_primary_loop_{k}", p1, p2, 0.05, C10, "titanium", lod=2, sub="R-01", parent=SEC["SEC_thermal"])

    # instrumentation ports and relief valves on the casing
    for k, a in enumerate((D(20), D(110), D(200), D(290))):
        C(f"R02_instrument_port_{k}", 0.05, 0.16, ringpos(cx - 0.4, cr, a, dr=0.07), C2,
          "instrument_gray", axis="Y", rot=(a, 0, 0), segments=10, parent=par, lod=3, sub="R-01")
        C(f"R02_instrument_port_cap_{k}", 0.065, 0.03, ringpos(cx - 0.4, cr, a, dr=0.15), C2,
          "alu_alloy", axis="Y", rot=(a, 0, 0), segments=10, parent=par, lod=3, sub="R-01")
    for k, a in enumerate((D(135), D(315))):
        B(f"R02_relief_valve_{k}", (0.20, 0.20, 0.26), ringpos(cx + 0.3, cr, a, dr=0.16), C2,
          "alu_alloy", rot=(a, 0, 0), parent=par, lod=3, sub="R-01")
        C(f"R02_relief_valve_stack_{k}", 0.05, 0.18, ringpos(cx + 0.3, cr, a, dr=0.34), C2,
          "titanium", axis="Y", rot=(a, 0, 0), segments=10, parent=par, lod=3, sub="R-01")

    # shield clamps, cooling line and lugs
    spar = SEC["SEC_shield"]
    scx = CFG["shielding"]["center_x_m"]
    srad = CFG["shielding"]["radius_m"]
    for k in range(8):
        a = k * D(45) + D(22.5)
        B(f"SH02_clamp_{k}", (0.34, 0.26, 0.18), ringpos(scx, srad, a, dr=0.10), C2,
          "titanium", rot=(a, 0, 0), parent=spar, lod=3, sub="SH-01")
        C(f"SH02_clamp_bolt_{k}", 0.02, 0.05, ringpos(scx - 0.10, srad + 0.06, a), C2,
          "titanium", axis="X", segments=6, parent=spar, lod=3, sub="SH-01")
    for k in range(3):
        a = k * D(60) + D(10)
        p_a = ringpos(scx + 0.30, srad * 0.72, a, dr=0.0)
        p_b = ringpos(scx + 0.30, srad * 0.72, a + D(60), dr=0.0)
        L(f"SH02_cooling_line_{k}", p_a, p_b, 0.028, C10, "titanium", lod=3, sub="SH-01", parent=spar)

    # PC-01 Brayton machinery per converter unit
    ppar = SEC["SEC_powerconv"]
    rho_pc = pc["ring_radius_m"]
    for k in range(pc["unit_count"]):
        a = k * D(90) + D(45)
        xc = pc["center_x_m"]
        # turbine casing (hot side), compressor casing (cold side), alternator housing
        C(f"PC02_turbine_casing_{k}", 0.17, 0.28, ringpos(xc + 0.34, rho_pc, a, dr=0.42), C2,
          "titanium", axis="X", segments=18, parent=ppar, lod=2, sub="PC-01")
        C(f"PC02_compressor_casing_{k}", 0.14, 0.24, ringpos(xc - 0.34, rho_pc, a, dr=0.42), C2,
          "titanium", axis="X", segments=18, parent=ppar, lod=2, sub="PC-01")
        C(f"PC02_alternator_housing_{k}", 0.18, 0.36, ringpos(xc, rho_pc, a, dr=0.44), C2,
          "alu_alloy", axis="X", segments=20, parent=ppar, lod=2, sub="PC-01")
        for f in range(5):
            C(f"PC02_alternator_fin_{k}_{f}", 0.21, 0.015,
              ringpos(xc - 0.14 + f * 0.07, rho_pc, a, dr=0.44), C2, "alu_alloy",
              axis="X", segments=20, parent=ppar, lod=3, sub="PC-01")
        C(f"PC02_shaft_{k}", 0.032, 0.86, ringpos(xc, rho_pc, a, dr=0.42), C2,
          "titanium", axis="X", segments=10, parent=ppar, lod=3, sub="PC-01")
        # recuperator (compact plate heat exchanger) mounted outboard
        B(f"PC02_recuperator_{k}", (0.42, 0.30, 0.28), ringpos(xc + 0.02, rho_pc, a, dr=0.44, dt=0.42),
          C2, "gold_mli", rot=(a, 0, 0), parent=ppar, lod=2, sub="PC-01", bevel=0.02)
        # gas ducting between the Brayton components (closed loop, external representation)
        L(f"PC02_duct_hot_{k}", ringpos(xc + 0.34, rho_pc, a, dr=0.42),
          ringpos(xc + 0.02, rho_pc, a, dr=0.44, dt=0.30), 0.028, C2, "titanium", lod=3, sub="PC-01", parent=ppar)
        L(f"PC02_duct_cold_{k}", ringpos(xc - 0.34, rho_pc, a, dr=0.42),
          ringpos(xc + 0.02, rho_pc, a, dr=0.44, dt=0.30), 0.028, C2, "titanium", lod=3, sub="PC-01", parent=ppar)
        L(f"PC02_duct_return_{k}", ringpos(xc + 0.02, rho_pc, a, dr=0.44, dt=0.42),
          ringpos(xc + 0.34, rho_pc, a, dr=0.42), 0.024, C2, "titanium", lod=3, sub="PC-01", parent=ppar)
        # secondary heat exchanger shell with end flanges and bolts
        C(f"PC02_hx_shell_{k}", 0.20, 0.70, ringpos(xc - 0.05, rho_pc, a, dr=-0.42), C2,
          "titanium", axis="X", segments=18, parent=ppar, lod=2, sub="PC-01")
        for e, dx in enumerate((-0.36, 0.36)):
            C(f"PC02_hx_flange_{k}_{e}", 0.26, 0.05, ringpos(xc - 0.05 + dx, rho_pc, a, dr=-0.42), C2,
              "titanium", axis="X", segments=20, parent=ppar, lod=3, sub="PC-01")
            bolt_circle(f"PC02_hx_flange_{k}_{e}", ringpos(xc - 0.05 + dx, rho_pc, a, dr=-0.42),
                        "X", 0.225, 6, C2, "titanium", parent=ppar, br=0.013, bl=0.06,
                        phase=D(30), lod=3, sub="PC-01")
        # coolant pipe from HX to secondary loop toward radiator
        L(f"PC02_secondary_supply_{k}", ringpos(xc - 0.40, rho_pc, a, dr=-0.42),
          ringpos(20.9, 1.35, a, dr=0.05), 0.045, C10, "titanium", lod=2, sub="PC-01",
          parent=SEC["SEC_thermal"])
        L(f"PC02_secondary_return_{k}", ringpos(xc + 0.30, rho_pc, a, dr=-0.42),
          ringpos(20.9, 1.35, a + D(10), dr=0.05), 0.045, C10, "titanium", lod=2, sub="PC-01",
          parent=SEC["SEC_thermal"])
        # generator terminal box and cable to PCS-01
        B(f"PC02_terminal_box_{k}", (0.16, 0.16, 0.12), ringpos(xc - 0.15, rho_pc, a, dr=0.66), C2,
          "instrument_gray", rot=(a, 0, 0), parent=ppar, lod=3, sub="PC-01")
        L(f"PC02_generator_cable_{k}", ringpos(xc - 0.20, rho_pc, a, dr=0.68),
          ringpos(pcs["center_x_m"] + 0.45, pcs["ring_radius_m"], a, dr=0.05), 0.03, C2,
          "cable_black", lod=3, sub="PC-01", parent=ppar)
        # converter support cradle (2 feet + bolts)
        for f, dx in enumerate((-0.32, 0.32)):
            B(f"PC02_cradle_{k}_{f}", (0.14, 0.22, 0.14), ringpos(xc + dx, rho_pc, a, dr=0.0),
              C2, "alu_alloy", rot=(a, 0, 0), parent=ppar, lod=3, sub="PC-01")
        for f, dz in enumerate((-0.10, 0.10)):
            C(f"PC02_cradle_bolt_{k}_{f}", 0.014, 0.03, ringpos(xc + 0.32, rho_pc, a, dr=0.13, dt=dz),
              C2, "titanium", axis="X", segments=6, parent=ppar, lod=3, sub="PC-01")

    # PCS-01 boxes: cooling fins, corner bolts, connectors and cable glands
    for k in range(pcs["box_count"]):
        a = k * D(90)
        rho = pcs["ring_radius_m"]
        bx, by, bz = pcs["box_size_m"]
        base = ringpos(pcs["center_x_m"], rho, a)
        for f in range(5):
            B(f"PCS02_fin_{k}_{f}", (0.04, by * 0.86, bz + 0.06),
              ringpos(pcs["center_x_m"] + (f - 2) * 0.14, rho, a, dr=0.0), C9, "alu_alloy",
              rot=(a, 0, 0), parent=SEC["SEC_power"], lod=3, sub="PCS-01")
        for fx, dx in enumerate((-0.36, 0.36)):
            for fy, dy in enumerate((-0.22, 0.22)):
                C(f"PCS02_bolt_{k}_{fx}{fy}", 0.014, 0.025,
                  ringpos(pcs["center_x_m"] + dx, rho, a, dr=0.33, dt=dy), C9, "titanium",
                  axis="Y", segments=6, parent=SEC["SEC_power"], lod=3, sub="PCS-01")
        for c in range(2):
            dt = -0.14 + c * 0.28
            C(f"PCS02_connector_{k}_{c}", 0.04, 0.08,
              ringpos(pcs["center_x_m"] - 0.48, rho, a, dr=0.0, dt=dt), C9, "instrument_gray",
              axis="X", segments=10, parent=SEC["SEC_power"], lod=3, sub="PCS-01")
            C(f"PCS02_gland_{k}_{c}", 0.025, 0.06,
              ringpos(pcs["center_x_m"] - 0.54, rho, a, dr=0.0, dt=dt), C9, "cable_black",
              axis="X", segments=8, parent=SEC["SEC_power"], lod=3, sub="PCS-01")
        B(f"PCS02_label_plate_{k}", (0.22, 0.012, 0.09), ringpos(pcs["center_x_m"] + 0.1, rho, a, dr=0.315),
          C9, "annotation", rot=(a, 0, 0), parent=SEC["SEC_power"], lod=3, sub="PCS-01")

    # ==================================================================
    # 3. RADIATOR: headers, channels, frames, hinges, pumps, sensors
    # ==================================================================
    rd = CFG["radiator"]
    Lr = rd["wing_length_x_m"]
    span = rd["wing_span_y_m"]
    thick = rd["wing_thickness_m"]
    sx = rd["panel_segments_x"]
    sy = rd["panel_segments_y"]
    cx_rd = rd["center_x_m"]
    att = rd["attachment_offset_y_m"]
    par_rd = SEC["SEC_radiator"]
    pw = Lr / sx
    ph = span / sy

    for side in (1, -1):
        tag_lbl = "L" if side > 0 else "R"
        wing = SEC_rd = m.SEC["SEC_radiator"]  # noqa: F841
        wobj = m.bpy.data.objects[f"RD01_wing_empty_{tag_lbl}"]
        # root supply and return headers along the span
        for hside, hx in (("sup", -(Lr / 2) + 0.16), ("ret", (Lr / 2) - 0.16)):
            C(f"RD02_{tag_lbl}_header_{hside}", 0.085, span + 0.12, (hx, span / 2 + 0.06, 0.16),
              C3, "titanium", axis="Y", segments=14, parent=wobj, lod=2, sub="RD-01")
            for end, ey in (("root", 0.0), ("tip", span + 0.12)):
                C(f"RD02_{tag_lbl}_header_{hside}_flange_{end}", 0.115, 0.05, (hx, ey, 0.16),
                  C3, "titanium", axis="Y", segments=16, parent=wobj, lod=3, sub="RD-01")
                for b in range(6):
                    ab = b * D(60)
                    C(f"RD02_{tag_lbl}_header_{hside}_bolt_{end}{b}", 0.013, 0.03,
                      (hx + 0.095 * math.cos(ab), ey, 0.16 + 0.095 * math.sin(ab)),
                      C3, "titanium", axis="Y", segments=6, parent=wobj, lod=3, sub="RD-01")
        # stubs from headers to panels (heat pipe connections) + panel detail
        n_hp = rd["heat_pipe_count_per_wing"]
        for k in range(n_hp):
            py = span * (k + 0.5) / n_hp
            L(f"RD02_{tag_lbl}_hp_stub_sup_{k:02d}", (-(Lr / 2) + 0.16, py, 0.16),
              (-(Lr / 2) + 0.45, py, 0.12), 0.028, C10, "titanium", lod=3, sub="RD-01", parent=wobj)
            L(f"RD02_{tag_lbl}_hp_stub_ret_{k:02d}", ((Lr / 2) - 0.16, py, 0.16),
              ((Lr / 2) - 0.45, py, 0.12), 0.028, C10, "titanium", lod=3, sub="RD-01", parent=wobj)
        # per panel: fluid channels, perimeter frame, ribs, temperature sensor
        for i in range(sx):
            for j in range(sy):
                px = -Lr / 2 + (i + 0.5) * pw
                py = (j + 0.5) * ph
                tagp = f"x{i}_y{j}"
                # 3 coolant channels per panel along the span
                for c in range(3):
                    cxp = px + (c - 1) * (pw * 0.26)
                    C(f"RD02_{tag_lbl}_channel_{tagp}_{c}", 0.013, ph - 0.12, (cxp, py, thick / 2 + 0.028),
                      C10, "titanium", axis="Y", segments=8, parent=wobj, lod=3, sub="RD-01")
                # perimeter frame rails
                for rt, dy in (("r0", -(ph / 2 - 0.02)), ("r1", (ph / 2 - 0.02))):
                    B(f"RD02_{tag_lbl}_frame_{tagp}_{rt}", (pw - 0.02, 0.055, 0.075),
                      (px, py + dy, 0.0), C3, "solar_frame", parent=wobj, lod=3, sub="RD-01")
                for rt, dx in (("s0", -(pw / 2 - 0.015)), ("s1", (pw / 2 - 0.015))):
                    B(f"RD02_{tag_lbl}_frame_{tagp}_{rt}", (0.05, ph - 0.02, 0.075),
                      (px + dx, py, 0.0), C3, "solar_frame", parent=wobj, lod=3, sub="RD-01")
                # one stiffening rib along X at panel mid-span
                B(f"RD02_{tag_lbl}_rib_{tagp}", (pw - 0.10, 0.04, 0.05),
                  (px, py + ph * 0.24, -thick / 2 - 0.03), C3, "carbon_fiber", parent=wobj, lod=3, sub="RD-01")
                # thermal interface pad at root panel edge
                if i == 0:
                    B(f"RD02_{tag_lbl}_iface_pad_{tagp}", (0.22, ph - 0.10, 0.02),
                      (-Lr / 2 + 0.10, py, thick / 2 + 0.02), C10, "titanium", parent=wobj, lod=3, sub="RD-01")
                    for b in range(3):
                        C(f"RD02_{tag_lbl}_iface_pad_bolt_{tagp}_{b}", 0.013, 0.03,
                          (-Lr / 2 + 0.10, py - ph * 0.3 + b * ph * 0.3, thick / 2 + 0.045),
                          C3, "titanium", axis="Z", segments=6, parent=wobj, lod=3, sub="RD-01")
        # hinge clevis plates and pins at panel boundaries
        for i in range(sx + 1):
            hx = -Lr / 2 + i * pw
            for c, dy in enumerate((-0.07, 0.07)):
                B(f"RD02_{tag_lbl}_hinge_clevis_{i}_{c}", (0.22, 0.035, 0.12),
                  (hx, 0.30 + dy, 0.10), C3, "alu_alloy", parent=wobj, lod=3, sub="RD-01")
            C(f"RD02_{tag_lbl}_hinge_pin_{i}", 0.028, 0.30, (hx, 0.30, 0.10),
              C3, "titanium", axis="X", segments=8, parent=wobj, lod=3, sub="RD-01")
        # temperature sensors and flow meter at root
        for j in range(sy):
            for k, sxp in enumerate((-(Lr / 2) + pw * 0.5, 0.0, (Lr / 2) - pw * 0.5)):
                C(f"RD02_{tag_lbl}_temp_sensor_{j}_{k}", 0.025, 0.10,
                  (sxp, 0.34 + j * ph, 0.225), C3, "instrument_gray", axis="X", segments=8,
                  parent=wobj, lod=3, sub="RD-01")
                L(f"RD02_{tag_lbl}_sensor_cable_{j}_{k}", (sxp, 0.39 + j * ph, 0.225),
                  (sxp - 0.25, 0.39 + j * ph, 0.20), 0.008, C9, "cable_black", lod=3,
                  sub="RD-01", parent=wobj)
        B(f"RD02_{tag_lbl}_flow_meter", (0.20, 0.22, 0.18), (-(Lr / 2) + 0.16, 0.25, 0.22),
          C3, "instrument_gray", parent=wobj, lod=3, sub="RD-01")
        C(f"RD02_{tag_lbl}_flow_meter_dial", 0.07, 0.03, (-(Lr / 2) + 0.16, 0.25, 0.33),
          C3, "dark_glass", axis="Z", segments=14, parent=wobj, lod=3, sub="RD-01")
        # MLI insulation strip near the root
        B(f"RD02_{tag_lbl}_mli_strip", (0.35, span - 0.2, 0.02), (-(Lr / 2) + 0.05, span / 2, 0.09),
          C3, "gold_mli", parent=wobj, lod=3, sub="RD-01")
        # boom end fittings with bolts
        for bi, bx in enumerate((-Lr * 0.345, Lr * 0.345)):
            for end, ey in (("root", 0.04), ("tip", span + 0.16)):
                C(f"RD02_{tag_lbl}_boom_fitting_{bi}_{end}", 0.085, 0.10, (bx, ey, 0.0),
                  C3, "titanium", axis="Y", segments=12, parent=wobj, lod=3, sub="RD-01")
                for b in range(4):
                    ab = b * D(90) + D(45)
                    C(f"RD02_{tag_lbl}_boom_bolt_{bi}_{end}_{b}", 0.014, 0.04,
                      (bx + 0.06 * math.cos(ab), ey, 0.06 * math.sin(ab)), C3, "titanium",
                      axis="Y", segments=6, parent=wobj, lod=3, sub="RD-01")

    # truss-mounted coolant pumps, accumulators and isolation valves
    par_th = SEC["SEC_thermal"]
    for side in (1, -1):
        s = "L" if side > 0 else "R"
        px = 21.3
        py = side * 1.42
        C(f"TH02_pump_motor_{s}", 0.14, 0.32, (px, py, 0.35), C10, "instrument_gray",
          axis="X", segments=16, parent=par_th, lod=2, sub="TH-01")
        C(f"TH02_pump_volute_{s}", 0.20, 0.16, (px + 0.26, py, 0.35), C10, "titanium",
          axis="X", segments=18, parent=par_th, lod=2, sub="TH-01")
        C(f"TH02_pump_flange_{s}", 0.15, 0.04, (px + 0.36, py, 0.35), C10, "titanium",
          axis="X", segments=16, parent=par_th, lod=3, sub="TH-01")
        bolt_circle(f"TH02_pump_{s}", (px + 0.36, py, 0.35), "X", 0.12, 6, C10, "titanium",
                    parent=par_th, br=0.013, bl=0.05, lod=3, sub="TH-01")
        B(f"TH02_pump_base_{s}", (0.46, 0.34, 0.10), (px + 0.08, py, 0.16), C10, "alu_alloy",
          parent=par_th, lod=3, sub="TH-01")
        for b, dx in enumerate((-0.16, 0.16)):
            C(f"TH02_pump_base_bolt_{s}_{b}", 0.016, 0.03, (px + 0.08 + dx, py, 0.12),
              C10, "titanium", axis="Z", segments=6, parent=par_th, lod=3, sub="TH-01")
        # accumulator / expansion volume with mounting straps
        S(f"TH02_accumulator_{s}", 0.20, (px + 0.75, py, 0.40), C10, "titanium", parent=par_th,
          u=14, v=8, lod=2, sub="TH-01")
        for b, dx in enumerate((-0.08, 0.08)):
            C(f"TH02_accumulator_strap_{s}_{b}", 0.215, 0.03, (px + 0.75 + dx, py, 0.40),
              C10, "alu_alloy", axis="X", segments=16, parent=par_th, lod=3, sub="TH-01")
        B(f"TH02_accumulator_bracket_{s}", (0.30, 0.24, 0.08), (px + 0.75, py, 0.20), C10,
          "alu_alloy", parent=par_th, lod=3, sub="TH-01")
        # isolation valve on the loop
        B(f"TH02_isolation_valve_{s}", (0.16, 0.16, 0.16), (px - 0.30, py, 0.35), C10,
          "alu_alloy", parent=par_th, lod=3, sub="TH-01")
        C(f"TH02_valve_handle_{s}", 0.05, 0.04, (px - 0.30, py, 0.46), C10, "titanium",
          axis="Z", segments=10, parent=par_th, lod=3, sub="TH-01")
        L(f"TH02_loop_pipe_{s}", (px + 0.40, py, 0.35), (px + 1.35, side * 1.32, 0.22), 0.055,
          C10, "titanium", lod=2, sub="TH-01", parent=par_th)
        L(f"TH02_loop_pipe_inlet_{s}", (px - 0.55, py, 0.35), (px - 0.60, side * 1.32, 0.22), 0.055,
          C10, "titanium", lod=2, sub="TH-01", parent=par_th)

    # ==================================================================
    # 4. SOLAR ARRAYS: cells, busbars, cover glass, frames, hinges, SADA
    # ==================================================================
    sa = CFG["solar"]
    Ls = sa["wing_length_x_m"]
    spans = sa["wing_span_y_m"]
    ths = sa["wing_thickness_m"]
    sxs = sa["panel_segments_x"]
    sys_ = sa["panel_segments_y"]
    atts = sa["attachment_offset_y_m"]
    pws = Ls / sxs
    phs = spans / sys_

    for side in (1, -1):
        tag_lbl = "L" if side > 0 else "R"
        for wi, cxw in enumerate(sa["wing_centers_x_m"]):
            wtag = f"{tag_lbl}{wi}"
            wobj = m.bpy.data.objects[f"SA01_wing_empty_{wtag}"]
            # cover glass + busbars + string interconnect per cell
            for i in range(sxs):
                for j in range(sys_):
                    px = -Ls / 2 + (i + 0.5) * pws
                    py = (j + 0.5) * phs
                    tagc = f"x{i}_y{j}"
                    B(f"SA02_{wtag}_coverglass_{tagc}", (pws - 0.07, phs - 0.07, 0.010),
                      (px, py, ths / 2 + 0.008), C4, "dark_glass", parent=wobj, lod=3, sub="SA-01")
                    for b, bx in enumerate((-pws * 0.24, pws * 0.24)):
                        B(f"SA02_{wtag}_busbar_{tagc}_{b}", (0.022, phs - 0.10, 0.006),
                          (px + bx, py, ths / 2 + 0.016), C4, "silver_mli", parent=wobj, lod=3, sub="SA-01")
                    # string interconnect strip across the cell border
                    B(f"SA02_{wtag}_interconnect_{tagc}", (pws - 0.09, 0.014, 0.005),
                      (px, py - phs * 0.5 + 0.035, ths / 2 + 0.016), C4, "antenna_metal",
                      parent=wobj, lod=3, sub="SA-01")
            # perimeter frame and cross rails
            for rt, dy in (("r0", 0.015), ("r1", spans - 0.015)):
                B(f"SA02_{wtag}_frame_{rt}", (Ls + 0.04, 0.06, 0.07), (0, dy, -0.055),
                  C4, "solar_frame", parent=wobj, lod=3, sub="SA-01")
            for rt, dx in (("s0", -Ls / 2), ("s1", Ls / 2)):
                B(f"SA02_{wtag}_frame_{rt}", (0.06, spans, 0.07), (dx, spans / 2, -0.055),
                  C4, "solar_frame", parent=wobj, lod=3, sub="SA-01")
            for k in range(1, sxs):
                B(f"SA02_{wtag}_crossrail_{k}", (0.05, spans - 0.06, 0.065),
                  (-Ls / 2 + k * pws, spans / 2, -0.06), C4, "solar_frame",
                  parent=wobj, lod=3, sub="SA-01")
            # hinge barrels + knuckles at panel boundaries
            for k in range(1, sxs):
                hx = -Ls / 2 + k * pws
                for j, hy in enumerate((0.25, spans - 0.25)):
                    C(f"SA02_{wtag}_hinge_{k}_{j}", 0.032, 0.22, (hx, hy, -0.05),
                      C4, "titanium", axis="Y", segments=10, parent=wobj, lod=3, sub="SA-01")
                    for kn in (-0.07, 0.07):
                        B(f"SA02_{wtag}_knuckle_{k}_{j}_{'a' if kn < 0 else 'b'}", (0.09, 0.05, 0.05),
                          (hx + kn * 0.5, hy, -0.05), C4, "alu_alloy", parent=wobj, lod=3, sub="SA-01")
            # SADA (solar array drive) housing, motor and bearing ring at root
            B(f"SA02_{wtag}_sada_housing", (0.34, 0.30, 0.30), (0.0, -0.06, 0.0), C4,
              "alu_alloy", parent=wobj, lod=2, sub="SA-01", bevel=0.02)
            C(f"SA02_{wtag}_sada_motor", 0.13, 0.26, (0.0, -0.20, 0.16), C4, "instrument_gray",
              axis="X", segments=14, parent=wobj, lod=2, sub="SA-01")
            C(f"SA02_{wtag}_sada_bearing", 0.21, 0.07, (0.0, 0.14, 0.0), C4, "titanium",
              axis="X", segments=20, parent=wobj, lod=2, sub="SA-01")
            bolt_circle(f"SA02_{wtag}_sada", (0.0, 0.14, 0.0), "X", 0.18, 8, C4, "titanium",
                        parent=wobj, br=0.013, bl=0.10, phase=D(22.5), lod=3, sub="SA-01")
            for k, dx in enumerate((-0.11, 0.11)):
                B(f"SA02_{wtag}_spring_housing_{k}", (0.12, 0.16, 0.12), (dx, 0.16, -0.16),
                  C4, "alu_alloy", parent=wobj, lod=3, sub="SA-01")
            # harness connectors on the boom root
            for k, dz in enumerate((0.11, -0.11)):
                B(f"SA02_{wtag}_connector_{k}", (0.09, 0.12, 0.09), (0.20 + k * 0.11, 0.22, -0.09),
                  C4, "instrument_gray", parent=wobj, lod=3, sub="SA-01")
                C(f"SA02_{wtag}_gland_{k}", 0.025, 0.05, (0.20 + k * 0.11, 0.30, -0.09),
                  C4, "cable_black", axis="Y", segments=8, parent=wobj, lod=3, sub="SA-01")

    # ==================================================================
    # 5. ELECTRIC PROPULSION: gimbals, magnetic circuits, cathodes, feed
    # ==================================================================
    ep = CFG["propulsion_electric"]
    par_ep = SEC["SEC_ep"]
    fx = ep["thrust_frame_x_m"]
    rr = ep["ring_radius_m"]

    for k in range(ep["ion_thruster_count"]):
        a = k * D(360.0 / ep["ion_thruster_count"])
        y = rr * math.cos(a)
        z = rr * math.sin(a)
        xb = fx + 0.30
        ln = ep["ion_thruster_length_m"]
        ry = y - 0.0
        # gimbal yoke plates + pins
        for c, dx in enumerate((-0.09, 0.09)):
            B(f"EP02_ion_{k}_yoke_{c}", (0.05, 0.34, 0.10), (fx + 0.04 + dx, y, z),
              C7, "titanium", parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_ion_{k}_gimbal_pin_y", 0.028, 0.40, (fx + 0.04, y, z), C7, "titanium",
          axis="Y", segments=8, parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_ion_{k}_gimbal_pin_z", 0.028, 0.40, (fx + 0.04, y, z), C7, "titanium",
          axis="Z", segments=8, parent=par_ep, lod=3, sub="EP-01")
        # mounting plate on the frame
        B(f"EP02_ion_{k}_mount_plate", (0.035, 0.44, 0.34), (fx - 0.02, y, z), C7, "titanium",
          parent=par_ep, lod=3, sub="EP-01")
        for c, dy in enumerate((-0.16, 0.16)):
            C(f"EP02_ion_{k}_mount_bolt_{c}", 0.016, 0.04, (fx - 0.05, y + dy, z),
              C7, "titanium", axis="X", segments=6, parent=par_ep, lod=3, sub="EP-01")
        # magnetic circuit housing rings around the discharge body
        for r_i, dx in enumerate((0.20, 0.44, 0.66)):
            C(f"EP02_ion_{k}_mag_ring_{r_i}", 0.375, 0.10, (xb + dx, y, z), C7, "titanium",
              axis="X", segments=20, parent=par_ep, lod=3, sub="EP-01")
        # gas distributor ring and propellant inlet
        C(f"EP02_ion_{k}_gas_distributor", 0.28, 0.045, (xb + 0.10, y, z), C7, "titanium",
          axis="X", segments=18, parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_ion_{k}_prop_inlet", 0.028, 0.14, (xb + 0.14, y, z + 0.38), C7, "titanium",
          axis="Z", segments=8, parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_ion_{k}_prop_inlet_flange", 0.045, 0.02, (xb + 0.14, y, z + 0.45), C7, "titanium",
          axis="Z", segments=10, parent=par_ep, lod=3, sub="EP-01")
        # cathode assembly (external hollow cathode + keeper) offset from the body
        cy, cz = y + 0.30 * math.cos(a + D(35)), z + 0.30 * math.sin(a + D(35))
        C(f"EP02_ion_{k}_cathode", 0.045, 0.26, (xb + ln + 0.02, cy, cz), C7, "thruster_ceramic",
          axis="X", segments=12, parent=par_ep, lod=2, sub="EP-01")
        C(f"EP02_ion_{k}_cathode_keeper", 0.06, 0.06, (xb + ln + 0.16, cy, cz), C7, "tungsten_placeholder"
          if False else "titanium", axis="X", segments=12, parent=par_ep, lod=3, sub="EP-01")
        B(f"EP02_ion_{k}_cathode_bracket", (0.10, 0.18, 0.06), (xb + ln - 0.08, cy, cz), C7,
          "alu_alloy", parent=par_ep, lod=3, sub="EP-01")
        L(f"EP02_ion_{k}_cathode_cable", (xb + ln - 0.05, cy, cz), (fx - 0.05, y, z), 0.014,
          C7, "cable_black", lod=3, sub="EP-01", parent=par_ep)
        # harness connector and PPU cable
        B(f"EP02_ion_{k}_harness_connector", (0.10, 0.10, 0.10), (xb + 0.30, y + 0.14, z + 0.34),
          C7, "instrument_gray", parent=par_ep, lod=3, sub="EP-01")
        L(f"EP02_ion_{k}_ppu_cable", (xb + 0.30, y + 0.14, z + 0.34),
          (27.6 + 0.2, 2.0 * math.cos(a), 2.0 * math.sin(a)), 0.018, C7, "cable_black",
          lod=3, sub="EP-01", parent=par_ep)
        # thermal interface plate beneath body
        B(f"EP02_ion_{k}_thermal_plate", (0.42, 0.26, 0.02), (xb + 0.40, y, z - 0.37), C7,
          "titanium", parent=par_ep, lod=3, sub="EP-01")

    for k in range(ep["hall_thruster_count"]):
        a = k * D(90) + D(45)
        hr = rr + 0.42
        y = hr * math.cos(a)
        z = hr * math.sin(a)
        xb = fx + 0.28
        lh = ep["hall_thruster_length_m"]
        # magnetic poles: inner and outer ring at the exit plane
        C(f"EP02_hall_{k}_outer_pole", 0.285, 0.06, (xb + lh + 0.02, y, z), C7, "titanium",
          axis="X", segments=20, parent=par_ep, lod=2, sub="EP-01")
        C(f"EP02_hall_{k}_inner_pole", 0.11, 0.06, (xb + lh + 0.02, y, z), C7, "titanium",
          axis="X", segments=14, parent=par_ep, lod=2, sub="EP-01")
        C(f"EP02_hall_{k}_anode", 0.195, 0.05, (xb + lh - 0.03, y, z), C7, "titanium",
          axis="X", segments=18, parent=par_ep, lod=3, sub="EP-01")
        # magnetic circuit rings along body
        for r_i, dx in enumerate((0.14, 0.36)):
            C(f"EP02_hall_{k}_mag_ring_{r_i}", 0.28, 0.07, (xb + dx, y, z), C7, "titanium",
              axis="X", segments=18, parent=par_ep, lod=3, sub="EP-01")
        # cathode and bracket
        cy, cz = y + 0.25 * math.cos(a + D(30)), z + 0.25 * math.sin(a + D(30))
        C(f"EP02_hall_{k}_cathode", 0.04, 0.20, (xb + lh - 0.02, cy, cz), C7, "thruster_ceramic",
          axis="X", segments=12, parent=par_ep, lod=2, sub="EP-01")
        B(f"EP02_hall_{k}_cathode_bracket", (0.10, 0.16, 0.05), (xb + lh - 0.12, cy, cz), C7,
          "alu_alloy", parent=par_ep, lod=3, sub="EP-01")
        L(f"EP02_hall_{k}_cathode_cable", (xb + lh - 0.10, cy, cz), (fx - 0.02, y, z), 0.013,
          C7, "cable_black", lod=3, sub="EP-01", parent=par_ep)
        # gimbal yoke and pins
        for c, dx in enumerate((-0.07, 0.07)):
            B(f"EP02_hall_{k}_yoke_{c}", (0.045, 0.28, 0.08), (fx + 0.03 + dx, y, z), C7,
              "titanium", parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_hall_{k}_gimbal_pin", 0.022, 0.32, (fx + 0.03, y, z), C7, "titanium",
          axis="Y", segments=8, parent=par_ep, lod=3, sub="EP-01")
        # propellant inlet + flange and harness connector
        C(f"EP02_hall_{k}_prop_inlet", 0.026, 0.12, (xb + 0.12, y, z + 0.30), C7, "titanium",
          axis="Z", segments=8, parent=par_ep, lod=3, sub="EP-01")
        B(f"EP02_hall_{k}_harness_connector", (0.09, 0.09, 0.09), (xb + 0.10, y + 0.12, z + 0.28),
          C7, "instrument_gray", parent=par_ep, lod=3, sub="EP-01")

    # thrust frame gussets at ring joints
    for k in range(8):
        a = k * D(45) + D(22.5)
        B(f"EP02_frame_gusset_{k}", (0.24, 0.16, 0.16), (fx, rr * math.cos(a), rr * math.sin(a)),
          C7, "alu_alloy", rot=(a, 0, 0), parent=par_ep, lod=3, sub="EP-01")
        C(f"EP02_frame_gusset_bolt_{k}", 0.016, 0.22, (fx, rr * math.cos(a), rr * math.sin(a)),
          C7, "titanium", axis="X", segments=6, parent=par_ep, lod=3, sub="EP-01")

    # PPU boxes: fins, connectors, mounting feet
    for k in range(ep["ppu_count"]):
        a = k * D(90) + D(45)
        rho = 2.0
        sx_p, sy_p, sz_p = ep["ppu_box_size_m"]
        xp = 27.6
        yp = rho * math.cos(a)
        zp = rho * math.sin(a)
        for f in range(4):
            B(f"EP02_ppu_{k}_fin_{f}", (0.045, sy_p * 0.85, sz_p + 0.05),
              (xp + (f - 1.5) * 0.15, yp, zp), C7, "alu_alloy", rot=(a, 0, 0),
              parent=par_ep, lod=3, sub="EP-01")
        for c, dt in enumerate((-0.14, 0.14)):
            C(f"EP02_ppu_{k}_connector_{c}", 0.04, 0.09,
              (xp - sx_p / 2 - 0.04, (rho + dt) * math.cos(a), (rho + dt) * math.sin(a)),
              C7, "instrument_gray", axis="X", segments=10, parent=par_ep, lod=3, sub="EP-01")
        for c, dx in enumerate((-0.25, 0.25)):
            B(f"EP02_ppu_{k}_foot_{c}", (0.12, sy_p * 0.8, 0.05),
              (xp + dx, yp - 0.06 * math.cos(a), zp - 0.06 * math.sin(a)), C7, "titanium",
              rot=(a, 0, 0), parent=par_ep, lod=3, sub="EP-01")

    # propellant tanks: saddles, bosses, isolation valves, feed plumbing
    tr = ep["propellant_tank_radius_m"]
    tpar = SEC["SEC_power"]
    idx = 0
    for tx in ep["propellant_tank_centers_x_m"]:
        for ty in (0.78, -0.78):
            for s_i, dx in enumerate((-0.32, 0.32)):
                B(f"PT02_tank_{idx}_saddle_{s_i}", (0.14, 0.52, 0.36), (tx + dx, ty, -0.86),
                  C9, "alu_alloy", parent=tpar, lod=2, sub="PT-01")
                for b, dy in enumerate((-0.20, 0.20)):
                    C(f"PT02_tank_{idx}_saddle_bolt_{s_i}_{b}", 0.016, 0.04,
                      (tx + dx, ty + dy, -1.06), C9, "titanium", axis="Z", segments=6,
                      parent=tpar, lod=3, sub="PT-01")
            # tank boss / fill-drain port on top
            C(f"PT02_tank_{idx}_boss", 0.10, 0.14, (tx, ty, tr + 0.03), C9, "titanium",
              axis="Z", segments=12, parent=tpar, lod=3, sub="PT-01")
            C(f"PT02_tank_{idx}_boss_flange", 0.14, 0.03, (tx, ty, tr + 0.11), C9, "titanium",
              axis="Z", segments=14, parent=tpar, lod=3, sub="PT-01")
            B(f"PT02_tank_{idx}_isolation_valve", (0.14, 0.14, 0.16), (tx + 0.55, ty * 0.85, 0.45),
              C9, "alu_alloy", parent=tpar, lod=3, sub="PT-01")
            C(f"PT02_tank_{idx}_valve_handle", 0.045, 0.04, (tx + 0.55, ty * 0.85, 0.56),
              C9, "titanium", axis="Z", segments=10, parent=tpar, lod=3, sub="PT-01")
            L(f"PT02_tank_{idx}_feed_stub", (tx + 0.10, ty, tr + 0.03),
              (tx + 0.55, ty * 0.85, 0.52), 0.03, C7, "titanium", lod=3, sub="PT-01", parent=tpar)
            S(f"PT02_tank_{idx}_thermocouple", 0.035, (tx - 0.25, ty, -tr - 0.02), C9,
              "instrument_gray", parent=tpar, u=8, v=6, lod=3, sub="PT-01")
            idx += 1
    # pressurant manifold line
    L("PT02_pressurant_manifold", (19.0, 0.0, 0.95), (20.8, 0.0, 0.95), 0.035, C9, "titanium",
      lod=2, sub="PT-01")

    # ==================================================================
    # 6. OPTIONAL NTP: separate engine architecture detail
    # ==================================================================
    ntp = CFG["propulsion_ntp"]
    par_ntp = SEC["SEC_ntp"]
    ex = ntp["engine_center_x_m"]
    er = ntp["engine_radius_m"]
    el = ntp["engine_length_m"]
    nx = ntp["nozzle_x_m"]
    nl = ntp["nozzle_length_m"]
    tx = ntp["tank_center_x_m"]
    trn = ntp["tank_radius_m"]
    # thrust structure cone frame and struts
    for k in range(8):
        a = k * D(45) + D(22.5)
        L(f"NTP02_thrust_strut_{k}", (30.1, 1.4 * math.cos(a), 1.4 * math.sin(a)),
          (ex - el / 2, er * 0.85 * math.cos(a), er * 0.85 * math.sin(a)), 0.055, C8,
          "titanium", lod=2, sub="NTP-01", parent=par_ntp)
        C(f"NTP02_frame_node_{k}", 0.09, 0.16, (30.1, 1.4 * math.cos(a), 1.4 * math.sin(a)),
          C8, "titanium", axis="X", segments=10, parent=par_ntp, lod=3, sub="NTP-01")
    # tank girth bands and support brackets
    for k, dx in enumerate((-0.45, 0.45)):
        C(f"NTP02_tank_girth_band_{k}", trn + 0.02, 0.08, (tx + dx, 0.0, 0.0), C8,
          "titanium", axis="X", segments=24, parent=par_ntp, lod=3, sub="NTP-01", cap_ends=False)
    for k in range(4):
        a = k * D(90) + D(45)
        B(f"NTP02_tank_bracket_{k}", (0.20, 0.28, 0.16), (tx, 1.05 * math.cos(a), 1.05 * math.sin(a)),
          C8, "alu_alloy", rot=(a, 0, 0), parent=par_ntp, lod=3, sub="NTP-01")
    B("NTP02_tank_insulation_patch", (1.2, 0.9, 0.05), (tx, 0.0, trn + 0.02), C8, "gold_mli",
      parent=par_ntp, lod=3, sub="NTP-01")
    # feed system with valves and service ports
    for k, y in enumerate((0.45, -0.45)):
        L(f"NTP02_feed_line_seg_{k}", (tx + 0.9, y, 0), (32.2, y, 0), 0.06, C8, "titanium",
          lod=2, sub="NTP-01", parent=par_ntp)
        L(f"NTP02_feed_line_seg2_{k}", (32.2, y, 0), (33.4, y * 0.7, 0.0), 0.06, C8, "titanium",
          lod=2, sub="NTP-01", parent=par_ntp)
        B(f"NTP02_valve_{k}", (0.16, 0.16, 0.18), (32.2, y, 0.14), C8, "alu_alloy",
          parent=par_ntp, lod=3, sub="NTP-01")
        C(f"NTP02_valve_handle_{k}", 0.05, 0.04, (32.2, y, 0.26), C8, "titanium", axis="Z",
          segments=10, parent=par_ntp, lod=3, sub="NTP-01")
        C(f"NTP02_service_port_{k}", 0.04, 0.12, (tx + 0.2, y * 1.4, 0.75), C8, "instrument_gray",
          axis="Y", segments=10, parent=par_ntp, lod=3, sub="NTP-01")
    # engine mounting interface flange with bolt circle and turbopump detail
    C("NTP02_engine_mount_flange", er + 0.18, 0.10, (ex - el / 2 - 0.02, 0, 0), C8,
      "titanium", axis="X", segments=28, parent=par_ntp, lod=2, sub="NTP-01")
    bolt_circle("NTP02_mount", (ex - el / 2 - 0.02, 0, 0), "X", er + 0.13, 16, C8, "titanium",
                parent=par_ntp, br=0.02, bl=0.12, phase=D(11.25), lod=3, sub="NTP-01")
    C("NTP02_turbopump_pump", 0.20, 0.28, (ex - 0.20, er + 0.36, 0.0), C8, "titanium",
      axis="X", segments=16, parent=par_ntp, lod=3, sub="NTP-01")
    C("NTP02_turbopump_turbine", 0.16, 0.24, (ex + 0.22, er + 0.36, 0.0), C8, "titanium",
      axis="X", segments=16, parent=par_ntp, lod=3, sub="NTP-01")
    L("NTP02_turbopump_duct", (ex + 0.34, er + 0.30, 0.0), (ex, er * 0.75, 0.0), 0.06, C8,
      "titanium", lod=3, sub="NTP-01", parent=par_ntp)
    # nozzle stiffening rings and exit rim bolts
    for k, dx in enumerate((-0.45, -0.9, -1.35)):
        frac = (abs(dx)) / nl
        r_ring = 0.40 + (ntp["nozzle_exit_radius_m"] - 0.40) * (1.0 - frac * 2.0 if frac * 2.0 < 1 else 1.0)
        C(f"NTP02_nozzle_ring_{k}", r_ring + 0.02, 0.06, (nx + dx - 0.0, 0, 0), C8,
          "titanium", axis="X", segments=32, parent=par_ntp, cap_ends=False, lod=3, sub="NTP-01")
    for k in range(12):
        a = k * D(30)
        C(f"NTP02_nozzle_rim_bolt_{k}", 0.018, 0.06,
          (nx - 0.02, ntp["nozzle_exit_radius_m"] * math.cos(a), ntp["nozzle_exit_radius_m"] * math.sin(a)),
          C8, "titanium", axis="X", segments=6, parent=par_ntp, lod=3, sub="NTP-01")

    # ==================================================================
    # 7. PAYLOAD, AVIONICS, ANTENNAS AND SENSORS
    # ==================================================================
    pb = CFG["payload"]
    par_pb = SEC["SEC_payload"]
    rad_pb = pb["radius_m"]
    # service panel bolts + handles, handrails, MLI patches, connectors
    for k, a in enumerate((0, D(90), D(180), D(270))):
        for b, dx in enumerate((-0.55, 0.55)):
            for c, dz in enumerate((-0.38, 0.38)):
                C(f"PB02_service_panel_{k}_bolt_{b}{c}", 0.016, 0.03,
                  (pb["center_x_m"] + dx, (rad_pb + 0.10) * math.cos(a),
                   (rad_pb + 0.10) * math.sin(a) + dz * 0.0),
                  C5, "titanium", axis="Y", segments=6, parent=par_pb, lod=3, sub="PB-01")
        B(f"PB02_service_panel_{k}_handle", (0.26, 0.035, 0.04),
          (pb["center_x_m"], (rad_pb + 0.11) * math.cos(a), (rad_pb + 0.11) * math.sin(a)),
          C5, "titanium", rot=(a, 0, 0), parent=par_pb, lod=3, sub="PB-01")
    for k, xh in enumerate((-27.0, -25.8, -24.6, -23.6)):
        for side in (1, -1):
            s = "t" if side > 0 else "b"
            B(f"PB02_handrail_{k}_{s}", (0.85, 0.035, 0.035),
              (xh, 0.0, side * (rad_pb + 0.10)), C5, "titanium", parent=par_pb, lod=3, sub="PB-01")
            for e, dx in enumerate((-0.38, 0.38)):
                B(f"PB02_handrail_{k}_{s}_post_{e}", (0.04, 0.04, 0.10),
                  (xh + dx, 0.0, side * (rad_pb + 0.05)), C5, "titanium", parent=par_pb, lod=3, sub="PB-01")
    for k, xm in enumerate((-26.85, -24.65)):
        for side in (1, -1):
            B(f"PB02_mli_patch_{k}_{'t' if side > 0 else 'b'}", (0.55, 1.2, 0.02),
              (xm, 0.0, side * (rad_pb + 0.045)), C5, "gold_mli", parent=par_pb, lod=3, sub="PB-01")
    for k in range(4):
        a = k * D(90) + D(45)
        C(f"PB02_umbilical_connector_{k}", 0.05, 0.10, ringpos(-22.7, rad_pb + 0.02, a), C5,
          "instrument_gray", axis="X", segments=10, parent=par_pb, lod=3, sub="PB-01")
        C(f"PB02_umbilical_gland_{k}", 0.032, 0.07, ringpos(-22.78, rad_pb + 0.02, a), C5,
          "cable_black", axis="X", segments=8, parent=par_pb, lod=3, sub="PB-01")
    for k, a in enumerate((D(20), D(160), D(250))):
        S(f"PB02_launch_lock_{k}", 0.06, ringpos(-23.0, rad_pb + 0.06, a), C5, "titanium",
          parent=par_pb, u=10, v=6, lod=3, sub="PB-01")
    for k, side in enumerate((1, -1)):
        for b, dx in enumerate((-0.6, 0.6)):
            C(f"PB02_platform_bolt_{k}_{b}", 0.018, 0.04,
              (-26.4 + dx, side * 0.42, side * (rad_pb + 0.34)), C5, "titanium",
              axis="Z", segments=6, parent=par_pb, lod=3, sub="PB-01")

    # avionics: fins, bolts, connectors, mounting feet
    av = CFG["avionics"]
    par_av = SEC["SEC_avionics"]
    sx_a, sy_a, sz_a = av["box_size_m"]
    for k in range(av["module_count"]):
        a = k * D(90) + D(45)
        rho = 1.78
        base = ringpos(av["center_x_m"], rho, a)
        for f in range(4):
            B(f"AV02_fin_{k}_{f}", (0.045, 0.60, sz_a + 0.06),
              ringpos(av["center_x_m"] + (f - 1.5) * 0.16, rho, a), C6, "alu_alloy",
              rot=(a, 0, 0), parent=par_av, lod=3, sub="AV-01")
        for fx, dx in enumerate((-0.36, 0.36)):
            for fy, dy in enumerate((-0.24, 0.24)):
                C(f"AV02_bolt_{k}_{fx}{fy}", 0.015, 0.03, ringpos(av["center_x_m"] + dx, rho, a, dr=0.32, dt=dy),
                  C6, "titanium", axis="Y", segments=6, parent=par_av, lod=3, sub="AV-01")
        for c, dt in enumerate((-0.18, 0.18)):
            C(f"AV02_connector_{k}_{c}", 0.045, 0.09, ringpos(av["center_x_m"] + 0.52, rho, a, dr=0.0, dt=dt),
              C6, "instrument_gray", axis="X", segments=10, parent=par_av, lod=3, sub="AV-01")
        for c, dx in enumerate((-0.30, 0.30)):
            B(f"AV02_mount_foot_{k}_{c}", (0.12, 0.70, 0.06), ringpos(av["center_x_m"] + dx, rho, a, dr=-0.02),
              C6, "titanium", rot=(a, 0, 0), parent=par_av, lod=3, sub="AV-01")

    # antenna gimbal, dish back ribs, waveguide; tracker mounts; camera sunshades
    an = CFG["antenna"]
    par_an = SEC["SEC_antenna"]
    dish = an["hg_dish"]
    dx_d = dish["center_x_m"]
    dr_d = dish["radius_m"]
    dd_d = dish["depth_m"]
    for c, dy in enumerate((-0.22, 0.22)):
        B(f"AN02_gimbal_yoke_{c}", (0.30, 0.06, 0.36), (dx_d + dd_d / 2 + 0.06, dy, 0.0),
          C12, "alu_alloy", parent=par_an, lod=2, sub="AN-01")
    C("AN02_gimbal_bearing", 0.20, 0.10, (dx_d + dd_d / 2 + 0.02, 0.0, 0.0), C12, "titanium",
      axis="X", segments=20, parent=par_an, lod=2, sub="AN-01")
    bolt_circle("AN02_gimbal", (dx_d + dd_d / 2 + 0.02, 0.0, 0.0), "X", 0.16, 8, C12,
                "titanium", parent=par_an, br=0.015, bl=0.06, phase=D(22.5), lod=3, sub="AN-01")
    for k in range(6):
        a = k * D(60)
        L(f"AN02_dish_backrib_{k}", (dx_d + dd_d / 2 - 0.02, 0.25 * math.cos(a), 0.25 * math.sin(a)),
          (dx_d - 0.05, dr_d * 0.82 * math.cos(a), dr_d * 0.82 * math.sin(a)), 0.026, C12,
          "titanium", lod=3, sub="AN-01", parent=par_an)
    L("AN02_waveguide_feed", (dx_d + dd_d / 2, 0.0, 0.0), (dx_d - dd_d / 2 - 0.55, 0.0, 0.0), 0.04,
      C12, "titanium", lod=3, sub="AN-01", parent=par_an)
    # low-gain antenna mounts
    for k in range(an["low_gain_count"]):
        a = k * D(90) + D(20)
        r0 = 1.65
        C(f"AN03_lga_mount_{k}", 0.07, 0.10, (-22.9, r0 * math.cos(a), r0 * math.sin(a)), C12,
          "alu_alloy", axis="Y", rot=(a, 0, 0), segments=10, parent=par_an, lod=3, sub="AN-02")
    # star tracker sun baffles and mount plates
    for k, a in enumerate((D(35), D(-35))):
        r0 = 1.72
        C(f"SENS01_baffle_tube_{k}", 0.13, 0.22, (-23.0, (r0 + 0.36) * math.cos(a), (r0 + 0.36) * math.sin(a)),
          C12, "instrument_gray", axis="Y", rot=(a, 0, 0), segments=16, parent=par_an, lod=3, sub="SENS-01")
        B(f"SENS01_mount_plate_{k}", (0.36, 0.04, 0.40), (-23.0, (r0 - 0.20) * math.cos(a), (r0 - 0.20) * math.sin(a)),
          C12, "alu_alloy", rot=(a, 0, 0), parent=par_an, lod=3, sub="SENS-01")
    # camera lens rings + sunshades
    for k, y in enumerate((-0.55, 0.55)):
        C(f"SENS02_sunshade_{k}", 0.175, 0.22, (-27.34, y, 1.88), C12, "instrument_gray",
          axis="X", segments=20, parent=par_an, lod=3, sub="SENS-02", cap_ends=False)
        C(f"SENS02_lens_ring_{k}", 0.18, 0.03, (-27.22, y, 1.88), C12, "titanium",
          axis="X", segments=20, parent=par_an, lod=3, sub="SENS-02")
        for b in range(4):
            ab = b * D(90) + D(45)
            C(f"SENS02_camera_mount_bolt_{k}_{b}", 0.014, 0.03,
              (-27.0 + 0.13 * math.cos(ab), y + 0.11 * math.sin(ab), 1.68 + 0.085),
              C12, "titanium", axis="Z", segments=6, parent=par_an, lod=3, sub="SENS-02")
    # LIDAR base bolts and cable
    for b in range(4):
        ab = b * D(90) + D(45)
        C(f"SENS04_base_bolt_{b}", 0.014, 0.03,
          (-25.4 + 0.20 * math.cos(ab), 0.25 + 0.20 * math.sin(ab), 2.06), C12, "titanium",
          axis="Z", segments=6, parent=par_an, lod=3, sub="SENS-04")
    L("SENS04_power_cable", (-25.4, 0.25, 1.80), (-25.0, 0.45, 1.60), 0.014, C12, "cable_black",
      lod=3, sub="SENS-04", parent=par_an)

    # ==================================================================
    # 8. POWER SYSTEM: battery cooling plates, tie-downs, PMAD terminals
    # ==================================================================
    ps = CFG["power_system"]
    bat = ps["battery"]
    pmad = ps["pmad"]
    par_pw = SEC["SEC_power"]
    for k, x in enumerate(bat["module_centers_x_m"]):
        B(f"ES02_cooling_plate_{k}", (0.92, 0.82, 0.03), (x, 0.0, bat["offset_z_m"] - 0.37), C9,
          "titanium", parent=par_pw, lod=3, sub="ES-01")
        for b, dx in enumerate((-0.42, 0.42)):
            B(f"ES02_tiedown_{k}_{b}", (0.05, 0.30, 0.16), (x + dx, 0.0, bat["offset_z_m"] + 0.28),
              C9, "alu_alloy", parent=par_pw, lod=3, sub="ES-01")
            C(f"ES02_tiedown_bolt_{k}_{b}", 0.016, 0.03, (x + dx, 0.0, bat["offset_z_m"] + 0.37),
              C9, "titanium", axis="Z", segments=6, parent=par_pw, lod=3, sub="ES-01")
        for c, dx in enumerate((-0.30, 0.30)):
            C(f"ES02_terminal_{k}_{c}", 0.045, 0.08, (x + dx, 0.50, bat["offset_z_m"] + 0.36),
              C9, "instrument_gray", axis="Y", segments=10, parent=par_pw, lod=3, sub="ES-01")
    for k, x in enumerate(pmad["centers_x_m"]):
        for f in range(4):
            B(f"PM02_fin_{k}_{f}", (0.045, 0.84, 0.05), (x + (f - 1.5) * 0.24, 0.0, pmad["offset_z_m"] + 0.37),
              C9, "alu_alloy", parent=par_pw, lod=3, sub="PM-01")
        for c, dy in enumerate((-0.28, 0.28)):
            C(f"PM02_connector_{k}_{c}", 0.05, 0.10, (x - 0.58, dy, pmad["offset_z_m"]),
              C9, "instrument_gray", axis="X", segments=10, parent=par_pw, lod=3, sub="PM-01")
            C(f"PM02_gland_{k}_{c}", 0.03, 0.07, (x - 0.65, dy, pmad["offset_z_m"]),
              C9, "cable_black", axis="X", segments=8, parent=par_pw, lod=3, sub="PM-01")
        for b, dx in enumerate((-0.48, 0.48)):
            for c, dy in enumerate((-0.36, 0.36)):
                C(f"PM02_bolt_{k}_{b}{c}", 0.015, 0.03, (x + dx, dy, pmad["offset_z_m"] + 0.36),
                  C9, "titanium", axis="Z", segments=6, parent=par_pw, lod=3, sub="PM-01")
        B(f"PM02_handle_{k}", (0.30, 0.04, 0.05), (x, 0.0, pmad["offset_z_m"] + 0.40), C9,
          "titanium", parent=par_pw, lod=3, sub="PM-01")

    # ==================================================================
    # 9. Detail cameras for LOD 2/3 close-ups
    # ==================================================================
    cam_coll = "14_LIGHTING_AND_CAMERAS"
    m.camera("CAM_hero_v2", (50, 44, 26), (0, 0, 0), 40, cam_coll)
    m.camera("CAM_reactor_cutaway", (40.5, 9.5, 5.5), (25.3, 0, 0), 72, cam_coll)
    m.camera("CAM_brayton_detail", (18.6, 6.2, 4.0), (22.3, 1.4, 0.4), 60, cam_coll)
    m.camera("CAM_ep_cluster_cutaway", (37.5, 11.0, 7.5), (29.0, 0.8, 0.3), 55, cam_coll)
    m.camera("CAM_radiator_loop", (21.6, 6.8, 4.2), (17.6, 2.7, 0.1), 52, cam_coll)
    m.camera("CAM_solar_detail", (-8.2, 6.2, 3.8), (-14.0, 2.6, 0.0), 58, cam_coll)
    m.camera("CAM_truss_joint", (4.4, 3.6, 2.2), (2.0, 0.9, 0.9), 55, cam_coll)
    m.camera("CAM_payload_detail", (-33.5, 6.5, 4.0), (-26.5, 0.4, 1.0), 58, cam_coll)

    print("DETAIL_PASS added_objects=", len(created))
    return created
