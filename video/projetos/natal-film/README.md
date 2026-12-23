# NATAL (campanha Natal e Ano Novo, 16:9, 29,97 fps)
Pedido 67226e75-1997-4fd2-b130-2423ab6e5dae. Bruto: `NATAL E ANO NOVO_thaue.mp4` (no pedido do painel).

Composto quadro a quadro em Python (não é HyperFrames): letra cheia no fundo > apresentador recortado > contorno da mesma letra.
1. `pip install onnxruntime opencv-python-headless pillow`; baixar `rvm_resnet50_fp32.onnx` (link em `matte.py`)
2. `python3 matte.py bruto.mp4 rvm_resnet50_fp32.onnx matte.npy`
3. `python3 compor.py bruto.mp4 matte.npy natal.mp4` (ou `--quadros 4.3,6.5 pasta` para conferir)
4. `python3 capa.py bruto.mp4 matte.npy natal-capa.jpg`

Palavras, posições e tempos: lista `p(...)` em `compor.py`. Áudio copiado do original, sem trilha nem efeitos (pedido do briefing).
Fonte: Anton (SIL OFL, `assets/OFL-Anton.txt`), inclinada no código.
