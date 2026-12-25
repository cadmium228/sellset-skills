"""Export screen anchors from the evaluated camera and animated objects. Run inside Blender."""
from pathlib import Path
import json
import math
import bpy
from bpy_extras.object_utils import world_to_camera_view


def export_tracks(scene, objects, out):
    if scene.camera is None or scene.render.use_border:
        raise ValueError('Use an active camera and the full frame, without a render border')
    if scene.render.pixel_aspect_x != scene.render.pixel_aspect_y:
        raise ValueError('Use square pixels for this composition')
    previous = scene.frame_current
    frames = []
    try:
        for frame in range(scene.frame_start, scene.frame_end + 1):
            scene.frame_set(frame)
            deps = bpy.context.evaluated_depsgraph_get()
            cam = scene.camera.evaluated_get(deps)
            row = {}
            for key, obj in objects.items():
                xyz = obj.evaluated_get(deps).matrix_world.translation
                ndc = world_to_camera_view(scene, cam, xyz)
                x, y, z = ndc.x, 1 - ndc.y, ndc.z
                if not all(map(math.isfinite, (x, y, z))):
                    raise ValueError(f'Invalid point {key} at {frame}')
                row[key] = {'x': round(x, 7), 'y': round(y, 7), 'depth': round(z, 6),
                            'inFrame': 0 <= x <= 1 and 0 <= y <= 1 and cam.data.clip_start < z < cam.data.clip_end}
            frames.append(row)
    finally:
        scene.frame_set(previous)
    file = Path(out)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({'first': scene.frame_start, 'fps': scene.render.fps / scene.render.fps_base,
                                'width': scene.render.resolution_x, 'height': scene.render.resolution_y,
                                'frames': frames}, ensure_ascii=False, allow_nan=False), encoding='utf-8')


if __name__ == '__main__':
    import sys
    args = sys.argv[sys.argv.index('--') + 1:]
    if len(args) < 2:
        raise SystemExit('Pass -- OUTPUT.json EMPTY [EMPTY ...]')
    export_tracks(bpy.context.scene, {name: bpy.context.scene.objects[name] for name in args[1:]}, args[0])
