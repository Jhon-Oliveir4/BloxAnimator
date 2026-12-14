"""As ações do episódio DEMO, animadas no rig R6 do Bubba (serve para todo R6: as juntas têm os mesmos nomes).

Uso: blender -b <rig.blend> --python animacoes/blender/acoes_demo.py -- <ação> <saida.blend>
Ações: Bubba_sentar, Bubba_levantar, Bubba_correr_de_desenho, Bubba_tropecar_e_cair, Bubba_rir,
       Ruby_ficar_bravo, Ruby_lancar_chinelo, Snuffles_pose_de_heroi

Como as referências fazem (docs/04, seção 6): pose a pose, estalo de 2 a 4 quadros com passada do ponto, pose
segurada com tremor pequeno; o corpo sai do lugar (a raiz anda) e o pé nunca entra no chão (r6.apoiar).
Os quadros de marca batem com animacoes/biblioteca.json (lá a 60 q/s, aqui a 30): Senta q7, Impacto q8, Batida q5,
Pose q8, Solta q6/q7.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402
from r6 import apoiar, chave, misturar, somar  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# Poses que se repetem (graus e studs)
# ---------------------------------------------------------------------------------------------------------------
DE_PE = {"bd": {"lado": 4}, "be": {"lado": 4}}

# Sentado no sofá da sala: o assento fica 0,55 abaixo do quadril de pé e o encosto 0,9 atrás da marca.
SENTADO = {
    "raiz": {"frente": -0.85, "cima": -0.55},
    "tronco": {"inclina": -4},
    "pd": {"frente": 90, "lado": 3}, "pe": {"frente": 90, "lado": 3},
    "bd": {"frente": 28, "lado": 10}, "be": {"frente": 28, "lado": 10},
}

# Deitado de bruços, braços e pernas abertos ("estrela"), 2,4 studs à frente de onde tropeçou.
ESTRELA = {
    "raiz": {"frente": 2.4},
    "tronco": {"inclina": 90},
    "cabeca": {"baixa": -20},
    "bd": {"frente": 150, "lado": 35}, "be": {"frente": 150, "lado": 35},
    "pd": {"frente": -4, "lado": 14}, "pe": {"frente": -4, "lado": 14},
}

# Bravo de pé (Ruby): braços duros, um pouco para trás e para fora, cabeça baixa encarando.
BRAVA = {
    "tronco": {"inclina": 8},
    "cabeca": {"baixa": 10},
    "bd": {"frente": -14, "lado": 18}, "be": {"frente": -14, "lado": 18},
    "pd": {"lado": 6}, "pe": {"lado": 6},
}


def segurar(q0, q1, pose, graus=2.0, passo=3, juntas=("cabeca", "tronco")):
    """Pose segurada viva: tremor pequeno, alternado (2 a 5 graus nas referências)."""
    r6.tremer(q0, q1, pose, graus=graus, passo=passo, juntas=juntas)


# ---------------------------------------------------------------------------------------------------------------
# Bubba
# ---------------------------------------------------------------------------------------------------------------
def bubba_sentar():
    """Plano 1 e 2 (0 a 4,2 s): cai sentado no sofá (Senta q7), comemora no "Movie time!" (0,9 s), relaxa;
    no plano 2 o rosto vai de NEUTRO a CHOQUE e no CHOQUE (3,0 s) o corpo dá um tranco e fica duro até o fim."""
    r6.nova_acao("Bubba_sentar", 126)
    chave(0, DE_PE)
    antecipa = {"raiz": {"cima": 0.1}, "tronco": {"inclina": 6}, "bd": {"frente": -15, "lado": 12},
                "be": {"frente": -15, "lado": 12}}
    chave(3, antecipa)
    plop = somar(SENTADO, {"raiz": {"cima": -0.12}, "tronco": {"inclina": -10}, "pd": {"frente": 18},
                           "pe": {"frente": 18}, "bd": {"frente": 30, "lado": 25}, "be": {"frente": 30, "lado": 25}})
    chave(7, plop)                                        # Senta
    chave(10, somar(SENTADO, {"raiz": {"cima": 0.06}, "pd": {"frente": -8}, "pe": {"frente": -8}}))
    chave(13, SENTADO)
    segurar(16, 22, SENTADO, graus=1.0)
    # "Movie time!": punhos para cima, à frente da cabeça (nunca para o lado da cabeça: o ombro do R6 gira na borda)
    comemora = somar(SENTADO, {"tronco": {"inclina": 6}, "cabeca": {"baixa": -12},
                               "bd": {"frente": 115, "lado": 22}, "be": {"frente": 115, "lado": 22}})
    chave(25, SENTADO)
    chave(28, somar(comemora, {"bd": {"frente": 12}, "be": {"frente": 12}}))
    chave(30, comemora)
    for i, q in enumerate(range(33, 46, 3)):              # sacode os punhos
        s = 1 if i % 2 == 0 else -1
        chave(q, somar(comemora, {"bd": {"frente": 10 * s}, "be": {"frente": -10 * s}, "cabeca": {"lado": 4 * s}}))
    relaxa = somar(SENTADO, {"tronco": {"inclina": -3}, "cabeca": {"baixa": -4}})
    chave(50, misturar(comemora, relaxa, 1.1))
    chave(53, relaxa)
    segurar(56, 88, relaxa, graus=1.5, passo=4)
    # CHOQUE (3,0 s = q90): tranco para cima, braços abrem, cabeça para trás
    choque = somar(SENTADO, {"raiz": {"cima": 0.18}, "tronco": {"inclina": -6}, "cabeca": {"baixa": -10},
                             "bd": {"frente": 40, "lado": 40}, "be": {"frente": 40, "lado": 40},
                             "pd": {"frente": 8}, "pe": {"frente": 8}})
    chave(89, relaxa)
    chave(91, misturar(relaxa, choque, 1.15))
    chave(93, choque)
    segurar(96, 126, choque, graus=3.0, passo=2, juntas=("cabeca", "bd", "be"))


def bubba_levantar():
    """Plano 3 (0 a 0,4 s): pula do sofá já inclinado para correr. A corrida começa em 0,4 s."""
    r6.nova_acao("Bubba_levantar", 12)
    chave(0, SENTADO)
    chave(4, somar(SENTADO, {"raiz": {"frente": 0.45, "cima": 0.1}, "tronco": {"inclina": 38},
                             "bd": {"frente": -45}, "be": {"frente": -45}, "pd": {"frente": -35}, "pe": {"frente": -35}}))
    pronto = apoiar({"tronco": {"inclina": 22}, "cabeca": {"baixa": -16}, "bd": {"frente": -40, "lado": 15},
                     "be": {"frente": 50, "lado": 15}, "pd": {"frente": 22}, "pe": {"frente": 22}})
    chave(8, somar(pronto, {"raiz": {"cima": 0.2}}))
    chave(12, pronto)


def passo_desenho(lado, voo=0.0):
    """Corrida de desenho (as referências inclinam 25 a 40 graus e jogam os braços longe do corpo)."""
    s = 1 if lado == "D" else -1
    # Passada de 40 graus para cada lado: mais aberta que isso o corpo desce demais e, no vídeo, parece sentado no ar
    # (visto no 1º ensaio do DEMO, 14/12/2026).
    pose = {
        "tronco": {"inclina": 26, "gira": 6 * s},
        "cabeca": {"baixa": -20, "gira": -5 * s},
        # pernas compensam a inclinação do tronco (elas são filhas dele)
        "pd": {"frente": 26 + 40 * s}, "pe": {"frente": 26 - 40 * s},
        "bd": {"frente": -70 * s + 25, "lado": 22}, "be": {"frente": 70 * s + 25, "lado": 22},
    }
    return apoiar(pose, voo)


def bubba_correr():
    """Ciclo de dois passos (em laço; o Diretor acerta a velocidade pelos passos do Bubba)."""
    r6.nova_acao("Bubba_correr_de_desenho", 16, ciclo=True)
    d, e = passo_desenho("D"), passo_desenho("E")
    meio_d = apoiar(misturar(d, e, 0.5), 0.35)  # no meio do passo os dois pés saem do chão
    meio_e = apoiar(misturar(e, d, 0.5), 0.35)
    chave(0, d)
    chave(4, meio_d)
    chave(8, e)
    chave(12, meio_e)
    chave(16, d)


def bubba_tropecar():
    """Plano 3 (1,93 s a 2,6 s e segue segurado): o pé prende, mergulha, bate no chão no Impacto (q8), quica e fica."""
    r6.nova_acao("Bubba_tropecar_e_cair", 40)
    corre = passo_desenho("D")
    chave(0, corre)
    prende = somar(corre, {"raiz": {"frente": 0.5, "cima": 0.35}, "tronco": {"inclina": 18},
                           "pd": {"frente": -75}, "bd": {"frente": 90, "lado": 15}, "be": {"frente": 30, "lado": 20},
                           "cabeca": {"baixa": 8}})
    chave(2, prende)
    mergulho = {"raiz": {"frente": 1.6, "cima": -0.9}, "tronco": {"inclina": 72}, "cabeca": {"baixa": -16},
                "bd": {"frente": 165, "lado": 30}, "be": {"frente": 165, "lado": 30},
                "pd": {"frente": -18, "lado": 8}, "pe": {"frente": -6, "lado": 8}}
    chave(5, mergulho)
    chao = apoiar(ESTRELA)
    chave(8, chao)                                        # Impacto
    quica = somar(chao, {"raiz": {"cima": 0.35, "frente": 0.15}, "pd": {"frente": -35}, "pe": {"frente": -28},
                         "bd": {"lado": 10}, "be": {"lado": 10}, "cabeca": {"baixa": 6}})
    chave(10, quica)
    chave(12, apoiar(somar(ESTRELA, {"raiz": {"frente": 0.15}})))
    pernas = apoiar(somar(ESTRELA, {"raiz": {"frente": 0.15}, "pd": {"frente": -20}}))
    chave(15, pernas)
    final = apoiar(somar(ESTRELA, {"raiz": {"frente": 0.15}}))
    chave(17, final)
    # tremidinha de desenho (a perna treme duas vezes) e fica
    chave(24, final)
    chave(26, apoiar(somar(final, {"pe": {"frente": -12}})))
    chave(28, final)
    chave(30, apoiar(somar(final, {"pe": {"frente": -8}})))
    chave(32, final)
    chave(40, final)


def bubba_rir():
    """Plano 6 (1,8 s): do chão de bruços, rola de costas e ri chutando o ar."""
    r6.nova_acao("Bubba_rir", 54)
    inicio = apoiar(somar(ESTRELA, {"raiz": {"frente": 0.15}}))
    chave(0, inicio)
    de_lado = apoiar(somar(ESTRELA, {"raiz": {"frente": 0.15}, "tronco": {"lado": -90},
                                     "bd": {"frente": -110, "lado": -20}, "pd": {"frente": 20}}))
    chave(5, de_lado)
    # fica no mesmo lugar em que caiu (a raiz da ESTRELA já está 2,4 à frente)
    costas = {"raiz": {"frente": ESTRELA["raiz"]["frente"] + 0.15}, "tronco": {"inclina": 90, "lado": -180},
              "cabeca": {"baixa": -15}}
    def ri(k):
        s = 1 if k % 2 == 0 else -1
        return apoiar(somar(costas, {"pd": {"frente": 60 + 35 * s, "lado": 8}, "pe": {"frente": 60 - 35 * s, "lado": 8},
                                     "bd": {"frente": 120 + 25 * s, "lado": 20}, "be": {"frente": 120 - 25 * s, "lado": 20},
                                     "cabeca": {"lado": 8 * s}, "tronco": {"gira": 4 * s}}))
    chave(9, misturar(de_lado, ri(0), 1.0))
    q = 12
    k = 0
    while q <= 50:
        chave(q, ri(k))
        q += 4
        k += 1
    chave(54, ri(k))


# ---------------------------------------------------------------------------------------------------------------
# Ruby
# ---------------------------------------------------------------------------------------------------------------
def ruby_bravo():
    """Plano 4 (0,3 s a 2,4 s): pisa forte (Batida q5) e, no grito (0,2 s depois), abre os braços em T e treme."""
    r6.nova_acao("Ruby_ficar_bravo", 63)
    chave(0, DE_PE)
    levanta = apoiar({"tronco": {"inclina": -8}, "cabeca": {"baixa": -6}, "pd": {"frente": 50},
                      "bd": {"frente": 35, "lado": 25}, "be": {"frente": 35, "lado": 25}})
    chave(3, levanta)
    pisa = somar(BRAVA, {"tronco": {"inclina": 6}, "bd": {"frente": -8}, "be": {"frente": -8}})
    chave(5, apoiar(pisa))                                # Batida
    grito = apoiar({"tronco": {"inclina": -8}, "cabeca": {"baixa": -16},
                    "bd": {"lado": 84, "frente": 10}, "be": {"lado": 84, "frente": 10},
                    "pd": {"lado": 9}, "pe": {"lado": 9}})
    chave(6, apoiar(pisa))
    chave(8, apoiar(misturar(pisa, grito, 1.12)))
    chave(10, grito)
    segurar(12, 44, grito, graus=3.5, passo=2, juntas=("cabeca", "bd", "be"))
    chave(48, apoiar(misturar(grito, BRAVA, 1.1)))
    chave(51, apoiar(BRAVA))
    segurar(54, 63, apoiar(BRAVA), graus=1.5, passo=3)


def ruby_chinelo():
    """Plano 7 (2 s): arma o braço por cima do ombro, solta (Solta q6/q7) e acompanha o arremesso."""
    r6.nova_acao("Ruby_lancar_chinelo", 60)
    inicio = apoiar(BRAVA)
    chave(0, inicio)
    arma = apoiar({"tronco": {"inclina": -14, "gira": 22}, "cabeca": {"baixa": 4, "gira": -18},
                   "bd": {"frente": 165, "lado": 25}, "be": {"frente": 75, "lado": 12},
                   "pe": {"frente": 28}, "pd": {"frente": -12}})
    chave(4, arma)
    solta = apoiar({"raiz": {"frente": 0.35}, "tronco": {"inclina": 20, "gira": -18}, "cabeca": {"baixa": 6, "gira": 14},
                    "bd": {"frente": 70, "lado": 14}, "be": {"frente": -25, "lado": 18},
                    "pe": {"frente": 30}, "pd": {"frente": -22}})
    chave(7, solta)                                       # Solta
    segue = apoiar({"raiz": {"frente": 0.45}, "tronco": {"inclina": 30, "gira": -24}, "cabeca": {"baixa": 2, "gira": 18},
                    "bd": {"frente": -15, "lado": 18}, "be": {"frente": -35, "lado": 20},
                    "pe": {"frente": 32}, "pd": {"frente": -26}})
    chave(10, segue)
    chave(13, misturar(solta, segue, 0.9))
    volta = apoiar(somar(BRAVA, {"raiz": {"frente": 0.45}, "cabeca": {"baixa": -4}}))
    chave(22, volta)
    segurar(25, 60, volta, graus=1.5, passo=3)


# ---------------------------------------------------------------------------------------------------------------
# Snuffles
# ---------------------------------------------------------------------------------------------------------------
def snuffles_heroi():
    """Plano 5 (2 s): agacha, sobe na pose de herói (Pose q8) com um braço para o céu e segura com vento."""
    r6.nova_acao("Snuffles_pose_de_heroi", 60)
    chave(0, DE_PE)
    agacha = apoiar({"tronco": {"inclina": 26}, "cabeca": {"baixa": 10},
                     "bd": {"frente": -45, "lado": 15}, "be": {"frente": -45, "lado": 15},
                     "pd": {"frente": 55, "lado": 10}, "pe": {"frente": -18, "lado": 10}})
    chave(4, agacha)
    heroi = apoiar({"tronco": {"inclina": -8}, "cabeca": {"baixa": -18, "gira": 10},
                    "bd": {"frente": 168, "lado": 18}, "be": {"frente": -8, "lado": 30},
                    "pd": {"lado": 16}, "pe": {"lado": 16}})
    chave(7, apoiar(misturar(agacha, heroi, 1.12)))
    chave(8, heroi)                                       # Pose
    chave(10, heroi)
    segurar(13, 60, heroi, graus=2.0, passo=3, juntas=("cabeca", "bd"))


ACOES = {
    "Bubba_sentar": bubba_sentar, "Bubba_levantar": bubba_levantar, "Bubba_correr_de_desenho": bubba_correr,
    "Bubba_tropecar_e_cair": bubba_tropecar, "Bubba_rir": bubba_rir,
    "Ruby_ficar_bravo": ruby_bravo, "Ruby_lancar_chinelo": ruby_chinelo, "Snuffles_pose_de_heroi": snuffles_heroi,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    nome, saida = args[0], args[1]
    ACOES[nome]()
    print("CHAO_CORRIGIDO", r6.corrigir_chao())
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=saida)
    print("ACAO_OK", nome, bpy.context.scene.frame_end)
    problemas = r6.conferir()
    print(f"CONFERIDO: {len(problemas)} problema(s)" if problemas else "CONFERIDO: nada atravessa")
    for p in problemas:
        print("  ", p)
