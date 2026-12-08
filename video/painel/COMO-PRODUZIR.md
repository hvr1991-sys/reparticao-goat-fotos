> Versão antiga (página do Claude, exige login). A versão em uso é `video/painel-publico/`.

# Painel "Produção GOAT": como atender um pedido

Página: https://claude.ai/artifact/1M2pUAbyKQRNMG9b7xJWHn (slug `02cbfefc-8f70-4d28-867b-dfd72549d139`).
Fonte da página: `video/painel/index.html` (republicar com publish_files se mudar).

O botão "Produzir com Claude" grava `pedidos/<id>` no banco e manda um comentário
"Produzir pedido <id>" que acorda a sessão do Claude.

1. Ler o pedido: `db_get pedidos/<id>` → titulo, briefing, roteiro, bruto[], apoio[], referencias[], formato, comLegenda, semLegenda.
2. Marcar início: `db_write update pedidos/<id> {status:"producao", notas:"…"}` (com ifVersion).
3. Baixar material: links do Drive com `gdown`/curl; arquivos enviados pela página são `asset` → `read_asset`.
4. Ler cada referência em `referencias/<id>` (notas dizem o projeto modelo em `video/projetos/`).
5. Produzir seguindo as regras do CLAUDE.md (HyperFrames, −14 LUFS etc.).
6. Entregar: vídeo completo no chat (SendUserFile); prévia ≤ 20 MB → `upload_asset` e
   `update pedidos/<id> {status:"pronto", preview:"<opaque_id>", notas:"…"}`.
   Se travar: `status:"erro"` com a pergunta em `notas`.
7. Responder o comentário com reply_comment e resolver o thread.
