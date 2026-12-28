"""Spacecraft material library for the Hybrid Nuclear-Solar Deep Space Vehicle.

All materials use Principled BSDF. Colours are approximate linear RGB values
chosen for a realistic aerospace look (no neon or fantasy materials).
"""
import bpy


# name: dict(base=(r,g,b), metallic, roughness, emission=(r,g,b) or None, emission_strength, alpha)
MATERIAL_SPECS = {
    "carbon_fiber":      dict(base=(0.030, 0.032, 0.036), metallic=0.35, roughness=0.42),
    "alu_alloy":         dict(base=(0.60, 0.62, 0.66), metallic=0.95, roughness=0.32),
    "titanium":          dict(base=(0.40, 0.42, 0.45), metallic=1.00, roughness=0.28),
    "reactor_ceramic":   dict(base=(0.68, 0.63, 0.55), metallic=0.45, roughness=0.50),
    "shielding":         dict(base=(0.10, 0.095, 0.09), metallic=1.00, roughness=0.50),
    "radiator_coat":     dict(base=(0.015, 0.016, 0.020), metallic=0.20, roughness=0.65),
    "solar_cell":        dict(base=(0.006, 0.012, 0.045), metallic=0.55, roughness=0.12),
    "solar_frame":       dict(base=(0.66, 0.68, 0.72), metallic=1.00, roughness=0.30),
    "payload_white":     dict(base=(0.82, 0.83, 0.85), metallic=0.10, roughness=0.45),
    "gold_mli":          dict(base=(0.80, 0.58, 0.08), metallic=1.00, roughness=0.22),
    "silver_mli":        dict(base=(0.78, 0.80, 0.84), metallic=1.00, roughness=0.18),
    "antenna_metal":     dict(base=(0.82, 0.84, 0.87), metallic=1.00, roughness=0.12),
    "cable_black":       dict(base=(0.008, 0.008, 0.010), metallic=0.00, roughness=0.60),
    "thruster_metal":    dict(base=(0.30, 0.31, 0.36), metallic=1.00, roughness=0.25),
    "thruster_ceramic":  dict(base=(0.12, 0.13, 0.17), metallic=0.20, roughness=0.40),
    "battery_module":    dict(base=(0.14, 0.16, 0.19), metallic=0.55, roughness=0.38),
    "instrument_gray":   dict(base=(0.30, 0.31, 0.34), metallic=0.50, roughness=0.40),
    "dark_glass":        dict(base=(0.004, 0.007, 0.016), metallic=0.60, roughness=0.05),
    "plasma_blue":       dict(base=(0.15, 0.35, 0.75), metallic=0.00, roughness=0.30,
                              emission=(0.40, 0.70, 1.00), emission_strength=5.0),
    "annotation":        dict(base=(0.75, 0.90, 1.00), metallic=0.00, roughness=0.60,
                              emission=(0.62, 0.82, 1.00), emission_strength=1.6),
    "annotation_line":   dict(base=(0.55, 0.75, 0.95), metallic=0.00, roughness=0.60,
                              emission=(0.45, 0.68, 0.95), emission_strength=1.2),
}


def _make_material(name, spec):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bsdf = n
                break
    base = spec.get("base", (0.5, 0.5, 0.5))
    bsdf.inputs["Base Color"].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs["Metallic"].default_value = spec.get("metallic", 0.0)
    bsdf.inputs["Roughness"].default_value = spec.get("roughness", 0.5)
    if spec.get("emission"):
        em = spec["emission"]
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (em[0], em[1], em[2], 1.0)
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (em[0], em[1], em[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = spec.get("emission_strength", 1.0)
    mat.diffuse_color = (base[0], base[1], base[2], 1.0)
    return mat


def create_materials():
    """Create and return {name: material} for every spacecraft material."""
    mats = {}
    for name, spec in MATERIAL_SPECS.items():
        old = bpy.data.materials.get(name)
        if old:
            bpy.data.materials.remove(old)
        mats[name] = _make_material(name, spec)
    return mats
