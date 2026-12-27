# Gol desenhado 2: cabeçada de Cristiano Ronaldo, Barcelona 0 x 1 Real Madrid, final da Copa do Rei, 20/04/2011 (103')
- Referência do dono: "Gol desenhado" (contorno à mão a 12 desenhos/s, papel azul, GOL/OPS escritos, minicenas que viram estrelas). Mesmo traço do `gol-desenhado-film`.
- Desenho 100% por código. O vídeo do lance não estava acessível: o instante da cabeçada, o goleiro, os marcadores e a comemoração são contornos tirados
  de fotos do jogo (`poses.pkl.xz` guarda só as silhuetas, nenhuma foto); a jogada (tabela Marcelo–Di María, cruzamento da esquerda, bola de volta no
  ângulo oposto) segue as crônicas (UEFA, Sky Sports, ESPN) e é animada com o `boneco.py`.
- Sons: banco do dono (`video/sfx/`); toques, cabeçadas e rede sintetizados no `som.py`. Sem música de terceiros, sem crédito obrigatório.

## Refazer
`./monta.sh trabalho saida.mp4` (opencv-python e numpy). `python3 filme.py saida/ 70 112` desenha só alguns quadros. Capa: `capa.py saida.jpg`.
Tempos em `N1..N4` e `S1..S3` do `filme.py`. `boneco.py` serve para qualquer outro gol: `corpo()`, `corre()`, `mistura()` com pose de foto.

## v3 (ajuste do dono)
As minicenas repetidas do final saíram; no lugar, `cena5`: ele corre, salta girando e pousa de costas com SIIU na tela (tempos em `S5`), e as cinco estrelas
saem do corpo dele para formar a cabeçada. Animado à mão no `boneco.py`; o grito é torcida do banco `video/sfx/`, não a voz dele.
