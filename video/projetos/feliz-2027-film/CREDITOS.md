# Créditos: Feliz 2027

**Música (crédito obrigatório no post):** "EDM Detection Mode" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. http://creativecommons.org/licenses/by/4.0/

**Fotos:** publicadas nos perfis oficiais no X (@Cristiano, @AlNassrFC, @AlNassrFC_EN, @SPL_EN, @FCBayern, @BlackYellow, @BrasileiraoB, @ECJuventude, @NWSL, @Concacaf, @GoldCup). Link de cada post e da original em `fotos.json`. Não são de banco livre: o uso depende do canal.
**Efeitos:** `video/sfx/`. **Fontes:** Archivo, League Gothic e JetBrains Mono (OFL).

## Como refazer
1. Baixar as originais de `fotos.json` como `<nome>.jpg` numa pasta e rodar `python3 prepara.py <pasta>`. `sete.json` = caixa do 7 em cada camisa (pixels da original).
2. `python3 gerar.py` (precisa de fonttools e brotli) → `index.html`; animação em `anima.js`, tempos em batidas de 128 BPM.
3. `python3 som.py`, `node render.js bruto.mp4`, `bash entrega.sh bruto.mp4 final.mp4`, `node capa.js capa.jpg`. Conferir por batida: `node render.js folha.jpg 3 22.6 28.5`.
`recortar.py` = recorte BiRefNet (modelo onnx baixado à parte).
