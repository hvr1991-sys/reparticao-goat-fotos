# Auditoria dos recursos pedidos (25/12/2026)

| Recurso | Versão lida | Licença | O que faz | Risco | Decisão |
|---|---|---|---|---|---|
| photopea-embedded-editor | ca5069b | README diz MIT, sem arquivo LICENSE | instruções para embutir o Photopea | sem código executável | instalada como skill, com crédito |
| photo-editing-craft | 448f34f | MIT | método e receitas de retoque | cita um programa externo (photocraft-cli) | instalada; o programa não foi instalado |
| claude-photoshop-skill | 9311bb1 | MIT | controla o Photoshop de um computador | exige Photoshop aberto e uma ponte local | não instalada: aqui não há Photoshop |
| canvas-design (Anthropic) | 719bc4d | Apache-2.0, fontes OFL | princípios de composição | nenhum relevante | instalada |
| designskills | a2196ab | MIT | dezenas de skills de design | parte gera imagem com chaves pagas | instaladas só tipografia, layout, cor, crítica, tratamento e cartaz |
| miniPaint | fc921f0 (v5.0.1) | MIT | editor de imagem no navegador | nenhum relevante | baixado sob demanda, como segundo leitor de PSD |
| Photopea | serviço on-line | uso gratuito com anúncios; termos próprios | editor compatível com PSD | página de terceiro dentro da nossa | integrado por janela, com origem conferida e sem credenciais |
| ag-psd 34.2.10 | npm | MIT | grava e lê PSD | 0 vulnerabilidades no `npm audit` | instalado |
| esbuild 0.28.2 | npm | MIT | junta o motor num arquivo | 0 vulnerabilidades | instalado (só desenvolvimento) |
| @imgly/background-removal | npm | licença própria, fora do padrão ("SEE LICENSE") | recorte por IA | condições de uso não claras para este projeto | recusado |

**Por que um motor próprio.** O Photopea só roda na página dele e depende da internet, então não serve de base para o agente. O miniPaint é bom e tem camadas, máscaras, ajustes e PSD, mas a API pública dele só abre e exporta arquivos: não dá para o agente criar e alterar camada por camada de forma validada. O motor próprio roda igual no editor e no agente, com operações validadas, identidades e inspeção. O miniPaint ficou como segundo leitor, para conferir se nossos PSD abrem fora daqui.

O motor não carrega nenhum script de terceiros. A página publicada só pode falar com ela mesma e mostrar o Photopea numa janela isolada (regra CSP no `index.html`).
