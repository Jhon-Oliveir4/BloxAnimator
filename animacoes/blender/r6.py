"""Biblioteca para animar o R6 no Blender (rig importado pelo plugin do Cautioned).

Eixos do rig importado: Z para cima, o personagem olha para -Y, o lado direito dele fica em -X.
As poses usam nomes do corpo, em graus, para ninguém precisar pensar em eixo:

    braço/perna:  frente (+ = levanta para a frente), lado (+ = abre para fora do corpo), gira
    tronco:       inclina (+ = para a frente), lado (+ = deita para a direita dele), gira (+ = vira para a esquerda dele)
    cabeça:       baixa (+ = olha para baixo), lado (+ = inclina para a direita dele), gira (+ = vira para a esquerda dele)
    raiz:         frente, cima, direita (studs): desloca o corpo inteiro (vai para o RootJoint)

Cada junta gira em volta dela mesma (FK): o braço acompanha o tronco.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Euler, Matrix, Vector

FPS = 30
OSSOS = {
    "tronco": "Torso", "cabeca": "Head",
    "bd": "Right Arm", "be": "Left Arm", "pd": "Right Leg", "pe": "Left Leg",
}


def armature():
    return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def _rot_mundo(junta: str, v: dict) -> tuple[float, float, float]:
    """Converte os nomes do corpo em giros (graus) nos eixos do mundo."""
    f, l, g = v.get("frente", 0), v.get("lado", 0), v.get("gira", 0)
    if junta in ("bd", "pd"):
        return (-f, l, g)
    if junta in ("be", "pe"):
        return (-f, -l, -g)
    if junta == "tronco":
        return (v.get("inclina", 0), -v.get("lado", 0), v.get("gira", 0))
    if junta == "cabeca":
        return (v.get("baixa", 0), -v.get("lado", 0), v.get("gira", 0))
    raise KeyError(junta)


def _quat(pb, rx, ry, rz):
    rest = pb.bone.matrix_local.to_3x3()
    r = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
    return (rest.inverted() @ r @ rest).to_quaternion()


def _loc(pb, frente, cima, direita):
    # para a frente = -Y, para cima = +Z, direita dele = -X
    mundo = Vector((-direita, -frente, cima))
    return pb.bone.matrix_local.to_3x3().inverted() @ mundo


_ultimo = {}


def nova_acao(nome: str, quadros: int, ciclo: bool = False):
    _ultimo.clear()
    arm = armature()
    if arm.animation_data is None:
        arm.animation_data_create()
    acao = bpy.data.actions.new(nome)
    arm.animation_data.action = acao
    cena = bpy.context.scene
    cena.render.fps = FPS
    cena.frame_start, cena.frame_end = 0, quadros
    for nome_osso in OSSOS.values():
        arm.pose.bones[nome_osso].rotation_mode = "QUATERNION"
    acao["ciclo"] = ciclo
    return acao


def _por(pose: dict):
    arm = armature()
    for junta, osso in OSSOS.items():
        pb = arm.pose.bones[osso]
        pb.rotation_quaternion = _quat(pb, *_rot_mundo(junta, pose.get(junta, {})))
    r = pose.get("raiz", {})
    pb = arm.pose.bones["Torso"]
    pb.location = _loc(pb, r.get("frente", 0), r.get("cima", 0), r.get("direita", 0))


def ponto_mais_baixo(pose: dict) -> float:
    """Altura (studs) do ponto mais baixo do corpo nesta pose."""
    arm = armature()
    # sem a ação ligada, senão o Blender recalcula as chaves já postas por cima da pose de teste
    dados = arm.animation_data
    acao = dados.action if dados else None
    slot = getattr(dados, "action_slot", None) if dados else None
    if acao:
        dados.action = None
    _por(pose)
    bpy.context.view_layer.update()
    baixo = _baixo_agora()
    if acao:
        dados.action = acao
        if slot is not None:
            dados.action_slot = slot
    return baixo


def _baixo_agora() -> float:
    partes = _objetos_partes()
    return min((o.matrix_world @ Vector(c)).z for o in partes.values() for c in o.bound_box)


def corrigir_chao(tolerancia: float = 0.02, voltas: int = 3) -> int:
    """Entre duas chaves a curva pode levar o pé para dentro do piso. Passa quadro a quadro e, onde o corpo
    afunda, põe uma chave só na posição da raiz subindo o que falta. Devolve quantas chaves pôs."""
    cena = bpy.context.scene
    pb = armature().pose.bones["Torso"]
    postas = 0
    for _ in range(voltas):
        mexeu = False
        for q in range(cena.frame_start, cena.frame_end + 1):
            cena.frame_set(q)
            baixo = _baixo_agora()
            if baixo < -tolerancia:
                pb.location = pb.location + _loc(pb, 0, -baixo, 0)
                pb.keyframe_insert("location", frame=q)
                postas += 1
                mexeu = True
        if not mexeu:
            break
    return postas


def apoiar(pose: dict, altura: float = 0.0) -> dict:
    """Mesma pose, com a raiz subida ou descida até o ponto mais baixo do corpo ficar em 'altura' (0 = no chão).
    É o que impede o pé de entrar no piso ou o corpo de flutuar quando o tronco inclina, deita ou agacha."""
    baixo = ponto_mais_baixo(pose)
    r = dict(pose.get("raiz", {}))
    r["cima"] = r.get("cima", 0) + altura - baixo
    nova = {j: dict(v) for j, v in pose.items()}
    nova["raiz"] = r
    return nova


def chave(quadro: float, pose: dict, interp: str = "BEZIER"):
    """pose = {"tronco": {...}, "bd": {...}, ..., "raiz": {"frente":..,"cima":..,"direita":..}}; o que faltar é repouso."""
    arm = armature()
    _por(pose)
    for osso in OSSOS.values():
        pb = arm.pose.bones[osso]
        # q e -q são o mesmo giro, mas a curva entre eles passaria pelo zero: mantém o sinal da chave anterior
        antes = _ultimo.get(osso)
        if antes is not None and antes.dot(pb.rotation_quaternion) < 0:
            pb.rotation_quaternion = -pb.rotation_quaternion
        _ultimo[osso] = pb.rotation_quaternion.copy()
        pb.keyframe_insert("rotation_quaternion", frame=quadro)
    arm.pose.bones["Torso"].keyframe_insert("location", frame=quadro)
    if interp != "BEZIER":
        _interp_no_quadro(quadro, interp)


def _curvas(acao):
    if hasattr(acao, "fcurves") and len(acao.fcurves):
        return list(acao.fcurves)
    # Blender 4.4+: ações em camadas
    curvas = []
    for camada in getattr(acao, "layers", []):
        for faixa in camada.strips:
            for bag in faixa.channelbags:
                curvas += list(bag.fcurves)
    return curvas


def _interp_no_quadro(quadro, interp):
    acao = armature().animation_data.action
    for fc in _curvas(acao):
        for k in fc.keyframe_points:
            if abs(k.co.x - quadro) < 1e-4:
                k.interpolation = interp


def misturar(a: dict, b: dict, t: float) -> dict:
    """Pose entre a e b (t de 0 a 1; pode passar de 1 para exagerar)."""
    r = {}
    for junta in set(a) | set(b):
        va, vb = a.get(junta, {}), b.get(junta, {})
        r[junta] = {k: va.get(k, 0) + (vb.get(k, 0) - va.get(k, 0)) * t for k in set(va) | set(vb)}
    return r


def somar(base: dict, extra: dict) -> dict:
    r = {j: dict(v) for j, v in base.items()}
    for j, v in extra.items():
        alvo = r.setdefault(j, {})
        for k, x in v.items():
            alvo[k] = alvo.get(k, 0) + x
    return r


def estalo(q0: float, de: dict, para: dict, quadros: int = 3, passa: float = 0.12, volta: int = 2) -> float:
    """O estalo das referências: chega em 'quadros', passa do ponto ('passa' da distância) e volta em 'volta'.
    Devolve o quadro em que a pose assenta."""
    chave(q0, de)
    chave(q0 + quadros, misturar(de, para, 1 + passa))
    chave(q0 + quadros + volta, para)
    return q0 + quadros + volta


def tremer(q0: float, q1: float, pose: dict, graus: float = 3.0, passo: int = 2, juntas=("cabeca",)) -> float:
    """Segura a pose tremendo (cabeça e o que mais for pedido), alternando o lado a cada 'passo' quadros."""
    i = 0
    q = q0
    while q <= q1:
        s = 1 if i % 2 == 0 else -1
        extra = {}
        for j in juntas:
            if j == "cabeca":
                extra[j] = {"lado": s * graus, "gira": s * graus * 0.5}
            elif j == "tronco":
                extra[j] = {"lado": s * graus * 0.5}
            else:
                extra[j] = {"frente": s * graus}
        chave(q, somar(pose, extra))
        q += passo
        i += 1
    return q1


# ---------------------------------------------------------------------------------------------------------------
# Conferência: membro atravessando membro, e corpo atravessando o chão
# ---------------------------------------------------------------------------------------------------------------
PARTES = ["Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
# Peças que se mexem e o que elas não podem atravessar. No R6 o ombro e o quadril giram na borda do tronco, então o
# canto de cima do braço (e da perna) sempre entra um pouco no tronco quando abre: essa faixa perto da junta não conta
# ("junta": quanto da ponta presa fica de fora da conferência).
MOVEIS = {
    "Right Arm": {"contra": ["Head", "Torso", "Left Arm", "Left Leg", "Right Leg"], "junta": 0.7},
    "Left Arm": {"contra": ["Head", "Torso", "Right Arm", "Left Leg", "Right Leg"], "junta": 0.7},
    "Right Leg": {"contra": ["Head", "Left Leg"], "junta": 0.6},
    "Left Leg": {"contra": ["Head", "Right Leg"], "junta": 0.6},
    "Head": {"contra": ["Torso"], "junta": 0.25},
}


def _objetos_partes():
    achados = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            for p in PARTES:
                if o.name == p or o.name.startswith(p + "."):
                    achados.setdefault(p, o)
    return achados


def _limites(o):
    bb = [Vector(c) for c in o.bound_box]
    return Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])


def _amostras(o, junta, cabeca_baixo=False, n=(3, 3, 7)):
    """Pontos dentro da peça (coordenadas locais), sem a faixa presa na junta."""
    lo, hi = _limites(o)
    pts = []
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                p = Vector((lo.x + (hi.x - lo.x) * (i + 0.5) / n[0], lo.y + (hi.y - lo.y) * (j + 0.5) / n[1],
                            lo.z + (hi.z - lo.z) * (k + 0.5) / n[2]))
                if cabeca_baixo and p.z < lo.z + junta:
                    continue
                if not cabeca_baixo and p.z > hi.z - junta:
                    continue
                pts.append(p)
    return pts


def _profundidade(ponto_mundo, o, folga):
    """Quanto o ponto está dentro da caixa de 'o' (0 = fora). 'folga' desconta a casca: encostar pode."""
    lo, hi = _limites(o)
    p = o.matrix_world.inverted() @ ponto_mundo
    escala = o.matrix_world.to_scale()
    d = min(min(p[i] - lo[i], hi[i] - p[i]) * escala[i] for i in range(3))
    return max(0.0, d - folga)


def conferir(folga: float = 0.06, chao: float = -0.05, quadros=None) -> list[str]:
    """Roda a ação e lista os quadros com membro atravessando outra peça ou o corpo abaixo do chão (z < 'chao').
    Junta problemas seguidos da mesma dupla numa linha só (q10-q14)."""
    cena = bpy.context.scene
    partes = _objetos_partes()
    faltando = [p for p in PARTES if p not in partes]
    if faltando:
        return [f"partes não achadas no .blend: {faltando}"]
    amostras = {p: _amostras(partes[p], d["junta"], cabeca_baixo=(p == "Head")) for p, d in MOVEIS.items()}
    achados = {}
    for q in (quadros or range(cena.frame_start, cena.frame_end + 1)):
        cena.frame_set(q)
        for p, d in MOVEIS.items():
            mw = partes[p].matrix_world
            mundo = [mw @ x for x in amostras[p]]
            for alvo in d["contra"]:
                prof = max((_profundidade(x, partes[alvo], folga) for x in mundo), default=0.0)
                if prof > 0:
                    achados.setdefault((p, alvo), []).append((q, prof))
        baixo = min((o.matrix_world @ Vector(c)).z for o in partes.values() for c in o.bound_box)
        if baixo < chao:
            achados.setdefault(("corpo", "chão"), []).append((q, -baixo))
    linhas = []
    for (a, b), lista in achados.items():
        grupos = []
        for q, prof in lista:
            if grupos and q == grupos[-1][1] + 1:
                grupos[-1][1] = q
                grupos[-1][2] = max(grupos[-1][2], prof)
            else:
                grupos.append([q, q, prof])
        for ini, fim, pior in grupos:
            linhas.append((ini, f"q{ini}-q{fim}: {a} atravessa {b} (até {pior:.2f} stud)"))
    return [t for _, t in sorted(linhas)]
