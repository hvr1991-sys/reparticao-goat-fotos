# Créditos — Giro GOAT de Natal (24/12/2026)

**Música (crédito obrigatório no post):** "Christmas Rap" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Fotos:** CBF (taça do Brasileirão, Flamengo, Palmeiras com a taça); Cesar Greco/Palmeiras (goleiro, Gómez); SC Internacional; Vitor Silva/Botafogo; Saudi Pro League (Martinelli); Bayer Leverkusen (Schick); CR7 com a taça: quadros da transmissão enviada pelo dono; Neymar: Drive do canal, autor desconhecido.
Troféu do PSG e presente: desenhos próprios. Efeitos: `video/sfx/`.

## Como refazer

Sem narração (versão entregue): `python3 prepara.py && python3 sem_voz.py && python3 gerar.py` e renderizar.

**Ajuste "colocar a narração":** a gravação do dono chega inteira no anexo do ajuste.
1. Limpar de leve e transcrever; tirar erros repetidos (vale a última tentativa) e cortar em `assets/voz/n0.mp3` … `n8.mp3`, uma por item de `roteiro.json` (n0 = abertura, n1–n7 = notícias, n8 = Feliz Natal), sem silêncio nas pontas.
2. Se ele trocou palavras, acertar o texto em `prepara.py` (as palavras citadas nas batidas precisam existir na fala) e rodar `python3 prepara.py`.
3. `python3 tempos.py && python3 gerar.py` (não rodar `sem_voz.py`: ele apaga a voz). A trilha abaixa sozinha e as telas seguem a voz.
4. `check`, folha de contato, renderizar, −14 LUFS.

A voz é do dono: não vai para o repositório (`assets/voz/` está no `.gitignore`).
