"""EP01 · Escena 03 · Clip 02 — "Más aire": el gag del pistón (12 s, 288 frames). Cubre N14–N15.

El Turbo sopla aire comprimido (AZUL) por un conducto hasta la culata. Los pistones reciben el
chorro, se asustan; el pistón 2 sale despedido en una explosión CÓMICA (nube cartoon, no es una
combustión real), da vueltas en el aire y vuelve a caer en su cilindro mareado. Los demás se
agachan. El Turbo termina haciendo pose de culturista.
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
sc = C.base_scene(W, H, N, center=(0.8, 0, 2.0))
ENG_X = -1.4
eng = hm.build_engine("MOTOR", (ENG_X, 0, 0))
T = hm.build_turbo("TURBO", (3.4, -0.6, 0.55))
T["cuerpo"].rotation_euler.z = math.radians(-22)
hm.set_goggles(T["gafas"], up=False)
hm.show(T["boca_sonrisa"], False)
hm.show(T["boca_risa"], True)
hm.show(T["dientes"], True)
blue = hm.principled("HM_aire", hm.PALETTE["azul_frio"], emission=hm.PALETTE["azul_frio"], estrength=3.0)
pipe_m = hm.principled("HM_tubo_admision", "#2A5A85", metallic=0.2, rough=0.2, alpha=0.3)
smoke_m = hm.principled("HM_nube_cartoon", "#D9D4CC", rough=0.9, emission="#FF9A40", estrength=0.4)
star_m = hm.principled("HM_estrella", hm.PALETTE["ambar"], emission=hm.PALETTE["ambar"], estrength=6.0)
for p in eng["pistones"]:
    for s in ("L", "R"):
        p["brazos"][s]["hombro"].rotation_euler = (0, 0, 0)
        p["brazos"][s]["codo"].rotation_euler = (0, 0, 0)

# conducto de admisión: salida del Turbo -> colector sobre la culata
deck = eng["deck"]
PIPE = [(2.6, -0.4, 3.0), (1.8, -0.2, 3.9), (0.6, 0.0, 4.2), (-0.4, 0.1, deck + 0.75), (-1.4, 0.15, deck + 0.6)]
hm.tube_curve("conducto", PIPE, 0.16, pipe_m)
PV = [Vector(p) for p in PIPE]


def along(t):
    t = C.clamp(t) * (len(PV) - 1)
    i = min(int(t), len(PV) - 2)
    return PV[i].lerp(PV[i + 1], t - i)


# cigüeñal: velocidad media; se acelera con el aire extra
angles, a = {}, 0.0
for f in range(1, N + 1):
    angles[f] = a
    a += 8 + 6 * C.smooth(C.seg(f, 30, 90))
hm.animate_engine(eng, 1, N, lambda f: angles[f])

# chorro de aire
random.seed(3)
for i in range(40):
    ob = hm.sphere(f"aire{i}", 0.05, blue, seg=10)
    off = i / 40
    for f in range(1, N + 1):
        if f < 12 + off * 50:
            C.key_scale(ob, f, 0.0)
            ob.location = PV[0]
        else:
            u = ((f - 12) / 50.0 - off) % 1.0
            ob.location = along(u) + Vector((0, random.uniform(-0.05, 0.05), 0))
            # al llegar a la culata se "reparte" a los cilindros
            if u > 0.92:
                k = (i % 4)
                ob.location = Vector((ENG_X - 1.95 + k * 1.3, 0.1, deck + 0.4 - (u - 0.92) * 3))
            C.key_scale(ob, f, 1.0)
        ob.keyframe_insert("location", frame=f)

# expresiones de pistones: sorpresa -> susto; agacharse (squash) al explotar el 2
LAUNCH, LAND = 110, 236
P = eng["pistones"]
for idx, p in enumerate(P):
    for f in range(1, N + 1, 2):
        op = C.lerp(0.6, 1.0, C.smooth(C.seg(f, 40 + idx * 4, 52 + idx * 4)))
        if idx != 1 and LAUNCH <= f <= LAUNCH + 60:
            op = 0.0  # se tapan / cierran los ojos al agacharse
        for s in ("L", "R"):
            hm.set_lid(p["ojos"][s]["lid"], op, frame=f)
            look_up = C.smooth(C.seg(f, 60, 80)) * (1 - C.smooth(C.seg(f, 100, 108)))
            follow = C.smooth(C.seg(f, LAUNCH + 50, LAUNCH + 70)) * (idx != 1)
            hm.set_look(p["ojos"][s]["pupil"], 0.0 + (0.4 if idx < 1 else -0.4) * follow, look_up + follow, frame=f)
    hm.piston_mouth(p, "tranquila", 1)
    hm.piston_mouth(p, "susto", 56 + idx * 4)
    # agacharse: la cara baja y la escala se aplasta un poco (cartoon)
    if idx != 1:
        for f, sq in ((LAUNCH - 4, 1.0), (LAUNCH + 4, 0.82), (LAUNCH + 70, 0.82), (LAUNCH + 86, 1.0)):
            p["cara"].scale = (1.0 / math.sqrt(sq), 1.0, sq)
            p["cara"].keyframe_insert("scale", frame=f)
        # brazos sobre la cabeza
        for s, sg in (("L", 1), ("R", -1)):
            sh = p["brazos"][s]["hombro"]
            for f, rot in ((LAUNCH - 6, (0, 0, 0)), (LAUNCH + 4, (0, math.radians(-160 * sg), 0)),
                           (LAUNCH + 70, (0, math.radians(-160 * sg), 0)), (LAUNCH + 86, (0, 0, 0))):
                sh.rotation_euler = rot
                sh.keyframe_insert("rotation_euler", frame=f)

# vuelo del pistón 2: sobreescribe la cinemática entre LAUNCH y LAND
p2 = P[1]
body = p2["cuerpo"]
z_start = body.matrix_world.translation.z
fc_z = None
start_z = hm.CRANK_Z + hm.piston_kinematics(angles[LAUNCH] + hm.FIRING_PHASE[1])[0]
land_z = hm.CRANK_Z + hm.piston_kinematics(angles[LAND] + hm.FIRING_PHASE[1])[0]
for f in range(LAUNCH, LAND + 1):
    t = (f - LAUNCH) / (LAND - LAUNCH)
    # parábola hacia cámara (-Y) y arriba, y vuelta al cilindro
    y = -2.2 * math.sin(math.pi * t)
    z = C.lerp(start_z, land_z, t) + 3.2 * math.sin(math.pi * t)
    body.location = (0.25 * math.sin(math.pi * 2 * t), y, z)
    body.rotation_euler = (math.radians(720 * C.smooth(t)), 0, math.radians(40 * math.sin(math.pi * t)))
    body.keyframe_insert("location", frame=f)
    body.keyframe_insert("rotation_euler", frame=f)
for f in (1, LAUNCH - 1, LAND + 1, N):
    if f in (1, LAUNCH - 1):
        body.location.x = 0
        body.location.y = 0
    else:
        body.location.x = 0
        body.location.y = 0
    body.rotation_euler = (0, 0, 0)
    body.keyframe_insert("location", index=0, frame=f)
    body.keyframe_insert("location", index=1, frame=f)
    body.keyframe_insert("rotation_euler", frame=f)
for f in range(LAUNCH - 1, LAND + 2):
    pass
# ojos del pistón 2: espirales de mareo = pupilas girando tras aterrizar
for f in range(LAND, N + 1, 2):
    for s in ("L", "R"):
        a2 = (f - LAND) * 0.5 * (1 if s == "L" else -1)
        hm.set_look(p2["ojos"][s]["pupil"], 0.6 * math.cos(a2), 0.6 * math.sin(a2), frame=f)

# explosión cómica en la boca del cilindro 2
cx = ENG_X + p2["x"]
random.seed(9)
for i in range(18):
    pos = Vector((cx + random.uniform(-0.7, 0.7), -0.6 + random.uniform(-0.3, 0.2), deck + 0.3 + random.uniform(-0.3, 0.6)))
    puff = hm.sphere(f"nube{i}", random.uniform(0.3, 0.45), smoke_m, loc=pos, seg=16)
    d = random.randint(0, 5)
    C.key_scale(puff, 1, 0.0)
    C.key_scale(puff, LAUNCH - 1 + d, 0.0)
    C.key_scale(puff, LAUNCH + 7 + d, 1.25)
    C.key_scale(puff, LAUNCH + 32 + d, 0.9)
    C.key_scale(puff, LAUNCH + 50 + d, 0.0)
flash_d = bpy.data.lights.new("destello", "POINT")
flash_d.color = hm.hex_lin(hm.PALETTE["ambar"])[:3]
flash = bpy.data.objects.new("destello", flash_d)
flash.location = (cx, -1.2, deck + 0.4)
hm.link(flash)
for f, e in ((1, 0), (LAUNCH - 1, 0), (LAUNCH + 2, 3000), (LAUNCH + 14, 0)):
    flash_d.energy = e
    flash_d.keyframe_insert("energy", frame=f)

# estrellitas de mareo sobre el pistón 2 tras aterrizar
stars = hm.empty("estrellas", (0, -0.35, 0.62), p2["cuerpo"])
for i in range(5):
    a2 = 2 * math.pi * i / 5
    hm.cone(f"estrella{i}", 0.08, 0.0, 0.12, star_m, stars, loc=(0.35 * math.cos(a2), 0.35 * math.sin(a2), 0), seg=5)
C.key_scale(stars, 1, 0.0)
C.key_scale(stars, LAND, 0.0)
C.key_scale(stars, LAND + 6, 1.0)
for f in range(LAND, N + 1):
    stars.rotation_euler.z = math.radians((f - LAND) * 9)
    stars.keyframe_insert("rotation_euler", index=2, frame=f)

# Turbo: gira fuerte; al final pose de culturista
spin = 0.0
body_t = T["cuerpo"]
for f in range(1, N + 1):
    spin += 40
    T["rueda"].rotation_euler.z = math.radians(spin)
    T["rueda"].keyframe_insert("rotation_euler", index=2, frame=f)
    body_t.location.z = 1.45 + 0.05 * math.sin(f * 0.12)
    puff = 0.07 * C.smooth(C.seg(f, 240, 256))
    body_t.scale = (1 + puff, 1 + puff, 1 + puff * 0.6)
    body_t.keyframe_insert("location", index=2, frame=f)
    body_t.keyframe_insert("scale", frame=f)
for s, sg in (("L", 1), ("R", -1)):
    arm = T["brazos"][s]
    r_sh, r_el = arm["hombro"].rotation_euler.copy(), arm["codo"].rotation_euler.copy()
    for f, sh, el in ((236, r_sh, r_el), (252, (0, math.radians(-95 * sg), 0), (0, math.radians(-100 * sg), 0)),
                      (N, (0, math.radians(-95 * sg), 0), (0, math.radians(-100 * sg), 0))):
        arm["hombro"].rotation_euler = sh
        arm["codo"].rotation_euler = el
        arm["hombro"].keyframe_insert("rotation_euler", frame=f)
        arm["codo"].keyframe_insert("rotation_euler", frame=f)
# ceja arrogante
bR = T["cejas"]["R"]
bR.keyframe_insert("location", index=2, frame=236)
bR.location.z += 0.08
bR.keyframe_insert("location", index=2, frame=246)

cam = hm.camera("CAM", (0.6, -10.5, 3.2), (0.4, 0, 2.4), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 8.0
C.camera_path(cam, [
    (1, (0.9, -10.0, 3.1), (0.6, 0, 2.5), 35, 10.0),
    (100, (0.4, -9.4, 3.3), (0.1, 0, 2.7), 35, 9.4),
    (180, (0.2, -10.4, 3.8), (0.0, 0, 3.2), 32, 9.0),
    (236, (0.6, -9.6, 3.2), (0.4, 0, 2.5), 35, 9.4),
    (288, (2.4, -7.0, 2.7), (2.2, -0.4, 2.1), 40, 6.6),
], N)

C.render(sc, OUT, F0, F1, STEP)
