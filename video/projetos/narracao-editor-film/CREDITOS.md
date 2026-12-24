# Apresentação do Editor GOAT com narração (dez/2026)

- **Imagem**: idêntica ao filme entregue (`projetos/editor-goat-film/`), copiada sem recodificar. Nada mudou além do som.
- **Narração**: Vinícius Cordeiro (Magnific, voz 1281, `eleven_v4`, estabilidade 0.35), em `voz.mp3`. Marcar o post como conteúdo com voz gerada por IA.
- **Música**: "Inspired", Kevin MacLeod (incompetech.com), CC BY 4.0. Crédito obrigatório na descrição do post.
- **Efeitos**: banco do dono.

Refazer, numa pasta com `voz.mp3` e o vídeo original como `bruto.mp4`: `preparar.py` (separa trilha e efeitos a partir do projeto do filme),
depois `fechar.sh` (chama `mixar.py`, −14 LUFS). Em `mixar.py`, a lista `B` tem cada frase: início e fim em `voz.mp3` e o segundo em que entra no vídeo.
