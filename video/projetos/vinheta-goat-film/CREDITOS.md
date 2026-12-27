# Vinheta GOAT v8 (9:16, 6 s)
Feita sobre a vinheta de referência do pedido (motion de Ary Aragão, Pinterest). Ajuste 1 do dono: mais dinâmica e impactante, movimentos de câmera,
"Canal GOAT" nunca em texto nem partido em linhas: só o logo oficial.
- Imagem: escudo e logo do canal (`kit/artes-goat/img/`), vetorizados por `prepara.py` e transformados em peças 3D (three.js) em `cena.js`.
- Ajuste 2 do dono: trilha de batidas sincronizada com os movimentos.
- Ajuste 3 do dono: última tela só com o logo (o escudo é arremessado para fora antes de ele cravar, e os estilhaços ali não têm forma de escudo); trilha mais melódica mantendo as batidas.
- Ajuste 4 do dono: música em estilo trap (só o som mudou; a imagem é a da v4, copiada sem recomprimir).
- Trap: compasso arrastado (caixa em 28, 84, 140 e 196), 808 distorcido que escorrega entre notas, rolos de chimbal, sino escuro (FM).
- Ajuste 5 do dono ("muito violino, quero trap epic"): saíram a voz sustentada e o coro de ondas serra, que soavam como cordas. Entraram trompas e trombones graves em toques curtos, coro masculino em golpes, tambores de guerra; o sino só pontua, uma oitava abaixo. 808, caixa e chimbais ficaram. Imagem igual à v4 e à v5.
- Ajuste 6 do dono: mais dinâmica, 6 s cravados e trilha mais épica. 150 BPM, `braam()` (metais de trailer), tambores em conjunto, coro maior, vazio curto antes das quedas;
  na imagem, lente que abre na pancada (`SOCO`), ondas de choque e o fundo do logo final trocando na batida (amarelo, branco, preto).
- Ajuste 7 do dono ("ficou tudo rápido demais, talvez diminuir a quantidade de cenas"): continuam os 6 s, mas com 3 planos contínuos em vez de umas 14 tomadas: bode no amarelo (0-48),
  escudo no branco (48-96), logo no preto (96-180). Saíram as rajadas de cortes e a troca de fundo no logo final; a câmera (`cv`) virou uma curva única por plano, sem parar nas chaves.
- Harmonia: Am F G | F Dm | E | Am. `--mede` compara melodia e batidas, `--so-trilha` tira os efeitos.
- Som: trilha própria sintetizada em `som.py` (150 BPM, 1 batida = 12 quadros, tema em colcheias = 6) + efeitos do banco `video/sfx/`. Nenhuma música de terceiros, sem crédito no post.
- Sincronia: três quedas, nos quadros 0, 48 (escudo crava) e 120 (logo crava); em 96 a câmera sai do preto do escudo para as letras; em 144 o brilho passa no logo.
- Refazer: `node render.js quadros/` → `python3 som.py som.wav` (numpy) → `bash monta.sh quadros som.wav vinheta-goat-v8.mp4`; para trocar só o som, passe o MP4 pronto no lugar de `quadros`.
- Conferir rápido: `node render.js teste/ 0,30,48,82,120 .25` (quadros escolhidos, em escala reduzida).
- Câmera: em `cena.js`, chaves `[quadro, [x, y, z, distância, guina, elevação, tombo]]`; tremores em `TR` (quadros do vídeo).
