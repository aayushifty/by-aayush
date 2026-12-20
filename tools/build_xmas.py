import bpy, bmesh, math, random
from mathutils import Vector, Matrix
sc=bpy.context.scene; random.seed(12)
coll=bpy.data.collections.get('Xmas') or bpy.data.collections.new('Xmas')
if coll.name not in sc.collection.children: sc.collection.children.link(coll)
for o in list(coll.objects): bpy.data.objects.remove(o)
def obj(name,me):
    o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
def mat(name,color,rough=0.5,emit=0.0,ecol=None,sheen=0.0,metal=0.0,coat=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    b.inputs['Sheen Weight'].default_value=sheen
    b.inputs['Emission Color'].default_value=(*(ecol or color),1); b.inputs['Emission Strength'].default_value=emit
    return m
def fuzz(m,scale=600,strength=0.6):
    nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=8
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=strength; bu.inputs['Distance'].default_value=0.001
    nt.links.new(nz.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
def sphere(name,r,m,seg=24):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r)
    bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(m); return me

RED=mat('CapRed',(0.32,0.012,0.015),0.55,sheen=0.8); fuzz(RED,900,0.25)
FUR=mat('CapFur',(0.85,0.83,0.8),0.95,sheen=1.0); fuzz(FUR,500,0.9)
# ---- Santa cap (local to head top)
top=Vector((0.1935,0.186,0.428)); R0=0.0405
me=bpy.data.meshes.new('SantaCap'); bm=bmesh.new(); rings=[]
NS,NR=32,22
for j in range(NR+1):
    t=j/NR; r=R0*(1-t)**0.85+0.002
    # cone rises, then flops toward +x and drops
    c=Vector((0.035*t**2.2, -0.004*t, 0.075*math.sin(t*math.pi*0.62)/math.sin(math.pi*0.62)-0.022*t**3))
    ring=[]
    for i in range(NS):
        a=2*math.pi*i/NS; wob=1+0.04*math.sin(a*3+t*5)*t
        ring.append(bm.verts.new(c+Vector((math.cos(a)*r*wob,math.sin(a)*r*wob*0.98,0))))
    rings.append(ring)
for j in range(NR):
    for i in range(NS):
        bm.faces.new((rings[j][i],rings[j][(i+1)%NS],rings[j+1][(i+1)%NS],rings[j+1][i]))
bm.faces.new(list(reversed(rings[NR])))
bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(RED)
cap=obj('SantaCap',me); sub=cap.modifiers.new('S','SUBSURF'); sub.levels=1; sub.render_levels=2
tip=Vector((0.035,-0.004,0.075-0.022))
band_me=bpy.data.meshes.new('CapBand'); bm=bmesh.new()
bmesh.ops.create_circle(bm,segments=48,radius=1); 
bm.free()
bpy.ops.mesh.primitive_torus_add(major_radius=R0+0.002,minor_radius=0.0085,major_segments=48,minor_segments=16)
band=bpy.context.active_object; band.name='CapBand'
for c in band.users_collection: c.objects.unlink(band)
coll.objects.link(band); band.data.materials.append(FUR); [setattr(p,'use_smooth',True) for p in band.data.polygons]
d=band.modifiers.new('D','DISPLACE'); tx=bpy.data.textures.get('FurTex') or bpy.data.textures.new('FurTex','CLOUDS'); tx.noise_scale=0.004; d.texture=tx; d.strength=0.0025
band.scale=(1,1,1.15); band.location=(0,0,0.001); band.parent=cap
pom=obj('CapPom',sphere('CapPom',0.0115,FUR)); pom.location=tip+Vector((0.004,0,-0.006)); pom.parent=cap
d=pom.modifiers.new('D','DISPLACE'); d.texture=tx; d.strength=0.002
cap.location=top; cap.rotation_mode='XYZ'; cap.rotation_euler=(math.radians(-6),math.radians(-8),0)
head=bpy.data.objects['R_Head']; sc.frame_set(420)
cap.parent=head; cap.matrix_parent_inverse=head.matrix_world.inverted()
# drop on at 358 with squash-bounce + floppy wobble
for f,z,sx,sz,hid in ((1,0.12,1,1,True),(357,0.12,1,1,True),(358,0.12,0.92,1.12,False),(364,0.0,1.12,0.84,False),(368,0.006,0.97,1.04,False),(372,0.0,1.0,1.0,False)):
    cap.location=top+Vector((0,0,z)); cap.scale=(sx,sx,sz); cap.hide_render=hid; cap.hide_viewport=hid
    for p in ('location','scale','hide_render','hide_viewport'): cap.keyframe_insert(p,frame=f)
for f,ry in ((364,-8),(368,-2),(373,-11),(379,-6),(386,-8)):
    cap.rotation_euler[1]=math.radians(ry); cap.keyframe_insert('rotation_euler',index=1,frame=f)
for ch in (band,pom):
    for f,h in ((1,True),(357,True),(358,False)):
        ch.hide_render=h; ch.keyframe_insert('hide_render',frame=f)

# ---- fairy lights
WIRE=mat('LightWire',(0.01,0.012,0.01),0.4)
cols=[(1.0,0.62,0.25),(1.0,0.15,0.08),(0.2,1.0,0.3),(1.0,0.8,0.4),(0.3,0.5,1.0)]
bulbm=[mat(f'Bulb{i}',c,0.2,emit=14.0,ecol=c) for i,c in enumerate(cols)]
bulb_me=[sphere(f'BulbMe{i}',0.0045,m,12) for i,m in enumerate(bulbm)]
def string(name,pts,n,sag_pts=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.0008; sp=cu.splines.new('POLY')
    P=[]
    for k in range(len(pts)-1):
        a,b=Vector(pts[k]),Vector(pts[k+1]); sag=(b-a).length*0.12
        for s in range(20):
            t=s/20; P.append(a.lerp(b,t)+Vector((0,0,-sag*4*t*(1-t))))
    P.append(Vector(pts[-1])); sp.points.add(len(P)-1)
    for p,v in zip(sp.points,P): p.co=(*v,1)
    cu.materials.append(WIRE); o=obj(name,cu)
    L=[0]+[ (P[i+1]-P[i]).length for i in range(len(P)-1)]; acc=[sum(L[:i+1]) for i in range(len(L))]
    for b in range(n):
        d=acc[-1]*(b+0.5)/n; i=next(i for i in range(len(acc)) if acc[i]>=d)
        v=P[max(i-1,0)].lerp(P[i],0.5)+Vector((random.uniform(-.001,.001),random.uniform(-.002,0),-0.006))
        bo=obj(f'{name}_b{b}',bulb_me[b%len(bulb_me)]); bo.location=v
    return o
y=0.544
string('LightsWindow',[(0.16,y,0.6),(0.16,y,0.89),(0.45,y,0.9),(0.74,y,0.89),(0.74,y,0.6)],54)
string('LightsWall',[(-0.45,y,0.95),(-0.1,y,0.98),(0.16,y,0.89)],30)
string('LightsWallR',[(0.74,y,0.89),(1.0,y,0.97),(1.3,y,0.95)],26)
string('LightsDesk',[(-0.5,0.405,0.004),(-0.2,0.41,0.004),(0.1,0.405,0.004),(0.4,0.41,0.004),(0.8,0.405,0.004)],60)

# ---- mini tree, back right on desk
NEED=mat('Needles',(0.008,0.06,0.02),0.7); fuzz(NEED,300,1.0)
tx2=bpy.data.textures.get('NeedleTex') or bpy.data.textures.new('NeedleTex','CLOUDS'); tx2.noise_scale=0.006
base=Vector((0.46,0.36,0.0)); H=0.26
for k,(z0,r,h) in enumerate(((0.035,0.095,0.11),(0.095,0.075,0.1),(0.15,0.055,0.085),(0.2,0.035,0.065))):
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r,radius2=0.002,depth=h,location=base+Vector((0,0,z0+h/2)))
    c=bpy.context.active_object; c.name=f'Tree{k}'
    for cc in c.users_collection: cc.objects.unlink(c)
    coll.objects.link(c); c.data.materials.append(NEED)
    sd=c.modifiers.new('S','SUBSURF'); sd.levels=sd.render_levels=2; sd.subdivision_type='SIMPLE'
    dm=c.modifiers.new('D','DISPLACE'); dm.texture=tx2; dm.strength=0.012
trunk_m=mat('Trunk',(0.06,0.03,0.015),0.8)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=0.04,location=base+Vector((0,0,0.02)))
t=bpy.context.active_object; t.name='TreeTrunk'; [cc.objects.unlink(t) for cc in t.users_collection]; coll.objects.link(t); t.data.materials.append(trunk_m)
STAR=mat('Star',(1,0.75,0.3),0.3,emit=25,ecol=(1,0.7,0.3))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=0.011,location=base+Vector((0,0,0.272)))
st=bpy.context.active_object; st.name='TreeStar'; [cc.objects.unlink(st) for cc in st.users_collection]; coll.objects.link(st); st.data.materials.append(STAR)
BAUB=[mat('BaubRed',(0.5,0.01,0.01),0.12,metal=0.6,coat=1),mat('BaubGold',(0.8,0.55,0.15),0.15,metal=1.0),mat('BaubSilver',(0.8,0.8,0.82),0.1,metal=1.0)]
bme=[sphere(f'BaubMe{i}',0.0065,m) for i,m in enumerate(BAUB)]
for i in range(34):
    z=random.uniform(0.045,0.215); rmax=0.095*(1-(z-0.035)/0.24)+0.004
    a=random.uniform(0,2*math.pi)
    a=math.radians(random.uniform(-150,-30)) if i%3 else a   # most face the camera
    v=base+Vector((math.cos(a)*rmax,math.sin(a)*rmax,z))
    o=obj(f'TreeDeco{i}', bme[i%3] if i%2 else bulb_me[i%len(bulb_me)]); o.location=v
# desk baubles near the muffler
for i,(p,m) in enumerate((((-0.075,0.035,0.0145),0),((-0.105,0.07,0.0145),1))):
    o=obj(f'DeskBauble{i}',sphere(f'DeskBaubMe{i}',0.0145,BAUB[m])); o.location=p
    cp=obj(f'DeskBaubleCap{i}',sphere(f'DeskCapMe{i}',0.004,BAUB[1],10)); cp.location=(p[0],p[1],0.029)

# ---- snow behind the window
SNOW=mat('Snow',(0.9,0.92,1.0),0.6,emit=0.6,ecol=(0.8,0.85,1.0))
flake=obj('SnowFlake',sphere('SnowFlakeMe',1.0,SNOW,8)); flake.hide_render=True; flake.location=(0,0,-5)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0.45,0.66,1.0)); em=bpy.context.active_object; em.name='SnowEmitter'
[cc.objects.unlink(em) for cc in em.users_collection]; coll.objects.link(em); em.scale=(0.8,0.16,1); em.hide_render=True
em.rotation_euler=(math.pi,0,0)  # normals down
ps=em.modifiers.new('Snow','PARTICLE_SYSTEM').particle_system; s=ps.settings
s.count=2200; s.frame_start=-300; s.frame_end=640; s.lifetime=260; s.normal_factor=0.12
s.factor_random=0.03; s.brownian_factor=0.02; s.effector_weights.gravity=0.0
s.render_type='OBJECT'; s.instance_object=flake; s.particle_size=0.0022; s.size_random=0.6; s.use_rotations=False
em.show_instancer_for_render=False
sc.frame_set(1); bpy.ops.wm.save_mainfile(); print('XMAS OK', len(coll.objects))
