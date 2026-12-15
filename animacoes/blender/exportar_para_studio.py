"""Converte a ação do .blend no formato do plugin do Cautioned e grava um JSON pequeno para o Studio.

Uso: blender -b <animacao.blend> --python animacoes/blender/exportar_para_studio.py -- <saida.json> [nome]

É o mesmo conversor que o botão "Import Animation" do plugin usa (serialize), só que sem precisar clicar:
o JSON vai para o Studio pelo studio/ImportarAnimacao.luau. Cada quadro-chave tem, por peça, os 12 números do
CFrame (posição e giro em relação à junta), o estilo e a direção da curva.
"""
import json
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
SAIDA = args[0]
MOD = "bl_ext.user_default.roblox_animations_importer_exporter"
ser = sys.modules[MOD + ".animation.serialization"]

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
acao = arm.animation_data.action
nome = args[1] if len(args) > 1 else acao.name
dados = ser.serialize(arm)


def arredonda(v):
    return [round(x, 5) for x in v]


saida = {
    "nome": nome,
    "laco": bool(acao.get("ciclo", False)),
    "dur": dados["t"],
    "kfs": [
        {"t": round(k["t"], 5), "kf": {p: [arredonda(v[0]), v[1], v[2]] for p, v in k["kf"].items()}}
        for k in dados["kfs"]
    ],
}
with open(SAIDA, "w", encoding="utf-8") as f:
    json.dump(saida, f, separators=(",", ":"))
print("EXPORTADO", nome, "quadros-chave", len(saida["kfs"]), "duração", saida["dur"], "bytes", os.path.getsize(SAIDA))
