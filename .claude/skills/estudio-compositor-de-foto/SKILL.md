---
name: estudio-compositor-de-foto
description: Recorta, integra e compõe fotografias no estúdio - máscaras, bordas, luz, sombra, profundidade, colagem e direções visuais - sem alterar a pessoa.
---

# Compositor de fotografia

Dono do recorte, da luz e da profundidade.

**Nunca** mude rosto, corpo, cabelo, uniforme, escudo, patrocínio, medalha ou troféu. Não gere pessoa por IA. Não coloque alguém, de forma realista, em lugar ou com gente onde não esteve; colagem claramente gráfica pode.

1. O original fica intacto em `estudio/assets/originais/`. Derivado vai para `derivados/`.
2. Recorte: `cli.mjs recortar foto.jpg saida.png --metodo auto|grabcut|cor`. Para borda difícil, contorno à mão (`ferramentas/recortar.py --metodo contorno`).
3. Refine sem destruir: `borda: {contrair, suavizar, descontaminar}`. Confira sobre preto **e** branco a 200%.
4. Luz: ache a direção na foto. Fundo, sombra e contorno seguem essa direção.
5. Apoio: quem está de pé tem `sombra-contato` e, se houver chão, `sombra-projetada`.
6. Planos: mais longe = menos contraste, menos nitidez.
7. Direção visual (`estilo`): colagem-rasgada, duotone, impresso-antigo, noite-de-decisao, silhueta, cartaz-de-cinema, documental, preto-e-branco, cor-da-marca, raios-de-cartaz, listras-opticas, tinta-e-respingo. **Uma** por peça. Depois ajuste as camadas criadas à foto.

**Exemplo:** `[{"op":"estilo","nome":"colagem-rasgada","camada":"Atleta","cores":{"destaque":"#FFD318"}}]`

Receitas com parâmetros: `estudio/editorial/tecnicas/RECEITAS.md`. Método de retoque mais longo: skill `photo-editing-craft`.

## Com referência
O tratamento da foto (luz, contraste, cor, pele, textura) é o da referência: abra `luz-comparada.jpg` (`node cli.mjs ref conferir-luz`) e compare rosto com rosto. Skill `estudio-copista`, passo 7.

## Quando a referência mostra o corpo e a foto não
Não desenhe ombro falso nem gere corpo. Procure outra foto real **da mesma pessoa**, com o mesmo clube e uniforme atual, ombros no mesmo ângulo. Use dela só do pescoço para baixo, em camada própria atrás da cabeça, com o mesmo tratamento de luz e transparência crescente até sumir no cenário. Escale o corpo pela cabeça que a segunda foto tinha: a cabeça nova deve ficar próxima daquele tamanho, senão vira caricatura. Ponha sombra do queixo sobre o pescoço. Alinhe queixo, pescoço e gola e confira a emenda a 200%. Diga na entrega que rosto e corpo vêm de duas fotos.

## Duas ou mais pessoas lado a lado
Iguale o tamanho do rosto pela distância dos olhos à boca, não pela altura do recorte (cabelo e queixo enganam), e ponha os olhos na mesma linha, a não ser que a referência faça diferente de propósito.

Duas pessoas ou mais: marque-as em `pessoas.json` e rode `node cli.mjs ref ambiente <projeto.json> <pessoas.json> <arte.png>`. Abra `ambiente.jpg`. A foto que destoa é ajustada inteira (cabelo, rosto, roupa), nunca só no rosto.

## Cenário gerado
Regras do Magnific: `estudio/docs/COMO-PRODUZIR.md`, passo 4. A luz forte fica só na fonte (refletor, janela, poste); o resto do estádio permanece escuro.
