"""EP01 · Escena 06 · Clip 01 — La blow-off (12 s, 288 frames). Cubre N19–N20.

LADO DE ADMISIÓN (todo el flujo es aire, AZUL):
  f1–90    acelerando: un pistón está sobre el pedal; la mariposa está abierta y el aire
           comprimido del Turbo va hacia el motor.
  f90–104  el pistón se baja del pedal: el pedal sube y la MARIPOSA se cierra.
  f104–130 el compresor sigue girando: el aire se acumula entre el compresor y la mariposa.
  f130–200 la VÁLVULA DE DESCARGA (blow-off) se abre y suelta ese aire a la atmósfera: ¡PSSSHHH!
  f200–288 variante RECIRCULADORA: el aire vuelve a la entrada del compresor (la boca del Turbo).
Exactitud: la blow-off está entre el compresor y la mariposa, en el conducto de admisión; no tiene
nada que ver con la wastegate (escape).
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
sc = C.base_scene(W, H, N, center=(0, 0, 2.6))
M = hm.mats()
blue = hm.principled("HM_aire", hm.PALETTE["azul_frio"], emission=hm.PALETTE["azul_frio"], estrength=3.0)
mist = hm.principled("HM_bruma", "#CFE9FF", rough=0.8, emission="#9FD4FF", estrength=1.2)
pipe_m = hm.principled("HM_tubo_admision", "#2A5A85", metallic=0.2, rough=0.2, alpha=0.28)
CLOSE0, CLOSE1, BOV0, BOV1, RECIRC = 94, 104, 128, 200, 206

T = hm.build_turbo("TURBO", (3.1, -0.3, 0.6))
T["cuerpo"].rotation_euler.z = math.radians(-18)
bpy.context.view_layer.update()
outlet = bpy.data.objects["TURBO_brida_salida"].matrix_world.translation.copy()
mouth = bpy.data.objects["TURBO_admision_labio"].matrix_world.translation.copy()

PZ = 3.9
PIPE = [outlet, Vector((outlet.x - 0.3, -0.3, PZ)), Vector((1.2, -0.3, PZ)), Vector((-0.6, -0.3, PZ)),
        Vector((-2.2, -0.3, PZ)), Vector((-3.1, -0.3, PZ - 0.4))]
hm.tube_curve("conducto", [tuple(p) for p in PIPE], 0.2, pipe_m)
# longitudes acumuladas para mover partículas por "s" (0..1)
seglen = [(PIPE[i + 1] - PIPE[i]).length for i in range(len(PIPE) - 1)]
TOT = sum(seglen)


def at(s):
    d = C.clamp(s) * TOT
    for i, L in enumerate(seglen):
        if d <= L or i == len(seglen) - 1:
            return PIPE[i].lerp(PIPE[i + 1], C.clamp(d / L))
        d -= L


def s_of_x(x):
    best, bs = 1e9, 0
    for k in range(401):
        s = k / 400
        dx = abs(at(s).x - x) + abs(at(s).z - PZ) * 0.2
        if dx < best:
            best, bs = dx, s
    return bs


S_THR = s_of_x(-0.6)
S_BOV = s_of_x(1.2)

# plenum del motor (a la izquierda)
hm.box("plenum", (1.0, 1.0, 1.4), M["grafito"], loc=(-3.6, -0.2, PZ - 0.7), bevel=0.05)
hm.text_label("lbl_motor", "AL MOTOR", (-3.6, -0.8, PZ + 0.25), size=0.18, color=hm.PALETTE["azul_frio"])
# cuerpo de mariposa
thr = hm.empty("MARIPOSA", (-0.6, -0.3, PZ))
hm.torus("mariposa_cuerpo", 0.24, 0.06, M["aluminio"], thr, rot=(0, math.radians(90), 0))
hm.cyl("mariposa_cuerpo_tubo", 0.26, 0.3, hm.ghost("HM_mariposa_g", "#C4C8CE", alpha=0.3), thr, rot=(0, math.radians(90), 0))
disc = hm.empty("mariposa_disco_piv", (0, -0.0, 0), thr)
hm.box("mariposa_disco", (0.42, 0.02, 0.03), M["naranja"], disc)  # visto de canto: una "aguja" que gira
hm.cyl("mariposa_eje", 0.03, 0.7, M["acero"], thr, rot=(math.radians(90), 0, 0), seg=12)
for f in range(1, N + 1):
    disc.rotation_euler.y = math.radians(90 * C.smooth(C.seg(f, CLOSE0, CLOSE1)))  # 0 = abierta, 90 = cerrada
    disc.keyframe_insert("rotation_euler", index=1, frame=f)
# válvula de descarga (blow-off) sobre el conducto
bov = hm.empty("BLOWOFF", (1.2, -0.3, PZ + 0.2))
hm.cyl("bov_cuerpo", 0.2, 0.36, M["laton"], bov, loc=(0, 0, 0.18), seg=32, bevel=0.03)
cap = hm.empty("bov_tapa_piv", (0, 0, 0.36), bov)
hm.cyl("bov_tapa", 0.24, 0.08, M["naranja"], cap, seg=32, bevel=0.02)
for f in range(1, N + 1):
    o = C.smooth(C.seg(f, BOV0, BOV0 + 4)) * (1 - C.smooth(C.seg(f, BOV1 - 10, BOV1)))
    cap.location.z = 0.36 + 0.16 * o
    cap.keyframe_insert("location", index=2, frame=f)
# recirculadora (variante): conducto de vuelta a la boca del Turbo
REC = [Vector((1.2, -0.3, PZ + 0.5)), Vector((1.6, -0.9, PZ + 0.9)), Vector((2.6, -1.4, PZ - 0.2)),
       mouth + Vector((0, -0.6, 0.0)), mouth]
rec_tube = hm.tube_curve("conducto_recirculacion", [tuple(p) for p in REC], 0.1, pipe_m)
for f, s in ((1, 0.0), (RECIRC, 0.0), (RECIRC + 10, 1.0), (N, 1.0)):
    C.key_scale(rec_tube, f, s) if False else None
hm.show(rec_tube, False, 1)
hm.show(rec_tube, True, RECIRC)

# pedal + pistón que se baja
PED = hm.empty("PEDAL", (0.6, -1.6, 0.0))
hm.box("pedal_base", (0.8, 0.9, 0.08), M["grafito"], PED, loc=(0, 0, 0.04), bevel=0.02)
hinge = hm.empty("pedal_bisagra", (0, 0.4, 0.12), PED)
hm.box("pedal_brazo", (0.08, 0.08, 0.6), M["acero"], hinge, loc=(0, -0.05, 0.3), rot=(math.radians(-30), 0, 0))
hm.box("pedal_pad", (0.6, 0.12, 0.9), M["negro"], hinge, loc=(0, -0.35, 0.52), rot=(math.radians(-60), 0, 0), bevel=0.03)
for f, a in ((1, -32), (CLOSE0 - 4, -32), (CLOSE0 + 2, 4), (CLOSE0 + 6, 0), (N, 0)):
    hinge.rotation_euler.x = math.radians(a)
    hinge.keyframe_insert("rotation_euler", index=0, frame=f)
PA = hm.build_piston("PISTON_A", (0.6, -1.7, 0), with_rod=False)
for f in range(1, N + 1):
    t = C.seg(f, CLOSE0 - 12, CLOSE0)
    x = 0.6 - 1.4 * C.smooth(t)
    z = 1.37 + 0.6 * math.sin(math.pi * t) + (0.38 if f > CLOSE0 else 0) * 1.0
    z = 1.37 + 0.6 * math.sin(math.pi * t) if f <= CLOSE0 else 1.37 + 0.38 - 0.38 + 0.0
    PA["root"].location.x = x
    PA["cuerpo"].location.z = z if f <= CLOSE0 else 1.17
    PA["root"].keyframe_insert("location", index=0, frame=f)
    PA["cuerpo"].keyframe_insert("location", index=2, frame=f)
for f in range(1, N + 1, 2):
    for s in ("L", "R"):
        hm.set_lid(PA["ojos"][s]["lid"], 1.0 if BOV0 <= f <= BOV0 + 40 else 0.6, frame=f)
        hm.set_look(PA["ojos"][s]["pupil"], 0.2 if f > BOV0 else 0.0, 0.9 if f > BOV0 else 0.0, frame=f)
hm.piston_mouth(PA, "tranquila", 1)
hm.piston_mouth(PA, "susto", BOV0 + 1)
hm.piston_mouth(PA, "tranquila", BOV0 + 50)

# Turbo: gira rápido, se "hincha" con la presión, alivio y satisfacción con el PSSSHHH
spin = 0.0
for f in range(1, N + 1):
    spin += 48 - 26 * C.smooth(C.seg(f, CLOSE1, N))
    T["rueda"].rotation_euler.z = math.radians(spin)
    T["rueda"].keyframe_insert("rotation_euler", index=2, frame=f)
    b = T["cuerpo"]
    press = C.smooth(C.seg(f, CLOSE1, BOV0)) * (1 - C.smooth(C.seg(f, BOV0, BOV0 + 10)))
    b.scale = (1 + 0.08 * press, 1 + 0.08 * press, 1 + 0.05 * press)
    b.location.z = 1.45 + 0.04 * math.sin(f * 0.1)
    b.keyframe_insert("scale", frame=f)
    b.keyframe_insert("location", index=2, frame=f)
for f in range(1, N + 1, 2):
    if f < CLOSE1:
        op = 0.78
    elif f < BOV0:
        op = 1.0          # ojos muy abiertos: presión
    elif f < BOV0 + 60:
        op = 0.0          # ojos cerrados, éxtasis del PSSSHHH
    else:
        op = 0.6
    for s in ("L", "R"):
        hm.set_lid(T["ojos"][s]["lid"], op, frame=f)
        hm.set_look(T["ojos"][s]["pupil"], 0.3 if CLOSE1 <= f < BOV0 else 0.0, 0.6 if CLOSE1 <= f < BOV0 else 0.0, frame=f)
hm.show(T["boca_sonrisa"], True, 1)
hm.show(T["boca_risa"], False, 1)
hm.show(T["dientes"], False, 1)
hm.show(T["boca_sonrisa"], False, BOV0 + 2)
hm.show(T["boca_risa"], True, BOV0 + 2)
hm.show(T["dientes"], True, BOV0 + 2)

# partículas de aire (simulación simple por fotograma)
random.seed(21)
NP = 46
obs = [hm.sphere(f"aire{i}", 0.05, blue, seg=10) for i in range(NP)]
state = [{"s": -i / NP * 0.9, "mode": "pipe", "vent": None, "ph": random.uniform(0, 6.28)} for i in range(NP)]
for f in range(1, N + 1):
    closed = f >= CLOSE1
    v = 0.012
    piled = sorted([st for st in state if st["mode"] == "pipe" and 0 <= st["s"] < S_THR], key=lambda st: -st["s"])
    rank = {id(st): k for k, st in enumerate(piled)}
    for i, st in enumerate(state):
        ob = obs[i]
        vis = 1.0
        if st["mode"] == "pipe":
            if st["s"] < 0:
                st["s"] += v
                vis = 0.0
                if closed and f >= BOV1:
                    st["s"] = -0.01  # el compresor ya casi no manda aire
            else:
                if not closed or st["s"] >= S_THR:
                    st["s"] += v
                else:
                    limit = S_THR - 0.012 - 0.018 * rank.get(id(st), 0)
                    st["s"] = min(st["s"] + v * 0.7, max(limit, st["s"]))
                    if f >= BOV0 and st["s"] > S_BOV - 0.05:
                        st["mode"] = "recirc" if f >= RECIRC else "vent"
                        st["t"] = 0.0
                if st["s"] > 1.0:
                    st["s"] = -random.uniform(0.0, 0.2)
                    vis = 0.0
            pos = at(max(st["s"], 0.0)) + Vector((0, 0.06 * math.sin(st["ph"] + f * 0.3), 0.06 * math.cos(st["ph"] + f * 0.3)))
        elif st["mode"] == "vent":
            st["t"] += 1 / 22
            t = st["t"]
            ang = st["ph"]
            pos = Vector((1.2 + 0.9 * t * math.cos(ang), -0.3 + 0.5 * t * math.sin(ang), PZ + 0.6 + 2.2 * t))
            vis = max(0.0, 1.0 - t)
            if t >= 1.0:
                st["mode"], st["s"] = "pipe", -random.uniform(0.0, 0.3)
        else:  # recirc
            st["t"] += 1 / 30
            t = C.clamp(st["t"]) * (len(REC) - 1)
            k = min(int(t), len(REC) - 2)
            pos = REC[k].lerp(REC[k + 1], t - k)
            if st["t"] >= 1.0:
                st["mode"], st["s"] = "pipe", -random.uniform(0.0, 0.3)
                vis = 0.0
        ob.location = pos
        ob.keyframe_insert("location", frame=f)
        C.key_scale(ob, f, vis)

# bruma del PSSSHHH
for i in range(10):
    ang = 2 * math.pi * i / 10
    m = hm.sphere(f"bruma{i}", 0.35, mist, loc=(1.2 + 0.5 * math.cos(ang), -0.3 + 0.3 * math.sin(ang), PZ + 1.2 + 0.3 * (i % 3)), seg=16)
    C.key_scale(m, 1, 0.0)
    C.key_scale(m, BOV0, 0.0)
    C.key_scale(m, BOV0 + 8, 1.0)
    m.keyframe_insert("location", frame=BOV0 + 8)
    m.location.z += 1.0
    m.keyframe_insert("location", frame=BOV0 + 50)
    C.key_scale(m, BOV0 + 50, 0.0)

labels = [
    ("MARIPOSA", (-0.6, -0.9, PZ - 0.65), "#FFFFFF", 70, N),
    ("VÁLVULA BLOW-OFF", (1.2, -0.9, PZ + 1.2), hm.PALETTE["ambar"], BOV0 - 30, N),
    ("¡PSSSHHH!", (-0.6, -1.0, PZ + 1.5), "#FFFFFF", BOV0 + 2, BOV0 + 60),
    ("RECIRCULADORA: VUELVE A LA ADMISIÓN", (1.9, -1.6, PZ + 1.65), hm.PALETTE["azul_frio"], RECIRC + 4, N),
]
for text, loc, col, fa, fb in labels:
    lb = hm.text_label(f"lbl_{text}", text, loc, size=0.2 if "PSS" not in text else 0.42, color=col)
    C.key_scale(lb, 1, 0.0)
    C.key_scale(lb, fa, 0.0)
    C.key_scale(lb, fa + 6, 1.0)
    C.key_scale(lb, fb - 6 if fb < N else N, 1.0)
    if fb < N:
        C.key_scale(lb, fb, 0.0)

cam = hm.camera("CAM", (0, -11, 3.4), (0, 0, 2.8), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 9.0
C.camera_path(cam, [
    (1, (0.0, -11.6, 3.0), (0.0, 0, 2.9), 35, 11.6),
    (110, (0.2, -10.8, 3.2), (0.2, 0, 3.1), 35, 10.8),
    (170, (0.5, -10.6, 3.4), (0.5, 0, 3.3), 35, 10.6),
    (288, (0.3, -11.4, 3.1), (0.3, 0, 3.0), 35, 11.4),
], N)

C.render(sc, OUT, F0, F1, STEP)
