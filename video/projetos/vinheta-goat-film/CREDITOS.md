# Vinheta GOAT v4 (9:16, 8,4 s)
Feita sobre a vinheta de referência do pedido (motion de Ary Aragão, Pinterest). Ajuste 1 do dono: mais dinâmica e impactante, movimentos de câmera,
"Canal GOAT" nunca em texto nem partido em linhas: só o logo oficial.
- Imagem: escudo e logo do canal (`kit/artes-goat/img/`), vetorizados por `prepara.py` e transformados em peças 3D (three.js) em `cena.js`.
- Ajuste 2 do dono: trilha de batidas sincronizada com os movimentos.
- Ajuste 3 do dono: última tela só com o logo (o escudo é arremessado para fora antes de ele cravar, e os estilhaços ali não têm forma de escudo); trilha mais melódica mantendo as batidas.
- Harmonia: Am G | C G Am | F G Am | Em F G | Am F G | C; melodia em `frase()`/`canta()` no `som.py` (`--mede` compara melodia e batidas, `--so-trilha` tira os efeitos).
- Som: trilha própria sintetizada em `som.py` (128,6 BPM, 1 batida = 14 quadros, 1 semicolcheia = 3,5) + efeitos do banco `video/sfx/`. Nenhuma música de terceiros, sem crédito no post.
- Sincronia: pancadas nos quadros 0, 14, 28, 42, 56, 70, 84, 98, 112, 126, 140, 154, 168 (logo final), 182, 196 e 210; rajadas de cortes em semicolcheias (28 e 112). `tempo()` em `cena.js` estica 147–161 para o logo cair no 168.
- Refazer: `node render.js quadros/` → `python3 som.py som.wav` (numpy) → `bash monta.sh quadros som.wav vinheta-goat-v4.mp4`.
- Conferir rápido: `node render.js teste/ 0,30,42,84 .25` (quadros escolhidos, em escala reduzida).
- Câmera: em `cena.js`, chaves `[quadro, [x, y, z, distância, guina, elevação, tombo], curva]`; tremores em `TR`.
