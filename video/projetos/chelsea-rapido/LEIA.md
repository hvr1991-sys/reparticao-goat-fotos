# chelsea (edição rápida, ajuste 2)

O original já tem legenda em inglês queimada (x 121–598, y 925–1008 no 720×1280). A legenda em português usa
uma caixa preta fixa (x 90–990, y 1368–1532 em 1080×1920) mostrada sempre que a legenda em inglês aparece.

- `det.py` → `det.json`: detecta, a 10 fps, onde há legenda branca com contorno no original.
- `fala.words.json`/`fala.info.json`/`traducao.json`: as frases da legenda em inglês (com os tempos dela) e a tradução.
- `cobrir.py`: roda o `video/tools/rapido.py` trocando a caixa por grupo pela caixa fixa.

Refazer: copiar `fala.*.json` para `<saida>/.chelsea-tmp/` (com `fonte` apontando para o bruto) e rodar
`SEGS=segs.json DET=det.json python3 cobrir.py bruto.mp4 --slug chelsea --cfg tarja.json --camada camada.png --fixo fixo.png --saida out --nome chelsea-com-legenda-v4.mp4 --traducao traducao.json`.
