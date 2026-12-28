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

## Efeitos sonoros do dono
`video/sfx/`: 581 efeitos do pacote EditorPro (licença liberada), por categoria; catálogo com duração em `video/sfx-catalogo.tsv`.

## Kits completos (fora do git)
`bash video/setup-kits.sh` baixa em `video/kits/`:
- **Herk Edit Kit**: cortar pausas e erros, legendas, reels. Usar de dentro da pasta do kit.
- **OpenMontage**: produção completa, vídeos longos em curtos. Licença AGPL-3.0: não copiar código para este repositório.

Legendas: `python3 video/tools/transcrever.py video.mp4` gera `.srt` e `.words.json` (tempo por palavra) com Whisper local, em português por padrão.

Precisa de `ffmpeg` (já presente no ambiente de nuvem). O ambiente `reparticao-goat-fotos` tem um script de preparação que instala Whisper, bibliotecas e kits a cada sessão nova.

Recorte do apresentador (só trechos de gancho): `python3 video/tools/recorte_ganchos.py assets/presenter.mp4 0-2.15 14.45-15.15 ...` gera `assets/cut/gancho-NN.webm`, mede o topo da cabeça e imprime as tags `<video>` para o `index.html`. Regras completas do canal: `CLAUDE.md`.

Decupagem de referência: `python3 video/tools/decupar_ref.py ref.mp4 ref-decup/` divide o vídeo em trechos e gera `planos-NN.jpg` (início, meio e fim de cada trecho, para ver câmera, recorte e animação) e a ficha `decupagem.md` para preencher; `--comparar ref.mp4 final.mp4 comparacao.jpg` põe referência e edição lado a lado. Obrigatório em todo pedido com referência (ver `video/painel-publico/COMO-PRODUZIR.md`, passo 2). Na mesma rodada, `video/tools/medir_ref.py` grava `medidas.md` (cortes, transição, câmera, estilo da legenda, textos, BPM), com o REA Video (Apache 2.0) rodando só nesta máquina, sem chave; `video/setup-rea.sh` prepara sozinho na primeira vez (uns 15 s, 380 MB em `video/kits/rea`, fora do git). Se não der, a decupagem sai sem as medidas.
Ritmo do vídeo pronto: `python3 video/tools/ritmo.py final.mp4 [--ref ref.mp4]` acusa abertura parada, trecho morto, primeiro quadro vazio e ritmo longe da referência.
Linguagens de movimento: skill `linguagens-de-motion` (18 linguagens, folha de ritmo, técnicas e método de refazer; do huashu-motion, MIT) e `video/motion/camera-mundo.js` (mola, câmera e profundidade dentro de um cenário maior que a tela; copiar para `assets/`).
Análise de lance (tela "Análise de lance" do painel): `python3 video/tools/lance_painel.py baixar|previa|enviar|montar` liga o pedido à ferramenta `video/tools/lance.py` (toca, volta, congela, círculo no chão, seta, texto); passo a passo em `video/painel-publico/COMO-PRODUZIR.md` e regras na skill `analise-tatica`.
Montagem da linha do tempo do painel: `python3 video/tools/montar.py linha.json bruto1.mp4 [bruto2.mp4 …] -o montado.mkv` junta os pedaços (`seq`) de um ou mais vídeos na ordem e velocidade marcadas pelo dono (o `rapido.py` faz o mesmo sozinho quando a `tarja` tem `seq`).

HeyGen (catálogo de música e efeitos do HyperFrames): login com `NODE_USE_ENV_PROXY=1 hyperframes auth login --device`; comandos que acessam a HeyGen precisam de `NODE_USE_ENV_PROXY=1` neste ambiente.

## Kit Edita Aí (somado em dez/2026)
- Skills novas em `.claude/skills/`: motionsmith, anim-* (gráfico, 3D explodido, mapa, minimalista, low-poly, bonequinho), motion-narrado, animacao-saas, ui-para-video, som-do-video, video-referencias, impeccable, estilo-vidro, edita-ai-voz. Regras do GOAT (`CLAUDE.md`, `MEMORIA.md`) mandam quando houver conflito.
- Motion: cardápio `video/CARDAPIO-MOTION.md`, perfil da marca `MOTIONSMITH.md` (raiz), kit em `.claude/kit/` (preparar uma vez com `bash video/setup-motion.sh`), efeitos CC0 em `video/sfx/motionsmith/`. Os 26 estilos também estão no cardápio do painel (tag `motion`).
- Narração sem custo: `tools/narrar.py` (Supertonic 3 local; `setup-voz.sh` instala em `kits/voz`), tom por frase.
- Voz pt-BR: conector "Edita Aí Vozes" (`.mcp.json`, voz padrão `pt-BR-Chirp3-HD-Achird`). Scripts de som/vídeo do kit em `scripts/`, método em `06-metodo/`.
