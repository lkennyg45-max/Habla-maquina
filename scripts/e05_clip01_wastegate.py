"""EP01 · Escena 05 · Clip 01 — La wastegate (12 s, 288 frames). Cubre N18.

Corte técnico del LADO DE ESCAPE:
  f1–100   wastegate cerrada: todo el gas (naranja) pasa por la turbina; la turbina acelera y la
           barra de PRESIÓN de sobrealimentación sube hacia el LÍMITE.
  f100–130 al llegar al límite, el actuador empuja la varilla y abre la compuerta.
  f130–288 una parte del gas se DESVÍA por el bypass directamente al downpipe sin pasar por la
           turbina; la turbina deja de acelerar y la presión se estabiliza en el límite.
Exactitud: la wastegate trabaja SOLO con gases de escape. El aire (azul) del compresor sigue su
camino y nunca se descarga por la wastegate (eso sería la blow-off, escena 06).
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

N = 288
OUT, W, H, STEP, F0, F1 = C.args(N)
sc = C.base_scene(W, H, N, center=(-0.5, 0, 1.8))
Z0 = 1.8
TT = hm.build_turbo_tecnico("TT", (0, 0, Z0), with_wastegate=True)
M = hm.mats()
blue = hm.principled("HM_aire", hm.PALETTE["azul_frio"], emission=hm.PALETTE["azul_frio"], estrength=3.0)
orange = hm.principled("HM_gas", hm.PALETTE["naranja"], emission=hm.PALETTE["naranja"], estrength=4.0)
amber = hm.principled("HM_gas_bypass", hm.PALETTE["ambar"], emission=hm.PALETTE["ambar"], estrength=5.0)
OPEN0, OPEN1 = 100, 128


def opening(f):
    return C.smooth(C.seg(f, OPEN0, OPEN1))


# compuerta y varilla del actuador
flap = TT["wg_compuerta"]
rod = TT["wg_varilla"]
rod0 = rod.location.x
for f in range(1, N + 1):
    o = opening(f)
    flap.rotation_euler.y = math.radians(C.lerp(-35, 50, o))
    flap.keyframe_insert("rotation_euler", index=1, frame=f)
    rod.location.x = rod0 - 0.12 * o
    rod.keyframe_insert("location", index=0, frame=f)

# rotor: acelera mientras la wastegate está cerrada; luego se estabiliza
ang = 0.0
for f in range(1, N + 1):
    ang += 10 + 26 * C.smooth(C.seg(f, 1, OPEN1)) - 2 * opening(f)
    TT["rotor"].rotation_euler.x = math.radians(ang)
    TT["rotor"].keyframe_insert("rotation_euler", index=0, frame=f)

# barra de presión de sobrealimentación
BAR = hm.empty("BARRA", (-3.3, -1.0, Z0 - 1.6))
hm.box("barra_marco", (0.36, 0.1, 2.6), hm.ghost("HM_marco", hm.PALETTE["grafito"], alpha=0.45), BAR, loc=(0, 0.05, 1.3))
fill_piv = hm.empty("barra_piv", (0, 0, 0.02), BAR)
fill = hm.box("barra_relleno", (0.28, 0.08, 1.0), hm.principled("HM_relleno", hm.PALETTE["azul_frio"],
              emission=hm.PALETTE["azul_frio"], estrength=2.0), fill_piv, loc=(0, 0, 0.5))
lim_m = hm.principled("HM_limite", "#FF2E2E", emission="#FF2E2E", estrength=4.0)
hm.box("barra_limite", (0.5, 0.06, 0.04), lim_m, BAR, loc=(0, -0.02, 2.2))
hm.text_label("lbl_limite", "LÍMITE", (0.62, -0.05, 2.16), size=0.16, color="#FF6A6A", parent=BAR)
hm.text_label("lbl_presion", "PRESIÓN", (0, -0.05, -0.3), size=0.18, parent=BAR)
for f in range(1, N + 1):
    level = 2.18 * C.smooth(C.seg(f, 5, OPEN1 - 6)) ** 0.9
    level += 0.03 * math.sin(f * 0.5) * opening(f)
    fill_piv.scale = (1, 1, max(level, 0.001))
    fill_piv.keyframe_insert("scale", index=2, frame=f)

# partículas de gas: camino turbina y camino bypass
random.seed(5)


def turbine_path(u, r_off, ph):
    if u < 0.25:
        t = u / 0.25
        return Vector((hm.T_X, 0.05, Z0 - 2.4 + t * 1.45))
    if u < 0.7:
        t = (u - 0.25) / 0.45
        phi = -math.pi / 2 + t * 1.6 * math.pi
        r = 0.72 - 0.45 * t + r_off
        return Vector((hm.T_X + 0.05 * math.sin(ph + t * 6), r * math.cos(phi), Z0 + r * math.sin(phi)))
    t = (u - 0.7) / 0.3
    return Vector((hm.T_X - t * 1.6, 0.18 * math.cos(ph + t * 4), Z0 + 0.18 * math.sin(ph + t * 4)))


BYP = [Vector((hm.T_X, 0, Z0 - 2.4)), Vector((hm.T_X, 0, Z0 - 1.5)), Vector((hm.T_X - 0.3, 0, Z0 - 1.0)),
       Vector((hm.T_X - 0.45, 0, Z0 - 0.55)), Vector((hm.T_X - 0.9, 0, Z0 - 0.3)), Vector((hm.T_X - 1.2, 0, Z0 - 0.05)),
       Vector((hm.T_X - 2.6, 0, Z0 - 0.05))]


def bypass_path(u, r_off, ph):
    t = C.clamp(u) * (len(BYP) - 1)
    i = min(int(t), len(BYP) - 2)
    return BYP[i].lerp(BYP[i + 1], t - i) + Vector((0, 0.04 * math.sin(ph), 0.04 * math.cos(ph)))


NP = 40
gas = []
for i in range(NP):
    ob = hm.sphere(f"gas{i}", 0.042, orange, seg=10)
    gas.append((ob, i / NP, random.uniform(-0.05, 0.05), random.uniform(0, 6.28), i % 5 in (0, 2)))
for f in range(1, N + 1):
    for ob, off, r_off, ph, can_bypass in gas:
        u_raw = (f / 100.0 - off)
        u = u_raw % 1.0
        cycle = math.floor(u_raw)
        # se decide el camino al entrar en cada ciclo: tras abrir la wastegate, ~40 % va por el bypass
        f_cycle_start = (cycle + off) * 100
        use_bypass = can_bypass and opening(f_cycle_start + 20) > 0.6
        pos = bypass_path(u, r_off, ph) if use_bypass else turbine_path(u, r_off, ph)
        ob.location = pos
        ob.keyframe_insert("location", frame=f)
        if use_bypass:
            ob.data.materials.clear() if False else None
        C.key_scale(ob, f, 0.0 if f_cycle_start < 0 and u_raw < 0 else 1.0)

# aire del compresor (contexto): sigue igual, nunca toca la wastegate
for i in range(18):
    ob = hm.sphere(f"aire{i}", 0.035, blue, seg=10)
    off, ph = i / 18, random.uniform(0, 6.28)
    for f in range(1, N + 1):
        u = (f / 120.0 - off) % 1.0
        if u < 0.4:
            t = u / 0.4
            pos = Vector((hm.C_X + 1.9 - t * 1.75, 0.15 * math.cos(ph), Z0 + 0.15 * math.sin(ph)))
        elif u < 0.8:
            t = (u - 0.4) / 0.4
            phi = ph + t * 1.7 * math.pi
            r = 0.3 + 0.5 * t
            pos = Vector((hm.C_X, r * math.cos(phi), Z0 + r * math.sin(phi)))
        else:
            t = (u - 0.8) / 0.2
            pos = Vector((hm.C_X + t * 0.4, 0.0, Z0 + 0.95 + t * 1.2))
        ob.location = pos
        ob.keyframe_insert("location", frame=f)

labels = [
    ("WASTEGATE", (hm.T_X - 1.15, -0.6, Z0 - 0.75), hm.PALETTE["naranja"], OPEN0 - 10),
    ("BYPASS", (hm.T_X - 1.55, -0.6, Z0 - 1.35), hm.PALETTE["ambar"], OPEN1 + 10),
    ("ACTUADOR", (hm.T_X + 0.7, -0.6, Z0 - 0.95), "#FFFFFF", 70),
    ("TURBINA", (hm.T_X, -0.6, Z0 + 0.95), "#FFFFFF", 20),
    ("GASES DE ESCAPE", (hm.T_X + 0.9, -0.6, Z0 - 2.05), hm.PALETTE["naranja"], 10),
]
for text, loc, col, fa in labels:
    lb = hm.text_label(f"lbl_{text}", text, loc, size=0.17, color=col)
    C.key_scale(lb, 1, 0.0)
    C.key_scale(lb, fa, 0.0)
    C.key_scale(lb, fa + 8, 1.0)

cam = hm.camera("CAM", (-0.6, -6.8, Z0 + 0.4), (-0.4, 0, Z0 - 0.4), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 9.0
C.camera_path(cam, [
    (1, (0.4, -7.6, Z0 + 0.5), (0.0, 0, Z0 - 0.3), 35, 7.6),
    (90, (-0.8, -5.6, Z0 + 0.2), (-1.0, 0, Z0 - 0.6), 35, 5.6),     # acercamiento a la wastegate
    (200, (-1.4, -5.0, Z0 + 0.1), (-1.3, 0, Z0 - 0.7), 38, 5.0),
    (288, (0.4, -7.8, Z0 + 0.5), (0.1, 0, Z0 - 0.3), 35, 7.8),
], N)

C.render(sc, OUT, F0, F1, STEP)
