# Como usar o estúdio

## Pedir por escrito (tela principal)
https://designer-goat.vercel.app
1. Entre com o seu acesso. Quem pede acesso espera a liberação de quem administra (menu com o seu nome > **Pessoas com acesso** > **Liberar**). Ali também dá para **Criar acesso** já liberado e copiar os dados para mandar.
2. Escreva **o que você quer criar**, junte fotos, escolha identidade (GOAT, Livre ou a sua), formatos e, se quiser, um estilo.
3. **Criar arte** chama o Claude, que produz numa sessão própria e entrega no site. Dá para fechar a página.
4. Peça mudanças escrevendo. Cada mudança vira uma versão, e o que serve para as próximas artes vira lição.
5. **Baixar PNG**, **PSD em camadas** ou **Editar à mão**. O ajuste manual volta como versão nova com **Salvar na arte**, e o Claude parte dela.

**Use modelos prontos para montar:** os 33 modelos do gerador Artes GOAT, montados por você, sem o Claude. Fica em `app/modelos/`; miniaturas e `lista.json` saem do próprio gerador.

### Por trás
- `servidor/api/`: função da Vercel, banco Neon e depósito privado Vercel Blob, só deste site e no plano grátis. Limites do código: 700 MB, 40 MB por arquivo, 40 pedidos por pessoa ao dia.
- Chamar o Claude: com `DG_ROTINA_TOKEN` na Vercel, o site aciona direto a rotina "Designer GOAT: pedido do site". É a única ligação: nenhum outro site participa.
- Lado do Claude: `docs/COMO-PRODUZIR.md` e `ferramentas/pedido.mjs`.
- Publicar: `npm run build && VERCEL_TEAM=… node ferramentas/publicar.mjs`. Testar: `DG_SESSAO=… node testes/servidor.mjs`.
- O repositório é público: pedidos, fotos enviadas e chaves nunca entram nele.

## Editor manual
Para ajustar à mão. Abre pela arte ou em `/editor.html`.

1. Escolha a identidade: **Canal GOAT**, **Livre** ou **+ Adicionar ID visual** (nome, cores, fontes, logos, palavras proibidas).
2. Escolha formato e ponto de partida, ou abra PSD, imagem ou projeto `.estudio`.
3. Coloque a foto. Em **Biblioteca > Direção visual**, aplique um tratamento. Ele entra como camadas ajustáveis.
4. **Ajustes** muda a camada selecionada. **Comandos** aceita ordens curtas, como `escurecer base, mais contraste, estilo noite de decisão`.
5. **Inspecionar** aponta margem, contraste, foto ampliada e regra de marca.
6. **Exportar**: PNG, JPG, WebP, PSD em camadas ou projeto.

Aberto sozinho, tudo fica no seu navegador: leve o arquivo `.estudio` para outro aparelho, e limpar os dados do site apaga o que não foi baixado. Aberto por uma arte do site, **Salvar na arte** envia a versão.

Atalhos: V mover, H mão, T texto, U retângulo, B pincel, L laço, W varinha, I conta-gotas. Ctrl+Z desfaz, Ctrl+Shift+Z refaz, Ctrl+J duplica, Ctrl+G agrupa, Ctrl+0 enquadra, setas movem (Shift: 10 px), Alt desliga o encaixe.

## Pelo agente
`node cli.mjs ajuda`. Um projeto é uma pasta com `projeto.json`.

**Camadas:** `imagem`, `texto`, `forma`, `cor`, `degrade`, `textura`, `ajuste`, `grupo`. Comuns a todas: `nome, x, y, w, h, rot, inclinar, quad, opac, mescla, recortar, mascara, filtros, efeitos, travada, visivel`. A lista vai do fundo para a frente.

**Operações:** adicionar, alterar, apagar, duplicar, ordenar, agrupar, desagrupar, mover, escalar, alinhar, distribuir, mascarar, recortar, sombra-projetada, sombra-contato, reflexo, separar-frequencias, papel-rasgado, tesoura, volume, pincelada, estilo, documento.

**Máscaras:** degrade, radial, pincel, poligono, ret, elipse, imagem, textura, rasgo; somam, subtraem ou multiplicam.

**Texto:** `*destaque*`, `ajustar`, `esticar`, `curva {raio, ang, dentro}`, `contorno`, `distorcao`.

**Texturas:** grao, nuvens, linhas, pontos, riscos, feixes, particulas, raios, respingos, papel, listras, relevo, calor.

**Filtros:** desfoque, desfoque-movimento, desfoque-zoom, nitidez, claridade, reduzir-ruido, alta-frequencia, granulado, pixelizar, meio-tom, gravura, aberracao, papel-rasgado, tesoura, borda-rasgada, desgaste, pincel-seco, deslocar, volume.

**Referência:** `node cli.mjs ref medir|letra|usar|cor|fotos|encaixar|conferir|luz|tratar|conferir-luz|ambiente|repetidas|comparar`. Método na skill `estudio-copista`. O acervo de 212 famílias abertas é baixado do npm na primeira vez para `~/.cache/estudio-fontes`.

### Campos
- **Sinais:** `rot` positivo gira no sentido do relógio; `inclinar` positivo deita a letra para a frente; `ang` de degradê 90 vai de baixo (primeira cor) para cima; `ang` de sombra é de onde vem a luz (90 = de cima). `y` do texto é o topo das maiúsculas da primeira linha.
- **Texto:** `tam, fonte, peso, italico, cor, tracking, entrelinha, alinhar (esquerda|centro|direita), w, ajustar (largura|cabe), tamMin, maxLinhas, esticar, maiusculas, destaque {cor,peso,fonte,escala}, trechos, contorno {cor,larg,vazado}, curva, distorcao {tipo: arco|onda|bandeira|bojo, valor}, decorativo`.
- **`esticar`** alonga a letra na vertical (1.2 = 20% mais alta). Pedaços da mesma palavra levam o mesmo `esticar` e o mesmo `tam`.
- **Forma:** `forma` ret (`raio`), elipse, linha, poligono (`pontos`), caminho (`d`); `preench` cor ou `{estilo: linear|radial, ang, cores: [[0,"#…",alfa],[1,"#…"]]}`; `traco {cor, larg, ponta, tracejado}`.
- **Efeitos** (`efeitos`): `sombra {cor,ang,dist,tam,opac}`, `brilho {cor,tam,opac}`, `traco {cor,tam,posicao: fora|centro|dentro}`, `sombraInterna`, `brilhoInterno`, `sobreporCor`, `sobreporDegrade`. Outro nome não existe e a inspeção acusa.
- **Máscara:** `degrade {de:[x,y], ate:[x,y]}` (visível em `de`, some em `ate`), `radial {cx,cy,raio,dureza,achatar}`, `poligono {pontos}`, `imagem {asset,x,y,w,h}`; `inverter`, `suavizar`; várias em `partes`.
- **Mescla** (`mescla`): normal, multiplicar, tela, sobrepor, luz-suave, luz-forte, escurecer, clarear, subexposicao-cor, superexposicao-cor, superexposicao-linear, diferenca, exclusao, matiz, saturacao, cor, luminosidade.
- **Caminho:** `d` usa as coordenadas da arte; dê `x:0, y:0, w` e `h` da arte.
- **Degradê radial:** use forma quadrada (círculo) com a última parada em alfa 0 por volta de 0.7; em elipse achatada sobra um corte na borda.
- **Camada de textura:** `{"nome":"Poeira","tipo":"textura","textura":"pontos","cor":"#FFFFFF","quantidade":0.3,"mescla":"tela","opac":0.5}`. O nome vai em `textura` e os campos ficam soltos na camada.
- **Texturas** (`textura`; comuns `cor, quantidade, tamanho, semente`): nuvens `corte, esticar` · linhas `ang, larg` · pontos `cx, cy, raio` · riscos `ang` · feixes `cx, cy, ang, abertura, feixes, suavizar` · raios `raios, cx, cy, larg, irregular, vazio` · respingos `cx, cy, raio, massa, achatar` · papel `dobras, amassado, base` · listras `ang, larg, dobras`. `cx, cy, raio` de 0 a 1.

## Demonstrações
`node demos/gerar.mjs` refaz as peças de prova em `projetos/`. São teste do motor: o jogo já passou, a feira do livro é fictícia e as fotos têm licença não confirmada. Não publique.
