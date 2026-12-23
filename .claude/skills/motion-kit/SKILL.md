---
name: motion-kit
description: Animação 100% por código, quadro a quadro, sem Remotion e sem placa de vídeo. Use para estilos ilustrados (papel recortado, livro pop-up, madeira, feltro, massinha, aquarela, nanquim, pixel art, miniatura 3D), produto aberto em peças, personagens que conversam, texto cinético, transições e revisão de movimento.
---

# Motion Kit no estúdio (leia antes do guia original abaixo)

## Regras do estúdio que mandam aqui
- Isto soma ao que já existe. Marca, cores, fontes e formatos do cliente vencem qualquer regra desta skill.
- Nada de serviço pago de imagem, vídeo ou voz por IA. Voz só pelo caminho já usado no projeto.
- Nunca cobrir rosto com texto. Dado, placar ou frase só se o cliente passou.
- Não imitar personagem, artista, marca ou obra conhecida: o estilo é ponto de partida, a peça é original.
- Mostre folha de contato antes do vídeo final. Som final em −14 LUFS.

## Como usar aqui
- Preparar uma vez: `bash video/setup-ferramentas.sh` (instala o `playwright-core` em `render/`). Chrome fora do lugar padrão: `CHROME_PATH=/caminho/do/chrome`.
- Peça vertical: `Film.create({W:1080,H:1920,...})`. Os exemplos são horizontais; refaça a composição em vez de só cortar.
- Quadros: `node render/still.mjs peca.html saida/ 1 3 5`. Rascunho: `node render/render.mjs peca.html rascunho.mp4 --draft`. Final: o mesmo sem `--draft`.
- O MP4 entra no filme HyperFrames como clipe. Legenda, voz e trilha continuam no filme.
- Textos na tela em português, com as fontes do cliente.
- Ficaram de fora da instalação: o filme de demonstração, os testes, o exemplo `moon` e o `voice-studio.py` (baixa modelos de voz). Se um capítulo citar esses arquivos, pule essa parte.

# Guia original (MIT, Aleksandr/kiselas)

# Motion Kit

For a new movement or a sequence of cues, use [motion design](20-motion-design.md) to decide what moves, when it lands, and what holds. For an existing animation, use [motion review](21-motion-review.md) to review, audit, simplify, find opportunities, or diagnose performance as requested.

For a vocabulary question, review, or audit plan, use the relevant reference and project constraints. Build or export a scene only when the task calls for it.

1. Read `00-agent-brief.md` in full. These rules are mandatory.
2. Read the files for the task:
   - any video: `01-pipeline.md`, `04-motion-easing.md`, `06-montage.md`, `12-render-qa.md`, `13-performance.md`;
   - choosing a style: `03-visual-style.md`;
   - talking characters, lip sync, dialogue, voxel actors, mascots or dubbing: `29-dialogue.md`, `runtime/speech.js`, `runtime/dialogue.js` and `examples/dialogue/`;
   - cast design, speaker and listener gestures, automatic shot selection or local voice production: `30-character-factory.md`, `31-acting.md`, `32-director.md`, `33-voice-studio.md` and `examples/moon/`;
   - Russian character dialogue: consult `examples/moon/AUDITION.md` before choosing voices. Audition Qwen3-TTS VoiceDesign for original voices described in words, CustomVoice for named presets and TeraTTSv2 for explicit stress. Check continuity across turns. Lock the chosen audio before timing the animation;
   - comparing looks or building a style library: `22-style-studies.md`, open `examples/index.html` for interactive studies;
   - mechanical cutaways, exploded views and product turntables: `24-anatomy.md`, `runtime/anatomy.js` and `examples/anatomy/`;
   - miniature worlds, isometric scenes, blueprint and halftone finishes: `25-diorama.md`, `runtime/diorama.js` and `examples/diorama/`;
   - handwriting, pressure strokes, watercolour, pencil, charcoal or hatching: `26-paint.md`, `runtime/paint.js` and `examples/paint/`;
   - layered relief, felt, wood, gingerbread, clay, indexed lighting or ASCII: `27-craft.md` and `examples/craft/`;
   - adaptive motion blur, beat alignment, frame notes, comparing rendered styles and checking plotted quantities: `28-studio.md`;
   - papercraft, pop-up books and hinged cutouts: `23-papercraft.md` and `runtime/paper.js`, see `examples/paper/`;
   - transitions between scenes: `05-transitions.md`;
   - fire, particles, glow, grain, shaders: `07-effects-cookbook.md`;
   - titles and animated text: `08-kinetic-typography.md`;
   - music, sound effects, voice-over: `09-audio-sync.md`;
   - games: `10-games-juice.md`;
   - 3D: `11-threejs.md`;
   - pixel art, retro or fixed-palette looks, Mode 7 floors, dithered transitions, turning any scene into pixel art: `15-pixel-retro.md` and `runtime/pixel.js`, see `examples/pixel/`;
   - chiptune music and 8-bit sound effects as text (MML): `16-chiptune.md` and `runtime/chip.js`;
   - demoscene effects (plasma, tunnel, rotozoom, copper bars, metaballs, starfield) as functions of x, y, t: `17-demoscene.md` and `runtime/pixel-fx.js`;
   - a film longer than ~45 s, an explainer, a story on any topic: `14-long-form.md` and `runtime/README.md`, build on `runtime/film.js`, see `examples/gps/`;
   - a reference video to learn from: `node render/analyze.mjs ref.mp4 out/`, then read its report and sheets.
3. Show the plan as data first (style, beat grid, shots, events), then write the code. For a long film, the plan is `SCRIPT.md`: thesis, spine, through-line and the shot table (`14-long-form.md`).
4. Write the page to render fast from the start (`13-performance.md`): sprites instead of per-draw blur, no pixel readbacks in the frame loop, static layers cached. Iterate with `render.mjs --draft` on fragments.
5. After rendering, build a contact sheet (`render/contact-sheet.sh`), look at it, and fix issues by specific timecodes. Check single frames at full size with `render/still.mjs`.
