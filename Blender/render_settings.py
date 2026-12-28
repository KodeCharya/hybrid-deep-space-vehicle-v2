"""Render settings, world and lighting for the spacecraft visualization.

Engine: EEVEE (works on CPU/offscreen). No GPU is assumed.
"""
import math
import bpy


def setup_render(scene, res_x=1280, res_y=720, samples=32):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass
    try:
        scene.eevee.use_raytracing = True
    except Exception:
        pass
    # Colour management: prefer AgX, fall back to Standard/None.
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = vt
            break
        except Exception:
            continue
    try:
        scene.view_settings.look = "None"
    except Exception:
        pass
    scene.view_settings.exposure = 0.35
    scene.view_settings.gamma = 1.0


def setup_world(scene):
    world = bpy.data.worlds.get("SpaceWorld")
    if world is None:
        world = bpy.data.worlds.new("SpaceWorld")
    world.use_nodes = True
    nt = world.node_tree
    bg = None
    for n in nt.nodes:
        if n.type == "BACKGROUND":
            bg = n
            break
    if bg is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        out = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], out.inputs[0])
    # Deep-space blue-black ambient so metallic materials pick up a reflection tint.
    bg.inputs[0].default_value = (0.070, 0.090, 0.130, 1.0)
    bg.inputs[1].default_value = 1.0
    scene.world = world
    return world


def setup_lights(scene, coll):
    """Create sun + key/fill/rim area lights and link to collection `coll`."""
    # Sun light (primary illumination)
    sun_data = bpy.data.lights.new("SUN_key", type="SUN")
    sun_data.energy = 5.0
    sun_data.angle = math.radians(2.0)
    sun_data.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("SUN_key", sun_data)
    sun.rotation_euler = (math.radians(52.0), 0.0, math.radians(38.0))
    coll.objects.link(sun)

    def area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        from mathutils import Vector
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        coll.objects.link(ob)
        return ob

    # Key light (cool white), fill light (soft blue), rim light (warm)
    area("AREA_key", (40, -45, 38), (0, 0, 0), 140000, 32, (0.95, 0.97, 1.0))
    area("AREA_fill", (-45, 35, 20), (0, 0, 0), 70000, 38, (0.70, 0.82, 1.0))
    area("AREA_rim", (-20, -60, -25), (0, 0, 0), 60000, 30, (1.0, 0.88, 0.74))
    area("AREA_top", (0, 0, 55), (0, 0, 0), 60000, 40, (0.88, 0.93, 1.0))


def setup_lighting(scene, coll):
    setup_world(scene)
    setup_lights(scene, coll)
