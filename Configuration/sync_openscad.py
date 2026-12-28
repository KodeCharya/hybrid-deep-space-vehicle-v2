#!/usr/bin/env python3
"""Generate OpenSCAD/global_parameters.scad from Configuration/spacecraft_parameters.json.

Rule: 1 metre = 1000 millimetres. All OpenSCAD variables are emitted in mm,
prefixed with the section name to avoid collisions. Run this after editing the JSON.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "Configuration", "spacecraft_parameters.json")
OUT_PATH = os.path.join(ROOT, "OpenSCAD", "global_parameters.scad")

SKIP_SECTIONS = {"meta", "collections", "overall"}
KEEP_UNSCALED = {
    # values that are not lengths
    "wing_count", "wing_count_total", "wings_per_side", "unit_count", "box_count",
    "panel_segments_x", "panel_segments_y", "boom_count_per_wing",
    "heat_pipe_count_per_wing", "instrument_platform_count", "mli_band_count",
    "service_panel_count", "module_count", "low_gain_count", "star_tracker_count",
    "camera_count", "ion_thruster_count", "hall_thruster_count", "ppu_count",
    "propellant_tank_count", "support_strut_count", "nominal_output_kwe",
    "temperature_k", "shadow_cone_deg", "stowed_scale", "enabled", "area_target_m2",
    "area_per_100kwe_m2", "nominal_capacity_kwh", "wing_centers_x_m",
    "module_centers_x_m", "propellant_tank_centers_x_m", "module_size_m",
    "box_size_m", "unit_size_m", "tank_size_m", "distribution_voltage_vdc",
    "bus_voltage_vdc", "facing", "converter_type", "note", "id", "name",
    "gross_mass_kg_range", "reactor_power_range_kwe",
    "nozzle_exit_radius_m", "nozzle_length_m", "nozzle_x_m",
    "tank_radius_m", "tank_center_x_m",
    "engine_radius_m", "engine_length_m", "engine_center_x_m",
    "reference_power_kwe", "nominal_power_kwe", "nominal_mass_kg",
}


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        s = ("%.4f" % v).rstrip("0").rstrip(".")
        return s if s else "0"
    return str(v)


def m2mm(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        r = round(v * 1000.0, 4)
        return r
    return v


def main():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    lines = []
    lines.append("// AUTO-GENERATED from Configuration/spacecraft_parameters.json")
    lines.append("// Units: millimetres (1 m = 1000 mm). Do not edit by hand; run sync_openscad.py.")
    lines.append("")

    def emit(section, key, value):
        name = f"{section.upper()}__{key.upper()}"
        if isinstance(value, bool):
            lines.append(f"{name} = {'true' if value else 'false'};")
        elif isinstance(value, dict):
            for k, v in value.items():
                emit(f"{section}_{key}", k, v)
        elif isinstance(value, (int, float)):
            if key.endswith("_m") or key.endswith("_x_m") or key.endswith("_y_m") or key.endswith("_z_m"):
                lines.append(f"{name} = {fmt(m2mm(value))};  // mm")
            else:
                lines.append(f"{name} = {fmt(value)};")
        elif isinstance(value, list):
            mm_list = key.endswith("_m") and key not in ("stowed_scale",)
            vals = [m2mm(x) if mm_list else x for x in value]
            lines.append(f"{name} = [{', '.join(fmt(x) for x in vals)}];")
        elif isinstance(value, str):
            lines.append(f'{name} = "{value}";')

    # Overall values we need (converted to mm for length keys)
    ov = cfg["overall"]
    for k, v in ov.items():
        if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and k.endswith("_m"):
            lines.append(f"OVERALL__{k.upper()} = [{fmt(m2mm(v[0]))}, {fmt(m2mm(v[1]))}];  // mm")
        elif isinstance(v, (int, float)) and k.endswith("_m"):
            lines.append(f"OVERALL__{k.upper()} = {fmt(m2mm(v))};  // mm")
        elif isinstance(v, (int, float)):
            lines.append(f"OVERALL__{k.upper()} = {fmt(v)};")
        elif isinstance(v, str):
            lines.append(f'OVERALL__{k.upper()} = "{v}";')

    lines.append("")
    for sec in ("reactor", "shielding", "power_conversion", "power_conditioning",
                "radiator", "solar", "payload", "avionics", "antenna",
                "propulsion_electric", "propulsion_ntp", "power_system"):
        if sec not in cfg:
            continue
        sh = cfg[sec]
        for key, val in sh.items():
            if key in ("note", "id", "name", "converter_type"):
                continue
            emit(sec, key, val)
        lines.append("")

    # Scalar helper: mm conversion
    lines.append("// Conversion helper")
    lines.append("function m_to_mm(v) = v * 1000;")
    lines.append("")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Wrote", OUT_PATH)
    print("Lines:", len(lines))


if __name__ == "__main__":
    main()
