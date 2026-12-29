# Vinheta CENTRAL DO ROBOZÃO (dez/2026)

- **Trilha**: original, feita para esta vinheta (`som.py`). Não exige crédito.
- **Efeitos**: banco do dono (`video/sfx/`), sem crédito.
- **Fotos** (oficiais, do banco `fotos/`): Saudi Pro League; fotos de braços cruzados do projeto `cr7-988-film` (enviadas pelo dono).
- **Fonte**: Barlow Condensed (OFL).
- **Referência**: pin 773845148495700488 (só o estilo; nenhum material dela foi usado).
- Mapa de calor e trajetórias são ilustrativos, não são estatística real.

## Como refazer
1. `pip install bpy` (Blender 5.3) num ambiente à parte; `pip install OpenEXR opencv-python-headless scipy`.
2. `python3 texturas.py` (telões e recorte) · `python cena.py A 0-149 <exr> 75 14` e `python cena.py B 150-239 <exr> 100 14` (cerca de 2 h em 4 núcleos; continua de onde parou).
3. `python3 pos.py <exr> <png>` · `python3 som.py` · juntar com ffmpeg a 30 fps.
Prova rápida: `cena.py A 34,108 <pasta> 35 12`. Cenas em `cena_a.py` (olho, central, revelação) e `cena_b.py` (título).

## Assinatura da referência → onde entrou
- Círculo que cresce e abre a cena seguinte → íris que a câmera atravessa (1,0 s), porta em íris (3,0 s) e íris que fecha (5,0 s).
- Frase girando em anel → anéis do olho e da câmara do Robozão.
- Arcos e marcações mecânicas girando em volta do objeto → anéis de engrenagem em 3D atrás do Cristiano.
- Imagem que troca em fatias deslocadas → revelação da foto (3,5 s) e batida do título (5,5 s).
