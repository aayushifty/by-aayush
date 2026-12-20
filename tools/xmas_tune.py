import bpy, math
from mathutils import Vector
exec(open(bpy.path.abspath('//tools/build_xmas.py')).read().split('# ---- Santa cap')[0].replace("for o in list(coll.objects): bpy.data.objects.remove(o)",""))
bulb_me=[bpy.data.meshes[f'BulbMe{i}'] for i in range(5)]
WIRE=bpy.data.materials['LightWire']
# lights snaking on the desk behind the calculator (opening shot)
pts=[Vector((-0.14+0.34*t, 0.026+0.012*math.sin(t*9), 0.0012)) for t in [i/80 for i in range(81)]]
cu=bpy.data.curves.new('LightsOpen','CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.0008; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
for p,v in zip(sp.points,pts): p.co=(*v,1)
cu.materials.append(WIRE); obj('LightsOpen',cu)
for b in range(16):
    v=pts[int((b+0.5)/16*80)]+Vector((0,0,0.004)); o=obj(f'LightsOpen_b{b}',bulb_me[b%5]); o.location=v
# baubles into the opening frame
bpy.data.objects['DeskBauble0'].location=(0.115,-0.012,0.0145); bpy.data.objects['DeskBaubleCap0'].location=(0.115,-0.012,0.029)
bpy.data.objects['DeskBauble1'].location=(-0.06,0.05,0.0145); bpy.data.objects['DeskBaubleCap1'].location=(-0.06,0.05,0.029)
# snow: bigger, brighter, closer to window
s=bpy.data.objects['SnowEmitter'].particle_systems[0].settings; s.particle_size=0.0045; s.count=1600
bpy.data.objects['SnowEmitter'].location=(0.45,0.6,1.0); bpy.data.objects['SnowEmitter'].scale=(0.8,0.06,1)
b=next(n for n in bpy.data.materials['Snow'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value=2.5
bpy.ops.wm.save_mainfile(); print('TUNE OK')
