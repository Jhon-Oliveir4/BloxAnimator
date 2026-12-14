# Animação no Blender (plugin do Cautioned, RBXMonkey 3.1.3)

Scripts que o Claude roda no Blender 5.3 do computador de gravação. Os arquivos `.obj`, `.blend` e `.png` gerados ficam
fora do repositório, numa pasta de trabalho.

## Fluxo (testado em 14/12/2026 com o Bubba)

1. **Studio:** selecionar o ator (a `PrimaryPart` tem que ser a `HumanoidRootPart`; o `MontarElenco` já faz isso).
   No plugin, aba Rigging → DISCONTINUED → primeiro **Export Rig...** → salvar o `.obj`.
   Depois clicar **Clean Meta Parts** e devolver o ator à marca, porque o "Center Rig" leva o ator para a origem.
   - A exportação nova (.rbxm) pede login do Roblox dentro do Blender. Não é usada: o login é do dono.
2. **Esqueleto:** `blender -b --python importar_rig.py -- <rig.obj> <ator.blend>` (9 ossos no R6 do Bubba).
3. **Animar** com a biblioteca `r6.py` (poses com nomes do corpo: `frente`, `lado`, `inclina`, `baixa`, e a `raiz`, que
   leva o corpo inteiro para outro lugar). As ações do DEMO estão em `acoes_demo.py`:
   `blender -b <ator.blend> --python acoes_demo.py -- Bubba_tropecar_e_cair <anim.blend>`.
   - Um rig R6 serve para todo R6 (as juntas têm os mesmos nomes); o Snuffles, em 60%, usa a mesma animação.
   - `apoiar(pose)` sobe ou desce a raiz até o pé encostar no chão. No fim, `corrigir_chao()` passa quadro a quadro e
     tira o pé de dentro do piso entre duas chaves.
   - R6: o ombro e o quadril giram na borda do tronco. Braço para cima vai **à frente** da cabeça (frente 115–168), nunca
     só para o lado: com 145° de lado ele entra na cabeça e no tronco.
4. **Conferir sem olhar:** `acoes_demo.py` já roda `conferir.py` no fim. Ele lista os quadros em que um membro entra em
   outra peça (braço no tronco ou na cabeça, perna na perna) ou o corpo entra no chão. A faixa colada na junta não conta.
   - Na `bubba_bravo.py` antiga ele achou o braço dentro da cabeça e do tronco nos quadros 12–43. No DEMO, as 8 ações
     passam; o grito da Ruby (braços em T) encosta 0,06 stud no ombro.
5. **Conferir olhando:** `render_quadros.py -- <pasta> 0 10 15 ...` renderiza de frente, de lado e em 3/4.
6. **Levar ao Studio sem clicar:** `exportar_para_studio.py -- <anim.json>` usa o mesmo conversor do plugin e grava um
   JSON. No Studio, `require(ServerStorage.BloxAnimator.ImportarAnimacao).Importar(texto)` cria a
   `ServerStorage.BloxAnimator_Animacoes.<Nome>`. O Claude entrega o JSON ao Studio por um servidor local
   (`py -m http.server` em 127.0.0.1) e o desliga no fim.
   - O caminho pelo plugin continua valendo: `servidor_sync.py`, aba Player → Blender Sync → **Connect** →
     **Import Animation...** → **Save Animation to...**.

**Nomes:** `<Personagem>_<ação>` (ou só `<ação>`, para todos) substitui a ação da biblioteca de poses sem mudar o
roteiro: `"anim": "sentar"` para o Bubba toca `Bubba_sentar`. Num `andar`, o `modo` (ex.: `correr_de_desenho`) toca em
laço na velocidade dos passos do personagem. A última pose fica segurada até a próxima ação: quem caiu fica no chão.

O estilo das poses e o ritmo estão no guia 04, seção 6 ("O que as referências fazem no movimento").
