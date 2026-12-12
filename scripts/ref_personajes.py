"""Hojas de referencia de personajes (biblia visual).

Uso: python ref_personajes.py <carpeta_salida> [ancho alto]
Renderiza: turbo 3/4, turbo frente con gafas bajadas, pistón, motor con pistones.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import hm_lib as hm  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
out = ARGS[0]
W, H = (int(ARGS[1]), int(ARGS[2])) if len(ARGS) > 2 else (1920, 1080)
os.makedirs(out, exist_ok=True)


def base():
    sc = hm.reset_scene()
    hm._MATS.clear()
    hm.setup_render(sc, W, H, samples=24)
    hm.setup_world(sc)
    hm.build_set()
    return sc


def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# 1. Turbo 3/4 con gafas arriba
sc = base()
hm.setup_lighting((0, 0, 1.5))
t = hm.build_turbo("TURBO", (0, 0, 0))
t["cuerpo"].rotation_euler.z = math.radians(-35)
t["rueda"].rotation_euler.z = math.radians(20)
hm.camera("CAM", (2.6, -6.2, 2.2), (0, 0, 1.55), lens=50, dof_dist=6.6, fstop=4)
render(sc, os.path.join(out, "TURBO_ref_34_gafas_arriba.png"))

# 2. Turbo frontal con gafas bajadas y risa
sc = base()
hm.setup_lighting((0, 0, 1.5))
t = hm.build_turbo("TURBO", (0, 0, 0))
hm.set_goggles(t["gafas"], up=False)
hm.show(t["boca_sonrisa"], False)
hm.show(t["boca_risa"], True)
hm.show(t["dientes"], True)
arm = t["brazos"]["R"]
arm["hombro"].rotation_euler = (math.radians(-60), math.radians(70), 0)
arm["codo"].rotation_euler = (math.radians(-90), 0, 0)
t["cuerpo"].rotation_euler.z = math.radians(-12)
hm.camera("CAM", (0, -6.0, 1.7), (0, 0, 1.5), lens=50)
render(sc, os.path.join(out, "TURBO_ref_frente_gafas_abajo.png"))

# 3. Pistón (sin biela) frente y 3/4
sc = base()
hm.setup_lighting((0, 0, 1.0))
p1 = hm.build_piston("PISTON_A", (-0.75, 0, 0), with_rod=True)
p1["cuerpo"].location.z = 1.5
p1["biela"].location.z = 1.5
p2 = hm.build_piston("PISTON_B", (0.75, 0, 0), with_rod=True)
p2["cuerpo"].location.z = 1.5
p2["biela"].location.z = 1.5
p2["cuerpo"].rotation_euler.z = math.radians(-25)
for s in ("L", "R"):
    hm.set_lid(p2["ojos"][s]["lid"], 1.0)
    hm.set_look(p2["ojos"][s]["pupil"], -0.6, 0.3)
    p2["cejas"][s].location.z += 0.06
p2["bocas"]["tranquila"].hide_render = True
for ob in p2["bocas"]["susto"].children:
    ob.hide_render = False
p2["brazos"]["L"]["hombro"].rotation_euler = (math.radians(-40), math.radians(-120), 0)
p2["brazos"]["R"]["hombro"].rotation_euler = (math.radians(-40), math.radians(120), 0)
hm.camera("CAM", (0, -4.6, 1.8), (0, 0, 1.3), lens=50)
render(sc, os.path.join(out, "PISTONES_ref_tranquilo_vs_susto.png"))

# 4. Motor + turbo (plano general del set)
sc = base()
hm.setup_lighting((0, 0, 2.0))
eng = hm.build_engine("MOTOR", (-1.2, 0, 0))
hm.animate_engine(eng, 1, 1, lambda f: 35.0)
t = hm.build_turbo("TURBO", (3.6, -0.6, 0.6))
t["cuerpo"].rotation_euler.z = math.radians(-25)
hm.camera("CAM", (1.0, -10.5, 3.2), (0.6, 0, 2.2), lens=35)
sc.frame_set(1)
render(sc, os.path.join(out, "SET_motor_y_turbo.png"))
print("OK refs")
