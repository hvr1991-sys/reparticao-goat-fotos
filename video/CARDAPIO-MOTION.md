# Cardápio de motion design

Estes estilos somam ao Edita Aí. O motor continua sendo o HyperFrames: cada peça de motion é renderizada à parte e entra
no filme como clipe, ou vira um projeto HyperFrames (`hyperframes.py sync`). Nada aqui substitui a montagem, as
legendas ou o som que já existem.

Antes da primeira peça: `bash video/setup-motion.sh` (uma vez) e
`export MOTION_NODE_MODULES="$PWD/.claude/kit/node_modules"`. Leia `MOTIONSMITH.md` (raiz do repositório) (perfil do projeto).

## Como o cliente escolhe
No painel, em **Referências**, busque por "motion", "tarja", "gráfico", "transição", "legenda" etc. Os estilos 128 a 153
aparecem no mesmo cardápio dos outros. Dá para marcar mais de um no mesmo pedido (ex.: Título cinético + Tarja de nome
+ Revelação de número). No pedido escrito também vale citar o nome do estilo.

## O que usar para cada pedido

| O cliente quer | Estilo (nº) | Como fazer |
|---|---|---|
| Título que bate, palavras animadas | Título cinético (128) | `new_piece.py <peça> --recipe kinetic-quote --format reel --title "..."` |
| Nome e cargo na tela | Tarja de nome (129) | `--recipe lower-third` |
| Abertura editorial | Título suíço (130) | `--recipe title-card` |
| Número grande, resultado | Revelação de número (131) | `--recipe data-reveal` |
| Comparar valores | Gráfico de barras (132) | `--recipe chart-bars` |
| "De 0 a 100 mil" | Linha de crescimento (133) | skill `anim-graph`: `build.py spec.json` |
| Top 5 | Ranking (134) | `--recipe ranking` |
| Antes e depois | Lado a lado (135) | `--recipe split-compare` |
| Processo em etapas | Passo a passo (136) | `--recipe step-diagram` |
| Cards editoriais, documental | Colagem (137) | `--recipe editorial-collage` (`kit/collage.js`) |
| Transições fortes | Chicote e íris (138), Cardápio de transições (147) | `--recipe promo-sequence`; `references/edit/transitions-atlas.md` |
| Marca abrindo ou fechando | Logo revelado (139) | `--recipe logo-reveal` |
| Legenda casada com a voz | Legenda narrada (140), Legendas variadas (148) | `--recipe voice-captions`; `references/edit/captions-titles.md` |
| Podcast, corte de áudio | Audiograma (141) | `--recipe audiogram` |
| Fotos e vídeos de apoio com profundidade | B-roll com parallax (142) | `--recipe broll-story`, `scripts/broll.py` |
| Palavra atrás da cabeça | Legenda atrás da cabeça (143) | `scripts/depth_captions.py` (precisa do modelo de recorte já baixado; a ferramenta não baixa nada) |
| Brilho, neon | Glow e bloom (144) | `--mode glow`, `references/craft/light-bloom.md` |
| Zoom, blur, motion blur | Câmera viva (145) | `references/craft/camera-space.md`, `blur.md` |
| Cartaz impresso, retrô | Textura impressa (146) | `--mode retro`, `print-textures.md`, `retro-looks.md` |
| Produto de tecnologia em 3D | Produto explodido (149) | skill `anim-breakdown` |
| Local, rota, entrega | Mapa com rota (150) | skill `anim-map-route` |
| Metáfora simples | Traço minimalista (151) | skill `anim-minimalistic-graphics` |
| Humor, nostalgia | Low-poly retrô (152) | skill `anim-low-poly` |
| Explicativo desenhado | Bonequinho (153) | skill `anim-stick-figure` com a voz do Edita Aí Vozes |

Os comandos `new_piece.py` ficam em `.claude/skills/motionsmith/scripts/` (rode com `python3 -I`).

## Sincronia com narração e música
- Narração: tempos por palavra do `manifest.json` ou da transcrição; `scripts/voice_plan.py` monta o plano por frase.
  Nada aparece antes de ser dito (skill `motion-narrado`).
- Música: `scripts/build_soundtrack.py` e `audio_check.py` conferem as batidas; `references/craft/rhythm-sync.md`.

## Render e encaixe
1. Rascunho rápido: `MOTION_MAX_SAMPLES=8 node .claude/skills/motionsmith/scripts/render_stream.mjs --root <peça> --out final/rascunho.mp4 --no-audio`.
2. Folha de contato (`scripts/contact_sheet.py`) para aprovação do cliente.
3. Final: o mesmo comando sem `MOTION_MAX_SAMPLES` e com `--crf 18` (a rede social recomprime; CRF 14 gera arquivo enorme). Peças do Motionsmith usam WebGL e motion blur real: sem placa de vídeo, conte alguns minutos por peça de 5 s. As cenas `anim-*` renderizam em segundos.
4. Encaixe no filme: `python3 -I .claude/skills/motionsmith/scripts/hyperframes.py clip <peça> --project <filme> --start <s>`.

## Fora do pacote (e por quê)
- Estilos que imitam marcas, jogos ou criadores (Anthropic, Kurzgesagt, Minecraft, Roblox, The Sims, PS2, Vox, Dan Koe,
  Zack D. Films): o Edita Aí é vendido a clientes e copiar a identidade de terceiros traz risco.
- Companion Motion Architect: o motor de visão envia o vídeo de referência para a API do Gemini com chave do usuário e
  baixa vídeos da internet; o estúdio usa Remotion, outro motor. Só os efeitos sonoros CC0 dele entraram
  (`video/sfx/motionsmith/`, créditos em `NOTICES.md`).
- Voz por ElevenLabs (paga) e Kokoro (reprovada): a voz é a do conector Edita Aí Vozes.
