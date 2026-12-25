# Repartição GOAT

## Vídeos (agente de edição)

Pedidos chegam pelo painel público "Produção GOAT" (Vercel + Neon + Cloudflare R2; mudança em `video/painel-publico/banco/MUDANCA.md`): ver `video/painel-publico/COMO-PRODUZIR.md`.

O EDITA AÍ é o editor pessoal do dono, no mesmo código (`video/painel-publico/edita/` + `api/edita.ts`): pedidos de lá (api `/api/edita`) seguem a
seção "EDITA AÍ" do `COMO-PRODUZIR.md`, sem a identidade GOAT abaixo e sem gravar nada no repositório, que é público.

**Antes de editar, leia `video/MEMORIA.md`** (gosto do dono, estilos aprovados, receitas e checklist; acrescente o que aprender). Ferramentas e plugins: ver `video/README.md`. Projeto de referência de estilo aprovado: `video/projetos/alcides-film/` (HyperFrames, 9:16).

**Quando o pedido tem referência, ela manda no estilo** (legenda, gancho, transições, câmera, recorte, ritmo): decupar com
`python3 video/tools/decupar_ref.py`, aplicar toda a "assinatura do estilo" e comparar lado a lado antes de entregar
(passo a passo em `video/painel-publico/COMO-PRODUZIR.md`, passo 2). As regras abaixo são o padrão SEM referência; com
referência continuam valendo só identidade (cores/logo), som e efeitos sonoros, transições sem vídeo bruto aparecendo e HDR.

Regras do canal para toda edição de vídeo:

- **Recorte do apresentador só nos trechos de gancho**, nunca no vídeo inteiro: `python3 video/tools/recorte_ganchos.py assets/presenter.mp4 a-b c-d ...` (rodar dentro do projeto HyperFrames). Ela também mede o topo da cabeça e diz o zoom máximo para a palavra caber inteira acima dela.
- **Ganchos sobre o apresentador**: uma única palavra por momento, grande e impactante, sempre inteira acima da cabeça e sem cobrir o rosto (camada atrás do recorte). Entrada batendo + clarão curto + tremor de câmera + som de impacto.
- **Legendas**: palavra a palavra, posicionadas logo abaixo do queixo; o destaque amarelo segue exatamente a palavra que está sendo dita (transcrever com `--modelo medium` para tempos precisos).
- **Transições limpas**: nada de fade mostrando o vídeo bruto por baixo; usar corte seco, cortina ou íris com borda definida.
- **Som**: trilha leve sob a voz e efeito sonoro em todo movimento com causa na tela; normalizar o final em −14 LUFS.
- **Efeitos sonoros**: usar primeiro o banco do dono em `video/sfx/` (581 efeitos, licença liberada; catálogo `video/sfx-catalogo.tsv`).
- **Efeito sonoro nunca é cortado no meio**: preparar cada um já no tamanho usado, com fade de entrada e saída (WAV em `assets/sfx-limpo/`); corte seco no fim do som estala. Não usar "pop" (soa como estouro de alto-falante no celular).
- **Música** só com licença segura; Kevin MacLeod (CC BY 4.0) exige o crédito na descrição do post.
- Vídeo de iPhone vem em HDR (HLG): converter para SDR BT.709 antes de editar.
- Identidade GOAT: amarelo `#FFD318`, preto `#0b0b0b`, Barlow Condensed, logo em `kit/artes-goat/img/`.
