import bpy, mathutils, math
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; cam=sc.camera; m=bpy.data.objects['Muffler']
lamp=bpy.data.objects['industrial_pipe_lamp']; lv=[lamp.matrix_world@v.co for v in lamp.data.vertices]; lb=[v for v in lv if v.z<0.03]
print('lamp base', [round(min(v[i] for v in lb),3) for i in range(2)],[round(max(v[i] for v in lb),3) for i in range(2)])
sc.frame_set(1); dg=bpy.context.evaluated_depsgraph_get()
me=m.evaluated_get(dg).to_mesh()
# local coords in object space after rotation reset
rest=[v.co.copy() for v in me.vertices][::20]
cx=sum(v.x for v in rest)/len(rest); cy=sum(v.y for v in rest)/len(rest)
print('local extent', [round(min(v[i] for v in rest),3) for i in range(3)],[round(max(v[i] for v in rest),3) for i in range(3)], 'c',round(cx,3),round(cy,3))
boxes=[(-0.046,-0.178,0.088,0.017,'calc'),(0.07,0.04,0.11,0.08,'core'),(0.13,0.11,0.27,0.25,'feet')]
boxes.append((min(v.x for v in lb)-0.01,min(v.y for v in lb)-0.01,max(v.x for v in lb)+0.01,max(v.y for v in lb)+0.01,'lamp'))
best=[]
for s in (0.6,0.7,0.8):
  for rz in [math.radians(a) for a in range(-90,91,15)]:
    R=mathutils.Matrix.Rotation(rz,3,'Z')
    pts0=[R@(mathutils.Vector((v.x-cx,v.y-cy,v.z))*s) for v in rest]
    for x in [i*0.02 for i in range(-15,8)]:
      for y in [i*0.02 for i in range(-10,12)]:
        pts=[p+mathutils.Vector((x,y,0.0)) for p in pts0]
        bad=any(b[0]<p.x<b[2] and b[1]<p.y<b[3] for p in pts for b in boxes)
        if bad: continue
        vis=0
        for f in (1,40,84):
          sc.frame_set(f)
          vis+=sum(1 for p in pts[::3] if (lambda q: 0.03<q.x<0.97 and 0.03<q.y<0.97 and q.z>0)(w2c(sc,cam,p)))/len(pts[::3])
        best.append((round(vis,3),s,round(math.degrees(rz)),round(x,3),round(y,3)))
best.sort(reverse=True); print(best[:12])
