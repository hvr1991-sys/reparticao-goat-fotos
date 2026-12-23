# Créditos — Chamada Supercopa 2 (23/12/2026)

- **Música**: "Epical Drums 04", de Grigoriy Nuzhny (Mixkit, licença Mixkit: uso livre, sem crédito obrigatório). O título foi identificado pela posição na série e pela duração (2:01); arquivo `assets.mixkit.co/music/679/679.mp3` (não vai para o git).
- **Efeitos**: banco do dono (`video/sfx/`). **Torcida**: som real dos vídeos `entra` e `fahli`.
- **Retratos** (frente a frente, cartela e capa): Saudi Pro League, banco `fotos/`.
- **Arte final v2**: `fim-cr7.jpg` e `fim-toney.jpg`, fotos da Saudi Pro League do banco `fotos/`.
- **Vídeos** (baixados do X com `video/tools/baixar.py`; os direitos são dos donos das imagens):
  - `convite` x.com/QADSYA/status/2132144788170297681 (estádio Jaber Al-Ahmad e Torres do Kuwait)
  - `sorteio` x.com/KuwaitNews/status/2110411916199801065 (taça)
  - `tifocr2` x.com/ByanNassr/status/2105743622721466465
  - `final25` x.com/MousaQi/status/2123450945908752849
  - `toney50` x.com/ALAHLI_FCEN/status/2020087170065698992
  - `hat` x.com/MnbrAlahlisa/status/2052115728463982714
  - `loki` x.com/TheLokiLad/status/1992700944094777455
  - `falta` x.com/FOXSoccer/status/2057544125147418682
  - `brace` x.com/FOXSoccer/status/2057548536154370145
  - `qadsiah` x.com/centregoals/status/2128925269046300718
  - `shabab` x.com/centregoals/status/2131802787726196813
  - `tnassr` x.com/thmanyahsports/status/2007144731793346737
  - `ittihad` x.com/ActuSPL/status/2132522776489533908
  - `entra` (só som) x.com/Tnfc1_/status/2130322550227886084
  - `fahli` (só som) x.com/AnnaharNews2022/status/2133998202873627093
- **Dados**: final em 23/12/2026, 13h de Brasília (16h GMT), estádio Jaber Al-Ahmad, Kuwait.

Refazer: `python3 ferramentas/planos.py <vídeos> <tmp>` → `python3 ferramentas/som.py <epical-drums-04.mp3> <vídeos> assets/music/mix.wav` → `hyperframes render`. Capa: `capa.html`.

v2 (ajuste 1): nomes gravados no `base.mp4` por `ferramentas/recorte.py` (mattes) + `ferramentas/nomes.py`; arte final nova no `index.html`. Trilha e demais planos iguais à v1.
