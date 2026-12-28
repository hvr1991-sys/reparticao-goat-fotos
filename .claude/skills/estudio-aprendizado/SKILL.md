---
name: estudio-aprendizado
description: Registra aprovações, rejeições, correções e preferências do usuário no estúdio e transforma isso em princípios e melhorias das skills.
---

# Sistema de aprendizado

Dono de `estudio/aprendizado/`. É memória em arquivo, consultada a cada trabalho. Não é treino do modelo, e isso deve ser dito com clareza se perguntarem.

**Depois de cada retorno do usuário:**

```bash
node estudio/cli.mjs aprender aprovada|rejeitada|correcao|preferencia|referencia --projeto X --contexto "..." --motivo "..." --principio "..." --tema fotos|ambientacao|composicao|letra|cor|texto|geral --escopo goat|geral|usuario
```

- **motivo** usa as palavras do usuário. **principio** é o que muda da próxima vez.
- Separe: gosto da pessoa (`usuario`), regra da marca (`goat`), princípio geral (`geral`).
- Uma aprovação não vira molde. Registre o porquê, não o layout.
- Dois registros iguais ou uma correção direta: altere a skill dona, com mudança pequena.
- **Todo ajuste numa arte é um retorno**, mesmo dito de passagem. Fotos e ambientação são a prioridade do usuário (28/12/2026): nelas, descubra a causa e diga o que conferir da próxima vez.
- Lição que já existia e falhou não se repete: vira conferência que barra a entrega, ou fica mais específica.
- Os registros com tema chegam sozinhos aos pedidos do site, junto com as lições de lá (`ferramentas/pedido.mjs baixar`).
- Conflito: vale o pedido mais recente do usuário.

**Antes de cada trabalho:** `node estudio/cli.mjs aprendizados "<tema>"`.
