"""Animação de teste no estilo das referências: Bubba bravo (pose a pose, estalo e pausa com tremor).

Eixos no Blender depois da importação: Z para cima, o personagem olha para -Y, braço direito em -X.
As rotações abaixo são em graus, nos eixos do mundo, em volta da junta de cada osso (FK).
Uso: blender -b <bubba.blend> --python anim_birra.py -- <saida.blend>
"""
import math
import sys

import bpy
from mathutils import Euler, Matrix

SAIDA = sys.argv[sys.argv.index("--") + 1]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scn = bpy.context.scene
scn.render.fps = 30
scn.frame_start, scn.frame_end = 0, 72

if arm.animation_data is None:
    arm.animation_data_create()
acao = bpy.data.actions.new("Bubba_Bravo")
arm.animation_data.action = acao


def quat_mundo(osso, rx=0.0, ry=0.0, rz=0.0):
    """Rotação dada nos eixos do mundo, convertida para o espaço de repouso do osso."""
    rest = osso.bone.matrix_local.to_3x3()
    r = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
    return (rest.inverted() @ r @ rest).to_quaternion()


NOMES = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
for n in NOMES:
    arm.pose.bones[n].rotation_mode = "QUATERNION"

# pose: {osso: (rx, ry, rz)}
REPOUSO = {n: (0, 0, 0) for n in NOMES}


def pose(**k):
    p = dict(REPOUSO)
    mapa = {"tronco": "Torso", "cabeca": "Head", "bd": "Right Arm", "be": "Left Arm", "pd": "Right Leg", "pe": "Left Leg"}
    for chave, v in k.items():
        p[mapa[chave]] = v
    return p


ANTECIPA = pose(tronco=(-8, 0, 0), cabeca=(8, 0, 0), bd=(20, -10, 0), be=(20, 10, 0))
# No R6 a junta do ombro fica na borda do tronco: 180° põe o braço na frente da cabeça. O "V" das referências é ~145°.
BRACOS_CIMA_PASSA = pose(tronco=(10, 0, 0), cabeca=(-22, 0, 0), bd=(0, 156, 0), be=(0, -156, 0))
BRACOS_CIMA = pose(tronco=(7, 0, 0), cabeca=(-18, 0, 0), bd=(0, 145, 0), be=(0, -145, 0))
PERNA_SOBE = pose(tronco=(4, 0, 0), cabeca=(-10, 0, 0), bd=(-30, 30, 0), be=(-30, -30, 0), pd=(-45, 0, 0))
PISA_PASSA = pose(tronco=(18, 0, 0), cabeca=(12, 0, 0), bd=(-55, 12, 0), be=(-55, -12, 0), pd=(4, 0, 0), pe=(-4, 0, 0))
PISA = pose(tronco=(14, 0, 0), cabeca=(8, 0, 0), bd=(-45, 10, 0), be=(-45, -10, 0))


def chave(quadro, p, interp="BEZIER"):
    for n, (rx, ry, rz) in p.items():
        pb = arm.pose.bones[n]
        pb.rotation_quaternion = quat_mundo(pb, rx, ry, rz)
        pb.keyframe_insert("rotation_quaternion", frame=quadro)


def tremor(p, quadro, i, graus=4):
    """Mesma pose com a cabeça e os braços tremendo (alterna o lado a cada chave)."""
    s = 1 if i % 2 == 0 else -1
    q = dict(p)
    rx, ry, rz = q["Head"]
    q["Head"] = (rx, ry, rz + s * graus)
    for n in ("Right Arm", "Left Arm"):
        rx, ry, rz = q[n]
        q[n] = (rx + s * graus * 0.6, ry, rz)
    chave(quadro, q)


chave(0, REPOUSO)
chave(6, REPOUSO)            # parado lendo a situação
chave(10, ANTECIPA)          # antecipação (4 quadros)
chave(13, BRACOS_CIMA_PASSA) # estalo em 3 quadros, passando do ponto
chave(15, BRACOS_CIMA)       # volta
for i, q in enumerate(range(17, 41, 2)):  # pausa de ~0,8 s tremendo
    tremor(BRACOS_CIMA, q, i)
chave(42, BRACOS_CIMA)
chave(46, PERNA_SOBE)        # sobe a perna (antecipação da pisada)
chave(49, PISA_PASSA)        # pisada: estala em 3 quadros
chave(51, PISA)
chave(64, PISA)              # segura a pisada
chave(72, REPOUSO)

bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
print("ANIM_OK", acao.name, "quadros", scn.frame_start, scn.frame_end, "curvas", len(acao.fcurves) if hasattr(acao, "fcurves") else "?")
