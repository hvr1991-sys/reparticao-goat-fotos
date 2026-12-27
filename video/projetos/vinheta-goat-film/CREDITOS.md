# Vinheta GOAT v6 (9:16, 8,4 s)
Feita sobre a vinheta de referência do pedido (motion de Ary Aragão, Pinterest). Ajuste 1 do dono: mais dinâmica e impactante, movimentos de câmera,
"Canal GOAT" nunca em texto nem partido em linhas: só o logo oficial.
- Imagem: escudo e logo do canal (`kit/artes-goat/img/`), vetorizados por `prepara.py` e transformados em peças 3D (three.js) em `cena.js`.
- Ajuste 2 do dono: trilha de batidas sincronizada com os movimentos.
- Ajuste 3 do dono: última tela só com o logo (o escudo é arremessado para fora antes de ele cravar, e os estilhaços ali não têm forma de escudo); trilha mais melódica mantendo as batidas.
- Ajuste 4 do dono: música em estilo trap (só o som mudou; a imagem é a da v4, copiada sem recomprimir).
- Trap: compasso arrastado (caixa em 28, 84, 140 e 196), 808 distorcido que escorrega entre notas, rolos de chimbal, sino escuro (FM).
- Ajuste 5 do dono ("muito violino, quero trap epic"): saíram a voz sustentada e o coro de ondas serra, que soavam como cordas. Entraram trompas e trombones graves em toques curtos, coro masculino em golpes, tambores de guerra; o sino só pontua, uma oitava abaixo. 808, caixa e chimbais ficaram. Imagem igual à v4 e à v5.
  Harmonia: Am | F G | Dm E | Am | F E | Am F | Am; respiro de 2 quadros antes das grandes quedas. `--mede` compara melodia e batidas, `--so-trilha` tira os efeitos.
- Som: trilha própria sintetizada em `som.py` (128,6 BPM, 1 batida = 14 quadros, 1 semicolcheia = 3,5) + efeitos do banco `video/sfx/`. Nenhuma música de terceiros, sem crédito no post.
- Sincronia: pancadas nos quadros 0, 14, 28, 42, 56, 70, 84, 98, 112, 126, 140, 154, 168 (logo final), 182, 196 e 210; rajadas de cortes em semicolcheias (28 e 112). `tempo()` em `cena.js` estica 147–161 para o logo cair no 168.
- Refazer: `node render.js quadros/` → `python3 som.py som.wav` (numpy) → `bash monta.sh quadros som.wav vinheta-goat-v6.mp4`; para trocar só o som, passe o MP4 pronto no lugar de `quadros`.
- Conferir rápido: `node render.js teste/ 0,30,42,84 .25` (quadros escolhidos, em escala reduzida).
- Câmera: em `cena.js`, chaves `[quadro, [x, y, z, distância, guina, elevação, tombo], curva]`; tremores em `TR`.
