# Versão 3 (ajuste 2, atual): só a arte final mudou
O dono aprovou a edição do v2 ("edição perfeita") e achou o letreiro final grosseiro. Saíram a faixa preta inclinada, os frisos amarelos e a Barlow pesada; entraram os rostos sumindo no preto,
CLÁSSICO em Cormorant Garamond marfim, informações pequenas e espaçadas em Jost, dois fios dourados e o logo (fontes OFL). Letras entram em foco, sem tremor.
**Refazer:** precisa do `chamada-classico-v2.mp4` (painel), de `v/g990.mp4`, `m/rvm.onnx` e `m/esr.onnx` (ver `preparar2.sh`) e de `arte.py <pasta>` → `python3 premium.py <pasta> emenda v2.mp4 v3.mp4` (~1 min); capa: `premium.py <pasta> capa capa.jpg`.
Os primeiros 22,5 s e o som são cópia exata do v2.

---
# Versão 2 (ajuste 1): épica, só com vídeo, sem texto até a arte final

**Música (crédito obrigatório no post):** "Five Armies" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Lances (X; os direitos são dos donos das imagens, uso a critério do canal):** @AlNassrFC_EN e @AlNassrFC (gols 990 e 991), @thmanyahsports (Al Hilal x Hazem, Ittihad, Kholood e Ahli; Al Nassr x Qadsiah, Shabab e Ahli; clássico de maio/2026), @baytAlhilal (som da torcida). Links em `preparar2.sh`. Foto do Watkins na arte final: Saudi Pro League (banco `fotos/`).

**Refazer:** `pip install opencv-python-headless scipy onnxruntime onnx` → `./preparar2.sh <pasta>` (~12 min) → `python3 epico.py <pasta> render` → `python3 som2.py <pasta>` → `./entrega2.sh <pasta> saida.mp4`; capa: `python3 epico.py <pasta> capa capa.jpg`.
Planos na lista `S` do `epico.py` (tempos em batidas de 0,53 s; o chute da batida 12 abre a parte forte; a arte final entra na 48). `epico.py <pasta> folha f.jpg m3 m4` confere só esses. `render.py` continua como biblioteca (câmera, texto, transições).
**Olhar:** gramado escuro, luz dourada no Al Nassr e azul no Al Hilal, fundo escurecido atrás do jogador recortado, fumaça, brasas, halação, risco de luz, grão e poeira de película.

---
# Versão 1 (reprovada pelo dono: textos demais, pouca cara de cinema)
## Chamada do clássico Al Nassr x Al Hilal (01/01/2027)

**Música (crédito obrigatório no post):** "Ghostpocalypse - 7 Master" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 — http://creativecommons.org/licenses/by/4.0/

**Efeitos:** banco do dono (`video/sfx/`), sem crédito. **Fotos:** Saudi Pro League (banco `fotos/`); recorte do Martinelli do projeto `matchday-0101-film`.
**Lances (X; os direitos são dos donos das imagens, uso a critério do canal):** gols 990 e 991 (@AlNassrFC_EN), gol 991 de outro ângulo (@AlNassrFC),
gol do Al Hilal no Al Ain (@baytAlhilal), gol no Al Qadsiah (@centregoals), comemoração de maio/2026 (@FOXSoccer). Links em `preparar.sh`.
**Dados conferidos em 27/12/2026:** 01/01/2027 (sexta), 13h30 de Brasília (canalgoat.com.br, Sofascore 16h30 UTC); Al Hilal 43 pontos, Al Nassr 40.

## Assinatura da referência (pin.it/xkl1hSSOO, basquete, 33 s, 25 planos)
| referência | aqui |
|---|---|
| 0–0,5 s grito, ecos lado a lado, nome varrendo a tela, queima e clarão | A: grito do Cristiano, AL NASSR |
| 0,5–1 s foto e nome letra a letra; troca em faixas | B: Neves, AL HILAL |
| 1–2,2 s nome repetido em linhas atrás e na frente da atleta | C: muro AL NASSR / AL HILAL (tudo preenchido) |
| 2,2–3,8 s nome escrito nas costas da camisa | D: RONALDO letra a letra na camisa |
| 3,8–10,4 s câmera persegue a bola, número subindo ao lado | E1 40 pontos, E2 43 pontos |
| 10,4–12,2 s retrato parado com número | F: 3 pontos de diferença |
| 12,2–14,7 s vazamento de luz com letras acesas, bola até a rede | G |
| 14,7–16,3 s SHE / IS / A / PROBLEM atrás da atleta | H: O ANO / COMEÇA / COM / CLÁSSICO |
| 16,3–29,4 s jogadas com câmera na mão, chicote e tremor RGB | I1 a I9 |
| 29,5–31,2 s retrato saindo do preto; símbolo branco no preto | J e K (com data, hora e canal) |

## Refazer
`./preparar.sh <pasta>` → `python3 render.py <pasta>` (`--quadro 10,200 folha.jpg` confere; `--planos A,J` refaz só esses) → `python3 som.py <pasta>` → `./entrega.sh <pasta> saida.mp4`. Capa: `render.py <pasta> --capa capa.jpg`.
Precisa de opencv-python-headless, scipy e onnxruntime. Tempos em batidas (161 BPM) na lista `ORD`. O escudo gravado no canto dos vídeos do clube é apagado (a mosca GOAT entra no lugar).
