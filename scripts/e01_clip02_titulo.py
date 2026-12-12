"""EP01 · Escena 01 · Clip 02 — Cartela de título (5 s, 120 frames). Cubre N05.

El título cae y rebota con peso metálico sobre el suelo del taller; detrás gira una rueda de
compresor gigante (silueta del Turbo) y se enciende el logo del canal.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import hm_lib as hm  # noqa: E402
import hm_clip as C  # noqa: E402

N = 120
OUT, W, H, STEP, F0, F1 = C.args(N)
sc = C.base_scene(W, H, N, center=(0, 0, 2.2))
M = hm.mats()
alu = M["aluminio"]
ora = hm.principled("HM_titulo_naranja", hm.PALETTE["naranja"], metallic=0.7, rough=0.25, coat=0.6,
                    emission=hm.PALETTE["naranja"], estrength=0.6)


def title(name, body, z, size, mat):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.extrude = 0.12
    cu.bevel_depth = 0.02
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = (0, -0.5, z)
    return hm.link(ob)


l1 = title("titulo1", "¿QUIÉN LE DIO ESTEROIDES", 3.15, 0.46, alu)
l2 = title("titulo2", "A ESTE MOTOR?", 2.3, 0.78, ora)
logo = title("logo", "¡HABLA, MÁQUINA!  ·  EPISODIO 01", 1.45, 0.24, M["guante"])
# caída con rebote
for ob, z1, d in ((l1, 3.15, 0), (l2, 2.3, 8)):
    for f in range(1, N + 1):
        t = C.seg(f, 4 + d, 22 + d)
        bounce = abs(math.sin(math.pi * 2.2 * t)) * (1 - t) ** 2 * 0.6
        ob.location.z = C.lerp(z1 + 6, z1, C.smooth(t) if t < 1 else 1) + (bounce if t > 0.45 else 0)
        ob.keyframe_insert("location", index=2, frame=f)
for f, s in ((1, 0), (34, 0), (42, 1.1), (48, 1.0)):
    C.key_scale(logo, f, s)
# rueda de compresor gigante detrás
wheel = hm.empty("rueda_fondo", (0, 2.5, 2.4))
wheel.rotation_euler = (math.radians(90), 0, 0)
spinner = hm.empty("rueda_giro", (0, 0, 0), wheel)
hm.cone("buje", 0.6, 0.15, 0.8, M["acero"], spinner, loc=(0, 0, 0.3), seg=48)
for i in range(12):
    a = 2 * math.pi * i / 12
    hm.box(f"alabe{i}", (1.6, 0.06, 0.9 if i % 2 == 0 else 0.55), M["acero"], spinner,
           loc=(math.cos(a) * 1.0, math.sin(a) * 1.0, 0.4), rot=(math.radians(50), 0, a))
for f in range(1, N + 1):
    spinner.rotation_euler.z = math.radians(f * (6 + 10 * C.smooth(C.seg(f, 20, 60))))
    spinner.keyframe_insert("rotation_euler", index=2, frame=f)
cam = hm.camera("CAM", (0, -9.5, 2.6), (0, 0, 2.4), lens=35)
C.camera_path(cam, [(1, (0, -10.2, 2.5), (0, 0, 2.4), 35, 10.0), (120, (0, -9.4, 2.6), (0, 0, 2.4), 35, 9.4)], N)
C.render(sc, OUT, F0, F1, STEP)
