// Designer GOAT: servidor do site (função da Vercel). Guarda pedidos, chama o Claude e entrega as artes.
// O site fala por ações com `sessao`; a sessão do Claude usa ações w_ com o token do próprio pedido.
import { sb, q, links, subir, chegou, uso, apagar, daPasta, semUso, faxina } from "./_base.js";
import { avisa, chavePublica, de64, enderecoBom } from "./_aviso.js";
const LIMITE = 880e6, POR_DIA = 40;
const ROTINA = "https://api.anthropic.com/v1/claude_code/routines/trig_01VxYyxyj1kqi1UUBgVTSrfu/fire";
const ORIGENS = ["https://designer-goat.vercel.app", "http://localhost:4173", "http://127.0.0.1:4199"];
const FORMATOS = ["feed", "story", "quadrado", "paisagem", "capa-youtube", "x-post"];
const cors = (r: Request) => { const o = r.headers.get("origin") ?? ""; return { "Access-Control-Allow-Origin": ORIGENS.includes(o) ? o : ORIGENS[0], "Access-Control-Allow-Headers": "content-type", "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin" }; };
class Falha extends Error { constructor(m: string, public status = 400) { super(m); } }
const falha = (m: string, s = 400): never => { throw new Falha(m, s); };
const txt = (v: unknown, n: number) => (typeof v === "string" ? v.replace(/\u0000/g, "").trim().slice(0, n) : "");
const hex = (b: ArrayBuffer | Uint8Array) => [...new Uint8Array(b as ArrayBuffer)].map((x) => x.toString(16).padStart(2, "0")).join("");
const sha = async (s: string) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
const aleat = (n = 32) => hex(crypto.getRandomValues(new Uint8Array(n)));
const uuid = (v: unknown) => (typeof v === "string" && /^[0-9a-f]{8}-[0-9a-f-]{27}$/.test(v) ? v : falha("Código inválido."));
const igual = (a: string, b: string) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const ok = <T>(r: { data: T; error: any }): NonNullable<T> => { if (r.error) { console.error(r.error.message); falha("Não deu para concluir agora. Tente de novo.", 500); } return r.data as NonNullable<T>; };

async function derivar(senha: string, sal: string) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(senha), "PBKDF2", false, ["deriveBits"]);
  return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(sal), iterations: 210000 }, k, 256));
}
const guardaSenha = async (s: string) => { const sal = aleat(16); return `${sal}:${await derivar(s, sal)}`; };
// Cadastro trazido de outro sistema chega com senha em bcrypt: o banco confere (pgcrypto) e o primeiro login regrava no formato daqui.
const trazida = (g: string) => /^\$2[aby]\$\d\d\$[./A-Za-z0-9]{53}$/.test(g);
const confere = async (s: string, g: string) => { if (trazida(g)) return !!(await q("select crypt($1, $2) = $2 as certo", [s, g]))[0]?.certo; const [sal, h] = g.split(":"); return igual(await derivar(s, sal), h); };
async function freio(chave: string, max: number, min = 15) {
  const desde = new Date(Date.now() - min * 60e3).toISOString();
  const { count } = await sb.from("dg_tentativas").select("id", { count: "exact", head: true }).eq("chave", chave).gte("em", desde);
  if ((count ?? 0) >= max) falha("Muitas tentativas. Espere 15 minutos.", 429);
  await sb.from("dg_tentativas").insert({ chave });
}
async function abreSessao(id: string) { const t = aleat(); ok(await sb.from("dg_sessoes").insert({ hash: await sha(t), usuario: id, expira: new Date(Date.now() + 60 * 864e5).toISOString() }).select()); return t; }

const nomeSeguro = (n: unknown) => txt(n, 120).normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^\w.-]+/g, "-").replace(/^[.-]+/, "") || "arquivo";
const comUrl = async (l: any[]) => { const u = await links(l.filter((x) => x.path).map((x) => x.path)); return l.map((x) => (x.path ? { ...x, url: u[x.path] ?? null } : x)); };
/** anexos: só arquivos que esta pessoa enviou, da biblioteca de referências (bib), ou links https. papel "ref:copiar" ou "ref:estilo" = referência */
const itens = (l: unknown, dono: string, bib: string[] = []) => (Array.isArray(l) ? l : []).slice(0, 16).map((i: any) => {
  if (typeof i?.path === "string" && !i.path.includes("..") && (i.path.startsWith(`envios/${dono}/`) || (bib.includes(i.path) && /^ref:/.test(i.papel)))) return { path: i.path, nome: txt(i.nome, 160), papel: txt(i.papel, 40), ...(txt(i.nota, 500) ? { nota: txt(i.nota, 500) } : {}) };
  if (typeof i?.url === "string" && /^https:\/\/[^\s]{4,900}$/.test(i.url)) return { url: i.url, nome: txt(i.nome, 160), papel: /^ref:(copiar|estilo)$/.test(i.papel) ? i.papel : "link", ...(txt(i.nota, 500) ? { nota: txt(i.nota, 500) } : {}) };
  return null;
}).filter(Boolean);

const ehRef = (x: any) => /^ref:(copiar|estilo)$/.test(x?.papel ?? "") && !!x.path && /\.(png|jpe?g|webp|avif)$/i.test(x.path);
/** anexos do pedido; referência nova entra sozinha na biblioteca */
async function anexosDe(l: unknown, dono: string) {
  const bib = (await q("select path from dg_referencias")).map((x) => x.path as string), r = itens(l, dono, bib) as any[];
  if (r.filter((x) => /^ref:/.test(x.papel)).length > 4) falha("São até 4 referências por pedido.");
  for (const x of r.filter(ehRef)) if (!bib.includes(x.path)) await q("insert into dg_referencias (dono, nome, path) values ($1, $2, $3) on conflict (path) do nothing", [dono, x.nome.replace(/\.\w{2,5}$/, "").slice(0, 80) || "Referência", x.path]);
  return r;
}

/** chama a tarefa própria do Designer no Claude; a chave dela (DG_ROTINA_TOKEN) fica só neste projeto da Vercel */
async function chamarClaude(p: any) {
  const chave = process.env.DG_ROTINA_TOKEN?.trim();
  if (!chave) return { ok: false, motivo: "Falta a chave que liga este site ao Claude. O pedido está guardado: depois de pôr a chave, toque em Tentar de novo." };
  const x = await fetch(ROTINA, { method: "POST", headers: { Authorization: `Bearer ${chave}`, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "Content-Type": "application/json" }, body: JSON.stringify({ text: `${p.rodada > 1 ? "MUDANÇA em arte já entregue" : "PEDIDO NOVO"} do site Designer GOAT.\npedido=${p.id}\ntoken=${p.worker_token}` }) }).catch(() => null);
  if (!x) return { ok: false, motivo: "Não consegui falar com o Claude agora. Toque em Tentar de novo." };
  const b: any = await x.json().catch(() => ({}));
  if (x.ok) return { ok: true, sessao: b.claude_code_session_url ?? null };
  console.error("chamada ao Claude", x.status);
  return { ok: false, motivo: [401, 403, 404].includes(x.status) ? "A chave que liga o site ao Claude não vale mais. Troque a chave e toque em Tentar de novo." : x.status === 429 ? "O limite do Claude foi atingido. O pedido está guardado: tente de novo mais tarde." : `O Claude recusou o chamado (${x.status}). Toque em Tentar de novo.` };
}
/** linha do tempo do pedido: o que a pessoa acompanha em "Meus pedidos" */
const ETAPAS = ["recebido", "estudo", "fotos", "montagem", "revisao", "pronto", "erro"];
const anota = (p: any, etapa: string, texto: string, previa?: string) => q("update dg_pedidos set evolucao = evolucao || $2::jsonb where id = $1 and jsonb_array_length(evolucao) < 200", [p.id, JSON.stringify([{ etapa, texto, em: agora(), rodada: p.rodada, ...(previa ? { previa } : {}) }])]);
// As fotos de uma arte ficam em artes/<pedido>/pecas/<sha256>, uma vez só, e as versões do projeto apontam para elas.
const ehSha = (x: unknown): x is string => /^[0-9a-f]{64}$/.test(String(x));
const envioDe = async (id: string, b: any, comum: string) => { if (!ehSha(b.peca)) return subir(comum); const path = `artes/${id}/pecas/${b.peca}`; return (await q("select 1 from dg_arquivos where path = $1 and tam > 0", [path])).length ? { path, ja: true } : subir(path); };
const pecasDe = async (id: string) => { const u = await links(await daPasta(`artes/${id}/pecas`)); return Object.fromEntries(Object.entries(u).map(([p, x]) => [p.split("/").pop(), x])); };
const vieramPecas = async (id: string, l: unknown) => { const ps = (Array.isArray(l) ? l : []).slice(0, 200).filter(ehSha); if ((await Promise.all(ps.map((x) => chegou(`artes/${id}/pecas/${x}`)))).includes(false)) falha("Uma foto do projeto não chegou. Envie de novo."); };
const comPrevia = async (l: any[]) => { const u = await links(l.filter((x) => x.previa).map((x) => x.previa)); return l.map((x) => (x.previa ? { ...x, previa: u[x.previa] ?? null } : x)); };
async function disparar(p: any) {
  const r = await chamarClaude(p) as any;
  await sb.from("dg_pedidos").update(r.ok ? { sessao_url: r.sessao, passo: "O Claude está abrindo o estúdio" } : { status: "erro", passo: r.motivo }).eq("id", p.id);
  await anota(p, r.ok ? "recebido" : "erro", r.ok ? (p.rodada > 1 ? "Mudança recebida. O Claude está abrindo o estúdio" : "Pedido recebido. O Claude está abrindo o estúdio") : r.motivo);
  return { disparado: r.ok, motivo: r.motivo ?? null };
}
const agora = () => new Date().toISOString();
/** assuntos das lições, na ordem em que o Claude lê: foto e ambientação primeiro */
const TEMAS = ["fotos", "ambientacao", "composicao", "letra", "cor", "texto", "geral"], chaveTxt = (s: string) => s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "");

async function claude(acao: string, b: any) {
  const p = (await sb.from("dg_pedidos").select("*").eq("id", uuid(b.pedido)).maybeSingle()).data;
  if (!p || typeof b.token !== "string" || !igual(b.token, p.worker_token) || p.arquivado) falha("Pedido ou token inválido.", 403);
  if (acao === "w_pedido") {
    const { worker_token: _w, dono: _d, sessao_url: _s, evolucao: _e, ...pub } = p;
    const idv = /^[0-9a-f-]{36}$/.test(p.identidade) ? (await sb.from("dg_identidades").select("*").eq("id", p.identidade).maybeSingle()).data : null;
    const licoes = await q("select texto, tema, criado_em from dg_licoes order by criado_em");
    // o que já foi pedido para mudar nas outras artes, nas palavras de quem pediu, e as artes aprovadas: servem de prova mesmo quando ninguém escreveu a lição
    const ajustes = await q("select left(p.titulo, 70) as arte, left(m->>'texto', 500) as pedido, p.dono is not distinct from $2 as mesma_pessoa from dg_pedidos p, jsonb_array_elements(p.mensagens) m where p.id <> $1 and m->>'de' = 'voce' and m->>'texto' <> 'Ajuste feito à mão no editor.' order by m->>'em' desc limit 30", [p.id, p.dono]);
    const boas = await q("select titulo, artes, aprovada, (select jsonb_agg(left(m->>'texto', 300)) from jsonb_array_elements(mensagens) m where m->>'de' = 'voce') as ajustes from dg_pedidos where id <> $1 and aprovada is not null and not arquivado order by (dono is not distinct from $2) desc, atualizado_em desc limit 3", [p.id, p.dono]), daBoa = (x: any) => x.artes.find((a: any) => a.rodada === x.aprovada), ub = await links(boas.map(daBoa).filter(Boolean).map((a: any) => a.path));
    const aprovadas = boas.filter(daBoa).map((x: any) => ({ arte: x.titulo, ajustes: x.ajustes ?? [], url: ub[daBoa(x).path] }));
    const fichas = Object.fromEntries((await q("select path, notas from dg_referencias where notas <> ''")).map((x) => [x.path, x.notas])), comFicha = async (l: any[]) => (await comUrl(l)).map((x: any) => (fichas[x.path] ? { ...x, ficha: fichas[x.path] } : x));
    return { pedido: { ...pub, anexos: await comFicha(p.anexos), artes: await comUrl(p.artes), mensagens: await Promise.all(p.mensagens.map(async (m: any) => ({ ...m, anexos: await comFicha(m.anexos ?? []) }))) }, identidade: idv ? { nome: idv.nome, cores: idv.cores, notas: idv.notas, arquivos: await comUrl(idv.arquivos) } : null, licoes, ajustes, aprovadas };
  }
  if (acao === "w_projeto") { const a = p.artes.find((x: any) => x.projeto === b.projeto); if (!a) falha("Projeto não encontrado.", 404); return { url: (await links([a.projeto]))[a.projeto] ?? null, pecas: await pecasDe(p.id) }; }
  if (acao === "w_fotosUsei") { // poucas por vez: cada impressão digital tem uns 22 KB
    for (const f of (Array.isArray(b.fotos) ? b.fotos : []).slice(0, 40)) if (/^\d+\.[A-Za-z0-9+/=]{100,40000}$/.test(String(f?.sinal))) await q("insert into dg_fotos (pedido, titulo, nome, sinal) values ($1, $2, $3, $4) on conflict do nothing", [p.id, p.titulo, txt(f.nome, 80), f.sinal]);
    return { ok: true };
  }
  if (acao === "w_fotos") return { fotos: await q("select titulo, nome, sinal from dg_fotos where pedido <> $1 order by em desc limit 120 offset $2", [p.id, Math.max(0, Math.min(5000, Number(b.pula) || 0))]) }; // fotos que já saíram em outros pedidos
  if (acao === "w_passo") {
    const passo = txt(b.passo, 160), ult = (p.evolucao ?? []).filter((x: any) => x.rodada === p.rodada).at(-1), etapa = ETAPAS.slice(1, 5).includes(b.etapa) ? b.etapa : ETAPAS.slice(1, 5).includes(ult?.etapa) ? ult.etapa : "estudo", base = `artes/${p.id}/r${p.rodada}/`, previa = typeof b.previa === "string" && b.previa.startsWith(base) && !b.previa.includes("..") && /\.jpg$/.test(b.previa) && await chegou(b.previa) ? b.previa : undefined;
    const up = ok(await sb.from("dg_pedidos").update({ status: p.rodada > 1 ? "ajuste" : "producao", ...(passo ? { passo } : {}), atualizado_em: agora() }).eq("id", p.id).in("status", ["fila", "producao", "ajuste"]).select("id")) as any[];
    if (up.length && (passo || previa)) await anota(p, etapa, passo || p.passo || "Montando a arte", previa); return { ok: true };
  }
  if (acao === "w_envio") return envioDe(p.id, b, `artes/${p.id}/r${p.rodada}/${nomeSeguro(b.nome)}`);
  if (acao === "w_pronto") {
    const base = `artes/${p.id}/r${p.rodada}/`, lista = (Array.isArray(b.artes) ? b.artes : []).slice(0, 12).map((a: any) => ({ nome: txt(a?.nome, 80) || "Arte", formato: txt(a?.formato, 30), w: Number(a?.w) || 0, h: Number(a?.h) || 0, rodada: p.rodada, tipo: "imagem", path: String(a?.png ?? ""), projeto: String(a?.projeto ?? "") }));
    const vieram = await Promise.all(lista.flatMap((a: any) => [a.path, a.projeto]).map((x: string) => x.startsWith(base) && !x.includes("..") ? chegou(x) : false));
    if (!lista.length || vieram.includes(false)) falha("Envie PNG e projeto de cada arte antes de concluir."); await vieramPecas(p.id, b.pecas);
    ok(await sb.from("dg_pedidos").update({ status: "pronto", passo: "", artes: [...p.artes.filter((a: any) => a.rodada !== p.rodada), ...lista], mensagens: [...p.mensagens, { de: "claude", texto: txt(b.texto, 3000) || "Arte pronta.", em: agora(), rodada: p.rodada }], atualizado_em: agora() }).eq("id", p.id).select("id")); await anota(p, "pronto", "Arte pronta");
    await avisa(p.dono, { titulo: p.rodada > 1 ? "Mudança pronta" : "Arte pronta", texto: p.titulo, url: `./#arte/${p.id}`, tag: p.id });
    return { ok: true };
  }
  if (acao === "w_erro") { const t = txt(b.texto, 1500) || "Não deu para concluir."; ok(await sb.from("dg_pedidos").update({ status: "erro", passo: t, atualizado_em: agora() }).eq("id", p.id).select("id")); await anota(p, "erro", t.slice(0, 300)); await avisa(p.dono, { titulo: "Um pedido precisa de você", texto: `${p.titulo}: ${t.slice(0, 120)}`, url: `./#arte/${p.id}`, tag: p.id }); return { ok: true }; }
  if (acao === "w_ficha") { // o que o Claude leu na referência fica guardado para o próximo pedido com ela
    const t = txt(b.texto, 6000), meu = [...p.anexos, ...p.mensagens.flatMap((m: any) => m.anexos ?? [])].some((x: any) => x.path === b.path && ehRef(x)); if (!meu || t.length < 40) falha("Ficha ou referência inválida."); await q("update dg_referencias set notas = $2 where path = $1", [b.path, t]); return { ok: true };
  }
  if (acao === "w_licao") {
    const t = txt(b.texto, 500), tema = TEMAS.includes(b.tema) ? b.tema : "geral"; if (t.length < 8) falha("Escreva a lição.");
    if ((await q("select texto from dg_licoes")).some((l) => chaveTxt(l.texto) === chaveTxt(t))) return { ok: true, repetida: true };
    await q("insert into dg_licoes (texto, tema, titulo, pedido) values ($1, $2, $3, $4)", [t, tema, p.titulo, p.id]); return { ok: true };
  }
  return falha("Ação desconhecida.");
}

async function atende(req: Request, b: any) {
  const acao = String(b?.acao ?? "");
  if (acao.startsWith("w_")) return claude(acao, b);
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || "?";
  const email = txt(b.email, 160).toLowerCase(), senha = typeof b.senha === "string" ? b.senha.slice(0, 200) : "";
  if (acao === "ativar" || acao === "cadastrar") {
    await freio("cad:" + ip, 10);
    const nome = txt(b.nome, 80);
    if (!nome || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) falha("Preencha nome e e-mail.");
    if (senha.length < 8) falha("A senha precisa de 8 caracteres ou mais.");
    let dono = false;
    if (acao === "ativar") { // código de uso único do dono do site
      const h = await sha(txt(b.codigo, 100)), vale = (process.env.DG_ATIVACAO ?? "").split(",").some((x) => x.length === 64 && igual(x, h));
      if (!vale || !(await q("insert into dg_config (nome, valor) values ($1, 'usado') on conflict do nothing returning nome", ["ativacao:" + h])).length) falha("Este código não vale ou já foi usado.", 403);
      dono = true;
    }
    const { data: u, error } = await sb.from("dg_usuarios").insert({ email, nome, senha: await guardaSenha(senha), admin: dono, aprovado: dono }).select("id,nome,admin").single();
    if (error || !u) { if (dono) await sb.from("dg_config").delete().eq("nome", "ativacao:" + await sha(txt(b.codigo, 100))); falha("Não deu para criar o acesso com esse e-mail."); }
    return dono ? { sessao: await abreSessao(u!.id), quem: u } : { ok: true };
  }
  if (acao === "entrar") {
    await freio("ent:" + ip, 30); await freio("ent:" + email, 10);
    const u = (await sb.from("dg_usuarios").select("*").eq("email", email).maybeSingle()).data;
    const certo = await confere(senha, u?.senha ?? "0".repeat(32) + ":" + "0".repeat(64));
    if (!u || !certo) falha("E-mail ou senha incorretos.", 401);
    if (!u.aprovado) falha("Seu acesso ainda não foi liberado.", 403);
    if (trazida(u.senha)) await sb.from("dg_usuarios").update({ senha: await guardaSenha(senha) }).eq("id", u.id);
    await sb.from("dg_tentativas").delete().eq("chave", "ent:" + email); await sb.from("dg_sessoes").delete().lt("expira", agora());
    return { sessao: await abreSessao(u.id), quem: { id: u.id, nome: u.nome, admin: u.admin } };
  }

  const hs = await sha(String(b.sessao ?? "")), eu = (await q("select u.id, u.nome, u.admin from dg_sessoes s join dg_usuarios u on u.id = s.usuario where s.hash = $1 and s.expira > now() and u.aprovado", [hs]))[0] ?? falha("Entre de novo.", 401);
  const meuPedido = async (id: unknown) => { const p = (await sb.from("dg_pedidos").select("*").eq("id", uuid(id)).maybeSingle()).data; if (!p || p.arquivado || (p.dono !== eu.id && !eu.admin)) falha("Arte não encontrada.", 404); return p; };
  const cabe = async () => { if (await uso() > LIMITE) falha("O espaço do site está cheio. Apague pedidos antigos para liberar.", 507); };

  const apagaPedido = async (p: any) => {
    if (["producao", "fila", "ajuste"].includes(p.status) && Date.now() - +new Date(p.atualizado_em) < 45 * 60e3) falha("Espere terminar para apagar.");
    const ps = [...new Set([...p.anexos.map((a: any) => a.path), ...p.mensagens.flatMap((m: any) => (m.anexos ?? []).map((a: any) => a.path))].filter(Boolean))] as string[];
    await apagar([...await semUso(ps, p.id), ...await daPasta(`artes/${p.id}`)]); await sb.from("dg_pedidos").delete().eq("id", p.id);
  };

  switch (acao) {
    case "sair": if (enderecoBom(b.endpoint)) await q("delete from dg_avisos where endpoint = $1 and usuario = $2", [b.endpoint, eu.id]); await sb.from("dg_sessoes").delete().eq("hash", hs); return { ok: true };
    case "listar": {
      const ps = await q("select p.id, p.titulo, p.status, p.passo, p.identidade, p.formatos, p.rodada, p.evolucao, p.artes, p.criado_em, p.atualizado_em, p.aprovada, p.dono, u.nome as autor from dg_pedidos p left join dg_usuarios u on u.id = p.dono where not p.arquivado and ($1 or p.dono = $2) order by p.atualizado_em desc limit 60", [eu.admin, eu.id]), ult = (p: any) => p.artes.at(-1) && p.artes.find((a: any) => a.rodada === p.artes.at(-1).rodada), evo = (p: any) => (p.evolucao ?? []).filter((x: any) => x.rodada === p.rodada), u = await links([...ps.map(ult).filter(Boolean).map((a: any) => a.path), ...ps.flatMap(evo).map((x: any) => x.previa).filter(Boolean)]);
      const peso = Object.fromEntries((await q("select split_part(path, '/', 2) as id, sum(tam) as n from dg_arquivos where starts_with(path, 'artes/') group by 1")).map((x) => [x.id, Number(x.n)]));
      const ids = ok(await sb.from("dg_identidades").select("id,nome,cores,arquivos").order("criado_em")) as any[], refs = await q("select id, nome, path, notas <> '' as lida from dg_referencias order by criado_em desc limit 200"), ur = await links(refs.map((x) => x.path));
      return { quem: eu, esperando: eu.admin ? (await q("select count(*)::int as n from dg_usuarios where not aprovado"))[0].n : 0, ligado: !!process.env.DG_ROTINA_TOKEN, uso: await uso(), limite: LIMITE, referencias: refs.map((x) => ({ ...x, url: ur[x.path] })), pedidos: ps.map(({ autor, dono, artes, ...p }: any) => { const a = ult({ artes }); return { ...p, peso: peso[p.id] ?? 0, evolucao: evo(p).map((x: any) => (x.previa ? { ...x, previa: u[x.previa] ?? null } : x)), n: artes.length, por: dono === eu.id ? null : autor ?? null, capa: a ? { url: u[a.path], w: a.w, h: a.h } : null }; }), identidades: await Promise.all(ids.map(async (i) => ({ ...i, arquivos: await comUrl(i.arquivos) }))) };
    }
    case "ver": { const { worker_token: _w, dono: _d, ...p } = await meuPedido(b.pedido), us = await links(p.artes.map((a: any) => a.projeto).filter(Boolean)); return { pedido: { ...p, pecas: await pecasDe(p.id), evolucao: await comPrevia(p.evolucao ?? []), artes: (await comUrl(p.artes)).map((a: any) => ({ ...a, projetoUrl: us[a.projeto] ?? null })), anexos: await comUrl(p.anexos), mensagens: await Promise.all(p.mensagens.map(async (m: any) => ({ ...m, anexos: await comUrl(m.anexos ?? []) }))) } }; }
    case "enviar": { await cabe(); const tam = Number(b.tam); if (!(tam > 0 && tam <= 40 * 2 ** 20)) falha("Cada arquivo pode ter até 40 MB."); if (!/\.(png|jpe?g|webp|avif|svg|psd|ttf|otf|woff2?|pdf|estudio)$/i.test(String(b.nome))) falha("Tipo de arquivo não aceito."); return subir(`envios/${eu.id}/${crypto.randomUUID()}/${nomeSeguro(b.nome)}`, tam); }
    case "criar": {
      const pedido = txt(b.pedido, 8000); if (pedido.length < 8) falha("Conte com um pouco mais de detalhe o que você quer criar.");
      await faxina().catch((e) => console.error("faxina", e.message)); await cabe();
      const { count } = await sb.from("dg_pedidos").select("id", { count: "exact", head: true }).eq("dono", eu.id).gte("criado_em", new Date(Date.now() - 864e5).toISOString()); if ((count ?? 0) >= POR_DIA) falha("Limite de pedidos de hoje atingido.");
      const identidade = b.identidade; if (!["goat", "livre"].includes(identidade)) { const i = (await sb.from("dg_identidades").select("id").eq("id", uuid(identidade)).maybeSingle()).data; if (!i) falha("Escolha a identidade visual."); }
      const formatos = (Array.isArray(b.formatos) ? b.formatos : []).filter((f: any) => FORMATOS.includes(f)).slice(0, 4), titulo = pedido.split(/\n/)[0].replace(/\s+/g, " ").slice(0, 70);
      const p = ok(await sb.from("dg_pedidos").insert({ worker_token: aleat(24), dono: eu.id, titulo, pedido, identidade, formatos: formatos.length ? formatos : ["feed"], estilo: txt(b.estilo, 60), anexos: await anexosDe(b.anexos, eu.id) }).select("*").single()) as any;
      return { id: p.id, ...await disparar(p) };
    }
    case "mudar": {
      const p = await meuPedido(b.pedido), texto = txt(b.texto, 4000); if (texto.length < 3) falha("Escreva o que mudar."); if (!p.artes.length) falha("Esta arte ainda não ficou pronta.");
      const up = ok(await sb.from("dg_pedidos").update({ status: "ajuste", passo: "Na fila", aprovada: null, rodada: p.rodada + 1, mensagens: [...p.mensagens, { de: "voce", texto, anexos: await anexosDe(b.anexos, eu.id), em: agora(), rodada: p.rodada + 1 }], atualizado_em: agora() }).eq("id", p.id).in("status", ["pronto", "erro"]).select("*")) as any[];
      if (!up.length) falha("Espere a arte atual terminar para pedir outra mudança."); return disparar(up[0]);
    }
    case "repetir": { const p = await meuPedido(b.pedido), parado = Date.now() - +new Date(p.atualizado_em) > 45 * 60e3; const up = ok(await sb.from("dg_pedidos").update({ status: p.rodada > 1 ? "ajuste" : "fila", passo: "Na fila", atualizado_em: agora() }).eq("id", p.id).eq("atualizado_em", p.atualizado_em).in("status", parado ? ["erro", "fila", "producao", "ajuste"] : ["erro"]).select("*")) as any[]; if (!up.length) falha("O Claude já está trabalhando nesta arte."); return disparar(up[0]); }
    case "avisoChave": return { chave: await chavePublica() };
    case "avisoLigar": { // este aparelho passa a receber os avisos de quem está com a sessão aberta nele
      const p = txt(b.p256dh, 200), a = txt(b.auth, 80); if (!enderecoBom(b.endpoint) || de64(p).length !== 65 || de64(a).length !== 16) falha("Este navegador não deu um endereço de aviso válido.");
      const novo = !(await q("select 1 from dg_avisos where endpoint = $1 and usuario = $2", [b.endpoint, eu.id])).length; if (novo) await freio("aviso:" + eu.id, 20);
      await q("insert into dg_avisos (endpoint, usuario, p256dh, auth) values ($1, $2, $3, $4) on conflict (endpoint) do update set usuario = $2, p256dh = $3, auth = $4", [b.endpoint, eu.id, p, a]);
      await q("delete from dg_avisos where usuario = $1 and endpoint not in (select endpoint from dg_avisos where usuario = $1 order by criado_em desc limit 10)", [eu.id]);
      return { ok: true, enviado: b.teste === true ? await avisa(eu.id, { titulo: "Avisos ligados", texto: "Você será avisado aqui quando a arte ficar pronta.", url: "./#pedidos", tag: "teste" }, b.endpoint as string) : 0 };
    }
    case "avisoDesligar": await q("delete from dg_avisos where endpoint = $1 and usuario = $2", [txt(b.endpoint, 1200), eu.id]); return { ok: true };
    case "aprovar": { // a pessoa diz que esta versão ficou boa: vira exemplo para as próximas. De novo, desfaz
      const p = await meuPedido(b.pedido); if (p.status !== "pronto" || !p.artes.length) falha("Espere a arte terminar."); const r = b.sim === false ? null : p.artes.at(-1).rodada; await q("update dg_pedidos set aprovada = $2 where id = $1", [p.id, r]); return { ok: true, aprovada: r };
    }
    case "manualEnvio": { const p = await meuPedido(b.pedido); if (p.status !== "pronto") falha("Espere a arte terminar."); await cabe(); return envioDe(p.id, b, `artes/${p.id}/manual/${crypto.randomUUID()}-${nomeSeguro(b.nome)}`); }
    case "manualSalvar": { // versão ajustada à mão no editor vira a versão atual
      const p = await meuPedido(b.pedido), base = `artes/${p.id}/manual/`, veio = await Promise.all([b.png, b.projeto].map((x) => typeof x === "string" && x.startsWith(base) && !x.includes("..") ? chegou(x) : false)); if (veio.includes(false)) falha("O envio não terminou. Tente de novo."); await vieramPecas(p.id, b.pecas);
      const velha = p.artes.find((a: any) => a.path === b.origem) ?? p.artes.at(-1), r = p.rodada + 1, irmas = p.artes.filter((a: any) => a.rodada === velha?.rodada).map((a: any) => a === velha ? { ...a, path: b.png, projeto: b.projeto, w: Number(b.w) || a.w, h: Number(b.h) || a.h, rodada: r } : { ...a, rodada: r });
      const up = ok(await sb.from("dg_pedidos").update({ rodada: r, aprovada: null, artes: [...p.artes, ...irmas], mensagens: [...p.mensagens, { de: "voce", texto: "Ajuste feito à mão no editor" + (txt(b.mudou, 900) ? ": " + txt(b.mudou, 900) : "."), manual: true, em: agora(), rodada: r }], atualizado_em: agora() }).eq("id", p.id).eq("status", "pronto").eq("rodada", p.rodada).select("id")) as any[]; if (!up.length) falha("A arte mudou enquanto você editava. Baixe sua versão e abra de novo."); return { ok: true };
    }
    case "apagar": await apagaPedido(await meuPedido(b.pedido)); return { ok: true };
    case "apagarVarios": { // até 10 por vez; o que está sendo feito agora fica
      let apagados = 0, ficaram = 0; for (const id of [...new Set((Array.isArray(b.pedidos) ? b.pedidos : []).slice(0, 10).map(String))]) try { await apagaPedido(await meuPedido(id)); apagados++; } catch (e) { if (!(e instanceof Falha)) throw e; ficaram++; }
      return { apagados, ficaram, uso: await uso() };
    }
    case "referenciaApagar": { const r = (await q("select * from dg_referencias where id = $1", [uuid(b.id)]))[0]; if (!r || (r.dono !== eu.id && !eu.admin)) falha("Referência não encontrada.", 404); await q("delete from dg_referencias where id = $1", [r.id]); await apagar(await semUso([r.path], "")); return { ok: true }; }
    case "identidadeNova": { const nome = txt(b.nome, 60); if (!nome) falha("Dê um nome à identidade."); const cores = Object.fromEntries(["principal", "fundo", "texto"].map((k) => [k, /^#[0-9a-f]{6}$/i.test(b.cores?.[k]) ? b.cores[k] : "#111111"])); const i = ok(await sb.from("dg_identidades").insert({ dono: eu.id, nome, cores, notas: txt(b.notas, 2000), arquivos: itens(b.arquivos, eu.id).filter((x: any) => x.path) }).select("id").single()) as any; return { id: i.id }; }
    case "identidadeApagar": { const i = (await sb.from("dg_identidades").select("*").eq("id", uuid(b.id)).maybeSingle()).data; if (!i || (i.dono !== eu.id && !eu.admin)) falha("Identidade não encontrada.", 404); const ps = i.arquivos.map((a: any) => a.path); await apagar(ps); await sb.from("dg_identidades").delete().eq("id", i.id); return { ok: true }; }
    case "senha": { const u = ok(await sb.from("dg_usuarios").select("senha").eq("id", eu.id).single()) as any; await freio("senha:" + eu.id, 10); if (!await confere(senha, u.senha)) falha("A senha atual não confere."); const n = typeof b.nova === "string" ? b.nova.slice(0, 200) : ""; if (n.length < 8) falha("A senha nova precisa de 8 caracteres ou mais."); await sb.from("dg_usuarios").update({ senha: await guardaSenha(n) }).eq("id", eu.id); await sb.from("dg_sessoes").delete().eq("usuario", eu.id).neq("hash", hs); return { ok: true }; }
    case "licoes": return { licoes: await q("select id, texto, tema, titulo, criado_em from dg_licoes order by criado_em desc") };
  }
  if (!eu.admin) falha("Ação não permitida.", 403);
  switch (acao) {
    case "licaoApagar": await sb.from("dg_licoes").delete().eq("id", uuid(b.id)); return { ok: true };
    case "pessoas": return { pessoas: ok(await sb.from("dg_usuarios").select("id,nome,email,admin,aprovado").order("criado_em")) };
    case "criarAcesso": { // quem administra cria o acesso já liberado; nunca cria outro administrador
      const nome = txt(b.nome, 80); if (!nome || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) falha("Preencha nome e e-mail."); if (senha.length < 8) falha("A senha precisa de 8 caracteres ou mais.");
      if ((await q("select 1 from dg_usuarios where email = $1", [email])).length) falha("Já existe um acesso com esse e-mail. Se ele está esperando, toque em Liberar.");
      ok(await sb.from("dg_usuarios").insert({ email, nome, senha: await guardaSenha(senha), admin: false, aprovado: true }).select("id")); return { ok: true };
    }
    case "liberar": ok(await sb.from("dg_usuarios").update({ aprovado: true }).eq("id", uuid(b.id)).select("id")); return { ok: true };
    case "remover": if (b.id === eu.id) falha("Você não pode remover o próprio acesso."); await sb.from("dg_usuarios").delete().eq("id", uuid(b.id)).eq("admin", false); return { ok: true };
  }
  return falha("Ação desconhecida.");
}

async function entrada(req: Request): Promise<Response> {
  const h = { ...cors(req), "Content-Type": "application/json", "Cache-Control": "no-store" }, r = (o: unknown, s = 200) => new Response(JSON.stringify(o), { status: s, headers: h });
  if (req.method === "OPTIONS") return new Response(null, { headers: h });
  if (req.method !== "POST") return r({ erro: "Use POST." }, 405);
  try { const t = await req.text(); if (t.length > 200000) return r({ erro: "Pedido grande demais." }, 413); return r(await atende(req, JSON.parse(t))); }
  catch (e) { if (e instanceof Falha) return r({ erro: e.message }, e.status); console.error((e as Error).message); return r({ erro: "Não deu para concluir agora. Tente de novo." }, 500); }
}
export const maxDuration = 30;
export { entrada as GET, entrada as POST, entrada as OPTIONS };
