"""EP01 · Escena 07 · Clip 01 — Cierre (14 s, 336 frames). Cubre N21–N22.

  f1–40    plano general: motor y Turbo; pistones con HOLLÍN y despeinados (cejas torcidas).
  f40–200  el Turbo gira sobre sí mismo presumiendo; aparecen las etiquetas de sus piezas a
           medida que quedan de cara: COMPRESOR, WASTEGATE (actuador), TURBINA, EJE, VÁLVULA DE
           DESCARGA (en el conducto de salida).
  f200–262 el pistón 1 levanta la mano para quejarse; los demás asienten.
  f262–300 el Turbo se baja y sube las gafas y guiña.
  f300–336 logo ¡HABLA, MÁQUINA!
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import hm_lib as hm  # noqa: E402
import hm_clip as C  # noqa: E402

N = 336
OUT, W, H, STEP, F0, F1 = C.args(N)
sc = C.base_scene(W, H, N, center=(0.8, 0, 2.0))
M = hm.mats()
ENG_X = -1.4
eng = hm.build_engine("MOTOR", (ENG_X, 0, 0))
T = hm.build_turbo("TURBO", (3.4, -0.6, 0.55))
soot = hm.principled("HM_piston_hollin", "#4A4642", metallic=0.6, rough=0.75)

# hollín: pistones 2 y 3 ennegrecidos, manchas en todos
for idx, p in enumerate(eng["pistones"]):
    if idx in (1, 2):
        ob = bpy.data.objects[f"MOTOR_PISTON{idx + 1}_cuerpo_metal"]
        ob.data.materials[0] = soot
    for k, (dx, dz, r) in enumerate(((0.22, 0.32, 0.07), (-0.25, -0.12, 0.06), (0.05, 0.4, 0.05))):
        hm.sphere(f"mancha{idx}_{k}", r, M["hollin"], p["cara"], loc=(dx, -0.02, dz), scale=(1.4, 0.25, 0.8))
    for s, tilt in (("L", 18 if idx % 2 else -10), ("R", -20 if idx % 2 else 12)):
        p["cejas"][s].rotation_euler.y = math.radians(tilt)
    for s in ("L", "R"):
        p["brazos"][s]["hombro"].rotation_euler = (0, 0, 0)
        p["brazos"][s]["codo"].rotation_euler = (0, 0, 0)

# válvula de descarga en un tramo de conducto que sale del Turbo
bpy.context.view_layer.update()
body = T["cuerpo"]
stub = hm.empty("tramo_admision", (0, 0, 0), body)
outlet_local = bpy.data.objects["TURBO_brida_salida"].location.copy()
pipe_m = hm.principled("HM_tubo_admision", "#2A5A85", metallic=0.2, rough=0.2, alpha=0.35)
hm.tube_curve("tramo", [tuple(outlet_local), tuple(outlet_local + Vector((0, 0, 0.5))),
                        tuple(outlet_local + Vector((-0.6, 0, 0.8)))], 0.2, pipe_m, stub)
bov = hm.empty("bov", outlet_local + Vector((-0.25, 0, 0.85)), stub)
hm.cyl("bov_cuerpo", 0.16, 0.28, M["laton"], bov, loc=(0, 0, 0.14), seg=32, bevel=0.03)
hm.cyl("bov_tapa", 0.19, 0.06, M["naranja"], bov, loc=(0, 0, 0.3), seg=32, bevel=0.02)

# motor al ralentí
angles, a = {}, 0.0
for f in range(1, N + 1):
    angles[f] = a
    a += 6.0
hm.animate_engine(eng, 1, N, lambda f: angles[f])

# Turbo: giro de exhibición (0→360°) y vuelta a su pose
SPIN0, SPIN1 = 40, 200
spin = 0.0
for f in range(1, N + 1):
    th = 360 * C.smooth(C.seg(f, SPIN0, SPIN1))
    body.rotation_euler.z = math.radians(-22 + th)
    body.location.z = 1.45 + 0.05 * math.sin(f * 0.12)
    body.keyframe_insert("rotation_euler", index=2, frame=f)
    body.keyframe_insert("location", index=2, frame=f)
    spin += 30
    T["rueda"].rotation_euler.z = math.radians(spin)
    T["rueda"].keyframe_insert("rotation_euler", index=2, frame=f)

# etiquetas (fijas en el mundo, aparecen cuando la pieza mira a cámara)
TX, TZ = 3.4, 2.0
labels = [
    ("COMPRESOR", (TX - 0.2, -2.0, TZ - 1.15), "#FFFFFF", 36, 72),
    ("WASTEGATE", (TX - 1.0, -2.0, TZ - 1.15), hm.PALETTE["naranja"], 78, 112),
    ("TURBINA", (TX, -2.0, TZ - 1.15), hm.PALETTE["naranja"], 114, 146),
    ("EJE", (TX, -2.0, TZ - 1.15), "#FFFFFF", 148, 176),
    ("VÁLVULA DE DESCARGA", (TX - 0.4, -2.0, TZ + 1.75), hm.PALETTE["ambar"], 176, 206),
]
for text, loc, col, fa, fb in labels:
    lb = hm.text_label(f"lbl_{text}", text, loc, size=0.24, color=col)
    C.key_scale(lb, 1, 0.0)
    C.key_scale(lb, fa, 0.0)
    C.key_scale(lb, fa + 5, 1.0)
    C.key_scale(lb, fb - 5, 1.0)
    C.key_scale(lb, fb, 0.0)

# pistones: miran al Turbo; el 1 levanta la mano para quejarse
P = eng["pistones"]
for idx, p in enumerate(P):
    for f in range(1, N + 1, 2):
        op = 0.55 if f < 200 else 0.85
        for s in ("L", "R"):
            hm.set_lid(p["ojos"][s]["lid"], op, frame=f)
            hm.set_look(p["ojos"][s]["pupil"], -0.9 if f > 20 else 0.0, 0.2, frame=f)
    hm.piston_mouth(p, "tranquila", 1)
    if idx == 0:
        hm.piston_mouth(p, "susto", 214)       # "¡Oiga!"
        hm.piston_mouth(p, "tranquila", 250)
p1 = P[0]
sh, el = p1["brazos"]["L"]["hombro"], p1["brazos"]["L"]["codo"]
for f, rs, re in ((200, (0, 0, 0), (0, 0, 0)), (212, (0, math.radians(-170), 0), (0, 0, 0)),
                  (218, (0, math.radians(-165), 0), (math.radians(-20), 0, 0)),
                  (224, (0, math.radians(-172), 0), (math.radians(10), 0, 0)),
                  (230, (0, math.radians(-165), 0), (math.radians(-20), 0, 0)),
                  (256, (0, math.radians(-170), 0), (0, 0, 0)), (270, (0, 0, 0), (0, 0, 0))):
    sh.rotation_euler, el.rotation_euler = rs, re
    sh.keyframe_insert("rotation_euler", frame=f)
    el.keyframe_insert("rotation_euler", frame=f)
# los demás asienten (cara arriba/abajo)
for idx in (1, 2, 3):
    face = P[idx]["cara"]
    for f in range(214, 262, 2):
        face.rotation_euler.x = math.radians(8 * math.sin((f - 214) * 0.5))
        face.keyframe_insert("rotation_euler", index=0, frame=f)

# Turbo: se acomoda las gafas (abajo -> arriba) y guiña
hm.set_goggles(T["gafas"], up=False, frame=1)
hm.set_goggles(T["gafas"], up=False, frame=262)
hm.set_goggles(T["gafas"], up=True, frame=276)
armL = T["brazos"]["L"]
r_sh, r_el = armL["hombro"].rotation_euler.copy(), armL["codo"].rotation_euler.copy()
for f, s_, e_ in ((256, r_sh, r_el), (266, (math.radians(-75), math.radians(-150), 0), (math.radians(-80), 0, 0)),
                  (276, (math.radians(-60), math.radians(-120), 0), (math.radians(-95), 0, 0)), (292, r_sh, r_el)):
    armL["hombro"].rotation_euler, armL["codo"].rotation_euler = s_, e_
    armL["hombro"].keyframe_insert("rotation_euler", frame=f)
    armL["codo"].keyframe_insert("rotation_euler", frame=f)
for f in range(1, N + 1, 2):
    for s in ("L", "R"):
        op = 0.0 if (s == "L" and 284 <= f <= 296) else 0.78
        hm.set_lid(T["ojos"][s]["lid"], op, frame=f)
hm.show(T["boca_sonrisa"], True, 1)
hm.show(T["boca_risa"], False, 1)
hm.show(T["dientes"], False, 1)
hm.show(T["boca_sonrisa"], False, 280)
hm.show(T["boca_risa"], True, 280)
hm.show(T["dientes"], True, 280)

# logo final
logo = hm.empty("LOGO", (0.9, -2.5, 4.3))
t1 = hm.text_label("logo_txt", "¡HABLA, MÁQUINA!", (0, 0, 0), size=0.62, color=hm.PALETTE["naranja"], parent=logo)
t1.data.extrude = 0.06
t1.data.bevel_depth = 0.01
for f, s in ((1, 0.0), (300, 0.0), (308, 1.15), (314, 0.95), (320, 1.0), (N, 1.0)):
    C.key_scale(logo, f, s)

cam = hm.camera("CAM", (0.8, -10.5, 3.1), (0.8, 0, 2.3), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 8.0
C.camera_path(cam, [
    (1, (0.6, -10.6, 3.1), (0.6, 0, 2.3), 35, 10.6),
    (40, (2.2, -7.4, 2.6), (2.8, -0.6, 2.0), 38, 6.9),      # se acerca al Turbo para la exhibición
    (200, (2.4, -7.2, 2.6), (2.9, -0.6, 2.0), 38, 6.7),
    (230, (0.2, -8.6, 2.8), (-0.2, 0, 2.3), 35, 8.6),       # los pistones se quejan
    (262, (1.6, -8.0, 2.7), (2.0, -0.4, 2.1), 38, 7.6),
    (300, (1.8, -7.6, 2.7), (2.4, -0.5, 2.1), 40, 7.2),     # guiño
    (336, (0.8, -11.0, 3.3), (0.8, 0, 2.9), 35, 11.0),      # logo
], N)

C.render(sc, OUT, F0, F1, STEP)
