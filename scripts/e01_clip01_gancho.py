"""EP01 · Escena 01 · Clip 01 — "El gancho" (12 s, 288 frames @24 fps).

Acción continua (un solo plano con movimiento de cámara):
  0.0–4.0 s  Motor al ralentí en corte; pistones tranquilos, uno bosteza, parpadeos.
  4.0–6.3 s  El Turbo entra deslizándose desde la derecha girando su rueda de compresor.
             Los pistones lo miran, el cigüeñal se frena (dejan de trabajar para mirar).
  6.3–8.3 s  El Turbo se baja las gafas con el guante y sonríe con suficiencia.
  8.3–12  s  La cámara se acerca al Turbo; saca pecho y acelera la rueda.
             Los pistones se asustan (boca de susto, tiritan).
Cubre la narración N01–N04 (ver guion). Colas de 0,5 s al inicio y al final para montaje.

Uso: python e01_clip01_gancho.py <dir_frames> [ancho alto paso f_ini f_fin]
Reanuda: no re-renderiza frames que ya existen.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import hm_lib as hm  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = args[0]
W = int(args[1]) if len(args) > 1 else 1920
H = int(args[2]) if len(args) > 2 else 1080
STEP = int(args[3]) if len(args) > 3 else 1
F0 = int(args[4]) if len(args) > 4 else 1
F1 = int(args[5]) if len(args) > 5 else 288
os.makedirs(OUT, exist_ok=True)

FPS = 24
N = 288


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.4):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def seg(f, a, b):
    return clamp((f - a) / (b - a))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


# ---------------------------------------------------------------------------
sc = hm.reset_scene()
hm.setup_render(sc, W, H, fps=FPS, samples=16)
if os.environ.get("HM_NO_RT"):
    sc.eevee.use_raytracing = False
if os.environ.get("HM_CYCLES"):
    hm.setup_render(sc, W, H, fps=FPS, samples=int(os.environ["HM_CYCLES"]), engine="CYCLES")
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.render.use_persistent_data = True
hm.setup_world(sc)
hm.build_set()
hm.setup_lighting((0.8, 0, 2.0))
sc.frame_start, sc.frame_end = 1, N

ENG_X = -1.4
eng = hm.build_engine("MOTOR", (ENG_X, 0, 0))
T = hm.build_turbo("TURBO", (9.5, -0.6, 0.55))
cam = hm.camera("CAM", (ENG_X + 0.2, -9.0, 2.9), (ENG_X, 0, 2.2), lens=35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 5.6

# brazos de los pistones pegados al cuerpo dentro del motor
for p in eng["pistones"]:
    for s in ("L", "R"):
        p["brazos"][s]["hombro"].rotation_euler = (0, 0, 0)
        p["brazos"][s]["codo"].rotation_euler = (0, 0, 0)

# ---------------------------------------------------------------------------
# Cigüeñal: ralentí "a cámara lenta" (cartoon) y frenada al mirar al Turbo
# velocidad en grados/frame
def crank_speed(f):
    v = 9.0
    v = lerp(v, 2.5, smooth(seg(f, 112, 150)))      # se frenan para mirar
    v = lerp(v, 4.0, smooth(seg(f, 230, 260)))      # nerviosos, retoman a trompicones
    return v


angles = {}
a = 0.0
for f in range(1, N + 1):
    angles[f] = a
    a += crank_speed(f)
hm.animate_engine(eng, 1, N, lambda f: angles[f])

# ---------------------------------------------------------------------------
# Expresiones de los pistones
P = eng["pistones"]
for idx, p in enumerate(P):
    for f in range(1, N + 1, 2):
        # párpados: somnoliento -> sorpresa -> susto con parpadeos
        op = 0.5
        op = lerp(op, 1.0, smooth(seg(f, 108 + idx * 3, 118 + idx * 3)))
        blink_frames = [(40, 46), (150, 154), (205, 209)]
        if idx == 1:
            blink_frames.append((72, 78))
        for b0, b1 in blink_frames:
            b0 += idx * 5
            b1 += idx * 5
            if b0 <= f <= b1:
                op = 0.0 if f in range(b0 + 1, b1) else op * 0.4
        # bostezo del pistón 3 (ojos cerrados)
        if idx == 2 and 46 <= f <= 80:
            op = 0.0 if 52 <= f <= 74 else 0.25
        for s in ("L", "R"):
            hm.set_lid(p["ojos"][s]["lid"], op, frame=f)
            # mirada: al frente/abajo -> al Turbo (derecha de cámara = -x local? cámara mira +Y, derecha = +X)
            lx = lerp(0.0, 1.0, smooth(seg(f, 104 + idx * 4, 116 + idx * 4)))
            lz = lerp(-0.2, 0.15, smooth(seg(f, 104, 120)))
            if f > 238:  # se miran entre ellos, asustados
                lx = lerp(1.0, -0.6 if idx % 2 else 0.6, smooth(seg(f, 238, 248)))
            hm.set_look(p["ojos"][s]["pupil"], -lx, lz, frame=f)
            # cejas: suben con la sorpresa
            br = p["cejas"][s]
            br.location.z = 0.36 + 0.06 * smooth(seg(f, 110, 120)) + 0.03 * smooth(seg(f, 236, 244))
            br.keyframe_insert("location", index=2, frame=f)
    # bocas
    hm.piston_mouth(p, "tranquila", 1)
    if idx == 2:
        hm.piston_mouth(p, "susto", 52)       # bostezo
        hm.piston_mouth(p, "tranquila", 76)
    hm.piston_mouth(p, "susto", 236 + idx * 3)
    # tiritón de miedo (cara/cuerpo), sin romper la cinemática vertical
    for f in range(1, N + 1):
        amp = 0.02 * smooth(seg(f, 238, 250))
        p["cara"].location.x = amp * math.sin(f * 2.7 + idx)
        p["cara"].keyframe_insert("location", index=0, frame=f)

# ---------------------------------------------------------------------------
# Turbo
TX_END = 3.4
body = T["cuerpo"]
root = T["root"]
spin = 0.0
for f in range(1, N + 1):
    # entrada con sobrepaso
    t_in = seg(f, 96, 150)
    x = lerp(9.5, TX_END, ease_out_back(t_in, 1.2))
    root.location.x = x
    root.keyframe_insert("location", index=0, frame=f)
    # inclinación por inercia (se echa hacia atrás al frenar)
    vel = (lerp(9.5, TX_END, ease_out_back(seg(f + 1, 96, 150), 1.2)) - x)
    lean = clamp(-vel * 0.35, -0.35, 0.35)
    body.rotation_euler.y = lean
    body.rotation_euler.z = math.radians(-22) * smooth(seg(f, 120, 150)) + math.radians(8) * smooth(seg(f, 200, 230))
    # flotación
    bob = 0.05 * math.sin(f * 0.12)
    body.location.z = 1.45 + bob
    # sacar pecho
    puff = 0.07 * smooth(seg(f, 214, 228)) - 0.03 * smooth(seg(f, 262, 276))
    body.scale = (1 + puff, 1 + puff, 1 + puff * 0.6)
    body.keyframe_insert("rotation_euler", frame=f)
    body.keyframe_insert("location", index=2, frame=f)
    body.keyframe_insert("scale", frame=f)
    # rueda de compresor: gira siempre, acelera al presumir
    w = 24.0 + 30.0 * smooth(seg(f, 214, 240))
    spin += w
    T["rueda"].rotation_euler.z = math.radians(spin)
    T["rueda"].keyframe_insert("rotation_euler", index=2, frame=f)

# gafas: arriba -> abajo (se las baja con el guante)
hm.set_goggles(T["gafas"], up=True, frame=160)
hm.set_goggles(T["gafas"], up=False, frame=178)
# brazo izquierdo del personaje (lado +X, izquierda de cámara... el Turbo mira a cámara)
armL = T["brazos"]["L"]
rest_sh = armL["hombro"].rotation_euler.copy()
rest_el = armL["codo"].rotation_euler.copy()
for f, sh, el in ((146, rest_sh, rest_el),
                  (160, (math.radians(-75), math.radians(-150), 0), (math.radians(-80), 0, 0)),
                  (166, (math.radians(-75), math.radians(-150), 0), (math.radians(-80), 0, 0)),
                  (178, (math.radians(-60), math.radians(-120), 0), (math.radians(-95), 0, 0)),
                  (196, rest_sh, rest_el)):
    armL["hombro"].rotation_euler = sh
    armL["codo"].rotation_euler = el
    armL["hombro"].keyframe_insert("rotation_euler", frame=f)
    armL["codo"].keyframe_insert("rotation_euler", frame=f)
# brazo derecho: en jarra al presumir (mano a la "cadera")
armR = T["brazos"]["R"]
r_sh = armR["hombro"].rotation_euler.copy()
r_el = armR["codo"].rotation_euler.copy()
for f, sh, el in ((206, r_sh, r_el),
                  (220, (math.radians(-10), math.radians(70), 0), (math.radians(-10), math.radians(-120), 0)),
                  (288, (math.radians(-10), math.radians(70), 0), (math.radians(-10), math.radians(-120), 0))):
    armR["hombro"].rotation_euler = sh
    armR["codo"].rotation_euler = el
    armR["hombro"].keyframe_insert("rotation_euler", frame=f)
    armR["codo"].keyframe_insert("rotation_euler", frame=f)

# ojos del Turbo: miran a los pistones al llegar, luego a cámara
for f in range(1, N + 1, 2):
    lx = lerp(0.0, -0.8, smooth(seg(f, 130, 140))) * (1 - smooth(seg(f, 190, 200)))
    for s in ("L", "R"):
        hm.set_look(T["ojos"][s]["pupil"], -lx, 0.0, frame=f)
        op = 0.78
        if 236 <= f <= 244 and s == "L":
            op = 0.0  # guiño
        hm.set_lid(T["ojos"][s]["lid"], op, frame=f)
# sonrisa -> risa con dientes tras bajarse las gafas
hm.show(T["boca_sonrisa"], True, 1)
hm.show(T["boca_risa"], False, 1)
hm.show(T["dientes"], False, 1)
hm.show(T["boca_sonrisa"], False, 184)
hm.show(T["boca_risa"], True, 184)
hm.show(T["dientes"], True, 184)
# ceja derecha arqueada (arrogancia)
bR = T["cejas"]["R"]
bR.keyframe_insert("location", index=2, frame=180)
bR.location.z += 0.08
bR.keyframe_insert("location", index=2, frame=190)

# ---------------------------------------------------------------------------
# Cámara: plano general -> travelling a la derecha -> acercamiento al Turbo
K = [
    (1, (ENG_X + 0.2, -9.0, 2.9), (ENG_X, 0, 2.2), 35, 9.0),
    (90, (ENG_X + 0.6, -8.4, 2.85), (ENG_X + 0.3, 0, 2.2), 35, 8.4),
    (150, (1.6, -10.2, 2.7), (1.0, 0, 2.1), 35, 10.4),
    (200, (2.0, -9.2, 2.6), (1.4, -0.2, 2.1), 38, 9.4),
    (288, (3.2, -6.6, 2.4), (2.6, -0.5, 2.0), 40, 6.1),
]
for f in range(1, N + 1):
    for (fa, la, ta, lna, da), (fb, lb, tb, lnb, db) in zip(K, K[1:]):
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

# ---------------------------------------------------------------------------
for f in range(F0, F1 + 1, STEP):
    path = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
print("RENDER_DONE")
