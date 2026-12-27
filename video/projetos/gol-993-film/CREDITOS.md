# Créditos: Gol 993 (v3: 993 GOLS + FALTAM 7 PARA O MILÉSIMO)

- **Música**: "Take the Lead", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post.
- **Fotos**: Cristiano Ronaldo com a camisa do Al Nassr, dos projetos `cr7-988-film` e `giro-2212-film` (`dados/fotos_v3.py`).
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito. **Fontes**: Saira e Oxanium (OFL).
- **Texturas** (papel, tecido, trave, grama, zebrado, estêncil): geradas em `dados/texturas.py`.
- **Referência** ("Gol atleta", animação do Endrick no Pinterest): estilo, composição e tempos; nenhum material dela foi usado.

Refazer: `python3 dados/texturas.py` → `hyperframes render --output bruto.mp4 --quality high --fps 30` → `python3 post.py bruto.mp4 gol-993-v3.mp4`.
Para o próximo gol: trocar "993" e "GOLS", a contagem (`Q`), o "7" e as caixinhas (`.cx`) em `index.html`.
