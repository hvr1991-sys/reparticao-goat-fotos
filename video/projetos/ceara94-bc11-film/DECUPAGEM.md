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
