# Identidade visual permanente · TREINO-v1

“Quem treinou quem?” é o mestre visual de todas as novas animações do BloxAnimator, incluindo séries, memes, trailers e cortes. Preservar a aparência dos personagens recorrentes, os figurinos e a geografia de cada série. Aplicar a mesma linguagem visual em qualquer renderizador.

![Bubba dá uma ordem, Snuffles reage, Ruby salta e o cão encerra a cena de óculos](treino-v1.jpg)

## Direção e aprovação

1. **Formas e elenco.** Combinar volumes 3D em blocos com bordas arredondadas. Separar olhos, sobrancelhas e boca para permitir reações independentes. Manter o bigode e a camisa mostarda de Bubba, o coque com lápis e o vermelho de Ruby, o lenço e o pelo caramelo de Snuffles. Usar a paleta de [estilo.json](../montagem/estilo.json) como referência para novos elencos.
2. **Luz e cenário.** Luz principal quente no alto à esquerda, preenchimento suave e recorte nas bordas. Usar contraste entre tons frios do ambiente e quentes do elenco. Conferir sombras sob pés, patas e móveis. Preservar a leitura da silhueta em ambientes novos.
3. **Atuação e câmera.** Mostrar a intenção pelo olhar antes do gesto. Antecipar, acelerar, absorver o impacto e recuperar o equilíbrio. Variar poses e duração das pausas. Usar plano aberto para situar a ação, close para a reação e contraplongée quando o poder muda de mãos. Adaptar a sequência à história.
4. **Texto e áudio.** Para palavras de impacto, usar Arial Black, amarelo ou branco, contorno ameixa e entrada rápida com leve ressalto. Conferir sobreposição com a interface do celular. Preservar diálogos e legendas da série. Sincronizar efeitos ao contato e deixar espaço para a piada.
5. **Revisão.** Comparar lado a lado abertura, reação, contato e desfecho com a prancha acima. Rever sem áudio e em velocidade reduzida. Corrigir cortes de rosto, objetos atravessados, pés deslizando e falas encobertas. Exportar em 1080 × 1920, 60 quadros reais por segundo, áudio estéreo 48 kHz.

## Reprodução e manutenção

A pauta e os arquivos JSON e Luau compilados identificam o padrão. A montagem aplica as cores e medidas de texto de impacto. A construção de personagens, iluminação e atuação exige direção de cena em cada projeto. O renderizador de referência contém os seis planos de TREINO e sua mixagem original.

Na raiz do repositório, em Windows com Python, NumPy, ModernGL, Pillow, OpenCV, OpenGL 3.3, Arial Black e FFmpeg disponíveis, execute:

```powershell
python montagem/treino/reproduzir.py --previa
python montagem/treino/reproduzir.py
```

A primeira opção cria a prancha. A segunda recompila as vozes e produz o vídeo em `saida/referencia/TREINO/TREINO-v1.mp4`. Os arquivos gerados ficam separados da entrega aprovada. Para outros roteiros, usar [a cena](../montagem/treino/filme.py) e [a trilha](../montagem/treino/som.py) como referência de implementação. A duração de 11,2 s e a piada pertencem apenas a este meme.

## Horários para testar no Brasil

Em horário de Brasília, testar [Shorts na sexta às 16h, 18h ou 19h](https://buffer.com/resources/best-time-to-post-on-youtube/), [TikTok no domingo às 9h ou 13h](https://buffer.com/resources/best-time-to-post-on-tiktok/) e [Reels na quarta ou quinta entre 18h e 23h](https://buffer.com/resources/when-is-the-best-time-to-post-on-instagram/). As amostras são gerais. Os dados de Instagram combinam formatos.

Comparar publicações semelhantes em dias equivalentes por pelo menos 48 horas, respeitando o intervalo da agenda. Acompanhar retenção e compartilhamentos por mil além das visualizações. Priorizar as métricas do próprio perfil e [a atividade dos espectadores nos últimos 28 dias](https://support.google.com/youtube/answer/9314416?hl=pt-BR).
