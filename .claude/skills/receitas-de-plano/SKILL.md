---
name: receitas-de-plano
description: 124 receitas de plano com tempo, curva e erros comuns (zoom seco, congelar e circular o lance, contador que bate, quatro cenas na tela, máscara de texto, quadrinho, antes e depois, abertura e fechamento de marca). Use ao montar o roteiro de planos, quando um vídeo estiver parado ou genérico, ou quando pedirem um movimento, transição, abertura ou fechamento.
---

# Receitas de plano
Do Video Shotcraft (Apache 2.0, Vincent Wei). O que mudou está em `MUDANCAS.md`.

## Regras do estúdio que mandam aqui
- Isto soma ao que já existe. Marca, cores, fontes e formatos do cliente vencem qualquer regra desta skill.
- Nada de serviço pago de imagem, vídeo ou voz por IA. Voz só pelo caminho já usado no projeto.
- Nunca cobrir rosto com texto. Dado, placar ou frase só se o cliente passou.
- Não imitar personagem, artista, marca ou obra conhecida: o estilo é ponto de partida, a peça é original.
- Mostre folha de contato antes do vídeo final. Som final em −14 LUFS.

## Como usar
1. Escolha pela tabela o plano que serve ao que está sendo dito. Um movimento forte por frase; no máximo três golpes de tela cheia por vídeo.
2. Se for um dos oito prontos, use `video/motion/planos/montar.py` (a lista e o formato estão no topo do arquivo).
3. Se não for, leia `receitas/<plano>.md`: tem intenção, tempos em quadros (30 por segundo), curvas e erros conhecidos. O texto está em chinês; leia e explique em português. Onde ela cita `demos/...`, o arquivo está em `codigo-de-referencia/...`.
4. Construa no HyperFrames com a conversão abaixo.

## Converter para HyperFrames
O `codigo-de-referencia/` usa Remotion e serve só para ler tempos e curvas. **Não rode nem instale o Remotion por causa dele**: a licença gratuita vale para pessoas sozinhas e equipes de até 3; acima disso é paga.

| No código | No HyperFrames |
|---|---|
| quadro `f` a 30 por segundo | segundo `f/30` |
| `interpolate(f,[a,b],[x,y])` | `tl.fromTo(el,{..x},{..y,duration:(b-a)/30},a/30)` |
| `Easing.bezier(a,b,c,d)` | `CustomEase` com `"M0,0 C a,b c,d 1,1"` ou a curva pronta mais parecida |
| `spring()` | `back.out(1.6)` ou `elastic.out(1,.6)`, conferindo nos quadros |
| `<Sequence from={n}>` | posição na linha do tempo |
| conta que depende do quadro | `onUpdate` de um valor animado; sem relógio real e sem sorteio |

Confira com `npx hyperframes check <pasta>` e veja os quadros antes do vídeo final.

## Prontos para usar
`zoom-seco`, `congelado`, `contador`, `corte3`, `grade`, `mascara`, `tiras` e `virada`, em `video/motion/planos/`.

## Tabela

### Câmera
| Plano | Receita |
|---|---|
| Cartões espalhados no espaço 3D; a câmera voa de um a outro e no fim abre a visão geral | `camera/basic-3d-scene` |
| Zoom seco do plano aberto direto no detalhe, com pancada na chegada | `camera/crash-zoom-punch` |
| Vê a página inteira de cima e voa para o detalhe de cada área | `camera/cursor-flyover` |
| Camadas em profundidade deslizando em velocidades diferentes | `camera/depth-layer-moves` |
| Câmera rasante, quase encostada na tela, passeando pela superfície | `camera/graze-face-tour` |
| Vista de cima que se levanta e revela a cena | `camera/overhead-camera-moves` |
| Objeto explodido em camadas no espaço, com órbita | `camera/space-camera-moves` |
| Página bem inclinada, em perspectiva forte, deslizando | `camera/steep-tilt-glide` |
| Tempo congelado girando em volta, ou câmera se afastando para dar tensão | `camera/tension-camera-moves` |
| Três janelas de código no espaço com a câmera voando entre elas | `camera/terminal-3d` |

### Dados
| Plano | Receita |
|---|---|
| Régua de antes e depois arrastada na tela | `data/before-after-slider-scrub` |
| Gráficos vivos: linha correndo, barras e pontos em tempo real | `data/chart-live-moves` |
| Ponteiro de velocímetro varrendo até o valor | `data/gauge-readout-moves` |
| Lista longa rolando rápido que freia em cima do item certo | `data/scroll-brake-moves` |
| Viagem lateral por uma linha do tempo até a data principal | `data/timeline-travel` |

### Efeitos
| Plano | Receita |
|---|---|
| Peças vazias voam e se montam; os textos entram depois | `effects/assemble-then-type-flyin` |
| Luzes coloridas sobem e o fundo vira do claro para o escuro | `effects/aurora-bloom-bg-flip` |
| Moldura na cor da marca que bate antes do conteúdo aparecer | `effects/brand-frame-snap` |
| Mira que procura e trava no alvo | `effects/fui-hud-moves` |
| Pontos de luz e linhas voadoras em cena escura | `effects/glow-flyline-moves` |
| Ícones com personalidade: pulam, chamam atenção, reagem | `effects/icon-performance-moves` |
| Contador que bate a cada golpe, com pausa curta no impacto | `effects/impact-feedback` |
| Holofote ou brilho passando pelo texto | `effects/light-play-moves` |
| Ondas circulares com o celular no centro e etiquetas em volta | `effects/radial-ripple-phone-chips` |
| Batida com as cores da impressão fora do lugar | `effects/riso-print-hits` |
| Cantos de enquadramento caem e uma linha de leitura varre o documento | `effects/scan-bracket-sweep` |
| Linha varre a página e marca o que importa | `effects/scanline-annotate-focus` |
| A varredura monta a página a partir da planta | `effects/scanline-assemble-flyin` |
| Entradas violentas: o elemento freia em cima da câmera | `effects/slam-entrance-moves` |
| Holofote no escuro revelando uma coisa por vez | `effects/spotlight-sweep-moves` |

### Interação
| Plano | Receita |
|---|---|
| Um botão giratório abre e fecha o espaço entre blocos | `interaction/autolayout-gap-dial` |
| Itens saem do painel e viram objetos no palco | `interaction/canvas-materialize-moves` |
| Várias opções; uma é escolhida e o resto apaga | `interaction/chip-grid-single-select-blackout` |
| Cursores com nome trabalhando juntos | `interaction/collab-cursor-moves` |
| Cápsula de vidro que cresce enquanto o texto é ditado | `interaction/glass-pill-dictation-typing` |
| Hashtag digitada que vira etiqueta | `interaction/hashtag-to-pill-materialize` |
| Seletor vertical passando pelas funções | `interaction/picker-carousel-feature-cycle` |
| Chave grande deslizando entre duas opções | `interaction/segmented-thumb-hero` |
| Tema claro e escuro trocando por varredura | `interaction/theme-switch-moves` |
| Digita na busca e a grade fecha em um só resultado | `interaction/type-and-filter` |
| Onda de voz ao vivo numa cápsula de gravação | `interaction/voice-waveform-live` |

### Abertura
| Plano | Receita |
|---|---|
| Mira desenhada a tinta e o nome da marca impresso letra a letra | `opening/brand-ink-open` |
| Começa colado no detalhe e a grua sobe revelando tudo | `opening/crane-rise-reveal` |
| Paisagem feita de linhas de dados que se juntam | `opening/dataviz-landscape-open` |
| Estilhaços que se juntam e formam a imagem | `opening/fracture` |
| Mar de ícones cinza que ganha cor em ondas | `opening/icon-field-colorize` |
| Nome com letras bem afastadas se desenhando ao mesmo tempo | `opening/letterspace-materialize` |
| Clarão no escuro e cartas abrindo em leque | `opening/magician-card-flourish` |
| Anel de cartões girando em volta do título | `opening/orbit-ring-title-open` |
| Teatro apagado; o holofote acha o cartão principal | `opening/spotlight-hero-card` |
| Título montado de pedaços de traço soltos | `opening/stroke-segment-build` |
| Foto ou vídeo aparece por dentro de letras gigantes | `opening/text-as-mask` |

### Fechamento
| Plano | Receita |
|---|---|
| A frase final se desfaz em grãos | `outro/grain-dissolve` |
| Anel grande encolhe e vira o símbolo ao lado do nome | `outro/logo-shrink-wordmark-lockup` |
| Três letreiros de neon correndo em direções opostas | `outro/neon-triple-marquee` |
| Tudo o que apareceu volta e se junta em volta da marca | `outro/outro-group-photo-launch` |
| A tela se desmonta até sobrar o essencial | `outro/ui-strip-away-outro` |
| Um ícone da tela se transforma na marca | `outro/ui-to-brand-morph` |

### Ritmo
| Plano | Receita |
|---|---|
| Cortes secos com clarão na batida | `rhythm/beat-cut-moves` |
| Lista que sobe um item por batida e troca de cor | `rhythm/beat-step-list-theme-cycle` |
| Fatias de quadrinho com o mesmo assunto em ângulos diferentes | `rhythm/panel-grid-moves` |
| Tela dividida em quatro cenas ao mesmo tempo | `rhythm/quad-split-parallel-scenes` |
| Três cortes seguidos, cada um mais perto do rosto ou do objeto | `rhythm/rhythm-interrupt-moves` |
| Movimento de poucos quadros que de repente fica fluido | `rhythm/sakuga-timing-shift` |
| Congela o lance, circula o detalhe e solta de novo | `rhythm/speed-ramp-freeze` |
| Rajada de cenas curtas de trailer antes do filme | `rhythm/trailer-grammar-moves` |

### Transição
| Plano | Receita |
|---|---|
| Cena nova empurra a antiga de baixo para cima | `transition/bottom-push-stack-wipe` |
| Cartão vira e mostra o outro lado | `transition/card-flip-reveal` |
| Cartões entram de perfil, tombando no ar | `transition/card-flock-tumble` |
| Um círculo da cena abre e vira a próxima | `transition/circle-match-iris` |
| Fundos em degradê que se transformam | `transition/gradient-transition` |
| Uma linha atravessa o corte e continua na outra cena | `transition/line-carry-transition` |
| Mosaico que muda de grade | `transition/mosaic-reframe` |
| A página se abre como porta ou vira como folha | `transition/page-turn-transitions` |
| Tinta que vaza e revela a cena nova | `transition/print-texture-transitions` |
| Chicote, empurrão e luz passando de uma cena a outra | `transition/shot-transitions` |
| Rasgo ou falha digital entre cenas | `transition/tear-streak-transitions` |
| Corte escondido por algo que passa na frente | `transition/transition-hidden-cut` |
| A câmera atravessa o buraco de uma letra | `transition/transition-travel` |
| Clarão que simplifica a marca | `transition/white-flash-logo-simplify-cut` |
| Persianas e formas geométricas trocando a cena | `transition/wipe-transitions` |

### Texto
| Plano | Receita |
|---|---|
| Palavras sobem saindo do desfoque | `typography/blur-slide` |
| Chaves que se abrem e revelam a palavra | `typography/brace-expand` |
| Números em arco girando na contagem | `typography/countdown-arc-scatter` |
| Documento que se escreve sozinho | `typography/document-typewriter-reveal` |
| Palavras voando em profundidade na direção da câmera | `typography/flying-words` |
| Frases que trocam com falha digital | `typography/glitch-cycle` |
| Cor preenche a palavra-chave da esquerda para a direita | `typography/gradient-word-sweep` |
| A primeira palavra ocupa a tela e recua para formar a frase | `typography/lead-word-zoom-assemble` |
| Sublinhado de canetão na palavra-chave | `typography/marker-underline-title` |
| Palavra só de contorno que encolhe e se preenche | `typography/outline-word-fill` |
| Frase impressa no papel, palavra por palavra | `typography/paper-title-card` |
| Etiqueta no meio da frase trocando de palavra | `typography/pill-chip-slot-cycle-handled` |
| Fim da frase trocando de opção | `typography/pill-slot-cycle` |
| Duas palavras nos lados se aproximam | `typography/text-column-converge` |
| Título grande encolhe e vira rótulo da seção | `typography/title-demote-to-label` |
| Letras partidas que se juntam | `typography/type-assembly-moves` |
| Letras caindo com peso | `typography/type-entrance-moves` |
| Letras que engordam na batida do som | `typography/type-rhythm-sync` |
| Digita errado, apaga e corrige | `typography/typewriter-moves` |
| Palavra final girando como caça-níquel | `typography/vertical-word-roll-blur-cycle` |
| Palavra troca junto com uma tira de imagens | `typography/word-relay-filmstrip` |
| Cada benefício com a sua forma geométrica | `typography/word-relay-geometry` |

### Entrada de telas e cartões
| Plano | Receita |
|---|---|
| Fotos passando dentro de uma mira no meio da frase | `ui-entrance/avatar-bracket-carousel` |
| Várias fontes ligadas por linhas a um só lugar | `ui-entrance/bezier-source-converge-merge` |
| Cartões subindo e empilhando | `ui-entrance/card-stack` |
| Cartões em círculo girando | `ui-entrance/carousel-3d` |
| O cartão se copia em fila até o fundo | `ui-entrance/cloner-depth-echo` |
| Baralho distribuído na mesa | `ui-entrance/deck-deal-flyin` |
| O documento vai para o lado e as ações aparecem | `ui-entrance/doc-park-left-pill-deal` |
| Traço de tinta contorna o elemento | `ui-entrance/draw-svg-trace` |
| Elemento com peso e sombra de contato | `ui-entrance/element-body-moves` |
| Centro com tudo ligado em volta | `ui-entrance/integration-hub-map` |
| Itens de lista entrando um a um | `ui-entrance/list-reveal` |
| Cada item cai e aperta a pilha | `ui-entrance/list-stack-press` |
| Moldura de neon corre na frente e a página chega depois | `ui-entrance/neon-frame-forerun` |
| Moldura de neon, giro e queda na posição | `ui-entrance/neon-frame-orbit-drop` |
| Parede de páginas correndo em colunas | `ui-entrance/page-waterfall-wall` |
| Ficha de produto preenchida campo a campo | `ui-entrance/product-card-progressive-assemble` |
| Pontos acendendo em onda a partir do centro | `ui-entrance/radial-wave` |
| Cartões empilhando rápido no centro | `ui-entrance/research-card-stack-scroll` |
| Linhas descem e encaixam na tabela | `ui-entrance/row-embed` |
| Barras com altura e cor em sequência | `ui-entrance/value-stagger-gradient` |
| Parede inteira acendendo quadro por quadro | `ui-entrance/wall-reveal-moves` |
