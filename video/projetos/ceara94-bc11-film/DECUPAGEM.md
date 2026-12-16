# Decupagem das referências — Ceará 94 (Branded Content 11)

## Ref. 1 — "Apresentador em poltrona com tipografia vermelha 3D" (Reel 9:16, 47 s, 26 planos, plano médio 1,8 s)
- Câmera: zoom rápido de entrada a cada troca; desfoque forte do quadro inteiro como transição.
- Recorte: pessoa recortada (contorno branco fino) sobre estúdio claro off-white; às vezes sobre faixas diagonais vermelhas/brancas; cena escura de "autoridade" com luz de abajur.
- Texto: palavra gigante 3D (extrusão) ATRÁS da pessoa, entrando letra a letra; palavras menores na FRENTE misturando condensada grossa com manuscrita itálica; bloco de linhas que vai se empilhando a cada frase; texto em arco em volta da cabeça.
- Elementos: ícones/objetos 3D de vidro flutuando e girando; cartões/papéis girando em 3D.
- Final: apresentador falando para a câmera, título curto acima e setas desenhadas.

## Ref. 2 — "Horizontal intenso com tipografia 3D e cortes rápidos" (16:9, 33 s, 33 planos, plano médio 1,0 s)
- Palavra a palavra entrando em posições diferentes da tela; palavra multicolorida; número gigante.
- Pessoa recortada sobre fundo branco; efeito pixelado (mosaico) na entrada de cena.
- Tela inteira borrando em velocidade como transição; câmera na mão / zoom rápido.

## Assinatura do estilo
1. Apresentador recortado (contorno branco) sobre estúdio claro, palavra gigante 3D atrás da cabeça entrando letra a letra.
2. Palavras menores na frente: condensada em pílula + manuscrita.
3. Troca de cena com desfoque forte do quadro inteiro + zoom de entrada.
4. Bloco de texto empilhando frase a frase sobre faixas diagonais.
5. Objetos/cartões flutuando em cena clara sem apresentador.
6. Cena escura com luz de abajur; texto em arco na cabeça; final com título acima e setas.

## Plano de aplicação (tempos do vídeo editado)
| Item | Onde entrou |
|---|---|
| 1 palavra 3D atrás | 1994 (0,1 s), VEM COMIGO, DIMAS, SÉRGIO, VOZÃO, GIGANTES, FINAL, TAÇA, PÊNALTI, EXPULSÃO, DOLOROSO, ORGULHO, COMENTÁRIOS, SEGUE |
| 2 pílula + manuscrita | todas as cenas com apresentador (Filgueiras, Alves, Grêmio, claríssimo, valentia, @canalgoatbr…) |
| 3 desfoque + zoom | todas as 17 trocas de cena, cada uma com whoosh |
| 4 bloco empilhado + faixas | abertura "o Ceará impressionou todo o país… Copa do Brasil" (faixas amarelo/preto GOAT no lugar do vermelho) |
| 5 cartões flutuando | elenco do Palmeiras (Velloso, Roberto Carlos, César Sampaio, Zinho, Rivaldo, Edmundo, Evair) |
| 6 cena escura com abajur | pênalti não marcado / expulsão no Olímpico; arco na cabeça em "Você conhece essa história?"; final "COMENTÁRIOS" com setas desenhadas |
| Ref. 2: palavra a palavra em posições diferentes + palavra multicolor | "mesmo os torcedores ALVINEGROS que não eram nascidos…" (ALVINEGROS em letras preto/branco alternadas) |
| Ref. 2: mosaico pixelado + número gigante | Castelão entrando pixelado, "0 × 0" gigante |

Substituições: vermelho da referência → amarelo #FFD318 e preto (identidade GOAT); ícones de vidro 3D → cartões com fotos dos jogadores, estrelas e cartão vermelho (não havia ícones adequados ao tema). Sem fotos de Dimas Filgueiras e Sérgio Alves com licença livre disponível (Wikimedia bloqueou as buscas): os dois aparecem só em tipografia.

## Ajuste 1 (16/12) — "use o estilo do link, variando entre recorte e imagem completa"
Redecupagem da ref. 1 (`decupar_ref.py`, 26 planos): a referência ALTERNA (a) apresentador recortado pequeno em estúdio
claro com palavra 3D gigante atrás e (b) o quadro inteiro do bruto com o título curto ACIMA da cabeça, texto em arco por
cima do cabelo e apoio no peito; telas cheias de objetos entram onde a imagem do apresentador sobra.

| Cena | Tempo | Tipo |
|---|---|---|
| 1994 / bloco empilhado | 0–8,1 | recorte |
| arco "Você conhece essa história?" + VEM COMIGO | 8,1–11,1 | imagem completa |
| DIMAS | 11,1–13,9 | recorte |
| SÉRGIO | 13,9–17,1 | imagem completa |
| VOZÃO | 17,1–21,2 | recorte |
| GIGANTES | 21,2–24,6 | imagem completa |
| Internacional/Palmeiras, elenco | 24,6–39,5 | tela cheia (cobre as emendas 35,1 e 37,3) |
| FINAL | 39,5–43,6 | recorte |
| ALVINEGROS… | 43,6–47,4 | imagem completa |
| "conhecem A HISTÓRIA" | 47,4–49,2 | tela cheia (cobre o trecho em que ele se inclina para a câmera) |
| 0 × 0 | 49,2–52,4 | tela cheia |
| TAÇA, PÊNALTI (abajur) | 52,4–61,0 | recorte |
| EXPULSÃO | 61,0–65,8 | imagem completa escurecida |
| DOLOROSO | 65,8–69,5 | imagem completa P&B |
| ORGULHO | 69,5–74,2 | recorte |
| COMENTÁRIOS + setas | 74,2–80,0 | imagem completa |
| SEGUE | 80,0–83,55 | recorte |

- Toda troca de cena cai exatamente numa emenda do bruto (nenhum pulo de corte aparece).
- Recorte refeito com RobustVideoMatting (ONNX, `rvm_recorte.py`): cabelo fio a fio, cor descontaminada, contorno branco fino.
- Em imagem completa nada fica entre o topo da cabeça e o queixo: título acima, apoio só no peito (y ≥ 1440).
- Para refazer os vídeos do apresentador: `python3 montar_apresentador.py bruto.mp4 rvm_resnet50_fp32.onnx`.

## Ajuste 2 (16/12) — "mude TODAS as animações e só use recorte se ficar 100% perfeito e poucas vezes"
- Recorte retirado por completo: o apresentador fica sempre em quadro inteiro (sem risco de borda imperfeita).
- Linguagem nova de animação (nada do ajuste 1 foi reaproveitado: sem palavra 3D, pílula, manuscrita, desfoque, cartões flutuando, faixas diagonais, abajur, arco, setas):
  - câmera: enquadramento aberto/fechado alternando nas emendas com zoom batendo, aproximações suaves no meio da fala, deriva de câmera na mão;
  - títulos acima da cabeça, cada um com entrada diferente: número que rola (1994), máscara com barra amarela, fatias que se encontram, carimbo, contorno que se enche, digitação com cursor, letras que caem e racham (GIGANTES), zoom de longe;
  - etiquetas no peito (placa preta com friso amarelo, abrindo da esquerda ou da direita) e frases digitadas;
  - telas cheias novas: frase empilhada revelada por barra (abertura), INTERNACIONAL riscado + PALMEIRAS bicampeão, escalação do Palmeiras 94 em linhas com foto e número, CONHECEM A HISTÓRIA, placar Ceará 0×0 Grêmio no Castelão, PÊNALTI + carimbo CLARÍSSIMO sobre o Olímpico P&B;
  - transições: persiana de faixas amarelas/pretas e empurrão com friso amarelo (bordas marcadas);
  - final: caixa de comentário sendo digitada e botão "+ @canalgoatbr" que vira "SEGUINDO".
- Efeitos sonoros trocados por outros do banco (prefixo `n_` em `assets/sfx-limpo/`).
- `assets/presenter.mp4` (fora do git): `montar_apresentador.py` — só a parte de cima (sem RVM) já basta nesta versão.

## Ajuste 3 (16/12) — "refaça totalmente, extremamente fiel à referência, recorte 100% perfeito, variação de animações; Castelão aos 29 s fora do assunto"
Edição refeita do zero sobre a ref. 1 (Reel DfAKqHUMPS7, redecupada: 26 planos, plano médio 1,8 s). Vermelho → amarelo #FFD318 e preto; fontes do
canal (Barlow Semi 800 nas palavras pesadas) + manuscrita (Caveat) e serifa itálica (Playfair) como a referência.

| Tempo | Tipo de plano da referência | Conteúdo |
|---|---|---|
| 0–2,05 | recorte em estúdio claro, palavra gigante 3D atrás entrando letra a letra, objeto de vidro voando na frente | "em" + 1994, taça de vidro |
| 2,05–4,2 | idem, troca com chicote borrado | o CEARÁ; "impressionou" + TODO O PAÍS no peito |
| 4,2–8,1 | tela de objeto clara (cartões de vidro empilhados, lupa, legenda pequena digitada) — entra com estouro de luz | campanha HISTÓRICA; cartão gira e vira COPA DO BRASIL 1994 |
| 8,1–11,1 | quadro inteiro com texto em arco por cima da cabeça + número/palavra empilhada no peito | VOCÊ CONHECE / ESSA HISTÓRIA?; VEM COMIGO |
| 11,1–17,1 | recorte sobre faixas diagonais, bloco de linhas empilhando (linha nova em cima) | Dimas Filgueiras, Sérgio Alves |
| 17,1–21,3 | quadro inteiro, título acima da cabeça com manuscrita por cima, subtítulo, setas no peito | o VOZÃO montou um time; TALENTOS da base |
| 21,3–30,8 | tela escura com vinheta quente, serifa itálica + palavra pesada, ícone de vidro; acende em amarelo (como a ref. acende em vermelho) | derrubando GIGANTES (escudo tomba), INTERNACIONAL eliminado, PALMEIRAS bi paulista/brasileiro (sem foto) |
| 30,8–32,4 | quadro inteiro, palavras em posições diferentes | e contava com NOMES como… |
| 32,4–39,5 | tela de objeto: cartões dos jogadores voando para a câmera, lupa com aumento varrendo a grade | 7 craques do Palmeiras; CRAQUES |
| 39,5–43,6 | recorte em estúdio: FINAL gigante; vira FAÇANHA alta e estreita (como "Omad") | diante do GRÊMIO; impressionante |
| 43,6–47,4 | recorte em sala escura com abajur (cena de "autoridade"), P&B | ALVINEGROS letra cheia/contorno |
| 47,4–52,4 | papel rasgado com alfinete (cobre a inclinação para a câmera), depois papel sobre o Castelão com o apresentador embaixo | CONHECEM a história; jogo de ida 0×0 NO CASTELÃO |
| 52,4–57,6 | quadro inteiro, título acima + vidro no peito; câmera fecha devagar | a TAÇA, nas mãos do VOZÃO, não fosse… |
| 57,6–61,0 | fechadura dourada revelando o estádio (P&B) e a câmera atravessando | PÊNALTI claríssimo; ESTÁDIO OLÍMPICO |
| 61,0–65,8 | quadro inteiro na penumbra (luz de abajur) | EXPULSÃO, cartão vermelho de vidro, 80'→90' |
| 65,8–69,5 | quadro inteiro P&B | perder o título daquela maneira; DOLOROSO |
| 69,5–74,2 | estouro de luz → recorte em estúdio com raios amarelos e estrelas de vidro | ORGULHO, VALENTIA, NINGUÉM APAGA |
| 74,2–80,0 | quadro inteiro, título + balão de vidro digitando | COMENTÁRIOS |
| 80,0–83,55 | final da referência: título acima e setas no peito | @CANALGOATBR e a Unifor |

- Recorte só em 4 trechos (~23 s), em tamanho cheio (sem borda reta dos ombros), palavra gigante com a base passando atrás do cabelo.
- Recorte: RobustVideoMatting (cabelo fio a fio) + máscara de pessoa do MediaPipe abaixo da testa, que tira a cadeira gamer que o RVM deixava pela metade.
- Foto do Castelão só quando ele é citado (0×0 no Castelão); Olímpico só no "Estádio Olímpico".
- Efeitos sonoros novos do banco (prefixo `t_`), nenhum repetido das versões anteriores.
