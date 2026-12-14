"""Renderiza quadros da animação (frente e 3/4) num PNG lado a lado. Uso: blender -b x.blend --python render_quadros.py -- <pasta> q1 q2 ..."""
import math
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
PASTA, QUADROS = a[0], [int(x) for x in a[1:]]
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.display.shading.light = "STUDIO"
scn.display.shading.color_type = "TEXTURE"
scn.render.resolution_x, scn.render.resolution_y = 300, 420
scn.render.film_transparent = False

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 9.5
cam = bpy.data.objects.new("cam", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam


def apontar(pos, alvo):
    cam.location = pos
    d = Vector(alvo) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for q in QUADROS:
    scn.frame_set(q)
    for nome, pos in (("frente", (0, -20, 3.2)), ("34", (14, -14, 6))):
        apontar(pos, (0, 0, 3.2))
        scn.render.filepath = os.path.join(PASTA, f"q{q:03d}_{nome}.png")
        bpy.ops.render.render(write_still=True)
print("RENDER_OK")
