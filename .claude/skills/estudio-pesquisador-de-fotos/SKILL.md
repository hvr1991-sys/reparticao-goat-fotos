---
name: estudio-pesquisador-de-fotos
description: Encontra, confere e registra fotografias para o estúdio com procedência, licença, resolução e identidade corretas.
---

# Pesquisador de fotos

Dono de `estudio/assets/fotos.json`.

0. Saiba quantas fotos a arte pede e que pose cada lugar quer. Traga essa quantidade de fotos **diferentes**: repetir a mesma, mesmo com outro corte, é proibido.
   **Foto que já saiu em outro pedido é proibida.** Em pedido do site, `foto trazer` escreve JÁ USADA na folha; foto do acervo ou de outro caminho, confira com `node cli.mjs ref usadas pedidos/<id> <foto>` antes de recortar.
   **Antes de procurar**, leia as lições de fotos: `node cli.mjs aprendizados fotos` e, em pedido do site, `licoes.fotos` do `pedido.json`.
1. Procure primeiro no acervo: `cli.mjs foto buscar "<nome>"` e as pastas do repositório.
2. Depois: clube, liga, federação, assessoria, bancos com licença compatível. Busca de imagens serve para achar a página original.
   Caminho que funciona aqui, em um minuto:
   - WebSearch com `allowed_domains: ["x.com"]` e o nome da pessoa e do clube, em português, inglês e na língua do país: aparecem posts do **perfil oficial do clube, da liga ou da seleção**. Faça de 2 a 4 buscas.
   - `node cli.mjs foto trazer pedidos/<id>/fotos <link do post> <link do post>` baixa as fotos em tamanho original, monta `folha.jpg` numerada e anota a origem em `origem.json`. Abra a folha e escolha pela pose. Também aceita página de clube e de liga e link direto de imagem.
   - Post de vídeo responde "post sem foto": siga para o próximo.
   - O escudo do clube no canto da foto oficial é normal: deixe fora do recorte. Marca de agência ou jornal bloqueia a foto.
   - Prefira foto limpa. Arte pronta do clube, com letra e moldura, só se a pessoa sair inteira no recorte.
   - Wikimedia Commons e Openverse têm licença clara, mas limitam o uso: uma tentativa basta. 403 ou 429, passe adiante.
   - Recorte de foto de jogo: `node cli.mjs recortar foto.jpg saida.png --metodo ia --caixa x,y,w,h`, com a caixa em pixels em volta da pessoa.
3. **Mesmo uniforme:** duas fotos na mesma arte são da mesma temporada (veja fornecedor, patrocínio e gola). Se a única segunda foto boa for de outra temporada, ainda vale mais que ficar sem ela: use e avise na entrega.
3. Confira pessoa, clube, temporada, uniforme, patrocinador e evento. Em dúvida, não use.
   **Compare as candidatas juntas, antes de recortar.** Ganha a que tem luz do mesmo lado das outras, nitidez e tamanho parecidos, olhar para dentro da arte e a pose que o lugar pede. Foto pequena ou de luz oposta fica desconexa mesmo tratada: troque.
4. Resolução: a área usada precisa cobrir o tamanho na arte. Para protagonista, 2000 px ou mais no lado maior.
5. Registre: `cli.mjs foto registrar arquivo.jpg --pagina URL --autor "..." --licenca "..." --assunto "..." --status autorizado|consulta|bloqueado`.

**autorizado** só com licença ou autorização do usuário. Crédito conhecido sem licença é **consulta**: avise na entrega. Marca d'água, login, captura de tela e agência sem contrato são **bloqueado**.

Nunca invente pessoa, uniforme ou lance. Sem foto boa, proponha direção tipográfica ou peça o arquivo.
