---
name: revisao-de-motion
description: Revisão final de vídeo e motion para tirar a "cara de IA". Confere ritmo, câmera, texto cortado ou coberto, buracos entre cenas, batida e som, com o tempo exato de cada problema. Use antes de entregar qualquer vídeo, ou quando disserem que ficou genérico, parado, corrido, amador ou com cara de IA.
---

# Revisão de motion
Do Video Motion Craft (MIT; partes em Apache 2.0, ver `THIRD-PARTY-NOTICES.md`).

## Regras do estúdio que mandam aqui
- Isto soma ao que já existe. Marca, cores, fontes e formatos do cliente vencem qualquer regra desta skill.
- Nada de serviço pago de imagem, vídeo ou voz por IA. Voz só pelo caminho já usado no projeto.
- Nunca cobrir rosto com texto. Dado, placar ou frase só se o cliente passou.
- Não imitar personagem, artista, marca ou obra conhecida: o estilo é ponto de partida, a peça é original.
- Mostre folha de contato antes do vídeo final. Som final em −14 LUFS.

## Passo a passo
1. `npx hyperframes check <pasta>` até dar zero erro. Pega texto cortado, coberto ou sem contraste.
2. Tire quadros do MP4 final a cada meio segundo e nos cortes. Olhe um por um.
3. Rode `python3 video/tools/ritmo.py final.mp4` (com `--ref ref.mp4` se houver referência) e resolva cada ✗. Se o ritmo estiver fraco, siga `../linguagens-de-motion/refazer.md`: refazer planos, não polir.
4. Passe por `referencias/review-checklist.md`. As regras e os motivos estão em `referencias/motion-laws.md`.
5. Responda com o tempo de cada problema ("aos 7,2 s o título cobre o queixo"), conserte e revise de novo. "Ficou bom no geral" não vale.

## O que mais denuncia vídeo de IA
- Tudo entra ao mesmo tempo, só com fade, na mesma velocidade.
- Nada para: a informação principal precisa de um respiro parado, e a marca, de um segundo.
- Buraco escuro ou texto dobrado entre duas cenas.
- Contador parado no zero antes de começar.
- Texto direto sobre foto carregada, sem contraste.
- Pancada em toda batida. No máximo três golpes de tela cheia por vídeo.

## Quando as regras se contradizem
- Vale primeiro o que o cliente aprovou, depois `video/MEMORIA.md`, depois esta skill.
- O guia pede cinco camadas, textura e respiração em tudo. Aqui isso é opção, não obrigação: o estilo pode ser limpo.
- Os trechos de Remotion são só para entender a ideia; o motor é o HyperFrames.
