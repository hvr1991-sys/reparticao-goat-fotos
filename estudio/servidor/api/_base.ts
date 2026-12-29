// Banco (Neon) e arquivos (Vercel Blob privado) do Designer GOAT.
// Nomes de tabela e coluna vêm sempre do código; tudo que vem de fora vai como parâmetro.
import { neon } from "@neondatabase/serverless";
import { issueSignedToken, presignUrl, head, del } from "@vercel/blob";

const ESQUEMA = [
  "create extension if not exists pgcrypto", // confere senha em bcrypt de cadastro trazido de outro sistema
  "create table if not exists dg_usuarios (id uuid primary key default gen_random_uuid(), email text not null unique, nome text not null, senha text not null, admin boolean not null default false, aprovado boolean not null default false, criado_em timestamptz not null default now())",
  "create table if not exists dg_sessoes (hash text primary key, usuario uuid not null references dg_usuarios(id) on delete cascade, expira timestamptz not null)",
  "create table if not exists dg_tentativas (id bigint generated always as identity primary key, chave text not null, em timestamptz not null default now())",
  "create index if not exists dg_tentativas_chave on dg_tentativas(chave, em)",
  "create table if not exists dg_config (nome text primary key, valor text not null)",
  "create table if not exists dg_identidades (id uuid primary key default gen_random_uuid(), dono uuid references dg_usuarios(id) on delete set null, nome text not null, cores jsonb not null default '{}', notas text not null default '', arquivos jsonb not null default '[]', criado_em timestamptz not null default now())",
  "create table if not exists dg_pedidos (id uuid primary key default gen_random_uuid(), dono uuid references dg_usuarios(id) on delete set null, titulo text not null, pedido text not null, identidade text not null default 'goat', formatos jsonb not null default '[\"feed\"]', estilo text not null default '', anexos jsonb not null default '[]', status text not null default 'fila' check (status in ('fila','producao','pronto','erro','ajuste')), passo text not null default '', mensagens jsonb not null default '[]', artes jsonb not null default '[]', rodada int not null default 1, worker_token text not null, sessao_url text, arquivado boolean not null default false, criado_em timestamptz not null default now(), atualizado_em timestamptz not null default date_trunc('milliseconds', now()))",
  "create index if not exists dg_pedidos_dono on dg_pedidos(dono, criado_em desc)",
  "alter table dg_pedidos add column if not exists evolucao jsonb not null default '[]'",
  "create table if not exists dg_licoes (id uuid primary key default gen_random_uuid(), texto text not null, titulo text not null default '', pedido uuid references dg_pedidos(id) on delete set null, criado_em timestamptz not null default now())",
  "alter table dg_licoes add column if not exists tema text not null default 'geral'",
  "update dg_licoes set tema = 'ambientacao' where tema = 'geral' and texto ~* '(névoa|reflexos|esmaec|ambienta|preto mais)'",
  "update dg_licoes set tema = 'composicao' where tema = 'geral' and texto ~* '(layout|papel rasgado|fundo chapado)'",
  "alter table dg_pedidos add column if not exists aprovada int",
  "create table if not exists dg_avisos (endpoint text primary key, usuario uuid not null references dg_usuarios(id) on delete cascade, p256dh text not null, auth text not null, criado_em timestamptz not null default now())",
  "create table if not exists dg_referencias (id uuid primary key default gen_random_uuid(), dono uuid references dg_usuarios(id) on delete set null, nome text not null, notas text not null default '', path text not null unique, criado_em timestamptz not null default now())",
  // dg_fotos não se liga a dg_pedidos: a foto continua proibida depois que o pedido é apagado
  "create table if not exists dg_fotos (pedido uuid not null, titulo text not null default '', nome text not null default '', sinal text not null, em timestamptz not null default now())",
  "create unique index if not exists dg_fotos_uma on dg_fotos(pedido, md5(sinal))",
  "create table if not exists dg_arquivos (path text primary key, tam bigint not null default 0, em timestamptz not null default now())",
];
let _c: any, pronto: Promise<unknown> | null = null;
const roda = (s: string, p: unknown[]) => (_c ??= neon(process.env.DATABASE_URL!)).query(s, p) as Promise<any[]>;
const monta = async () => { for (const s of ESQUEMA) await roda(s, []); };
export async function q(s: string, p: unknown[] = []) {
  try { return await roda(s, p); }
  catch (e: any) { if (!["42P01", "42703", "42883"].includes(e?.code)) throw e; await (pronto ??= monta().finally(() => { pronto = null; })); return roda(s, p); } // banco novo ou de versão anterior: cria o que falta
}

const valor = (v: any) => (v instanceof Date ? v.toISOString() : v !== null && typeof v === "object" ? JSON.stringify(v) : v);
type Res = { data: any; error: any; count?: number };
class Tabela implements PromiseLike<Res> {
  op = "select"; cols = ""; linha: any = null; onde: string[] = []; p: unknown[] = []; fim = ""; um = 0; contar = false;
  constructor(public t: string) {}
  par(v: unknown) { this.p.push(valor(v)); return `$${this.p.length}`; }
  select(c = "*", o?: { count?: string; head?: boolean }) { this.cols = c; this.contar = !!o?.head; return this; }
  insert(l: any) { this.op = "insert"; this.linha = l; return this; }
  update(l: any) { this.op = "update"; this.linha = l; return this; }
  delete() { this.op = "delete"; return this; }
  cmp(c: string, o: string, v: unknown) { this.onde.push(`${c} ${o} ${this.par(v)}`); return this; }
  eq(c: string, v: unknown) { return this.cmp(c, "=", v); } neq(c: string, v: unknown) { return this.cmp(c, "<>", v); }
  gte(c: string, v: unknown) { return this.cmp(c, ">=", v); } lt(c: string, v: unknown) { return this.cmp(c, "<", v); }
  in(c: string, v: unknown[]) { this.onde.push(v.length ? `${c} in (${v.map((x) => this.par(x)).join(",")})` : "false"); return this; }
  order(c: string, o?: { ascending?: boolean }) { this.fim += ` order by ${c}${o?.ascending === false ? " desc" : ""}`; return this; }
  limit(n: number) { this.fim += ` limit ${Number(n)}`; return this; }
  maybeSingle() { this.um = 1; return this; }
  single() { this.um = 2; return this; }
  async rodar(): Promise<Res> {
    try {
      const w = () => (this.onde.length ? " where " + this.onde.join(" and ") : ""), volta = this.cols ? ` returning ${this.cols}` : "";
      let s: string;
      if (this.op === "select") s = `select ${this.contar ? "count(*)::int as n" : this.cols} from ${this.t}${w()}${this.fim}`;
      else if (this.op === "insert") { const c = Object.keys(this.linha); s = `insert into ${this.t} (${c.join(",")}) values (${c.map((k) => this.par(this.linha[k])).join(",")})${volta}`; }
      else {
        if (!this.onde.length) throw new Error(this.op + " sem filtro");
        s = this.op === "delete" ? `delete from ${this.t}${w()}${volta}` : `update ${this.t} set ${Object.keys(this.linha).map((k) => `${k} = ${this.par(this.linha[k])}`).join(", ")}${w()}${volta}`;
      }
      const r = await q(s, this.p);
      if (this.contar) return { data: null, error: null, count: r[0].n };
      if (this.um === 2 && r.length !== 1) return { data: null, error: { message: "registro não encontrado" } };
      return { data: this.um ? r[0] ?? null : r, error: null };
    } catch (e) { console.error(this.op, this.t, (e as Error).message); return { data: null, error: { message: (e as Error).message } }; }
  }
  then<A, B>(a?: ((v: Res) => A | PromiseLike<A>) | null, b?: ((e: any) => B | PromiseLike<B>) | null) { return this.rodar().then(a, b); }
}
export const sb = { from: (t: string) => new Tabela(t) };

// ---------- arquivos ----------
// Listar o depósito gasta cota do plano grátis: o que existe e quanto ocupa fica em dg_arquivos.
let leitura: { t: any; ate: number } | null = null;
export async function links(ps: string[]) {
  if (!ps.length) return {} as Record<string, string>;
  if (!leitura || leitura.ate < Date.now() + 6 * 36e5) { const ate = Date.now() + 24 * 36e5; leitura = { t: await issueSignedToken({ pathname: "*", operations: ["get"], validUntil: ate }), ate }; }
  // cada link abre só o próprio arquivo, por até 24 h
  return Object.fromEntries(await Promise.all(ps.map(async (p) => [p, (await presignUrl(leitura!.t, { operation: "get", pathname: p, access: "private" } as any)).presignedUrl])));
}
export async function subir(path: string, max = 40 * 2 ** 20) {
  const validUntil = Date.now() + 2 * 36e5, t = await issueSignedToken({ pathname: path, operations: ["put"], validUntil, maximumSizeInBytes: max });
  const { presignedUrl } = await presignUrl(t, { operation: "put", pathname: path, access: "private", allowOverwrite: true, addRandomSuffix: false, maximumSizeInBytes: max } as any);
  await q("insert into dg_arquivos (path, tam) values ($1, $2) on conflict (path) do update set em = now()", [path, max === 40 * 2 ** 20 ? 0 : max]);
  return { path, envio: presignedUrl };
}
/** confere no depósito se o arquivo chegou mesmo e anota o tamanho */
export async function chegou(path: string) {
  try { const h = await head(path); await q("update dg_arquivos set tam = $2 where path = $1", [path, h.size]); return true; } catch { return false; }
}
export const uso = async () => Number((await q("select coalesce(sum(tam), 0) as n from dg_arquivos"))[0].n);
export async function apagar(ps: string[]) {
  if (!ps.length) return;
  for (let i = 0; i < ps.length; i += 100) await del(ps.slice(i, i + 100));
  await q("delete from dg_arquivos where path in (select jsonb_array_elements_text($1::jsonb))", [JSON.stringify(ps)]);
}
export const daPasta = async (p: string) => (await q("select path from dg_arquivos where starts_with(path, $1)", [p + "/"])).map((x) => x.path as string);
/** dos arquivos dados, os que nenhum outro pedido, identidade ou a biblioteca de referências usa */
export async function semUso(ps: string[], menos: string) {
  return (await q("select path from dg_arquivos a where path in (select jsonb_array_elements_text($1::jsonb)) and not exists (select 1 from dg_pedidos p where p.id::text <> $2 and strpos(p.anexos::text || p.mensagens::text, a.path) > 0) and not exists (select 1 from dg_identidades i where strpos(i.arquivos::text, a.path) > 0) and not exists (select 1 from dg_referencias r where r.path = a.path)", [JSON.stringify(ps), menos])).map((x) => x.path as string);
}
/** envios com mais de 2 dias que nenhum pedido, identidade ou referência usa */
export async function faxina() {
  const l = await q("select path from dg_arquivos a where em < now() - interval '2 days' and starts_with(path, 'envios/') and not exists (select 1 from dg_pedidos p where strpos(p.anexos::text || p.mensagens::text, a.path) > 0) and not exists (select 1 from dg_identidades i where strpos(i.arquivos::text, a.path) > 0) and not exists (select 1 from dg_referencias r where r.path = a.path) limit 100");
  await apagar(l.map((x) => x.path));
}
