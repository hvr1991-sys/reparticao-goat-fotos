# Memória do editor (ler antes de começar qualquer vídeo)

O que já foi aprendido com o dono do canal em edições anteriores. Vale junto com as regras do `CLAUDE.md`.
Ao terminar um vídeo, acrescente aqui o que o dono aprovou, reprovou ou pediu para mudar.
Os ajustes pedidos pelo painel viram lições no banco (`goat_licoes`, chegam em `w_pedido` → `licoes` e aparecem
no painel em Pedidos → "O que o Claude já aprendeu"): valem tanto quanto esta página.

## Gosto do dono (aprovado / reprovado)
- **Impacto logo no primeiro segundo.** Abertura que mostra só fundo (ex.: tela VHS vazia) "parece erro":
  o letreiro tem de bater em ~0,2 s, com clarão + tremor + som de impacto (Ceará, campanha.html).
- **Comunicar claro > enfeitar.** "Dinâmico e impactante, mas que comunique claramente": a mensagem
  principal (ex.: "988") termina travada no centro, legível, até o fim.
- **Nada de texto sobreposto a outro texto ou ao logo.** Letreiro pequeno do topo alinhado à esquerda,
  na linha do logo, sem encostar nele (CR7).
- **Nada encosta na mosca (logo do canto).** No vídeo do Fortaleza (pedido "A reestruturação") letreiros
  passaram por cima do logo: reservar a faixa superior direita (~x>860, y 120–280) em todas as cenas e conferir
  nos snapshots.
- **Mosca conforme o pedido**: GOAT + Unifor, só GOAT, ou a enviada (`kit/artes-goat/img/mosca-*.png`).
- **Só o logo do Canal GOAT** (`kit/artes-goat/img/logo-branco.png`, sem marcas de parceiros) no canto
  superior direito, ~150 px de largura.
- **Fundo preto de verdade com letras amarelas**; sem brilho/flare amarelo no fundo.
- **Recortes de foto: usar os que o dono manda.** Recorte automático (remove-background) deixou halo e foi
  reprovado. Se precisar recortar, conferir a borda em zoom antes de mostrar.
- **Créditos de foto vão na legenda do post, não dentro do vídeo** (pedido do dono, Série B 2026). Foto de fundo fraca
  (pequena, pouca torcida) foi reprovada: preferir a foto que o dono manda; cortar marcas d'água de perfis fora do quadro.
- **Fotos de atletas** quando o roteiro cita nomes (figurinhas/polaroids com a foto do rosto). Só fotos com
  licença livre (Wikimedia Commons, com crédito em `CREDITOS.md` do projeto) ou enviadas pelo dono.
- **Fidelidade à referência**: quando o dono manda uma referência, copiar luz, textura, cor e animação,
  trocando só as cores para a identidade GOAT.
- **"Com referência ficou tudo igual" (dez/2026)**: o dono reclamou que os vídeos com referências diferentes saíam
  parecidos (legenda amarela + gancho acima da cabeça em tudo). Com referência, ela manda em legenda, gancho, transição,
  câmera, recorte e ritmo; o padrão do canal só vale sem referência. Sempre decupar (`video/tools/decupar_ref.py`),
  preencher a assinatura do estilo e comparar lado a lado no fim (ver COMO-PRODUZIR, passo 2).
- **Entrega em até 45 MB** (H.264 duas passadas) é indistinguível no celular do arquivo de 300 MB.

- **Tarjas do canal** (`kit/artes-goat/tarjas/`, PNG 1080×1920 sem fundo, feitos pelo dono): aspas, simples,
  aspas tela dividida e tela dividida sem aspas. Texto em Barlow Condensed Bold, principal branco e crédito amarelo
  (`#FFD318`), centralizados na tarja. Tela dividida: vídeo em cima, foto embaixo, a tarja cobre a emenda o tempo todo.
  Na edição rápida, posição/tamanho/cor de tudo é do dono (editor do painel): não "corrigir" por conta própria.
- **Legenda nunca sobre a tarja** (pedido do dono): o editor e o `rapido.py` empurram a legenda para fora da faixa
  da tarja (para o lado mais perto) e quebram grupos largos para a legenda caber numa linha só.
- **Tarja sem animação de entrada** (pedido do dono): aparece seca; só sai deslizando (com whoosh) quando tem tempo de
  duração. "Até o fim" fica parada.
- **Corte manual antes da legenda**: o dono corta na linha do tempo do painel (estilo app Fotos); a legenda é sempre
  transcrita do vídeo já cortado, com fade curto no áudio de cada emenda.
- **Painel no visual grafite da Apple** (aprovado: estúdio de vídeo no computador, jeito do app Fotos no celular,
  listas agrupadas como os Ajustes na edição completa, Pedidos numa área só deles). Amarelo só na ação e no corte.

## Estilos já aprovados (projetos-modelo em `video/projetos/`)
| Estilo | Projeto | Ideia |
|---|---|---|
| Documental com arquivo | `alcides-film/` | apresentador recortado só nos ganchos, fotos P&B, tarjas amarelas inclinadas, datas em serifa itálica |
| Arquivo VHS anos 90 | `ceara94-film/` | tela VHS (PLAY, data, contador), letreiro com aberração cromática, polaroids e figurinhas |
| Festa dourada | `pele1000-film/` | fundo preto com confete, letreiro amarelo/dourado, subtítulo em serifa itálica |
| Pôster com número gigante | `cr7-988-film/` | atleta recortado na frente de número gigante (Six Caps), zoom batendo em cada troca de foto, flash, tremor |

Comece copiando a pasta do projeto-modelo mais próximo (`cp -r`), apague as cenas e troque o conteúdo:
fontes, `assets/sfx-limpo/`, grão, poeira e a estrutura de `index.html` já estão prontos.

## Receitas técnicas que funcionam
- **Banco de efeitos do dono (preferir a qualquer outro)**: 581 efeitos do pacote EditorPro em `video/sfx/`
  (licença liberada pelo dono, no git). Escolha pelo catálogo
  `video/sfx-catalogo.tsv` (categoria, nome, segundos): Whoosh, Hits, Risers, Transitions, Interface, HUDs, Foley,
  Diegetic, Emoção, Efeitos, Reverb, Retro, Tonalidade, Ambientes, Natureza. Ouça/meça antes (`ffmpeg -i x -af
  ebur128`), recorte no tamanho usado com fade de entrada e saída e salve como WAV em `assets/sfx-limpo/` (sem crédito na descrição).
  Evite os "Pop-Up" (regra do canal: nada de pop).
- **HyperFrames CLI**: `HF="node $(ls -d /root/.claude/plugins/cache/hyperframes/hyperframes/*/ | tail -1)skills/hyperframes/scripts/plugin-cli.mjs"`;
  `$HF check --json` (erros em `.hyperframes/artifacts/checks/*.json`), `$HF snapshot --at 1.2,3.4`
  (quadros em `.hyperframes/artifacts/snapshots/`), `$HF render --output out.mp4`.
  Sobreposição intencional: `data-layout-allow-occlusion` / `data-layout-allow-overlap`.
  Elemento que só aparece depois: deixe `opacity:0` até a entrada, senão o check acusa `text_occluded`.
- **Zoom de câmera** com `transform-origin` no alto da cabeça (`50% 18%`) para o zoom crescer para baixo e
  não cortar o letreiro do topo.
- **Whoosh do Mixkit** ("cinematic-whoosh-fast-transition"): o pico fica em 1,043 s → `data-start = batida − 1,043`.
- **Música no "drop"**: `data-media-start = tempo_do_drop − tempo_da_batida_no_vídeo`.
- **Volume**: clipes curtos precisam de loudnorm em **duas passadas** (medir com `print_format=json`, aplicar com
  `linear=true`); uma passada só deu −15,7 LUFS. Alvo −14 LUFS.
- **Master**: `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart`.
  Entrega (≤45 MB): duas passadas com `V = 45*8*1024*1024/dur/1000 − 192` kbps, `-maxrate 9M -bufsize 12M`.
- **Legendas**: `python3 video/tools/transcrever.py video.mp4 --modelo medium`; posição logo abaixo do queixo;
  conferir com snapshot que não colidem com letreiros (no Ceará a legenda bateu num letreiro nos "minutos finais").
- **Wikimedia** limita muitas requisições (429): baixar poucas imagens por vez, com pausa.
- **Tabela de campeonato rodada a rodada** (`projetos/serieb2026-film/`, gerado por `gerar.py` a partir de `dados.json`): a Wikipédia
  tem a seção "Desempenho por rodada" com a posição de cada clube em cada rodada (ler com `pandas.read_html`; conferir que cada
  rodada tem as posições 1–20 sem repetir, a de 2026 tinha erro na 32ª). O Wikimedia (pt.wikipedia e upload) pode dar 429 por até
  uma hora: deixar um laço de nova tentativa em segundo plano (até 2 h) e seguir montando com foto provisória.
- **Imagens anexadas no chat** que não estão no disco: estão em base64 no transcript JSONL da sessão.

- **Vídeo deitado (16:9) no Reel**: o painel grava o enquadramento em `tarja.quadro` (o dono arrasta a prévia com o vídeo tocando, ou usa "Enquadrar sozinho" rostos/bola com MediaPipe no navegador); `rapido.py` aplica com `sendcmd` + `crop`. Bola em câmera aberta é pouco confiável: o dono corrige gravando por cima.
- **Entrega em 16:9** (opção do painel nas duas edições): 1920×1080; mosca horizontal padrão do dono = quadros inteiros `kit/artes-goat/img/mosca-16x9-goat.png` e `mosca-16x9-amarelo.png` (logo no canto superior direito, não reposicionar). Vídeo em pé num 16:9 fica inteiro no centro sobre ele mesmo desfocado (nunca barras pretas).

## Checklist antes de entregar
0. Capa 9:16 entregue junto (`<slug>-capa.jpg`), legível também cortada em 4:5 no feed.
1. `$HF check --json` sem erros; snapshots dos momentos de texto (abertura, cada gancho, final).
2. Nenhum texto sobre outro texto, sobre o logo ou cortado na borda; nada cobrindo o rosto.
3. Som: todo movimento com efeito; nenhum efeito cortado no meio; −14 LUFS no final.
4. Créditos de música e fotos em `CREDITOS.md` e nas notas da entrega (Kevin MacLeod exige crédito no post).

- **Toda edição completa 9:16** segue o padrão do dono descrito em `painel-publico/COMO-PRODUZIR.md` (cortar pausas com zoom alternado nas emendas, fade de áudio nas emendas, SFX leves, ganchos só nos trechos importantes, enquadramento livre).
- **Giro de notícias (dez/2026)**: reprovadas a 1ª versão (cartões estáticos, contador "01/06", abertura citando o número de notícias)
  e a 2ª (faixas, empurrão lateral, foto em tela cheia: "não gostei das animações"). A 3ª foi refeita pela referência que o dono mandou
  (Reel da vyron.media, instagram.com/reels/DgzXBotyvbk): fundo de estúdio que troca entre claro, amarelo e preto, atleta recortado no centro,
  palavra gigante extra larga ATRÁS da cabeça, texto pequeno com as palavras faladas, rabisco à mão, cartões inclinados com desenho animado,
  barra de digitação com o assunto, câmera que abre do close e troca com borrão vertical. **APROVADA em 22/12/2026** ("bem legal! Parabéns!"): é o modelo de todo Giro.
  Projeto: `projetos/giro-2212-film/` (`dados.json` + `gerar.py` + `anima.js` + `estilo.css`).
- **Apresentador do Giro (escolha do dono, dez/2026)**: vídeo novo dele só a pedido do dono na conversa, nunca por pedido do painel (gasta crédito); pessoa fictícia de IA, sempre a mesma: imagem `apresentador/apresentador-giro.jpg`,
  personagem "apresentador-giro-goat" no Magnific do dono. Voz **Davi Monteiro** (Magnific `audio_tts`, `eleven_v4`, voz 1455, estabilidade 0.35,
  começo `[casual Brazilian Portuguese accent, talking to a friend, upbeat]`). O dono reprovou a voz Google Chirp ("muita cara de IA") e pediu a fala
  "mais natural possível": roteiro de conversa ("Olha só", "tá", "pra"), tudo numa gravação só com `[pause 1s]` entre as notícias, depois cortar.
  Ele fala em 6 ou 7 janelas curtas (abertura, viradas e despedida), não no vídeo todo. Cada janela: pedaço do áudio → `video_speak` omnihuman
  (180 créditos/s, 5 a 20 min; pedir todas juntas) → `video_remove_background` Portrait, borda refinada, VP9, `high` → `assets/apresentador/<batida>.webm`;
  `dados.json` `herois.apre.clipes` diz o segundo da narração em que cada arquivo começa; conferir com `confere_apresentador.py`.
  Aprovar voz e roteiro ANTES de gerar os vídeos dele. Custo por Giro: ~5 mil créditos. Marcar o post como conteúdo gerado por IA.
- **Atleta recortado de foto (regra do dono, dez/2026)**: nunca terminar na cintura ou no peito no meio da tela. A base do recorte encosta na
  base do vídeo (o `gerar.py` do Giro confere isso); se não der, suavizar MUITO o fim. Cartão nunca cobre rosto: com vários jogadores, vai no alto.
- **Recorte de foto sem halo**: BiRefNet (onnx fp32, uma foto por processo por causa da memória, ~25 s cada); depois apertar a borda ~1 px,
  puxar a cor da borda de dentro do atleta e tirar pedaços soltos. Fotos oficiais no banco `fotos/`.
- **Kit 0.5.1 (dez/2026, "somar, não trocar")**: "Análise de lance" é uma tela própria do painel (`lance_painel.py` + `lance.py`; o dono aprova a prévia antes de montar).
  A linha do tempo nova (`linha2.js`) fica em aba ao lado da atual, em amarelo; nas edições só vira a principal quando o dono pedir, mas "Ajustar na linha do tempo" de qualquer pedido abre sempre nela (pedido do dono).
- **Narração pelo Magnific na edição completa** (pedido do dono, dez/2026): só quando o briefing traz a linha `Narração: Magnific — …`; das vozes da lista, o dono só ouviu e aprovou a Davi Monteiro.
- **Filme de apresentação do Editor GOAT** (dez/2026, `projetos/editor-goat-film/`, 16:9, 77 s, ainda sem retorno do dono): feito sobre a referência dele de
  lançamento de app ("bastante elegante", fundo branco): palavras gigantes que trocam por desfoque curto, marca que vira janela, câmera que mergulha no botão,
  clique que vira pílula preta com ✓, cartão arrastado para o campo, volta à tela inteira, fotos em cortes secos, três cartões que inclinam, frases curtas e
  branco que encolhe dentro do logo. Só o laranja virou amarelo; seta e traço amarelos finos somem no branco (usar bola amarela com seta preta).
  Tempos em batidas (`gerar.py`, 118 BPM), `cam(cena, batida, duração, x, y, zoom)` em `anima.js` e `snap.sh` para conferir por batida.
  Telas reais do painel: `captura-telas.js` fotografa cada estado com pedidos de exemplo (sem nome de pessoas); agulha, relógio e vídeo vão por cima.
- **Render longo do HyperFrames**: rodar o comando inteiro em segundo plano (com `&` dentro de um comando curto ele é cancelado quando o comando termina).
- **Filme de apresentação do GOAT Cortes** (dez/2026, `projetos/cortes-goat-film/`, 16:9, 84 s, ainda sem retorno do dono): mesmo estilo do filme do Editor, 125 BPM, com os cortes que ele mandou.
  Para mostrar "deitado vira vertical": quadro cheio escurecido fora de uma janela 9:16 amarela que anda onde o motor real calculou; depois a janela sai do quadro e vira o vídeo em pé, os dois em sincronia.
  O vertical do sistema acerta closes e jogada aberta, mas perdeu a bola na finalização do gol do CR7 e do Mané: escolher trecho conferindo a folha de contato do vertical.
- **Giro especial sem narração** (dez/2026, `projetos/giro-natal-2026-film/`, 69 s): mesmo motor do `giro-2212-film`; `sem_voz.py` inventa os tempos (cortes na batida, leitura garantida) e a trilha
  fica cheia. Se a narração chegar depois, seguir "Como refazer" no `CREDITOS.md` do projeto. `cima=1` numa batida põe a palavra na frente do recorte quando um braço cobriria uma letra;
  grupo de jogadores e braços erguidos: descer o recorte até a palavra ficar livre. Neymar no Santos e fotos novas de clubes ainda faltam no banco `fotos/`.
- **Narração Supertonic 3** (pedido do dono, dez/2026): opção sem crédito nos dois editores; "as vozes devem seguir a entonação e estilo de fala descrito no pedido" (vale também para o Magnific). Tom por frase em `tools/narrar.py`; o dono ainda não disse qual voz prefere.
- **Vinheta CENTRAL DO ROBOZÃO** (dez/2026, `projetos/central-robozao-v2-film/`, 8 s, 1080p60, visual aprovado pelo dono): ele recusou a versão 3D escura ("queria algo mais dinâmico e moderno")
  e pediu para não usar nada de robô que tenha enviado antes. A v2 é colagem gráfica: letra gigante, foto real em retícula, anel que abre a próxima cena, uma troca a cada 0,25 a 0,5 s, só preto, amarelo e branco.
  `bash gerar.sh` faz tudo em ~1 min (Canvas quadro a quadro, 4 páginas do Chromium em paralelo); a 3D no Cycles levaria mais de 2 h. Mostrar a prévia ao dono ANTES do render longo.
  Ajustes que ele pediu: trilha "mais impactante" (o trap épico com coro sintético foi recusado; a nova, em `trilha.py`, é phonk + pancadas de trailer + torcida, com silêncio antes de cada queda), final sem o logo do Canal GOAT e nome do programa menor.
- **Personagem e "AI slop" em Three.js** (pedido do dono, dez/2026): nos dois editores é a regra, no lugar de imagem ou vídeo gerado por IA (do Magnific, só narração gasta crédito). Base pronta em `video/modelos/personagem3d/`.
