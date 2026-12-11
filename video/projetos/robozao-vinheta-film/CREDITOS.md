# Vinheta Central do Robozão (16:9, 10 s)

- **Arte**: quadros desenhados enviados pelo dono (pasta do Drive do pedido): frame_01 a frame_13 e logo_A_escolhida.
  O frame_12 não veio na pasta; a sequência vai do 11 direto para o 13.
- **Efeitos sonoros**: banco do dono (`video/sfx/`, EditorPro), licença liberada, sem crédito.
- **Música**: nenhuma (só efeitos), nada a creditar.

Gerar: `python3 recortar_logo.py && python3 gerar.py && python3 audio.py` (ver comandos de montagem no fim de `gerar.py`).

## Ajuste 1
- Glitch só no personagem (máscaras em `mascaras.py`), sem mosca, logo por cima do quadro final (referência do dono), Full HD em alta taxa.
Gerar: `python3 mascaras.py && python3 gerar.py && python3 audio.py`.

## Ajuste 2
- Glitch do chute mais rápido (0,85 s) terminando no jogador humano; logo menor no alto, acima da cabeça do jogador, com camera shake sutil contínuo; quadro final com o logo ~3,5 s (vinheta passa a ter 12 s).
