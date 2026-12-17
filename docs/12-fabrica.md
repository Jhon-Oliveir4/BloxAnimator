# Política editorial do BloxAnimator

Aplicar [TREINO-v1](13-identidade.md) em toda criação e comparar a prévia com a prancha antes da entrega.

## Continuidade e duração

O Contador e Nesse Mundo têm precedência. Os projetos dessas séries ficam em JhonStudio, fora deste repositório. Conferir o último episódio e os arcos antes de continuar. Não duplicar a automação de O Contador. Manter **Família Blitz — A Máquina dos Desejos** em reserva até confirmar a conclusão de todas as séries atuais. Atualizar ATIVAS em metricas/editorial.py só após a confirmação.

Cada JSON em episodios/ usa `formato` principal por padrão. O compilador soma os planos e exige pelo menos 61 s. Se a história acabar antes, classificar como meme ou divulgação e preservar o ritmo. Valores aceitos para peças curtas são `meme`, `divulgacao` e `teste`. O campo legado teste continua válido. Manter corteCurto para versões promocionais.

- [Shorts](https://support.google.com/youtube/answer/15424877) aceita até 180 s em vídeo quadrado ou vertical. Conferir direitos de áudio, especialmente acima de um minuto.
- Para versões acima de 180 s usar `"destinos":["tiktok"]`. O teto de upload adotado é 3.600 s conforme [referência secundária](https://renderhour.com/blog/tiktok-video-length-limit-2026). Conferir a [ajuda do TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/camera-tools) e a conta antes do envio. O limite de gravação no aplicativo é diferente.
- Sem destinos explícitos, manter a distribuição do plano e teto comum de 180 s. Para Instagram esse teto é editorial. A agenda alterna um capítulo por série e uma peça avulsa por rodada. Informar `serie` e `ordem` inteira no episódio. Um capítulo cadastrado sem vídeo final ou publicacao bloqueia os seguintes na fila real.

## Ciclo diário

1. Consultar `python metricas/contexto.py` para obter o destaque histórico por canal. A automação local das 8h pesquisa vídeos recentes públicos no YouTube Shorts, TikTok e Reels. Revisitar vídeos em alta. Registrar apenas evidência verificável em metricas/observacoes.jsonl, um objeto por linha com rede (youtube, tiktok ou instagram), url canônica HTTPS, em (ISO 8601 com fuso) e views inteiras. Não converter números arredondados. Sem acesso, declarar a lacuna.
2. Seguir metricas/ideias.json para propor ideias em metricas/ideias_locais.json. Título igual substitui a proposta original. Marcar concluido como verdadeiro para retirá-la. Justificar notas de 1 a 5 em justificativa. A prioridade soma 4×potencial, 3×relevância, 4×originalidade e 3×urgência, desconta 2×custo e ajusta pelo crescimento e pelo histórico próprio.
3. Rodar `python montagem/produzir.py metricas`. Ler saida/metricas/pauta.md e consultar fila.json apenas para detalhes. Duas coletas com intervalo de 1 a 72 h dão visualizações/hora. Três permitem comparar velocidades. O impulso chega a 20 pontos conforme posição na rede e aceleração. Dados com 72 h sem atualização perdem o bônus. O radar considera 14 dias.
4. Escrever um roteiro original por oportunidade relevante. Usar as referências para estudar mecanismos como contraste de escala, inversão de papéis ou regra absurda. Não reproduzir personagens protegidos, falas, áudios ou cenas. Validar com `python montagem/compilar_episodio.py episodios/TREINO.json --sem-sons`, trocando o caminho pelo rascunho. Compilar novamente com sons antes da gravação. Sem publicacao o roteiro não entra na agenda.
5. Importar exportações reais em metricas/entrada/ conforme [guia de métricas](10-metricas-agenda-e-publicacao.md). O radar compara ganchos por rede com pelo menos três vídeos datados de 48 h ou mais. A nota relativa ajusta até dez pontos em cada direção. Comparar retenção, compartilhamentos e seguidores por mil. Testar uma variável por vez e registrar resultados, sem atribuir causalidade a amostras pequenas.

## Revisão artística antes de liberar

Ver o primeiro segundo sem áudio. O conflito deve ser legível pelo gesto e pela silhueta. Variar cenário, profundidade e direção de luz conforme a emoção. Antecipar a ação pelo olhar, transferir o peso antes do movimento, conferir pés apoiados, desaceleração e recuperação da pose. Cortar para a reação preservando o eixo. Testar silêncio antes da piada, evitar mascarar a fala e variar o intervalo entre ação e resposta. Rever o enquadramento vertical em tamanho de celular. Registrar um problema observável e uma mudança para o próximo episódio.

## Custo de contexto

O índice em saida/metricas/referencias-top.json é reutilizado enquanto o SHA-256 da fonte permanecer igual. Para medir a consulta de maior audiência por canal, gerar o índice e executar `node metricas/medir.mjs` com a [tabela de dados o200k_base](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken) em saida/metricas/. A medição conta os textos dos arquivos, sem mensagens ou custo de ferramentas.

[RTK](https://github.com/rtk-ai/rtk) filtra saídas de comandos por integração com Codex. [Context Mode](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md) oferece indexação e busca via MCP. Nenhum foi instalado. Para consultas fixas, preferir o índice local e relatórios compactos. Comparar ferramentas externas em tarefas iguais antes de adotar qualquer integração.
