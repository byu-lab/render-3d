import bpy

bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/render-3d-repo/scene.blend")
scene = bpy.context.scene
for f in (1, 25, 50, 75, 100):
    scene.frame_set(f)
    scene.render.filepath = "/home/hatch/workspace/render-3d-repo/frames/frame_%04d.png" % f
    bpy.ops.render.render(write_still=True)
    print("RENDERED frame %d" % f)
print("ALL FRAMES DONE")
