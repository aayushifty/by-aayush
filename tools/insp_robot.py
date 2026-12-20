import bpy
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.name.startswith(("R_","Muffler","Santa","Cap","Core","Hand")):
        m=[s.material.name for s in o.material_slots if s.material]
        print(o.name,o.type,o.parent.name if o.parent else '-',tuple(round(v,3) for v in o.location),tuple(round(v,3) for v in o.dimensions),m,len(o.modifiers), 'hidden' if o.hide_render else '')
