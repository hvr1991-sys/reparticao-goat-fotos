# Créditos: apresentação do GOAT Cortes (dez/2026)

- **Música**: "Werq", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post:
  > Música: "Werq" — Kevin MacLeod (incompetech.com), licença CC BY 4.0.
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito.
- **Imagens**: cinco cortes enviados pelo dono, feitos pelo próprio GOAT Cortes (Al Ahli x Al Nassr, Supercopa Saudita). Direitos da transmissão: conferir antes de publicar.
- **O que é real**: telas do painel e do editor (v2.58.20, com lista e agenda de exemplo); verticais e caminho da janela 9:16 gerados pelo motor do sistema (`servidor/reenquadrar.mjs`); medidor do grito calculado sobre o áudio do corte do CR7 (`assets/motor.json`); placar mudando na transmissão.
- **O que é ilustração**: agenda, cartões dos três sinais, conversa do Telegram, régua da sensibilidade e cartões de resumo.
- **Fontes tipográficas**: Host Grotesk, Lexend e Barlow Condensed (licença OFL).

Refazer: `./trechos.sh <cortes> <verticais>` (os MP4 não vão para o git), `python3 gerar.py` (textos e tempos em batidas de 125 BPM; aparência em `estilo.css`, movimento em `anima.js`) e render com o HyperFrames. Conferir por batida: `./snap.sh folha.jpg 1 5 9 ...`.
Telas reais: `node captura-telas.js <pasta do GOAT Cortes> <pasta com c1..c3.webm> pc|cel|ed`.
