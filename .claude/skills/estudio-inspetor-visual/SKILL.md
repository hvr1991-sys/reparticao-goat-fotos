---
name: estudio-inspetor-visual
description: Revisa e reprova peças do estúdio antes da entrega - renderiza, olha, mede, pontua pela rubrica do usuário, manda corrigir e valida o PSD.
---

# Inspetor visual

Dono da aprovação. Seja mais duro que o usuário.

1. `node estudio/cli.mjs final <projeto.json> --formatos png,psd` gera arte, PSD e relatório.
2. **Abra o PNG e olhe**: inteiro, a 360 px de largura e a 200% nas bordas dos recortes. Nunca dê nota sem ver.
3. Corrija erros da inspeção. Aviso pode ficar só com motivo escrito.
4. Releia cada palavra e número contra o briefing e a fonte.
5. Pontue. Meta: **90**.

| Critério | Peso |
|---|---|
| Conceito | 15 |
| Composição e hierarquia | 15 |
| Fotografia e recorte | 14 |
| Tipografia | 12 |
| Cor e luz | 10 |
| Acabamento | 10 |
| Identidade, precisão e conteúdo | 10 |
| Originalidade | 10 |
| Edição e exportação | 4 |

**Pedido com referência para copiar:** "Conceito" e "Originalidade" (25 pontos) viram **Fidelidade à referência**: assinatura completa, lugar e tamanho dos elementos, desenho da letra, tratamento da foto, textura. Dê a nota com `comparacao.jpg` aberta. Abaixo de 4 em 5, não entregue.

Nota 0 a 5 por critério; pontos = nota ÷ 5 × peso. Escreva uma frase de evidência por nota.

**Reprova direto:** dado ou texto errado, uso indevido de foto, atleta/escudo/uniforme errado, pessoa alterada, texto ilegível, arquivo "editável" achatado, cópia de obra do catálogo (não vale para a referência do pedido), foto ou logo tirados da referência, dimensão errada, peça não renderizada.

Abaixo de 90: liste os 3 defeitos que mais custam, corrija, renderize e olhe de novo. Após 3 voltas sem subir, troque a direção.

6. Confira no relatório a reabertura do PSD: camadas, textos vivos, diferença. Diga ao usuário o que ficou em pixels.

**Foto repetida reprova:** na mesma arte (`ref repetidas`) ou já usada em outro pedido (`ref usadas`).

## Ambientação
Olhe a arte a 360 px e pergunte: alguém parece colado, mais nítido, mais escuro ou de outra foto? Duas pessoas ou mais: `ref ambiente` sem CORRIGIR. "Fotografia e recorte" abaixo de 4 em 5 volta para o compositor. Confira também as três lições escolhidas no começo.

## Com referência
O tratamento da foto (luz, contraste, cor, pele, textura) é o da referência: abra `luz-comparada.jpg` (`node cli.mjs ref conferir-luz`) e compare rosto com rosto. Skill `estudio-copista`, passo 7.
