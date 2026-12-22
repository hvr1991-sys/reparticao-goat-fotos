# CR7: +30 gols em dois anos seguidos após os 40 (9:16, 34 s)

Referências do cardápio: "Motion esportivo azul e amarelo", "Pôster com número gigante", "Revelação de número".
Refazer: `python3 dados/voz.py Fenrir` + `dados/junta.py` (narração) → `python3 gerar.py` (modelo.tpl → index.html) →
`python3 som.py` (mix −14 LUFS) → `hyperframes render`. Conferência rápida: `bash folhas.sh <pasta>`.
Capa: `capa/capa.html`. Recorte das fotos: `dados/cut.py` (BiRefNet lite, ONNX).
Os WAVs de `assets/sfx-limpo/` e o `mix.wav` são gerados por `som.py`.
