// Porta TEMPORÁRIA da mudança Supabase → Neon + R2 (só vai ao ar com IMPORTAR=1 bash publicar.sh; exige IMPORTA_CHAVE na Vercel).
// preparar: cria tabelas, bucket e liberação de envio pelo navegador. importar: recebe linhas mandadas pelo próprio banco antigo (pg_net).
import { readFileSync } from "node:fs";
import { timingSafeEqual } from "node:crypto";
import { Pool } from "@neondatabase/serverless";
import { BASE, bancoUrl, ed, EDITA, GOAT, no, q, r2, sb } from "./_sb.js";
const TABELAS = ["goat_usuarios", "goat_referencias", "goat_pedidos", "goat_licoes", "goat_previas", "goat_push_subs", "rg_secrets"];
export async function POST(req: Request) {
  const b = await req.json().catch(() => ({}));
  return no(b.editor === "edita" ? EDITA : GOAT, () => atender(b));
}
async function atender(b: any) {
  const a = Buffer.from(String(b.chave ?? "")), c = Buffer.from(process.env.IMPORTA_CHAVE ?? "");
  if (c.length < 32 || a.length !== c.length || !timingSafeEqual(a, c)) return Response.json({ erro: "Não autorizado." }, { status: 403 });
  try {
    if (b.acao === "preparar") {
      if (ed().banco) { // banco do EDITA AÍ na mesma conta do Neon
        const tem = await no(GOAT, () => q("select 1 from pg_database where datname = $1", [ed().banco || EDITA.banco]));
        if (!tem.length) { const p0 = new Pool({ connectionString: process.env.DATABASE_URL_UNPOOLED ?? process.env.DATABASE_URL }); try { await p0.query(`create database ${EDITA.banco}`); } finally { await p0.end(); } }
      }
      const pool = new Pool({ connectionString: bancoUrl() });
      try { await pool.query(readFileSync("banco/esquema.sql", "utf8")); } finally { await pool.end(); }
      const criar = await r2().fetch(BASE(), { method: "PUT" });
      if (!criar.ok && criar.status !== 409) throw new Error(`criar bucket: ${criar.status} ${(await criar.text()).slice(0, 300)}`);
      const cors = await r2().fetch(BASE() + "?cors", { method: "PUT", headers: { "Content-Type": "application/xml" }, body: "<CORSConfiguration><CORSRule><AllowedOrigin>" + ed().site.replace(/\/$/, "") + "</AllowedOrigin><AllowedMethod>GET</AllowedMethod><AllowedMethod>HEAD</AllowedMethod><AllowedMethod>PUT</AllowedMethod><AllowedHeader>*</AllowedHeader><ExposeHeader>Content-Length</ExposeHeader><ExposeHeader>Content-Range</ExposeHeader><ExposeHeader>ETag</ExposeHeader><MaxAgeSeconds>86400</MaxAgeSeconds></CORSRule></CORSConfiguration>" });
      if (!cors.ok) throw new Error(`cors: ${cors.status} ${(await cors.text()).slice(0, 300)}`);
    }
    if (b.acao === "importar") {
      if (!TABELAS.includes(b.tabela) || !Array.isArray(b.linhas)) throw new Error("tabela ou linhas inválidas");
      await q(`insert into ${b.tabela} select * from jsonb_populate_recordset(null::${b.tabela}, $1::jsonb) on conflict do nothing`, [JSON.stringify(b.linhas)]);
    }
    if (b.acao === "deGoat") { // EDITA AÍ nasce com o cardápio, as chaves de aviso e a conta do dono (mesma senha); nada de pedidos nem lições
      if (ed().id !== "edita") throw new Error("só no EDITA AÍ");
      const [refs, chaves, dono] = await no(GOAT, () => Promise.all([q("select to_jsonb(r) j from goat_referencias r", []), q("select to_jsonb(s) j from rg_secrets s where name like 'vapid%'", []), q("select to_jsonb(u) j from goat_usuarios u where admin and nome = $1", [String(b.nome)])]));
      if (dono.length !== 1) throw new Error(`administradores com esse nome: ${dono.length}`);
      for (const [t, l] of [["goat_referencias", refs], ["rg_secrets", chaves], ["goat_usuarios", dono]] as const) await q(`insert into ${t} select * from jsonb_populate_recordset(null::${t}, $1::jsonb) on conflict do nothing`, [JSON.stringify(l.map((x) => x.j))]);
    }
    if (b.acao === "conferir") return Response.json({ pedidos: (await q("select md5(string_agg(md5(to_jsonb(p)::text), '' order by id)) h from goat_pedidos p", []))[0].h, licoes: (await q("select md5(string_agg(md5(to_jsonb(p)::text), '' order by id)) h from goat_licoes p", []))[0].h, usuarios: (await q("select md5(string_agg(login || senha_hash, '' order by id)) h from goat_usuarios p where login <> 'teste-migracao@example.com'", []))[0].h, rls: (await q("select count(*)::int n from pg_class where relrowsecurity and relnamespace = 'public'::regnamespace", []))[0].n });
    if (b.acao === "enviar") return Response.json(await sb.storage.from("goat-video").createSignedUploadUrl(String(b.path)));
    if (b.acao === "tirarTeste") { await q("delete from goat_previas where dono in (select id from goat_usuarios where login = 'teste-migracao@example.com')", []); await q("delete from goat_usuarios where login = 'teste-migracao@example.com'", []); }
    return Response.json(Object.fromEntries(await Promise.all(TABELAS.map(async (t) => [t, (await q(`select count(*)::int n from ${t}`, []))[0].n]))));
  } catch (e) { return Response.json({ erro: (e as Error).message, causa: String((e as any).cause?.code ?? (e as any).cause?.message ?? ""), conta: (process.env.R2_ACCOUNT_ID ?? "").replace(/[0-9a-f]{32}/gi, "<id>").replace(/[A-Za-z0-9_-]{20,}/g, "<longo>") }, { status: 500 }); }
}
