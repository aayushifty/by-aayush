import bpy, mathutils
sc=bpy.context.scene; sc.frame_set(420)
dg=bpy.context.evaluated_depsgraph_get()
w=bpy.data.objects['MufflerWrap'].evaluated_get(dg); me=w.to_mesh()
print('uv layers', [u.name for u in me.uv_layers], len(me.vertices))
for n in ('R_Torso','R_Head','R_ArmL','R_ArmR','CT_Cover','PlateBracket'):
    o=bpy.data.objects[n].evaluated_get(dg); bb=[o.matrix_world@mathutils.Vector(b) for b in o.bound_box]
    print(n,[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)])
# torso vertex extents in neck/chest slices
t=bpy.data.objects['R_Torso']; mw=t.matrix_world
vs=[mw@v.co for v in t.data.vertices]
for z0 in (0.38,0.36,0.34,0.32,0.30,0.28,0.26):
    s=[v for v in vs if abs(v.z-z0)<0.005]
    if s: print('z',z0,'x',round(min(v.x for v in s),3),round(max(v.x for v in s),3),'y',round(min(v.y for v in s),3),round(max(v.y for v in s),3))
h=bpy.data.objects['R_Head']; vs=[h.matrix_world@v.co for v in h.data.vertices]; print('head zmin',round(min(v.z for v in vs),3))
