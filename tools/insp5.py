import bpy, mathutils
sc=bpy.context.scene
for f in (1,150):
  sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
  agg={}
  for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or o.name.startswith(('Desk','BackWall','DawnSky','Fade')): continue
    oe=o.evaluated_get(dg)
    bb=[oe.matrix_world@mathutils.Vector(b) for b in oe.bound_box]
    k=o.name.split('_')[0] if o.name.startswith(('CT_','R_','BH_')) else o.name
    lo=[min(v[i] for v in bb) for i in range(3)]; hi=[max(v[i] for v in bb) for i in range(3)]
    if k in agg: a=agg[k]; agg[k]=([min(a[0][i],lo[i]) for i in range(3)],[max(a[1][i],hi[i]) for i in range(3)])
    else: agg[k]=(lo,hi)
  for k,(lo,hi) in agg.items():
    if hi[2]<0.6 and lo[2]>-0.1: print(f,k,[round(x,3) for x in lo],[round(x,3) for x in hi])
