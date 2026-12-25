// Porta TEMPORÁRIA da mudança Supabase → Neon + R2 (só vai ao ar com IMPORTAR=1 bash publicar.sh; exige IMPORTA_CHAVE na Vercel).
// preparar: cria tabelas, bucket e liberação de envio pelo navegador. importar: recebe linhas mandadas pelo próprio banco antigo (pg_net).
import { readFileSync } from "node:fs";
import { timingSafeEqual } from "node:crypto";
import { Pool } from "@neondatabase/serverless";
import { BASE, q, r2 } from "./_sb.js";
const TABELAS = ["goat_usuarios", "goat_referencias", "goat_pedidos", "goat_licoes", "goat_previas", "goat_push_subs", "rg_secrets"];
export async function POST(req: Request) {
  const b = await req.json().catch(() => ({})), a = Buffer.from(String(b.chave ?? "")), c = Buffer.from(process.env.IMPORTA_CHAVE ?? "");
  if (c.length < 32 || a.length !== c.length || !timingSafeEqual(a, c)) return Response.json({ erro: "Não autorizado." }, { status: 403 });
  try {
    if (b.acao === "preparar") {
      const pool = new Pool({ connectionString: process.env.DATABASE_URL });
      try { await pool.query(readFileSync("banco/esquema.sql", "utf8")); } finally { await pool.end(); }
      const criar = await r2().fetch(BASE(), { method: "PUT" });
      if (!criar.ok && criar.status !== 409) throw new Error(`criar bucket: ${criar.status} ${(await criar.text()).slice(0, 300)}`);
      const cors = await r2().fetch(BASE() + "?cors", { method: "PUT", headers: { "Content-Type": "application/xml" }, body: "<CORSConfiguration><CORSRule><AllowedOrigin>https://producao-goat.vercel.app</AllowedOrigin><AllowedMethod>GET</AllowedMethod><AllowedMethod>HEAD</AllowedMethod><AllowedMethod>PUT</AllowedMethod><AllowedHeader>*</AllowedHeader><ExposeHeader>Content-Length</ExposeHeader><ExposeHeader>Content-Range</ExposeHeader><ExposeHeader>ETag</ExposeHeader><MaxAgeSeconds>86400</MaxAgeSeconds></CORSRule></CORSConfiguration>" });
      if (!cors.ok) throw new Error(`cors: ${cors.status} ${(await cors.text()).slice(0, 300)}`);
    }
    if (b.acao === "importar") {
      if (!TABELAS.includes(b.tabela) || !Array.isArray(b.linhas)) throw new Error("tabela ou linhas inválidas");
      await q(`insert into ${b.tabela} select * from jsonb_populate_recordset(null::${b.tabela}, $1::jsonb) on conflict do nothing`, [JSON.stringify(b.linhas)]);
    }
    return Response.json(Object.fromEntries(await Promise.all(TABELAS.map(async (t) => [t, (await q(`select count(*)::int n from ${t}`, []))[0].n]))));
  } catch (e) { return Response.json({ erro: (e as Error).message }, { status: 500 }); }
}
