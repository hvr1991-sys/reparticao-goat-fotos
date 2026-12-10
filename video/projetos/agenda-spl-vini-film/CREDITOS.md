# Agenda SPL – Vini Pereira (pedido do painel a4995642)

- **Música**: "Wallpaper" — Kevin MacLeod (incompetech.com), licença Creative Commons BY 4.0
  (http://creativecommons.org/licenses/by/4.0/). Crédito obrigatório na descrição do post.
- **Efeitos sonoros**: banco do dono (`video/sfx/`, EditorPro), licença liberada, sem crédito.
- **Imagens de apoio**: enviadas pelo dono no pedido (pasta "MATERIAIS DE APOIO VINI PEREIRA" no Drive):
  Aramco Stadium (2 vídeos; a marca d'água de baixo do vídeo vertical ficou fora do recorte), Dérbi do Mar (foto e torcida),
  Bruno Lage, time do Neom.

## Como refazer (os MP4/WEBM não vão para o git)
1. Bruto: `https://drive.google.com/file/d/1Kdq09uyHtctTgr7ZjTjR6ljOmyTqLmp8` (iPhone HLG). Neste ambiente o
   `gdown` cai em `*.googleusercontent.com` (bloqueado); baixar por
   `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
2. HDR → SDR: `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`.
3. `assets/presenter.mp4`: `ffmpeg -i sdr.mp4 -filter_complex_script cortes-filtro.txt -map "[vo]" -map "[ao]" ...`
   (33 trechos sem as pausas, fade de 30 ms em cada emenda, cor e luz leves; trechos em `cortes.json`).
4. Recorte dos ganchos: `python3 ../../tools/recorte_ganchos.py assets/presenter.mp4 7.8-10.4 23.95-26.6 57.2-59.7 91.45-94.0 110.85-113.1`.
5. B-roll em `assets/broll/` (IDs no Drive: Aramco vertical `1Tfd9sJr4Vj-knG2_UrKuxXQVRy_XyP8u`, horizontal
   `1aIw1O8Bmhzmv_bHclxH6_9y8HQluPCDd`, torcida `1WglSHGRtf71cPmAAQb2hueT_jElbfyE1`):
   `aramco-a` = vertical 0–4,4 s `crop=720:900:0:40,scale=864:1080`; `aramco-c` = horizontal 6–9,8 s `crop=460:576:300:0`;
   `qadsiah` = horizontal 31,6–33,8 s `crop=460:576:282:0` (escudo); `tifo` = torcida inteira em 1080x1920.
   Recorte: se o plugin HyperFrames não estiver em `~/.claude/plugins`, trocar `HF` em `recorte_ganchos.py` por `video/node_modules/.bin/hyperframes`.
6. Ajuste 1 (v2): o resumo final traz também os jogos do sábado 12/12 (Neom x Al Taawoun, Al Nassr x Al Shabab).
7. `python3 gerar.py`, render, loudnorm −14 LUFS.
