# Mudança do Supabase para Neon + Cloudflare R2

Motivo: em 24/12/2026 o plano grátis do Supabase estourou os 5 GB de transferência; o bloqueio só cai em 20/01/2027.
**Feita em 25/12/2026** (passos 1 a 5): 8 usuários, 189 referências, 133 pedidos e 84 lições conferidos por assinatura; login, envio pelo
navegador e rotina testados no ar. Já copiados: vídeos das 2 referências, Giro de Natal v1 (com prévia e capa) e capa da Retrô.
**Falta (só depois de 20/01/2027):** Giro de Natal v2 e Retrô v1 a v3 (com prévias), do bucket antigo `goat-video` para o mesmo caminho no R2.

1. Dono, na Vercel (projeto `producao-goat`): Storage → Neon (cria `DATABASE_URL`) e, em Environment Variables (Production),
   `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` (token do R2 "Admin Read & Write") e `CLAUDE_ROUTINE_TOKEN`
   (token novo da rotina "Produção GOAT: pedido do painel"). Nunca no chat.
2. Claude: gerar e gravar `GOAT_SEGREDO` e `IMPORTA_CHAVE` pela API da Vercel (aleatórios, sem mostrar), `IMPORTAR=1 bash publicar.sh`.
3. Liberar no ambiente os endereços `producao-goat.vercel.app` e `<conta>.r2.cloudflarestorage.com`.
4. `POST /api/importar {chave, acao:"preparar"}`; depois o banco antigo manda as próprias linhas (SQL pelo conector, os dados não passam pelo chat),
   nesta ordem: usuarios, referencias, pedidos, licoes, previas, push_subs, rg_secrets (só `vapid_%`):
   `select net.http_post(url := 'https://producao-goat.vercel.app/api/importar', body := jsonb_build_object('chave', '…', 'acao', 'importar', 'tabela', 'goat_pedidos', 'linhas', (select jsonb_agg(to_jsonb(t)) from goat_pedidos t)), timeout_milliseconds := 60000);`
   Em `goat_referencias`, trocar no `link` `https://llmigqclpddpzcvpeufi.supabase.co/functions/v1/goat-ref/` por `https://producao-goat.vercel.app/goat-ref/`.
   Conferir as contagens (resposta em `net._http_response`) com o banco antigo.
5. `bash publicar.sh` (sem a porta), apagar `IMPORTA_CHAVE`, conferir login, envio de arquivo, pedido e aviso; limpar `net._http_response`.
6. Arquivos: 2 pedidos ativos (Giro de Natal e Retrô) e 2 vídeos de referência só saem do Supabase depois de 20/01, ou reenviar cópias.
   Até lá o painel mostra o pedido sem o vídeo. Depois disso, apagar `supabase/` daqui.
