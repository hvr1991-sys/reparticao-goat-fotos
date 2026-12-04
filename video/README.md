# Vídeo: ferramentas do agente de edição

## Plugins (`.claude/settings.json`, carregados a cada sessão)
- **ponytail**: modo "dev sênior preguiçoso" (soluções mínimas)
- **bang-motion**: motion graphics em HTML (aberturas, vinhetas, tipografia cinética, lower thirds)
- **hyperframes** (HeyGen): vídeo a partir de HTML, legendas, GSAP, render
- **openfilm**: filmes como páginas web, timeline visual
- **social-media-skills** (MIT): roteiro, ganchos (`hook-writer`), capas (`thumbnail-design`), Shorts/Reels/TikTok, análise de virais
- **motion-video-director** (mattypark/Motion-graphics-skill): direção de motion graphics

## Skills (`.claude/skills/`)
- `remotion-*`: skills oficiais do Remotion (remotion-dev/skills)
- `sound-effect` (flower0wine, MIT): busca, prepara e posiciona efeitos sonoros com licença rastreada (Freesound, Mixkit, Openverse)
- `better-sfx` (video2ctx, código MIT): 161 efeitos gratuitos para uso comercial, sem crédito (não revender os sons avulsos)
- `threejs-*`: three.js (cloudai-x/threejs-skills, MIT; licença em `licencas/`)

## Bibliotecas (`video/package.json`)
Remotion, GSAP, Motion, Lottie, three.js, HyperFrames CLI. Instalar: `cd video && npm install`.

## Efeitos sonoros do dono (fora do git)
`python3 video/tools/sfx_drive.py` baixa os 581 efeitos do pacote EditorPro (pasta do Drive do dono) em `video/kits/sfx/`; catálogo em `video/sfx-catalogo.tsv`. Uso só nos vídeos, sem redistribuir.

## Kits completos (fora do git)
`bash video/setup-kits.sh` baixa em `video/kits/`:
- **Herk Edit Kit**: cortar pausas e erros, legendas, reels. Usar de dentro da pasta do kit.
- **OpenMontage**: produção completa, vídeos longos em curtos. Licença AGPL-3.0: não copiar código para este repositório.

Legendas: `python3 video/tools/transcrever.py video.mp4` gera `.srt` e `.words.json` (tempo por palavra) com Whisper local, em português por padrão.

Precisa de `ffmpeg` (já presente no ambiente de nuvem). O ambiente `reparticao-goat-fotos` tem um script de preparação que instala Whisper, bibliotecas e kits a cada sessão nova.

Recorte do apresentador (só trechos de gancho): `python3 video/tools/recorte_ganchos.py assets/presenter.mp4 0-2.15 14.45-15.15 ...` gera `assets/cut/gancho-NN.webm`, mede o topo da cabeça e imprime as tags `<video>` para o `index.html`. Regras completas do canal: `CLAUDE.md`.

HeyGen (catálogo de música e efeitos do HyperFrames): login com `NODE_USE_ENV_PROXY=1 hyperframes auth login --device`; comandos que acessam a HeyGen precisam de `NODE_USE_ENV_PROXY=1` neste ambiente.
