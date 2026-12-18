import bpy
def dump(idb,label):
    ad=getattr(idb,'animation_data',None)
    if not(ad and ad.action): return
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    ks=[(int(k.co[0]),round(k.co[1],2)) for k in fc.keyframe_points]
                    print(label,fc.data_path,fc.array_index,ks[:10])
for n in ('PlateBracket','Core','LampSpot','GiftCoreA','GiftCoreB','FadeCard','EndLine','EndBrand','CT_Cover','R_Head','R_ArmR','BuilderHand'):
    o=bpy.data.objects.get(n)
    if o: dump(o,n); dump(o.data,n+'.data') if o.data else None
for m in ('CoreGlow',):
    mt=bpy.data.materials.get(m); mt and dump(mt.node_tree,m)
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and m.name!='CoreGlow': dump(m.node_tree,m.name)
