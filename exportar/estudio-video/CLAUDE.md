# Estúdio de Vídeo (agente de edição)

Pedidos chegam pelo painel "Estúdio de Vídeo" (Vercel + Supabase): ver `video/painel-publico/COMO-PRODUZIR.md`.

**Antes de editar, leia `video/MEMORIA.md`** (gosto do cliente, estilos aprovados, receitas e checklist; acrescente o que aprender) e, quando o pedido citar estilos, a receita deles em `video/estilos.md`. Ferramentas e plugins: `video/README.md`.

## Identidade da marca (preencha antes do primeiro vídeo)
- Cor de destaque: `#4F8CFF` (troque pela sua; aparece em legendas, letreiros e capas)
- Fundo: `#0b0b0d`
- Fonte de títulos e legendas: Barlow Condensed (incluída, licença OFL)
- Logo/mosca: `marca/` (ver `video/painel-publico/tarjas/LEIA.md` para os arquivos e tamanhos)

## Regras para toda edição de vídeo
- **Recorte do apresentador só nos trechos de gancho**, nunca no vídeo inteiro: `python3 video/tools/recorte_ganchos.py assets/presenter.mp4 a-b c-d ...` (rodar dentro do projeto HyperFrames). A ferramenta mede o topo da cabeça e diz o zoom máximo para a palavra caber inteira acima dela.
- **Ganchos sobre o apresentador**: uma única palavra por momento, grande e impactante, sempre inteira acima da cabeça e sem cobrir o rosto (camada atrás do recorte). Entrada batendo + clarão curto + tremor de câmera + som de impacto.
- **Legendas**: palavra a palavra, logo abaixo do queixo; o destaque na cor da marca segue exatamente a palavra que está sendo dita (transcrever com `--modelo medium` para tempos precisos).
- **Transições limpas**: nada de fade mostrando o vídeo bruto por baixo; usar corte seco, cortina ou íris com borda definida.
- **Som**: trilha leve sob a voz e efeito sonoro em todo movimento com causa na tela; normalizar o final em −14 LUFS.
- **Efeitos sonoros**: usar primeiro o banco próprio em `video/sfx/` (com catálogo `video/sfx-catalogo.tsv`: categoria, nome, segundos), depois as skills `sound-effect` e `better-sfx`.
- **Efeito sonoro nunca é cortado no meio**: preparar cada um já no tamanho usado, com fade de entrada e saída (WAV em `assets/sfx-limpo/`); corte seco no fim do som estala. Não usar "pop" (soa como estouro de alto-falante no celular).
- **Música** só com licença segura; Kevin MacLeod (CC BY 4.0) exige o crédito na descrição do post.
- Vídeo de iPhone vem em HDR (HLG): converter para SDR BT.709 antes de editar.
