# Montando o narrador perfeito com Gui Lage (HyperFrames 9:16)

Modelo: `thaue-narrador-film/` (mesmo formato). Refazer do zero (o MP4 do apresentador não vai para o git):
1. Bruto: `python3 ../../tools/baixar.py "<link do Drive do pedido>" bruto.mp4` (vídeo de iPhone, HLG, em pé)
2. HDR → SDR: `ffmpeg -i bruto.mp4 -map 0:v:0 -map 0:a:0 -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 -r 30 -c:a aac -b:a 256k -ar 48000 sdr.mp4`
3. Transcrição do bruto: `python3 ../../tools/transcrever.py sdr.mp4 bruto.srt --modelo medium`
4. Cortes das pausas: `python3 cortar.py sdr.mp4 bruto.words.json` (segmentos em `SEG`; crossfade 0,2 s; 1,6 s de quadro parado no fim para o resumo)
5. Legendas: `python3 ../../tools/transcrever.py assets/presenter.mp4 fala.srt --modelo medium` e
   `python3 ../../tools/legendas.py fala.words.json compositions/legendas.html "Laj.=Lage." "tal Enévez,=Thauê Neves," "Vale.=Valle." "Vale,=Valle," "Vogan=Vaughan" "Éder=Eder"` (depois `bottom: 540px` → `bottom: 760px`)
6. Recorte do gancho: `python3 ../../tools/recorte_ganchos.py assets/presenter.mp4 0-3.9`
7. `python3 gerar.py` (perguntas, bolinhas, inversão final e efeitos nas listas do topo; fotos 600×600 em `assets/img/`) → `hyperframes render`
8. Capa: `python3 capa.py quadro.png guilage-narrador-perfeito-capa.jpg` (quadro de `assets/presenter.mp4` em 2,6 s)

Inversão do fim: Luciano do Valle entra no timbre (30,4 s); no "vou inverter" (34,6 s) aparecem as vagas TIMBRE DE VOZ e GRITO DE GOL,
o Luciano pula para o grito e o Rogério Vaughan entra no timbre (36,0 s). O resumo final já mostra a ordem invertida.
