# Vinheta do troféu (Melhores do Ano GOAT 2026)
- Imagem: troféu enviado pelo dono no pedido (`assets/trofeu.png`).
- Efeitos sonoros: banco do dono (`video/sfx/`), sem crédito obrigatório.
- Ampliação: Real-ESRGAN x4plus (BSD-3). Profundidade: Depth Anything V2 Small (Apache 2.0).

Refazer: `render.py quadros DIR` (240 quadros, 30 fps), `som.py som.wav`, `capa.py`. Cenas, tempos e luz: `CENAS` e `_cam` em `render.py`.
Dependências: numpy, opencv-python-headless, pillow.
