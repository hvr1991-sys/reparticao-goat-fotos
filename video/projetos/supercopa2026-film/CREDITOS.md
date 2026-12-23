# Créditos — Chamada Supercopa Saudita (23/12/2026)

**Música (obrigatório na descrição do post):**
"Five Armies" Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0
http://creativecommons.org/licenses/by/4.0/

- **Efeitos**: banco do dono (`video/sfx/`), sem crédito.
- **Fotos** (banco `fotos/`): Saudi Pro League.
- **Vídeos** (uso autorizado segundo o dono, no pedido), baixados do X; nomes usados em `ferramentas/planos.py`:
  - `final25` x.com/MousaQi/status/2123450945908752849 (final da Supercopa 2025)
  - `sorteio` x.com/KuwaitNews/status/2110411916199801065 (troféu)
  - `toney50` x.com/ALAHLI_FCEN/status/2020087170065698992
  - `shabab` x.com/centregoals/status/2131802787726196813
  - `qadsiah` x.com/centregoals/status/2128925269046300718
  - `falta` x.com/FOXSoccer/status/2057544125147418682
  - `brace` x.com/FOXSoccer/status/2057548536154370145
  - `hat` x.com/MnbrAlahlisa/status/2052115728463982714
- **Dados**: final 23/12, 13h de Brasília, ao vivo no Canal GOAT, e 991 gols (canalgoat.com.br); final de 2025: 2 a 2, Al Ahli campeão nos pênaltis, gol de Ronaldo.

- **Narração (v2)**: voz sintética criada do zero com Qwen3-TTS (VoiceDesign, Apache 2.0); não imita nenhuma pessoa real. Marcar o post como conteúdo com IA.

**Versão 2 (ajuste 1)**: cortes na batida (0,526 s), textos cinéticos, com e sem narração. Refazer: `planos_v2.py <vídeos> <tmp>` (lê `cortes.json`, monta `assets/video/base.mp4`), `cortar_voz.py` (frases da narração), `som_v2.py` (sem narração) e `som_v2.py narr` (com), depois `hyperframes render`; a versão narrada é o mesmo vídeo com `mix-narracao.wav`.
`planos.py` e `som.py` são da versão 1. Voz: `voz_gerar.py` (gravação inteira) e `voz_frases.py` (frases refeitas com a mesma voz).

**Versão 3 (ajuste 2)**: textos gigantes atrás dos jogadores recortados e telas cheias. O "17" (camisa do Toney) saiu: agora é "20 gols na liga saudita" (temporada 2026/27; Reuters 15/12/2026 e tabelas de 18/12 e 23/12/2026). Refazer: `cortes_v3.py`, `planos_v3.py <vídeos> <tmp>`, `recorte_v3.py <rvm_resnet50_fp32.onnx> <tmp>` (RobustVideoMatting; taça com BiRefNet), `limpa_v3.py <tmp>`, `frente_v3.py <tmp>` (gera `assets/video/frente.webm`), `som_v3.py` e `som_v3.py narr`, depois `hyperframes render`.

**Versão 4 (ajuste 3)**: animações refeitas em estilo elegante: Playfair Display (OFL, Google Fonts) na proporção original, fios finos, movimentos que assentam sem tremor, clarão nem mola; efeitos sonoros mais discretos. Mesmos lances e narração da v3. Refazer: `node ferramentas/medir_v4.cjs` (medidas das letras em `assets/medidas.js`), `som_v4.py` e `som_v4.py narr`, `hyperframes render`; capa em `capa-v4.html`.

**Versão 5 (ajuste 5)**: refeita na linguagem da referência (ver `REFERENCIA-v5.md`). Fonte Montserrat (OFL). Refazer: `prep_v5.py` (rostos em duas luzes; com `--taca <base.mp4 e frente.webm da v4, no branch claude/stoic-shannon-qqcnwt>` refaz a taça), `cortes_v5.py`, `planos_v5.py <vídeos> <tmp>`, `som_v5.py` e `som_v5.py narr`, `hyperframes render`; capa em `capa-v5.html`. A composição da v4 está em `ferramentas/index-v4.html`.

**Versão 6 (ajuste 6)**: mesma montagem da v5; todos os textos refeitos (gigantes, em Barlow Condensed Black, OFL) com um movimento diferente por frase, impacto de luz e tremor, e efeitos sonoros em camadas (banco do dono + graves sintetizados). Novos momentos de texto: "20 gols na liga saudita" sobre os lances do Toney (4,1 batidas = 2,2 s), "Cristiano Ronaldo" na virada da trilha, "Revanche" e "Al Ahli × Al Nassr" no cara a cara. Refazer: editar `ferramentas/textos_v6.js`, `python3 ferramentas/montar_v6.py` (gera `index.html` a partir de `ferramentas/index-v5.html`), `som_v6.py` e `som_v6.py narr`, `hyperframes render`; capa em `capa-v6.html`.
