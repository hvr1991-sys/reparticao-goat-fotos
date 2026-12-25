// Banco (Neon) e arquivos (Cloudflare R2) com a mesma forma de uso do supabase-js, só no que o painel usa.
// Nomes de tabela e coluna vêm sempre do código; tudo que vem de fora vai como parâmetro.
import { neon } from "@neondatabase/serverless";
import { AwsClient } from "aws4fetch";
import { AsyncLocalStorage } from "node:async_hooks";

// Dois editores no mesmo código, cada um com banco e bucket só dele: GOAT (padrão) e EDITA AÍ (api/edita.ts).
export const GOAT = { id: "goat", banco: "", bucket: "goat-video", api: "https://producao-goat.vercel.app/api/goat-video", site: "https://producao-goat.vercel.app/", painel: "painel GOAT", aviso: "Produção GOAT", mosca: "goat" };
export const EDITA: typeof GOAT = { id: "edita", banco: "edita", bucket: "edita-ai", api: "https://producao-goat.vercel.app/api/edita", site: "https://edita-ai-editor.vercel.app/", painel: "painel EDITA AÍ (siga \"EDITA AÍ\" do COMO-PRODUZIR.md: sem marca GOAT e nada no repositório)", aviso: "EDITA AÍ", mosca: "sem" };
const ctx = new AsyncLocalStorage<typeof GOAT>();
export const ed = () => ctx.getStore() ?? GOAT;
export const no = <T>(e: typeof GOAT, f: () => T) => ctx.run(e, f);

type Consulta = (sql: string, params: unknown[]) => Promise<any[]>;
const consultas: Record<string, Consulta> = {};
export const usarBanco = (f: Consulta, id = "goat") => (consultas[id] = f); // teste local
export const bancoUrl = () => { const u = new URL(process.env.DATABASE_URL!); if (ed().banco) u.pathname = "/" + ed().banco; return u.toString(); };
export const q: Consulta = (sql, params) => (consultas[ed().id] ??= ((c) => (s: string, p: unknown[]) => c.query(s, p as any[]) as Promise<any[]>)(neon(bancoUrl())))(sql, params);

const LISTAS = ["referencias", "tags"]; // colunas text[]/uuid[]; as outras listas são jsonb
const valor = (c: string, v: any) => (v !== null && typeof v === "object" && !(LISTAS.includes(c) && Array.isArray(v)) ? JSON.stringify(v) : v);
const colunas = (c: string) => c.replace("goat_usuarios(nome)", "(select json_build_object('nome', u.nome) from goat_usuarios u where u.id = goat_pedidos.dono) as goat_usuarios");

class Tabela implements PromiseLike<{ data: any; error: any; count?: number }> {
  op = "select"; cols = ""; linha: any = null; onde: string[] = []; p: unknown[] = []; fim = ""; um = 0; contar = false;
  constructor(public t: string) {}
  par(v: unknown) { this.p.push(v); return `$${this.p.length}`; }
  select(c = "*", o?: { count?: string; head?: boolean }) { this.cols = c; this.contar = !!o?.head; return this; }
  insert(l: any) { this.op = "insert"; this.linha = l; return this; }
  upsert(l: any) { this.op = "upsert"; this.linha = l; return this; }
  update(l: any) { this.op = "update"; this.linha = l; return this; }
  delete() { this.op = "delete"; return this; }
  eq(c: string, v: unknown) { this.onde.push(`${c} = ${this.par(v)}`); return this; }
  gte(c: string, v: unknown) { this.onde.push(`${c} >= ${this.par(v)}`); return this; }
  like(c: string, v: unknown) { this.onde.push(`${c} like ${this.par(v)}`); return this; }
  in(c: string, v: unknown[]) { this.onde.push(v.length ? `${c} in (${v.map((x) => this.par(x)).join(",")})` : "false"); return this; }
  order(c: string, o?: { ascending?: boolean }) { this.fim += ` order by ${c}${o?.ascending === false ? " desc" : ""}`; return this; }
  limit(n: number) { this.fim += ` limit ${Number(n)}`; return this; }
  maybeSingle() { this.um = 1; return this; }
  single() { this.um = 2; return this; }
  async rodar() {
    try {
      const w = () => (this.onde.length ? " where " + this.onde.join(" and ") : ""), volta = () => (this.cols ? ` returning ${colunas(this.cols)}` : "");
      let sql: string;
      if (this.op === "select") sql = `select ${this.contar ? "count(*)::int as n" : colunas(this.cols)} from ${this.t}${w()}${this.fim}`;
      else if (this.op === "delete") { if (!this.onde.length) throw new Error("delete sem filtro"); sql = `delete from ${this.t}${w()}${volta()}`; }
      else {
        const cs = Object.keys(this.linha).filter((c) => this.linha[c] !== undefined), vs = cs.map((c) => this.par(valor(c, this.linha[c])));
        if (this.op === "update") { if (!this.onde.length) throw new Error("update sem filtro"); sql = `update ${this.t} set ${cs.map((c, i) => `${c} = ${vs[i]}`).join(", ")}${w()}${volta()}`; }
        else sql = `insert into ${this.t} (${cs.join(",")}) values (${vs.join(",")})${this.op === "upsert" ? ` on conflict (${cs[0]}) do update set ${cs.slice(1).map((c) => `${c} = excluded.${c}`).join(", ")}` : ""}${volta()}`;
      }
      const r = await q(sql, this.p);
      if (this.contar) return { data: null, error: null, count: r[0].n };
      if (this.um === 2 && r.length !== 1) return { data: null, error: { message: "registro não encontrado" } };
      return { data: this.um ? r[0] ?? null : r, error: null };
    } catch (e) {
      // id que não é uuid = "não achei", como o PostgREST fazia; o resto aparece no log da Vercel
      if ((e as any)?.code !== "22P02") console.error(this.op, this.t, (e as Error).message);
      return { data: null, error: { message: (e as Error).message } };
    }
  }
  then<A, B>(a?: ((v: { data: any; error: any; count?: number }) => A | PromiseLike<A>) | null, b?: ((e: any) => B | PromiseLike<B>) | null) { return this.rodar().then(a, b); }
}

// ---------- arquivos ----------
// aceita o código puro ou o endereço S3 inteiro colado na Vercel
const conta = () => { const v = (process.env.R2_ACCOUNT_ID ?? "").trim(); return v.match(/[0-9a-f]{32}/i)?.[0] ?? v; };
export const BASE = () => `https://${conta()}.r2.cloudflarestorage.com/${ed().bucket}`;
let _r2: AwsClient | null = null;
export const r2 = () => (_r2 ??= new AwsClient({ accessKeyId: process.env.R2_ACCESS_KEY_ID!.trim(), secretAccessKey: process.env.R2_SECRET_ACCESS_KEY!.trim(), service: "s3", region: "auto" }));
const chave = (p: string) => p.split("/").map(encodeURIComponent).join("/");
async function link(metodo: string, path: string, segundos: number, agora = Date.now(), extra: Record<string, string> = {}) {
  const u = new URL(`${BASE()}/${chave(path)}`);
  u.searchParams.set("X-Amz-Expires", String(segundos));
  for (const [k, v] of Object.entries(extra)) u.searchParams.set(k, v);
  const r = await r2().sign(u.toString(), { method: metodo, aws: { signQuery: true, datetime: new Date(agora).toISOString().replace(/[:-]|\.\d{3}/g, "") } });
  return r.url;
}
const xml = (s: string) => s.replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
export async function listarR2(prefixo = "") {
  const out: { path: string; tam: number; em: number }[] = [];
  let mais = "";
  do {
    const u = new URL(BASE()); u.searchParams.set("list-type", "2"); u.searchParams.set("prefix", prefixo);
    if (mais) u.searchParams.set("continuation-token", mais);
    const r = await r2().fetch(u.toString()), t = await r.text();
    if (!r.ok) throw new Error(`Arquivos: o R2 respondeu ${r.status}.`);
    for (const [, c] of t.matchAll(/<Contents>([\s\S]*?)<\/Contents>/g)) {
      const v = (k: string) => xml(c.match(new RegExp(`<${k}>([\\s\\S]*?)</${k}>`))?.[1] ?? "");
      out.push({ path: v("Key"), tam: Number(v("Size")), em: Date.parse(v("LastModified")) });
    }
    mais = xml(t.match(/<NextContinuationToken>([\s\S]*?)<\/NextContinuationToken>/)?.[1] ?? "");
  } while (mais);
  return out;
}
const feito = async <T>(f: () => Promise<T>) => { try { return { data: await f(), error: null }; } catch (e) { console.error("r2", (e as Error).message); return { data: null as any, error: { message: (e as Error).message } }; } };
const arquivos = {
  createSignedUploadUrl: (path: string, _o?: unknown) => feito(async () => ({ signedUrl: await link("PUT", path, 6 * 3600) })),
  // hora arredondada: o mesmo arquivo mantém o mesmo link por 6 h e o navegador reaproveita o que já baixou
  createSignedUrl: (path: string, segundos: number) => feito(async () => ({ signedUrl: await link("GET", path, segundos + 6 * 3600, Math.floor(Date.now() / 216e5) * 216e5, { "response-cache-control": "private, max-age=21600" }) })),
  list: (pasta: string, _o?: unknown) => feito(async () => (await listarR2(pasta + "/")).map((o) => ({ name: o.path.slice(pasta.length + 1) }))),
  remove: (ps: string[]) => feito(async () => {
    for (let i = 0; i < ps.length; i += 20) for (const r of await Promise.all(ps.slice(i, i + 20).map((x) => r2().fetch(`${BASE()}/${chave(x)}`, { method: "DELETE" })))) if (!r.ok && r.status !== 404) throw new Error(`o R2 respondeu ${r.status}`);
  }),
  copy: (de: string, para: string) => feito(async () => {
    const r = await r2().fetch(`${BASE()}/${chave(para)}`, { method: "PUT", headers: { "x-amz-copy-source": `/${ed().bucket}/${chave(de)}` } });
    if (!r.ok) throw new Error(`o R2 respondeu ${r.status}`);
  }),
};

// ---------- funções do banco ----------
async function orfaos(horas: number) { // arquivos velhos que nenhum pedido ativo nem referência cita
  const velhos = (await listarR2()).filter((o) => /^(uploads|entregas)\//.test(o.path) && o.em < Date.now() - horas * 3600e3);
  const ids = [...new Set(velhos.map((o) => o.path.split("/")[1]))];
  if (!ids.length) return [];
  const soltos = new Set((await q("select i from unnest($1::text[]) i where not exists (select 1 from goat_pedidos p where not p.arquivado and strpos(p::text, i) > 0) and not exists (select 1 from goat_referencias r where strpos(r::text, i) > 0)", [ids])).map((r) => r.i));
  return velhos.filter((o) => soltos.has(o.path.split("/")[1])).map((o) => o.path).slice(0, 1000);
}
async function rpc(nome: string, args: Record<string, unknown> = {}): Promise<{ data: any; error: any }> {
  try {
    if (nome === "goat_orfaos") return { data: await orfaos(Number(args.horas)), error: null };
    return { data: await q(`select * from ${nome}(${Object.keys(args).map((k, i) => `${k} => $${i + 1}`).join(", ")})`, Object.values(args)), error: null };
  } catch (e) { return { data: null, error: { message: (e as Error).message } }; }
}
export const sb = { from: (t: string) => new Tabela(t), rpc, storage: { from: (_b: string) => arquivos } };
