# Comemoração com IA (pedido do painel)

- **Música**: "Five Armies", de Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post.
- **Narração**: voz "Duarte Queiroz" (Magnific, voz 1060, `eleven_v4`, estabilidade 0.35). Marcar o post como conteúdo com voz gerada por IA.
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito.
- **Refazer**: baixar o bruto do pedido (`bruto[0].url`) em `assets/bruto.mp4` e rodar `python3 gerar.py` (master em `saida/`; `--quadros 1,12.5` só tira quadros); `python3 capa.py` faz a capa.
  Projeto em Python + ffmpeg (sem HyperFrames). Texto em `LINHAS`; tempo das letras em `assets/voz.words.json`; enquadramento em `TRECHOS`.
- O som original da comemoração ficou de fora (só trilha e efeitos).
