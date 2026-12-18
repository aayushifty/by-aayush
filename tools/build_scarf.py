import bpy, bmesh, math, mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
def fcurves(idb):
    for l in idb.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                yield from cb.fcurves
def setkey(fc,frame,val):
    for k in fc.keyframe_points:
        if int(round(k.co[0]))==frame: k.co[1]=val; k.handle_left[1]=val; k.handle_right[1]=val; return
    fc.keyframe_points.insert(frame,val)

# 1) desk muffler: in frame, scale 0.7, no slow drift rotation
m=bpy.data.objects['Muffler']
S=0.7; L1=(0.0705,0.2263,0.0265)
for fc in fcurves(m):
    if fc.data_path=='location':
        for f in (1,270): setkey(fc,f,L1[fc.array_index])
        setkey(fc,288,(0.13,0.17,0.2)[fc.array_index])
    elif fc.data_path=='rotation_euler':
        setkey(fc,1,0.0); setkey(fc,270,0.0)
    elif fc.data_path=='scale':
        for f,v in ((1,S),(270,S),(288,0.45)): setkey(fc,f,v)
    fc.update()

# 2) crochet materials driven by UV (U along length)
base=bpy.data.materials['Crochet']
def uv_mat(name,xs,ys,yloc):
    mat=bpy.data.materials.get(name) or base.copy(); mat.name=name
    nt=mat.node_tree
    tc=next(n for n in nt.nodes if n.type=='TEX_COORD'); mp=next(n for n in nt.nodes if n.type=='MAPPING')
    for l in list(mp.inputs['Vector'].links): nt.links.remove(l)
    sep=nt.nodes.new('ShaderNodeSeparateXYZ'); com=nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['UV'],sep.inputs[0]); nt.links.new(sep.outputs['Y'],com.inputs['X']); nt.links.new(sep.outputs['X'],com.inputs['Y'])
    nt.links.new(com.outputs[0],mp.inputs['Vector'])
    mp.inputs['Scale'].default_value=(xs,ys,1); mp.inputs['Location'].default_value=(0,yloc,0)
    return mat
loop_mat=uv_mat('ScarfLoop',0.12,1.08,0.2)
tail_mat=uv_mat('ScarfTail',0.06,0.45,1.05)

# 3) wrap curve: thick stacked loops ending front-left
C=Vector((0.2,0.158,0.382))
w=bpy.data.objects['MufflerWrap']; w.location=C; w.rotation_euler=(0,0,0); w.scale=(1,1,1)
cu=w.data; cu.materials.clear(); cu.materials.append(loop_mat); cu.resolution_u=12
th1=math.radians(-127); turns=1.6; th0=th1-turns*2*math.pi; N=110
sp=cu.splines[0]
sp.points.add(N-len(sp.points)) if len(sp.points)<N else None
pts=[]
for i in range(N):
    t=i/(N-1); th=th0+(th1-th0)*t
    r=0.036+0.009*t+0.0012*math.sin(th*5+1.3)
    z=-0.007+0.011*t+0.0008*math.sin(th*3)-0.007*t*max(0.0,-math.sin(th))
    r+=0.004*t
    pts.append(Vector((r*math.cos(th),r*math.sin(th),z)))
cu.splines.remove(sp); sp=cu.splines.new('POLY'); sp.points.add(N-1)
for p,v in zip(sp.points,pts): p.co=(v.x,v.y,v.z,1)
sp.use_smooth=True
prof=bpy.data.objects['WrapProfile'].data; ps=prof.splines[0]
hw,ht,K=0.0125,0.0055,24
prof.splines.remove(ps); ps=prof.splines.new('POLY'); ps.points.add(K-1); ps.use_cyclic_u=True
for i,p in enumerate(ps.points):
    a=2*math.pi*i/K; c,s=math.cos(a),math.sin(a)
    e=0.6 # superellipse: flat faces, soft edges
    p.co=(ht*math.copysign(abs(c)**e,c), hw*math.copysign(abs(s)**e,s),0,1)
end_world=C+pts[-1]

# 4) tail mesh hanging down chest, left of the plate
sc.frame_set(420); dg=bpy.context.evaluated_depsgraph_get()
tor=bpy.data.objects['R_Torso']; te=tor.evaluated_get(dg); tm=te.to_mesh()
mw=te.matrix_world
bvh=BVHTree.FromPolygons([mw@v.co for v in tm.vertices],[list(p.vertices) for p in tm.polygons])
X=0.157; path=[end_world.copy()]
for y in [0.118,0.110,0.102,0.094]:
    x=end_world.x+(X-end_world.x)*(0.118-y+0.008)/0.032
    hit=bvh.ray_cast(Vector((x,y,0.5)),Vector((0,0,-1)))
    if hit[0] and hit[0].z>0.33: path.append(Vector((x,y,hit[0].z+0.004)))
ztop=path[-1].z-0.006
for i in range(12):
    z=ztop-(ztop-0.255)*i/11
    hit=bvh.ray_cast(Vector((X,-0.2,z)),Vector((0,1,0)))
    y=(hit[0].y-0.004) if hit[0] else path[-1].y
    path.append(Vector((X,min(y,path[-1].y+0.002),z)))
for _ in range(4):  # smooth
    path=[path[0]]+[(path[i-1]+path[i]*2+path[i+1])/4 for i in range(1,len(path)-1)]+[path[-1]]
# resample evenly
seg=[(path[i+1]-path[i]).length for i in range(len(path)-1)]; Ltot=sum(seg); M=48; res=[]
for k in range(M):
    d=Ltot*k/(M-1); acc=0
    for i,sl in enumerate(seg):
        if acc+sl>=d-1e-9: res.append(path[i].lerp(path[i+1],(d-acc)/sl if sl else 0)); break
        acc+=sl
    else: res.append(path[-1])
print('tail length',round(Ltot,3),'pts',len(res), [tuple(round(c,3) for c in res[i]) for i in (0,8,16,30,47)])
old=bpy.data.objects.get('MufflerTail')
if old: bpy.data.objects.remove(old)
me=bpy.data.meshes.new('MufflerTail'); bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap')
origin=res[0]; rows=[]
for k,p in enumerate(res):
    t=(res[min(k+1,M-1)]-res[max(k-1,0)]).normalized()
    wv=Vector((1,0,0)); wv=(wv-t*wv.dot(t)).normalized()
    # slight flare + soft curl at the edges
    ww=0.013*(1+0.12*k/(M-1)); n=t.cross(wv).normalized()
    row=[]
    for j in range(7):
        s=-1+2*j/6
        row.append(bm.verts.new(p-origin+wv*ww*s+n*(-0.0015*s*s)))
    rows.append(row)
for k in range(M-1):
    for j in range(6):
        f=bm.faces.new((rows[k][j],rows[k][j+1],rows[k+1][j+1],rows[k+1][j]))
        for lp,(kk,jj) in zip(f.loops,((k,j),(k,j+1),(k+1,j+1),(k+1,j))): lp[uvl].uv=(kk/(M-1),jj/6)
bm.normal_update(); bm.to_mesh(me); bm.free()
tail=bpy.data.objects.new('MufflerTail',me); sc.collection.objects.link(tail)
tail.location=origin; me.materials.append(tail_mat)
for p in me.polygons: p.use_smooth=True
sol=tail.modifiers.new('Solid','SOLIDIFY'); sol.thickness=0.005; sol.offset=1.0
sub=tail.modifiers.new('Sub','SUBSURF'); sub.levels=1; sub.render_levels=2
# follow torso
tail.parent=tor; tail.matrix_parent_inverse=tor.matrix_world.inverted()
w.parent=None
# reveal: drops down right as the wrap finishes
tail.rotation_mode='XYZ'
for f,hide in ((1,True),(349,True),(350,False)):
    tail.hide_render=hide; tail.hide_viewport=hide; tail.keyframe_insert('hide_render',frame=f); tail.keyframe_insert('hide_viewport',frame=f)
for f,sz in ((350,0.04),(357,1.07),(361,0.97),(366,1.0)):
    tail.scale=(1,1,sz); tail.keyframe_insert('scale',frame=f)
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print('SCARF OK')
