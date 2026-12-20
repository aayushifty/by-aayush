# Savage robot restyle: gunmetal + edge wear + red panel glow, angry visor, spiked pauldrons.
import bpy, bmesh, math
from mathutils import Vector, Matrix

S = bpy.context.scene
POWER = 340  # core power-on frame
RED = (1.0, 0.12, 0.03, 1)

# ---------- material: rebuild RobotMetal in place (robot + hand + bracket share it) ----------
m = bpy.data.materials["RobotMetal"]
nt = m.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial")
bsdf = N("ShaderNodeBsdfPrincipled")
L(bsdf.outputs[0], out.inputs[0])
tc = N("ShaderNodeTexCoord")
geo = N("ShaderNodeNewGeometry")
edge = N("ShaderNodeValToRGB"); L(geo.outputs["Pointiness"], edge.inputs[0])
edge.color_ramp.elements[0].position = 0.5; edge.color_ramp.elements[1].position = 0.54
noise = N("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 90
L(tc.outputs["Object"], noise.inputs["Vector"])
wear = N("ShaderNodeMath"); wear.operation = "MULTIPLY"
L(edge.outputs[0], wear.inputs[0]); L(noise.outputs[0], wear.inputs[1])
mixc = N("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs[6].default_value = (0.06, 0.062, 0.068, 1)
mixc.inputs[7].default_value = (0.42, 0.40, 0.37, 1)
L(wear.outputs[0], mixc.inputs[0]); L(mixc.outputs[2], bsdf.inputs["Base Color"])
bsdf.inputs["Metallic"].default_value = 1.0
rough = N("ShaderNodeMapRange"); L(noise.outputs[0], rough.inputs[0])
rough.inputs[3].default_value = 0.34; rough.inputs[4].default_value = 0.55
L(rough.outputs[0], bsdf.inputs["Roughness"])
bsdf.inputs["Anisotropic"].default_value = 0.4
# red panel lines: voronoi edges, masked by large noise so only some panels glow
vor = N("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"
vor.inputs["Scale"].default_value = 38; L(tc.outputs["Object"], vor.inputs["Vector"])
line = N("ShaderNodeMapRange"); L(vor.outputs["Distance"], line.inputs[0])
line.inputs[1].default_value = 0.0; line.inputs[2].default_value = 0.022
line.inputs[3].default_value = 1.0; line.inputs[4].default_value = 0.0
mnoise = N("ShaderNodeTexNoise"); mnoise.inputs["Scale"].default_value = 9
L(tc.outputs["Object"], mnoise.inputs["Vector"])
mask = N("ShaderNodeMapRange"); L(mnoise.outputs[0], mask.inputs[0])
mask.inputs[1].default_value = 0.57; mask.inputs[2].default_value = 0.63
lm = N("ShaderNodeMath"); lm.operation = "MULTIPLY"
L(line.outputs[0], lm.inputs[0]); L(mask.outputs[0], lm.inputs[1])
gain = N("ShaderNodeMath"); gain.operation = "MULTIPLY"; gain.name = "GlowGain"
L(lm.outputs[0], gain.inputs[0]); L(gain.outputs[0], bsdf.inputs["Emission Strength"])
bsdf.inputs["Emission Color"].default_value = RED
for fr, v in [(1, 0.0), (POWER - 2, 0.0), (POWER + 3, 12.0), (POWER + 16, 3.5)]:
    gain.inputs[1].default_value = v; gain.inputs[1].keyframe_insert("default_value", frame=fr)

# ---------- helpers ----------
S.frame_set(440)  # fully assembled pose
cam = S.camera.matrix_world.translation.copy()
coll = bpy.data.collections.get("Savage") or bpy.data.collections.new("Savage")
if coll.name not in S.collection.children: S.collection.children.link(coll)

def new_obj(name, bm, mat, parent):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def emit_mat(name, color, keys):
    mt = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mt.use_nodes = True; t = mt.node_tree; t.nodes.clear()
    e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(e.outputs[0], o.inputs[0]); e.inputs[0].default_value = color
    for fr, v in keys:
        e.inputs[1].default_value = v; e.inputs[1].keyframe_insert("default_value", frame=fr)
    return mt

def basis(x, y):  # 4x4 rotation with local x, y given; z = x cross y
    return Matrix((x, y, x.cross(y))).transposed().to_4x4()

# ---------- visor: angry V slits on the head face, ignite at power-on ----------
head = bpy.data.objects["R_Head"]
hw = head.matrix_world; hinv = hw.inverted()
verts = [hw @ v.co for v in head.data.vertices]
cen = sum(verts, Vector()) / len(verts)
f = cam - cen; f.z = 0; f.normalize()  # face points toward camera
u = Vector((0, 0, 1)); r = u.cross(f).normalized()
o_l = hinv @ (cen + f * 0.2 - u * 0.004); d_l = (hinv.to_3x3() @ -f).normalized()
hit, p_l, _, _ = head.ray_cast(o_l, d_l)
face = hw @ p_l if hit else cen + f * 0.035
bm = bmesh.new()
for side in (1, -1):
    a = math.radians(22)
    dirv = r * side * math.cos(a) + u * math.sin(a)  # rises toward outside = angry brow
    c = face + r * side * 0.0115 + f * 0.004
    hgt = f.cross(dirv).normalized() * 0.0026
    pts = [c - dirv * 0.0095 - hgt, c + dirv * 0.0095 - hgt, c + dirv * 0.0095 + hgt, c - dirv * 0.0095 + hgt]
    bm.faces.new([bm.verts.new(p) for p in pts])
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
vis_mat = emit_mat("VisorGlow", RED, [(1, 0.0), (POWER - 1, 0.0), (POWER + 2, 90.0), (POWER + 14, 35.0)])
vis = new_obj("SavageVisor", bm, vis_mat, head)
sw = vis.modifiers.new("wrap", "SHRINKWRAP"); sw.target = head; sw.wrap_mode = "OUTSIDE_SURFACE"; sw.offset = 0.0007
vis.modifiers.new("solid", "SOLIDIFY").thickness = 0.0012
# dark glossy recess band behind the eyes for contrast
bm = bmesh.new()
w, hh = 0.034, 0.0075
c = face + f * 0.003 + u * 0.0015
pts = [c - r * w - u * hh, c + r * w - u * hh, c + r * w + u * hh * 1.4, c - r * w + u * hh * 1.4]
bm.faces.new([bm.verts.new(p) for p in pts])
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
band_mat = bpy.data.materials.get("VisorBand") or bpy.data.materials.new("VisorBand")
band_mat.use_nodes = True
bb = next(n for n in band_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bb.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1); bb.inputs["Roughness"].default_value = 0.08
band = new_obj("SavageVisorBand", bm, band_mat, head)
sw = band.modifiers.new("wrap", "SHRINKWRAP"); sw.target = head; sw.wrap_mode = "OUTSIDE_SURFACE"; sw.offset = 0.0003
band.modifiers.new("solid", "SOLIDIFY").thickness = 0.0006

# ---------- spiked pauldrons on both shoulders ----------
torso = bpy.data.objects["R_Torso"]
tcen = sum((torso.matrix_world @ v.co for v in torso.data.vertices), Vector()) / len(torso.data.vertices)
for arm_name in ("R_ArmL", "R_ArmR"):
    arm = bpy.data.objects[arm_name]
    av = [arm.matrix_world @ v.co for v in arm.data.vertices]
    top = max(v.z for v in av)
    tv = [v for v in av if v.z > top - 0.025]
    sh = sum(tv, Vector()) / len(tv)
    outw = sh - tcen; outw.z = 0; outw.normalize()
    fwd = f - outw * f.dot(outw); fwd.normalize()
    rot = basis(outw, fwd)
    bm = bmesh.new()
    for i in range(3):  # overlapping lamellar plates stepping down, tilting outward
        res = bmesh.ops.create_cube(bm, size=1.0)
        sx, sy, sz = 0.05 - i * 0.006, 0.058 - i * 0.006, 0.011
        for v in res["verts"]: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        tilt = Matrix.Rotation(math.radians(20 + i * 9), 4, Vector((0, 1, 0)))
        pos = sh + Vector((0, 0, 0.012 - i * 0.012)) + outw * (0.006 + i * 0.005)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(pos) @ rot @ tilt, verts=res["verts"])
    for k, dy in enumerate((0.0, 0.016, -0.016)):  # spikes raking up and out
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0055 - k * 0.001 if k == 0 else 0.0042,
                                    radius2=0.0, depth=0.03 if k == 0 else 0.022)
        lean = Matrix.Rotation(math.radians(38), 4, Vector((0, 1, 0)))
        base = sh + Vector((0, 0, 0.02)) + outw * (0.012 - (0.01 if k else 0)) + fwd * dy
        bmesh.ops.transform(bm, matrix=Matrix.Translation(base) @ rot @ lean @ Matrix.Translation(Vector((0, 0, 0.012))), verts=res["verts"])
    p = new_obj("SavagePauldron_" + arm_name[-1], bm, m, arm)
    bv = p.modifiers.new("bevel", "BEVEL"); bv.width = 0.0012; bv.segments = 2; bv.limit_method = "ANGLE"

print("SAVAGE OK face", tuple(round(x, 3) for x in face), "dir", tuple(round(x, 2) for x in f))
bpy.ops.wm.save_mainfile()
