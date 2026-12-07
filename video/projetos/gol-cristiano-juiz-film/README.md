# Gol do Cristiano — câmera do juiz (corte simples)

Pedido "gol cristiano Juiz v2" (painel). Só o corte, sem legenda, mosca nem trilha; formato deitado original.

- Fonte: Drive `1r2A-IXANcOuYJpa4VW0j_uUAYhiZQ9d-` (1920×1080, 23,976 fps, SDR BT.709, 599,8 s).
  Baixar: `curl -L -o bruto.mp4 "https://drive.usercontent.google.com/download?id=1r2A-IXANcOuYJpa4VW0j_uUAYhiZQ9d-&export=download&confirm=t"`
- Trecho: 7:01–7:25 (`-ss 421 -t 24`). Gol aos 7:12 (11 s no corte); GOAL no telão ~7:22.
- Vídeo: H.264 duas passadas, 14 Mb/s (máx. 15M), preset slow, yuv420p, +faststart → ~42,5 MB.
- Áudio: original, `aresample=192000,volume=3.95dB,alimiter=limit=0.85:attack=5:release=50:level=false,aresample=48000`, AAC 192k → −13,9 LUFS, pico −1,3 dBFS.
- Entregas: `gol-cristiano-juiz-v2.mp4`, `previa-gol-cristiano-juiz-v2.mp4`, `gol-cristiano-juiz-capa-v2.jpg` (quadro do gol).

## v3 (ajuste 2: "aumente mais o tempo, deixe mais tempo a comemoração")
- No bruto a comemoração termina num corte de cena em 444,86 s (7:24,86); depois vem outro lance, e não há
  outra imagem da comemoração no arquivo. A v2 terminava em 7:25 e mostrava 0,14 s do lance seguinte.
- Novo trecho: 6:51–7:24,84 (`-ss 411 -t 33.84`, 33,8 s): 10 s a mais de jogada antes e fim exatamente no último
  quadro da comemoração. Gol aos 21 s do corte.
- Vídeo: duas passadas 10,9 Mb/s (máx. 12M) → 46,9 MB (< 45 MiB). Áudio: mesma cadeia com `volume=5.3dB` → −13,9 LUFS.
- Entregas: `gol-cristiano-juiz-v3.mp4`, `previa-gol-cristiano-juiz-v3.mp4`, `gol-cristiano-juiz-capa-v3.jpg`.
