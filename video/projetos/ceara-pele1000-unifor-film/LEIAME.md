# Ceará estraga a festa do jogo mil de Pelé — Branded Content Unifor 10 (9:16, sem legenda)

Referências: "Apresentadora clean com textos e interface" + "Colagem editorial vermelha com recortes e papel" (cores e fontes GOAT).

Refazer do zero:
1. Bruto: Drive `1m0NPUgJ65ECttQUlBvrqYHxePVwtjzkX` (1080×1920, 69 s). Corte das pausas: `ffmpeg -i bruto.mp4 -filter_complex_script dados/fc.txt -map "[v]" -map "[a]" -c:v libx264 -crf 16 assets/video/apresentador.mp4`
   (`dados/cortes.json` = trechos que ficam; `dados/mapa.json` = [início no bruto, fim, início no cortado]).
2. Recortes (ajuste 1: matting de vídeo RobustVideoMatting resnet50, cabelo fio a fio, sem halo): baixar
   `rvm_resnet50_fp32.onnx` (github.com/PeterL1n/RobustVideoMatting, release v1.0.0) em `/root/models/` e, para cada janela
   0-5.6 13.8-16.95 17.0-19.95 25.2-27.75 30.9-34.35 37.1-38.5 50.4-51.85 (na ordem, NN=00..06):
   `python3 recorte_rvm.py assets/video/apresentador.mp4 assets/cut/gancho-NN.webm A B 1.0`
3. Trilha (`assets/music/trilha.wav`): Hustle 0–25,35 s + Cut and Run a partir de 27,2 s (loudnorm −16 cada), volume 0,05 no HTML.
4. `python3 gerar.py` → `index.html`; `hyperframes render --output render.mp4`; −14 LUFS em duas passadas; H.264 duas passadas ≤45 MB.
Capa: `capa.html` (screenshot 1080×1920; usa `assets/img/capa-recorte.png`, quadro do recorte 03).

Ajuste 1 (v2): elementos tirados de cima do rosto (rosto em x 330–830, y 600–1260; `dados/rosto.json`), elipses atrás do recorte, textos em arco maiores, polaroide de baixo entra por baixo; capa v2 com olhos abertos e título abaixo do queixo.
