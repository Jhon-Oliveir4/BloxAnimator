"""Um comando para o episódio inteiro (docs/08, seção 3). Para no primeiro erro e diz o que fazer.

  python montagem/produzir.py vertical --help
      render vertical BANANA_PT por amostras da cena, com cache e NVENC.

  python montagem/produzir.py sons
      gera a biblioteca de sons (gerar_sons.py) e mede o ataque de cada arquivo (preparar_sons.py).

  python montagem/produzir.py compilar EP001
      roteiro -> saida/EP001/ (EP001.json, EP001.luau, vozes). Confere as regras antes de gravar.

  python montagem/produzir.py gravar EP001 iniciar|parar
      liga ou desliga a gravação do OBS (o Play/Run do Studio é dado pelo Claude, pelo MCP, ou por você).

  python montagem/produzir.py montar EP001 --tomada <gravacao.mp4> [--registro <saida_do_studio.txt>]
      confere a gravação, monta o vídeo final e o corte curto, e roda as conferências.

  python montagem/produzir.py tudo EP001 --tomada <gravacao.mp4> [--registro <saida_do_studio.txt>]
      compilar + montar.

  python montagem/produzir.py metricas [--inicio AAAA-MM-DD] [--sem-video]
      lê as planilhas de metricas/entrada/, analisa e grava em saida/metricas/: relatorio.md (melhorias, tendências,
      referências e a agenda proposta), para_o_claude.md e videos.csv. Não cria nada para publicar.

  python montagem/produzir.py agenda [--inicio AAAA-MM-DD] [--sem-video]
      o mesmo, e cria uma pasta por envio em envios/ (vídeo, publicar.txt e publicar.json).

  python montagem/produzir.py publicado envios/<pasta> --id <id do vídeo> [--link <url>]
      registra em metricas/publicados.json o que foi publicado (título, hashtags, horário e teste usados).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import compilar_episodio  # noqa: E402
import gerar_sons  # noqa: E402
import montar_short  # noqa: E402
import obs_controle  # noqa: E402

sys.path.insert(0, os.path.join(RAIZ, "metricas"))
import agenda as metricas_agenda  # noqa: E402
import rodar as metricas_rodar  # noqa: E402


def metricas(criar_pastas: bool, inicio: str | None, sem_video: bool) -> None:
    import datetime as dt
    r = metricas_rodar.rodar(RAIZ, criar_pastas, dt.date.fromisoformat(inicio) if inicio else None, not sem_video)
    print(f"Pauta: {r['pauta']}")
    for av in r["avisos"]:
        print(" aviso:", av)
    print(f"{r['videos']} vídeos analisados ({r['jovens']} com menos de 48 h ficaram de fora).")
    print(f"Relatório: {r['relatorio']}\nPara o Claude: {r['claude']}")
    print(f"Agenda: {len(r['envios'])} envios" + (f", {len(r['pastas'])} pastas criadas em envios/" if r["pastas"] else ""))


def compilar(ep: str) -> str:
    fonte = os.path.join(RAIZ, "episodios", f"{ep}.json")
    if not os.path.exists(fonte):
        raise SystemExit(f"Não achei {fonte}")
    comp, pasta = compilar_episodio.compilar_arquivo(fonte, None, False)
    for av, n in compilar_episodio.contar_repetidos(comp["avisos"]):
        print(" aviso:", av + (f" (x{n})" if n > 1 else ""))
    if comp["erros"]:
        print("\nO ROTEIRO TEM ERROS:")
        for e in comp["erros"]:
            print(" -", e)
        raise SystemExit(1)
    print(f"{ep}: {comp['duracao']} s compilado em {pasta}. Pronto para gravar.")
    print(f"No Studio: o conteúdo de {ep}.luau vai em ServerStorage.BloxAnimator_Episodios.{ep} (ModuleScript).")
    return os.path.join(pasta, f"{ep}.json")


def montar(ep: str, tomada: str, registro: str | None) -> None:
    comp = os.path.join(RAIZ, "saida", ep, f"{ep}.json")
    if not os.path.exists(comp):
        raise SystemExit(f"Compile antes: python montagem/produzir.py compilar {ep}")
    rel = montar_short.montar(comp, tomada, None, registro)
    probs = rel["conferencia"]["problemas"]
    print(json.dumps({k: rel[k] for k in ("final", "claquete_fim", "tempo_real") if k in rel}, ensure_ascii=False, indent=1))
    if probs:
        print("\nO VÍDEO NÃO PASSOU:")
        for x in probs:
            print(" -", x)
        raise SystemExit(1)
    print("\nPronto. Assista no celular (alto-falante a 50 % e fone) antes de postar.")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["vertical"]:
        import render_vertical
        del sys.argv[1]
        return render_vertical.main()
    p = argparse.ArgumentParser(description="Produção de um episódio do BloxAnimator", epilog=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("etapa", choices=["sons", "compilar", "gravar", "montar", "tudo", "metricas", "agenda", "publicado"])
    p.add_argument("ep", nargs="?", help="ex.: EP001")
    p.add_argument("acao", nargs="?", choices=["iniciar", "parar", "estado"], help="só para 'gravar'")
    p.add_argument("--tomada")
    p.add_argument("--registro")
    p.add_argument("--inicio", help="primeiro dia da agenda (padrão: amanhã)")
    p.add_argument("--sem-video", action="store_true", help="planeja também episódios ainda sem vídeo montado")
    p.add_argument("--id", help="id do vídeo publicado (para 'publicado')")
    p.add_argument("--link")
    a = p.parse_args()
    if a.etapa in ("metricas", "agenda"):
        metricas(a.etapa == "agenda", a.inicio, a.sem_video)
        return
    if a.etapa == "publicado":
        if not a.ep or not a.id:
            raise SystemExit("Uso: produzir.py publicado envios/<pasta> --id <id do vídeo>")
        item = metricas_agenda.registrar_publicado(RAIZ, a.ep, a.id, a.link)
        print(f"Registrado: {item['episodio']} no {item['plataforma']} ({item['horario']})")
        return
    if a.etapa == "sons":
        pasta = os.path.join(RAIZ, "sons")
        print(f"{gerar_sons.gerar(pasta)} arquivos gerados em {pasta}")
        import subprocess
        subprocess.run([sys.executable, "-I", os.path.join(AQUI, "preparar_sons.py"), pasta], check=True)
        return
    if not a.ep:
        raise SystemExit("Falta o episódio (ex.: EP001)")
    if a.etapa == "compilar":
        compilar(a.ep)
    elif a.etapa == "gravar":
        print(json.dumps(obs_controle.executar(a.acao or "estado"), ensure_ascii=False))
    else:
        if not a.tomada:
            raise SystemExit("Falta --tomada <arquivo do OBS>")
        if a.etapa == "tudo":
            compilar(a.ep)
        montar(a.ep, a.tomada, a.registro)


if __name__ == "__main__":
    main()
