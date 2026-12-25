---
name: estudio-aprendizado
description: Registra aprovações, rejeições, correções e preferências do usuário no estúdio e transforma isso em princípios e melhorias das skills.
---

# Sistema de aprendizado

Dono de `estudio/aprendizado/`. É memória em arquivo, consultada a cada trabalho. Não é treino do modelo, e isso deve ser dito com clareza se perguntarem.

**Depois de cada retorno do usuário:**

```bash
node estudio/cli.mjs aprender aprovada|rejeitada|correcao|preferencia|referencia --projeto X --contexto "..." --motivo "..." --principio "..." --escopo goat|geral|usuario
```

- **motivo** usa as palavras do usuário. **principio** é o que muda da próxima vez.
- Separe: gosto da pessoa (`usuario`), regra da marca (`goat`), princípio geral (`geral`).
- Uma aprovação não vira molde. Registre o porquê, não o layout.
- Dois registros iguais ou uma correção direta: altere a skill dona, com mudança pequena.
- Conflito: vale o pedido mais recente do usuário.

**Antes de cada trabalho:** `node estudio/cli.mjs aprendizados "<tema>"`.
