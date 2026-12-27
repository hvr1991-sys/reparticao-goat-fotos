---
name: estudio-copista
description: Reproduz no estúdio a arte de referência que a pessoa mandou no pedido - mede, identifica a letra, refaz camada por camada com o conteúdo dela e compara lado a lado. Use sempre que houver referência no pedido ou alguém disser "igual a esta", "copia esse modelo", "nesse estilo".
---

# Copista de referência

A referência enviada no pedido **manda**. Aqui o elogio é "ficou igual". Não proponha outra direção, não melhore o layout, não use molde de arte anterior.

**Copiar o modelo** (`modo: copiar`): mesma composição, proporções, tipo de letra, tratamento de foto, textura, cor e acabamento, com o conteúdo da pessoa.
**Só o estilo** (`modo: estilo`): mesma letra, paleta, tratamento e acabamento, em composição nova.

## Método

1. **Medir.** `pedido.mjs baixar` já deixa em `referencias/N/`: `ficha.md`, `grade.jpg`, `detalhe-1..6.jpg`, `medidas.json`. Fora do site: `node cli.mjs ref medir <ref> <pasta>`. Havendo `ficha-anterior.md`, parta dela e confira.
2. **Abrir a grade e os seis detalhes, todos.** Preencher a `ficha.md` inteira com posições em %. O item 4, a assinatura, é o que não pode faltar na nossa arte.
3. **Letra**, um comando por tipo de texto: `node cli.mjs ref letra <ref> "TEXTO COMO ESTÁ" --caixa x,y,w,h --w 1080 --h 1350 [--rot -4] [--cor "#0A0A0A"] --saida letra-1.jpg`. Olhe a folha e escolha pelo desenho: terminais, largura, peso, altura do meio do R, A e E. A saída traz a camada pronta, com `inclinar` quando a letra é deitada, e o comando `ref usar`. Letra desenhada à mão ou deformada: parta da mais próxima e use `esticar`, `inclinar`, `quad`, `distorcao`, `volume`, `contorno`.
   Se nosso texto tem outro tamanho, mantenha a **caixa** da referência com `"ajustar":"largura"`, `w` e `esticar`. Texto muito mais longo: quebre como ela quebraria.
4. **Cor** no ponto, nunca de memória: `node cli.mjs ref cor <ref> 12,25 90,15`.
5. **Montar de baixo para cima**: fundo e textura → formas e traços → foto → letra → acabamento. Repita a ordem de quem passa na frente de quem. Depois do fundo e das massas, já compare.
6. **Foto:** escolha a que mais lembra a da referência em enquadramento, pose e luz. Rosto na mesma altura e do mesmo tamanho. Refaça o tratamento (contraste, cor, contorno), sem mudar a pessoa. PNG que já veio recortado: `node cli.mjs recortar foto.png saida.png --metodo limpar`.
   **A referência tem duas fotos e só veio uma:** procure outra da mesma pessoa e do mesmo uniforme no acervo (passo 4 do `COMO-PRODUZIR.md`). Não achou: use um corte bem diferente da mesma foto (rosto fechado, detalhe) ou tire a segunda e dê o lugar dela à principal. Nunca a mesma pose duas vezes.
7. **Comparar**: `node cli.mjs render …` e `node cli.mjs ref comparar <ref> <arte.png> <pasta da arte>/comparacao.jpg`. Cor trocada a pedido: acrescente `--luz`. Composição alinhada pelo alto: `--topo`. Abra a imagem. Corrija as diferenças que não vêm do nosso conteúdo. **No mínimo três voltas.** Pare quando a miniatura das duas, lado a lado, parecer da mesma série.
8. **Guardar o que aprendeu:** `node ferramentas/pedido.mjs ficha N referencias/N/ficha.md` (caminho a partir da pasta do pedido).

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
| luz de trás, fumaça, partículas | `degrade` radial, texturas `nuvens`, `feixes`, `particulas` em `tela` |
| faixas de foto, arcos, janelas | formas com a foto em `recortar` |

Marque `documento {"com":{"copia":true}}`: a inspeção troca bloqueio por aviso quando a letra ou a margem vêm da referência.

## Identidade junto com referência

- **Livre:** cor e letra também vêm da referência.
- **GOAT ou marca própria:** composição, tratamento e acabamento da referência; cores e logo da marca. A letra é a da referência quando ela faz parte da assinatura; senão, a da marca. O pedido escrito vence.
- Proporção diferente: mesma escala na largura e na altura, conserve a relação entre os elementos e recomponha o respiro. Nunca estique.
- Referência cortada (texto ou pessoa pela metade na borda): alinhe pelo alto e complete o que falta na mesma linguagem.
- Várias referências: a primeira "copiar" dá a composição; as outras dão o que o pedido disser.

## O que não vem junto

Foto, pessoa, logo, escudo, patrocínio, nome, @, assinatura e marca d'água da referência. No lugar entra o que a pessoa mandou; sem isso, tire o elemento e mantenha o equilíbrio. Só use essas partes se ela disser que a arte é dela e pedir. Não recorte pedaços da imagem da referência para colar na nossa: refaça.

Letreiro ou personagem desenhado por artista: refaça no mesmo espírito, com desenho nosso.

## Entrega

`--referencia "etiqueta de papel, tinta preta atrás do nome, letra Teko, contorno de tesoura, padrão de fundo. Diferente: a pose, porque a foto é outra"`. Diga a verdade sobre o que não ficou igual: fonte aproximada, foto sem a mesma pose, referência pequena demais.
