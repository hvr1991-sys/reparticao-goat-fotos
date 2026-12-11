# CR7 x Al-Shabab (Henrique Veiga) — edição completa 9:16, sem legenda

Refazer do zero:
1. Bruto: Drive `1fBFSngM6rtY7B_KpMvUJhm8uKqtM5vMc` (4K em pé, 124 s) → `ffmpeg -i bruto.mp4 -vf scale=1080:1920,fps=30 base1080.mp4`.
2. Corte das pausas: `ffmpeg -i base1080.mp4 -filter_complex_script dados/fc.txt -map "[v]" -map "[a]" ... assets/video/apresentador.mp4`
   (trechos em `dados/cortes.json`; `dados/mapa.json` = [início no bruto, fim, início no vídeo cortado]).
3. Recortes dos ganchos: `python3 ../../tools/recorte_ganchos.py assets/video/apresentador.mp4 0-3.4 16.9-19.0 26.7-28.7 75.2-78.6 88.0-89.7`.
4. `python3 gerar.py` → `index.html`; `hyperframes render`; −14 LUFS em duas passadas.
Capa: `capa.html` (screenshot 1080×1920).
