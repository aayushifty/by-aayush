import bpy
def keys(idb):
    ad=idb.animation_data; out=[]
    if ad and ad.action:
        for l in ad.action.layers:
            for s in l.strips:
                for cb in s.channelbags:
                    for fc in cb.fcurves:
                        out.append((fc.data_path,fc.array_index,[(int(k.co[0]),round(k.co[1],3)) for k in fc.keyframe_points]))
    return out
for o in bpy.data.objects:
    if 'uffl' in o.name or 'Wrap' in o.name:
        print(o.name, o.type, tuple(round(v,3) for v in o.location), o.parent.name if o.parent else None, o.hide_render, [m.type for m in o.modifiers], tuple(round(v,3) for v in o.dimensions))
        for k in keys(o): print('  ',k)
        if o.type=='CURVE':
            c=o.data; print('  curve', c.bevel_mode, c.bevel_depth, c.extrude, len(c.splines), keys(c))
for n in ('Camera','CamTarget'):
    for k in keys(bpy.data.objects[n]): print(n,k)
