// Função "goat-video": única porta do painel público de produção (senha conferida aqui, no servidor).
// Ações do painel levam {senha}; ações "w_*" são da sessão do Claude e levam {pedido, token} (worker_token do pedido).
import { createClient } from "npm:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const BUCKET = "goat-video";
const FN_URL = `${Deno.env.get("SUPABASE_URL")}/functions/v1/goat-video`;
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
const fail = (m: string, s = 400) => json({ erro: m }, s);
const txt = (v: unknown, max: number) => (typeof v === "string" ? v.trim().slice(0, max) : "");
const https = (v: unknown) => (typeof v === "string" && /^https:\/\/\S+$/i.test(v.trim()) ? v.trim().slice(0, 1000) : null);
const safeName = (n: unknown) => (txt(n, 120).normalize("NFD").replace(/[^\w.\-]+/g, "_") || "arquivo");

async function senhaOk(senha: unknown) {
  const { data, error } = await sb.rpc("goat_senha_ok", { p_senha: typeof senha === "string" ? senha : "" });
  if (error) throw new Error(error.message.includes("Muitas tentativas") ? error.message : "Falha ao conferir a senha.");
  return data === true;
}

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

async function assinar(path: string, segundos: number) {
  const { data } = await sb.storage.from(BUCKET).createSignedUrl(path, segundos);
  return data?.signedUrl ?? null;
}

// Avisos no celular/computador: reaproveita as chaves VAPID do painel da Repartição (rg_secrets).
async function avisar(payload: { title: string; body: string; tag: string }) {
  const { data: sec } = await sb.from("rg_secrets").select("name,value").in("name", ["vapid_subject", "vapid_public", "vapid_private"]);
  const m = Object.fromEntries((sec ?? []).map((r) => [r.name, r.value]));
  if (!m.vapid_public || !m.vapid_private) return 0;
  webpush.setVapidDetails(m.vapid_subject, m.vapid_public, m.vapid_private);
  const { data: subs } = await sb.from("goat_push_subs").select("endpoint,p256dh,auth");
  let ok = 0;
  for (const s of subs ?? []) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify({ ...payload, url: "https://producao-goat.vercel.app/" }), { TTL: 60 * 60 * 12, urgency: "high" });
      ok++;
    } catch (e) {
      const code = (e as { statusCode?: number }).statusCode;
      if (code === 404 || code === 410) await sb.from("goat_push_subs").delete().eq("endpoint", s.endpoint);
    }
  }
  return ok;
}

async function dispararClaude(id: string, token: string, titulo: string, extra = "") {
  const url = Deno.env.get("CLAUDE_ROUTINE_URL") ?? "https://api.anthropic.com/v1/claude_code/routines/trig_011ECL5ETGdDRZAAsZq693it/fire", key = Deno.env.get("CLAUDE_ROUTINE_TOKEN");
  if (!url || !key) return { ok: false, motivo: "A rotina do Claude ainda não foi conectada (falta o segredo CLAUDE_ROUTINE_TOKEN na função)." };
  const text = `${extra ? "AJUSTE de pedido entregue" : "Novo pedido"} do painel GOAT.\npedido=${id}\ntoken=${token}\napi=${FN_URL}\ntitulo=${titulo}${extra}`;
  const r = await fetch(url, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  const b = await r.json().catch(() => ({}));
  if (!r.ok) return { ok: false, motivo: `A rotina do Claude recusou o chamado (${r.status}${b?.error?.message ? ": " + b.error.message : ""}).` };
  return { ok: true, sessao: b.claude_code_session_url as string };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method !== "POST") return fail("Use POST.", 405);
  let b: any;
  try { b = await req.json(); } catch { return fail("JSON inválido."); }
  const acao = String(b?.acao ?? "");

  try {
    // ---------- ações da sessão do Claude ----------
    if (acao.startsWith("w_")) {
      const { data: p } = await sb.from("goat_pedidos").select("*").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p || typeof b.token !== "string" || b.token !== p.worker_token) return fail("Pedido ou token inválido.", 403);
      if (acao === "w_pedido") {
        const { data: refs } = await sb.from("goat_referencias").select("id,nome,link,notas,tags").in("id", p.referencias.length ? p.referencias : ["00000000-0000-0000-0000-000000000000"]);
        const comUrl = async (l: any[]) => Promise.all(l.map(async (i) => (i.path ? { ...i, url: await assinar(i.path, 6 * 3600) } : i)));
        const { worker_token: _t, ...pub } = p;
        const mosca_arquivo = p.mosca_arquivo?.path ? { ...p.mosca_arquivo, url: await assinar(p.mosca_arquivo.path, 6 * 3600) } : null;
        return json({ pedido: { ...pub, bruto: await comUrl(p.bruto), apoio: await comUrl(p.apoio), mosca_arquivo, ajustes: await Promise.all(p.ajustes.map(async (x: any) => ({ ...x, anexos: await comUrl(x.anexos ?? []) }))) }, referencias: refs ?? [] });
      }
      if (acao === "w_status") {
        const status = ["producao", "pronto", "erro"].includes(b.status) ? b.status : null;
        if (!status) return fail("Status inválido.");
        const upd: Record<string, unknown> = { status, notas: txt(b.notas, 4000) || p.notas, atualizado_em: new Date().toISOString() };
        const br = txt(b.projeto?.branch, 200), pasta = txt(b.projeto?.pasta, 200);
        if (/^[\w./-]+$/.test(br) && /^video\/projetos\/[\w.-]+$/.test(pasta)) upd.projeto = { branch: br, pasta };
        await sb.from("goat_pedidos").update(upd).eq("id", p.id);
        if (status !== p.status && status !== "producao") {
          await avisar(status === "pronto"
            ? { title: "Vídeo pronto", body: p.titulo, tag: "goat-" + p.id }
            : { title: "Pedido precisa de ajuda", body: `${p.titulo}: ${txt(b.notas, 120)}`, tag: "goat-" + p.id }).catch(() => 0);
        }
        return json({ ok: true });
      }
      if (acao === "w_upload") {
        const path = `entregas/${p.id}/${safeName(b.nome)}`;
        const { data, error } = await sb.storage.from(BUCKET).createSignedUploadUrl(path, { upsert: true });
        if (error) return fail(error.message, 500);
        return json({ path, signedUrl: data.signedUrl });
      }
      if (acao === "w_entregue") {
        const path = String(b.path ?? "");
        if (!path.startsWith(`entregas/${p.id}/`)) return fail("Caminho inválido.");
        const entregas = [...p.entregas.filter((e: any) => e.path !== path), { path, nome: txt(b.nome, 200) || path.split("/").pop() }];
        await sb.from("goat_pedidos").update({ entregas, atualizado_em: new Date().toISOString() }).eq("id", p.id);
        return json({ ok: true });
      }
      return fail("Ação desconhecida.");
    }

    // ---------- ações do painel (com senha) ----------
    if (!(await senhaOk(b.senha))) return fail("Senha incorreta.", 401);

    if (acao === "entrar") return json({ ok: true });

    if (acao === "listar") {
      const [{ data: refs }, { data: peds }] = await Promise.all([
        sb.from("goat_referencias").select("id,nome,link,notas,tags,capa").order("criado_em"),
        sb.from("goat_pedidos").select("id,titulo,status,notas,entregas,ajustes,mosca,arquivado,criado_em,atualizado_em").order("criado_em", { ascending: false }).limit(30),
      ]);
      const pedidos = await Promise.all((peds ?? []).map(async (p) => ({
        ...p, entregas: await Promise.all(p.entregas.map(async (e: any) => ({ nome: e.nome, url: await assinar(e.path, 24 * 3600) }))),
      })));
      const [{ data: uso }, { data: vp }] = await Promise.all([sb.rpc("goat_uso"), sb.from("rg_secrets").select("value").eq("name", "vapid_public").maybeSingle()]);
      return json({ referencias: refs ?? [], pedidos, uso: Number(uso ?? 0), limite: 1024 ** 3, vapid: vp?.value ?? null });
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
      if (!briefing && !roteiro) return fail("Escreva o briefing ou cole o roteiro.");
      const refs = Array.isArray(b.referencias) ? b.referencias.filter((r: unknown) => typeof r === "string" && /^[0-9a-f-]{36}$/.test(r)).slice(0, 10) : [];
      const { data: p, error } = await sb.from("goat_pedidos").insert({
        titulo, briefing, roteiro, bruto: itens(b.bruto), apoio: itens(b.apoio), referencias: refs,
        formato: ["9:16", "4:5", "1:1"].includes(b.formato) ? b.formato : "9:16",
        com_legenda: b.comLegenda !== false, sem_legenda: b.semLegenda === true,
        mosca: ["unifor", "goat", "propria"].includes(b.mosca) ? b.mosca : "goat",
        mosca_arquivo: b.mosca === "propria" ? (itens([b.moscaArquivo]) as any[])[0] ?? null : null,
      }).select("id,worker_token").single();
      if (error) return fail("Não deu para salvar o pedido.", 500);
      const r = await dispararClaude(p.id, p.worker_token, titulo);
      await sb.from("goat_pedidos").update(r.ok ? { sessao_url: r.sessao } : { status: "erro", notas: r.motivo }).eq("id", p.id);
      return json({ id: p.id, disparado: r.ok, motivo: r.ok ? null : r.motivo });
    }

    if (acao === "pedirAjuste") {
      const texto = txt(b.texto, 4000);
      if (texto.length < 3) return fail("Descreva o ajuste.");
      const { data: p } = await sb.from("goat_pedidos").select("id,titulo,status,worker_token,ajustes,arquivado").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p) return fail("Pedido não encontrado.", 404);
      if (p.arquivado) return fail("Este pedido foi arquivado (os arquivos foram apagados): faça um pedido novo.");
      if (!["pronto", "erro"].includes(p.status)) return fail("Espere o pedido atual terminar para pedir outro ajuste.");
      const ajustes = [...p.ajustes, { texto, anexos: itens(b.anexos), em: new Date().toISOString() }];
      // só um ajuste por vez: a troca de status é condicional (dois cliques não disparam duas sessões)
      const { data: ok } = await sb.from("goat_pedidos").update({ status: "ajuste", ajustes, notas: "Ajuste pedido: " + texto.slice(0, 300), atualizado_em: new Date().toISOString() })
        .eq("id", p.id).in("status", ["pronto", "erro"]).select("id");
      if (!ok?.length) return fail("Este pedido já está em ajuste.");
      const r = await dispararClaude(p.id, p.worker_token, p.titulo, `\najuste=${ajustes.length}`);
      if (!r.ok) await sb.from("goat_pedidos").update({ status: "erro", notas: r.motivo }).eq("id", p.id);
      return json({ disparado: r.ok, motivo: r.ok ? null : r.motivo });
    }

    if (acao === "avisosInscrever") {
      const sub = b.sub ?? {};
      if (!https(sub.endpoint) || typeof sub.keys?.p256dh !== "string" || typeof sub.keys?.auth !== "string") return fail("Inscrição inválida.");
      await sb.from("goat_push_subs").upsert({ endpoint: https(sub.endpoint), p256dh: sub.keys.p256dh.slice(0, 200), auth: sub.keys.auth.slice(0, 100) });
      const n = await avisar({ title: "Produção GOAT", body: "Avisos ativados neste aparelho.", tag: "goat-teste" });
      return json({ ok: true, enviados: n });
    }

    if (acao === "arquivar") {
      const { data: p } = await sb.from("goat_pedidos").select("*").eq("id", String(b.pedido ?? "")).maybeSingle();
      if (!p) return fail("Pedido não encontrado.", 404);
      if (!["pronto", "erro"].includes(p.status)) return fail("Só dá para arquivar pedidos prontos ou parados.");
      const { data: ents } = await sb.storage.from(BUCKET).list(`entregas/${p.id}`, { limit: 1000 });
      const paths = [
        ...(ents ?? []).map((o) => `entregas/${p.id}/${o.name}`),
        ...[...p.bruto, ...p.apoio, ...p.ajustes.flatMap((a: any) => a.anexos ?? []), p.mosca_arquivo].filter((i: any) => i?.path).map((i: any) => i.path),
      ];
      if (paths.length) {
        const { error } = await sb.storage.from(BUCKET).remove(paths);
        if (error) return fail("Não deu para apagar os arquivos: " + error.message, 500);
      }
      await sb.from("goat_pedidos").update({ arquivado: true, entregas: [], atualizado_em: new Date().toISOString() }).eq("id", p.id);
      return json({ ok: true, apagados: paths.length });
    }

    if (acao === "trocarSenha") {
      const { data, error } = await sb.rpc("goat_trocar_senha", { p_atual: b.senha, p_nova: typeof b.nova === "string" ? b.nova : "" });
      if (error) return fail(error.message);
      return json({ ok: data === true });
    }

    return fail("Ação desconhecida.");
  } catch (e) {
    return fail(e instanceof Error ? e.message : "Erro interno.", 500);
  }
});
