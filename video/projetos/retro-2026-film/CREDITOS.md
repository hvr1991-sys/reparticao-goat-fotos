# Créditos: Retrospectiva 2026 (pedido "Retro", ajuste 1)

**Música (crédito obrigatório no post):** "Funkorama" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Narração:** voz de IA "Vinícius Cordeiro" (Magnific, voz 1281, `eleven_v4`, estabilidade 0.35), escolhida pelo dono no pedido. Marcar o post como conteúdo com voz gerada por IA.

**Imagens:** 12 Reels do @canalgoatbr enviados pelo dono no ajuste; recortes do CR7 dos projetos `giro-2212-film` e `cr7-988-film`. Efeitos: `video/sfx/`. Fontes: Alfa Slab One, Playfair Display, Space Mono (OFL), Barlow Condensed.

## Ajuste 2 (v2)
- Cenas na ordem de publicação dos Reels, com a Supercopa no fim (`ORDEM` no `gerar.py`); papéis de fundo trocados em `FUNDO` para vizinhas não repetirem a cor.
- Narração nivelada bloco a bloco (`lufs` no `mix.py`): as duas frases antes das entrevistas estavam ~9 dB mais baixas na gravação.
- FALTA: Reel DQhyVILD6Rw (CR7 abraçado com o repórter, 1ª exclusiva, publicado em 01/11/2025). O Instagram só mostra para quem está logado; o dono precisa enviar o arquivo. Pela data entra logo depois da abertura; precisa de uma frase nova de narração (mesma voz).

## Ajuste 3 (v3)
- Final novo com a agenda (cenas 14 a 17 do `gerar.py`): "calma aí", 31/12, clássico de 01/01 e quadro com os 4 jogos. Locução do dono em `assets/voz/n2.mp3` (mesma voz e ajustes), colada aos 65 s da narração pelo `mix.py`.
- A despedida ficou em "Obrigado por viver tudo isso com a gente"; "E o próximo... promete! Segue o Canal GOAT!" saiu da fala (segue em `n.mp3`) e o convite para seguir foi para o quadro final.
- Recortes novos, dos projetos `giro-natal-2026-film` (CR7 com a taça) e `giro-2212-film` (Al Hilal; foto Saudi Pro League).
- O Reel DQhyVILD6Rw foi tentado de novo e continua fechado pelo Instagram.

## Como refazer
1. `./baixa.sh`: baixa os 12 Reels **um de cada vez** (a função usa o mesmo nome temporário por pedido: em paralelo os arquivos se misturam) em `assets/brutos/01.mp4` … `12.mp4`; narração em `assets/voz/n.mp3`.
2. `./trechos.sh && python3 papel.py && ./sons.sh && python3 gerar.py && python3 mix.py`
3. `hyperframes render --fps 30 --output mudo.mp4` e `./entrega.sh retro-2026`

Os Reels não vão para o repositório; a narração (`assets/voz/n.mp3`) vai, para os ajustes não gastarem créditos de novo. Roteiro em `roteiro.txt`.
