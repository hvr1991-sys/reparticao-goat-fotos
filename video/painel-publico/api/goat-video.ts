// API do painel (Vercel; banco no Neon, arquivos no Cloudflare R2): única porta do painel público de produção (senha conferida aqui, no servidor).
// Ações do painel levam {senha}; ações "w_*" são da sessão do Claude e levam {pedido, token} (worker_token do pedido).
import webpush from "web-push";
import { ed, listarR2, sb } from "./_sb.js";

const BUCKET = ""; // o bucket é o do editor da vez (ed() em _sb.ts)
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info, range",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
const fail = (m: string, s = 400) => json({ erro: m }, s);
const txt = (v: unknown, max: number) => (typeof v === "string" ? v.trim().slice(0, max) : "");
const https = (v: unknown) => (typeof v === "string" && /^https:\/\/\S+$/i.test(v.trim()) ? v.trim().slice(0, 1000) : null);
const safeName = (n: unknown) => (txt(n, 120).normalize("NFD").replace(/[^\w.\-]+/g, "_") || "arquivo");

type Quem = { id: string; nome: string; admin: boolean };
async function entrar(login: unknown, senha: unknown): Promise<Quem | null> {
  const { data, error } = await sb.rpc("goat_login", { p_login: typeof login === "string" ? login : "", p_senha: typeof senha === "string" ? senha : "" });
  if (error) throw new Error(/Muitas tentativas|aguardando/.test(error.message) ? error.message : "Falha ao conferir a senha.");
  return data?.[0] ?? null;
}
const erroSql = (e: any) => fail(String(e?.message ?? "").match(/^(A senha|E-mail|Esse e-mail|Escreva o nome|Muitos cadastros)[^\n]*/)?.[0] ?? "Não deu para salvar.");

// itens de bruto/apoio: {url,nome} ou {path,nome,tipo} (path só dentro de uploads/)
function itens(v: unknown) {
  if (!Array.isArray(v)) return [];
  return v.slice(0, 50).map((i: any) => {
    const nome = txt(i?.nome, 200);
    if (typeof i?.path === "string" && /^uploads\/[0-9a-f-]{36}\/[\w.\-]+$/.test(i.path)) return { path: i.path, nome, tipo: txt(i?.tipo, 100) };
    const url = https(i?.url);
    return url ? { url, nome: nome || url } : null;
  }).filter(Boolean);
}

// configuração da tarja da edição rápida (editor do painel): números limitados, arquivos só de uploads/
const num = (v: unknown, a: number, z: number, d: number) => { const n = Number(v); return Number.isFinite(n) ? Math.min(z, Math.max(a, n)) : d; };
const arq = (v: unknown) => (itens([v]) as any[])[0]?.path ? (itens([v]) as any[])[0] : null;
// cortes da linha do tempo: trechos que ficam, em segundos do original, em ordem e sem sobrepor
function cortesCfg(v: unknown) {
  if (!Array.isArray(v) || !v.length || v.length > 300) return null;
  const out: number[][] = [];
  for (const c of v) {
    const a = num((c as any)?.[0], 0, 36000, NaN), b = num((c as any)?.[1], 0, 36000, NaN);
    if (!(b - a >= 0.1) || (out.length && a < out[out.length - 1][1])) return null;
    out.push([a, b]);
  }
  return out;
}
// linha do tempo (as duas edições): vídeos na ordem em que entraram, pedaços [{f,a,b,vel}] em segundos de cada vídeo,
// marcadores e camadas por cima (texto/imagem = PNG do quadro inteiro; vídeo = arquivo com posição e largura)
function linhaCfg(t: any) {
  if (!t || typeof t !== "object") return null;
  const fontes = (Array.isArray(t.fontes) ? t.fontes : []).slice(0, 20).map((f: any) => ({ nome: txt(f?.nome, 200), ref: txt(f?.ref, 1000), dur: num(f?.dur, 0, 36000, 0) }));
  const seq = (Array.isArray(t.seq) ? t.seq : []).slice(0, 500).map((c: any) => ({ f: Math.round(num(c?.f, 0, 19, 0)), a: num(c?.a, 0, 36000, 0), b: num(c?.b, 0, 36000, 0), vel: num(c?.vel, 0.25, 4, 1) }))
    .filter((c: any) => c.f < fontes.length && c.b - c.a >= 0.05);
  const marcas = (Array.isArray(t.marcas) ? t.marcas : []).slice(0, 100).map((m: any) => ({ t: num(m?.t, 0, 36000, 0), texto: txt(m?.texto, 200) }));
  const camadas = (Array.isArray(t.camadas) ? t.camadas : []).slice(0, 30).map((c: any) => ({
    tipo: ["texto", "img", "video"].includes(c?.tipo) ? c.tipo : "texto", arq: arq(c?.arq), fonte: arq(c?.fonte),
    T0: num(c?.T0, 0, 36000, 0), T1: num(c?.T1, 0, 36000, 0), x: num(c?.x, -1, 2, 0.5), y: num(c?.y, -1, 2, 0.5), w: num(c?.w, 0.02, 3, 0.5),
    texto: txt(c?.texto, 300), tam: num(c?.tam, 8, 600, 90), cor: txt(c?.cor, 20), fundo: txt(c?.fundo, 20),
  })).filter((c: any) => c.arq && c.T1 - c.T0 >= 0.1);
  return seq.length ? { fontes, seq, marcas, camadas } : null;
}
function tarjaCfg(t: any) {
  if (!t || typeof t !== "object") return null;
  const modelo = ["aspas", "simples", "dividida", "dividida-sem", "sem"].includes(t.modelo) ? t.modelo : "simples";
  const textos = (Array.isArray(t.textos) ? t.textos : []).slice(0, 2).map((x: any) => ({
    t: txt(x?.t, 300), dx: num(x?.dx, -2000, 3000, 0), dy: num(x?.dy, -2000, 3000, 0), tam: num(x?.tam, 8, 400, 80), cor: x?.cor === "amarelo" ? "amarelo" : "branco",
  }));
  const camada = arq(t.camada);
  if (!camada) return null;
  const cortes = t.cortes == null ? null : cortesCfg(t.cortes);
  if (t.cortes != null && !cortes) return null;
  return {
    modelo, textos, tx: num(t.tx, -2000, 2000, 0), ty: num(t.ty, -2000, 2500, 0), ts: num(t.ts, 10, 300, 100),
    mx: num(t.mx, -500, 2000, 874), my: num(t.my, -500, 2400, 150), mw: num(t.mw, 10, 1080, 150),
    legY: num(t.legY, 0, 1920, 1250), legTam: num(t.legTam, 16, 200, 64), legCor: t.legCor === "amarelo" ? "amarelo" : "branco",
    vz: num(t.vz, 50, 250, 100), vx: num(t.vx, -1920, 1920, 0), vy: num(t.vy, -1920, 1920, 0),
    legEstilo: t.legEstilo === "caixa" ? "caixa" : "palavra", cxL: num(t.cxL, 100, 1920, 980), cxA: num(t.cxA, 40, 800, 160),
    inicio: num(t.inicio, 0, 3600, 0), duracao: num(t.duracao, 0, 3600, 6), corte: num(t.corte, 200, 1720, 960),
    faixa: Array.isArray(t.faixa) ? [num(t.faixa[0], -2000, 3000, 0), num(t.faixa[1], -2000, 3000, 0)] : null,
    camada, fixo: arq(t.fixo), foto: modelo.startsWith("dividida") ? arq(t.foto) : null,
    ...(linhaCfg(t) ?? { fontes: null, seq: null, marcas: null, camadas: null }),
    cortes, durFonte: cortes ? num(t.durFonte, 0, 36000, 0) : null, formato: t.formato === "16:9" ? "16:9" : "9:16", vinheta: t.formato === "16:9" && t.vinheta === true, quadro: t.formato === "16:9" ? null : quadroCfg(t.quadro),
  };
}
// enquadramento 9:16 de vídeo deitado: [[segundo da fonte, centro 0–1, modo s|l|c]], em ordem
function quadroCfg(q: any) {
  if (!Array.isArray(q) || !q.length) return null;
  const l = q.slice(0, 600).filter((k: any) => Array.isArray(k)).map((k: any) => [num(k[0], 0, 36000, 0), num(k[1], 0, 1, 0.5), ["s", "l", "c"].includes(k[2]) ? k[2] : "s"]);
  l.sort((a: any, b: any) => a[0] - b[0]);
  return l.length ? l : null;
}
// análise de lance: o que destacar, momentos marcados no quadro (x e y de 0 a 1), formato e textos. Nada além do que o dono escreveu
function lanceCfg(l: any) {
  if (!l || typeof l !== "object") return null;
  const destacar = txt(l.destacar, 2000);
  const momentos = (Array.isArray(l.momentos) ? l.momentos : []).slice(0, 12).map((m: any) => ({
    t: num(m?.t, 0, 36000, 0), texto: txt(m?.texto, 80),
    pontos: (Array.isArray(m?.pontos) ? m.pontos : []).slice(0, 8).map((p: any) => ({ x: num(p?.x, 0, 1, 0.5), y: num(p?.y, 0, 1, 0.5), lado: p?.lado === "rival" ? "rival" : "nosso" })),
  })).sort((a: any, b: any) => a.t - b.t);
  return { destacar, momentos, formato: l.formato === "16:9" ? "16:9" : "9:16", titulo: txt(l.titulo, 60), nomes: txt(l.nomes, 300), rodada: 1, mudancas: [], resumo: [], previas: [], aprovado: null };
}
// apaga do bucket o que nenhum pedido ativo usa (prévias do Instagram abandonadas, envios de pedidos não enviados); 24h de folga para quem ainda está montando o pedido
const ultimaLimpeza: Record<string, number> = {}; // por editor
const limparOrfaos = async () => {
  if (Date.now() - (ultimaLimpeza[ed().id] ?? 0) < 3600e3) return;
  ultimaLimpeza[ed().id] = Date.now();
  const { data } = await sb.rpc("goat_orfaos", { horas: 24 });
  if (data?.length) await sb.storage.from(BUCKET).remove(data as string[]);
};
const arquivosTarja = (t: any) => (t ? [t.camada, t.fixo, t.foto, t.proxy, ...(t.camadas ?? []).flatMap((c: any) => [c.arq, c.fonte])].filter((i: any) => i?.path) : []);
// camadas com link assinado (a sessão do Claude baixa; o painel mostra na reedição)
const camadasUrl = (l: any) => Promise.all((l ?? []).map(async (c: any) => ({ ...c, ...Object.fromEntries(await Promise.all(["arq", "fonte"].filter((k) => c[k]?.path).map(async (k) => [k, { ...c[k], url: await assinar(c[k].path, 6 * 3600) }]))) })));

// Vídeo do Drive para a prévia/linha do tempo do painel: o navegador não lê o Drive direto (CORS), então a função
// repassa os bytes (com Range, para o player pular para qualquer ponto). Só com assinatura curta, nunca proxy aberto.
const enc = new TextEncoder();
async function hmac(msg: string) {
  const k = await crypto.subtle.importKey("raw", enc.encode(process.env.GOAT_SEGREDO!), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(msg)))].map((x) => x.toString(16).padStart(2, "0")).join("");
}
const driveId = (u: unknown) => (typeof u === "string" ? (u.match(/\/file\/d\/([\w-]{10,})|[?&]id=([\w-]{10,})/) ?? []).slice(1).find(Boolean) ?? null : null);
async function driveSrc(url: unknown) {
  const id = driveId(url); if (!id) return null;
  const exp = Math.floor(Date.now() / 1000) + 12 * 3600;
  return `${ed().api}?drive=${id}&exp=${exp}&sig=${await hmac(`${id}.${exp}`)}`;
}
async function driveVideo(req: Request) {
  const q = new URL(req.url).searchParams, id = q.get("drive") ?? "", exp = Number(q.get("exp"));
  if (!/^[\w-]{10,}$/.test(id) || !(exp > Date.now() / 1000) || q.get("sig") !== (await hmac(`${id}.${exp}`))) return fail("Link da prévia expirado: recarregue o painel.", 403);
  const range = req.headers.get("range");
  const r = await fetch(`https://drive.usercontent.google.com/download?id=${id}&export=download&confirm=t`, { headers: range ? { Range: range } : {} });
  const tipo = r.headers.get("content-type") ?? "";
  if (!r.ok || tipo.startsWith("text/html")) { await r.body?.cancel(); return fail("O Drive não liberou o vídeo: deixe o link como \"qualquer pessoa com o link\".", 502); }
  const h = new Headers({ ...CORS, "Access-Control-Expose-Headers": "Content-Length, Content-Range, Accept-Ranges", "Accept-Ranges": "bytes", "Cache-Control": "private, max-age=3600",
    "Content-Type": /^video\/(mp4|webm)/.test(tipo) ? tipo : "video/mp4" }); // .mov do iPhone: o Chrome toca como mp4
  for (const k of ["content-length", "content-range"]) { const v = r.headers.get(k); if (v) h.set(k, v); }
  return new Response(r.body, { status: r.status, headers: h });
}

// Vídeo de post do X para a prévia do painel (mesmo motivo do Drive): endereço público do vídeo pela api.fxtwitter.com,
// repassado com assinatura curta e só de servidores de mídia do X.
const xId = (u: unknown) => (typeof u === "string" ? u.match(/(?:x|twitter)\.com\/[^/]+\/status(?:es)?\/(\d+)/)?.[1] ?? null : null);
async function xSrc(url: unknown) {
  const id = xId(url); if (!id) return null;
  const r = await fetch(`https://api.fxtwitter.com/status/${id}`, { headers: { "User-Agent": "GoatPainel/1.0" } });
  const v = (await r.json().catch(() => ({})))?.tweet?.media?.videos?.[0]?.url;
  if (typeof v !== "string" || !/^https:\/\/video\.twimg\.com\//.test(v)) return null;
  const exp = Math.floor(Date.now() / 1000) + 6 * 3600;
  return `${ed().api}?midia=${encodeURIComponent(v)}&exp=${exp}&sig=${await hmac(`m.${v}.${exp}`)}`;
}
async function midiaVideo(req: Request) {
  const q = new URL(req.url).searchParams, v = q.get("midia") ?? "", exp = Number(q.get("exp"));
  if (!/^https:\/\/video\.twimg\.com\//.test(v) || !(exp > Date.now() / 1000) || q.get("sig") !== (await hmac(`m.${v}.${exp}`))) return fail("Link da prévia expirado: recarregue o painel.", 403);
  const range = req.headers.get("range");
  const r = await fetch(v, { headers: range ? { Range: range } : {} });
  if (!r.ok) { await r.body?.cancel(); return fail("O X não liberou o vídeo para a prévia.", 502); }
  const h = new Headers({ ...CORS, "Access-Control-Expose-Headers": "Content-Length, Content-Range, Accept-Ranges", "Accept-Ranges": "bytes", "Cache-Control": "private, max-age=3600", "Content-Type": "video/mp4" });
  for (const k of ["content-length", "content-range"]) { const x = r.headers.get(k); if (x) h.set(k, x); }
  return new Response(r.body, { status: r.status, headers: h });
}

// Instagram/X: o ambiente do Claude não alcança os servidores de mídia (nomes variam), a função busca e guarda no bucket
async function buscarMidia(b: any, path: string) {
  let u: URL;
  try { u = new URL(String(b.url ?? "")); } catch { return fail("Link inválido."); }
  if (u.protocol !== "https:" || !/(^|\.)(cdninstagram\.com|fbcdn\.net|twimg\.com)$/.test(u.hostname)) return fail("Só servidores de mídia do Instagram e do X.");
  const r = await fetch(u, { headers: { "User-Agent": "Mozilla/5.0", Referer: "https://www.instagram.com/" } });
  if (!r.ok || !r.body) return fail(`O servidor do vídeo respondeu ${r.status}.`, 502);
  const tam = Number(r.headers.get("content-length") ?? 0);
  if (tam > 48 * 2 ** 20) { await r.body.cancel(); return fail("Vídeo grande demais para buscar por aqui (> 48 MB)."); }
  const { data: up, error } = await sb.storage.from(BUCKET).createSignedUploadUrl(path, { upsert: true });
  if (error) return fail(error.message, 500);
  const put = await fetch(up.signedUrl, { method: "PUT", body: await r.arrayBuffer(), headers: { "Content-Type": r.headers.get("content-type") ?? "video/mp4" } });
  if (!put.ok) return fail(`Não deu para guardar o vídeo (${put.status}).`, 502);
  return json({ path, url: await assinar(path, 3600) });
}

async function assinar(path: string, segundos: number) {
  const { data } = await sb.storage.from(BUCKET).createSignedUrl(path, segundos);
  return data?.signedUrl ?? null;
}

// Avisos no celular/computador: reaproveita as chaves VAPID do painel da Repartição (rg_secrets).
async function avisar(payload: { title: string; body: string; tag: string }, usuarios: (string | null)[]) {
  const { data: sec } = await sb.from("rg_secrets").select("name,value").in("name", ["vapid_subject", "vapid_public", "vapid_private"]);
  const m = Object.fromEntries((sec ?? []).map((r: any) => [r.name, r.value]));
  if (!m.vapid_public || !m.vapid_private) return 0;
  webpush.setVapidDetails(m.vapid_subject, m.vapid_public, m.vapid_private);
  const { data: adms } = await sb.from("goat_usuarios").select("id").eq("admin", true);
  const ids = [...usuarios.filter(Boolean), ...(adms ?? []).map((a: any) => a.id)] as string[];
  const { data: subs } = await sb.from("goat_push_subs").select("endpoint,p256dh,auth").in("usuario", ids.length ? ids : ["00000000-0000-0000-0000-000000000000"]);
  let ok = 0;
  for (const s of subs ?? []) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify({ ...payload, url: ed().site }), { TTL: 60 * 60 * 12, urgency: "high" });
      ok++;
    } catch (e) {
      const code = (e as { statusCode?: number }).statusCode;
      if (code === 404 || code === 410) await sb.from("goat_push_subs").delete().eq("endpoint", s.endpoint);
    }
  }
  return ok;
}

async function dispararClaude(id: string, token: string, titulo: string, extra = "") {
  return rotina(`${extra.includes("lance=") ? "ANÁLISE DE LANCE (siga \"Análise de lance\" do COMO-PRODUZIR.md)" : extra ? "AJUSTE de pedido entregue" : "Novo pedido"} do ${ed().painel}.\npedido=${id}\ntoken=${token}\napi=${ed().api}\ntitulo=${titulo}${extra}`);
}
async function rotina(text: string) {
  const url = process.env.CLAUDE_ROUTINE_URL ?? "https://api.anthropic.com/v1/claude_code/routines/trig_011ECL5ETGdDRZAAsZq693it/fire", key = process.env.CLAUDE_ROUTINE_TOKEN;
  if (!url || !key) return { ok: false, motivo: "A rotina do Claude ainda não foi conectada (falta CLAUDE_ROUTINE_TOKEN na Vercel)." };
  const r = await fetch(url, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  const b = await r.json().catch(() => ({}));
  if (!r.ok) return { ok: false, motivo: `A rotina do Claude recusou o chamado (${r.status}${b?.error?.message ? ": " + b.error.message : ""}).` };
  return { ok: true, sessao: b.claude_code_session_url as string };
}

export async function atender(req: Request): Promise<Response> {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method === "GET" && new URL(req.url).searchParams.has("midia")) return midiaVideo(req).catch(() => fail("Não deu para abrir o vídeo do X.", 502));
  if (req.method === "GET" && new URL(req.url).searchParams.has("drive")) return driveVideo(req).catch(() => fail("Não deu para abrir o vídeo do Drive.", 502));
  if (req.method !== "POST") return fail("Use POST.", 405);
  let b: any;
  try { b = await req.json(); } catch { return fail("JSON inválido."); }
  const acao = String(b?.acao ?? "");

  try {
    // ---------- sessão do Claude que baixa a prévia do Instagram (só baixar, sem pedido) ----------
    if (acao.startsWith("wp_")) {
      const { data: pv } = await sb.from("goat_previas").select("*").eq("id", String(b.previa ?? "")).maybeSingle();
      if (!pv || typeof b.token !== "string" || b.token !== pv.worker_token || pv.status !== "baixando") return fail("Prévia ou token inválido.", 403);
      if (acao === "wp_buscar") return buscarMidia(b, `uploads/${pv.id}/_fonte-${safeName(b.nome)}`);
      if (acao === "wp_upload") {
        const path = `uploads/${pv.id}/instagram.mp4`; // vira o vídeo bruto do pedido (o itens() aceita uploads/<uuid>/...)
        const { data, error } = await sb.storage.from(BUCKET).createSignedUploadUrl(path, { upsert: true });
        if (error) return fail(error.message, 500);
        return json({ path, signedUrl: data.signedUrl });
      }
      if (acao === "wp_fim") {
        const { data: fs } = await sb.storage.from(BUCKET).list(`uploads/${pv.id}`, { limit: 100 });
        const sobra = (fs ?? []).map((o: any) => `uploads/${pv.id}/${o.name}`).filter((x: any) => b.ok !== true || !x.endsWith("/instagram.mp4"));
        if (sobra.length) await sb.storage.from(BUCKET).remove(sobra); // partes de vídeo/áudio já juntadas
        await sb.from("goat_previas").update(b.ok === true ? { status: "pronto", path: `uploads/${pv.id}/instagram.mp4` } : { status: "erro", erro: txt(b.erro, 500) || "O Instagram não liberou o vídeo." }).eq("id", pv.id);
        return json({ ok: true });
      }
      return fail("Ação desconhecida.");
    }

    // ---------- ações da sessão do Claude ----------
    if (acao.startsWith("w_")) {
      const { data: p } = await sb.from("goat_pedidos").select("*").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p || typeof b.token !== "string" || b.token !== p.worker_token) return fail("Pedido ou token inválido.", 403);
      if (acao === "w_pedido") {
        const { data: refs } = await sb.from("goat_referencias").select("id,nome,link,notas,tags").in("id", p.referencias.length ? p.referencias : ["00000000-0000-0000-0000-000000000000"]);
        const comUrl = async (l: any[]) => Promise.all(l.map(async (i) => (i.path ? { ...i, url: await assinar(i.path, 6 * 3600) } : i)));
        const { worker_token: _t, ...pub } = p;
        if (pub.projeto?.arquivo) pub.projeto = { ...pub.projeto, url: await assinar(pub.projeto.arquivo, 6 * 3600) };
        const mosca_arquivo = p.mosca_arquivo?.path ? { ...p.mosca_arquivo, url: await assinar(p.mosca_arquivo.path, 6 * 3600) } : null;
        const tarja = p.tarja ? { ...p.tarja, camadas: p.tarja.camadas ? await camadasUrl(p.tarja.camadas) : null, ...Object.fromEntries(await Promise.all(["camada", "fixo", "foto"].filter((k) => p.tarja[k]?.path).map(async (k) => [k, { ...p.tarja[k], url: await assinar(p.tarja[k].path, 6 * 3600) }]))) } : null;
        const linha = p.linha ? { ...p.linha, camadas: await camadasUrl(p.linha.camadas) } : null;
        const { data: licoes } = await sb.from("goat_licoes").select("texto,titulo,criado_em").order("criado_em");
        return json({ pedido: { ...pub, tarja, linha, bruto: await comUrl(p.bruto), entregas: await comUrl(p.entregas), apoio: await comUrl(p.apoio), mosca_arquivo, ajustes: await Promise.all(p.ajustes.map(async (x: any) => ({ ...x, anexos: await comUrl(x.anexos ?? []), ...(x.linha ? { linha: { ...x.linha, camadas: await camadasUrl(x.linha.camadas) } } : {}) }))) }, referencias: refs ?? [], licoes: licoes ?? [] });
      }
      if (acao === "w_licao") { // aprendizado tirado de um ajuste do dono: vale para todos os próximos pedidos
        const texto = txt(b.texto, 600);
        if (texto.length < 3) return fail("Escreva a lição.");
        const { error } = await sb.from("goat_licoes").insert({ texto, pedido: p.id, titulo: p.titulo });
        if (error) return fail("Não deu para salvar a lição.", 500);
        return json({ ok: true });
      }
      if (acao === "w_status") {
        const status = ["producao", "pronto", "erro"].includes(b.status) ? b.status : null;
        if (!status) return fail("Status inválido.");
        if (status === "pronto" && p.lance && !p.lance.aprovado) return fail("Análise de lance: o dono ainda não aprovou a prévia (use w_lance).");
        const upd: Record<string, unknown> = { status, notas: txt(b.notas, 4000) || p.notas, atualizado_em: new Date().toISOString() };
        const br = txt(b.projeto?.branch, 200), pasta = txt(b.projeto?.pasta, 200);
        if (/^[\w./-]+$/.test(br) && /^video\/projetos\/[\w.-]+$/.test(pasta)) upd.projeto = { branch: br, pasta };
        const pacote = txt(b.projeto?.arquivo, 300); // EDITA AÍ: projeto guardado no bucket privado, não no repositório (que é público)
        if (pacote.startsWith(`entregas/${p.id}/`)) upd.projeto = { arquivo: pacote };
        await sb.from("goat_pedidos").update(upd).eq("id", p.id);
        if (status !== p.status && status !== "producao") {
          await avisar(status === "pronto"
            ? { title: "Vídeo pronto", body: p.titulo, tag: "goat-" + p.id }
            : { title: "Pedido precisa de ajuda", body: `${p.titulo}: ${txt(b.notas, 120)}`, tag: "goat-" + p.id }, [p.dono]).catch(() => 0);
        }
        return json({ ok: true });
      }
      if (acao === "w_lance") { // análise de lance: guarda o roteiro e as imagens da prévia e pede a aprovação do dono
        if (!p.lance) return fail("Este pedido não é uma análise de lance.");
        const previas = (Array.isArray(b.previas) ? b.previas : []).filter((x: unknown) => typeof x === "string" && x.startsWith(`entregas/${p.id}/`)).slice(0, 12);
        if (!previas.length || !b.roteiro || typeof b.roteiro !== "object" || JSON.stringify(b.roteiro).length > 100000) return fail("Mande roteiro e previas (caminhos do w_upload).");
        const resumo = (Array.isArray(b.resumo) ? b.resumo : []).slice(0, 20).map((r: any) => ({ t: num(r?.t, 0, 36000, 0), texto: txt(r?.texto, 120), detalhe: txt(r?.detalhe, 160) }));
        await sb.from("goat_pedidos").update({ lance: { ...p.lance, roteiro: b.roteiro, resumo, previas, aprovado: null }, status: "aprovar", notas: txt(b.notas, 4000) || "Prévia pronta: confira e aprove.", atualizado_em: new Date().toISOString() }).eq("id", p.id);
        await avisar({ title: "Prévia para aprovar", body: p.titulo, tag: "goat-" + p.id }, [p.dono]).catch(() => 0);
        return json({ ok: true });
      }
      if (acao === "w_upload") {
        const path = `entregas/${p.id}/${safeName(b.nome)}`;
        const { data, error } = await sb.storage.from(BUCKET).createSignedUploadUrl(path, { upsert: true });
        if (error) return fail(error.message, 500);
        return json({ path, signedUrl: data.signedUrl });
      }
      if (acao === "w_buscar") return buscarMidia(b, `entregas/${p.id}/_fonte-${safeName(b.nome)}`); // pasta do pedido: o arquivar apaga junto
      if (acao === "w_entregue") {
        const path = String(b.path ?? "");
        if (!path.startsWith(`entregas/${p.id}/`)) return fail("Caminho inválido.");
        if (txt(b.nome, 200) === "proxy.mp4") { // cópia leve do original para o painel reeditar os cortes (não é entrega)
          if (!p.tarja) return fail("Só pedidos de edição rápida têm cópia leve.");
          await sb.from("goat_pedidos").update({ tarja: { ...p.tarja, proxy: { path, nome: "proxy.mp4" } } }).eq("id", p.id);
          return json({ ok: true });
        }
        const entregas = [...p.entregas.filter((e: any) => e.path !== path), { path, nome: txt(b.nome, 200) || path.split("/").pop() }];
        await sb.from("goat_pedidos").update({ entregas, atualizado_em: new Date().toISOString() }).eq("id", p.id);
        return json({ ok: true });
      }
      return fail("Ação desconhecida.");
    }

    // ---------- cadastro feito pela própria pessoa: entra só depois que o administrador liberar ----------
    if (acao === "cadastrar") {
      const nome = txt(b.nome, 80);
      const { error } = await sb.rpc("goat_criar_usuario", { p_login: txt(b.email, 120), p_nome: nome, p_senha: typeof b.nova === "string" ? b.nova : "", p_aprovado: false });
      if (error) return erroSql(error);
      await avisar({ title: "Novo cadastro no painel", body: `${nome} pediu acesso. Libere em Pedidos → Pessoas.`, tag: "goat-cadastro" }, []).catch(() => 0);
      return json({ ok: true });
    }

    // ---------- ações do painel (login e senha de cada pessoa) ----------
    const quem = await entrar(b.login, b.senha);
    if (!quem) return fail("Login ou senha incorretos.", 401);
    const meu = (p: any) => quem.admin || p?.dono === quem.id; // cada um só vê, baixa e apaga os próprios pedidos

    if (acao === "entrar") return json({ ok: true, nome: quem.nome, admin: quem.admin });

    if (acao === "listar") {
      await limparOrfaos().catch(() => {});
      const [{ data: refs }, { data: peds }] = await Promise.all([
        sb.from("goat_referencias").select("id,nome,link,notas,tags,capa").order("criado_em"),
        (() => { const q = sb.from("goat_pedidos").select("id,titulo,status,notas,entregas,ajustes,mosca,arquivado,criado_em,atualizado_em,tarja,lance,bruto,mosca_arquivo,dono,goat_usuarios(nome)"); return quem.admin ? q : q.eq("dono", quem.id); })().order("criado_em", { ascending: false }).limit(30),
      ]);
      const arqs = await listarR2(), tem = new Set(arqs.map((o) => o.path)); // arquivo que não está mais guardado sai sem link
      const pedidos = await Promise.all((peds ?? []).map(async ({ bruto, mosca_arquivo, goat_usuarios: u, ...p }: any) => ({
        ...p, ajustes: p.ajustes.map(({ linha: _l, ...a }: any) => a), por: quem.admin && p.dono !== quem.id ? u?.nome ?? "(acesso removido)" : undefined, entregas: await Promise.all(p.entregas.filter((e: any) => e.path !== p.tarja?.proxy?.path && !/^previa-/.test(e.nome)).map(async (e: any) => {
          const pv = p.entregas.find((x: any) => x.nome === "previa-" + e.nome); // cópia leve para assistir no painel (gasta bem menos transferência)
          return { nome: e.nome, url: tem.has(e.path) ? await assinar(e.path, 24 * 3600) : null, previa: pv && tem.has(pv.path) ? await assinar(pv.path, 24 * 3600) : undefined };
        })),
        lance: p.lance ? { ...p.lance, roteiro: undefined, previas: await Promise.all((p.arquivado ? [] : p.lance.previas ?? []).map((x: string) => assinar(x, 24 * 3600))) } : undefined,
        // edição rápida: links para a prévia do editor quando o dono reabre as tarjas
        midia: p.tarja && !p.arquivado ? {
          fundo: p.tarja.proxy?.path ? await assinar(p.tarja.proxy.path, 12 * 3600)
            : bruto.find((i: any) => i.path && /^video\//.test(i.tipo)) ? await assinar(bruto.find((i: any) => i.path && /^video\//.test(i.tipo)).path, 12 * 3600)
            : await driveSrc(bruto.find((i: any) => driveId(i.url))?.url) ?? await xSrc(bruto.find((i: any) => xId(i.url))?.url).catch(() => null),
          // vários vídeos na linha do tempo: um endereço por vídeo, na ordem de tarja.fontes
          fundos: (p.tarja.fontes?.length ?? 0) > 1 ? await Promise.all(p.tarja.fontes.map(async (F: any) => {
            const i = bruto.find((x: any) => (x.url && x.url === F.ref) || x.nome === F.ref || x.nome === F.nome);
            return !i ? null : i.path ? await assinar(i.path, 12 * 3600) : (await driveSrc(i.url)) ?? (await xSrc(i.url).catch(() => null));
          })) : undefined,
          camadas: p.tarja.camadas?.length ? await Promise.all(p.tarja.camadas.map((c: any) => (c.fonte?.path ? assinar(c.fonte.path, 12 * 3600) : null))) : undefined,
          foto: p.tarja.foto?.path ? await assinar(p.tarja.foto.path, 12 * 3600) : null,
          mosca: mosca_arquivo?.path ? await assinar(mosca_arquivo.path, 12 * 3600) : null,
        } : undefined,
      })));
      const [{ data: vp }, { data: licoes }] = await Promise.all([sb.from("rg_secrets").select("value").eq("name", "vapid_public").maybeSingle(), sb.from("goat_licoes").select("id,texto,titulo,criado_em").order("criado_em", { ascending: false })]);
      return json({ quem, referencias: refs ?? [], pedidos, licoes: licoes ?? [], uso: arqs.reduce((s, o) => s + o.tam, 0), limite: 10 * 1024 ** 3, vapid: vp?.value ?? null });
    }

    if (acao === "driveVer") { // prévia do vídeo do Drive no painel (edição rápida)
      const src = await driveSrc(b.url);
      if (!src) return fail("Esse não parece um link de arquivo do Google Drive.");
      return json({ src });
    }

    if (acao === "xVer") { // prévia do vídeo de um post do X no painel (edição rápida)
      const src = await xSrc(b.url);
      if (!src) return fail("Não achei vídeo nesse post do X (apagado, privado ou sem vídeo).");
      return json({ src });
    }

    if (acao === "igPrevia") { // prévia de reel/post do Instagram: uma sessão do Claude baixa (1–2 min) e o arquivo vira o bruto
      const url = https(b.url);
      if (!url || !/(^|[/.])instagram\.com\/(reels?|p|tv)\/[\w-]+/.test(url)) return fail("Use o link de um post ou reel do Instagram.");
      const { count } = await sb.from("goat_previas").select("id", { count: "exact", head: true }).eq("dono", quem.id).gte("criado_em", new Date(Date.now() - 864e5).toISOString());
      if ((count ?? 0) >= 30) return fail("Limite de prévias do Instagram do dia atingido: escolha o arquivo do aparelho.");
      const { data: pv, error } = await sb.from("goat_previas").insert({ url, dono: quem.id }).select("id,worker_token").single();
      if (error) return fail("Não deu para pedir a prévia.", 500);
      const r = await rotina(`PRÉVIA do Instagram para o ${ed().painel} (só baixar o vídeo, sem editar nada).\nprevia=${pv.id}\ntoken=${pv.worker_token}\napi=${ed().api}\nurl=${url}`);
      if (!r.ok) { await sb.from("goat_previas").update({ status: "erro", erro: r.motivo }).eq("id", pv.id); return fail(r.motivo!, 502); }
      return json({ id: pv.id });
    }
    if (acao === "igPreviaVer") {
      const { data: pv } = await sb.from("goat_previas").select("id,status,path,erro,dono,criado_em").eq("id", String(b.id ?? "")).maybeSingle();
      if (!pv || (pv.dono !== quem.id && !quem.admin)) return fail("Prévia não encontrada.", 404);
      if (pv.status === "baixando" && Date.now() - Date.parse(pv.criado_em) > 10 * 60e3) return json({ status: "erro", erro: "A prévia do Instagram demorou demais." });
      return json({ status: pv.status, erro: pv.erro, path: pv.path, src: pv.path ? await assinar(pv.path, 12 * 3600) : null });
    }

    if (acao === "apagarLicao") {
      if (!quem.admin) return fail("Só o administrador apaga aprendizados.", 403);
      const id = String(b.id ?? "");
      if (!/^[0-9a-f-]{36}$/.test(id)) return fail("Lição inválida.");
      await sb.from("goat_licoes").delete().eq("id", id);
      return json({ ok: true });
    }

    if (acao === "salvarRef") {
      const nome = txt(b.nome, 120);
      if (!nome) return fail("Dê um nome à referência.");
      const capa = typeof b.capa === "string" && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(b.capa) && b.capa.length <= 400000 ? b.capa : null;
      const tags = Array.isArray(b.tags) ? b.tags.map((t: unknown) => txt(t, 40)).filter(Boolean).slice(0, 10) : [];
      const { data, error } = await sb.from("goat_referencias").insert({ nome, link: https(b.link), notas: txt(b.notas, 2000), tags, capa }).select("id").single();
      if (error) return fail("Não deu para salvar a referência.", 500);
      return json({ id: data.id });
    }

    if (acao === "uploadUrl") {
      const path = `uploads/${crypto.randomUUID()}/${safeName(b.nome)}`;
      const { data, error } = await sb.storage.from(BUCKET).createSignedUploadUrl(path);
      if (error) return fail(error.message, 500);
      return json({ path, signedUrl: data.signedUrl });
    }

    if (acao === "criarPedido") {
      const titulo = txt(b.titulo, 200);
      if (!titulo) return fail("Dê um título ao vídeo.");
      const briefing = txt(b.briefing, 8000), roteiro = txt(b.roteiro, 20000);
      const tarja = b.tarja ? tarjaCfg(b.tarja) : null;
      if (b.tarja && !tarja) return fail("A tarja não foi enviada: tente de novo.");
      if (tarja?.modelo.startsWith("dividida") && !tarja.foto) return fail("Envie a foto da parte de baixo (tela dividida).");
      if (tarja && !itens(b.bruto).length) return fail("Envie o vídeo bruto.");
      const lance = !tarja && b.lance ? lanceCfg(b.lance) : null;
      if (lance) {
        if (itens(b.bruto).length !== 1) return fail("Envie um vídeo do lance.");
        if (lance.destacar.length < 3 && !lance.momentos.length) return fail("Diga o que destacar ou marque um momento.");
        if (b.direito !== true) return fail("Confirme que o canal pode usar esta imagem.");
      }
      if (!tarja && !lance && !briefing && !roteiro) return fail("Escreva o briefing ou cole o roteiro.");
      const refs = Array.isArray(b.referencias) ? b.referencias.filter((r: unknown) => typeof r === "string" && /^[0-9a-f-]{36}$/.test(r)).slice(0, 10) : [];
      const { data: p, error } = await sb.from("goat_pedidos").insert({
        titulo, briefing, roteiro, bruto: itens(b.bruto), apoio: itens(b.apoio), referencias: refs,
        com_legenda: b.comLegenda !== false, sem_legenda: b.semLegenda === true,
        mosca: ["unifor", "goat", "amarelo", "propria", "sem"].includes(b.mosca) ? b.mosca : ed().mosca,
        mosca_arquivo: b.mosca === "propria" ? (itens([b.moscaArquivo]) as any[])[0] ?? null : null,
        tarja, lance, linha: tarja || lance ? null : linhaCfg(b.linha), dono: quem.id, formato: tarja ? tarja.formato : lance ? lance.formato : (["9:16", "4:5", "1:1", "16:9"].includes(b.formato) ? b.formato : "9:16"),
        vinheta: b.vinheta === true && (tarja ? tarja.formato : b.formato) === "16:9",
      }).select("id,worker_token").single();
      if (error) return fail("Não deu para salvar o pedido.", 500);
      const r = await dispararClaude(p.id, p.worker_token, titulo, lance ? "\nlance=previa" : "");
      await sb.from("goat_pedidos").update(r.ok ? { sessao_url: r.sessao } : { status: "erro", notas: r.motivo }).eq("id", p.id);
      return json({ id: p.id, disparado: r.ok, motivo: r.ok ? null : r.motivo });
    }

    if (acao === "lanceResponder") { // dono aprovou a prévia (monta o vídeo) ou pediu mudança (prévia nova)
      const { data: p } = await sb.from("goat_pedidos").select("id,titulo,status,worker_token,arquivado,lance,dono").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p?.lance || !meu(p) || p.arquivado) return fail("Análise não encontrada.", 404);
      const ok = b.ok === true, texto = txt(b.texto, 2000);
      if (!ok && texto.length < 3) return fail("Diga o que mudar na prévia.");
      const lance = { ...p.lance, aprovado: ok ? new Date().toISOString() : null, rodada: ok ? p.lance.rodada : p.lance.rodada + 1, mudancas: ok ? p.lance.mudancas : [...p.lance.mudancas, texto] };
      // troca condicional: dois cliques não disparam duas sessões
      const { data: feito } = await sb.from("goat_pedidos").update({ lance, status: "ajuste", notas: ok ? "Prévia aprovada: montando o vídeo." : "Mudança pedida: " + texto.slice(0, 300), atualizado_em: new Date().toISOString() }).eq("id", p.id).eq("status", "aprovar").select("id");
      if (!feito?.length) return fail("Esta prévia já foi respondida.");
      const r = await dispararClaude(p.id, p.worker_token, p.titulo, ok ? "\nlance=montar" : "\nlance=previa");
      if (!r.ok) await sb.from("goat_pedidos").update({ status: "aprovar", lance: p.lance, notas: r.motivo }).eq("id", p.id); // a prévia continua valendo: dá para tentar de novo
      return json({ disparado: r.ok, motivo: r.ok ? null : r.motivo });
    }

    if (acao === "entregaComoBruto") { // vídeo pronto vira clipe de outro projeto: cópia própria, para arquivar um não apagar o outro
      const { data: p } = await sb.from("goat_pedidos").select("entregas,dono,arquivado").eq("id", String(b.pedido ?? "")).maybeSingle();
      const e = !p || !meu(p) || p.arquivado ? null : p.entregas.find((x: any) => x.nome === b.nome && /\.mp4$/i.test(x.nome));
      if (!e) return fail("Vídeo não encontrado.", 404);
      const path = `uploads/${crypto.randomUUID()}/${safeName(e.nome)}`;
      const { error } = await sb.storage.from(BUCKET).copy(e.path, path);
      if (error) return fail("Não deu para copiar o vídeo: " + error.message, 500);
      return json({ path, nome: e.nome, tipo: "video/mp4", src: await assinar(path, 12 * 3600) });
    }

    if (acao === "pedirAjuste") {
      const texto = txt(b.texto, 4000);
      if (texto.length < 3) return fail("Descreva o ajuste.");
      const novaTarja: any = b.tarja ? tarjaCfg(b.tarja) : null; // reedição de tarjas/textos/cortes da edição rápida
      if (b.tarja && !novaTarja) return fail("A tarja não foi enviada: tente de novo.");
      const { data: p } = await sb.from("goat_pedidos").select("id,titulo,status,worker_token,ajustes,arquivado,tarja,dono").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p || !meu(p)) return fail("Pedido não encontrado.", 404);
      if (p.arquivado) return fail("Este pedido foi arquivado (os arquivos foram apagados): faça um pedido novo.");
      if (!["pronto", "erro"].includes(p.status)) return fail("Espere o pedido atual terminar para pedir outro ajuste.");
      const linha = novaTarja ? null : linhaCfg(b.linha); // montagem feita em cima do vídeo entregue
      const ajustes = [...p.ajustes, { texto, anexos: itens(b.anexos), ...(linha ? { linha } : {}), em: new Date().toISOString() }];
      // só um ajuste por vez: a troca de status é condicional (dois cliques não disparam duas sessões)
      if (novaTarja && !p.tarja) return fail("Este pedido não é de edição rápida.");
      if (novaTarja && p.tarja.proxy) novaTarja.proxy = p.tarja.proxy; // a cópia leve continua valendo
      const { data: ok } = await sb.from("goat_pedidos").update({ ...(novaTarja ? { tarja: novaTarja, formato: novaTarja.formato } : {}), status: "ajuste", ajustes, notas: "Ajuste pedido: " + texto.slice(0, 300), atualizado_em: new Date().toISOString() })
        .eq("id", p.id).in("status", ["pronto", "erro"]).select("id");
      if (!ok?.length) return fail("Este pedido já está em ajuste.");
      if (novaTarja) { // camadas antigas que saíram da tarja: apaga para não ocupar espaço
        const novos = new Set(arquivosTarja(novaTarja).map((i: any) => i.path));
        const velhos = arquivosTarja(p.tarja).map((i: any) => i.path).filter((x: string) => !novos.has(x));
        if (velhos.length) await sb.storage.from(BUCKET).remove(velhos);
      }
      const r = await dispararClaude(p.id, p.worker_token, p.titulo, `\najuste=${ajustes.length}`);
      if (!r.ok) await sb.from("goat_pedidos").update({ status: "erro", notas: r.motivo }).eq("id", p.id);
      return json({ disparado: r.ok, motivo: r.ok ? null : r.motivo });
    }

    if (acao === "avisosInscrever") {
      const sub = b.sub ?? {};
      if (!https(sub.endpoint) || typeof sub.keys?.p256dh !== "string" || typeof sub.keys?.auth !== "string") return fail("Inscrição inválida.");
      await sb.from("goat_push_subs").upsert({ endpoint: https(sub.endpoint), p256dh: sub.keys.p256dh.slice(0, 200), auth: sub.keys.auth.slice(0, 100), usuario: quem.id });
      const n = await avisar({ title: ed().aviso, body: "Avisos ativados neste aparelho.", tag: "goat-teste" }, [quem.id]);
      return json({ ok: true, enviados: n });
    }

    if (acao === "arquivar") {
      const { data: p } = await sb.from("goat_pedidos").select("*").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p || !meu(p)) return fail("Pedido não encontrado.", 404);
      if (!["pronto", "erro", "aprovar"].includes(p.status)) return fail("Só dá para arquivar pedidos prontos ou parados.");
      const { data: ents } = await sb.storage.from(BUCKET).list(`entregas/${p.id}`, { limit: 1000 });
      const paths = [
        ...(ents ?? []).map((o: any) => `entregas/${p.id}/${o.name}`),
        ...[...p.bruto, ...p.apoio, ...p.ajustes.flatMap((a: any) => [...(a.anexos ?? []), ...arquivosTarja(a.linha)]), p.mosca_arquivo, ...arquivosTarja(p.tarja), ...arquivosTarja(p.linha ? { camadas: p.linha.camadas } : null)].filter((i: any) => i?.path).map((i: any) => i.path),
      ];
      if (paths.length) {
        const { error } = await sb.storage.from(BUCKET).remove(paths);
        if (error) return fail("Não deu para apagar os arquivos: " + error.message, 500);
      }
      await sb.from("goat_pedidos").update({ arquivado: true, entregas: [], atualizado_em: new Date().toISOString() }).eq("id", p.id);
      ultimaLimpeza[ed().id] = 0; await limparOrfaos().catch(() => {}); // prévias e sobras vão junto
      return json({ ok: true, apagados: paths.length });
    }

    if (acao === "trocarSenha") {
      const { error } = await sb.rpc("goat_definir_senha", { p_id: quem.id, p_nova: typeof b.nova === "string" ? b.nova : "" });
      return error ? erroSql(error) : json({ ok: true });
    }

    // ---------- acessos (só administrador) ----------
    if (["usuarios", "criarUsuario", "senhaUsuario", "removerUsuario", "liberarUsuario"].includes(acao) && !quem.admin) return fail("Só o administrador cuida dos acessos.", 403);
    if (acao === "usuarios") {
      const { data } = await sb.from("goat_usuarios").select("id,login,nome,admin,aprovado,criado_em").order("criado_em");
      return json({ usuarios: data ?? [] });
    }
    if (acao === "criarUsuario") {
      const nome = txt(b.nome, 80);
      if (!nome) return fail("Escreva o nome da pessoa.");
      const { error } = await sb.rpc("goat_criar_usuario", { p_login: txt(b.email, 120), p_nome: nome, p_senha: typeof b.nova === "string" ? b.nova : "", p_aprovado: true });
      return error ? erroSql(error) : json({ ok: true });
    }
    if (acao === "senhaUsuario") {
      const { error } = await sb.rpc("goat_definir_senha", { p_id: String(b.id ?? ""), p_nova: typeof b.nova === "string" ? b.nova : "" });
      return error ? erroSql(error) : json({ ok: true });
    }
    if (acao === "liberarUsuario") {
      await sb.from("goat_usuarios").update({ aprovado: true }).eq("id", String(b.id ?? ""));
      return json({ ok: true });
    }
    if (acao === "removerUsuario") {
      const id = String(b.id ?? "");
      if (id === quem.id) return fail("Você não pode remover o próprio acesso.");
      await sb.from("goat_usuarios").delete().eq("id", id).eq("admin", false);
      return json({ ok: true });
    }

    return fail("Ação desconhecida.");
  } catch (e) {
    return fail(e instanceof Error ? e.message : "Erro interno.", 500);
  }
}
export const GET = atender, POST = atender, OPTIONS = atender;
