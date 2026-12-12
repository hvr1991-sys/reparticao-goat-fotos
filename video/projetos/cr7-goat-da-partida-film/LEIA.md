# Cristiano Ronaldo - GOAT da partida (pedido d6a054fb)
Vídeo original mantido igual (720×1280 → 1080×1920), sem trilha e sem efeitos sonoros (pedido).

**v2 (ajuste 1):** tarja simples padrão do kit (`kit/artes-goat/tarjas/simples.png`) na posição original do PNG
(y 1227–1458), sem animação, do início ao fim, com "GOAT" amarelo + "DA PARTIDA" branco (Barlow Condensed Bold 104).
Mosca GOAT (150 px) no centro do topo, entre "spl.sa" e o selo RSL do vídeo, na mesma altura deles (centro y 321).

`python3 gerar.py camada.png` cria a camada fixa (PNG transparente). Montagem: bruto escalado para 1080×1920 +
overlay da camada; áudio original em loudnorm de duas passadas (−14 LUFS); H.264 crf 18 preset slow, AAC 192k.
(v1 tinha a tarja animada e a mosca no canto esquerdo: ver histórico do git.)
