# Créditos: Bundesliga 26/27 rodada a rodada (até a pausa de inverno)

- **Música (crédito obrigatório no post)**: "Werq", de Kevin MacLeod (incompetech.com), CC BY 4.0.
- **Efeitos sonoros**: banco do dono (`video/sfx/`), sem crédito.
- **Fotos (Wikimedia Commons, alteradas: recorte e cor)**: Portão de Brandemburgo, Thomas Wolf, www.foto-tw.de (CC BY-SA 3.0); bodinho, "Baby goat", de Berit Watkin (flickr.com/photos/ben124/7563670446, CC BY 2.0);
  torcida, Michael Pearson (CC BY 2.0); céu, Michael Jastremski (CC BY-SA 2.0); Kombi, sv1ambo (CC BY 2.0); avião, Arpingstone (domínio público).
- **Escudos**: marcas dos clubes, uso editorial (arquivos da Wikipédia).
- **Dados**: 126 resultados da Wikipédia (en, "2026–27 Bundesliga", lida em 27/12/2026) na ordem das rodadas do openfootball; `dados.py` recalcula a tabela de cada rodada.
  A 14ª bate com a tabela da Wikipédia nos 18 clubes. Na 1ª rodada (e entre Hoffenheim e Bremen na 14ª) há empate total: ordem alfabética.
- **Referência**: animação de colagem enviada no pedido (pin.it/7CtKzpq8S).

## Versão 2 (ajuste 1)
Bodinho no lugar da águia (`prepara_bode.py`) e câmera na tabela: `cam()` em `anima.js` põe um ponto do cartaz no centro da tela (zoom, inclinação 3D, chicote);
`SEGUE` diz o clube perseguido em cada rodada. A faixa preta do topo segura rodada e mosca enquanto o cartaz passa por trás.

## Como refazer
`python3 gerar.py` (textos e tempos em batidas, 125 BPM), `anima.js` (movimento), `estilo.css` (aparência). `prepara.py` refaz os recortes a partir das fotos.
Render: `../../node_modules/.bin/hyperframes render --workers 4` como tarefa em segundo plano; depois −14 LUFS e duas passadas.
Capa: `capa.html` fotografada em 1080×1920.
