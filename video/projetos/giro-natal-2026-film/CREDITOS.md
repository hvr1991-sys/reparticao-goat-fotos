# Créditos — Giro GOAT de Natal (24/12/2026)

**Música (crédito obrigatório no post):** "Christmas Rap" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Fotos:** CBF (taça do Brasileirão, Flamengo, Palmeiras com a taça); Cesar Greco/Palmeiras (goleiro, Gómez); SC Internacional; Vitor Silva/Botafogo; Saudi Pro League (Martinelli); Bayer Leverkusen (Schick); CR7 com a taça: quadros da transmissão enviada pelo dono; Neymar: Drive do canal, autor desconhecido.
Troféu do PSG e presente: desenhos próprios. Efeitos: `video/sfx/`.

## Como refazer

Versão v2, com a narração do dono (gravação anexada no ajuste 2, link no pedido do painel):
`python3 prepara.py && python3 cortar_voz.py gravacao.m4a && python3 tempos.py && python3 gerar.py`, renderizar e normalizar em −14 LUFS.
Os trechos usados de cada fala estão em `cortar_voz.py` (n0–n1 = abertura, n2–n8 = notícias, n9 = despedida). O dono falou "4 a 1" no Al Hilal;
o placar certo é 4 a 0 (Al Riyadh, 21/12), então "por quatro a um" saiu da fala e a tela mostra 4×0. Se ele regravar, trocar o trecho n6.

A versão sem narração já entregue é a do commit `9d9396c`; não rodar `sem_voz.py` aqui, ele apaga a voz.
A voz é do dono: não vai para o repositório (`assets/voz/` está no `.gitignore`).
