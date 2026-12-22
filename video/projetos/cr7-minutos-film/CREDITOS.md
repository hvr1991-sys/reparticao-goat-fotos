# Créditos (vão na legenda do post, não no vídeo)

**Música**: "Movement Proposition" — Kevin MacLeod (incompetech.com), CC BY 4.0 — http://creativecommons.org/licenses/by/4.0/ (crédito obrigatório)

**Fotos (Wikimedia Commons, recortadas e tratadas)**
- Portugal x Uruguai, 2022: Hossein Zohrevand / Tasnim News Agency, CC BY 4.0
- Real Madrid, 2018: Антон Зайцев (Anton Zaitsev), CC BY-SA 3.0
- Manchester United: Ray Booysen, CC BY 2.0
- Juventus, 2019: IamAlwaysHere, CC BY-SA 4.0
- Portugal x Croácia, 2026: Bryan Berlin / WikiPortraits, CC BY-SA 4.0
- Portugal na Armênia, 2025: YantsImages / Aram Nersesyan, CC BY-SA 4.0
- Al Nassr: fotos enviadas pelo dono em pedidos anteriores
- Sporting: sem foto de licença livre disponível, a cena é só tipográfica

**Voz**: Edita Aí Vozes (Google Chirp 3 HD, Achird). **Efeitos**: banco do dono, sem crédito.

# Dados (991 gols, conferidos em 22/12/2026)
- Base gol a gol em `dados/base-gols.json`: clubes até 2022 e correções de minuto = Transfermarkt (cópias públicas no Hugging Face);
  Man United 22/23, Al Nassr e Portugal = Wikipédia (súmulas por jogo). Amistosos de clube fora.
- Soma: Sporting 5 + Man United 145 + Real Madrid 450 + Juventus 101 + Al Nassr 144 + Portugal 146 = 991.
- 1º tempo 418 (+13 acréscimos), 2º tempo 515 (+37), prorrogação 8. O total por período está em `resumo.periodos`.
- Quatro minutos de prorrogação vinham com um dígito a menos na cópia (13→103, 14→104, 15→105, 19→109); corrigidos.
- 65' = 19; 76' = 18; 68' = 17 (o briefing dizia 18); do 76' em diante = 231 (o briefing dizia 230).
- welovecr7, theroadto1000goals, Transfermarkt e Sofascore estão bloqueados neste ambiente; não foram abertos diretamente.

# Refazer
`python3 gerar.py [--sem-legenda]` (modelo.tpl → index.html) · `python3 mixar.py` (som) · `node render.js index.html parte.mp4 0 290` (quadros)
