"""EP01 · Escena 02 · Clip 01 — "El motor necesita aire": ciclo de 4 tiempos en corte (16 s).

Un solo cilindro en corte con el Pistón 1 como protagonista:
  ADMISIÓN   (0–180°)   válvula de admisión abierta, el aire AZUL entra, el pistón baja relajado.
  COMPRESIÓN (180–360°) válvulas cerradas, el aire se comprime, el pistón sube haciendo fuerza.
  COMBUSTIÓN (360–540°) chispa, destello ámbar, los gases (NARANJA) empujan al pistón hacia abajo.
  ESCAPE     (540–720°) válvula de escape abierta, los gases salen; el pistón sube aliviado.
Exactitud: los gases de escape nunca usan el conducto de admisión; tiempos de válvula simplificados
(sin cruce) para que se lea con claridad. Bucle perfecto: el frame final enlaza con el inicial.
Cubre N06–N09 (ver guion); para N09 se puede repetir el bucle.

Uso: python e02_clip01_ciclo4t.py <dir_frames> [ancho alto paso f_ini f_fin]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import hm_lib as hm  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = args[0]
W = int(args[1]) if len(args) > 1 else 1920
H = int(args[2]) if len(args) > 2 else 1080
STEP = int(args[3]) if len(args) > 3 else 1
FPS = 24
N = 384
F0 = int(args[4]) if len(args) > 4 else 1
F1 = int(args[5]) if len(args) > 5 else N
os.makedirs(OUT, exist_ok=True)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def seg(f, a, b):
    return clamp((f - a) / (b - a))


def lerp(a, b, t):
    return a + (b - a) * t


def lerpv(a, b, t):
    return Vector(a).lerp(Vector(b), t)


sc = hm.reset_scene()
hm.setup_render(sc, W, H, fps=FPS, samples=16)
if os.environ.get("HM_CYCLES"):
    hm.setup_render(sc, W, H, fps=FPS, samples=int(os.environ["HM_CYCLES"]), engine="CYCLES")
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.render.use_persistent_data = True
hm.setup_world(sc)
hm.build_set()
hm.setup_lighting((0, 0, 2.4))
sc.frame_start, sc.frame_end = 1, N
M = hm.mats()
blue = hm.principled("HM_aire_admision", hm.PALETTE["azul_frio"], emission=hm.PALETTE["azul_frio"], estrength=2.5)
orange = hm.principled("HM_gases_escape", hm.PALETTE["naranja"], emission=hm.PALETTE["naranja"], estrength=4.0)
flash_m = hm.principled("HM_destello", hm.PALETTE["ambar"], emission=hm.PALETTE["ambar"], estrength=40.0)
glass_b = hm.principled("HM_conducto_admision", "#2A5A85", metallic=0.2, rough=0.2, alpha=0.35)
glass_o = hm.principled("HM_conducto_escape", "#7A3A14", metallic=0.2, rough=0.3, alpha=0.35)
ceramic = hm.principled("HM_ceramica_bujia", "#EDEBE6", rough=0.25, coat=0.5)

# ---------------------------------------------------------------------------
# Geometría del cilindro en corte
R = hm.PISTON_R
CZ = hm.CRANK_Z
zc = hm.PISTON_H * 0.15
TOP_OFF = zc + hm.PISTON_H / 2          # bulón -> corona
DECK = CZ + hm.CRANK_R + hm.ROD_L + TOP_OFF + 0.12   # techo de la cámara
BDC_BOTTOM = CZ + (hm.ROD_L - hm.CRANK_R) + zc - hm.PISTON_H / 2

root = hm.empty("CILINDRO")
import bmesh  # noqa: E402
bm = bmesh.new()
L = DECK - BDC_BOTTOM + 0.15
bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=R + 0.03, radius2=R + 0.03, depth=L)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.01], context="VERTS")
sleeve = hm.mesh_obj("camisa", bm, M["acero"], root)
sleeve.location = (0, 0, DECK - L / 2)
sleeve.modifiers.new("solid", "SOLIDIFY").thickness = 0.05
for x in (-R - 0.2, R + 0.2):
    hm.box(f"bloque_{x:+.1f}", (0.32, 0.9, L), M["grafito"], root, loc=(x, 0.25, DECK - L / 2), bevel=0.02)
hm.box("bloque_fondo", (2 * R + 0.7, 0.2, L), M["grafito"], root, loc=(0, 0.62, DECK - L / 2))
# culata en corte (dos mitades alrededor de los conductos)
hm.box("culata_izq", (0.5, 0.9, 0.7), M["grafito"], root, loc=(-0.62, 0.25, DECK + 0.35), bevel=0.03)
hm.box("culata_der", (0.5, 0.9, 0.7), M["grafito"], root, loc=(0.62, 0.25, DECK + 0.35), bevel=0.03)
hm.box("culata_techo", (1.8, 0.9, 0.22), M["grafito"], root, loc=(0, 0.25, DECK + 0.81), bevel=0.03)
hm.box("culata_centro", (0.18, 0.9, 0.55), M["grafito"], root, loc=(0, 0.25, DECK + 0.42), bevel=0.02)
hm.box("tapa_balancines", (1.7, 0.8, 0.22), M["naranja"], root, loc=(0, 0.25, DECK + 1.05), bevel=0.06)
# conductos: admisión (izquierda, azul) y escape (derecha, naranja)
VX = 0.22
port_in = [(-1.6, 0.15, DECK + 0.55), (-0.9, 0.15, DECK + 0.5), (-0.4, 0.15, DECK + 0.3), (-VX, 0.15, DECK + 0.08)]
port_ex = [(VX, 0.15, DECK + 0.08), (0.4, 0.15, DECK + 0.3), (0.9, 0.15, DECK + 0.5), (1.6, 0.15, DECK + 0.55)]
hm.tube_curve("conducto_admision", port_in, 0.13, glass_b, root)
hm.tube_curve("conducto_escape", port_ex, 0.13, glass_o, root)
# válvulas
valves = {}
for name, x, tilt in (("admision", -VX, 12), ("escape", VX, -12)):
    v = hm.empty(f"valvula_{name}", (x, 0.1, DECK), root)
    v.rotation_euler = (0, math.radians(tilt), 0)
    stem = hm.empty(f"valvula_{name}_mov", (0, 0, 0), v)
    hm.cone(f"valvula_{name}_cabeza", 0.15, 0.05, 0.06, M["acero"], stem, loc=(0, 0, 0.0), seg=32)
    hm.cyl(f"valvula_{name}_vastago", 0.025, 0.9, M["acero"], stem, loc=(0, 0, 0.45), seg=12)
    hm.torus(f"valvula_{name}_muelle", 0.06, 0.012, M["acero"], stem, loc=(0, 0, 0.75), mseg=6)
    valves[name] = stem
# bujía
hm.cyl("bujia_ceramica", 0.06, 0.5, ceramic, root, loc=(0, 0.1, DECK + 0.45), seg=16)
hm.cyl("bujia_rosca", 0.05, 0.12, M["acero"], root, loc=(0, 0.1, DECK + 0.06), seg=12)
spark = hm.sphere("chispa", 0.05, flash_m, root, loc=(0, 0.1, DECK - 0.02))
fire_light_d = bpy.data.lights.new("luz_combustion", "POINT")
fire_light_d.color = hm.hex_lin(hm.PALETTE["ambar"])[:3]
fire_light = bpy.data.objects.new("luz_combustion", fire_light_d)
fire_light.location = (0, -0.1, DECK - 0.15)
hm.link(fire_light)

# pistón protagonista + cigüeñal simplificado
P = hm.build_piston("PISTON1", (0, 0, 0), with_rod=True, rod_len=hm.ROD_L)
for s in ("L", "R"):
    P["brazos"][s]["hombro"].rotation_euler = (0, 0, 0)
crank = hm.empty("cigüeñal", (0, 0, CZ), root)
hm.cyl("cig_eje", 0.12, 1.4, M["acero"], crank, rot=(0, math.radians(90), 0))
hm.cyl("cig_munequilla", 0.13, 0.4, M["acero"], crank, loc=(0, 0, hm.CRANK_R), rot=(0, math.radians(90), 0))
for dx in (-0.24, 0.24):
    hm.box(f"cig_brazo{dx}", (0.08, 0.34, hm.CRANK_R + 0.4), M["acero"], crank, loc=(dx, 0, hm.CRANK_R / 2), bevel=0.02)
    hm.cyl(f"cig_contrapeso{dx}", 0.36, 0.08, M["acero"], crank, loc=(dx, 0, -0.12), rot=(0, math.radians(90), 0))

cam = hm.camera("CAM", (1.6, -5.2, 3.2), (0, 0, DECK - 0.6), lens=40)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 5.6


# ---------------------------------------------------------------------------
# Tiempo -> ángulo de cigüeñal (0..720), con respiro al inicio y al final para el bucle
def crank_angle(f):
    t = seg(f, 12, N - 12)
    return 720.0 * t  # lineal: velocidad constante (más fiel a un motor real)


def piston_top(a):
    y, beta, s = hm.piston_kinematics(a)
    return CZ + y + TOP_OFF


def valve_lift(name, a):
    a = a % 720
    if name == "admision":
        return 0.13 * math.sin(math.pi * clamp(a / 180.0)) if a <= 180 else 0.0
    return 0.13 * math.sin(math.pi * clamp((a - 540) / 180.0)) if a >= 540 else 0.0


# ---------------------------------------------------------------------------
# Partículas de aire (azul) y gases (naranja)
random.seed(4)
NP = 36
parts = []
for i in range(NP):
    hpos = (random.uniform(-R * 0.75, R * 0.75), random.uniform(0.02, 0.33), random.uniform(0.08, 0.92))
    b = hm.sphere(f"aire{i}", 0.04, blue, root, seg=12)
    o = hm.sphere(f"gas{i}", 0.045, orange, root, seg=12)
    parts.append((hpos, b, o, random.uniform(0, 6.28)))

IN_PATH = [Vector(p) for p in port_in] + [Vector((-VX + 0.05, 0.12, DECK - 0.12))]
EX_PATH = [Vector((VX - 0.05, 0.12, DECK - 0.12))] + [Vector(p) for p in port_ex]


def along(path, t):
    t = clamp(t) * (len(path) - 1)
    i = min(int(t), len(path) - 2)
    return path[i].lerp(path[i + 1], t - i)


for f in range(1, N + 1):
    a = crank_angle(f)
    ptop = piston_top(a)
    for i, (hp, b, o, ph) in enumerate(parts):
        order = i / NP
        x, y, h = hp
        inside = Vector((x, y, ptop + 0.04 + h * (DECK - ptop - 0.1)))
        wob = 0.015 * math.sin(f * 0.4 + ph)
        inside.x += wob
        show_b = show_o = False
        if a <= 180:
            p = clamp((a / 180.0 - order * 0.75) * 3.0)
            if p > 0:
                show_b = True
                if p < 0.7:
                    pos = along(IN_PATH, p / 0.7)
                else:
                    pos = IN_PATH[-1].lerp(inside, (p - 0.7) / 0.3)
            else:
                pos = Vector(port_in[0])
        elif a <= 362:
            show_b = True
            pos = inside
        elif a <= 540:
            show_o = True
            pos = inside
            pos.x += 0.03 * math.sin(f * 0.9 + ph)  # gases agitados
        else:
            p = clamp(((a - 540) / 180.0 - order * 0.75) * 3.0)
            if p < 1.0:
                show_o = True
                if p < 0.3:
                    pos = inside.lerp(EX_PATH[0], p / 0.3)
                else:
                    pos = along(EX_PATH, (p - 0.3) / 0.7)
            else:
                pos = Vector(port_ex[-1])
        for ob, vis in ((b, show_b), (o, show_o)):
            ob.location = pos
            sc_v = 1.0 if vis else 0.0
            if vis and ob is b and 180 < a <= 362:
                sc_v = lerp(1.0, 0.75, (a - 180) / 182)  # el aire se "aprieta"
            ob.scale = (sc_v,) * 3
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
    # mecánica
    y, beta, s = hm.piston_kinematics(a)
    P["cuerpo"].location.z = CZ + y
    P["cuerpo"].keyframe_insert("location", index=2, frame=f)
    P["biela"].location = (0, 0, CZ + y)
    P["biela"].rotation_euler.x = -beta
    P["biela"].keyframe_insert("location", frame=f)
    P["biela"].keyframe_insert("rotation_euler", index=0, frame=f)
    crank.rotation_euler.x = math.radians(a)
    crank.keyframe_insert("rotation_euler", index=0, frame=f)
    for name, stem in valves.items():
        stem.location.z = -valve_lift(name, a)
        stem.keyframe_insert("location", index=2, frame=f)
    # chispa y destello (alrededor de 360°)
    k = math.exp(-((a - 362) / 9.0) ** 2) if a > 340 else 0.0
    spark.scale = (0.2 + 3.0 * k,) * 3
    spark.keyframe_insert("scale", frame=f)
    fire_light_d.energy = 600 * k + 60 * clamp((540 - a) / 180) * (a > 360)
    fire_light_d.keyframe_insert("energy", frame=f)

    # expresiones del pistón
    for sd in ("L", "R"):
        if a <= 180:
            op, lx, lz = 0.6, -0.5, 0.6          # mira cómo entra el aire (arriba-izquierda)
        elif a <= 352:
            op, lx, lz = lerp(0.6, 0.15, (a - 180) / 172), 0.0, 0.3  # aprieta los ojos (esfuerzo)
        elif a <= 470:
            op, lx, lz = 1.0, 0.0, 0.8           # ¡BUM! ojos como platos
        elif a <= 540:
            op, lx, lz = 0.8, 0.0, 0.0
        else:
            op, lx, lz = 0.45, 0.5, 0.6          # aliviado, mira salir el humo
        hm.set_lid(P["ojos"][sd]["lid"], op, frame=f)
        hm.set_look(P["ojos"][sd]["pupil"], lx, lz, frame=f)
        br = P["cejas"][sd]
        br.location.z = 0.36 + (0.07 if 352 < a <= 470 else (-0.03 if 220 < a <= 352 else 0.0))
        br.rotation_euler.y = math.radians((14 if sd == "L" else -14) if 220 < a <= 352 else 0)
        br.keyframe_insert("location", index=2, frame=f)
        br.keyframe_insert("rotation_euler", index=1, frame=f)
    # sacudida al recibir la combustión
    P["cara"].location.x = 0.03 * math.sin(f * 2.3) * math.exp(-((a - 380) / 25.0) ** 2) if a > 355 else 0.0
    P["cara"].keyframe_insert("location", index=0, frame=f)

# bocas por fases
a_to_f = lambda target: next(f for f in range(1, N + 1) if crank_angle(f) >= target)
hm.piston_mouth(P, "tranquila", 1)
hm.piston_mouth(P, "susto", a_to_f(356))
hm.piston_mouth(P, "tranquila", a_to_f(560))

# brazos: en la compresión empuja hacia arriba con los brazos (esfuerzo), en la combustión los agita
for s, sg in (("L", 1), ("R", -1)):
    sh = P["brazos"][s]["hombro"]
    for target, rot in ((0, (0, 0, 0)), (200, (0, 0, 0)), (300, (0, math.radians(-150 * sg), 0)),
                        (356, (0, math.radians(-160 * sg), 0)), (380, (math.radians(-40), math.radians(-120 * sg), 0)),
                        (420, (math.radians(30), math.radians(-130 * sg), 0)), (520, (0, 0, 0)), (720, (0, 0, 0))):
        sh.rotation_euler = rot
        sh.keyframe_insert("rotation_euler", frame=a_to_f(min(target, 719.9)) if target > 0 else 1)

# cámara: leve órbita (de 3/4 derecha a 3/4 izquierda) y vuelta, enlazando el bucle
for f in range(1, N + 1):
    t = (f - 1) / (N - 1)
    ang = math.radians(18 * math.sin(2 * math.pi * t))
    dist = 6.6
    cam.location = (math.sin(ang) * dist + 0.2, -math.cos(ang) * dist, DECK + 0.1)
    hm.look_at(cam, (0, 0.1, DECK - 0.35))
    cam.data.dof.focus_distance = dist
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f)

for f in range(F0, F1 + 1, STEP):
    path = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
print("RENDER_DONE")
