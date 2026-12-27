# Créditos: Gol 993 (v2, fiel à referência)

- **Música**: "Take the Lead", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post.
- **Foto**: Cristiano Ronaldo com a camisa do Al Nassr, a mesma do vídeo `cr7-988-film` (enviada para aquele vídeo).
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito. **Fontes**: Saira e Oxanium (OFL).
- **Texturas** (papel, tecido, trave, grama, zebrado, estêncil): geradas em `dados/texturas.py`.
- **Referência** ("Gol atleta", animação do Endrick no Pinterest): estilo, composição e tempos; nenhum material dela foi usado.

Refazer: `python3 dados/texturas.py` → `hyperframes render --output bruto.mp4 --quality high --fps 30` → `python3 post.py bruto.mp4 gol-993-v2.mp4`.
Para o próximo gol: trocar "993" em `index.html` (`#g2`, `#n2`, `.cb` e `frase`).
