# Créditos: apresentação do Editor GOAT (dez/2026)

- **Música**: "Inspired", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post:
  > Música: "Inspired" — Kevin MacLeod (incompetech.com), licença CC BY 4.0.
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito.
- **Imagens**: trechos de vídeos entregues pelo próprio editor e telas reais do painel (com pedidos de exemplo).
- **Fontes tipográficas**: Host Grotesk, Lexend e Barlow Condensed (licença OFL, uso livre).
- **Referência de estilo**: vídeo enviado pelo dono (só o estilo; nenhum material dele foi usado).

Refazer: `python3 gerar.py` (textos e tempos, em batidas de 118 BPM; aparência em `estilo.css`, movimento em `anima.js`) e render com o HyperFrames.
Os trechos `assets/video/*.mp4` não vão para o git: saem dos vídeos entregues (chamada-supercopa-2 v2, chamada-supercopa v6, cr7-40mais v3, giro) com os cortes de `trechos.sh`.
Telas reais: `captura-telas.js` abre o painel com pedidos de exemplo e fotografa cada estado.
Conferir por batida: `./snap.sh folha.jpg 1 5 9 ...`.
