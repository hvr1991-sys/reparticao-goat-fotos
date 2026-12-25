// Teste da API com banco em memória (PGlite) e R2 de mentira (fetch trocado). Uso, fora do repositório:
//   npm i @electric-sql/pglite @neondatabase/serverless aws4fetch web-push esbuild
//   echo "export * from '<painel>/api/goat-video.ts'; export { POST as EDITA_POST } from '<painel>/api/edita.ts'; export { usarBanco } from '<painel>/api/_sb.ts'" > entrada.ts
//   npx esbuild entrada.ts --bundle --platform=node --format=esm --packages=external --outfile=api.mjs
//   node teste-api.mjs <painel>/banco/esquema.sql   (com este arquivo copiado ao lado do api.mjs)
import assert from "node:assert"; import { readFileSync } from "node:fs";
import { PGlite } from "@electric-sql/pglite"; import { pgcrypto } from "@electric-sql/pglite/contrib/pgcrypto";
Object.assign(process.env, { R2_ACCOUNT_ID: "conta", R2_ACCESS_KEY_ID: "a", R2_SECRET_ACCESS_KEY: "b", GOAT_SEGREDO: "s", CLAUDE_ROUTINE_TOKEN: "t" });
const objs = new Map(), rotinas = [], baldes = []; // path -> {tam, em}
globalThis.fetch = async (a, b) => {
  const r = new Request(a, b), u = new URL(r.url), p = decodeURIComponent(u.pathname).replace(/^\/(goat-video|edita-ai)/, "").replace(/^\//, "");
  if (u.hostname.endsWith("r2.cloudflarestorage.com")) baldes.push(u.pathname.split("/")[1]);
  if (u.hostname === "api.anthropic.com") { rotinas.push((await r.json()).text); return Response.json({ claude_code_session_url: "https://x/s" }); }
  if (u.hostname !== "conta.r2.cloudflarestorage.com") throw new Error("rede: " + u.hostname);
  if (r.method === "GET" && u.searchParams.has("list-type")) return new Response("<L>" + [...objs].filter(([k]) => k.startsWith(u.searchParams.get("prefix"))).map(([k, o]) => `<Contents><Key>${k}</Key><LastModified>${o.em}</LastModified><Size>${o.tam}</Size></Contents>`).join("") + "</L>");
  if (r.method === "DELETE") { objs.delete(p); return new Response(null, { status: 204 }); }
  const de = r.headers.get("x-amz-copy-source"); if (de) { objs.set(p, objs.get(decodeURIComponent(de).replace("/goat-video/", ""))); return new Response("<ok/>"); }
  throw new Error("r2: " + r.method + p);
};
const db = new PGlite({ extensions: { pgcrypto } });
const { POST, EDITA_POST, usarBanco } = await import("./api.mjs");
const sql = readFileSync(process.argv[2], "utf8"); await db.exec(sql); await db.exec(sql); // roda duas vezes sem estragar
usarBanco(async (s, p) => (await db.query(s, p)).rows);
const api = async (acao, d = {}, st = 200) => { const r = await POST(new Request("https://x/api", { method: "POST", body: JSON.stringify({ acao, ...d }) })), b = await r.json(); assert.equal(r.status, st, acao + ": " + JSON.stringify(b)); return b; };
const eu = { login: "dono@goat.com", senha: "senha-do-dono" }, ela = { login: "ela@goat.com", senha: "senha-dela" };
await db.query("select goat_criar_usuario($1,'Dono',$2,true)", [eu.login, eu.senha]); await db.exec("update goat_usuarios set admin = true");
const agora = new Date().toISOString(), velho = "2020-01-01T00:00:00Z";

await api("entrar", { ...eu, senha: "errada" }, 401); assert.equal((await api("entrar", eu)).admin, true);
await api("cadastrar", { email: ela.login, nome: "Ela", nova: "curta" }, 400);
await api("cadastrar", { email: ela.login, nome: "Ela", nova: ela.senha });
await api("entrar", ela, 500);
const us = (await api("usuarios", eu)).usuarios; await api("liberarUsuario", { ...eu, id: us.find((u) => !u.admin).id }); await api("usuarios", ela, 403);

const ref = await api("salvarRef", { ...eu, nome: "R", link: "https://a.b/c", tags: ["um", "do,is \"x\""] });
const up = await api("uploadUrl", { ...ela, nome: "bruto vídeo.mp4" }); assert.match(up.signedUrl, /X-Amz-Signature=/); objs.set(up.path, { tam: 5, em: velho });
const orfao = "uploads/11111111-1111-1111-1111-111111111111/x.mp4"; objs.set(orfao, { tam: 7, em: velho });
const novo = "uploads/22222222-2222-2222-2222-222222222222/x.mp4"; objs.set(novo, { tam: 7, em: agora });
const ped = await api("criarPedido", { ...ela, titulo: "T'; drop table goat_pedidos;--", briefing: "b", bruto: [{ path: up.path, nome: "b.mp4", tipo: "video/mp4" }], referencias: [ref.id] }); assert.equal(ped.disparado, true);
const w = { pedido: ped.id, token: rotinas[0].match(/token=(\w+)/)[1] };
await api("w_pedido", { ...w, token: "x" }, 403); await api("w_pedido", { ...w, pedido: "nao-uuid" }, 403);
const wp = await api("w_pedido", w); assert.equal(wp.referencias[0].tags[1], 'do,is "x"'); assert.match(wp.pedido.bruto[0].url, /X-Amz-Signature/); assert.equal(wp.pedido.worker_token, undefined);
const e = await api("w_upload", { ...w, nome: "final.mp4" }); objs.set(e.path, { tam: 9, em: agora }); await api("w_entregue", { ...w, path: e.path, nome: "final.mp4" });
await api("w_status", { ...w, status: "pronto", notas: "ok", projeto: { branch: "claude/a", pasta: "video/projetos/a" } }); await api("w_licao", { ...w, texto: "lição nova" });
const l1 = await api("listar", ela), l2 = await api("listar", eu);
assert.equal(objs.has(orfao), false); assert.ok(objs.has(up.path) && objs.has(novo)); // só o abandonado some
assert.equal(l1.pedidos.length, 1); assert.equal(l1.pedidos[0].por, undefined); assert.equal(l2.pedidos[0].por, "Ela"); assert.equal(l1.licoes.length, 1); assert.equal(l1.uso, 21);
assert.equal(l1.pedidos[0].entregas[0].url, l2.pedidos[0].entregas[0].url); // link estável: o navegador não baixa de novo
const guard = objs.get(e.path); objs.delete(e.path); assert.equal((await api("listar", ela)).pedidos[0].entregas[0].url, null); objs.set(e.path, guard); // arquivo sumido: sem link quebrado
const c = await api("entregaComoBruto", { ...ela, pedido: ped.id, nome: "final.mp4" }); assert.ok(objs.has(c.path));
await api("pedirAjuste", { ...ela, pedido: ped.id, texto: "mude a cor" }); await api("pedirAjuste", { ...ela, pedido: ped.id, texto: "de novo" }, 400); assert.match(rotinas[1], /ajuste=1/);
await api("w_status", { ...w, status: "pronto" });
const pv = await api("igPrevia", { ...ela, url: "https://www.instagram.com/reel/abc/" }), t2 = { previa: pv.id, token: rotinas[2].match(/token=(\w+)/)[1] };
const pu = await api("wp_upload", t2); objs.set(pu.path, { tam: 1, em: agora }); objs.set(pu.path.replace("instagram", "_fonte-a"), { tam: 1, em: agora });
await api("wp_fim", { ...t2, ok: true }); assert.equal((await api("igPreviaVer", { ...ela, id: pv.id })).status, "pronto"); assert.ok(objs.has(pu.path)); assert.ok(!objs.has(pu.path.replace("instagram", "_fonte-a")));
await db.query("insert into goat_usuarios(login,nome,senha_hash) values ('t@t.co','T','x')"); await api("arquivar", { ...ela, pedido: ped.id }); assert.ok(!objs.has(e.path) && !objs.has(up.path));
await api("trocarSenha", { ...ela, nova: "outra-senha-1" }); await api("entrar", { ...ela, senha: "outra-senha-1" });
await api("removerUsuario", { ...eu, id: us.find((u) => u.admin).id }, 400); await api("removerUsuario", { ...eu, id: us.find((u) => !u.admin).id }); await api("entrar", { ...ela, senha: "outra-senha-1" }, 401);
const ex = (await db.query("select jsonb_agg(to_jsonb(p)) j from goat_pedidos p")).rows[0].j; await db.exec("delete from goat_pedidos"); await db.query("insert into goat_pedidos select * from jsonb_populate_recordset(null::goat_pedidos, $1::jsonb) on conflict do nothing", [JSON.stringify(ex)]);
assert.deepEqual((await db.query("select jsonb_agg(to_jsonb(p)) j from goat_pedidos p")).rows[0].j, ex);

// EDITA AÍ: mesmo código, outro banco e outro bucket; nada de um aparece no outro
const db2 = new PGlite({ extensions: { pgcrypto } }); await db2.exec(sql); usarBanco(async (s, p) => (await db2.query(s, p)).rows, "edita");
const ap2 = async (acao, d = {}, st = 200) => { const r = await EDITA_POST(new Request("https://x/api", { method: "POST", body: JSON.stringify({ acao, ...d }) })), b = await r.json(); assert.equal(r.status, st, acao + ": " + JSON.stringify(b)); return b; };
await ap2("entrar", eu, 401); await db2.query("select goat_criar_usuario($1,'Dono',$2,true)", [eu.login, eu.senha]); baldes.length = rotinas.length = 0;
const p2 = await ap2("criarPedido", { ...eu, titulo: "Meu vídeo", briefing: "b" }), w2 = { pedido: p2.id, token: rotinas[0].match(/token=(\w+)/)[1] };
assert.match(rotinas[0], /painel EDITA AÍ/); assert.match(rotinas[0], /api=https:\/\/producao-goat\.vercel\.app\/api\/edita\n/); assert.doesNotMatch(rotinas[0], /painel GOAT/);
await api("w_pedido", w2, 403); assert.equal((await ap2("w_pedido", w2)).pedido.mosca, "sem");
await ap2("w_status", { ...w2, status: "pronto", projeto: { arquivo: `entregas/${p2.id}/projeto.tgz` } }); assert.match((await ap2("w_pedido", w2)).pedido.projeto.url, /\/edita-ai\/entregas.*Signature/);
await ap2("listar", eu); assert.deepEqual([...new Set(baldes)], ["edita-ai"]); assert.equal((await db.query("select 1 from goat_pedidos where titulo = 'Meu vídeo'")).rows.length, 0);
baldes.length = 0; await Promise.all([api("listar", eu), ap2("listar", eu)]); assert.deepEqual([...new Set(baldes)].sort(), ["edita-ai", "goat-video"]); // ao mesmo tempo, cada um no seu
console.log("ok");
