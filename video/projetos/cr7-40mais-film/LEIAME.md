# CR7: +30 gols em dois anos seguidos após os 40 (9:16, 33,6 s) — v2, sem legenda

Refazer: `dados/voz.py` + `dados/junta.py` (narração; frases sem número colado em número, para a voz não juntar "40, 41") →
`python3 gerar.py` (modelo.tpl → index.html) → `python3 som.py` (mix −14 LUFS) → `hyperframes render`.
Conferência rápida: `bash folhas.sh <pasta>`. Capa: `capa/capa.html`.
Recortes: `dados/amplia.py` (Real-ESRGAN leve, 70/30 com o original) → `dados/cut.py` (BiRefNet-portrait + janelas em alta na borda) →
`dados/prepara.py`. Transições, uma por troca: chicote, cortes em cunha, portas, cubo 3D, persianas, faixa diagonal, glitch,
mergulho, mosaico, círculo, rolo e rajada de fotos.

v3: só a foto da cena de 2025 mudou (`completa.webp`, dois braços e mãos inteiros, deslocada para o "41" não cobrir a mão).

v4 (gol de 23/12/2026): 35 em 2026, 76 em dois anos, 992 na carreira, faltam 8. Para o próximo gol: números em `modelo.tpl`, `gerar.py`
(odômetro e bolas) e `som.py` (tiques das bolas); regravar só as frases 4, 6, 7 e 8 (`python3 dados/voz.py 4 6 7 8`) e encaixá-las nos
mesmos tempos com `python3 dados/atualiza.py <narracao antiga> <pasta das tomadas>`; conferir por transcrição.
