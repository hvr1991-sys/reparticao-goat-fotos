# Câmera do Árbitro Al Nassr: gol do Cristiano Ronaldo

Pedido do painel f9d98d3c ("Camera do Arbitro Al Nassr"). Briefing: só o corte do gol do CR7, sem trilha e sem mais nada.

- Bruto: https://drive.google.com/file/d/1duPkGKLvAgCpe8agwOXC2FmUbAOUdM-2/view (1920×1080, 50 fps, 9:59,8).
  Baixar com `curl -L "https://drive.usercontent.google.com/download?id=1duPkGKLvAgCpe8agwOXC2FmUbAOUdM-2&export=download&confirm=t"`
  (o gdown novo não aceita `--fuzzy` e o host docs.googleusercontent.com é bloqueado pelo proxy).
- Único gol do vídeo: CR7 (camisa 7, braçadeira) na primeira trave, bola na rede em ~7:12,0 (432,0 s);
  "GOAL" no telão de 7:19 a 7:24.
- Corte entregue: 7:01,0 → 7:25,0 (`-ss 421 -t 24`), 16:9 original, sem legenda/mosca/trilha.
  Áudio original com fade de 20 ms nas pontas e loudnorm em duas passadas (−14 LUFS).
  H.264 9 Mb/s duas passadas, AAC 192k → `camera-arbitro-gol-cr7.mp4` (27 MB).
