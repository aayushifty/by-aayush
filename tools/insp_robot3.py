import bpy
s=bpy.context.scene; cam=s.camera
for f in [1,150,189,200,260,330,440,520]:
    s.frame_set(f)
    print(f,[(n,tuple(round(v,2) for v in bpy.data.objects[n].matrix_world.translation), bpy.data.objects[n].hide_render) for n in ["R_Torso","R_Head","R_ArmL"]])
s.frame_set(440); print("cam",tuple(round(v,3) for v in cam.matrix_world.translation))
print("users",[o.name for o in bpy.data.objects if any(sl.material and sl.material.name=="RobotMetal" for sl in o.material_slots)])
for n in ["R_Head","R_ArmL","R_ArmR","R_Torso"]:
    o=bpy.data.objects[n]; print(n,"scale",tuple(round(v,3) for v in o.scale), "anim", bool(o.animation_data and o.animation_data.action))
