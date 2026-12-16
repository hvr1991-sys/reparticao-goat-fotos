# Edit entrevista Vini — Mohamed Simakan (Al-Nassr)

Edição rápida em tela dividida 9:16 feita com `video/tools/rapido.py` (sem HyperFrames):
vídeo em cima (1080×960, enquadramento seguindo quem fala), foto do apoio embaixo, faixa amarela fina na emenda,
legenda em português logo acima da faixa, mosca GOAT. Nenhum trecho cortado.

- `trechos.json`: legenda (entrevista em inglês traduzida; fechamento do Vini em português), tempos do bruto.
- `quadro.json`: enquadramento (centro 0–1 da largura) — rostos detectados com MediaPipe (`faces.py`).
- `tarja.json`: config do `rapido.py`. `camada.png` (faixa amarela), `fixo.png` (mosca).
- Foto: apoio do pedido recortada em `(950,0,4550,3200)` e reduzida para 1080×960.

Refazer: gerar `.vini-simakan-tmp/fala.words.json`/`fala.info.json` a partir de `trechos.json` (palavras com tempo
proporcional dentro de cada trecho, `idioma: pt`) e rodar
`python3 video/tools/rapido.py bruto.mp4 --slug vini-simakan --cfg tarja.json --camada camada.png --fixo fixo.png --foto foto.jpg`.
