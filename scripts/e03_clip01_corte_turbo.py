"""EP01 · Escena 03 · Clip 01 — Turbo técnico en corte (14 s, 336 frames). Cubre N11–N13.

Vista "rayos X" del turbocompresor real:
  - Gases de escape (NARANJA) suben del colector, recorren el caracol de la turbina y empujan la
    rueda de turbina; salen axialmente por el downpipe.
  - La rueda de turbina y la de compresor giran JUNTAS (mismo eje, mismo ángulo en cada frame).
  - Aire (AZUL) entra axialmente al compresor, sale por el caracol y por la salida hacia el motor
    con partículas más juntas (comprimido).
  - Escape y admisión no se tocan nunca: los separa la carcasa central.
Cámara: empieza en la turbina, recorre el eje y termina en plano general con etiquetas.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import hm_lib as hm  # noqa: E402
import hm_clip as C  # noqa: E402

N = 336
OUT, W, H, STEP, F0, F1 = C.args(N)
sc = C.base_scene(W, H, N, center=(0, 0, 1.8))
TT = hm.build_turbo_tecnico("TT", (0, 0, 1.8))
Z0 = 1.8
blue = hm.principled("HM_aire", hm.PALETTE["azul_frio"], emission=hm.PALETTE["azul_frio"], estrength=3.0)
orange = hm.principled("HM_gas", hm.PALETTE["naranja"], emission=hm.PALETTE["naranja"], estrength=4.0)

# rotor: gira siempre, acelera un poco al llegar más gas
ang = 0.0
for f in range(1, N + 1):
    ang += 14 + 10 * C.smooth(C.seg(f, 40, 160))
    TT["rotor"].rotation_euler.x = math.radians(ang)
    TT["rotor"].keyframe_insert("rotation_euler", index=0, frame=f)

random.seed(11)


def exhaust_path(u, r_off, ph):
    """Colector -> caracol de turbina (espiral hacia dentro) -> salida axial por el downpipe."""
    if u < 0.25:
        t = u / 0.25
        return Vector((hm.T_X, 0.05, Z0 - 2.4 + t * 1.6))
    if u < 0.7:
        t = (u - 0.25) / 0.45
        phi = -math.pi / 2 + t * 1.6 * math.pi
        r = 0.72 - 0.45 * t + r_off
        return Vector((hm.T_X + 0.05 * math.sin(ph + t * 6), r * math.cos(phi), Z0 + r * math.sin(phi)))
    t = (u - 0.7) / 0.3
    phi = ph
    return Vector((hm.T_X - t * 1.6, 0.18 * math.cos(phi + t * 4), Z0 + 0.18 * math.sin(phi + t * 4)))


def air_path(u, r_off, ph):
    """Admisión axial -> rueda de compresor -> caracol (espiral hacia fuera) -> salida hacia el motor."""
    if u < 0.3:
        t = u / 0.3
        r = 0.12 + r_off
        return Vector((hm.C_X + 1.9 - t * 1.75, r * math.cos(ph), Z0 + r * math.sin(ph)))
    if u < 0.75:
        t = (u - 0.3) / 0.45
        phi = ph + t * 1.7 * math.pi
        r = 0.3 + 0.5 * t
        return Vector((hm.C_X + 0.02 * math.sin(ph), r * math.cos(phi), Z0 + r * math.sin(phi)))
    t = (u - 0.75) / 0.25
    return Vector((hm.C_X + t * 0.4, 0.0, Z0 + 0.95 + t * 1.2))


NP = 34
streams = []
for kind, mat, path in (("gas", orange, exhaust_path), ("aire", blue, air_path)):
    for i in range(NP):
        ob = hm.sphere(f"{kind}{i}", 0.04, mat, seg=10)
        streams.append((ob, path, i / NP, random.uniform(-0.06, 0.06), random.uniform(0, 6.28), kind))

for f in range(1, N + 1):
    for ob, path, off, r_off, ph, kind in streams:
        start = 10 if kind == "gas" else 60     # primero llega el gas, luego gira y aspira aire
        speed = 1 / 110.0
        if f < start + off * 110:
            s = 0.0
            pos = path(0.0, r_off, ph)
        else:
            u = ((f - start) * speed - off) % 1.0
            pos = path(u, r_off, ph)
            s = 1.0
            if kind == "aire" and u > 0.75:
                s = 0.8  # comprimido: partículas más pequeñas y juntas
        ob.location = pos
        ob.keyframe_insert("location", frame=f)
        C.key_scale(ob, f, s)

# etiquetas (aparecen cuando la cámara pasa por cada pieza)
labels = [
    ("GASES DE ESCAPE", (hm.T_X - 0.9, -0.6, Z0 - 1.4), hm.PALETTE["naranja"], 30, 300),
    ("TURBINA", (hm.T_X, -0.6, Z0 + 0.95), "#FFFFFF", 70, 300),
    ("EJE COMÚN", (0, -0.6, Z0 + 0.5), "#FFFFFF", 140, 300),
    ("COMPRESOR", (hm.C_X, -0.6, Z0 - 1.05), "#FFFFFF", 190, 300),
    ("AIRE", (hm.C_X + 1.5, -0.6, Z0 + 0.55), hm.PALETTE["azul_frio"], 215, 300),
    ("AL MOTOR", (hm.C_X + 0.9, -0.6, Z0 + 2.0), hm.PALETTE["azul_frio"], 245, 300),
]
for text, loc, col, fa, fb in labels:
    lb = hm.text_label(f"lbl_{text}", text, loc, size=0.2, color=col)
    C.key_scale(lb, 1, 0.0)
    C.key_scale(lb, fa, 0.0)
    C.key_scale(lb, fa + 8, 1.0)
    C.key_scale(lb, N, 1.0)

cam = hm.camera("CAM", (hm.T_X - 1.6, -3.0, Z0 + 0.6), (hm.T_X, 0, Z0), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 9.0
C.camera_path(cam, [
    (1, (hm.T_X - 2.4, -3.9, Z0 + 0.8), (hm.T_X, 0, Z0 - 0.4), 35, 4.5),
    (100, (hm.T_X - 0.6, -3.7, Z0 + 0.5), (hm.T_X + 0.2, 0, Z0 - 0.1), 35, 3.8),
    (170, (0.2, -3.5, Z0 + 0.4), (0.2, 0, Z0), 35, 3.5),
    (240, (hm.C_X + 1.6, -3.8, Z0 + 0.6), (hm.C_X + 0.3, 0, Z0 + 0.2), 35, 4.0),
    (336, (0.3, -8.0, Z0 + 0.9), (0.2, 0, Z0 - 0.1), 35, 8.0),
], N)

C.render(sc, OUT, F0, F1, STEP)
