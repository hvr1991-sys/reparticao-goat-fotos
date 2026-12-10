# Bruno Pet — técnico do Flamengo em 2027 (pedido da4e1200)

Vídeos (mp4/webm) não vão para o git. Para refazer a partir do bruto (link do Drive no pedido):

```bash
cd video/projetos/bruno-flamengo-film
python3 ../../tools/baixar.py "<link do Drive do pedido>" bruto.mov
ffmpeg -i bruto.mov -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k bruto.mp4
ffmpeg -i bruto.mp4 -vn -ac 1 -ar 16000 bruto.wav
python3 cortes.py bruto.mp4 bruto.wav          # corta as pausas → assets/presenter.mp4 (115,64 s) e cortes.json
python3 ../../tools/recorte_ganchos.py assets/presenter.mp4 0-3.1 34.25-36.6 77.65-79.5 83.15-84.55 109.75-110.9
python3 gerar.py                               # index.html (SEM=1 python3 gerar.py → versão sem legenda)
```

- Legendas: `fala.words.json` (Whisper medium do vídeo já cortado) → `python3 ../../tools/legendas.py fala.words.json compositions/legendas.html "Petti,=Pet," "Jardini,=Jardine," "Seni,=Ceni," "Seni.=Ceni." "Guanás,=Guanaes," "apostos.=aposta." "surgiam=surgiu"` e trocar `bottom: 540px` por `top: 1022px` e `font-size: 74px` por `62px` (ajuste 1: legenda mais baixa e menor, sem encostar nos cards).
- Tudo (cenas, cards, ganchos, efeitos, zoom nos cortes) está em `gerar.py`, com tempos do vídeo já cortado.
- Capa: `capa/capa.html` (Playwright, 1080×1920) → `bruno-flamengo-capa.jpg`.

## Ajuste 2 (fotos de torcida e de título do dono)
- `assets/img/torcida.jpg` (cenas fs1 e fs2) e `assets/img/titulo.jpg` (fs3, foco 46% 50%) substituem as fotos do Wikimedia.
- Bruto: se o `gdown` for barrado pela rede, `curl -L -o bruto.mov "https://drive.usercontent.google.com/download?id=19n3EVbIcKDRBs4GJgioVGFLi_R0KdoEn&export=download&confirm=t"`.
- Áudio final (o render sai em −24,7 LUFS e tem picos de SFX): `-af "volume=13.9dB,acompressor=threshold=-14dB:ratio=4:attack=2:release=80:makeup=1.6,alimiter=limit=0.7:attack=5:release=100:level=false"` → −14,3 LUFS, pico real −0,9 dB.

## Ajuste 3 (nova foto de torcida, só a versão sem legenda)
- `assets/img/torcida.jpg` trocada pela foto do mosaico enviada pelo dono (450×600; cenas fs1 e fs2).
- Se o plugin HyperFrames não estiver em `~/.claude/plugins`, o CLI do `video/node_modules/hyperframes/bin/hyperframes.mjs` serve (inclusive para o `recorte_ganchos.py`).
