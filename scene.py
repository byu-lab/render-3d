# scene.py — realistic cozy fancy interior lounge (warm, elegant, minimal neon/glow)
# Tema: realistis, cozy, fancy. BUKAN cyberpunk, BUKAN nature.
# Blender 4.5, Cycles CPU. Builds the scene and saves scene.blend.
# Run: blender -b --python scene.py
import bpy
import math
import os
from mathutils import Vector

# Path relatif terhadap folder script ini (repo root), supaya jalan
# di komputer lokal maupun di GitHub Actions (bukan path absolut lokal).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = BASE_DIR
BLEND_PATH = os.path.join(OUT_DIR, "scene.blend")
FRAME_PATH = os.path.join(OUT_DIR, "frames", "frame_####.png")

# ---------------------------------------------------------------- clear
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 300
scene.render.fps = 30

# ---------------------------------------------------------------- helpers
def principled(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_noise_to(mat, scale=(5, 5, 5), detail=2.0,
                 col_a=(0.3, 0.2, 0.1), col_b=(0.4, 0.28, 0.15), bump=0.25):
    """Procedural mottling: noise -> color ramp (base color) + bump."""
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = scale
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.7
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*col_a, 1.0)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].color = (*col_b, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    bump_node = nt.nodes.new("ShaderNodeBump")
    bump_node.inputs["Strength"].default_value = bump
    bump_node.inputs["Distance"].default_value = 0.05
    nt.links.new(tc.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump_node.inputs["Height"])
    nt.links.new(bump_node.outputs["Normal"], bsdf.inputs["Normal"])

def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def box(name, dims, location, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

def soft_box(name, dims, location, mat, bevel=0.08, rotation=(0, 0, 0)):
    """Box with soft rounded edges (bevel after applying scale)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = bevel
    mod.segments = 3
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

def sphere(name, radius, location, mat, scale=(1, 1, 1), rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius, segments=48, ring_count=24,
        location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

def cylinder(name, radius, depth, location, mat, vertices=32,
             rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=depth, vertices=vertices,
        location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

# ---------------------------------------------------------------- materials (warm, realistic PBR)
wood_floor = principled("WoodFloor", (0.32, 0.21, 0.11), roughness=0.55)
add_noise_to(wood_floor, scale=(1.5, 8, 1), detail=2.0,
             col_a=(0.24, 0.15, 0.08), col_b=(0.38, 0.25, 0.13), bump=0.2)

marble = principled("Marble", (0.87, 0.84, 0.78), roughness=0.28)
add_noise_to(marble, scale=(4, 4, 4), detail=3.0,
             col_a=(0.80, 0.77, 0.71), col_b=(0.92, 0.89, 0.83), bump=0.08)

brass = principled("Brass", (0.68, 0.50, 0.22), metallic=1.0, roughness=0.35)

sofa_fabric = principled("SofaFabric", (0.72, 0.62, 0.48), roughness=0.95)
add_noise_to(sofa_fabric, scale=(6, 6, 6), detail=2.0,
             col_a=(0.66, 0.56, 0.42), col_b=(0.78, 0.68, 0.54), bump=0.15)

cushion_terra = principled("CushionTerra", (0.62, 0.32, 0.18), roughness=0.95)
cushion_gold = principled("CushionGold", (0.75, 0.60, 0.35), roughness=0.95)

curtain_mat = principled("Curtain", (0.90, 0.86, 0.78), roughness=0.9)

rug_base = principled("RugBase", (0.38, 0.12, 0.10), roughness=1.0)
rug_center = principled("RugCenter", (0.78, 0.70, 0.58), roughness=1.0)

wall_mat = principled("WallNeutral", (0.85, 0.85, 0.85), roughness=0.9)
dark_wood = principled("DarkWood", (0.22, 0.13, 0.07), roughness=0.6)
ceramic = principled("Ceramic", (0.88, 0.85, 0.78), roughness=0.3)

book_red = principled("BookRed", (0.45, 0.15, 0.12), roughness=0.7)
book_navy = principled("BookNavy", (0.12, 0.18, 0.30), roughness=0.7)
book_olive = principled("BookOlive", (0.35, 0.35, 0.15), roughness=0.7)

art_canvas = principled("ArtCanvas", (0.75, 0.55, 0.35), roughness=0.85)
add_noise_to(art_canvas, scale=(2, 2, 2), detail=3.0,
             col_a=(0.30, 0.15, 0.08), col_b=(0.90, 0.72, 0.50), bump=0.15)

# ---------------------------------------------------------------- wood floor
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "WoodFloor"
floor.data.materials.append(wood_floor)

# ---------------------------------------------------------------- rug (two-tone: burgundy border, cream center)
cylinder("Rug", 3.2, 0.03, (0, 0.8, 0.015), rug_base, vertices=64)
cylinder("RugCenter", 2.5, 0.035, (0, 0.8, 0.02), rug_center, vertices=64)

# ---------------------------------------------------------------- back wall (warm cream, tall enough for vertical 9:16)
box("BackWall", (12, 0.15, 6.0), (0, 4.5, 3.0), wall_mat)

# ---------------------------------------------------------------- framed artwork on the wall (brass border + warm canvas)
box("ArtFrameBrass", (1.7, 0.06, 1.2), (0, 4.40, 2.05), brass)
box("ArtCanvas", (1.55, 0.05, 1.05), (0, 4.36, 2.05), art_canvas)

# ---------------------------------------------------------------- curtains (wavy sheer panels flanking the artwork)
def curtain(name, x):
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=32, y_subdivisions=8, size=1.6,
        location=(x, 4.35, 1.6))
    obj = bpy.context.object
    obj.name = name
    for v in obj.data.vertices:
        v.co.z = math.sin(v.co.x * 9.0) * 0.06
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.scale = (1.0, 1.875, 1.0)
    obj.data.materials.append(curtain_mat)
    solid = obj.modifiers.new(name="Solidify", type='SOLIDIFY')
    solid.thickness = 0.02
    return obj

curtain("CurtainLeft", -2.6)
curtain("CurtainRight", 2.6)

# ---------------------------------------------------------------- sofa (plush, cream fabric)
box("SofaBase", (3.4, 1.1, 0.5), (0, 2.2, 0.35), sofa_fabric)
box("SofaBack", (3.4, 0.4, 1.0), (0, 2.7, 0.95), sofa_fabric)
box("SofaArmL", (0.4, 1.1, 0.75), (-1.65, 2.2, 0.6), sofa_fabric)
box("SofaArmR", (0.4, 1.1, 0.75), (1.65, 2.2, 0.6), sofa_fabric)
# seat cushions (soft boxes, sitting on the base)
soft_box("SeatCushionL", (1.35, 0.85, 0.28), (-0.75, 2.15, 0.74),
         sofa_fabric, bevel=0.08)
soft_box("SeatCushionR", (1.35, 0.85, 0.28), (0.75, 2.15, 0.74),
         sofa_fabric, bevel=0.08)
# back cushions (soft boxes, leaning against the backrest)
soft_box("BackCushionL", (1.3, 0.35, 0.85), (-0.75, 2.52, 1.05),
         sofa_fabric, bevel=0.08, rotation=(0.22, 0, 0))
soft_box("BackCushionR", (1.3, 0.35, 0.85), (0.75, 2.52, 1.05),
         sofa_fabric, bevel=0.08, rotation=(0.22, 0, 0))
# throw pillows (soft boxes, warm accent colors)
soft_box("PillowTerra", (0.45, 0.18, 0.45), (-1.15, 2.42, 1.05),
         cushion_terra, bevel=0.06, rotation=(0.15, 0, 0.3))
soft_box("PillowGold", (0.42, 0.18, 0.42), (1.2, 2.42, 1.03),
         cushion_gold, bevel=0.06, rotation=(0.15, 0, -0.25))
# sofa legs (dark wood)
for lx, ly in ((-1.5, 1.8), (1.5, 1.8), (-1.5, 2.6), (1.5, 2.6)):
    cylinder("SofaLeg", 0.05, 0.12, (lx, ly, 0.06), dark_wood, vertices=16)

# ---------------------------------------------------------------- coffee table (marble top, brass legs, wood shelf)
box("TableTop", (2.0, 0.95, 0.07), (0, 0.3, 0.46), marble)
for lx, ly in ((-0.85, -0.05), (0.85, -0.05), (-0.85, 0.65), (0.85, 0.65)):
    cylinder("TableLeg", 0.035, 0.45, (lx, ly, 0.225), brass, vertices=16)
box("TableShelf", (1.7, 0.7, 0.04), (0, 0.3, 0.16), dark_wood)
# books on the lower shelf
box("ShelfBook1", (0.35, 0.25, 0.05), (-0.4, 0.3, 0.205), book_red)
box("ShelfBook2", (0.3, 0.22, 0.04), (-0.4, 0.3, 0.25), book_navy)
# books stacked on the table top
box("TableBook1", (0.4, 0.28, 0.05), (-0.55, 0.25, 0.52), book_olive,
    rotation=(0, 0, 0.15))
box("TableBook2", (0.35, 0.25, 0.045), (-0.55, 0.25, 0.567), book_navy,
    rotation=(0, 0, -0.1))
# ceramic vase on the table
sphere("Vase", 0.14, (0.55, 0.35, 0.73), ceramic, scale=(1, 1, 1.7))
# ceramic cup with a small handle (torus)
cylinder("Cup", 0.07, 0.12, (0.75, 0.05, 0.555), ceramic, vertices=24)
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.05, minor_radius=0.012, major_segments=24,
    minor_segments=8, location=(0.82, 0.05, 0.555),
    rotation=(0, math.radians(90), 0))
handle = bpy.context.object
handle.name = "CupHandle"
handle.data.materials.append(ceramic)

# ---------------------------------------------------------------- floor lamp (brass, warm shade, open cone)
cylinder("LampBase", 0.18, 0.04, (-3.0, 1.2, 0.02), brass, vertices=32)
cylinder("LampPole", 0.03, 1.6, (-3.0, 1.2, 0.84), brass, vertices=16)
bpy.ops.mesh.primitive_cone_add(
    radius1=0.30, radius2=0.20, depth=0.35, vertices=32,
    end_fill_type='NOTHING', location=(-3.0, 1.2, 1.78))
shade = bpy.context.object
shade.name = "LampShade"
shade.data.materials.append(curtain_mat)
shade_solid = shade.modifiers.new(name="Solidify", type='SOLIDIFY')
shade_solid.thickness = 0.02

# warm bulb light inside the shade
lamp_data = bpy.data.lights.new("LampBulb", 'POINT')
lamp_data.energy = 150
lamp_data.color = (1.0, 0.95, 0.85)
lamp_obj = bpy.data.objects.new("LampBulb", lamp_data)
scene.collection.objects.link(lamp_obj)
lamp_obj.location = (-3.0, 1.2, 1.70)

# ---------------------------------------------------------------- world: warm cozy gradient (dark warm brown -> soft amber)
world = bpy.data.worlds.new("WarmWorld")
world.use_nodes = True
scene.world = world
nt = world.node_tree
bg = nt.nodes["Background"]
bg.inputs["Strength"].default_value = 2.0
texcoord = nt.nodes.new("ShaderNodeTexCoord")
mapping = nt.nodes.new("ShaderNodeMapping")
mapping.inputs["Rotation"].default_value = (0, math.radians(90), 0)
gradient = nt.nodes.new("ShaderNodeTexGradient")
gradient.gradient_type = 'LINEAR'
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (0.28, 0.28, 0.28, 1.0)
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[1].color = (0.70, 0.70, 0.70, 1.0)
nt.links.new(texcoord.outputs["Generated"], mapping.inputs["Vector"])
nt.links.new(mapping.outputs["Vector"], gradient.inputs["Vector"])
nt.links.new(gradient.outputs["Color"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])

# ---------------------------------------------------------------- warm soft lights (no neon, no harsh light)
def area_light(name, energy, color, size, location, target=(0, 1.0, 1.0)):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    point_at(obj, target)
    return obj

area_light("KeyLight", 1500, (1.0, 0.96, 0.92), 3.5, (-5.0, -6.0, 5.5))
area_light("FillLight", 600, (0.95, 0.97, 1.0), 2.5, (5.0, -5.0, 3.5))
area_light("RimLight", 400, (0.95, 0.97, 1.0), 2.0, (2.0, 3.5, 6.0),
           target=(0, 1.5, 1.0))
area_light("TopLight", 500, (1.0, 0.98, 0.96), 3.0, (0.0, 0.5, 7.0))

# ---------------------------------------------------------------- camera + slow orbit/dolly
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 1.0, 1.0))
target = bpy.context.object
target.name = "CamTarget"

bpy.ops.object.camera_add(location=(-2.9, -10.1, 2.6))
cam = bpy.context.object
cam.name = "Camera"
cam.data.lens = 35
cam.data.clip_end = 100
scene.camera = cam
track = cam.constraints.new('TRACK_TO')
track.target = target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

# orbit: angle -16 deg -> +16 deg, radius 13.0 -> 11.5, height 2.8 -> 2.4
# (radius lebih dekat supaya scene mengisi frame vertikal 9:16)
def cam_pos(angle_deg, radius, height):
    a = math.radians(angle_deg)
    return (radius * math.sin(a), -radius * math.cos(a), height)

cam.location = cam_pos(-16, 13.0, 2.8)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = cam_pos(16, 11.5, 2.4)
cam.keyframe_insert(data_path="location", frame=300)

# ---------------------------------------------------------------- render settings (Cycles CPU)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
try:
    scene.cycles.use_denoising = True
except AttributeError:
    pass
try:
    bpy.context.view_layer.cycles.use_denoising = True
except AttributeError:
    pass
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 6
scene.cycles.transparent_max_bounces = 4
scene.cycles.volume_bounces = 0
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.compression = 15
scene.render.filepath = FRAME_PATH
try:
    scene.view_settings.view_transform = 'AgX'
except Exception:
    pass
scene.view_settings.exposure = 1.2

bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("SCENE BUILT OK ->", BLEND_PATH)
print("Objects:", [o.name for o in scene.objects])
