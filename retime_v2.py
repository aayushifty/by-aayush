# Retimes the 14 s cut to ~27 s with longer dramatic beats, adds camera drift + bloom.
# Run: blender -b by_aayush.blend --python retime_v2.py
import bpy, random

# (old frame, new frame) beats: opening, break, assembly, plate/wrap, power-on, hand-back, fade, titles
MAP = [(1, 1), (40, 84), (100, 190), (146, 270), (172, 330), (196, 390), (250, 500), (278, 550), (336, 640)]

def remap(f):
    for (a, A), (b, B) in zip(MAP, MAP[1:]):
        if f <= b:
            return A + (f - a) * (B - A) / (b - a)
    (a, A), (b, B) = MAP[-2], MAP[-1]
    return B + (f - b) * (B - A) / (b - a)

# self-check: endpoints and monotonic
assert remap(1) == 1 and remap(336) == 640 and remap(40) == 84
assert all(remap(x) < remap(x + 1) for x in range(1, 400))

def fcurves_of(action):
    if hasattr(action, "fcurves") and action.fcurves:
        yield from action.fcurves
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                yield from cb.fcurves

seen = set()
n_keys = 0
for action in bpy.data.actions:
    for fc in fcurves_of(action):
        if fc.as_pointer() in seen:
            continue
        seen.add(fc.as_pointer())
        for k in fc.keyframe_points:
            old = k.co.x
            new = remap(old)
            d = new - old
            k.co.x = new
            k.handle_left.x += d
            k.handle_right.x += d
            if k.interpolation == 'BEZIER':
                k.handle_left_type = 'AUTO_CLAMPED'
                k.handle_right_type = 'AUTO_CLAMPED'
            n_keys += 1
        fc.update()

for ps in bpy.data.particles:
    s, e = ps.frame_start, ps.frame_end
    ps.frame_end = remap(e)
    ps.frame_start = remap(s)
    ps.lifetime = int(ps.lifetime * 1.6)

sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 640

# subtle handheld drift on the camera
cam = bpy.data.objects["Camera"]
random.seed(4)
for fc in fcurves_of(cam.animation_data.action):
    if fc.data_path == "location" and not any(m.type == 'NOISE' for m in fc.modifiers):
        m = fc.modifiers.new('NOISE')
        m.strength = 0.004
        m.scale = 90
        m.phase = random.uniform(0, 100)

# bloom on the core, sparks and dawn window
comp_ok = "skipped"
try:
    tree = sc.compositing_node_group or bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    out = tree.nodes.new("NodeGroupOutput")
    if not tree.interface.items_tree:
        tree.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    for name, val in (("Type", "Bloom"), ("Quality", "Medium")):
        if name in gl.inputs:
            gl.inputs[name].default_value = val
    if hasattr(gl, "glare_type"):
        gl.glare_type = 'BLOOM'
    for name, val in (("Threshold", 1.2), ("Strength", 0.35), ("Size", 0.6)):
        if name in gl.inputs:
            gl.inputs[name].default_value = val
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], out.inputs[0])
    sc.render.use_compositing = True
    comp_ok = "bloom on"
except Exception as ex:
    comp_ok = f"bloom failed: {ex}"

bpy.ops.wm.save_mainfile()
print(f"RETIME OK keys={n_keys} end={sc.frame_end} {comp_ok}")
