"""Blender sahnesi: hediye kutusu açılır, telefon dönerek yükselir.
blender -b --python sahne.py -- <cikti_klasoru> [kare | ilk son]"""
import bpy, bmesh, math, random, sys
from pathlib import Path
from mathutils import Vector
arg = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(arg[0]); TEK = int(arg[1]) if len(arg) == 2 else None
HERE = Path(bpy.data.filepath).parent if bpy.data.filepath else Path(__file__).parent
HERE = Path("/home/user/Yeni.-Al-malar-/reklam/kreatif/02-blender-hediye")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, 165
e = sc.eevee
e.taa_render_samples = 16; e.use_bloom = True; e.bloom_intensity = 0.08; e.bloom_threshold = 0.9
e.use_ssr = True; e.use_gtao = True; e.use_soft_shadows = True
try:
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
except Exception: pass
w = bpy.data.worlds.new("dunya"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.002, 0.006, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def mat(ad, renk, metal=0.0, puruz=0.4, isik=None, guc=0.0, kaplama=0.0):
    m = bpy.data.materials.new(ad); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*renk, 1)
    p.inputs["Metallic"].default_value = metal; p.inputs["Roughness"].default_value = puruz
    if kaplama: p.inputs["Coat Weight"].default_value = kaplama
    if isik:
        p.inputs["Emission Color"].default_value = (*isik, 1); p.inputs["Emission Strength"].default_value = guc
    return m

def kutu(ad, olcu, yer, m, pah=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=yer); o = bpy.context.object
    o.name = ad; o.scale = olcu; bpy.ops.object.transform_apply(scale=True)
    if pah:
        b = o.modifiers.new("pah", "BEVEL"); b.width = pah; b.segments = 6
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

KIRMIZI = mat("kirmizi", (0.55, 0.01, 0.03), puruz=0.25, kaplama=0.6)
ALTIN = mat("altin", (1.0, 0.68, 0.25), metal=1.0, puruz=0.22)
GOVDE = mat("govde", (0.08, 0.08, 0.09), metal=0.9, puruz=0.28)
CAM = mat("cam", (0.01, 0.01, 0.015), metal=0.2, puruz=0.05, kaplama=1.0)
ZEMIN = mat("zemin", (0.12, 0.01, 0.02), puruz=0.18)

# zemin
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.7)); bpy.context.object.data.materials.append(ZEMIN)

# hediye kutusu (üstü açık)
govde = kutu("kutu", (1.6, 1.6, 1.3), (0, 0, -0.05), KIRMIZI)
bm = bmesh.new(); bm.from_mesh(govde.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
bm.to_mesh(govde.data); bm.free()
s = govde.modifiers.new("kalinlik", "SOLIDIFY"); s.thickness = 0.04
kutu("serit1", (0.24, 1.62, 1.31), (0, 0, -0.05), ALTIN)
kutu("serit2", (1.62, 0.24, 1.31), (0, 0, -0.05), ALTIN)
# kapak
kapak = kutu("kapak", (1.72, 1.72, 0.26), (0, 0, 0.72), KIRMIZI, 0.02)
for olc in [(0.25, 1.74, 0.27), (1.74, 0.25, 0.27)]:
    p = kutu("kserit", olc, (0, 0, 0.72), ALTIN); p.parent = kapak; p.matrix_parent_inverse = kapak.matrix_world.inverted()
for aci in (35, -35):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.06, location=(0.2 * (1 if aci > 0 else -1), 0, 0.98),
                                     rotation=(math.radians(90), math.radians(aci), 0))
    f = bpy.context.object; f.data.materials.append(ALTIN); bpy.ops.object.shade_smooth()
    f.parent = kapak; f.matrix_parent_inverse = kapak.matrix_world.inverted()

# telefon: ekran -Y yönünde (kameraya bakar)
tel = bpy.data.objects.new("telefon", None); bpy.context.collection.objects.link(tel)
TW, TH, TD = 0.92, 1.92, 0.09
g = kutu("tgovde", (TW, TD, TH), (0, 0, 0), GOVDE, 0.1); g.parent = tel
ekr_img = bpy.data.images.load(str(HERE / "ekran.png"))
EKRAN = bpy.data.materials.new("ekran"); EKRAN.use_nodes = True; EKRAN.blend_method = "CLIP"
nt = EKRAN.node_tree; p = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = ekr_img
nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"]); p.inputs["Emission Strength"].default_value = 1.6
p.inputs["Roughness"].default_value = 0.08
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -TD / 2 - 0.003, 0), rotation=(math.radians(90), 0, 0))
ek = bpy.context.object; ek.scale = (TW - 0.05, TH - 0.05, 1); ek.data.materials.append(EKRAN); ek.parent = tel
# arka kamera adası + 3 lens
ada = kutu("ada", (0.42, 0.05, 0.42), (-0.2, TD / 2 + 0.02, 0.68), GOVDE, 0.08); ada.parent = tel
for (lx, lz) in [(-0.3, 0.78), (-0.1, 0.68), (-0.3, 0.58)]:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.06, location=(lx, TD / 2 + 0.05, lz), rotation=(math.radians(90), 0, 0))
    l = bpy.context.object; l.data.materials.append(CAM); bpy.ops.object.shade_smooth(); l.parent = tel
    bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.012, location=(lx, TD / 2 + 0.08, lz), rotation=(math.radians(90), 0, 0))
    h = bpy.context.object; h.data.materials.append(ALTIN); h.parent = tel

# arka plan ışık topları (bokeh)
for i in range(46):
    r = random.choice([(1, 0.7, 0.3), (1, 0.85, 0.6), (1, 0.2, 0.2), (1, 1, 1)])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.07, 0.18),
        location=(random.uniform(-6, 6), random.uniform(7, 14), random.uniform(-0.5, 7)))
    bpy.context.object.data.materials.append(mat(f"b{i}", r, isik=r, guc=random.uniform(6, 14)))

# düşen altın parıltılar
bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1, location=(0, 0, -50)); pa = bpy.context.object
pa.data.materials.append(mat("parilti", (1, 0.75, 0.3), metal=1, isik=(1, 0.7, 0.3), guc=8))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.5, 6.2)); em = bpy.context.object; em.scale = (5, 3, 1)
ps = em.modifiers.new("p", "PARTICLE_SYSTEM").particle_system.settings
ps.count = 260; ps.frame_start = 42; ps.frame_end = 165; ps.lifetime = 200
ps.render_type = "OBJECT"; ps.instance_object = pa; ps.particle_size = 0.025; ps.size_random = 0.6
ps.effector_weights.gravity = 0.04; ps.normal_factor = 0; ps.use_rotations = True; ps.angular_velocity_factor = 3
em.show_instancer_for_render = False

# ışıklar
def isik(ad, tip, yer, guc, renk, boy=2):
    l = bpy.data.lights.new(ad, tip); l.energy = guc; l.color = renk
    if tip == "AREA": l.size = boy
    o = bpy.data.objects.new(ad, l); o.location = yer; bpy.context.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 1.8)) - Vector(yer)).to_track_quat("-Z", "Y").to_euler(); return o
isik("ana", "AREA", (-3, -5, 5), 900, (1, 0.9, 0.8), 3)
isik("kenar1", "AREA", (3.5, 2, 3), 700, (1, 0.35, 0.2), 2)
isik("kenar2", "AREA", (-3.5, 2.5, 2.5), 500, (0.4, 0.5, 1), 2)
isik("ust", "AREA", (0, -1, 7), 400, (1, 0.85, 0.7), 4)

# kamera
cd = bpy.data.cameras.new("kam"); cd.lens = 50; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.3
kam = bpy.data.objects.new("kam", cd); bpy.context.collection.objects.link(kam); sc.camera = kam
hedef = bpy.data.objects.new("hedef", None); hedef.location = (0, 0, 1.9); bpy.context.collection.objects.link(hedef)
tc = kam.constraints.new("TRACK_TO"); tc.target = hedef; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cd.dof.focus_object = tel

def ana(o, kare, **deg):
    for k, v in deg.items(): setattr(o, k, v); o.keyframe_insert(k, frame=kare)

ana(kam, 1, location=(0, -8.8, 2.2)); ana(kam, 165, location=(0, -8.0, 2.0))
# kapak: sallanır, sonra uçar
ana(kapak, 1, location=(0, 0, 0.0), rotation_euler=(0, 0, 0))
for k, z in zip([22, 25, 28, 31, 34], [0.08, 0.0, 0.1, 0.0, 0.0]):
    ana(kapak, k, location=(0, 0, z), rotation_euler=(0, math.radians(6 if k % 2 else -6), 0))
ana(kapak, 37, location=(0, 0, 0.05), rotation_euler=(0, 0, 0))
ana(kapak, 52, location=(-2.2, 1.5, 6.5), rotation_euler=(math.radians(-50), math.radians(-35), math.radians(20)))
# telefon: kutudan yükselir ve döner (son: ekran kameraya)
ana(tel, 1, location=(0, 0, -0.4), rotation_euler=(0, 0, -3 * math.pi))
ana(tel, 40, location=(0, 0, -0.4), rotation_euler=(0, 0, -3 * math.pi))
ana(tel, 92, location=(0, 0, 2.76), rotation_euler=(math.radians(4), 0, 0))
ana(tel, 165, location=(0, 0, 2.86), rotation_euler=(math.radians(-3), 0, math.radians(8)))
for o in (kapak, tel, kam):
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"
# telefonun yükselişini daha sert bitir (yavaşlayarak dur)
for fc in tel.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        if int(kp.co[0]) == 92: kp.interpolation = "BACK"; kp.easing = "EASE_OUT"; kp.back = 0.8
    fc.keyframe_points[1].interpolation = "CUBIC"; fc.keyframe_points[1].easing = "EASE_OUT"

OUT.mkdir(parents=True, exist_ok=True)
sc.render.image_settings.file_format = "PNG"
if TEK:
    sc.frame_set(TEK); sc.render.filepath = str(OUT / f"tek_{TEK:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    if len(arg) > 2: sc.frame_start, sc.frame_end = int(arg[1]), int(arg[2])
    sc.render.filepath = str(OUT / "k_"); bpy.ops.render.render(animation=True)
