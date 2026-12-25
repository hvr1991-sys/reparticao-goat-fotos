# Matriz funcional

Gerada por `node ferramentas/matriz.mjs` com os resultados de `testes/`.
Motor: 37 de 37. Editor: 27 de 27 (publicado). Linha de comando: 11 de 11.

| Função | Motor | Método | Teste realizado | Resultado | Limitações | Alternativa |
|---|---|---|---|---|---|---|
| Camadas, grupos, ordem, opacidade | próprio | camadas | 5 teste(s) | implementada e testada | – | – |
| 25 modos de mesclagem | próprio | mescla | 2 teste(s) | implementada e testada | dissolver usa padrão de pontos próprio | – |
| Máscaras e máscara de recorte | próprio | mascarar, recortar | 3 teste(s) | implementada e testada | – | – |
| Seleção por cor, varinha, laço, luz | próprio | editor e motor | 1 teste(s) | implementada e testada | sem seleção por objeto com IA | contorno à mão |
| Recorte de foto sem fundo | próprio (OpenCV) | cli recortar | 1 teste(s) | parcial | fundo complexo e cabelo pedem contorno à mão; modelo de IA não instalado | enviar PNG já recortado |
| Refino de borda | próprio | borda | 1 teste(s) | implementada e testada | – | – |
| Curvas, níveis, exposição, HSL, balanço, LUT | próprio | camada de ajuste | 1 teste(s) | implementada e testada | – | – |
| Clarear e escurecer local | próprio | curva com máscara de pincel | 1 teste(s) | implementada e testada | – | – |
| Redução de ruído | próprio | filtro | 1 teste(s) | implementada e testada | mais simples que ferramentas com IA | – |
| Separação de frequências | próprio | operação | 1 teste(s) | implementada e testada | – | – |
| Filtros não destrutivos | próprio | filtros | 1 teste(s) | implementada e testada | no PSD vão em pixels, com o original oculto junto | – |
| Sombra, brilho, traço, luz de contorno | próprio | efeitos | 2 teste(s) | implementada e testada | – | – |
| Direções visuais (12) | próprio | estilo | 2 teste(s) | implementada e testada | – | – |
| Papel rasgado, pincelada, volume | próprio | operações | 1 teste(s) | implementada e testada | no PSD vão em pixels, em camada própria | – |
| Texturas procedurais (13) | próprio | camada textura | 1 teste(s) | implementada e testada | – | enviar textura própria |
| Transformar, perspectiva, distorção | próprio | rot, quad, distorcao | 3 teste(s) | implementada e testada | sem malha livre | – |
| Tipografia e fonte própria | próprio | camada texto | 4 teste(s) | implementada e testada | texto em círculo ou distorcido vai em pixels no PSD | – |
| Histórico, desfazer, versões | próprio | histórico | 3 teste(s) | implementada e testada | 80 passos | – |
| Alinhar, distribuir, guias, encaixe | próprio | alinhar, distribuir | 1 teste(s) | implementada e testada | guias fixas: margem, centro e grade | – |
| PNG, JPG, WebP iguais à prévia | próprio | exportar | 1 teste(s) | implementada e testada | cor sRGB de 8 bits; sem CMYK | converter para impressão fora |
| Exportar PSD em camadas | próprio + ag-psd | exportar | 1 teste(s) | implementada e testada | – | – |
| Abrir PSD | próprio + ag-psd | importar | 5 teste(s) | implementada e testada | recursos sem equivalente viram pixels, com aviso | Photopea |
| Objeto inteligente | próprio | imagem ligada ao original | 2 teste(s) | implementada e testada | só imagens; sem documento dentro de documento | – |
| Identidades GOAT, Livre e novas | próprio | identidade | 4 teste(s) | implementada e testada | no site, ficam no navegador | – |
| Editor no computador e celular | próprio | site | 2 teste(s) | implementada e testada | – | – |
| Comandos escritos | próprio | aba Comandos | 1 teste(s) | implementada e testada | só a lista de comandos; não é IA | pedir ao Claude |
| Agente por linha de comando | próprio | cli.mjs | 11 teste(s) | implementada e testada | – | – |
| Catálogo de 35 referências | próprio | cli referencias | 1 teste(s) | implementada e testada | análise feita em miniaturas | – |
| PSD aberto no miniPaint | miniPaint | testes/minipaint.mjs | 10 arquivos | 9 de 10 iguais | texto abre como imagem lá; camada recortada dentro de grupo é desenhada de outro jeito | Photoshop, Photopea |
| Photopea na janela do editor | Photopea | enviar e trazer PSD | enviar arte, alterar no Photopea e trazer de volta | implementada e testada | 5 de 5 textos voltaram editáveis; o fundo volta como camada; serviço externo com anúncios | baixar o PSD |
| PSD aberto no Adobe Photoshop | – | – | não há Photoshop aqui | pendente | validado por releitura própria e miniPaint | – |
| Controle do Photoshop pelo agente | claude-photoshop-skill | – | – | indisponível | exige Photoshop instalado e ponte local | motor próprio |
| Acesso, isolamento e envio de arquivos do site | Vercel, Neon, Blob | testes/servidor.mjs | 24 verificações | implementada e testada | – | – |
