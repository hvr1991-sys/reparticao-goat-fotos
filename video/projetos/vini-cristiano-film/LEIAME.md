# Vini Cristiano (rumo ao milésimo) — edição completa 9:16, sem legenda

1. Bruto (Drive `1inEvR6Pj7zi5oBQbaCY_DcEMHh9c0NCv`, iPhone HLG 40 s) → SDR BT.709 em `assets/bruto-sdr.mp4`.
   Apoio (Drive `1HXk8tE7WEfrRZVAMNH7VlYgkz16nzoCK`, entrevista do CR7 ao GOAT, 720p) → `assets/apoio.mp4`.
2. `python3 montar.py` → `assets/video/base.mp4` (sem pausas, crossfade de áudio 0,24 s; CR7 22,9–31,95 do apoio em cartão 4:5).
3. `python3 ../../tools/recorte_ganchos.py assets/video/base.mp4 0-3.6 16.4-18.3 33.7-35.05`
4. `python3 gerar.py` → `index.html`; `hyperframes render`; −14 LUFS em duas passadas; entrega ≤45 MB. Capa: `capa.html`.

Ajuste 1: fotos novas (Wikimedia, cartões flutuantes nítidos sobre a própria foto desfocada); ganchos sem o degradê
preto — fundo do próprio vídeo desfocado atrás do recorte + palavra com contorno; borda do recorte encolhida e
suavizada (`ffmpeg ... alphaextract,erosion,erosion,gblur=sigma=1.6`); efeitos sonoros novos (`assets/sfx-limpo/`) alternados.
