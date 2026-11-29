import bpy
import os

# Render animasi 10 detik (240 frame @ 24fps) untuk video.
# Path relatif terhadap folder script ini (repo root), supaya jalan
# di komputer lokal maupun di GitHub Actions.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE_DIR, "scene.blend"))
scene = bpy.context.scene
os.makedirs(os.path.join(BASE_DIR, "frames"), exist_ok=True)
scene.frame_start = 1
scene.frame_end = 240
for f in range(1, 241):
    scene.frame_set(f)
    scene.render.filepath = os.path.join(BASE_DIR, "frames", "frame_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
    if f % 24 == 0:
        print("RENDERED frame %d / 240" % f)
print("ALL 240 FRAMES DONE")
