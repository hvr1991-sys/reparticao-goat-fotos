---
name: estilo-vidro
description: Sistema visual "vidro + minimalismo" do editor Edita Aí (painéis de vidro fosco escuros, cantos curvos, uma única cor de destaque, sem cara de IA). Usar ao desenhar, refazer ou polir a interface de um editor de vídeo, painel ou app interno, e nos vídeos de divulgação que mostram essa interface.
---

# Estilo vidro (layout aprovado do Edita Aí)

Referência funcionando: `referencia/prototipo.html` (abre direto no navegador, com os arquivos de `referencia/assets/`). Capturas: `referencia/capturas-telas.jpg`.

## Tokens
| Token | Valor |
|---|---|
| Fundo | `#0b0b0d` + imagem do próprio conteúdo desfocada (`blur(70px) saturate(1.3) brightness(.35)`) e um brilho radial da cor de destaque a 12% |
| Painel de vidro | `background: rgba(255,255,255,.055)`; `backdrop-filter: blur(28px) saturate(1.4)`; borda `1px rgba(255,255,255,.09)`; raio `20px` |
| Vidro de destaque (item ativo, botão secundário) | `rgba(255,255,255,.09)` |
| Texto | `#f1efeb`; secundário `#a19fa6`; terciário `#6f6d74` |
| Destaque (uma só cor) | Edita Aí: `#FF5B2E`. **Canal GOAT: use o amarelo `#FFD318`** (skill `canal-goat-artes`) e texto escuro `#08080A` sobre ele |
| Sucesso / alerta | `#7fd39b` / `#f29b8f` |
| Tipografia | Inter 400–700 (900 só no logo). Legendas e ganchos de vídeo: Barlow Condensed 700 |
| Raios | 20 painel, 14 campos e cartões, 999 botões e pílulas |
| Espaços | múltiplos de 4 (gap 12 entre painéis, padding 20–26) |

## Regras de composição
- Uma ilha de vidro por função (barra lateral, palco, painel do agente, linha do tempo); nada de cartão dentro de cartão.
- O vídeo/imagem é o maior elemento da tela; a interface envolve, não compete.
- Botão principal = pílula sólida na cor de destaque, verbo que diz a consequência ("Mandar para o agente", "Exportar MP4"). Um só por área.
- Sem rótulos-sobrancelha, sem gradientes roxos, sem glow neon, sem ícones enfeitando texto, sem selos redundantes.
- Linha do tempo: pistas com raio 9–14, blocos translúcidos coloridos por tipo (legenda amarela 16%, gancho destaque 20%, b-roll verde 16%), agulha na cor de destaque.
- Celular/prévia 9:16 com raio 22 e sombra `0 30px 70px rgba(0,0,0,.45)`.
- Mobile: barra lateral vira barra inferior de vidro; painéis empilham.
- Movimento: entradas curtas (0,3–0,45 s, curva expo-out), respeitar `prefers-reduced-motion`.

## Aplicar num editor que já existe
0. **Somar, não trocar**: o estilo entra por cima do que já funciona. Não remova telas, funções, cores ou fontes da marca; acrescente as variáveis e classes novas e aplique tela por tela, só com aprovação.
1. Não refaça a lógica: mexa só na camada visual (CSS/tokens e a disposição dos painéis).
2. Crie as variáveis CSS acima no `:root` e uma classe `.glass`; aplique nos contêineres existentes.
3. Troque a cor de destaque pela da marca (GOAT = `#FFD318`).
4. Mostre um mockup das telas principais para aprovação antes de aplicar (preferência do Hugo).
5. Confira em 1440×900 e 390×844 e passe a skill `impeccable` (critique/polish) no fim.
