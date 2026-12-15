"""Importa o .obj exportado pelo plugin do Cautioned, gera o armature R6 e salva o .blend.

Uso (sem --factory-startup, porque precisa da extensão instalada):
    blender -b --python importar_rig.py -- <rig.obj> <saida.blend>
"""
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
OBJ, BLEND = args[0], args[1]
MOD = "bl_ext.user_default.roblox_animations_importer_exporter"

# Cena vazia
bpy.ops.wm.read_homefile(use_empty=True)
scn = bpy.context.scene
scn.render.fps = 30

r = bpy.ops.object.rbxanims_importmodel(filepath=OBJ)
print("IMPORT", r)

arms = [o for o in scn.objects if o.type == "ARMATURE"]
if not arms:
    metas = [o.name for o in scn.objects if "RigMeta" in o and o.name.startswith("__")]
    print("METAS", metas)
    creation = sys.modules[MOD + ".rig.creation"]
    creation.create_rig("LOCAL_YAXIS_EXTEND", metas[0])
    arms = [o for o in scn.objects if o.type == "ARMATURE"]

for a in arms:
    print("ARMATURE", a.name, "ossos:", [b.name for b in a.data.bones])
print("OBJETOS", len(scn.objects), sorted({o.type for o in scn.objects}))

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("SALVO", BLEND)
