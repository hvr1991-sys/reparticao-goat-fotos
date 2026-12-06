# Identidade GOAT para vídeo: tarjas, moscas, fonte e regras

Pacote para outra conversa do Claude produzir vídeos no padrão do **Canal GOAT**. Tudo aqui é medido no
quadro vertical **1080 × 1920** (Reels/TikTok/Shorts, 9:16). `exemplos.jpg` mostra os 4 modelos de tarja montados.

## Identidade

| Item | Valor |
|---|---|
| Amarelo GOAT | `#FFD318` |
| Preto GOAT | `#0b0b0b` |
| Branco | `#FFFFFF` |
| Fonte | **Barlow Condensed** (`fontes/`: Bold 700 para tudo que é texto na tela; SemiBold de apoio) |
| Grafia | Sempre "Canal GOAT" |

## Fonte

- Arquivos: `fontes/BarlowCondensed-Bold.ttf` e `fontes/BarlowCondensed-SemiBold.ttf` (licença SIL Open Font, livre).
- Textos da tarja e legendas: **Bold (700), em CAIXA ALTA**, centralizados.
- Sombra leve no texto da tarja: preta 45%, desfoque = 12% do tamanho, deslocada para baixo 4% do tamanho.

## Tarjas (`tarjas/`)

PNG transparentes. A tarja aparece **seca** (sem animação de entrada) no segundo pedido. Quando tem duração,
**sai deslizando para a esquerda em 0,3 s com um whoosh**. Sem duração, fica parada até o fim.
Duração padrão: 6 s, começando em 0 s.

Posição padrão = canto superior esquerdo do PNG no quadro 1080×1920 (tamanho 100%, sem escala).
Os textos são posicionados pelo **centro** de cada linha, em relação a esse canto:

| Modelo | Arquivo (largura×altura) | Canto da tarja (x, y) | Texto principal: centro (x, y), tamanho | Crédito / 2ª linha: centro (x, y), tamanho |
|---|---|---|---|---|
| Aspas | `aspas.png` (744×296) | 167, 1199 | 381, 136 · 82 px · branco | 381, 231 · 36 px · amarelo |
| Simples | `simples.png` (744×231) | 167, 1227 | 373, 118 · 82 px · branco | 373, 196 · 36 px · amarelo |
| Tela dividida | `dividida.png` (1080×294) | 0, 878 | 555, 139 · 82 px · branco | 555, 202 · 38 px · amarelo |
| Dividida sem aspas | `dividida-sem.png` (1080×230) | 0, 906 | 555, 111 · 82 px · branco | 555, 174 · 38 px · amarelo |

- Texto principal: a frase forte (ex.: "QUERO CONTINUAR AQUI EM 2027!"), pode quebrar em 2 linhas
  (entrelinha = 0,98 × tamanho). Crédito: quem falou / contexto (ex.: "CORINTHIANS SOBRE A SÉRIE A DE 2027").
- Se o texto não couber, diminua o tamanho da fonte; nunca deixe passar da tarja.
- Ao escalar a tarja, escale junto as posições e os tamanhos dos textos.
- **Tela dividida**: vídeo em cima, foto embaixo. A emenda entre os dois fica **escondida no meio da altura
  da tarja** (y do corte = y da tarja + metade da altura dela). Nesse modelo a tarja fica do primeiro ao último quadro.

## Moscas / logos (`moscas/`)

| Arquivo | Uso |
|---|---|
| `mosca-goat.png` (branco, 300×183) | Mosca padrão do canal |
| `mosca-goat-unifor.png` (300×302) | Conteúdo em parceria com a Unifor |
| `logo-amarelo.png` (911×555) | Mosca amarela (opção "amarelo" do painel) |
| `logo-branco.png`, `logo-preto.png`, `escudo-cor.png` | Outras versões da marca (artes e aberturas; não são mosca padrão) |

- Posição padrão: canto superior esquerdo em **x 874, y 150**, com **150 px de largura** (altura proporcional).
  Isso deixa a mosca no canto superior direito, fora da área dos botões das redes.
- Fica **o vídeo inteiro**, acima de tudo (inclusive da tarja e da legenda).
- Se o vídeo original já tiver o logo GOAT no canto, não coloque outro por cima.

## Legendas

- Palavra a palavra, em **CAIXA ALTA**, Barlow Condensed Bold, **64 px**, centralizadas na horizontal.
- Cor base **branca** e a palavra que está sendo falada em **amarelo** `#FFD318` (se a base for amarela, o destaque é branco).
  O destaque acompanha exatamente a palavra dita (transcrição com tempos por palavra).
- Contorno preto `#0b0b0b` de 4 px e sombra leve.
- Até **3 palavras** por vez, numa linha só (no máximo 900 px de largura). Troca de grupo em pausa > 0,6 s ou em pontuação.
- Nunca duas legendas na tela: cada uma some quando a próxima entra.
- Altura padrão: centro em **y 1090** (logo abaixo do queixo do apresentador). Na tela dividida: y 780, base amarela.
- A legenda **nunca encosta na tarja**: se cair na faixa da tarja (± 10 px), pula para cima ou para baixo dela,
  para o lado mais perto.

## Vídeo e som

- Saída: MP4 H.264, 1080×1920, até 45 MB, áudio normalizado em **−14 LUFS**.
- Vídeo de iPhone em HDR: converter para SDR BT.709 antes de editar.
- Vídeo deitado (16:9): recortar a janela vertical; se houver movimento de câmera pedido, o recorte acompanha.
- Transições limpas: corte seco, cortina ou íris com borda definida, nunca fade mostrando o vídeo por baixo.
- Efeito sonoro em todo movimento na tela; cada efeito com fade de entrada e saída (sem corte seco no fim, que estala).
  Não usar "pop".
- Música só com licença segura (Kevin MacLeod, CC BY 4.0, exige crédito na descrição).

## Área segura

Nada importante nos **250 px de cima** e nos **340 px de baixo**, e deixe ~150 px livres à direita
(botões de curtir/comentar das redes).
