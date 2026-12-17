# Comparação local de BANANA_PT • 15/12/2026

GTX 1060 6 GB, driver 582.78, Studio em Windows. Mesma cena registrada e mesma mixagem em português. A comparação cobre a renderização a partir do ensaio, sem a preparação dos personagens nem o trabalho de programação.

| Medida | Versão anterior | Nova versão |
|---|---:|---:|
| Amostra de imagem antes da codificação | 414 × 736 | 1080 × 1920 |
| Arquivo final | 720 × 1280 | 1080 × 1920 |
| Quadros e duração | 1200 em 20 s | 1200 em 20 s |
| Intervalo mediano entre gravações de quadros | 200,1 ms | 133,0 ms |
| Primeiro ao último quadro da primeira passagem | 309,5 s | 229,4 s |
| Primeiro quadro ao MP4 pronto, incluindo correções | 435,9 s | 260,6 s |
| Tamanho em MB decimais | 11,46 | 71,58 |
| Codificador | CPU libx264 | GPU NVENC H.264 |

O intervalo mediano caiu 33,5%. A primeira passagem foi 25,9% mais curta e o intervalo até o MP4 diminuiu 40,2%. O resultado de qualidade é um vídeo com 2,25 vezes mais pixels de saída e 6,8 vezes mais pixels capturados por quadro. O novo arquivo ocupa mais espaço.

## Método

Os tempos anteriores foram reconstruídos pelas datas de gravação dos quadros, inclusive os originais preservados antes das correções, e do MP4. A primeira passagem antiga incluiu uma pausa de 49,7 s após minimizar o Studio. Em seguida foram refeitos trechos de câmera. A nova execução incorporou essas correções na primeira passagem, com uma desaceleração entre os quadros 700 e 800. São medições de duas sessões distintas. Não isolam o efeito do hardware nem representam uma garantia de tempo.

O relógio monotônico do novo processo registrou o primeiro quadro aos 17,251 s, o último aos 246,690 s e a entrega aos 277,897 s. A captura com a comunicação de encerramento durou 231,272 s. O intervalo alinhado ao método antigo vai do primeiro quadro salvo ao MP4 pronto. Captura, escrita do cache, preparação de áudio e codificação se sobrepõem.

## Verificações e custos

- O MP4 principal contém 1.200 imagens decodificadas distintas. Vídeo H.264 a 60/1 FPS, áudio AAC e duração de 20,000 s para cada faixa. Os cortes principais aparecem nos quadros 171, 357, 558, 636, 1065 e 1137. Conferidos os enquadramentos e a queda da banana.
- Ao substituir o plano 7, o Studio capturou apenas 63 imagens em 8,56 s. A execução completa do teste parcial, com espera pelo Studio, recodificação do arquivo e validação, levou 51,60 s.
- Reexportar todos os quadros brutos levou 11,53 s no fluxo antigo e 39,09 s no novo, que lê 7,46 GB de imagens, gera Full HD e verifica hashes. A versão com cache de vídeo validado atualizou a faixa de áudio em 1,47 s sem recodificar imagens.
- O FFmpeg 9.1 do sistema exigiu NVENC 13.1 e o driver ofereceu 13.0. A cópia portátil 7.1 do imageio-ffmpeg passou no teste e foi usada sem trocar o driver. A janela do Studio foi restaurada e o acesso HTTP de teste desativado.
- A suíte local passou nos 41 testes. O perfil é específico para BANANA_PT. A imagem é obtida com rotação reversível da câmera, sem precisar instalar monitor virtual.
