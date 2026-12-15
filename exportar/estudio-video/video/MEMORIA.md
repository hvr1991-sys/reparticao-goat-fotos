# Memória do editor (ler antes de começar qualquer vídeo)

O que já foi aprendido em edições anteriores. Vale junto com as regras do `CLAUDE.md`.
Ao terminar um vídeo, acrescente aqui o que o cliente aprovou, reprovou ou pediu para mudar.
Os ajustes pedidos pelo painel viram lições no banco (`estudio_licoes`, chegam em `w_pedido` → `licoes`): valem tanto quanto esta página.

As regras abaixo vieram de dezenas de vídeos aprovados num canal de esporte e valem como ponto de partida para qualquer marca.

## Gosto aprovado (ponto de partida)
- **Impacto logo no primeiro segundo.** Abertura que mostra só fundo "parece erro": o letreiro bate em ~0,2 s, com clarão + tremor + som de impacto.
- **Comunicar claro > enfeitar.** Dinâmico e impactante, mas a mensagem principal (ex.: o número do título) termina travada no centro, legível, até o fim.
- **Nada de texto sobre outro texto ou sobre o logo.** Letreiro pequeno do topo alinhado à esquerda, na linha do logo, sem encostar nele.
- **Nada encosta na mosca (logo do canto).** Reservar a faixa superior direita (~x>860, y 120–280 em 1080×1920) em todas as cenas e conferir nos snapshots.
- **Mosca conforme o pedido** (marca, marca + parceiro, versão clara, a enviada, ou nenhuma), no canto superior direito, ~150 px de largura.
- **Fundo escuro de verdade com letras na cor da marca**; sem brilho/flare colorido no fundo.
- **Recortes de foto: usar os que o cliente manda.** Recorte automático (remove-background) deixa halo; se precisar recortar, conferir a borda em zoom antes de mostrar.
- **Créditos de foto vão na legenda do post, não dentro do vídeo.** Foto de fundo fraca (pequena, pouca gente) é reprovada: preferir a foto enviada; cortar marcas d'água de perfis fora do quadro.
- **Fotos de pessoas citadas** (figurinhas/polaroids com o rosto) só com licença livre (Wikimedia Commons, crédito em `CREDITOS.md` do projeto) ou enviadas pelo cliente.
- **Fidelidade à referência**: quando vier uma referência, copiar luz, textura, cor e animação, trocando só as cores para a identidade da marca.
- **Entrega em até 45 MB** (H.264 duas passadas) é indistinguível no celular do arquivo de 300 MB.
- **Tarjas** (PNG 1080×1920 sem fundo, ver `painel-publico/tarjas/LEIA.md`): aspas, simples, aspas tela dividida e tela dividida sem aspas. Texto principal branco e crédito na cor da marca, centralizados. Tela dividida: vídeo em cima, foto embaixo, a tarja cobre a emenda o tempo todo. Na edição rápida, posição/tamanho/cor de tudo é do cliente (editor do painel): não "corrigir" por conta própria.
- **Legenda nunca sobre a tarja**: o editor e o `rapido.py` empurram a legenda para fora da faixa da tarja (para o lado mais perto) e quebram grupos largos para caber numa linha só.
- **Tarja sem animação de entrada**: aparece seca; só sai deslizando (com whoosh) quando tem duração. "Até o fim" fica parada.
- **Corte manual antes da legenda**: o cliente corta na linha do tempo do painel; a legenda é sempre transcrita do vídeo já cortado, com fade curto no áudio de cada emenda.

## Estilos-base (montar um projeto-modelo de cada no primeiro uso e guardar em `video/projetos/`)
| Estilo | Ideia |
|---|---|
| Documental com arquivo | apresentador recortado só nos ganchos, fotos P&B, tarjas inclinadas na cor da marca, datas em serifa itálica |
| Arquivo VHS anos 90 | tela VHS (PLAY, data, contador), letreiro com aberração cromática, polaroids e figurinhas |
| Festa dourada | fundo preto com confete, letreiro com degradê dourado, subtítulo em serifa itálica |
| Pôster com número gigante | pessoa recortada na frente de número gigante (Six Caps), zoom batendo em cada troca de foto, flash, tremor |

Os outros 124 estilos estão em `video/estilos.md`. Depois de ter projetos-modelo, comece copiando a pasta do mais próximo (`cp -r`), apague as cenas e troque o conteúdo: fontes, `assets/sfx-limpo/`, grão, poeira e a estrutura de `index.html` já ficam prontos.

## Receitas técnicas que funcionam
- **Banco de efeitos**: escolha pelo catálogo (categoria, nome, segundos): Whoosh, Hits, Risers, Transitions, Interface, HUDs, Foley, Ambientes… Meça antes (`ffmpeg -i x -af ebur128`), recorte no tamanho usado com fade de entrada e saída e salve como WAV em `assets/sfx-limpo/`. Evite os "Pop-Up".
- **HyperFrames CLI**: `HF="node $(ls -d /root/.claude/plugins/cache/hyperframes/hyperframes/*/ | tail -1)skills/hyperframes/scripts/plugin-cli.mjs"`; `$HF check --json` (erros em `.hyperframes/artifacts/checks/*.json`), `$HF snapshot --at 1.2,3.4` (quadros em `.hyperframes/artifacts/snapshots/`), `$HF render --output out.mp4`. Sobreposição intencional: `data-layout-allow-occlusion` / `data-layout-allow-overlap`. Elemento que só aparece depois: `opacity:0` até a entrada, senão o check acusa `text_occluded`.
- **Zoom de câmera** com `transform-origin` no alto da cabeça (`50% 18%`) para o zoom crescer para baixo e não cortar o letreiro do topo.
- **Whoosh com pico atrasado**: medir onde fica o pico e começar o som em `batida − pico` (ex.: um whoosh do Mixkit tem pico em 1,043 s).
- **Música no "drop"**: `data-media-start = tempo_do_drop − tempo_da_batida_no_vídeo`.
- **Volume**: clipes curtos precisam de loudnorm em **duas passadas** (medir com `print_format=json`, aplicar com `linear=true`); uma passada só dá ~−15,7 LUFS. Alvo −14 LUFS.
- **Master**: `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart`. Entrega (≤45 MB): duas passadas com `V = 45*8*1024*1024/dur/1000 − 192` kbps, `-maxrate 9M -bufsize 12M`.
- **Legendas**: `python3 video/tools/transcrever.py video.mp4 --modelo medium`; posição logo abaixo do queixo; conferir com snapshot que não colidem com letreiros. Nomes que o Whisper erra: `video/tools/legendas.py` (dicionário `FIX` e trocas `"de=para"`).
- **Wikimedia** limita muitas requisições (429, às vezes por uma hora): baixar poucas imagens por vez, com pausa; deixar um laço de nova tentativa em segundo plano e seguir montando com foto provisória.
- **Tabelas de campeonato rodada a rodada**: a Wikipédia tem "Desempenho por rodada" (ler com `pandas.read_html`; conferir que cada rodada tem as posições sem repetir).
- **Imagens anexadas no chat** que não estão no disco: estão em base64 no transcript JSONL da sessão.
- **Vídeo deitado (16:9) no Reel**: o painel grava o enquadramento em `tarja.quadro` (o cliente arrasta a prévia com o vídeo tocando, ou usa "Enquadrar sozinho" com rostos/bola via MediaPipe no navegador); `rapido.py` aplica com `sendcmd` + `crop`.
- **Entrega em 16:9**: 1920×1080; vídeo em pé num 16:9 fica inteiro no centro sobre ele mesmo desfocado (nunca barras pretas).

## Checklist antes de entregar
0. Capa entregue junto (`<slug>-capa.jpg`), legível também cortada em 4:5 no feed.
1. `$HF check --json` sem erros; snapshots dos momentos de texto (abertura, cada gancho, final).
2. Nenhum texto sobre outro texto, sobre o logo ou cortado na borda; nada cobrindo o rosto.
3. Som: todo movimento com efeito; nenhum efeito cortado no meio; −14 LUFS no final.
4. Créditos de música e fotos em `CREDITOS.md` e nas notas da entrega.

- **Toda edição completa 9:16** segue o padrão de `painel-publico/COMO-PRODUZIR.md` (cortar pausas com zoom alternado nas emendas, fade de áudio nas emendas, SFX leves, ganchos só nos trechos importantes, enquadramento livre).
