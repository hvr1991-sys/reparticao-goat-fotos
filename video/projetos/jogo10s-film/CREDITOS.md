# Jogo dos 10 segundos — créditos

- **Música**: "Funk Game Loop", de Kevin MacLeod (incompetech.com), licença CC BY 4.0. Crédito obrigatório na descrição do post:
  > Música: "Funk Game Loop" — Kevin MacLeod (incompetech.com), licença CC BY 4.0.
- **Efeitos sonoros**: banco do dono (EditorPro, `video/sfx/`), sem crédito.
- **Vídeo**: gravação do Canal GOAT (Gui Lage, Thauê Neves e Matheus Vieira).

Montagem: `cortes.json` (trechos do bruto que ficam) → `assets/video.mp4`; `python3 gerar.py` → `index.html`.
Ajuste 2 (v3): `bash gancho-final.sh` põe os últimos ~4 s (55,97 s → fim) também no começo, como gancho.
Ajuste 3 (v4): o gancho termina logo depois do "ELIMINADO TAMBÉM" (58,8 s, sem o quadro congelado) e o começo real entra em 0,15 s, sem pausa entre os dois.
Ajuste 4 (v5): gancho sem tarjas nem som de erro (não revela o perdedor); sai direto de `assets/video.mp4` em P&B com mosca. `assets/video.mp4` = trechos de `cortes.json` do bruto (HLG→SDR), último trecho com 1,4 s de quadro parado.
