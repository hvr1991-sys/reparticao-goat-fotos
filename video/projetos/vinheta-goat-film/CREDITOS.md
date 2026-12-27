# Vinheta GOAT v2 (9:16, 8 s)
Feita sobre a vinheta de referência do pedido (motion de Ary Aragão, Pinterest). Ajuste 1 do dono: mais dinâmica e impactante, movimentos de câmera,
"Canal GOAT" nunca em texto nem partido em linhas: só o logo oficial.
- Imagem: escudo e logo do canal (`kit/artes-goat/img/`), vetorizados por `prepara.py` e transformados em peças 3D (three.js) em `cena.js`.
- Som: batida própria sintetizada em `som.py` + efeitos do banco `video/sfx/`. Nenhuma música de terceiros, sem crédito no post.
- Refazer: `node render.js quadros/` → `python3 som.py som.wav` (numpy) → `bash monta.sh quadros som.wav vinheta-goat-v2.mp4`.
- Conferir rápido: `node render.js teste/ 0,30,42,84 .25` (quadros escolhidos, em escala reduzida).
- Câmera: em `cena.js`, chaves `[quadro, [x, y, z, distância, guina, elevação, tombo], curva]`; tremores em `TR`.
