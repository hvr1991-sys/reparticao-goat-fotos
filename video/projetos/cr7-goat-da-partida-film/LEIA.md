# Cristiano Ronaldo - GOAT da partida (pedido d6a054fb)
Vídeo original mantido igual (720×1280 → 1080×1920), sem trilha e sem efeitos sonoros (pedido).

**v2 (ajuste 1):** tarja simples padrão do kit (`kit/artes-goat/tarjas/simples.png`) na posição original do PNG
(y 1227–1458), sem animação, do início ao fim, com "GOAT" amarelo + "DA PARTIDA" branco (Barlow Condensed Bold 104).
Mosca GOAT (150 px) no centro do topo, entre "spl.sa" e o selo RSL do vídeo, na mesma altura deles (centro y 321).

**v3 (ajuste 2, "coloca em cima da mosca da direita"):** mosca GOAT sobre o selo RSL do canto direito, cobrindo-o:
o selo é apagado no bruto (`delogo=x=576:y=170:w=96:h=88`, coordenadas do 720×1280) e a mosca fica centrada em (935, 320).
Filtro: `[0:v]delogo=...,scale=1080:1920:flags=lanczos[v];[v][1:v]overlay=0:0`.

**v4 (ajuste 3, igual à referência "gol 989 do Robozão"):** logos do vídeo ficam (spl.sa e selo RSL, sem delogo);
mosca GOAT na posição padrão do canto (top 150, right 56, largura 150), logo acima do selo RSL.
Filtro: `[0:v]scale=1080:1920:flags=lanczos[v];[v][1:v]overlay=0:0`.

`python3 gerar.py camada.png` cria a camada fixa (PNG transparente). Montagem: bruto escalado para 1080×1920 +
overlay da camada; áudio original em loudnorm de duas passadas (−14 LUFS); H.264 crf 18 preset slow, AAC 192k.
(v1 tinha a tarja animada e a mosca no canto esquerdo: ver histórico do git.)
