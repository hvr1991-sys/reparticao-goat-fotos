# Receitas de técnica

Parâmetros são ponto de partida para 1080 px de largura. Todas foram executadas no motor e conferidas a olho na prancha `node testes/painel.mjs <pasta>`.

| Técnica | Quando | Passos no motor | Limite | Erro comum | Teste visual |
|---|---|---|---|---|---|
| Recorte limpo | foto vira objeto | `recortar`, depois `borda {contrair 1, suavizar .6, descontaminar 3}` | cabelo solto pede contorno à mão | halo da cor antiga | ampliar 200% sobre preto e sobre branco |
| Papel rasgado | energia manual | `papel-rasgado {largura 22, aspereza 14}` ou estilo `colagem-rasgada` | só com recorte sem fundo | borda larga que engole o rosto | a fibra aparece em 100%, some em miniatura |
| Rasgo entre áreas | separar foto e texto | máscara `rasgo {de, ate, aspereza 26}` + sombra | uma vez por peça | rasgo reto demais | sombra coerente com a luz |
| Luz de trás | noite, final | estilo `noite-de-decisao` | precisa de recorte | contorno luminoso igual dos dois lados | a luz vem de um lado só |
| Silhueta | um gesto basta | estilo `silhueta` | contorno precisa ser reconhecível | rosto meio visível | reconhecer a pose em 200 px |
| Duas tintas | unir fotos diferentes | estilo `duotone` | perde cor de uniforme: não usar quando ela informa | meios sem contraste | escudo e rosto ainda legíveis |
| Gravura | memória, época | estilo `impresso-antigo`, `gravura.tamanho` 5–9 | não usar em foto pequena | traço grosso que apaga os olhos | rosto legível a 50% |
| Cartaz de cinema | elenco, série | estilo `cartaz-de-cinema` | fotos com luz de direções opostas não combinam | pele cinza | comparar tom de pele com o original |
| Documental | a foto já conta | estilo `documental` | exige foto boa | mexer demais | antes e depois quase iguais |
| Pincelada | nome ou palavra curta | op `pincelada`, `folga .22` | uma por peça | pincel atrás de texto longo | falhas maiores no fim do gesto |
| Tinta gasta | carimbo, bastidor | filtro `desgaste 25–45` | nunca em dados | falha em letra essencial | ler em 360 px |
| Volume | número comemorativo | op `volume {distancia 30–90}` | no máximo 3 caracteres | lateral mais viva que a face | a face lê sozinha |
| Letra esticada | título alto em área estreita | `esticar 1.3–2.4` | fontes condensadas | esticar serifa | hastes não ficam finas demais |
| Texto em círculo | selo, data | `curva {raio, ang}` | uma linha | texto longo que se encontra | acentos inteiros |
| Número janela | recorde | foto recortada no texto | número grosso | rosto cortado pela borda | rosto dentro do traço |
| Raios | foco direto | textura `raios {raios 18–28, irregular .3}` | não somar com partículas | centro fora do foco | os raios apontam para o foco |
| Mapa de calor | dado de posição real | textura `calor {pontos}` | exige dado real | inventar pontos | legenda e fonte na peça |
| Clarear e escurecer | guiar o olhar | ferramentas do editor ou curva com máscara de pincel | não mudar traços do rosto | manchas | apagar a camada e comparar |
| Separar frequências | corrigir fundo e tecido | op `separar-frequencias {raio 6}` | não é para refazer pele de atleta | textura borrada | recompõe igual ao original |
| Reduzir ruído | foto noturna | filtro `reduzir-ruido 10–20` antes da nitidez | perde grama e malha | rosto de plástico | ver trama da camisa a 100% |
