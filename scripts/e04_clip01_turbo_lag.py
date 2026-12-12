"""EP01 · Escena 04 · Clip 01 — Turbo lag (14 s, 336 frames). Cubre N16–N17.

Un pistón impaciente salta sobre el pedal del acelerador. El Turbo estaba dormido (gafas torcidas):
la rueda de compresor tarda en acelerar y el MANÓMETRO de sobrealimentación sube con retraso
respecto al pedal (eso es el turbo lag). El otro pistón golpea el aire con la mano, impaciente.
Cuando llega la presión, la aguja sube, el Turbo sonríe y los pistones dan un salto.
Exactitud: el pedal se pisa en f30 y la presión solo empieza a subir cuando la turbina gana
velocidad (f≈70) y llega a ~1,2 bar en f≈230.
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
sc = C.base_scene(W, H, N, center=(0, 0, 1.8))
M = hm.mats()
PRESS = 30

# ---------------------------------------------------------------- manómetro
G = hm.empty("MANOMETRO", (-2.7, 0, 2.5))
face_m = hm.principled("HM_esfera_manometro", "#111317", rough=0.4)
needle_m = hm.principled("HM_aguja", hm.PALETTE["naranja"], emission=hm.PALETTE["naranja"], estrength=3.0)
glass = hm.principled("HM_cristal", "#FFFFFF", rough=0.02, alpha=0.08, coat=1.0)
hm.cyl("esfera", 0.95, 0.12, face_m, G, rot=(math.radians(90), 0, 0), seg=64)
hm.torus("bisel", 0.97, 0.08, M["aluminio"], G, loc=(0, -0.06, 0), rot=(math.radians(90), 0, 0))
# (sin cristal: el vidrio con pocas muestras genera grano)
for k in range(13):
    b = 1.5 * k / 12
    beta = math.radians(-135 + 270 * b / 1.5)
    big = k % 4 == 0
    tick = hm.empty(f"marca{k}", (0, -0.07, 0), G)
    tick.rotation_euler.y = beta
    hm.box(f"marca{k}_m", (0.03, 0.01, 0.16 if big else 0.08), M["guante"] if b < 1.2 else needle_m, tick,
           loc=(0, 0, 0.78 if big else 0.82))
    if big:
        r = 0.55
        hm.text_label(f"num{k}", f"{b:.1f}".replace(".0", "") if b in (0, 1) else f"{b:.1f}",
                      (r * math.sin(beta), -0.08, r * math.cos(beta) - 0.06), size=0.16, parent=G)
hm.text_label("bar", "bar", (0, -0.08, -0.45), size=0.14, color=hm.PALETTE["ambar"], parent=G)
hm.text_label("titulo_man", "PRESIÓN DEL TURBO", (0, -0.08, -1.25), size=0.18, parent=G)
needle = hm.empty("aguja_piv", (0, -0.1, 0), G)
hm.box("aguja", (0.04, 0.015, 0.75), needle_m, needle, loc=(0, 0, 0.3))
hm.cyl("aguja_centro", 0.08, 0.04, M["grafito"], needle, rot=(math.radians(90), 0, 0), seg=24)

# ---------------------------------------------------------------- pedal
PED = hm.empty("PEDAL", (2.4, -0.3, 0.0))
hm.box("pedal_base", (0.8, 0.9, 0.08), M["grafito"], PED, loc=(0, 0, 0.04), bevel=0.02)
hinge = hm.empty("pedal_bisagra", (0, 0.4, 0.12), PED)
hm.box("pedal_brazo", (0.08, 0.08, 0.6), M["acero"], hinge, loc=(0, -0.05, 0.3), rot=(math.radians(-30), 0, 0))
pad = hm.box("pedal_pad", (0.6, 0.12, 0.9), M["negro"], hinge, loc=(0, -0.35, 0.52), rot=(math.radians(-60), 0, 0), bevel=0.03)
for f, a in ((1, 0), (PRESS - 2, 0), (PRESS + 3, -32), (N, -32)):
    hinge.rotation_euler.x = math.radians(a)
    hinge.keyframe_insert("rotation_euler", index=0, frame=f)

# ---------------------------------------------------------------- personajes
T = hm.build_turbo("TURBO", (0, 0, 0.35))
T["cuerpo"].rotation_euler.z = math.radians(-8)
PA = hm.build_piston("PISTON_A", (2.4, -0.4, 0), with_rod=False)
PB = hm.build_piston("PISTON_B", (3.7, -0.2, 0), with_rod=True, rod_len=1.1)
PB["cuerpo"].location.z = 1.32
PB["biela"].location.z = 1.32

# boost (0..1.5 bar) con retraso: empieza a subir cuando la turbina gana velocidad
def boost(f):
    return 1.22 * C.smooth(C.seg(f, 70, 232)) ** 1.6 + 0.03 * math.sin(f * 0.8) * C.smooth(C.seg(f, 232, 250))


def wheel_speed(f):
    return 3 + 52 * C.smooth(C.seg(f, PRESS + 6, 225)) ** 1.4


spin = 0.0
for f in range(1, N + 1):
    needle.rotation_euler.y = math.radians(-135 + 270 * boost(f) / 1.5)
    needle.keyframe_insert("rotation_euler", index=1, frame=f)
    spin += wheel_speed(f)
    T["rueda"].rotation_euler.z = math.radians(spin)
    T["rueda"].keyframe_insert("rotation_euler", index=2, frame=f)
    b = T["cuerpo"]
    b.location.z = 1.45 + 0.04 * math.sin(f * 0.08) + 0.25 * C.smooth(C.seg(f, 226, 240)) * (1 - C.smooth(C.seg(f, 250, 270)))
    b.keyframe_insert("location", index=2, frame=f)
    # pistón A: salta sobre el pedal y lo hunde; al final da un brinco
    if f < PRESS - 8:
        z = 1.75 + 0.05 * math.sin(f * 0.5)
    elif f < PRESS:
        t = C.seg(f, PRESS - 8, PRESS)
        z = 1.75 + 0.5 * math.sin(math.pi * t) - 0.38 * t
    else:
        z = 1.37
    z += 0.9 * math.sin(math.pi * C.seg(f, 236, 262))
    PA["cuerpo"].location.z = z
    PA["cuerpo"].keyframe_insert("location", index=2, frame=f)
    # pistón B: brinco al llegar la presión
    jb = 0.7 * math.sin(math.pi * C.seg(f, 240, 264))
    PB["cuerpo"].location.z = 1.32 + jb
    PB["biela"].location.z = 1.32 + jb
    PB["cuerpo"].keyframe_insert("location", index=2, frame=f)
    PB["biela"].keyframe_insert("location", index=2, frame=f)

# Turbo: dormido -> bostezo/desperezo -> se arregla las gafas -> sonríe
gog = T["gafas"]
for f, rx, ry in ((1, -25, 18), (110, -25, 18), (140, -25, 0), (N, -25, 0)):
    gog.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    gog.keyframe_insert("rotation_euler", frame=f)
for f in range(1, N + 1, 2):
    if f < 50:
        op = 0.0
    elif f < 90:
        op = C.lerp(0.0, 0.35, C.seg(f, 50, 90))
    elif f < 225:
        op = 0.45 + 0.1 * math.sin(f * 0.1)
    else:
        op = 1.0 if f < 260 else 0.78
    for s in ("L", "R"):
        hm.set_lid(T["ojos"][s]["lid"], op, frame=f)
        lx = -0.7 * C.smooth(C.seg(f, 150, 165)) * (1 - C.smooth(C.seg(f, 200, 215)))  # mira el manómetro
        hm.set_look(T["ojos"][s]["pupil"], lx, 0.3 * C.smooth(C.seg(f, 150, 165)), frame=f)
# boca: bostezo (labio se estira en vertical) y sonrisa al final
lip = bpy.data.objects["TURBO_boca_admision"]
for f, sx, sz in ((1, 1, 1), (50, 1, 1), (62, 0.9, 1.35), (88, 0.9, 1.35), (100, 1, 1), (N, 1, 1)):
    lip.scale = (sx, 1, sz)
    lip.keyframe_insert("scale", frame=f)
hm.show(T["boca_sonrisa"], True, 1)
hm.show(T["boca_risa"], False, 1)
hm.show(T["dientes"], False, 1)
hm.show(T["boca_sonrisa"], False, 238)
hm.show(T["boca_risa"], True, 238)
hm.show(T["dientes"], True, 238)
# desperezo: brazos arriba durante el bostezo
for s, sg in (("L", 1), ("R", -1)):
    arm = T["brazos"][s]
    r_sh, r_el = arm["hombro"].rotation_euler.copy(), arm["codo"].rotation_euler.copy()
    for f, sh, el in ((44, r_sh, r_el), (64, (0, math.radians(-150 * sg), 0), (0, math.radians(-20 * sg), 0)),
                      (90, (0, math.radians(-150 * sg), 0), (0, math.radians(-20 * sg), 0)), (108, r_sh, r_el)):
        arm["hombro"].rotation_euler = sh
        arm["codo"].rotation_euler = el
        arm["hombro"].keyframe_insert("rotation_euler", frame=f)
        arm["codo"].keyframe_insert("rotation_euler", frame=f)
# mano izquierda del Turbo arregla las gafas (110-140)
armL = T["brazos"]["L"]
r_sh, r_el = armL["hombro"].rotation_euler.copy(), armL["codo"].rotation_euler.copy()
for f, sh, el in ((108, r_sh, r_el), (120, (math.radians(-75), math.radians(-150), 0), (math.radians(-80), 0, 0)),
                  (140, (math.radians(-75), math.radians(-150), 0), (math.radians(-80), 0, 0)), (156, r_sh, r_el)):
    armL["hombro"].rotation_euler = sh
    armL["codo"].rotation_euler = el
    armL["hombro"].keyframe_insert("rotation_euler", frame=f)
    armL["codo"].keyframe_insert("rotation_euler", frame=f)

# pistones: impacientes (miran el manómetro, párpados a media asta), luego sorpresa
for p, base_look in ((PA, -0.9), (PB, -0.9)):
    for f in range(1, N + 1, 2):
        op = 0.45 if f < 238 else 1.0
        for s in ("L", "R"):
            hm.set_lid(p["ojos"][s]["lid"], op, frame=f)
            hm.set_look(p["ojos"][s]["pupil"], base_look if 40 < f < 238 else 0.0, 0.25, frame=f)
            p["cejas"][s].rotation_euler.y = math.radians((-14 if s == "L" else 14) if f < 238 else 0)
            p["cejas"][s].keyframe_insert("rotation_euler", index=1, frame=f)
    hm.piston_mouth(p, "tranquila", 1)
    hm.piston_mouth(p, "susto", 238)
# pistón B golpea el aire con la mano (impaciencia: "¿y?")
shB = PB["brazos"]["R"]["hombro"]
elB = PB["brazos"]["R"]["codo"]
for f in range(1, N + 1, 3):
    k = C.smooth(C.seg(f, 60, 70)) * (1 - C.smooth(C.seg(f, 228, 236)))
    shB.rotation_euler = (math.radians(-60 * k), math.radians(60 * k), 0)
    elB.rotation_euler = (math.radians(-60 * k - 25 * k * math.sin(f * 0.5)), 0, 0)
    shB.keyframe_insert("rotation_euler", frame=f)
    elB.keyframe_insert("rotation_euler", frame=f)

cam = hm.camera("CAM", (0.4, -9.6, 3.0), (0.4, 0, 2.0), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 8.0
C.camera_path(cam, [
    (1, (0.4, -9.8, 3.0), (0.5, 0, 2.0), 35, 9.8),
    (60, (0.6, -9.2, 2.9), (0.4, 0, 2.0), 35, 9.2),
    (170, (-1.6, -6.4, 2.8), (-1.5, 0, 2.2), 40, 6.4),     # se acerca al manómetro: la aguja tarda
    (232, (-0.6, -8.2, 2.9), (0.0, 0, 2.0), 35, 8.2),
    (336, (0.5, -9.4, 3.0), (0.5, 0, 2.0), 35, 9.4),
], N)

C.render(sc, OUT, F0, F1, STEP)
