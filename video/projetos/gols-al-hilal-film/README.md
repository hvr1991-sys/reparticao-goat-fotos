# Gols Al Hilal (pedido 9e9dc313)

Edição de corte simples, 9:16, sem legenda, mosca GOAT.

- `monta.py <scratchpad>`: junta gol 1, 2 e 3 (cada um de 10 s a 25 s do original, 15 s cada, 45 s no total),
  com corte seco e fade de 80 ms no áudio de cada emenda. Gols 1 e 2 já vinham em pé com a mosca GOAT gravada;
  o gol 3 (16:9) é recortado na vertical seguindo a bola (pontos `kf` marcados à mão quadro a quadro, tempos do
  original; cortes de cena em 14,733 s e 16,083 s) e ganha a mosca `kit/artes-goat/img/mosca-goat.png` na mesma
  posição da gravada (874, 150, 150 px).
- `camada.png`: tarja simples do kit com "PRIMEIRO TEMPO / AVASSALADOR DO AL HILAL" em branco (Barlow Condensed
  Bold 68), centralizado na caixa escura.
- Final: `python3 video/tools/rapido.py montado.mkv --slug gols-al-hilal --cfg tarja.json --camada camada.png
  --sem-legenda --nome gols-al-hilal.mp4` (tarja seca de 0 a 3 s, sai deslizando com whoosh; −14 LUFS; ≤45 MB).
- v2 (ajuste 1): no fim do gol 3 (42,8 s do entregue) o recorte vai mais para a direita (centro .30 → .43 entre 22,5 s e 23,5 s do original) para mostrar a finalização no gol; entregue como `gols-al-hilal-v2.mp4`.
- Brutos: `uploads/.../gol_1.mp4`, `gol_2.mp4`, `gol_3.mp4` no bucket `goat-video`.
