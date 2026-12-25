# Como usar o estúdio

## No navegador
1. Escolha a identidade: **Canal GOAT**, **Livre** ou **+ Adicionar ID visual** (nome, cores, fontes, logos, palavras proibidas).
2. Escolha formato e ponto de partida, ou abra PSD, imagem ou projeto `.estudio`.
3. Coloque a foto. Em **Biblioteca > Direção visual**, aplique um tratamento. Ele entra como camadas ajustáveis.
4. **Ajustes** muda a camada selecionada. **Comandos** aceita ordens curtas, como `escurecer base, mais contraste, estilo noite de decisão`.
5. **Inspecionar** aponta margem, contraste, foto ampliada e regra de marca.
6. **Exportar**: PNG, JPG, WebP, PSD em camadas ou projeto.

Tudo fica no seu navegador: nada é enviado a servidor. Outro aparelho não vê o projeto; leve o arquivo `.estudio`. Limpar os dados do site apaga o que não foi baixado. Não há IA dentro do site: pedidos abertos são feitos ao Claude, nesta pasta.

Atalhos: V mover, H mão, T texto, U retângulo, B pincel, L laço, W varinha, I conta-gotas. Ctrl+Z desfaz, Ctrl+Shift+Z refaz, Ctrl+J duplica, Ctrl+G agrupa, Ctrl+0 enquadra, setas movem (Shift: 10 px), Alt desliga o encaixe.

## Pelo agente
`node cli.mjs ajuda`. Um projeto é uma pasta com `projeto.json`.

**Camadas:** `imagem`, `texto`, `forma`, `cor`, `degrade`, `textura`, `ajuste`, `grupo`. Comuns a todas: `nome, x, y, w, h, rot, inclinar, quad, opac, mescla, recortar, mascara, filtros, efeitos, travada, visivel`. A lista vai do fundo para a frente.

**Operações:** adicionar, alterar, apagar, duplicar, ordenar, agrupar, desagrupar, mover, escalar, alinhar, distribuir, mascarar, recortar, sombra-projetada, sombra-contato, reflexo, separar-frequencias, papel-rasgado, volume, pincelada, estilo, documento.

**Máscaras:** degrade, radial, pincel, poligono, ret, elipse, imagem, textura, rasgo; somam, subtraem ou multiplicam.

**Texto:** `*destaque*`, `ajustar`, `esticar`, `curva {raio, ang, dentro}`, `contorno`, `distorcao`.

**Texturas:** grao, nuvens, linhas, pontos, riscos, feixes, particulas, raios, respingos, papel, listras, relevo, calor.

**Filtros:** desfoque, desfoque-movimento, desfoque-zoom, nitidez, claridade, reduzir-ruido, alta-frequencia, granulado, pixelizar, meio-tom, gravura, aberracao, papel-rasgado, borda-rasgada, desgaste, pincel-seco, deslocar, volume.

## Demonstrações
`node demos/gerar.mjs` refaz as peças de prova em `projetos/`. São teste do motor: o jogo já passou, a feira do livro é fictícia e as fotos têm licença não confirmada. Não publique.
