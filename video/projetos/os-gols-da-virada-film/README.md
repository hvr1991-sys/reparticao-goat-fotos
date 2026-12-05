# Os gols da virada (Al Fayha)

Pedido do painel: juntar os 3 vídeos (GOL 1, 2 e 3 do Al Fayha, links Five Box) e pôr a tarja simples
"OS GOLS DA VIRADA" nos primeiros 4 s. Sem trilha, sem legenda, nada além disso.

- Material: masters 1080×1920 30 fps BT.709 (14,1 s + 21,7 s + 18,5 s = 54,4 s), baixados pelo botão
  "Baixar arquivo" da Five Box (a página mostra só a cópia leve "proxy").
- Junção: corte seco, na ordem GOL 1 → 2 → 3 (`concat` do ffmpeg).
- Tarja: `camada.png` (kit `simples.png` + texto Barlow Condensed Bold 82 branco), aplicada com
  `video/tools/rapido.py --cfg tarja.json --camada camada.png --sem-legenda` (seca no 0 s, sai com whoosh aos 4 s).
- Mosca: o pedido marcava "amarelo", mas os vídeos já trazem o logo GOAT branco gravado no canto superior
  direito; a mosca amarela ficava duplicada logo acima, então não foi aplicada (`fixo.png` guardado caso o dono peça).
- Áudio original normalizado em −14 LUFS. Entrega 45 MB.
