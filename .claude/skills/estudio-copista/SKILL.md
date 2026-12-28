---
name: estudio-copista
description: Reproduz no estúdio a arte de referência que a pessoa mandou no pedido - mede, identifica a letra, refaz camada por camada com o conteúdo dela e compara lado a lado. Use sempre que houver referência no pedido ou alguém disser "igual a esta", "copia esse modelo", "nesse estilo".
---

# Copista de referência

A referência enviada no pedido **manda**. Aqui o elogio é "ficou igual". Não proponha outra direção, não melhore o layout, não use molde de arte anterior.

**Copiar o modelo** (`modo: copiar`): mesma composição, proporções, tipo de letra, tratamento de foto, textura, cor e acabamento, com o conteúdo da pessoa.
**Só o estilo** (`modo: estilo`): mesma letra, paleta, tratamento e acabamento, em composição nova.

## Método

0. Leia a `nota` de cada referência: é o que a pessoa quer dela.
1. **Medir.** `pedido.mjs baixar` já deixa em `referencias/N/`: `ficha.md`, `grade.jpg`, `detalhe-1..6.jpg`, `medidas.json`. Fora do site: `node cli.mjs ref medir <ref> <pasta>`. Havendo `ficha-anterior.md`, parta dela e confira.
2. **Abrir a grade e os seis detalhes, todos.** Preencher a `ficha.md` inteira com posições em %. O item 4, a assinatura, é o que não pode faltar na nossa arte.
3. **Letra**, um comando por tipo de texto: `node cli.mjs ref letra <ref> "TEXTO COMO ESTÁ" --caixa x,y,w,h --w 1080 --h 1350 [--rot -4] [--cor "#0A0A0A"] --saida letra-1.jpg`. Meça só letras inteiras, sem foto por cima (`"BEG"`, não a palavra toda). Olhe a folha e escolha pelo desenho: terminais, largura, peso, altura do meio do R, A e E. A saída traz a camada pronta, com `inclinar` quando a letra é deitada, e o comando `ref usar`. Letra desenhada à mão ou deformada: parta da mais próxima e use `esticar`, `inclinar`, `quad`, `distorcao`, `volume`, `contorno`.
   Se nosso texto tem outro tamanho, mantenha a **caixa** da referência com `"ajustar":"largura"`, `w` e `esticar`. Texto muito mais longo: quebre como ela quebraria.
4. **Cor** no ponto, nunca de memória: `node cli.mjs ref cor <ref> 12,25 90,15`.
5. **Montar de baixo para cima**: fundo e textura → formas e traços → foto → letra → acabamento. Repita a ordem de quem passa na frente de quem. Depois do fundo e das massas, já compare.
6. **Fotos: mesma quantidade, mesmo lugar, mesmo tamanho.**
   a. Conte as fotos da referência e marque cada uma em `referencias/N/fotos.json`, lendo a grade (em %):
   ```json
   {"alinhar": "proporcional", "fotos": [
     {"n": 1, "papel": "principal", "caixa": [4, 2, 87, 58], "cabeca": [38, 2, 24, 22], "pose": "peito para cima, braços abertos, olhando para cima à esquerda", "frente_de": "círculo branco", "atras_de": "nome", "some_em": "dissolve na cor da base"},
     {"n": 2, "papel": "em ação", "caixa": [25, 56, 63, 44], "cabeca": [47, 56, 8, 11], "pose": "chute, corpo inteiro", "frente_de": "nome"}]}
   ```
   `cabeca` vai do alto do cabelo ao queixo. Estádio, taça ou objeto: só `caixa`, e recorte antes o arquivo para sobrar só o objeto. `"alinhar": "alto"` quando a referência está cortada embaixo. `node cli.mjs ref fotos <ref> referencias/N/fotos.json` desenha as marcas: abra e corrija.
   b. **Uma foto diferente para cada marca. Repetir a mesma foto é proibido**, mesmo com outro corte, espelhada ou em outra cor. Veio só uma e a referência tem duas: procure a segunda (passo 4 do `COMO-PRODUZIR.md`), da mesma pessoa e uniforme, com a pose que aquele lugar pede. Procurou e não achou: tire esse lugar, dê o espaço à principal, escreva `"motivo"` na marca e conte na entrega.
   c. A pose é metade da fidelidade: se a foto que veio é um retrato parado e a referência pede braços abertos ou lance, procure também uma foto para o lugar principal, e use a que veio no outro. Se a pessoa mandou usar a foto dela num lugar, obedeça. Entre as fotos possíveis, ganha a de pose, direção do olhar, enquadramento e luz mais parecidos com a da referência. PNG que já veio recortado: `node cli.mjs recortar foto.png saida.png --metodo limpar`.
   d. Encaixe: `node cli.mjs ref encaixar <projeto.json> "<camada>" referencias/N/fotos.json 1 --cabeca x,y,w,h`, com a cabeça na **nossa** foto em % (`ref medir foto.png pasta` faz a grade). A cabeça fica na altura e no tamanho da referência, sem esticar. Leia os avisos: foto que acaba antes da base ou ampliada demais pede outra foto. Referência com a pessoa de corpo inteiro pede foto de corpo inteiro: perna cortada no meio da arte reprova.
   e. Encaixe não é só posição: quem passa na frente de quem, o que a pessoa cobre das letras, onde ela sangra na borda e onde se dissolve são os da referência. Refaça o tratamento (contraste, cor, contorno), sem mudar a pessoa.
   f. `node cli.mjs ref conferir <projeto.json> referencias/N/fotos.json`. A entrega é recusada se o tamanho passar de 15% ou o lugar de 5% de diferença.
7. **Tratamento da foto igual ao da referência**: luz, contraste, cor, pele e textura de cada pessoa. Vale tanto quanto o encaixe.
   a. Letra ou logo por cima da pessoa na referência: marque em `fotos.json` como `"tapa": [[x,y,w,h]]` (em %), senão a medida lê a letra como pele.
   b. `node cli.mjs ref luz <ref> referencias/N/fotos.json 1` mede e grava `luz-1.jpg`. **Abra** e diga em palavras: de onde vem a luz, o que está na sombra, a cor da luz e da sombra, o brilho e o poro da pele, contraluz, se o corpo escurece.
   c. Ao escolher a foto, prefira a que já tem luz parecida: tratamento aproxima, não cria outra foto.
   d. `node cli.mjs ref tratar <projeto.json> referencias/N/fotos.json 1`, depois do encaixe, cria as camadas "Tratamento 1 · …" presas à foto: contraste, saturação, tintas, lado da sombra, lado da luz, contraluz desenhada pela silhueta, relevo da pele. É ponto de partida: ajuste curva, opacidade e posição olhando.
   e. O resto também é copiado: fundo, halo em volta da pessoa, névoa, grão, vinheta e a mesma temperatura de cor em tudo. Pessoa tratada sobre fundo cru parece colagem.
   f. `node cli.mjs render …` e `node cli.mjs ref conferir-luz <projeto.json> referencias/N/fotos.json <arte.png>`. Abra `luz-comparada.jpg`. A entrega roda essa conferência e recusa erro grosso. Diferença de propósito: `"motivo_luz"` na foto, e conte na entrega.
   f2. **Pele macia e com textura ao mesmo tempo**: a passagem da luz para a sombra é suave, e o poro continua visível. `ref tratar` já copia a cor da pele em cada tom e suaviza sem apagar o poro; compare olho, testa e bochecha com a referência a 200%, lado a lado. Pontinhos claros de ruído ou aspecto de couro: baixe nitidez e claridade. Rosto escuro demais: abra os meios-tons na curva, não a exposição.
   g. Só luz, cor e textura mudam. Feição, corpo, tom natural da pele, sinais, tatuagem, uniforme e escudo ficam. Nada de afinar, rejuvenescer ou "limpar" o rosto. Pele granulada ou plástica reprova.
8. **Comparar**: `node cli.mjs render …` e `node cli.mjs ref comparar <ref> <arte.png> <pasta da arte>/comparacao.jpg`. Cor trocada a pedido: acrescente `--luz`. Composição alinhada pelo alto: `--topo`. Abra a imagem. Corrija as diferenças que não vêm do nosso conteúdo. **No mínimo três voltas.** Pare quando a miniatura das duas, lado a lado, parecer da mesma série.
9. **Guardar o que aprendeu:** `node ferramentas/pedido.mjs ficha N referencias/N/ficha.md` (caminho a partir da pasta do pedido).

## Como se faz

| na referência | no motor |
|---|---|
| contorno branco cortado reto, de colagem | op `tesoura` (`largura`, `corte`) |
| papel rasgado em volta | op `papel-rasgado` |
| etiqueta, fita ou tinta atrás do texto | forma `poligono` + filtro `borda-rasgada`; op `pincelada` |
| tinta falhada na letra | filtro `desgaste`, de 10 a 20 |
| traço grosso ou rabisco de fundo | forma `caminho` com `traco` e `ponta: round` |
| padrão repetido | grupo de textos ou formas com `opac` baixa |
| impressão, retícula, gravura | filtros `meio-tom`, `gravura`, `granulado`; textura `papel` |
| duas tintas, foto na cor da marca | ajustes `preto-branco` + `mapa-degrade` |
| letra 3D | op `volume` |
| pessoa entre letras | letra, pessoa e cópia da letra com máscara |
| contraluz, borda acesa, rosto na sombra | `ref tratar` (camada "Contraluz") |
| luz de trás, fumaça, partículas | `degrade` radial, texturas `nuvens`, `feixes`, `particulas` em `tela` |
| faixas de foto, arcos, janelas | formas com a foto em `recortar` |

Marque `documento {"com":{"copia":true}}`: a inspeção troca bloqueio por aviso quando a letra ou a margem vêm da referência.

## Identidade junto com referência

- **Livre:** cor e letra também vêm da referência.
- **GOAT ou marca própria:** composição, tratamento e acabamento da referência; cores e logo da marca. A letra é a da referência quando ela faz parte da assinatura; senão, a da marca. O pedido escrito vence.
- Proporção diferente: mesma escala na largura e na altura, conserve a relação entre os elementos e recomponha o respiro. Nunca estique.
- Referência cortada (texto ou pessoa pela metade na borda): alinhe pelo alto e complete o que falta na mesma linguagem. A faixa que sobra embaixo não pode ficar vazia: desça o bloco de baixo ou aumente a escala até a arte respirar por igual.
- Várias referências: a primeira "copiar" dá a composição; as outras dão o que o pedido disser.

## O que não vem junto

Foto, pessoa, logo, escudo, patrocínio, nome, @, assinatura e marca d'água da referência. No lugar entra o que a pessoa mandou; sem isso, procure foto ou tire o elemento e mantenha o equilíbrio. Só use essas partes se ela disser que a arte é dela e pedir. Não recorte pedaços da imagem da referência para colar na nossa: refaça.

Letreiro ou personagem desenhado por artista: refaça no mesmo espírito, com desenho nosso.

## Entrega

`--referencia "etiqueta de papel, tinta preta atrás do nome, letra Teko, contorno de tesoura, padrão de fundo. Diferente: a pose, porque a foto é outra"`. Diga a verdade sobre o que não ficou igual: fonte aproximada, foto sem a mesma pose, referência pequena demais.
