import bpy
w=bpy.data.objects['MufflerWrap']; c=w.data
print('uvmap',c.resolution_u, c.bevel_object, c.use_fill_caps, [m.name for m in c.materials])
sp=c.splines[0]; print(sp.type,len(sp.points),len(sp.bezier_points))
pts=[p.co for p in sp.points] or [p.co for p in sp.bezier_points]
for p in pts[::max(1,len(pts)//12)]: print(tuple(round(v,4) for v in p))
print('profile', [tuple(round(v,4) for v in p.co) for p in bpy.data.objects['WrapProfile'].data.splines[0].points[:8]])
for mn in ('CrochetWrap','Crochet'):
    m=bpy.data.materials[mn]
    print('MAT',mn)
    for n in m.node_tree.nodes: print('  ',n.name,n.type, getattr(n,'operation',''), [ (i.name, round(i.default_value,4) if isinstance(i.default_value,float) else '') for i in n.inputs if not i.is_linked and hasattr(i,'default_value')][:4])
    for l in m.node_tree.links: print('   L',l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
bpy.context.scene.frame_set(200)
m=bpy.data.objects['Muffler']; print('muff dims f200', tuple(round(v,3) for v in m.dimensions))
for n in ('R_Torso','R_Head','CT_Cover'):
    o=bpy.data.objects[n]; bb=[o.matrix_world@__import__('mathutils').Vector(b) for b in o.bound_box]
    print(n,[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)])
