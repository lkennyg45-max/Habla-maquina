"""Utilidades comunes para los scripts de clips: argumentos, escena base, easing, cámara y render."""
import math
import os
import sys

import bpy
from mathutils import Vector

import hm_lib as hm


def args(default_n):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = a[0]
    w = int(a[1]) if len(a) > 1 else 1920
    h = int(a[2]) if len(a) > 2 else 1080
    step = int(a[3]) if len(a) > 3 else 1
    f0 = int(a[4]) if len(a) > 4 else 1
    f1 = int(a[5]) if len(a) > 5 else default_n
    os.makedirs(out, exist_ok=True)
    return out, w, h, step, f0, f1


def base_scene(w, h, n, center=(0, 0, 2.0), set_=True):
    sc = hm.reset_scene()
    hm._MATS.clear()
    hm.setup_render(sc, w, h, fps=24, samples=16)
    if os.environ.get("HM_CYCLES"):
        hm.setup_render(sc, w, h, fps=24, samples=int(os.environ["HM_CYCLES"]), engine="CYCLES")
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.max_bounces = 4
        sc.cycles.transparent_max_bounces = 12
        sc.render.use_persistent_data = True
    hm.setup_world(sc)
    if set_:
        hm.build_set()
    hm.setup_lighting(center)
    sc.frame_start, sc.frame_end = 1, n
    return sc


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def seg(f, a, b):
    return clamp((f - a) / (b - a))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def ease_out_back(t, s=1.4):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def camera_path(cam, keys, n):
    """keys: [(frame, loc, target, lens, focus)] con interpolación suave entre claves."""
    for f in range(1, n + 1):
        for (fa, la, ta, lna, da), (fb, lb, tb, lnb, db) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                t = smooth(seg(f, fa, fb))
                cam.location = lerp3(la, lb, t)
                hm.look_at(cam, lerp3(ta, tb, t))
                cam.data.lens = lerp(lna, lnb, t)
                cam.data.dof.focus_distance = lerp(da, db, t)
                break
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)


def key_scale(ob, f, s):
    ob.scale = (s, s, s)
    ob.keyframe_insert("scale", frame=f)


def render(sc, out, f0, f1, step):
    for f in range(f0, f1 + 1, step):
        path = os.path.join(out, f"f{f:04d}.png")
        if os.path.exists(path):
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print("RENDER_DONE")
