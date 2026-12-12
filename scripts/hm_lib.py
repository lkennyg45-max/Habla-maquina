"""¡HABLA, MÁQUINA! — librería de producción para Blender (bpy 5.x).

Contiene los materiales, la iluminación, el set industrial y los modelos
DEFINITIVOS de los personajes. Todas las escenas importan este archivo, así
el Turbo y los Pistones son siempre el mismo modelo (regla de continuidad).
"""
import math
import bpy
import bmesh
from mathutils import Vector, Euler

# ---------------------------------------------------------------------------
# Paleta oficial (sRGB hex -> lineal)
# ---------------------------------------------------------------------------
PALETTE = {
    "negro": "#0B0C0E",
    "grafito": "#2A2D33",
    "acero": "#8E959E",
    "aluminio": "#C4C8CE",
    "naranja": "#FF6A13",
    "ambar": "#FFB020",
    "azul_frio": "#3FA9F5",
    "blanco_guante": "#F4F2EE",
    "cuero": "#4A2E1F",
}


def hex_lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    return sc


def link(obj, parent=None):
    if obj.name not in bpy.context.scene.collection.objects:
        try:
            bpy.context.scene.collection.objects.link(obj)
        except RuntimeError:
            pass
    if parent is not None:
        obj.parent = parent
    return obj


def mesh_obj(name, bm, mat=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    return link(ob, parent)


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.2
    e.location = loc
    return link(e, parent)


def add_bevel(ob, width=0.03, segments=3):
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    return m


def add_subsurf(ob, levels=2):
    m = ob.modifiers.new("subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    return m


def cyl(name, r, depth, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    ob = mesh_obj(name, bm, mat, parent)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel:
        add_bevel(ob, bevel, 3)
    return ob


def cone(name, r1, r2, depth, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=48):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    ob = mesh_obj(name, bm, mat, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def sphere(name, r, mat=None, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = mesh_obj(name, bm, mat, parent)
    ob.location = loc
    ob.scale = scale
    return ob


def hemisphere(name, r, mat=None, parent=None, loc=(0, 0, 0), seg=32):
    """Media esfera superior (z>=0) cerrada: se usa como párpado."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    kill = [v for v in bm.verts if v.co.z < -1e-4]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    edges = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.edgeloop_fill(bm, edges=edges)
    ob = mesh_obj(name, bm, mat, parent)
    ob.location = loc
    return ob


def torus(name, R, r, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=64, mseg=16, scale=(1, 1, 1)):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        verts.append(ring)
    for i in range(seg):
        for j in range(mseg):
            a = verts[i][j]
            b = verts[(i + 1) % seg][j]
            c = verts[(i + 1) % seg][(j + 1) % mseg]
            d = verts[i][(j + 1) % mseg]
            bm.faces.new((a, b, c, d))
    ob = mesh_obj(name, bm, mat, parent)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    return ob


def box(name, size, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    ob = mesh_obj(name, bm, mat, parent, smooth=False)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel:
        add_bevel(ob, bevel, 3)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def tube_curve(name, pts, radius, mat=None, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    ob = bpy.data.objects.new(name, cu)
    if mat:
        ob.data.materials.append(mat)
    return link(ob, parent)


# ---------------------------------------------------------------------------
# Materiales
# ---------------------------------------------------------------------------
def principled(name, color, metallic=0.0, rough=0.5, emission=None, estrength=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hex_lin(color) if isinstance(color, str) else color
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emission:
        b.inputs["Emission Color"].default_value = hex_lin(emission)
        b.inputs["Emission Strength"].default_value = estrength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    return m


def brushed(name, color, rough=0.28, scale=60.0, aniso_strength=0.25):
    """Metal con microrayado procedural (ruido estirado en la rugosidad)."""
    m = principled(name, color, metallic=1.0, rough=rough)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 0.04, scale)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - aniso_strength * rough
    mr.inputs["To Max"].default_value = rough + aniso_strength * rough
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def heat_iron(name):
    """Fundición de la carcasa de turbina con calor naranja en los bordes."""
    m = principled(name, PALETTE["grafito"], metallic=0.85, rough=0.55)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[0].position = 0.62
    ramp.color_ramp.elements[1].position = 0.97
    ramp.color_ramp.elements[1].color = hex_lin(PALETTE["naranja"])
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.45
    return m


_MATS = {}


def mats():
    if _MATS:
        return _MATS
    P = PALETTE
    _MATS.update({
        "aluminio": brushed("HM_aluminio", P["aluminio"], rough=0.24),
        "acero": brushed("HM_acero", P["acero"], rough=0.32),
        "piston": brushed("HM_piston_aluminio", "#CFC9BE", rough=0.3),
        "grafito": principled("HM_grafito", P["grafito"], metallic=0.6, rough=0.45),
        "negro": principled("HM_negro_goma", P["negro"], metallic=0.0, rough=0.6),
        "turbina": heat_iron("HM_fundicion_turbina"),
        "naranja": principled("HM_naranja_anodizado", P["naranja"], metallic=0.7, rough=0.25, coat=0.6),
        "ambar_lente": principled("HM_lente_ambar", P["ambar"], metallic=0.2, rough=0.04, coat=1.0,
                                  emission=P["ambar"], estrength=0.15),
        "cuero": principled("HM_cuero", P["cuero"], metallic=0.0, rough=0.7),
        "laton": principled("HM_laton_gafas", "#B5893B", metallic=1.0, rough=0.25),
        "guante": principled("HM_guante_blanco", P["blanco_guante"], metallic=0.0, rough=0.55, coat=0.15),
        "ojo": principled("HM_ojo_blanco", "#FBFBF8", metallic=0.0, rough=0.15, coat=1.0,
                          emission="#FFFFFF", estrength=0.08),
        "pupila": principled("HM_pupila", "#050505", metallic=0.0, rough=0.05, coat=1.0),
        "boca": principled("HM_boca", "#120806", metallic=0.0, rough=0.5),
        "lengua": principled("HM_lengua", "#C8443A", metallic=0.0, rough=0.4),
        "suelo": principled("HM_suelo", "#16181C", metallic=0.3, rough=0.35),
        "pared": principled("HM_pared", "#1C1F24", metallic=0.2, rough=0.7),
        "luz_naranja": principled("HM_tubo_naranja", "#000000", emission=P["naranja"], estrength=12.0),
        "luz_azul": principled("HM_tubo_azul", "#000000", emission=P["azul_frio"], estrength=8.0),
        "softbox": principled("HM_softbox", "#000000", emission="#FFF4E6", estrength=6.0),
        "hollin": principled("HM_hollin", "#0A0A0A", metallic=0.0, rough=0.95),
    })
    return _MATS


# ---------------------------------------------------------------------------
# Render, mundo, luces y set
# ---------------------------------------------------------------------------
def setup_render(sc, w=1920, h=1080, fps=24, samples=16, engine="BLENDER_EEVEE"):
    sc.render.engine = engine
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.film_transparent = False
    if engine == "BLENDER_EEVEE":
        ee = sc.eevee
        ee.taa_render_samples = samples
        for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True),
                          ("use_bloom", True), ("bloom_intensity", 0.03)):
            if hasattr(ee, attr):
                setattr(ee, attr, val)
    else:
        sc.cycles.device = "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"


def setup_world(sc):
    w = bpy.data.worlds.new("HM_world")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = hex_lin("#07080A")
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = hex_lin("#26323F")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.6


def area_light(name, loc, rot, energy, color, size=2.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = hex_lin(color)[:3]
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    return link(ob)


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_lighting(center=(0, 0, 1.2)):
    """Iluminación industrial cinematográfica: llave ámbar, contra azul, relleno bajo."""
    k = area_light("L_key_ambar", (-4.5, -5.5, 6.0), (0, 0, 0), 1400, "#FFD9A8", 3.0)
    look_at(k, center)
    r = area_light("L_rim_azul", (5.0, 4.5, 4.0), (0, 0, 0), 1600, "#7CC4FF", 2.5)
    look_at(r, center)
    f = area_light("L_fill", (2.0, -7.0, 1.2), (0, 0, 0), 220, "#FFFFFF", 5.0)
    look_at(f, center)
    t = area_light("L_top", (0, 0, 8.0), (0, 0, 0), 500, "#FFF1E0", 6.0)
    look_at(t, (0, 0, 0))


def build_set(width=40.0):
    """Taller oscuro: suelo reflectante, pared con tubos de luz naranja/azul, softboxes para reflejos."""
    M = mats()
    floor = box("SET_suelo", (width, width, 0.1), M["suelo"], loc=(0, 0, -0.05))
    wall = box("SET_pared", (width, 0.3, 14), M["pared"], loc=(0, 7.0, 6.95))
    for i, x in enumerate(range(-16, 17, 4)):
        box(f"SET_columna_{i}", (0.5, 0.5, 14), M["grafito"], loc=(x, 6.7, 6.95), bevel=0.02)
    # tubos de neón: naranja abajo, azul arriba
    box("SET_neon_naranja", (width, 0.08, 0.08), M["luz_naranja"], loc=(0, 6.5, 0.6))
    box("SET_neon_azul", (width, 0.08, 0.08), M["luz_azul"], loc=(0, 6.5, 5.5))
    # softboxes invisibles a cámara pero reflejadas en el metal
    for i, (x, z) in enumerate(((-6, 7), (6, 7), (0, 9))):
        sb = box(f"SET_softbox_{i}", (4, 0.05, 1.2), M["softbox"], loc=(x, -9, z))
        sb.visible_camera = False
    return floor


def camera(name, loc, target, lens=35, dof_dist=None, fstop=2.8):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    link(ob)
    look_at(ob, target)
    if dof_dist:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof_dist
        cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


# ---------------------------------------------------------------------------
# Piezas compartidas de los personajes
# ---------------------------------------------------------------------------
def build_eye(prefix, parent, loc, r, look_axis=-1):
    """Ojo cartoon: globo blanco + pupila (rig 'pupil' para mirar) + párpado superior (rig 'lid')."""
    M = mats()
    root = empty(f"{prefix}_root", loc, parent)
    sphere(f"{prefix}_globo", r, M["ojo"], root, scale=(1, 0.75, 1.1))
    pupil_rig = empty(f"{prefix}_pupil", (0, 0, 0), root)
    sphere(f"{prefix}_pupila", r * 0.45, M["pupila"], pupil_rig, loc=(0, -r * 0.66, 0), scale=(1, 0.35, 1.15))
    sphere(f"{prefix}_brillo", r * 0.12, M["ojo"], pupil_rig, loc=(r * 0.14, -r * 0.84, r * 0.2), scale=(1, 0.4, 1))
    lid_rig = empty(f"{prefix}_lid", (0, 0, 0), root)
    lid = hemisphere(f"{prefix}_parpado", r * 1.04, parent=lid_rig)
    lid.scale = (1.0, 0.8, 1.14)
    root["r"] = r
    return root, pupil_rig, lid_rig, lid


def set_lid(lid_rig, openness, frame=None):
    """openness 1 = abierto (párpado arriba), 0 = cerrado."""
    # el hemisferio cubre la mitad superior; girándolo en X hacia atrás se abre
    lid_rig.rotation_euler.x = math.radians(-95 * openness - 10) if openness > 0 else math.radians(85)
    lid_rig.rotation_euler.x = math.radians(85 - 180 * openness)
    if frame is not None:
        lid_rig.keyframe_insert("rotation_euler", index=0, frame=frame)


def set_look(pupil_rig, x, z, frame=None, eye_r=0.2):
    """Mueve la pupila (x: -1 izquierda … 1 derecha, z: -1 abajo … 1 arriba)."""
    pupil_rig.rotation_euler = (math.radians(-28 * z), 0, math.radians(32 * x))
    if frame is not None:
        pupil_rig.keyframe_insert("rotation_euler", frame=frame)


def build_glove(prefix, parent, white=True, scale=1.0):
    """Guante cartoon de 4 dedos (blanco para el Turbo, metal para los pistones)."""
    M = mats()
    mat = M["guante"] if white else M["acero"]
    root = empty(f"{prefix}_mano", (0, 0, 0), parent)
    root.scale = (scale,) * 3
    sphere(f"{prefix}_palma", 0.16, mat, root, scale=(1.0, 0.65, 1.1))
    fingers = []
    n = 3 if white else 3
    for i in range(n):
        a = math.radians(-30 + 30 * i)
        f = empty(f"{prefix}_dedo{i}_rig", (math.sin(a) * 0.1, 0, 0.14), root)
        f.rotation_euler = (0, a * 0.6, 0)
        cyl(f"{prefix}_dedo{i}", 0.05, 0.16, mat, f, loc=(0, 0, 0.08), seg=16)
        sphere(f"{prefix}_punta{i}", 0.05, mat, f, loc=(0, 0, 0.16), seg=16)
        fingers.append(f)
    th = empty(f"{prefix}_pulgar_rig", (0.12, -0.04, 0.02), root)
    th.rotation_euler = (0, math.radians(70), 0)
    cyl(f"{prefix}_pulgar", 0.05, 0.12, mat, th, loc=(0, 0, 0.06), seg=16)
    sphere(f"{prefix}_pulgar_punta", 0.05, mat, th, loc=(0, 0, 0.12), seg=16)
    if white:
        torus(f"{prefix}_puno", 0.15, 0.045, mat, root, loc=(0, 0, -0.14))
    return root, fingers, th


def build_arm(prefix, parent, shoulder_loc, side, upper=0.45, fore=0.42, r=0.055, white=True, glove_scale=1.0):
    """Brazo con jerarquía hombro → codo → muñeca (animable por rotaciones)."""
    M = mats()
    sh = empty(f"{prefix}_hombro", shoulder_loc, parent)
    sphere(f"{prefix}_hombro_bola", r * 1.5, M["grafito"], sh, seg=16)
    cyl(f"{prefix}_brazo", r, upper, M["acero"], sh, loc=(0, 0, -upper / 2), seg=16)
    el = empty(f"{prefix}_codo", (0, 0, -upper), sh)
    sphere(f"{prefix}_codo_bola", r * 1.25, M["grafito"], el, seg=16)
    cyl(f"{prefix}_antebrazo", r * 0.9, fore, M["acero"], el, loc=(0, 0, -fore / 2), seg=16)
    wr = empty(f"{prefix}_muneca", (0, 0, -fore), el)
    wr.rotation_euler = (math.radians(180), 0, 0)
    hand, fingers, th = build_glove(prefix, wr, white=white, scale=glove_scale)
    # pose de reposo: brazo ligeramente abierto
    sh.rotation_euler = (0, math.radians(-25 * side), 0)
    el.rotation_euler = (math.radians(-25), 0, 0)
    return {"hombro": sh, "codo": el, "muneca": wr, "mano": hand, "dedos": fingers, "pulgar": th}


def mouth_curve(name, pts, parent, thick=0.035):
    M = mats()
    ob = tube_curve(name, pts, thick, M["boca"], parent)
    return ob


# ---------------------------------------------------------------------------
# PERSONAJE 1 — EL TURBO (diseño definitivo v2)
# ---------------------------------------------------------------------------
def volute(name, mat, parent, rc0, rc1, r0, r1, start_deg=95, outlet_len=0.6, steps=96, ring=20,
           y=0.0, clockwise=True):
    """Caracol (voluta) real: tubo en espiral con sección creciente que termina en salida tangencial.
    Plano XZ (mirando a cámara en -Y). Devuelve (objeto, punto_salida, dirección_salida)."""
    bm = bmesh.new()
    rings = []
    sgn = -1 if clockwise else 1
    pts = []
    for i in range(steps + 1):
        u = i / steps
        phi = math.radians(start_deg) + sgn * 2 * math.pi * u * 0.97
        rc = rc0 + (rc1 - rc0) * u
        r = r0 + (r1 - r0) * (u ** 0.8)
        c = Vector((rc * math.cos(phi), y, rc * math.sin(phi)))
        radial = Vector((math.cos(phi), 0, math.sin(phi)))
        pts.append((c, radial, r))
    # salida tangencial
    c_end, rad_end, r_end = pts[-1]
    phi_end = math.atan2(rad_end.z, rad_end.x)
    tang = Vector((-math.sin(phi_end), 0, math.cos(phi_end))) * sgn
    n_out = 10
    for k in range(1, n_out + 1):
        c = c_end + tang * (outlet_len * k / n_out)
        pts.append((c, Vector((tang.z, 0, -tang.x)) * -sgn if False else rad_end, r_end))
    for c, radial, r in pts:
        rv = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            p = c + radial * (r * math.cos(b)) + Vector((0, 1, 0)) * (r * math.sin(b))
            rv.append(bm.verts.new(p))
        rings.append(rv)
    for a, b in zip(rings, rings[1:]):
        for j in range(ring):
            bm.faces.new((a[j], a[(j + 1) % ring], b[(j + 1) % ring], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    ob = mesh_obj(name, bm, mat, parent)
    return ob, pts[-1][0], tang


def build_turbo(name="TURBO", loc=(0, 0, 0)):
    """Turbo antropomórfico v2 — silueta real de turbocompresor.

    Frente (hacia cámara, -Y): carcasa de COMPRESOR de aluminio con caracol en espiral,
      salida tangencial con brida naranja y BOCA DE ADMISIÓN (= su boca) con la rueda de
      compresor girando dentro. Ojos y gafas encima de la boca.
    Centro: carcasa central (grafito) con toma de aceite.
    Atrás: carcasa de TURBINA (fundición al rojo) con su propio caracol, brida de entrada de
      escape y salida de escape; ACTUADOR DE WASTEGATE (bote dorado con varilla) en el lateral.
    Rueda de compresor: rotation_euler.z del rig 'rueda' (eje = eje del turbo).
    """
    M = mats()
    root = empty(name, loc)
    body = empty(f"{name}_cuerpo", (0, 0, 1.45), root)

    # --- Carcasa de compresor -------------------------------------------------
    vol, out_p, out_d = volute(f"{name}_caracol_compresor", M["aluminio"], body,
                               rc0=0.74, rc1=0.86, r0=0.13, r1=0.34, start_deg=100, outlet_len=0.55)
    add_subsurf(vol, 1)
    # tapa frontal (cono hacia la boca) y placa trasera
    cone(f"{name}_tapa_compresor", 0.82, 0.5, 0.36, M["aluminio"], body, loc=(0, -0.17, 0),
         rot=(math.radians(90), 0, 0), seg=72)
    cyl(f"{name}_placa_trasera", 0.84, 0.16, M["aluminio"], body, loc=(0, 0.16, 0),
        rot=(math.radians(90), 0, 0), seg=72, bevel=0.03)
    # salida tangencial: brida naranja
    fl_rot = Vector((0, 0, 1)).rotation_difference(out_d).to_euler()
    flange = torus(f"{name}_brida_salida", 0.36, 0.06, M["naranja"], body, loc=out_p, rot=fl_rot)
    # boca de admisión (= boca del personaje)
    mouth = empty(f"{name}_boca_admision", (0, -0.35, -0.12), body)
    cyl(f"{name}_admision_tubo", 0.44, 0.26, M["aluminio"], mouth, loc=(0, -0.1, 0),
        rot=(math.radians(90), 0, 0), seg=72, bevel=0.03)
    lip = torus(f"{name}_admision_labio", 0.44, 0.07, M["naranja"], mouth, loc=(0, -0.24, 0),
                rot=(math.radians(90), 0, 0))
    cyl(f"{name}_admision_garganta", 0.4, 0.02, M["grafito"], mouth, loc=(0, 0.12, 0),
        rot=(math.radians(90), 0, 0))
    # rueda de compresor: eje local Z -> -Y (hacia cámara)
    axis = empty(f"{name}_eje_compresor", (0, -0.02, 0), mouth)
    axis.rotation_euler = (math.radians(90), 0, 0)
    wheel = empty(f"{name}_rueda_compresor", (0, 0, 0), axis)
    cone(f"{name}_rueda_buje", 0.2, 0.06, 0.34, M["aluminio"], wheel, loc=(0, 0, 0.12), seg=32)
    for i in range(12):
        a = 2 * math.pi * i / 12
        full = i % 2 == 0
        h = 0.3 if full else 0.18
        box(f"{name}_alabe{i}", (0.34, 0.03, h), M["aluminio"], wheel,
            loc=(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.02 + h / 2), rot=(math.radians(55), 0, a))
    cyl(f"{name}_tuerca", 0.055, 0.1, M["naranja"], wheel, loc=(0, 0, 0.33), seg=6)
    # corona de pernos de la tapa
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        cyl(f"{name}_perno{i}", 0.04, 0.05, M["acero"], body,
            loc=(math.cos(a) * 0.7, -0.08, math.sin(a) * 0.7), rot=(math.radians(90), 0, 0), seg=6)

    # --- Carcasa central -------------------------------------------------------
    cyl(f"{name}_carcasa_central", 0.4, 0.5, M["grafito"], body, loc=(0, 0.5, 0), rot=(math.radians(90), 0, 0),
        seg=48, bevel=0.04)
    cyl(f"{name}_toma_aceite", 0.07, 0.25, M["acero"], body, loc=(0, 0.5, 0.48), seg=12)
    box(f"{name}_insignia", (0.26, 0.04, 0.12), M["naranja"], body, loc=(0, 0.5, -0.4), bevel=0.02)
    tube_curve(f"{name}_tubo_aceite", [(0, 0.5, 0.6), (0.3, 0.55, 0.85), (0.75, 0.7, 0.6), (0.9, 0.8, 0.1)],
               0.04, M["grafito"], body)

    # --- Carcasa de turbina (atrás) ---------------------------------------------
    tvol, t_out, t_dir = volute(f"{name}_caracol_turbina", M["turbina"], body, rc0=0.56, rc1=0.66, r0=0.12,
                                r1=0.28, start_deg=-80, outlet_len=0.35, y=1.0, clockwise=False)
    add_subsurf(tvol, 1)
    cyl(f"{name}_turbina_cuerpo", 0.64, 0.42, M["turbina"], body, loc=(0, 1.0, 0), rot=(math.radians(90), 0, 0),
        seg=64, bevel=0.06)
    # brida de entrada de escape (rectangular, al rojo)
    box(f"{name}_brida_escape", (0.62, 0.48, 0.1), M["turbina"], body, loc=t_out + Vector((0, 0, 0)),
        rot=Vector((0, 0, 1)).rotation_difference(t_dir).to_euler(), bevel=0.02)
    # salida de escape (downpipe) hacia atrás
    cyl(f"{name}_salida_escape", 0.32, 0.4, M["turbina"], body, loc=(0, 1.38, 0), rot=(math.radians(90), 0, 0), seg=48)
    torus(f"{name}_salida_escape_aro", 0.33, 0.04, M["acero"], body, loc=(0, 1.58, 0), rot=(math.radians(90), 0, 0))

    # --- Actuador de wastegate (lateral) ----------------------------------------
    act = empty(f"{name}_actuador_wastegate", (-1.0, 0.35, -0.55), body)
    cyl(f"{name}_actuador_bote", 0.2, 0.2, M["laton"], act, rot=(0, math.radians(90), 0), seg=40, bevel=0.03)
    cyl(f"{name}_actuador_tapa", 0.2, 0.06, M["negro"], act, loc=(-0.11, 0, 0), rot=(0, math.radians(90), 0), seg=40)
    cyl(f"{name}_actuador_varilla", 0.025, 0.65, M["acero"], act, loc=(0.12, 0.38, 0.05),
        rot=(math.radians(90), 0, math.radians(-18)), seg=12)
    box(f"{name}_actuador_soporte", (0.05, 0.3, 0.3), M["grafito"], act, loc=(0.16, -0.1, 0.12), bevel=0.01)

    # --- Cara ----------------------------------------------------------------------
    face = empty(f"{name}_cara", (0, -0.2, 0.0), body)
    eyes = {}
    for side, x in (("L", 0.27), ("R", -0.27)):
        er, pr, lr, lid = build_eye(f"{name}_ojo{side}", face, (x, -0.06, 0.5), 0.19)
        lid.data.materials.append(M["aluminio"])
        eyes[side] = {"root": er, "pupil": pr, "lid": lr}
        set_lid(lr, 0.78)
    brows = {}
    for side, x, tilt in (("L", 0.27, -12), ("R", -0.27, 18)):
        brows[side] = box(f"{name}_ceja{side}", (0.28, 0.06, 0.07), M["grafito"], face, loc=(x, -0.2, 0.74),
                          rot=(0, math.radians(tilt), 0), bevel=0.02)
    # sonrisa pícara: pliegues en las comisuras de la boca de admisión (asimétricos)
    smile = empty(f"{name}_boca_sonrisa", (0, 0, 0), face)
    mouth_curve(f"{name}_pliegueL", [(0.5, -0.12, 0.02), (0.6, -0.1, -0.1), (0.58, -0.08, -0.25)], smile, 0.026)
    mouth_curve(f"{name}_pliegueR", [(-0.48, -0.12, -0.12), (-0.54, -0.1, -0.2), (-0.5, -0.08, -0.3)], smile, 0.022)
    grin = empty(f"{name}_boca_risa", (0, 0, 0), face)
    mouth_curve(f"{name}_risaL", [(0.48, -0.12, 0.12), (0.64, -0.1, -0.05), (0.6, -0.08, -0.3)], grin, 0.032)
    mouth_curve(f"{name}_risaR", [(-0.48, -0.12, 0.12), (-0.64, -0.1, -0.05), (-0.6, -0.08, -0.3)], grin, 0.032)
    # "dientes": brillo naranja intenso del labio al reír (rig de compatibilidad)
    teeth = torus(f"{name}_dientes", 0.45, 0.025, M["luz_naranja"], mouth, loc=(0, -0.27, 0),
                  rot=(math.radians(90), 0, 0))
    for ob in (teeth,) + tuple(grin.children):
        ob.hide_render = True
        ob.hide_viewport = True

    # --- Gafas de aviador -------------------------------------------------------
    gog = empty(f"{name}_gafas", (0, 0, 0), body)
    torus(f"{name}_correa", 1.0, 0.07, M["cuero"], gog, loc=(0, 0.22, 0.5), scale=(1.2, 0.6, 1.0), mseg=12)
    for side, x in (("L", 0.27), ("R", -0.27)):
        torus(f"{name}_aro{side}", 0.2, 0.05, M["laton"], gog, loc=(x, -0.5, 0.5), rot=(math.radians(90), 0, 0))
        sphere(f"{name}_lente{side}", 0.19, M["ambar_lente"], gog, loc=(x, -0.49, 0.5), scale=(1, 0.3, 1))
    box(f"{name}_puente", (0.16, 0.06, 0.06), M["laton"], gog, loc=(0, -0.51, 0.5), bevel=0.02)
    set_goggles(gog, up=True)

    # --- Brazos -----------------------------------------------------------------
    arms = {}
    arms["L"] = build_arm(f"{name}_brazoL", body, (1.12, 0.05, -0.2), side=1, white=True)
    arms["R"] = build_arm(f"{name}_brazoR", body, (-1.12, 0.05, -0.2), side=-1, white=True)
    for side in ("L", "R"):
        arms[side]["hombro"].rotation_euler = (0, math.radians(-35 if side == "L" else 35), 0)
        arms[side]["codo"].rotation_euler = (math.radians(-40), 0, 0)

    return {"root": root, "cuerpo": body, "rueda": wheel, "gafas": gog, "ojos": eyes, "cejas": brows,
            "boca_sonrisa": smile, "boca_risa": grin, "dientes": teeth, "brazos": arms, "cara": face}


def set_goggles(gog, up=True, frame=None):
    """Gafas arriba (sobre el caracol, 'frente') o abajo (sobre los ojos)."""
    gog.rotation_euler.x = math.radians(-25) if up else 0.0
    gog.location.z = 0.25 if up else 0.0
    gog.location.y = 0.1 if up else 0.0
    if frame is not None:
        gog.keyframe_insert("rotation_euler", index=0, frame=frame)
        gog.keyframe_insert("location", frame=frame)



def show(ob, visible, frame=None):
    """Muestra/oculta un objeto y toda su jerarquía (con keyframe si se da frame)."""
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = not visible
        o.hide_viewport = not visible
        if frame is not None:
            o.keyframe_insert("hide_render", frame=frame)
            o.keyframe_insert("hide_viewport", frame=frame)


# ---------------------------------------------------------------------------
# PERSONAJE 2 — LOS PISTONES (diseño definitivo v1)
# ---------------------------------------------------------------------------
PISTON_R = 0.45
PISTON_H = 0.95


def build_piston(name="PISTON", loc=(0, 0, 0), with_rod=True, rod_len=1.1):
    """Pistón antropomórfico realista: corona, 3 segmentos (2 compresión + 1 aceite),
    falda, bulón (de donde salen los brazos), biela.
    Origen del rig = centro del bulón (punto que sigue la cinemática real)."""
    M = mats()
    root = empty(name, loc)
    body = empty(f"{name}_cuerpo", (0, 0, 0), root)
    R, H = PISTON_R, PISTON_H
    # cuerpo: el bulón está a 0.35 H desde abajo
    zc = H * 0.15
    b = cyl(f"{name}_cuerpo_metal", R, H, M["piston"], body, loc=(0, 0, zc), seg=64)
    add_bevel(b, 0.035, 3)
    # corona ligeramente abombada
    crown = sphere(f"{name}_corona", R * 0.98, M["piston"], body, loc=(0, 0, zc + H / 2 - 0.02), scale=(1, 1, 0.12))
    # ranuras de segmentos
    for i, dz in enumerate((0.08, 0.17, 0.27)):
        torus(f"{name}_segmento{i}", R + 0.002, 0.018 if i < 2 else 0.024, M["grafito"], body,
              loc=(0, 0, zc + H / 2 - dz), mseg=8)
    # bulón visible a los lados
    for side, x in (("L", 1), ("R", -1)):
        cyl(f"{name}_bulon{side}", 0.11, 0.04, M["acero"], body, loc=(x * (R + 0.005), 0, 0),
            rot=(0, math.radians(90), 0), seg=24)
    # cara en la falda
    face = empty(f"{name}_cara", (0, -R + 0.03, 0.02), body)
    eyes = {}
    for side, x in (("L", 0.15), ("R", -0.15)):
        er, pr, lr, lid = build_eye(f"{name}_ojo{side}", face, (x, -0.02, 0.17), 0.14)
        lid.data.materials.append(M["piston"])
        eyes[side] = {"root": er, "pupil": pr, "lid": lr}
        set_lid(lr, 0.5)  # tranquilo/somnoliento
    brows = {}
    for side, x in (("L", 0.15), ("R", -0.15)):
        brows[side] = box(f"{name}_ceja{side}", (0.17, 0.04, 0.04), M["grafito"], face, loc=(x, -0.07, 0.36), bevel=0.012)
    mouths = {
        "tranquila": mouth_curve(f"{name}_boca_tranquila",
                                 [(-0.1, -0.05, -0.05), (-0.03, -0.07, -0.09), (0.03, -0.07, -0.09), (0.1, -0.05, -0.05)],
                                 face, 0.022),
    }
    # boca de susto: elipse abierta con lengua
    scared = empty(f"{name}_boca_susto", (0, -0.06, -0.1), face)
    sphere(f"{name}_boca_susto_hueco", 0.09, M["boca"], scared, scale=(0.9, 0.35, 1.25))
    sphere(f"{name}_boca_susto_lengua", 0.05, M["lengua"], scared, loc=(0, -0.02, -0.06), scale=(1.1, 0.4, 0.6))
    mouths["susto"] = scared
    for ob in scared.children:
        ob.hide_render = True
        ob.hide_viewport = True
    # brazos pequeños desde el bulón
    arms = {}
    arms["L"] = build_arm(f"{name}_brazoL", body, (R + 0.04, 0, 0.0), side=1, upper=0.22, fore=0.2, r=0.035,
                          white=False, glove_scale=0.55)
    arms["R"] = build_arm(f"{name}_brazoR", body, (-R - 0.04, 0, 0.0), side=-1, upper=0.22, fore=0.2, r=0.035,
                          white=False, glove_scale=0.55)
    for side in ("L", "R"):
        arms[side]["hombro"].rotation_euler = (0, math.radians(-30 if side == "L" else 30), 0)
    rod = None
    if with_rod:
        rod = empty(f"{name}_biela", (0, 0, 0), root)
        box(f"{name}_biela_cuerpo", (0.12, 0.08, rod_len), M["acero"], rod, loc=(0, 0, -rod_len / 2), bevel=0.02)
        cyl(f"{name}_biela_pie", 0.12, 0.14, M["acero"], rod, rot=(0, math.radians(90), 0), seg=24)
        cyl(f"{name}_biela_cabeza", 0.18, 0.16, M["acero"], rod, loc=(0, 0, -rod_len), rot=(0, math.radians(90), 0), seg=32)
    return {"root": root, "cuerpo": body, "ojos": eyes, "cejas": brows, "bocas": mouths, "brazos": arms,
            "biela": rod, "cara": face}


def piston_mouth(rig, state, frame):
    """Cambia la boca del pistón ('tranquila' / 'susto') en un frame."""
    calm = rig["bocas"]["tranquila"]
    scared = rig["bocas"]["susto"]
    show(calm, state == "tranquila", frame)
    for ob in scared.children:
        show(ob, state == "susto", frame)


# ---------------------------------------------------------------------------
# MOTOR EN CORTE (4 cilindros en línea) con cinemática real biela-manivela
# ---------------------------------------------------------------------------
CRANK_R = 0.32
ROD_L = 1.15
BORE_SPACING = 1.3
CRANK_Z = 0.9
FIRING_PHASE = [0.0, 180.0, 180.0, 0.0]  # 1-4 juntos, 2-3 opuestos (orden 1-3-4-2)


def piston_kinematics(theta_deg):
    """Devuelve (altura del bulón sobre el cigüeñal, ángulo de biela en rad)."""
    t = math.radians(theta_deg)
    s = CRANK_R * math.sin(t)
    y = CRANK_R * math.cos(t) + math.sqrt(ROD_L ** 2 - s ** 2)
    beta = math.asin(s / ROD_L)
    return y, beta, s


def build_engine(name="MOTOR", loc=(0, 0, 0), n=4):
    """Bloque en corte frontal: se ven las camisas, culata con tapa naranja, cigüeñal y 4 pistones."""
    M = mats()
    root = empty(name, loc)
    pistons = []
    x0 = -BORE_SPACING * (n - 1) / 2
    zc = PISTON_H * 0.15
    deck = CRANK_Z + CRANK_R + ROD_L + zc + PISTON_H / 2 + 0.06  # cara superior del bloque (PMS + holgura)
    bdc_bottom = CRANK_Z + (ROD_L - CRANK_R) + zc - PISTON_H / 2
    sleeve_len = deck - bdc_bottom + 0.1
    sleeve_mid = deck - sleeve_len / 2
    for i in range(n):
        x = x0 + i * BORE_SPACING
        # camisa (media caña trasera) para ver el pistón dentro
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=PISTON_R + 0.03, radius2=PISTON_R + 0.03, depth=sleeve_len)
        kill = [v for v in bm.verts if v.co.y < -0.01]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        sleeve = mesh_obj(f"{name}_camisa{i}", bm, M["acero"], root)
        sleeve.location = (x, 0, sleeve_mid)
        sl = sleeve.modifiers.new("solid", "SOLIDIFY")
        sl.thickness = 0.04
        p = build_piston(f"{name}_PISTON{i + 1}", (x, 0, 0), with_rod=True, rod_len=ROD_L)
        p["root"].parent = root
        p["x"] = x
        pistons.append(p)
    # paredes del bloque entre cilindros (corte)
    for i in range(n + 1):
        x = x0 - BORE_SPACING / 2 + i * BORE_SPACING
        box(f"{name}_tabique{i}", (0.18, 1.0, sleeve_len), M["grafito"], root, loc=(x, 0.2, sleeve_mid), bevel=0.02)
    box(f"{name}_fondo", (BORE_SPACING * n + 0.2, 0.2, sleeve_len), M["grafito"], root, loc=(0, 0.62, sleeve_mid))
    # cárter
    box(f"{name}_carter", (BORE_SPACING * n + 0.3, 1.2, 0.5), M["grafito"], root, loc=(0, 0.25, 0.25), bevel=0.05)
    # culata y tapa de balancines naranja
    box(f"{name}_culata", (BORE_SPACING * n + 0.3, 1.25, 0.5), M["grafito"], root, loc=(0, 0.15, deck + 0.25), bevel=0.04)
    box(f"{name}_tapa", (BORE_SPACING * n, 1.0, 0.3), M["naranja"], root, loc=(0, 0.15, deck + 0.65), bevel=0.08)
    # cigüeñal
    crank = empty(f"{name}_cigueñal", (0, 0, CRANK_Z), root)
    cyl(f"{name}_cig_eje", 0.12, BORE_SPACING * n + 0.6, M["acero"], crank, rot=(0, math.radians(90), 0))
    for i in range(n):
        x = x0 + i * BORE_SPACING
        ph = math.radians(FIRING_PHASE[i])
        for dx in (-0.2, 0.2):
            pass
        cyl(f"{name}_cig_munequilla{i}", 0.13, 0.42, M["acero"], crank,
            loc=(x, -math.sin(ph) * CRANK_R, math.cos(ph) * CRANK_R), rot=(0, math.radians(90), 0), seg=24)
        for dx in (-0.25, 0.25):
            box(f"{name}_cig_brazo{i}_{dx}", (0.08, 0.34, CRANK_R + 0.34), M["acero"], crank,
                loc=(x + dx, -math.sin(ph) * CRANK_R / 2, math.cos(ph) * CRANK_R / 2),
                rot=(ph, 0, 0), bevel=0.02)
    return {"root": root, "pistones": pistons, "cigueñal": crank, "deck": deck}


def animate_engine(engine, f_start, f_end, angle_fn):
    """Keyframes por frame: angle_fn(frame) -> ángulo del cigüeñal en grados."""
    for f in range(f_start, f_end + 1):
        a = angle_fn(f)
        cr = engine["cigueñal"]
        cr.rotation_euler.x = math.radians(a)
        cr.keyframe_insert("rotation_euler", index=0, frame=f)
        for i, p in enumerate(engine["pistones"]):
            th = a + FIRING_PHASE[i]
            y, beta, s = piston_kinematics(th)
            p["cuerpo"].location.z = CRANK_Z + y
            p["cuerpo"].keyframe_insert("location", index=2, frame=f)
            rod = p["biela"]
            rod.location = (0, 0, CRANK_Z + y)
            rod.rotation_euler.x = -beta
            rod.keyframe_insert("location", frame=f)
            rod.keyframe_insert("rotation_euler", index=0, frame=f)


# ---------------------------------------------------------------------------
# TURBO TÉCNICO EN CORTE (vista "rayos X") — para explicaciones (escenas 03 y 05)
# Eje del turbo = X. Turbina a la izquierda (x<0), compresor a la derecha (x>0).
# ---------------------------------------------------------------------------
T_X = -1.0      # centro de la rueda de turbina
C_X = 1.0       # centro de la rueda de compresor


def ghost(name, color, alpha=0.22, metallic=0.3, rough=0.25, emission=None, estrength=0.0):
    return principled(name, color, metallic=metallic, rough=rough, alpha=alpha,
                      emission=emission, estrength=estrength)


def text_label(name, body, loc, size=0.22, color="#FFFFFF", parent=None, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.extrude = 0.01
    m = principled(f"{name}_mat", color, emission=color, estrength=3.0)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(m)
    ob.location = loc
    ob.rotation_euler = rot
    return link(ob, parent)


def radial_wheel(name, parent, r_hub, r_tip, axial, n, mat, pitch=30, cone_tip=None, direction=1):
    """Rueda de álabes con eje local X (turbina o compresor)."""
    w = empty(name, (0, 0, 0), parent)
    if cone_tip:
        cone(f"{name}_buje", r_hub, cone_tip, axial * 1.1, mat, w, rot=(0, math.radians(90 * direction), 0), seg=32)
    else:
        cyl(f"{name}_buje", r_hub, axial, mat, w, rot=(0, math.radians(90), 0), seg=32)
    for i in range(n):
        a = 2 * math.pi * i / n
        L = r_tip - r_hub * 0.6
        rc = r_hub * 0.6 + L / 2
        bl = box(f"{name}_alabe{i}", (axial * 0.9, 0.025, L), mat, w, loc=(0, math.cos(a) * rc, math.sin(a) * rc))
        bl.rotation_mode = "ZYX"
        bl.rotation_euler = (a - math.pi / 2, 0, math.radians(pitch))
    return w


def build_turbo_tecnico(name="TT", loc=(0, 0, 1.8), with_wastegate=False):
    M = mats()
    root = empty(name, loc)
    g_turb = ghost(f"{name}_g_turbina", "#3A2A22", alpha=0.25, emission=PALETTE["naranja"], estrength=0.25)
    g_comp = ghost(f"{name}_g_compresor", "#B8C4D0", alpha=0.18)
    g_cent = ghost(f"{name}_g_central", PALETTE["grafito"], alpha=0.35)
    # carcasas (caracoles con eje X: se construyen con eje Y y se giran 90° en Z)
    tpiv = empty(f"{name}_piv_turbina", (T_X, 0, 0), root)
    tpiv.rotation_euler = (0, 0, math.radians(90))
    volute(f"{name}_caracol_turbina", g_turb, tpiv, rc0=0.62, rc1=0.72, r0=0.13, r1=0.3, start_deg=-70,
           outlet_len=0.5, clockwise=False)
    cpiv = empty(f"{name}_piv_compresor", (C_X, 0, 0), root)
    cpiv.rotation_euler = (0, 0, math.radians(90))
    volute(f"{name}_caracol_compresor", g_comp, cpiv, rc0=0.75, rc1=0.88, r0=0.14, r1=0.34, start_deg=100,
           outlet_len=0.6)
    cyl(f"{name}_carcasa_central", 0.36, 1.2, g_cent, root, rot=(0, math.radians(90), 0), seg=48)
    cyl(f"{name}_admision", 0.44, 0.8, g_comp, root, loc=(C_X + 0.65, 0, 0), rot=(0, math.radians(90), 0), seg=48)
    cyl(f"{name}_downpipe", 0.36, 1.1, g_turb, root, loc=(T_X - 0.75, 0, 0), rot=(0, math.radians(90), 0), seg=48)
    # rotor: eje común + ruedas
    rotor = empty(f"{name}_rotor", (0, 0, 0), root)
    cyl(f"{name}_eje", 0.05, abs(C_X - T_X) + 0.2, M["acero"], rotor, rot=(0, math.radians(90), 0), seg=16)
    bronze = principled(f"{name}_bronce", "#B07A3A", metallic=1.0, rough=0.3)
    for x in (-0.35, 0.35):
        torus(f"{name}_cojinete{x}", 0.08, 0.035, bronze, root, loc=(x, 0, 0), rot=(0, math.radians(90), 0), mseg=10)
    tw = radial_wheel(f"{name}_rueda_turbina", rotor, 0.14, 0.5, 0.3, 11,
                      principled(f"{name}_inconel", "#6E6258", metallic=1.0, rough=0.35), pitch=-25)
    tw.location.x = T_X
    cw = radial_wheel(f"{name}_rueda_compresor", rotor, 0.2, 0.58, 0.34, 12, M["aluminio"], pitch=32,
                      cone_tip=0.06, direction=1)
    cw.location.x = C_X
    parts = {"root": root, "rotor": rotor}
    if with_wastegate:
        # válvula wastegate: compuerta en la carcasa de turbina que comunica la entrada con el downpipe
        wg = empty(f"{name}_wastegate_bisagra", (T_X - 0.45, 0.0, -0.55), root)
        flap = empty(f"{name}_wastegate_compuerta", (0, 0, 0), wg)
        cyl(f"{name}_wastegate_disco", 0.15, 0.04, M["naranja"], flap, loc=(0.15, 0, 0.0), seg=32)
        cyl(f"{name}_wastegate_eje", 0.03, 0.3, M["acero"], wg, rot=(math.radians(90), 0, 0), seg=12)
        act = empty(f"{name}_actuador", (T_X + 0.55, -0.15, -0.55), root)
        cyl(f"{name}_actuador_bote", 0.22, 0.22, M["laton"], act, rot=(0, math.radians(90), 0), seg=40, bevel=0.03)
        rod = cyl(f"{name}_actuador_varilla", 0.025, 0.9, M["acero"], act, loc=(-0.5, 0, 0.0),
                  rot=(0, math.radians(90), 0), seg=8)
        # conducto de bypass (gases que NO pasan por la turbina)
        tube_curve(f"{name}_bypass", [(T_X, 0, -1.5), (T_X - 0.3, 0, -1.0), (T_X - 0.45, 0, -0.55), (T_X - 0.9, 0, -0.3),
                                       (T_X - 1.2, 0, -0.05)], 0.12, g_turb, root)
        parts.update({"wg_compuerta": flap, "wg_varilla": rod, "actuador": act})
    # entrada de escape (desde el colector, por abajo) y salida de aire comprimido (arriba)
    tube_curve(f"{name}_colector", [(T_X, 0, -2.4), (T_X, 0, -1.6), (T_X, 0.05, -0.95)], 0.2, g_turb, root)
    tube_curve(f"{name}_salida_aire", [(C_X, 0.0, 0.95), (C_X, 0, 1.6), (C_X + 0.4, 0, 2.2)], 0.22, g_comp, root)
    return parts
