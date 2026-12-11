# Mari grupos — sorteio da Copa do Mundo Feminina 2027 (edição completa 9:16, sem legenda)

Refazer do zero:
1. Bruto: Drive `1W6kX3sJRzUayvC-XcAm0GuRvP58_kCK5` (iPhone HLG, 139,5 s) → SDR BT.709 (zscale + tonemap hable) = `sdr.mp4`.
2. Pausas: `ffmpeg -i sdr.mp4 -af "highpass=f=80,silencedetect=n=-34dB:d=0.18"` → `dados/sil.txt`; `python3 dados/cortar.py`;
   `ffmpeg -i sdr.mp4 -filter_complex_script dados/fc.txt -map "[v]" -map "[a]" assets/video/apresentador.mp4`.
3. Recortes: `python3 ../../tools/recorte_ganchos.py assets/video/apresentador.mp4 0-8.3 24.6-30.9 84.3-86.5 125.5-127.9`
   e depois máscara tirando as prateleiras/troféu (alpha zerado em y<540, x>900&y<1150, x>780&y<800).
4. `python3 gerar.py` → `index.html`; `hyperframes render`; −14 LUFS em duas passadas; entrega ≤45 MB.
Capa: `capa.html` (screenshot 1080×1920).
