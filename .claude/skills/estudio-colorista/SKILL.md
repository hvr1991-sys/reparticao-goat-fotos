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

## Textura igual na arte inteira
Leia antes as lições: `node cli.mjs aprendizados ambientacao`. A medida é `ref ambiente`: preto com diferença de até 4 entre as pessoas (até 7 para quem está menor, mais longe) e sombra da mesma cor. Passar no número não dispensa olhar.
Fotos de origens diferentes denunciam a montagem pelo preto e pelo grão. Antes de entregar, compare a sombra mais escura e o grão de cada pessoa, do cenário e do fundo. Leve tudo ao mais macio com três camadas acima da cena e **abaixo** de textos e logos: "Esmaecido geral" (curva que levanta o preto), "Tom do esmaecido" (cor em Tela, 5 a 8%) e "Grão geral" (Tela, 5 a 8%). Uma camada por cima de tudo mantém a diferença entre as pessoas: primeiro iguale **cada foto** à mais macia com ajustes presos a ela (curva para o preto e o contraste, mapa de degradê em Cor para o tom da pele na sombra, no meio e na luz) e meça sombra, luz e grão nos dois rostos. O esmaecido iguala, não lava: pare quando o preto do resto chegar ao da foto mais macia.
