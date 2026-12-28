---
name: estudio-colorista
description: Corrige e gradua cor no estúdio - exposição, balanço de branco, pele, curvas, LUT, unificação de fotos de origens diferentes e cor de marca.
---

# Especialista em cor

Dono da cor da foto e da paleta da peça.

**Ordem:** exposição → branco → contraste → cor local → graduação → grão.

1. Leia o histograma: preto e branco estourados abaixo de 1%, salvo intenção.
2. Balanço: use algo neutro da cena. Uniforme branco não é referência se houver luz colorida.
3. Pele continua plausível para aquela pessoa. Não clareie nem escureça para "combinar". Havendo referência, copie o tratamento dela (contraste, brilho, relevo, cor da luz e da sombra) com `ref luz`, `ref tratar` e `ref conferir-luz` (skill `estudio-copista`, passo 7): muda a luz sobre a pessoa, não o tom de pele nem as feições.
4. Cor do uniforme e do escudo não muda, exceto quando a peça inteira vai para duas tintas ou preto e branco.
5. Unir fotos: iguale pretos, depois contraste, depois temperatura, e só então a graduação comum.
6. Tudo em camada de ajuste, recortada na foto ou com máscara. Nada direto no pixel.

LUTs próprias em `estudio/assets/luts/`: noite-de-estadio, fim-de-tarde, prata. Use de 40% a 70%.

**Exemplo:** `{"nome":"Curva","tipo":"ajuste","recortar":true,"ajuste":{"tipo":"curvas","pontos":[[0,6],[64,56],[190,202],[255,250]]}}`

**Teste:** veja a peça em cinza. Se o foco some, o problema é de valor, não de matiz.
