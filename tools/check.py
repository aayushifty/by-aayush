import bpy, sys
sc=bpy.context.scene; r=sc.render
r.resolution_percentage=int(sys.argv[-1]) if len(sys.argv[sys.argv.index('--')+1:])>1 else 50; sc.cycles.samples=16
frames=[int(a) for a in sys.argv[sys.argv.index('--')+1].split(',')]
for f in frames:
    [sc.frame_set(k) for k in range(1,f)]; sc.frame_set(f); r.filepath=f'//check_v3/c_{f:04d}.png'; bpy.ops.render.render(write_still=True)
