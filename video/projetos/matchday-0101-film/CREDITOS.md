# Match day 01/01: Al Nassr x Al Hilal

**Música (crédito obrigatório no post):** "Strength of the Titans" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Fotos:** Saudi Pro League e AFC (banco `fotos/`) e recortes já usados no canal. **Voz:** Vinícius Cordeiro (Magnific, voz 1281, IA). **Efeitos:** `video/sfx/`.
**Dados conferidos em 26 e 27/12/2026:** 17ª rodada, 01/01/2027, 13h30 de Brasília, Al-Awwal Park; Al Hilal 43 pontos, Al Nassr 40.

## Assinatura da referência (pin "Match day", 22 s, plano médio 0,37 s)
1. Um cartaz só, em papel creme, com a câmera viajando, girando e mergulhando nele.
2. Mapa em retícula, letra serifada itálica pixelada amarela, contorno preto fino, e atleta recortado na frente.
3. Campo em traço que gira e vira o VS com os símbolos em linha.
4. Página de jornal: réguas, serifa itálica pequena + letra larga preta, ovais, rabiscos e círculo de marca-texto.
5. Fotos que trocam sozinhas ao redor do atleta central.
6. Transições: clarão branco, negativo, silhueta pêssego e blocos pixelados com retícula.

## Como refazer
`python elementos.py` (precisa das fontes Newsreader itálicas em /tmp/w/nr400.ttf e nr600.ttf, convertidas de `assets/fonts/`), `node ver.cjs folha.jpg 1.2,3.4` para conferir,
`hyperframes render --output mudo.mp4`, `python som.py` (com e sem voz) e juntar com ffmpeg. Capa: `node capa.cjs`.
Tempos em `anima.js`: batida = 0,19 + 0,466·k; golpe final da trilha em 30,65 s, na palavra GOAT (`OFF` desloca cada cena da v1).

## v2 (ajuste 1, 27/12/2026)
Escudos e textos sempre preenchidos (nada só em contorno); narração nova (`assets/voz/narracao-v2.mp3`, mesma voz, tom de trailer e gíria leve);
cena "na tela do Canal GOAT: o ano começa com clássico", bloco "2027 começa com clássico… e começa AQUI" e cartela final com CLÁSSICO em destaque. 34,5 s.
