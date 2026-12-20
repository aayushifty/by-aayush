import bpy
for n in ["R_Torso","R_Head","R_ArmL","R_LegL"]:
    o=bpy.data.objects[n]; print(n,len(o.data.vertices),len(o.data.polygons), [c.name for c in o.children])
for o in bpy.data.objects:
    if o.parent and o.parent.name.startswith("R_"): print("child",o.name,o.parent.name,o.type)
m=bpy.data.materials["RobotMetal"]; print([ (n.type,n.name) for n in m.node_tree.nodes])
