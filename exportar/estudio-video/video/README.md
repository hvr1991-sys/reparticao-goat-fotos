# Vídeo: ferramentas do agente de edição

## Plugins (`.claude/settings.json`, carregados a cada sessão)
- **ponytail**: modo "dev sênior preguiçoso" (soluções mínimas)
- **bang-motion**: motion graphics em HTML (aberturas, vinhetas, tipografia cinética, lower thirds)
- **hyperframes** (HeyGen): vídeo a partir de HTML, legendas, GSAP, render (é o motor das edições completas)
- **openfilm**: filmes como páginas web, timeline visual
- **social-media-skills** (MIT): roteiro, ganchos (`hook-writer`), capas (`thumbnail-design`), Shorts/Reels/TikTok, análise de virais
- **motion-video-director** (mattypark/Motion-graphics-skill): direção de motion graphics

## Skills recomendadas (copiar para `.claude/skills/`)
- `remotion-*`: skills oficiais do Remotion (github.com/remotion-dev/skills)
- `sound-effect` (flower0wine, MIT): busca, prepara e posiciona efeitos sonoros com licença rastreada (Freesound, Mixkit, Openverse)
- `better-sfx` (video2ctx, código MIT): 161 efeitos gratuitos para uso comercial, sem crédito
- `threejs-*` (cloudai-x/threejs-skills, MIT): cenas 3D

## Bibliotecas (`video/package.json`)
Remotion, GSAP, Motion, Lottie, three.js, HyperFrames CLI. Instalar: `cd video && npm install`.
Kits completos (fora do git): `bash video/setup-kits.sh` baixa Herk Edit Kit (cortar pausas, legendas, reels) e OpenMontage (AGPL-3.0: não copiar código para o seu repositório).

Sistema: `ffmpeg`, Python 3 com `openai-whisper` (ou `faster-whisper`), `yt-dlp`, `gdown`, `Pillow`, `numpy`, `opencv-python-headless`.

## Ferramentas (`video/tools/`)
| Script | O que faz |
|---|---|
| `transcrever.py video.mp4 [--modelo medium] [--idioma pt]` | Whisper local: `.srt` e `.words.json` (tempo por palavra) |
| `legendas.py` | corrige nomes que o Whisper erra e gera legendas palavra a palavra |
| `recorte_ganchos.py assets/presenter.mp4 0-2.15 14.4-15.1 …` | recorta o apresentador (fundo transparente) só nos ganchos, mede o topo da cabeça e imprime as tags `<video>` |
| `baixar.py <url> saida.mp4 [--pedido --token --api]` | baixa de Google Drive, Instagram, X/Twitter ou link direto (código 2 = o site não liberou) |
| `previa.py` | prévia do Instagram pedida pelo painel (só baixa e entrega) |
| `rapido.py bruto.mp4 --slug x --cfg tarja.json --camada camada.png --fixo fixo.png …` | edição rápida completa: cortes, enquadramento 16:9→9:16, tarja, mosca, legenda palavra a palavra (ou em caixa), tradução para português, whoosh, −14 LUFS, ≤45 MB, capa |
| `rapido.py video.mp4 --proxy previa.mp4` | cópia leve 540p (o painel toca essa e só baixa o original no "Baixar") |
| `vinheta.py entrada.mp4 saida.mp4` | encaixa a vinheta da marca (`video/vinheta/vinheta-16x9.webm`, 4 s com transparência) no fim de vídeos 16:9 |

Variável opcional: `ESTUDIO_WHOOSH` = caminho do WAV de whoosh curto usado na saída da tarja (padrão `sfx/whoosh-short.wav` na raiz).
