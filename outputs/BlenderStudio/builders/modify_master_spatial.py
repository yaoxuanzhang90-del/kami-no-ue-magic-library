"""Make a reversible spatial revision from the validated master.

This script opens the original master, keeps every world asset, material, light,
and post setting, replaces only the opening camera keys with an elevated garden
survey and descent to the estate entrance, and identifies Yoruko's bedroom chair
as a green private reading chair. The source master is never overwritten.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "shots" / "Yugyouji_MagicLibrary_Master.blend"
OUTPUT = ROOT / "shots" / "Yugyouji_MagicLibrary_Master_v2_SpatialRevision.blend"

# The original score module contains the validated analytic path used by the
# master. Importing it lets the revision reuse the same post-entrance route.
sys.path.insert(0, str(ROOT / "builders" / "kami"))
import path85  # noqa: E402


def set_opening_score():
    """Keep the original 13.78 s onward score and replace the opening."""
    path85.SCORE = [
        (0.0,   0.00, -30.00, 18.00, 0.0, -24.0, 30.0, 36.0, 5.6),
        (3.5,   0.00, -28.00, 16.00, 0.0, -20.5, 30.0, 34.0, 5.4),
        (7.0,  -0.20, -24.00, 12.00, 0.5, -15.5, 29.0, 29.0, 5.0),
        (10.5, -0.30, -18.00,  7.50, 1.0,  -9.5, 27.0, 22.0, 4.6),
        (13.0, -0.20, -10.00,  4.50, 1.0,  -4.0, 25.0, 14.0, 4.3),
        # From the approach handoff onward, use the validated master route.
        *path85.SCORE[6:],
    ]
    path85.times = [p[0] for p in path85.SCORE]
    path85.raw_pose.cache_clear()
    path85.pose_at.cache_clear()


def fcurve_map(action):
    """Return (data_path, array_index) to keyframe curve for every slot."""
    found = {}
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    found[(fc.data_path, fc.array_index)] = fc
    return found


def remove_early_keys(curves, last_frame: int):
    for fc in curves.values():
        for point in list(fc.keyframe_points)[::-1]:
            if point.co.x <= last_frame:
                fc.keyframe_points.remove(point)
        fc.update()


def insert_early_keys(curves, camera, last_frame: int):
    # One exact sample per output frame avoids any ambiguity at the transition
    # from the new descent to the original frame-332 handoff.
    for frame in range(1, last_frame + 1):
        x, y, z, yaw, pitch, lens, focus, fstop = path85.pose_at((frame - 1) / 24.0)
        values = {
            ("location", 0): x,
            ("location", 1): y,
            ("location", 2): z,
            ("rotation_euler", 0): math.radians(90.0 + pitch),
            ("rotation_euler", 1): 0.0,
            ("rotation_euler", 2): math.radians(yaw),
            ("lens", 0): lens,
            ("dof.focus_distance", 0): focus,
            ("dof.aperture_fstop", 0): fstop,
        }
        for key, value in values.items():
            fc = curves.get(key)
            if fc is None:
                raise RuntimeError(f"missing camera fcurve {key}")
            fc.keyframe_points.insert(frame, value, options={'FAST'})
    for fc in curves.values():
        # Linear only across the dense early samples. Existing tail keys remain
        # untouched and keep their validated interpolation and handoff.
        for point in fc.keyframe_points:
            if point.co.x <= last_frame:
                point.interpolation = 'LINEAR'
        fc.update()


def revise_camera():
    scene = bpy.context.scene
    camera = bpy.data.objects.get("CAM_OneTake_Main")
    if camera is None or camera.type != 'CAMERA':
        raise RuntimeError("CAM_OneTake_Main not found")
    scene.camera = camera
    scene.frame_start = 1
    scene.frame_end = 2040
    scene.render.fps = 24
    set_opening_score()
    action = camera.animation_data.action if camera.animation_data else None
    if action is None:
        raise RuntimeError("camera action missing")
    curves = fcurve_map(action)
    # Frame 332 is the exact 13.78 s keyframe from the original master. Keep it
    # and all later keyframes intact, so the established interior route remains.
    remove_early_keys(curves, 331)
    insert_early_keys(curves, camera, 331)

    # Keep the hidden spline guides coherent with the revised camera.
    for name, target in (("RIG_Camera_Path_Spline", False), ("RIG_Camera_Target_Spline", True)):
        obj = bpy.data.objects.get(name)
        if not obj or not obj.data.splines:
            continue
        points = obj.data.splines[0].points
        for i, point in enumerate(points):
            x, y, z, yaw, pitch, lens, focus, fstop = path85.pose_at(i / 8.0)
            if target:
                yaw_r = math.radians(yaw)
                pitch_r = math.radians(pitch)
                x -= math.sin(yaw_r) * math.cos(pitch_r) * focus
                y += math.cos(yaw_r) * math.cos(pitch_r) * focus
                z += math.sin(pitch_r) * focus
            point.co = (x, y, z, 1.0)
        obj.data.update_tag()

    # Make the opening marker describe the revised establishing shot.
    for marker in scene.timeline_markers:
        if marker.frame == 1:
            marker.name = 'I   •   Garden approach'
            break
    camera["spatial_revision"] = "Aerial garden survey -> estate entrance -> original interior route"
    camera["handoff_frame"] = 332
    return camera


def revise_yoruko_chair():
    chair = bpy.data.objects.get("Velvet fireside chair")
    if chair is None:
        # Idempotence if the script is rerun on its own output.
        chair = bpy.data.objects.get("Yoruko · private reading chair")
    if chair is None:
        raise RuntimeError("Yoruko bedroom chair not found")
    chair.name = "Yoruko · private reading chair"
    chair["room"] = "Yoruko bedroom"
    chair["spatial_role"] = "private reading chair"
    chair["reference_note"] = "Original bedroom reference, retained in the bedroom cell"
    green = bpy.data.materials.get("green")
    if green is None:
        raise RuntimeError("green material not found")
    changed = 0
    for slot in chair.material_slots:
        if slot.material and slot.material.name in {"wine", "hide"}:
            slot.link = 'OBJECT'
            slot.material = green
            changed += 1
    if not changed:
        # Keep a deliberate explicit material slot if the source build has
        # already renamed the upholstery material.
        for slot in chair.material_slots:
            if slot.material and slot.material.name.lower() in {"hide", "leather", "wine"}:
                slot.link = 'OBJECT'
                slot.material = green
                changed += 1
    chair["upholstery_revision"] = "green velvet"
    return chair, changed


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
    camera = revise_camera()
    chair, changed = revise_yoruko_chair()
    scene = bpy.context.scene
    scene["spatial_revision_source"] = SOURCE.name
    scene["spatial_revision_scope"] = "camera opening and Yoruko bedroom chair only"
    scene["spatial_revision_handoff"] = "frame 332 / 13.78 s"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT), check_existing=False)
    print("SPATIAL_REVISION_OK")
    print("OUTPUT", OUTPUT)
    print("CAMERA", camera.name, "CHAIR", chair.name, "CHAIR_MATERIAL_SLOTS_CHANGED", changed)
    print("HANDOFF", 332, "TIME", 332 / 24.0)


if __name__ == '__main__':
    main()

