---
name: estilos-cinema
description: Cardápio de 74 estilos visuais para vídeo por código (análise tática, telejornal, notícia com legenda grande, contagem regressiva, dossiê em retícula, anime anos 80, vitral, aquarela, planta técnica, cartaz suíço, explicativo de papel e outros), vocabulário de câmera e transições, grade de batidas da música e corte de fala com aprovação. Use quando pedirem um visual específico, "me dá opções de estilo", movimento de câmera ou limpeza de fala gravada.
---

# Estilos de cinema
Partes escolhidas do CineCode (MIT, Sarp Yıldız). 67 dos 74 estilos são do lemo-opuscar (MIT, LemoLab), da última versão com essa licença (29/10/2026). A partir da 2.0 os guias dele não podem ir para produto pago: **não atualize estes arquivos pela versão nova**. `memphis-diorama` é de EianLu e `crayon-world` é de 2nd1st, no lemo-opuscar. As licenças estão nesta pasta.

## Regras do estúdio que mandam aqui
- Isto soma ao que já existe. Marca, cores, fontes e formatos do cliente vencem qualquer regra desta skill.
- Nada de serviço pago de imagem, vídeo ou voz por IA. Voz só pelo caminho já usado no projeto.
- Nunca cobrir rosto com texto. Dado, placar ou frase só se o cliente passou.
- Não imitar personagem, artista, marca ou obra conhecida: o estilo é ponto de partida, a peça é original.
- Mostre folha de contato antes do vídeo final. Som final em −14 LUFS.

## Como usar
1. Ofereça 2 ou 3 estilos que combinem com o assunto, com uma frase cada. Mostre um quadro antes de animar.
2. Leia `estilos/<id>.md` inteiro. A seção 10 (Engine) fala do motor original: ignore e construa no HyperFrames ou na skill `motion-kit`.
3. Escreva a câmera de cada plano em uma linha (nome, segundos, curva, alvo) com `referencias/camera-moves.md`. Os nomes de função e de arquivo citados lá são do motor original.
4. Imagem de arquivo, satélite, microscópio ou produto real precisa vir do cliente ou de fonte com licença livre anotada.

## Ferramentas
- **Fala gravada:** `python3 .claude/skills/estilos-cinema/scripts/footage_cut.py cut palavras.json --out edicao` corta as pausas e lista gaguejos e repetições em `flags.md`. Nada da lista é cortado sem aprovação; depois do ok: `--apply F2,F5`. Aceita o JSON do Whisper.
- **Batida da música:** `python3 .claude/skills/estilos-cinema/scripts/beat_grid.py musica.mp3 --json batidas.json` mede BPM, primeira batida e compassos.
- Onde os guias dizem `tools/...` ou `KIT/...`, use os caminhos acima. O que não existir aqui não foi instalado.

O que não foi instalado, de propósito: as verificações automáticas do CineCode que rodam a cada mensagem e a cada ação do Claude.

## Estilos
| Nome | Arquivo | Como é |
|---|---|---|
| Mesa de luz de arquivo | `archive-lighttable` | slides, negativos e cartas sob uma lupa que dá vida ao que toca |
| Art déco | `art-deco` | preto laqueado e linhas douradas, cartaz dos anos 30 em movimento |
| Terminal ASCII | `ascii-crt` | tudo feito de letras num monitor antigo |
| Filmagem perdida | `backrooms` | câmera caseira em lugares vazios e estranhos |
| Planta técnica | `blueprint` | traço branco sobre azul, desenho de engenharia |
| Blocos de montar | `brick-toy` | stop motion com blocos genéricos (nunca imitar marca) |
| Quadro de reunião | `briefing-board` | parede branca filmada, com fotos recortadas e caneta |
| Anime anos 80 | `cel-anime-80s` | pintura chapada, brilho forte e poses marcadas |
| Livro de giz de cera | `crayon-book` | página infantil desenhada na hora |
| Lançamento de tecnologia | `dark-keynote` | fundo quase preto, a tela do produto é a estrela |
| Dado em objeto real | `data-physical` | cada unidade vira um objeto que dá para contar |
| História com dados | `dataviz` | gráfico desenhado a lápis em papel creme |
| Gravura em cobre | `engraving` | linhas finas que se gravam sozinhas |
| Programa de auditório | `game-show` | formas chapadas, contorno grosso e cores de bala |
| Produto de vidro | `glass-product` | vidro fosco e transparente em estúdio escuro |
| Dossiê em retícula | `halftone-dossier` | arquivo de papel, pontos de impressão e título pesado |
| Pixel com cenário 3D | `hd-2d` | personagens em pixel num cenário iluminado |
| Holograma técnico | `hologram-hud` | o objeto é escaneado e as partes travam na mira |
| Óleo com espátula | `impasto` | tinta grossa e luz rasante |
| Aguada de nanquim | `ink-wash` | poucas pinceladas e muito papel em branco |
| Infográfico isométrico | `iso-infographic` | sistema em blocos vistos de cima |
| Mapa a laser | `lidar-survey` | lugar real em nuvem de pontos |
| Tela com mascote | `living-screencast` | gravação de tela com um mascote dentro |
| Ilha low-poly | `lowpoly-island` | mundo pequeno de formas facetadas |
| Minijogos em sequência | `microgame` | uma palavra de ordem e poucos segundos por cena |
| Pelo microscópio | `microscope` | imagem real de amostra e mudança de escala |
| Desenho anos 50 | `midcentury-toon` | cor chapada e animação econômica |
| Uma linha só | `one-line` | tudo desenhado sem tirar a caneta do papel |
| Caixa de luz em papel | `paper-lantern` | camadas de papel iluminadas por trás |
| Livro pop-up | `paper-popup` | páginas que abrem e viram palco |
| Papel vermelho recortado | `papercut-red` | figuras articuladas de papel |
| Pictogramas | `pictogram-motion` | círculos e formas simples na batida |
| RPG 16 bits | `pixel-rpg` | jogo antigo com caixa de diálogo |
| Risografia | `risograph` | duas ou três tintas com registro torto |
| Desenho anos 30 | `rubber-hose` | preto e branco com tudo dançando (personagens originais) |
| Vista de satélite | `satellite-briefing` | imagem de satélite com medidas em branco |
| Comédia espacial | `scifi-toon` | contorno tremido e dupla de personagens originais |
| Teatro de sombras | `shadow-puppet` | bonecos translúcidos contra a tela |
| Cinema mudo | `silent-film` | gravura, prata e cartelas de texto |
| Cartaz em serigrafia | `silkscreen-poster` | tintas chapadas uma por vez |
| Abertura de espionagem | `spy-titles` | silhuetas em papel cortado e quatro cores |
| Vitral | `stained-glass` | luz do sol revelando vidro colorido |
| Suíço em movimento | `swiss-motion` | grade, uma fonte e uma cor de sinal |
| Produto desmontado | `teardown` | produto real aberto em peças |
| Cidade de brinquedo | `tilt-shift` | lugar real com foco de miniatura |
| Xilogravura japonesa | `ukiyoe` | cor em blocos e linhas entalhadas |
| Caderno de rua | `urban-sketch` | caneta fina e aguada |
| Explicativo de papel | `vox-explainer` | recortes, documentos e canetão na mesa |
| Aquarela | `watercolor` | página que se pinta sozinha |
| Maquete com projeção | `white-model` | maquete branca recebendo dados projetados |
| Quadro branco | `whiteboard` | explicação escrita ao vivo |
| Xilogravura | `woodcut` | bloco preto em que a luz é entalhada |
| Traço vivo | `line-boil` | contorno que treme de quadro em quadro |
| Líquido | `liquid-motion` | formas que caem, juntam e se separam |
| Forma que se transforma | `shape-morph` | uma forma vira a próxima na batida |
| Adesivos | `sticker-explainer` | recortes com borda branca numa tela só |
| Legenda de programa de humor | `variety-captions` | letras gordas com emoção e contorno |
| Prova visual | `visual-proof` | conta e ciência montadas com formas |
| Análise tática | `telestrator` | lance real congelado, com círculo, seta e espaço desenhados por cima |
| Pacote de telejornal | `news-package` | abertura, manchetes, tarja fixa e gráficos de tela cheia |
| Notícia com legenda grande | `caption-news` | imagem real e legenda enorme que bate em blocos, feita para ver sem som |
| Contagem regressiva ao vivo | `countdown` | telas que se dividem enquanto o relógio corre até a hora zero |
| Investigação visual | `visual-investigation` | vídeos, fotos e documentos no mesmo relógio, com o que se sabe e o que não se sabe |
| Montagem construtivista | `kino-montage` | arquivo em papel, preto e um vermelho, cortado no ritmo de máquina |
| Cinejornal dos anos 20 | `newsreel` | jornal girando, locutor animado e cartelas de época |
| Sinfonia da cidade | `city-symphony` | time-lapse cortado como música, sem narração |
| Quadro-negro | `chalkboard` | giz que escreve sozinho uma ideia por vez |
| Mapa de metrô | `transit-map` | linhas e estações que se desenham no papel |
| Livro isométrico | `isometric-picture-book` | lugar visto de cima, com pessoas mostrando a ordem das coisas |
| Gravura em plano único | `printed-long-take` | mundo gravado em preto, branco e um vermelho, sem corte |
| Mesa de aplicativos | `desktop-flythrough` | telas viram cartões numa mesa ao sol e a câmera voa entre elas |
| Placa de circuito | `circuit-board` | o assunto vira trilhas de cobre por onde corre luz |
| Maquete colorida | `memphis-diorama` | lugar em miniatura com cores chapadas e formas dos anos 80 |
| Mundo de giz de cera em 3D | `crayon-world` | cenário 3D redesenhado como desenho de criança |

### Primeiros a oferecer no Canal GOAT
- **Lance, tática, "como nasceu o gol":** use a skill `analise-tatica`, que já tem a ferramenta pronta. O arquivo `telestrator` é a referência de linguagem.
- **Giro de notícias:** `news-package`. **Uma notícia só, em pé:** `caption-news`. **Pré-jogo:** `countdown`. **Lance polêmico:** `visual-investigation`, sempre separando o que as imagens mostram do que não dá para afirmar.
- Os guias foram escritos em 1920×1080: refaça as posições para 1080×1920 com o texto entre y 290 e 1250. Cores, fonte e logo são os da marca GOAT, não os do guia. Onde pedem linha em chinês e inglês, use só português.
- Imagem de jogo só com direito de uso confirmado pelo canal. Não esconda logo ou crédito do dono da imagem, mesmo que o guia mostre como.
