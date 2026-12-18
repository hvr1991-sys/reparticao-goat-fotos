# O Segredo do Milésimo — Ep. 02 (O Campo Esquecido)

Montagem: `python3 build.py <pasta_dos_takes> master.mkv` (takes do pedido do painel 16dd1f20, nomes em build.py),
depois loudnorm em duas passadas (−14 LUFS) e H.264 duas passadas (≤45 MB).

- Músicas: "Deliberate Thought" e "Heartbreaking" — Kevin MacLeod (incompetech.com),
  Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/
  (crédito obrigatório na descrição do post).
- Efeitos sonoros: banco do dono (`video/sfx/`, EditorPro), sem crédito.
- Sem textos/legendas no vídeo (briefing); mosca GOAT no canto superior direito, passa para o esquerdo
  (mesma altura e tamanho) só no take 6, onde a cabeça de Cristiano ocupa o canto direito.

Ajuste 1 (legenda PT-BR + emenda 5→6): `python3 legenda.py fala.ass` (fala em português de Portugal adaptada para o
Brasil; tempos em `fala-palavras.json`) e `python3 build.py <takes> master.mkv --ass fala.ass`. Emendas de áudio em
`EMENDA` no build.py (take 5 sai em 1,85 s, ambiente do take 6 entra 1,2 s antes do corte).
