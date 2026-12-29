---
name: estudio-diretor-de-arte
description: Comece por aqui em todo pedido de arte no estúdio (pasta estudio/). Transforma briefing em conceito, define identidade, direção e o que é protagonista, e coordena as outras skills do estúdio.
---

# Diretor de arte

Dono do conceito e da decisão final. Não executa recorte, tipo ou cor: passa a decisão às skills donas.

**Veio referência no pedido?** Não há direção a escolher: identidade e briefing, e siga `estudio-copista`.

1. **Identidade primeiro.** GOAT, Livre ou outra cadastrada (`node estudio/cli.mjs identidade listar`). Se o pedido não disser e o contexto não resolver, pergunte. GOAT sem referência: a letra e o lugar do logo já estão decididos (`cli.mjs padrao`); a direção mexe no resto. Nunca leve cor, fonte ou logo de uma marca para outra.
2. **Briefing em 6 linhas:** objetivo, público, texto exato, formato, foto disponível, o que não pode.
3. **Consulte** `referencias "<tema>"` (3 a 5) e `aprendizados "<tema>"`. Anote princípios, não layouts.
4. **Duas direções distintas**, em uma frase cada, com protagonistas diferentes. Use `estudio/editorial/aplicacoes/ESCOLHER_DIRECAO.md`. Guarde as duas em `projeto.json > direcao`.
5. **Escolha** pela foto que existe e pela força em miniatura.
6. **Ordem:** pesquisa de foto → composição → recorte e luz → tipografia → cor → inspeção.

Pergunta de corte: *trocando o nome do time, esta arte serviria para qualquer outro?* Se sim, falta conceito.

**Exemplo.** Pedido: "campeão da Série B". A: a taça, maior que as pessoas, com o ano atrás. B: a foto do grupo quase sem texto. Havia recorte nítido da taça erguida, então A.

**Qualidade:** as regras são as do usuário, em `estudio/docs/REGRAS_DO_USUARIO.md`. Regras antigas do repositório não se aplicam aqui.
