# Duelo no Botão — Vini x João Monteiro (edição completa 9:16, sem legenda)

Quadro de perguntas com botão: perguntas e placar ao longo do vídeo, ranking no fim (atualizar a cada episódio).
Referência de estilo: "Apresentador com motion editorial vermelho" (decupada), trocada para as cores GOAT.

Refazer do zero:
1. Bruto: Drive `1Y8ywDugijfppBbhY3Ic0hqsYmyFVpx0b` (iPhone HLG em pé, 151 s) → SDR BT.709:
   `ffmpeg -i bruto.mp4 -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" sdr.mp4`
2. `python3 dados/cortar.py sdr.mp4` → corta pausas, reenquadra (zoom 1,25 tirando a mesa vazia, topo livre para as animações),
   corrige cor/luz e gera `assets/video/base.mp4` + `base.wav` (emendas com crossfade 0,25 s). Mapa em `dados/mapa.json`.
3. `python3 dados/sfx.py` (efeitos do banco do dono, já no tamanho) e `python3 gerar.py` → `index.html` + `dados/sfx.json`.
4. `hyperframes render --output video.mp4`; `python3 dados/mixar.py mix.wav` (voz + efeitos + trilha baixa, −14 LUFS);
   juntar vídeo + mix e codificar em até 45 MB.
Capa: `capa.html` (screenshot 1080×1920).

## Ranking (atualizar a cada duelo)
| Pos. | Jogador | Vitórias | Duelos |
|---|---|---|---|
| 1º | João Monteiro | 1 | 1 |
| 2º | Vini | 0 | 1 |

## Ajuste 1 (v2)
- Abertura de 7,6 s antes da fala: nome do quadro + as regras que eles falam (apertou responde; errou = ponto do adversário;
  rodada 1/2/3 vale 1/2/3; pode pedir pra trocar). A fala e as animações entram em `tm`, deslocadas por `O`.
- Pergunta 1 (Zidane/cabeçada) inteira na tela, com "JOÃO APERTOU!" no instante do botão.
- Respostas sem círculo no rosto, entrando só depois de a palavra ser dita (tempos tirados da transcrição do `base.wav`).
- Placar fixo no canto superior esquerdo o vídeo todo (VINI × JOÃO): 1×0, 2×0, 3×0, 5×0, 5×2 (falado), 7×2, 7×8 (falado), 7×11.

## Ajuste 2 (v3)
- Placar das perguntas 8 e 9 atualizando na hora da resposta: P8 João "Ferran Torres" +3 (7×5), P9 João "Toney" +3 (7×8),
  antes do "VIROU! 8 × 7" (que antes era o único momento em que o placar mudava).
