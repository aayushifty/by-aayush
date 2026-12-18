import bpy, mathutils
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; cam=sc.camera; m=bpy.data.objects['Muffler']
sc.frame_set(1); dg=bpy.context.evaluated_depsgraph_get()
me=m.evaluated_get(dg).to_mesh(); 
loc=[v.co.copy() for v in me.vertices]; mw=m.matrix_world.copy()
lw=[mw@c for c in loc]
print('muff world bb',[round(min(v[i] for v in lw),3) for i in range(3)],[round(max(v[i] for v in lw),3) for i in range(3)], 'scale',tuple(m.scale), 'loc',tuple(m.location))
off0=m.location.copy()
for cand in [(-0.06,0.05),(-0.04,0.03),(-0.08,0.08),(0.02,0.09),(-0.03,0.12)]:
    res=[]
    for f in (1,40,84,120,154,182):
        sc.frame_set(f)
        pts=[w2c(sc,cam,(v-off0)+mathutils.Vector((cand[0],cand[1],off0.z))) for v in lw[::50]]
        inside=sum(1 for p in pts if 0<p.x<1 and 0<p.y<1 and p.z>0)/len(pts)
        res.append((f,round(inside,2)))
    print(cand,res)
