# Animação no Blender (plugin do Cautioned, RBXMonkey 3.1.3)

Scripts que o Claude roda no Blender 5.3 do computador de gravação. Os arquivos `.obj`, `.blend` e `.png` gerados ficam
fora do repositório, numa pasta de trabalho.

## Fluxo (testado em 14/12/2026 com o Bubba)

1. **Studio:** selecionar o ator (a `PrimaryPart` tem que ser a `HumanoidRootPart`; o `MontarElenco` já faz isso).
   No plugin, aba Rigging → DISCONTINUED → primeiro **Export Rig...** → salvar o `.obj`.
   Depois clicar **Clean Meta Parts** e devolver o ator à marca, porque o "Center Rig" leva o ator para a origem.
   - A exportação nova (.rbxm) pede login do Roblox dentro do Blender. Não é usada: o login é do dono.
2. **Esqueleto:** `blender -b --python importar_rig.py -- <rig.obj> <ator.blend>` (9 ossos no R6 do Bubba).
3. **Animar:** um script por animação, como `bubba_bravo.py`:
   `blender -b <ator.blend> --python bubba_bravo.py -- <anim.blend>`.
   - Eixos: Z para cima, o personagem olha para −Y, o braço direito fica em −X. As rotações são em graus nos eixos do
     mundo, em volta da junta.
   - R6: o ombro gira na borda do tronco. "Braço reto para cima" é ~145°; com 180° o braço tapa a cabeça.
4. **Conferir:** `blender -b <anim.blend> --python render_quadros.py -- <pasta> 0 10 15 ...` renderiza os quadros de
   frente e em 3/4.
5. **Levar ao Studio:** `blender <anim.blend> --python servidor_sync.py` abre o Blender com o servidor em
   `127.0.0.1:31337`.
   - No plugin, aba Player → Blender Sync: **Connect**, depois **Import Animation...**.
   - Animation Name → **Save Animation to...**: grava o KeyframeSequence em `<ator>.AnimSaves`.
   - Mover o KeyframeSequence para `ServerStorage.BloxAnimator_Animacoes` com `Loop = false`. O roteiro toca com
     `"anim": "ks:<Nome>"`.

O estilo das poses e o ritmo estão no guia 04, seção 6 ("O que as referências fazem no movimento").
