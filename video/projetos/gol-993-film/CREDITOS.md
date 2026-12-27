# Créditos: Gol 993

- **Música**: "Take the Lead", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post.
- **Fotos** (oficiais, do banco `fotos/`): Saudi Pro League (spl.com.sa). Crédito na legenda do post.
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito. **Fonte**: Archivo (OFL).
- **Texturas** (papel, grama, trave, listras, estêncil): geradas em `dados/texturas.py`.
- **Referência** ("Gol atleta", animação do Endrick no Pinterest): só o estilo; nenhum material dela foi usado.

Refazer: `bash dados/sons.sh` → `python3 dados/texturas.py <pasta dos recortes> <foto>` (só para mudar texturas) →
`hyperframes render --output bruto-render.mp4 --quality high --fps 30` → `python3 post.py bruto-render.mp4 gol-993.mp4`.
Para o próximo gol: trocar os dígitos `#d1`, `#d2`, `#d3` e o texto do selo em `index.html`. Conferir quadros: `./snap.sh folha.jpg 0.6 3.2 5.2 10`.
