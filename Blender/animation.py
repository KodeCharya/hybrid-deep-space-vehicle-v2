"""Engineering presentation animation for the Hybrid Deep Space Vehicle.

Builds the camera path and wing deployment keyframes on hybrid_spacecraft.blend,
renders frames (EEVEE) and encodes an H.264 mp4 with ffmpeg.

Run:
  blender --background --factory-startup Blender/hybrid_spacecraft.blend --python Blender/animation.py
  ... -- --start 1 --end 120 --outdir /tmp/anim_chunk   (render a frame range only)
  ... -- --test                                          (render 4 test frames)
  ... -- --encode                                        (only encode existing frames)
"""
import os
import subprocess
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ANIM_DIR = os.path.join(ROOT, "Animation")
FRAMES_DIR = os.path.join(ANIM_DIR, "frames")
MP4_PATH = os.path.join(ANIM_DIR, "spacecraft_presentation.mp4")
os.makedirs(FRAMES_DIR, exist_ok=True)

FPS = 12
FRAME_END = 720  # 60 seconds at 12 fps

# Camera key poses: (frame, camera_location, target_location)
CAM_KEYS = [
    (1,   (110.0, 90.0, 60.0),  (0.0, 0.0, 0.0)),    # Scene 1: distant intro
    (120, (66.0, 66.0, 40.0),   (0.0, 0.0, 0.0)),    # approach & orbit
    (200, (16.0, 38.0, 22.0),   (0.0, 0.0, 0.0)),    # Scene 2: structural architecture
    (290, (44.0, 24.0, 16.0),   (24.0, 0.0, 0.0)),   # Scene 3: reactor & power
    (370, (32.0, 40.0, 26.0),   (14.0, 0.0, 0.0)),   # Scene 4: radiator deployment
    (470, (-6.0, 34.0, 24.0),   (-10.0, 0.0, 0.0)),  # Scene 5: solar deployment
    (560, (50.0, 26.0, 16.0),   (27.0, 0.0, 0.0)),   # Scene 6: propulsion
    (620, (28.0, 55.0, 34.0),   (4.0, 0.0, 0.0)),    # Scene 7: system integration
    (720, (70.0, 72.0, 44.0),   (0.0, 0.0, 0.0)),    # Scene 8: final presentation
]

RADIATOR_DEPLOY = (305, 385)
SOLAR_DEPLOY = (415, 490)


def setup_animation():
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = FRAME_END
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.eevee.taa_render_samples = 12
    except Exception:
        pass

    # labels and optional NTP hidden during the main presentation
    bpy.data.collections["13_LABELS_AND_ANNOTATIONS"].hide_render = True
    bpy.data.collections["08_NUCLEAR_THERMAL_PROPULSION"].hide_render = True

    # --- animated camera + tracked target ---
    cam_data = bpy.data.cameras.new("CAM_anim")
    cam_data.lens = 36.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 3000.0
    cam = bpy.data.objects.new("CAM_anim", cam_data)
    coll = bpy.data.collections["14_LIGHTING_AND_CAMERAS"]
    coll.objects.link(cam)

    target = bpy.data.objects.new("ANIM_target", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 1.0
    coll.objects.link(target)

    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    for frame, cam_loc, tgt_loc in CAM_KEYS:
        cam.location = Vector(cam_loc)
        cam.keyframe_insert(data_path="location", frame=frame)
        target.location = Vector(tgt_loc)
        target.keyframe_insert(data_path="location", frame=frame)
    scene.camera = cam

    # --- wing deployment (accordion fold via local Y scale) ---
    wing_names = [ob for ob in bpy.data.objects
                  if ob.type == "EMPTY" and "deploy_axis" in ob]
    stowed_scale = 0.04
    for ob in wing_names:
        is_radiator = ob.name.startswith("RD01_wing_empty")
        start, end = RADIATOR_DEPLOY if is_radiator else SOLAR_DEPLOY
        ob.scale = (1.0, stowed_scale, 1.0)
        ob.keyframe_insert(data_path="scale", frame=1)
        ob.keyframe_insert(data_path="scale", frame=start)
        ob.scale = (1.0, 1.0, 1.0)
        ob.keyframe_insert(data_path="scale", frame=end)

    # Set all f-curves to smooth bezier interpolation.
    for action in bpy.data.actions:
        try:
            for fc in action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
        except Exception:
            pass

    return cam, target


def encode():
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(FPS),
        "-start_number", "1",
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-movflags", "+faststart",
        MP4_PATH,
    ]
    subprocess.run(cmd, check=True)
    print("ENCODED", MP4_PATH)


def render_range(start, end, outdir, step=1):
    scene = bpy.context.scene
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    for f in range(start, end + 1, step):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"frame_{f:04d}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        if f == start or (f - start) % 10 == 0:
            print(f"FRAME {f}/{end} {time.time()-t:.2f}s elapsed {time.time()-t0:.0f}s", flush=True)
    print("RANGE_DONE", start, end, f"{time.time()-t0:.0f}s", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    if "--encode" in args:
        encode()
        return

    setup_animation()

    if "--test" in args:
        render_range(1, 1, "/tmp/anim_test")
        render_range(290, 290, "/tmp/anim_test")
        render_range(370, 370, "/tmp/anim_test")
        render_range(470, 470, "/tmp/anim_test")
        render_range(720, 720, "/tmp/anim_test")
        return

    start, end, outdir = 1, FRAME_END, FRAMES_DIR
    for i, a in enumerate(args):
        if a == "--start":
            start = int(args[i + 1])
        elif a == "--end":
            end = int(args[i + 1])
        elif a == "--outdir":
            outdir = args[i + 1]
    render_range(start, end, outdir)
    if start == 1 and end == FRAME_END and outdir == FRAMES_DIR:
        encode()


if __name__ == "__main__":
    main()
