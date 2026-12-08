# Montando o narrador perfeito com Thauê Neves (HyperFrames 9:16)

Refazer do zero (o MP4 do apresentador não vai para o git):
1. Baixar o bruto: `python3 ../../tools/baixar.py "<link do Drive do pedido>" bruto.mp4`
2. HDR → SDR: `ffmpeg -i bruto.mp4 -map 0:v:0 -map 0:a:0 -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 -r 30 -c:a aac -b:a 256k -ar 48000 sdr.mp4`
3. Cortes das pausas (crossfade de 0,2 s no áudio, 1,3 s de quadro parado no fim): `python3 cortar.py sdr.mp4 fala.words.json` (segmentos em `SEG`, tempos do bruto; o `fala.words.json` de entrada é a transcrição do bruto, só para o mapa de tempos)
4. Legendas: `python3 ../../tools/transcrever.py assets/presenter.mp4 fala.srt --modelo medium` e `python3 ../../tools/legendas.py fala.words.json compositions/legendas.html "Tauê=Thauê" "Lagem.=Lage."` (depois trocar `bottom: 540px` por `bottom: 760px`)
5. Recorte do gancho: `python3 ../../tools/recorte_ganchos.py assets/presenter.mp4 0-3.47`
6. `python3 gerar.py` (perguntas, bolinhas e efeitos ficam nas listas do topo; foto em `assets/img/<id>.jpg`, 600×600) → `hyperframes render`
7. Capa: `python3 capa.py quadro.png thaue-narrador-perfeito-capa.jpg`
