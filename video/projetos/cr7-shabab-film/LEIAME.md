# CR7 x Al-Shabab (Henrique Veiga) — edição completa 9:16, sem legenda

Refazer do zero:
1. Bruto: Drive `1fBFSngM6rtY7B_KpMvUJhm8uKqtM5vMc` (4K em pé, 124 s) → `ffmpeg -i bruto.mp4 -vf scale=1080:1920,fps=30 base1080.mp4`.
2. Corte das pausas: `ffmpeg -i base1080.mp4 -filter_complex_script dados/fc.txt -map "[v]" -map "[a]" ... assets/video/apresentador.mp4`
   (trechos em `dados/cortes.json`; `dados/mapa.json` = [início no bruto, fim, início no vídeo cortado]).
3. Recortes dos ganchos: `python3 ../../tools/recorte_ganchos.py assets/video/apresentador.mp4 0-2.99 15.58-17.28 24.84-26.17 69.24-72.64 81.21-82.91`.
4. `python3 gerar.py` → `index.html`; `hyperframes render`; −14 LUFS em duas passadas.
Capa: `capa.html` (screenshot 1080×1920).

Ajuste 1 (v2): respiros cortados dentro dos trechos (RMS < −30 dB por ≥ 0,18 s, sobra 0,07 s depois da fala e 0,05 s antes;
27 trechos, 107,4 s). Os tempos de `gerar.py` continuam escritos na linha do tempo da v1 (`dados/mapa-v1.json`) e `M()`
os leva para a nova (`dados/mapa.json`). Fotos/vídeos em tela cheia entram e saem com cortina de cima para baixo e friso
amarelo na borda; CTA com `@canalgoatbr`. Vídeos do X: `x-cr7-sorri.mp4` = post 1847406065006055536 de 20,4 s (6,1 s),
`x-cr7-corre.mp4` = mesmo post de 0 s (3 s), recorte 9:16 e escala para 1080×1920.
