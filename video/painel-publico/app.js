// Painel público "EDITOR GOAT": toda ação passa pela função goat-video, que confere login e senha de cada pessoa no servidor.
const API = "https://llmigqclpddpzcvpeufi.supabase.co/functions/v1/goat-video";
const KEY = "sb_publishable_sNG09hFDvW_IMm-IHakr2Q_bS3eQe9d"; // chave pública (não dá acesso sem a senha)
const MAX = 50 * 1024 * 1024;

const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const okUrl = (u) => /^https:\/\//i.test(u || "");
const S = { aberto: new Set(), rascunhos: {}, ajAnexos: {}, mosca: null, senha: localStorage.getItem("goatSenha") || sessionStorage.getItem("goatSenha") || "", login: localStorage.getItem("goatLogin") || sessionStorage.getItem("goatLogin") || "", bruto: [], apoio: [], refs: [], sel: new Set(), rCapa: null };

async function api(acao, dados = {}) {
  const r = await fetch(API, { method: "POST", headers: { apikey: KEY, "Content-Type": "application/json" }, body: JSON.stringify({ acao, login: S.login, senha: S.senha, ...dados }) });
  const b = await r.json().catch(() => ({ erro: "Resposta inválida do servidor." }));
  if (r.status === 401) { sair(); throw new Error(b.erro || "Senha incorreta."); }
  if (!r.ok) throw new Error(b.erro || "Falha na conexão.");
  return b;
}

// ---------- login ----------
function sair() { S.senha = ""; S.quem = null; for (const st of [localStorage, sessionStorage]) { st.removeItem("goatSenha"); st.removeItem("goatLogin"); } $("#app").hidden = true; $("#login").hidden = false; }
$("#lf").onsubmit = async (e) => {
  e.preventDefault();
  S.senha = $("#senha").value; S.login = $("#login1").value.trim().toLowerCase(); $("#lmsg").textContent = "";
  try { await api("entrar"); } catch (err) { $("#lmsg").textContent = err.message; return; }
  const st = $("#lembrar").checked ? localStorage : sessionStorage; st.setItem("goatSenha", S.senha); st.setItem("goatLogin", S.login);
  $("#senha").value = ""; abrir();
};
$("#sair").onclick = sair;
// cadastro pela própria pessoa (fica esperando o administrador liberar)
const telaCad = (v) => { $("#lf").hidden = v; $("#cf").hidden = !v; };
$("#cadAbrir").onclick = () => telaCad(true);
$("#cadVoltar").onclick = () => telaCad(false);
$("#cf").onsubmit = async (e) => {
  e.preventDefault(); const m = $("#cmsg");
  try { await api("cadastrar", { nome: $("#cNome").value, email: $("#cEmail").value.trim().toLowerCase(), nova: $("#cSenha").value }); m.className = "msg ok"; m.textContent = "Pedido enviado. Você consegue entrar assim que o administrador liberar o acesso."; $("#cf").reset(); }
  catch (err) { m.className = "msg err"; m.textContent = err.message; }
};
$("#trocar").onclick = async () => {
  const nova = prompt("Nova senha (mínimo 8 caracteres):");
  if (!nova) return;
  try { const r = await api("trocarSenha", { nova }); if (r.ok) { S.senha = nova; (localStorage.getItem("goatSenha") ? localStorage : sessionStorage).setItem("goatSenha", nova); $("#goMsg").className = "msg ok"; $("#goMsg").textContent = "Senha trocada."; } }
  catch (err) { $("#goMsg").className = "msg err"; $("#goMsg").textContent = err.message; }
};

// ---------- material bruto e apoio ----------
const IC_DRIVE = '<svg viewBox="0 0 16 16"><path d="M5.5 2.5h5l4 7-2.5 4h-8L1.5 9.5z"/></svg>', IC_ARQ = '<svg viewBox="0 0 16 16"><rect x="2.5" y="2.5" width="11" height="11" rx="2"/><circle cx="6" cy="6.5" r="1.2"/><path d="M3 12l3.5-3.5 2.5 2.5 2-2 2.5 2.5"/></svg>';
const mb = (n) => (n > 1 << 30 ? (n / 2 ** 30).toFixed(1) + " GB" : (n / 2 ** 20).toFixed(1) + " MB").replace(".", ",");
function renderList(key) {
  $("#" + key + "List").innerHTML = S[key].map((it, i) => {
    const arq = it.path || it.enviando, drive = /drive\.google|docs\.google/.test(it.url || "");
    const sub = it.enviando ? "Arquivo · enviando…" : arq ? `Arquivo${it.tam ? " · " + mb(it.tam) : ""}` : drive ? "Google Drive · link" : /instagram\.com|instagr\.am/.test(it.url || "") ? "Instagram · o Claude baixa na edição" : /(^|[/.])(x|twitter)\.com\//.test(it.url || "") ? "X · post com vídeo" : "Link";
    return `<li><span class="ic${drive ? " drive" : ""}">${arq || !drive ? IC_ARQ : IC_DRIVE}</span><span class="it"><b>${esc(it.nome)}</b><small>${sub}</small></span><button type="button" class="x" data-k="${key}" data-i="${i}" aria-label="Remover ${esc(it.nome)}">×</button></li>`;
  }).join("");
  renderSum();
}
document.addEventListener("click", (e) => {
  const b = e.target.closest(".x"); if (!b) return;
  const [it] = S[b.dataset.k].splice(+b.dataset.i, 1); renderList(b.dataset.k);
  if (b.dataset.k === "bruto" && it) TL.remover(it.url || it.nome); // some também da linha do tempo
});
function addLink(key) {
  const inp = $("#" + key + "Link"), u = inp.value.trim();
  if (!okUrl(u)) { inp.setCustomValidity("Use um link que comece com https://"); inp.reportValidity(); inp.focus(); return; }
  inp.setCustomValidity(""); S[key].push({ url: u, nome: u }); inp.value = ""; renderList(key);
}
$("#brutoAdd").onclick = () => { addLink("bruto"); driveVer(); };
// edição rápida só com link do Drive: a função repassa o vídeo para a prévia e a linha do tempo
// links do bruto (Drive, X, Instagram) também abrem na linha do tempo, cada um no fim da sequência
async function driveVer() {
  if (S.reedita || S.ajusta) return;
  const msg = $("#goMsg");
  for (const it of S.bruto) {
    const ref = it.url || it.nome;
    if (!it.url || it.abrindo || TL.tem(ref)) continue;
    const drive = /drive\.google\.com/.test(it.url), x = /(^|[/.])(x|twitter)\.com\/[^/]+\/status/.test(it.url), ig = /instagram\.com|instagr\.am/.test(it.url);
    if (!drive && !x && !(ig && rapida())) continue; // Instagram baixa por uma sessão do Claude: só na rápida
    it.abrindo = true; msg.className = "msg";
    try {
      if (ig) {
        msg.textContent = "Baixando o vídeo do Instagram para a prévia (leva de 1 a 3 minutos; pode ir escrevendo a tarja)…";
        const { id } = await api("igPrevia", { url: it.url });
        for (;;) {
          await new Promise((ok) => setTimeout(ok, 5000));
          if (!S.bruto.includes(it)) return; // link removido ou formulário enviado/limpo
          const r = await api("igPreviaVer", { id });
          if (r.status === "baixando") continue;
          if (r.status === "erro") throw new Error(r.erro);
          Object.assign(it, { path: r.path, tipo: "video/mp4", url: undefined }); // o pedido usa o arquivo já baixado (nome = o link)
          renderList("bruto"); TL.adicionar(r.src, { nome: it.nome, ref }); break;
        }
      } else {
        msg.textContent = drive ? "Abrindo o vídeo do Drive…" : "Abrindo o vídeo do X…";
        const r = await api(drive ? "driveVer" : "xVer", { url: it.url });
        if (S.bruto.includes(it)) TL.adicionar(r.src, { nome: it.nome, ref });
      }
      ED.desenhar(); msg.textContent = "";
    } catch (e) { msg.className = "msg err"; msg.textContent = e.message + " Para ver a prévia, escolha o arquivo do aparelho (o pedido segue com o link)."; }
    finally { delete it.abrindo; }
  }
}
$("#apoioAdd").onclick = () => addLink("apoio");
async function upload(files, key, lista = S[key], render = () => renderList(key)) {
  const msg = $("#goMsg");
  for (const f of files) {
    if (f.size > MAX) {
      msg.className = key === "bruto" && rapida() ? "msg" : "msg err";
      msg.textContent = key === "bruto" && rapida() ? `${f.name} passa de 50 MB: ele fica só neste aparelho para a prévia e o corte. Cole o link do Drive do mesmo vídeo para o Claude baixar o original.` : `${f.name} passa de 50 MB: envie pelo Google Drive e cole o link.`;
      continue;
    }
    const it = { nome: f.name, tipo: f.type, tam: f.size, enviando: true }; lista.push(it); render();
    try {
      const { path, signedUrl } = await api("uploadUrl", { nome: f.name });
      const r = await fetch(signedUrl, { method: "PUT", headers: { "Content-Type": f.type || "application/octet-stream" }, body: f });
      if (!r.ok) throw new Error();
      it.path = path; delete it.enviando;
    } catch { lista.splice(lista.indexOf(it), 1); msg.className = "msg err"; msg.textContent = `Falha ao enviar ${f.name}.`; }
    render();
  }
}
// bruto: na edição rápida o arquivo também abre na hora na prévia e na linha do tempo (ED.local)
const addBruto = (fs) => { fs = [...fs]; ED.local(fs); upload(fs, "bruto"); }; // as duas edições: cada vídeo entra no fim da linha do tempo
for (const [key, drop] of [["bruto", $("#pBruto")], ["apoio", $("#apoioDrop")], ["bruto", $("#prev")]]) {
  const enviar = (fs) => (key === "bruto" ? addBruto(fs) : upload([...fs], key));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("on"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("on"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("on"); enviar(e.dataTransfer.files); });
}
for (const [inp, enviar] of [[$("#brutoFile"), addBruto], [$("#stageFile"), addBruto], [$("#apoioFile"), (fs) => upload([...fs], "apoio")]]) inp.onchange = () => { enviar(inp.files); inp.value = ""; };

// ---------- mosca ----------
const moscaSel = () => document.querySelector("input[name=mosca]:checked").value;
document.querySelectorAll("input[name=mosca]").forEach((r) => r.addEventListener("change", () => { $("#moscaDrop").hidden = moscaSel() !== "propria"; }));
$("#moscaFile").onchange = async () => {
  const f = $("#moscaFile").files[0]; if (!f) return;
  const m = $("#moscaMsg"); m.className = "msg"; m.textContent = "Enviando a mosca…"; S.mosca = { enviando: true };
  try {
    const { path, signedUrl } = await api("uploadUrl", { nome: f.name });
    const r = await fetch(signedUrl, { method: "PUT", headers: { "Content-Type": f.type || "image/png" }, body: f });
    if (!r.ok) throw new Error();
    S.mosca = { path, nome: f.name, tipo: f.type }; m.className = "msg ok"; m.textContent = "Mosca pronta: " + f.name;
  } catch { S.mosca = null; m.className = "msg err"; m.textContent = "Falha ao enviar a mosca."; }
  renderSum();
};

// ---------- referências ----------
function renderRefs() {
  const q = $("#refBusca").value.trim().toLowerCase();
  const vis = S.refs.filter((r) => !q || [r.nome, r.notas, ...(r.tags || [])].join(" ").toLowerCase().includes(q));
  const cards = vis.map((r) => `<button type="button" class="ref" data-id="${esc(r.id)}" aria-pressed="${S.sel.has(r.id)}">${/^(data:image\/|refs\/\d+\.jpg$)/.test(r.capa || "") ? `<img src="${esc(r.capa)}" alt="" loading="lazy">` : `<span class="ph">${esc(r.nome).slice(0, 18)}</span>`}<span class="t"><b>${esc(r.nome)}</b><small>${esc(r.notas || (r.tags || []).join(" · "))}</small>${okUrl(r.link) ? `<small><a href="${esc(r.link)}" target="_blank" rel="noopener">abrir referência</a></small>` : ""}</span></button>`).join("");
  $("#refs").innerHTML = (cards || `<div class="empty">Nenhum estilo com “${esc(q)}”.</div>`) + `<button type="button" class="ref add" id="refAdd"><span class="ph">+</span><span class="t"><b>Nova referência</b></span></button>`;
  const sel = S.refs.filter((r) => S.sel.has(r.id));
  $("#refChips").innerHTML = sel.map((r) => `<button type="button" data-id="${esc(r.id)}" aria-label="Tirar ${esc(r.nome)}">${esc(r.nome)} ✕</button>`).join("");
  $("#refSum").textContent = sel.length ? `${sel.length} estilo${sel.length > 1 ? "s" : ""} escolhido${sel.length > 1 ? "s" : ""} · ${S.refs.length} no cardápio` : `Escolher estilos · ${S.refs.length} no cardápio`;
  renderSum();
}
$("#refBusca").oninput = renderRefs;
$("#refChips").onclick = (e) => { const b = e.target.closest("button[data-id]"); if (b) { S.sel.delete(b.dataset.id); renderRefs(); } };
$("#refs").addEventListener("click", (e) => {
  if (e.target.closest("a")) return;
  if (e.target.closest("#refAdd")) { $("#newref").open = true; $("#rNome").focus(); return; }
  const c = e.target.closest(".ref[data-id]"); if (!c) return;
  const id = c.dataset.id; S.sel.has(id) ? S.sel.delete(id) : S.sel.add(id); renderRefs();
});
// capa reduzida no aparelho (320 px, JPEG) para caber no banco
$("#rFile").onchange = async () => {
  const f = $("#rFile").files[0]; if (!f) return;
  try {
    const img = await createImageBitmap(f), w = 320, h = Math.round(img.height * w / img.width);
    const cv = Object.assign(document.createElement("canvas"), { width: w, height: h });
    cv.getContext("2d").drawImage(img, 0, 0, w, h);
    S.rCapa = cv.toDataURL("image/jpeg", 0.72);
    $("#rMsg").className = "msg ok"; $("#rMsg").textContent = "Capa pronta: " + f.name;
  } catch { $("#rMsg").className = "msg err"; $("#rMsg").textContent = "Não consegui ler essa imagem."; }
};
$("#rSave").onclick = async () => {
  const nome = $("#rNome").value.trim(), link = $("#rLink").value.trim();
  if (!nome) { $("#rNome").focus(); return; }
  if (link && !okUrl(link)) { $("#rMsg").className = "msg err"; $("#rMsg").textContent = "O link precisa começar com https://"; return; }
  $("#rSave").disabled = true;
  try {
    const { id } = await api("salvarRef", { nome, link, notas: $("#rNotas").value.trim(), tags: $("#rTags").value.split(",").map((t) => t.trim()).filter(Boolean), capa: S.rCapa });
    S.sel.add(id);
    for (const k of ["rNome", "rLink", "rNotas", "rTags"]) $("#" + k).value = "";
    S.rCapa = null; $("#rFile").value = ""; $("#newref").open = false;
    $("#rMsg").className = "msg ok"; $("#rMsg").textContent = "Referência salva e já selecionada.";
    await carregar(true);
  } catch (err) { $("#rMsg").className = "msg err"; $("#rMsg").textContent = err.message; }
  $("#rSave").disabled = false;
};

// ---------- áreas: edição completa, rápida (estúdio) e pedidos ----------
const rapida = () => document.querySelector("input[name=tipo]:checked").value === "rapida";
// título, bruto, mosca, versões e a ordem de produção são as mesmas peças nas duas edições: mudam de lugar
function vista(v) {
  const monta = v === "monta" && matchMedia("(max-width:820px)").matches; if (v === "monta") v = "completa"; // no computador a completa já é a mesa de montagem; no celular a montagem é área própria
  if (v === "completa" || v === "rapida") { const r = document.querySelector(`input[name=tipo][value=${v}]`); if (!r.checked) { r.checked = true; driveVer(); } }
  if (!["pedidos", "inicio", "pessoas"].includes(v)) v = rapida() ? "rapida" : monta ? "monta" : "completa";
  document.body.dataset.v = v; window.scrollTo(0, 0);
  document.querySelectorAll(".abas [data-vista]").forEach((b) => b.toggleAttribute("aria-current", b.dataset.vista === (v === "monta" ? "completa" : v)));
  if (v === "completa") $("#montaRes").textContent = TL.total() ? `Montagem pronta: ${TL.estado().fontes?.length || 1} vídeo(s), ${TL.tc(TL.total())}.` : "Sem montagem: o Claude monta do zero.";
  if (v === "inicio") { window.scrollTo(0, 0); renderInicio(); }
  if (!["pedidos", "inicio", "pessoas"].includes(v)) document.querySelectorAll(`#${{ rapida: "vRapida", monta: "vMonta" }[v] || "vCompleta"} [data-slot]`).forEach((s) => s.append($("#" + s.dataset.slot)));
  if (v === "pedidos") { window.scrollTo(0, 0); renderPeds(S.peds || [], true); }
  if (v === "pessoas") renderPessoas().catch(() => {});
  if (v === "rapida" && !["9:16", "16:9"].includes(document.querySelector("input[name=fmt]:checked").value)) document.querySelector('input[name=fmt][value="9:16"]').checked = true;
  renderSum(); if (v === "rapida") ED.desenhar();
}
const mostrarTipo = () => vista();
document.addEventListener("click", (e) => { const b = e.target.closest("[data-vista]"); if (b) vista(b.dataset.vista); });

// ---------- resumo e pedidos ----------
const fmt = () => { const v = document.querySelector("input[name=fmt]:checked").value; return rapida() && !["9:16", "16:9"].includes(v) ? "9:16" : v; }; // a rápida só faz Reel ou YouTube
function renderSum() {
  $("#vinCell").hidden = fmt() !== "16:9"; // vinheta GOAT no final: só no 16:9
  const refs = S.refs.filter((r) => S.sel.has(r.id)).map((r) => r.nome);
  const vers = [$("#comLeg").checked && "com legenda", $("#semLeg").checked && "sem legenda"].filter(Boolean);
  const mosca = { unifor: "GOAT + Unifor", goat: "GOAT", amarelo: "GOAT amarelo", propria: S.mosca?.nome || "própria (envie o arquivo)", sem: "sem mosca" }[moscaSel()];
  const mat = [S.bruto.length && S.bruto.length + " bruto", S.apoio.length && S.apoio.length + " apoio"].filter(Boolean).join(" · ");
  const rows = [["Título", $("#titulo").value.trim() || "—"], ["Material", mat || "—"], ["Estilo", refs.join(", ") || "—"], ["Entrega", [fmt(), ...vers, mosca, fmt() === "16:9" && $("#vinheta").checked && "vinheta no final"].filter(Boolean).join(" · ")]];
  $("#sum").innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("");
  $("#sumLinha").textContent = rapida() ? [$("#titulo").value.trim() || "Sem título", typeof TL !== "undefined" && TL.total() ? TL.tc(TL.total()).slice(0, 7) + " após cortes" : ""].filter(Boolean).join(" · ") : [$("#titulo").value.trim() || "Sem título", mat, fmt()].filter(Boolean).join(" · ");
  $("#topInfo").innerHTML = rapida() && typeof TL !== "undefined" && TL.total() ? `${esc($("#titulo").value.trim())}${$("#titulo").value.trim() ? " · " : ""}<b>${TL.tc(TL.total()).slice(0, 7)}</b> após cortes` : "";
}
$("#f").addEventListener("input", renderSum);
$("#f").addEventListener("change", renderSum);
$("#f").addEventListener("submit", (e) => e.preventDefault());

const STAT = { enviado: "Enviado", producao: "Em produção", pronto: "Pronto", erro: "Precisa de ajuda", ajuste: "Ajustando", arquivado: "Arquivado" };
const ehImg = (n) => /\.(jpe?g|png|webp)$/i.test(n);
// Links assinados mudam a cada consulta: guarda o primeiro (vale 24 h) para o player não recarregar.
const urls = {};
let assinatura = "";
function renderPeds(list, forcar = false) {
  for (const p of list) for (const e of p.entregas || []) { e.url = urls[p.id + "/" + e.nome] ||= e.url; if (e.previa) e.previa = urls[p.id + "/previa/" + e.nome] ||= e.previa; }
  const sig = JSON.stringify(list);
  if (sig === assinatura) return; // nada mudou: não mexe nos players
  // algum vídeo tocando ou formulário de ajuste em uso: espera a próxima atualização
  if (!forcar && [...document.querySelectorAll("#peds video")].some((v) => !v.paused && !v.ended) || document.activeElement?.closest?.(".ajform")) return;
  assinatura = sig;
  list = list.filter((p) => !p.arquivado); // arquivados somem da área de pedidos
  renderMini(list);
  if (!list.length) { $("#peds").innerHTML = '<div class="empty">Nenhum pedido ainda.</div>'; return; }
  $("#peds").innerHTML = list.map((p) => {
    const st = p.arquivado ? "arquivado" : STAT[p.status] ? p.status : "enviado";
    const capas = (p.entregas || []).filter((e) => okUrl(e.url) && ehImg(e.nome)).reverse();
    const capa = capas.length ? `<div class="capa"><img src="${esc(capas[0].url)}" alt="Capa"><a href="${esc(capas[0].url)}" download data-baixar="${esc(capas[0].nome)}">Baixar capa</a></div>` : "";
    const ent = capa + (p.entregas || []).filter((e) => okUrl(e.url) && !ehImg(e.nome)).reverse().map((e, i) => i > 0 ? `<a href="${esc(e.url)}" download data-baixar="${esc(e.nome)}">Versão anterior: ${esc(e.nome)}</a>` : /\.(mp4|mov|webm)$/i.test(e.nome) ? `<video controls playsinline preload="none"${capas.length ? ` poster="${esc(capas[0].url)}"` : ""} src="${esc(e.previa || e.url)}"></video><a class="baixar" href="${esc(e.url)}" download data-baixar="${esc(e.nome)}">Baixar vídeo<small>${esc(e.nome)}</small></a>` : `<a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.nome)}</a>`).join("");
    const d = new Date(p.criado_em);
    // lista enxuta (nome, data e hora); o resto abre ao tocar no pedido
    return `<details class="ped" id="ped-${esc(p.id)}" data-id="${esc(p.id)}"${S.aberto.has(p.id) ? " open" : ""}><summary><span class="pt"><b>${esc(p.titulo)}</b><small>${esc(d.toLocaleDateString("pt-BR"))} · ${esc(d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }))}${p.por ? " · " + esc(p.por) : ""}</small></span><span class="chip ${st}">${STAT[st]}</span></summary><div class="pbody">${p.notas ? `<p class="notes">${esc(p.notas)}</p>` : ""}${ent}${(p.ajustes || []).length ? `<ol class="hist">${p.ajustes.map((a) => `<li>Ajuste pedido: ${esc(a.texto)}${(a.anexos || []).length ? ` (${a.anexos.length} anexo${a.anexos.length > 1 ? "s" : ""})` : ""}</li>`).join("")}</ol>` : ""}${["pronto", "erro"].includes(st) ? `<div class="ajform"><label for="aj-${esc(p.id)}">Pedir ajuste</label><textarea id="aj-${esc(p.id)}" data-aj="${esc(p.id)}" placeholder="Ex.: aos 12 s o letreiro encosta no logo; descer o letreiro e não cobrir a mosca.">${esc(S.rascunhos[p.id] || "")}</textarea><div class="row"><input type="url" data-ajlink="${esc(p.id)}" placeholder="Link (Drive, Instagram, imagem…)" aria-label="Link para o ajuste"><button type="button" class="bt" data-ajlinkbtn="${esc(p.id)}">Adicionar link</button></div><label class="drop">Anexar foto ou vídeo (até 50 MB cada)<input type="file" multiple accept="image/*,video/*,audio/*,application/pdf" data-ajfile="${esc(p.id)}"></label><ul class="items" id="ajl-${esc(p.id)}">${anexosHtml(p.id)}</ul><button type="button" class="bt" data-ajbtn="${esc(p.id)}">Enviar ajuste</button><p class="msg" role="status" id="ajm-${esc(p.id)}"></p></div><div class="acts">${p.tarja ? `<button type="button" class="bt" data-reed="${esc(p.id)}">Editar tarjas e textos</button>` : (p.entregas || []).some((e) => okUrl(e.url) && /\.(mp4|mov|webm)$/i.test(e.nome)) ? `<button type="button" class="bt" data-ajtl="${esc(p.id)}">Ajustar na linha do tempo</button>` : ""}<button type="button" class="lnk" data-arq="${esc(p.id)}">Arquivar (apagar os arquivos)</button></div>` : ""}</div></details>`;
  }).join("");
}

// resumo dos pedidos: lista curta ao lado da edição completa e o contador na barra de cima
const quando = (d) => { const m = (Date.now() - new Date(d)) / 6e4; return m < 60 ? `há ${Math.max(1, Math.round(m))} min` : m < 1440 ? `há ${Math.round(m / 60)} h` : m < 2880 ? "ontem" : `${Math.round(m / 1440)} dias`; };
function renderMini(list) {
  const ativos = list.filter((p) => !p.arquivado && ["enviado", "producao", "ajuste"].includes(p.status)).length;
  $("#emProd").hidden = !ativos; $("#emProd").textContent = `${ativos} em produção`;
  $("#miniPeds").innerHTML = list.slice(0, 3).map((p) => {
    const st = p.arquivado ? "arquivado" : STAT[p.status] ? p.status : "enviado", capa = (p.entregas || []).filter((e) => okUrl(e.url) && ehImg(e.nome)).pop();
    return `<button type="button" data-ir="${esc(p.id)}">${capa ? `<img src="${esc(capa.url)}" alt="">` : '<span class="th"></span>'}<span><b>${esc(p.titulo)}</b><small>${p.tarja ? "Rápida" : "Completa"} · ${quando(p.criado_em)}</small></span><span class="chip ${st}">${STAT[st]}</span></button>`;
  }).join("") || '<p class="empty" style="padding:8px 0">Nenhum pedido ainda.</p>';
}
for (const el of ["#miniPeds", "#iniHoje", "#iniProntos"]) $(el).addEventListener("click", (e) => { const b = e.target.closest("[data-ir]"); if (!b) return; S.aberto.add(b.dataset.ir); assinatura = ""; vista("pedidos"); document.getElementById("ped-" + b.dataset.ir)?.scrollIntoView({ block: "start" }); });
// lembra quais pedidos estão abertos (a lista é redesenhada quando o status muda); fechar pausa o vídeo
$("#peds").addEventListener("toggle", (e) => { const d = e.target.closest?.("details.ped"); if (!d) return; if (d.open) S.aberto.add(d.dataset.id); else { S.aberto.delete(d.dataset.id); d.querySelectorAll("video").forEach((v) => v.pause()); } }, true);

// ---------- baixar entregas ----------
// No celular o link "download" de outro domínio só abre o vídeo em tela cheia (iPhone ignora o atributo).
// Então no iPhone/iPad o painel baixa o arquivo e abre a folha de compartilhar, que tem "Salvar vídeo" (vai para Fotos).
// No Android e no computador, salva direto (no Android o vídeo baixado aparece na Galeria).
S.arqs = {};
const iphone = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
document.addEventListener("click", async (ev) => {
  const a = ev.target.closest("a[data-baixar]"); if (!a) return;
  ev.preventDefault();
  if (a.dataset.ocupado) return;
  const nome = a.dataset.baixar, rotulo = a.dataset.rotulo ||= a.textContent;
  try {
    let f = S.arqs[a.href];
    if (!f) {
      a.dataset.ocupado = 1; S.baixando = (S.baixando || 0) + 1;
      const r = await fetch(a.href); if (!r.ok) throw new Error("download " + r.status);
      const total = +r.headers.get("content-length") || 0, partes = [], leitor = r.body.getReader(); let n = 0;
      for (;;) { const { done, value } = await leitor.read(); if (done) break; partes.push(value); n += value.length; a.textContent = total ? `Preparando… ${Math.round((n / total) * 100)}%` : "Preparando…"; }
      const tipo = /\.mp4$/i.test(nome) ? "video/mp4" : /\.mov$/i.test(nome) ? "video/quicktime" : /\.png$/i.test(nome) ? "image/png" : /\.jpe?g$/i.test(nome) ? "image/jpeg" : r.headers.get("content-type") || "application/octet-stream";
      f = S.arqs[a.href] = new File(partes, nome, { type: tipo });
      delete a.dataset.ocupado; S.baixando--;
    }
    if (iphone() && navigator.canShare?.({ files: [f] })) {
      try { await navigator.share({ files: [f] }); a.textContent = rotulo; }
      catch (e) { a.textContent = e.name === "AbortError" ? rotulo : "Pronto: toque para salvar"; } // o celular exige um toque novo quando o download demora
      return;
    }
    const u = URL.createObjectURL(f), l = Object.assign(document.createElement("a"), { href: u, download: nome });
    document.body.append(l); l.click(); l.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);
    a.textContent = rotulo;
  } catch {
    if (a.dataset.ocupado) { delete a.dataset.ocupado; S.baixando--; }
    a.textContent = rotulo;
    location.href = a.href; // último recurso: abre o arquivo (no iPhone, Compartilhar → Salvar vídeo)
  }
});

// ---------- pessoas com acesso (só administrador) ----------
async function renderPessoas() {
  const { usuarios } = await api("usuarios");
  $("#usuarios").innerHTML = usuarios.map((u) => `<li><span class="it"><b>${esc(u.nome)}</b><small>${esc(u.login)}${u.admin ? " · administrador" : ""}${u.aprovado ? "" : " · aguardando liberação"}</small></span>${u.aprovado ? "" : `<button type="button" class="bt" data-ulib="${esc(u.id)}">Liberar</button>`}<button type="button" class="lnk" data-usenha="${esc(u.id)}">Nova senha</button>${u.admin ? "" : `<button type="button" class="x2" data-urem="${esc(u.id)}" data-nome="${esc(u.nome)}" aria-label="Remover acesso de ${esc(u.nome)}">×</button>`}</li>`).join("");
}
$("#uCriar").onclick = async () => {
  const m = $("#uMsg"), login = $("#uLogin").value.trim().toLowerCase();
  try { await api("criarUsuario", { nome: $("#uNome").value, email: login, nova: $("#uSenha").value }); m.className = "msg ok"; m.textContent = `Acesso criado para ${login}. Passe a senha para a pessoa por um canal privado.`; $("#uNome").value = $("#uLogin").value = $("#uSenha").value = ""; renderPessoas(); }
  catch (err) { m.className = "msg err"; m.textContent = err.message; }
};
$("#usuarios").addEventListener("click", async (e) => {
  const s = e.target.closest("[data-usenha]"), r = e.target.closest("[data-urem]"), l = e.target.closest("[data-ulib]");
  try {
    if (l) { await api("liberarUsuario", { id: l.dataset.ulib }); renderPessoas(); }
    if (s) { const nova = prompt("Nova senha para essa pessoa (mínimo 8 caracteres):"); if (nova) { await api("senhaUsuario", { id: s.dataset.usenha, nova }); alert("Senha trocada."); } }
    if (r && confirm(`Remover o acesso de ${r.dataset.nome}? Os pedidos dela continuam visíveis para você.`)) { await api("removerUsuario", { id: r.dataset.urem }); renderPessoas(); }
  } catch (err) { alert(err.message); }
});


const anexosHtml = (id) => (S.ajAnexos[id] || []).map((it, i) => `<li><span>${it.path || it.enviando ? "Arquivo: " : "Link: "}${esc(it.nome)}${it.enviando ? " (enviando…)" : ""}</span><button type="button" class="ajx x2" data-id="${esc(id)}" data-i="${i}" aria-label="Remover">×</button></li>`).join("");
const renderAnexos = (id) => { const ul = document.getElementById("ajl-" + id); if (ul) ul.innerHTML = anexosHtml(id); };
const anexos = (id) => (S.ajAnexos[id] ||= []);
$("#peds").addEventListener("change", (e) => {
  const f = e.target.closest("[data-ajfile]"); if (!f) return;
  const id = f.dataset.ajfile; upload([...f.files], null, anexos(id), () => renderAnexos(id)); f.value = "";
});
$("#peds").addEventListener("click", (e) => {
  const x = e.target.closest(".ajx"); if (x) { anexos(x.dataset.id).splice(+x.dataset.i, 1); renderAnexos(x.dataset.id); return; }
  const lb = e.target.closest("[data-ajlinkbtn]"); if (!lb) return;
  const id = lb.dataset.ajlinkbtn, inp = document.querySelector(`[data-ajlink="${id}"]`), u = inp.value.trim();
  if (!okUrl(u)) { inp.setCustomValidity("Use um link que comece com https://"); inp.reportValidity(); return; }
  inp.setCustomValidity(""); anexos(id).push({ url: u, nome: u }); inp.value = ""; renderAnexos(id);
});
$("#peds").addEventListener("input", (e) => { const t = e.target.closest("[data-aj]"); if (t) S.rascunhos[t.dataset.aj] = t.value; });
$("#peds").addEventListener("click", async (e) => {
  const b = e.target.closest("[data-ajbtn]"); if (!b) return;
  const id = b.dataset.ajbtn, texto = (S.rascunhos[id] || "").trim(), m = document.getElementById("ajm-" + id);
  if (anexos(id).some((i) => i.enviando)) { m.className = "msg err"; m.textContent = "Espere os anexos terminarem de enviar."; return; }
  if (texto.length < 3) { m.className = "msg err"; m.textContent = "Descreva o ajuste."; return; }
  b.disabled = true; m.className = "msg"; m.textContent = "Enviando o ajuste…";
  try {
    const r = await api("pedirAjuste", { pedido: id, texto, anexos: anexos(id).map(({ url, path, nome, tipo }) => (path ? { path, nome, tipo } : { url, nome })) });
    if (r.disparado) { delete S.rascunhos[id]; delete S.ajAnexos[id]; }
    m.className = r.disparado ? "msg ok" : "msg err";
    m.textContent = r.disparado ? "Ajuste enviado. O Claude já começou." : r.motivo;
    await carregar(true);
  } catch (err) { m.className = "msg err"; m.textContent = err.message; b.disabled = false; }
});

$("#peds").addEventListener("click", async (e) => {
  const b = e.target.closest("[data-arq]"); if (!b) return;
  const p = (S.peds || []).find((x) => x.id === b.dataset.arq);
  if (!confirm(`Arquivar "${p ? p.titulo : "este pedido"}"?\n\nO vídeo, a capa e todo o material enviado serão apagados para liberar espaço. O registro do pedido continua na lista. Baixe antes o que quiser guardar.`)) return;
  b.disabled = true; b.textContent = "Arquivando…";
  try { await api("arquivar", { pedido: b.dataset.arq }); await carregar(true); }
  catch (err) { b.disabled = false; b.textContent = "Arquivar (apagar os arquivos)"; alert(err.message); }
});

// ---------- avisos (push) ----------
const b64 = (s) => Uint8Array.from(atob((s + "=".repeat((4 - (s.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
const podeAvisar = "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;
async function prepararAvisos(vapid) {
  const bt = $("#avisos");
  if (!vapid) return;
  if (!podeAvisar) { // iPhone: só funciona com o painel instalado na tela de início
    if (/iPhone|iPad/.test(navigator.userAgent)) { bt.hidden = false; bt.textContent = "Como ativar avisos no iPhone"; bt.onclick = () => { $("#avMsg").className = "msg"; $("#avMsg").textContent = "No Safari: toque em Compartilhar → Adicionar à Tela de Início, abra o painel pelo ícone novo e toque em “Ativar avisos”."; }; }
    return;
  }
  const reg = await navigator.serviceWorker.register("sw.js");
  const sub = await reg.pushManager.getSubscription();
  if (sub && Notification.permission === "granted") { bt.hidden = true; return; }
  bt.hidden = false;
  bt.onclick = async () => {
    const m = $("#avMsg");
    try {
      if ((await Notification.requestPermission()) !== "granted") throw new Error("Permissão de notificação negada no navegador.");
      const s2 = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64(vapid) });
      await api("avisosInscrever", { sub: s2.toJSON() });
      bt.hidden = true; m.className = "msg ok"; m.textContent = "Avisos ativados: você vai receber uma notificação quando cada vídeo ficar pronto.";
    } catch (err) { m.className = "msg err"; m.textContent = err.message || "Não deu para ativar os avisos."; }
  };
}

async function carregar(forcar = false) {
  const d = await api("listar");
  S.midia ||= {};
  for (const p of d.pedidos) { if (p.midia) S.midia[p.id] ||= p.midia; delete p.midia; } // links assinados mudam a cada consulta
  if (d.quem && S.quem?.id !== d.quem.id) { S.quem = d.quem; document.body.classList.toggle("adm", d.quem.admin); $("#pessoas").hidden = !d.quem.admin; $("#quemSou").textContent = "Entrou como " + d.quem.nome; $("#euNome").textContent = d.quem.nome; $("#euPapel").textContent = d.quem.admin ? "Administrador" : "Produção"; $("#euAv").textContent = d.quem.nome.split(/\s+/).map((x) => x[0]).join("").slice(0, 2).toUpperCase(); $("#mPessoas").hidden = !d.quem.admin; $("#fPessoas").hidden = !d.quem.admin; if (d.quem.admin) renderPessoas().catch(() => {}); }
  S.refs = d.referencias; renderRefs(); S.peds = d.pedidos; renderPeds(d.pedidos, forcar); if (document.body.dataset.v === "inicio") renderInicio();
  if (d.limite) {
    const pct = Math.min(100, (d.uso / d.limite) * 100);
    $("#uso").hidden = false; $("#uso").classList.toggle("alto", pct > 80);
    $("#usoTxt").textContent = `Armazenamento: ${(d.uso / 1048576).toFixed(0)} MB de ${(d.limite / 1048576).toFixed(0)} MB${pct > 80 ? " — arquive pedidos antigos para liberar espaço" : ""}`;
    $("#usoBar").style.width = pct.toFixed(1) + "%";
  }
  if (!S.avisosProntos) { S.avisosProntos = true; prepararAvisos(d.vapid).catch(() => {}); }
}

$("#go").onclick = async () => {
  const msg = $("#goMsg"), titulo = $("#titulo").value.trim(), briefing = $("#briefing").value.trim(), roteiro = $("#roteiro").value.trim();
  if (S.reedita) return ED.reenviar();
  if (S.ajusta) return ED.enviarAjuste();
  msg.className = "msg err";
  if (!titulo) { msg.textContent = "Dê um título ao vídeo."; $("#titulo").focus(); return; }
  if (rapida() && !ED.semTarja() && !$("#tx0").value.trim()) { msg.textContent = "Escreva o texto da tarja."; $("#tx0").focus(); return; }
  if (rapida() && ED.dividida() && !ED.temFoto()) { msg.textContent = "Envie a foto da parte de baixo (tela dividida)."; return; }
  if (rapida() && !S.bruto.length) { msg.textContent = "Envie o vídeo bruto (link ou arquivo)."; return; }
  if (!rapida() && !briefing && !roteiro) { msg.textContent = "Escreva o briefing ou cole o roteiro."; $("#briefing").focus(); return; }
  if (moscaSel() === "propria" && !S.mosca?.path) { msg.textContent = "Envie o arquivo da mosca ou escolha outra opção."; return; }
  if (S.bruto.concat(S.apoio).some((i) => i.enviando)) { msg.textContent = "Espere os arquivos terminarem de enviar."; return; }
  $("#go").disabled = true; msg.className = "msg"; msg.textContent = "Enviando o pedido…";
  try {
    const r = await api("criarPedido", { titulo, roteiro,
      // estilo de trilha vai junto do briefing: a sessão do Claude já lê o briefing inteiro
      briefing: [briefing, !rapida() && ($("#trilha").value || $("#trilhaObs").value.trim()) ? `Trilha: ${$("#trilha").value || "o editor escolhe"}${$("#trilhaObs").value.trim() ? " — " + $("#trilhaObs").value.trim() : ""}` : ""].filter(Boolean).join("\n\n"), bruto: S.bruto, apoio: S.apoio, referencias: [...S.sel], formato: fmt(), mosca: moscaSel(), moscaArquivo: S.mosca, vinheta: fmt() === "16:9" && $("#vinheta").checked, comLegenda: $("#comLeg").checked, semLegenda: $("#semLeg").checked, tarja: rapida() ? await ED.exportar() : null, linha: rapida() ? null : await montagem() });
    msg.className = r.disparado ? "msg ok" : "msg err";
    msg.textContent = r.disparado ? "Pedido enviado. O Claude já começou: acompanhe em Pedidos." : `Pedido salvo, mas ${r.motivo}`;
    if (r.disparado) { const tipo = rapida() ? "rapida" : "completa"; $("#f").reset(); document.querySelector(`input[name=tipo][value=${tipo}]`).checked = true; S.bruto = []; S.apoio = []; S.sel.clear(); S.mosca = null; $("#moscaDrop").hidden = true; $("#moscaMsg").textContent = "PNG com fundo transparente"; mostrarTipo(); ED.limpar(); renderList("bruto"); renderList("apoio"); }
    await carregar(true);
  } catch (err) { msg.className = "msg err"; msg.textContent = err.message; }
  $("#go").disabled = false;
};

// edição completa: a montagem feita na linha do tempo vai junto (o Claude parte dela); sem mexer, não vai nada
async function montagem() {
  const l = TL.estado(); if (!l.seq) return null;
  const mexeu = l.seq.length !== l.fontes.length || l.seq.some((c, i) => c.f !== i || c.a > 0.05 || c.b < l.fontes[i].dur - 0.05 || c.vel !== 1) || l.marcas.length || TL.camadas().length;
  return mexeu ? { ...l, camadas: await CM.exportar() } : null;
}
let timer = null;
async function abrir() {
  $("#login").hidden = true; $("#app").hidden = false;
  vista("inicio");
  try { await carregar(true); } catch (err) { $("#refs").innerHTML = `<div class="empty">${esc(err.message)}</div>`; }
  clearInterval(timer);
  timer = setInterval(() => { if (!document.hidden && S.senha && !S.baixando && !document.activeElement?.closest?.(".ajform") && !Object.values(S.ajAnexos).flat().some((i) => i.enviando)) carregar().catch(() => {}); }, 20000);
}

// ---------- celular: prévia fixa no topo também com o teclado aberto ----------
// O teclado do iPhone não encolhe a página, só a área visível (visualViewport): a tela da edição rápida
// acompanha essa área, a prévia fica em cima e os controles rolam por baixo, sempre visíveis.
if (window.visualViewport) {
  const vv = visualViewport, raiz = document.documentElement.style, insp = $(".insp");
  let base = 0;
  const digitando = () => document.activeElement?.matches?.("input:not([type=range]):not([type=checkbox]):not([type=radio]):not([type=file]),textarea,select");
  const ajustar = () => {
    base = Math.max(base, vv.height);
    raiz.setProperty("--vvH", vv.height + "px"); raiz.setProperty("--vvTop", vv.offsetTop + "px");
    document.body.classList.toggle("teclado", !!digitando() && vv.height < base * 0.8);
  };
  const mostrarCampo = () => { // campo em foco visível entre a prévia e o teclado
    const el = document.activeElement; if (!el || !insp.contains(el)) return;
    const c = insp.getBoundingClientRect(), r = el.getBoundingClientRect();
    if (r.bottom > c.bottom - 12) insp.scrollTop += r.bottom - c.bottom + 24; else if (r.top < c.top + 56) insp.scrollTop -= c.top + 56 - r.top;
  };
  vv.addEventListener("resize", () => { ajustar(); mostrarCampo(); });
  vv.addEventListener("scroll", ajustar);
  addEventListener("orientationchange", () => { base = 0; setTimeout(ajustar, 300); });
  document.addEventListener("focusin", () => { ajustar(); setTimeout(() => { ajustar(); mostrarCampo(); }, 350); });
  document.addEventListener("focusout", () => setTimeout(ajustar, 50));
  ajustar();
}

// altura da barra "Ordem de produção" no celular: as barras de ferramentas ficam logo acima dela
new ResizeObserver(([e]) => document.body.style.setProperty("--ordemH", e.target.getBoundingClientRect().height + "px")).observe($("#ordem"), { box: "border-box" }); // border-box: a margem do iPhone (safe area) também conta
// edição completa: o trilho mostra em que parte do pedido você está
{
  const links = [...document.querySelectorAll(".navc a")], vis = new Map();
  const io = new IntersectionObserver((es) => {
    for (const e of es) vis.set(e.target.id, e.isIntersecting);
    const id = links.map((a) => a.hash.slice(1)).find((i) => vis.get(i));
    if (id) links.forEach((a) => a.classList.toggle("on", a.hash === "#" + id));
  }, { rootMargin: "-60px 0px -55% 0px" });
  links.forEach((a) => io.observe($(a.hash)));
}


// ---------- início: destaque que gira entre as áreas, pedidos de hoje e estilos do cardápio ----------
const INI = { at: 0, x0: null };
function renderInicio() {
  const peds = (S.peds || []).filter((p) => !p.arquivado), hoje = new Date().toDateString();
  const prontos = (rap) => peds.filter((p) => p.status === "pronto" && !!p.tarja === rap).length;
  const deHoje = peds.filter((p) => new Date(p.criado_em).toDateString() === hoje);
  const itens = [
    { v: "completa", nm: "Edição completa", c: "#FFD318", n: prontos(false), nl: "entregues", ds: "Do bruto ao post: recorte do apresentador nos ganchos, legenda palavra a palavra, trilha e efeitos do banco do canal.", tags: ["Gancho", "Legenda", "Som"] },
    { v: "rapida", nm: "Edição rápida", c: "#E5484D", n: prontos(true), nl: "entregues", ds: "Você monta a tarja, os cortes e a legenda na hora; o vídeo sai pronto em poucos minutos.", tags: ["Tarja", "Corte", "9:16 e 16:9"] },
    { v: "pedidos", nm: "Pedidos", c: "#3E63DD", n: deHoje.filter((p) => p.status === "pronto").length, nl: "prontos hoje", ds: "Assista a prévia, baixe o vídeo final ou peça um ajuste sem sair da lista.", tags: ["Prévia", "Download", "Ajuste"] },
    { v: "estilos", nm: "Estilos", c: "#30A46C", n: (S.refs || []).length, nl: "no cardápio", ds: "Referências com receita e vídeo original para guiar cada pedido.", tags: ["Motion", "Apresentador", "VSL"] },
  ];
  const it = itens[INI.at = (INI.at + itens.length) % itens.length];
  document.body.style.setProperty("--brilho", it.c);
  $("#iniHero").style.setProperty("--pc", it.c);
  $("#iniHero").innerHTML = `<span class="selo">Um original GOAT</span><div class="num">${it.n}<small>${it.nl}</small></div>
    <div class="in"><div class="tags">${it.tags.map((t) => `<span class="chip">${t}</span>`).join("")}</div><div class="nm">${it.nm}</div><p>${it.ds}</p>
    <div class="acts"><button type="button" class="btW" data-abre="${it.v}"><svg viewBox="0 0 16 16"><path d="M5 3l8 5-8 5z" fill="currentColor"/></svg>Abrir</button><button type="button" class="btO" data-vista="pedidos">Ver pedidos</button></div></div>
    <div class="nav"><button type="button" aria-label="Anterior" data-d="-1">‹</button><button type="button" aria-label="Próximo" data-d="1">›</button></div>`;
  $("#iniDots").innerHTML = itens.map((x, i) => `<button type="button" class="${i === INI.at ? "on" : ""}" data-i="${i}" aria-label="${x.nm}"></button>`).join("");
  $("#iniData").textContent = new Date().toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
  const linha = (p) => { const st = STAT[p.status] ? p.status : "enviado", d = new Date(p.criado_em);
    return `<button type="button" data-ir="${esc(p.id)}"><span class="th">${esc((p.titulo || "?").split(/\s+/).filter((w) => /^\p{Lu}/u.test(w)).map((w) => w[0]).join("").slice(0, 3) || "•")}</span><span><b>${esc(p.titulo)}</b><small>${p.tarja ? "Rápida" : "Completa"} · ${d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</small></span><span class="chip ${st}">${STAT[st]}</span></button>`; };
  $("#iniHoje").innerHTML = deHoje.slice(0, 6).map(linha).join("") || '<p class="empty" style="padding:8px 0">Nenhum pedido hoje.</p>';
  $("#iniProntos").innerHTML = peds.filter((p) => p.status === "pronto").slice(0, 4).map(linha).join("") || '<p class="empty" style="padding:8px 0">Nada entregue ainda.</p>';
  $("#iniEst").innerHTML = (S.refs || []).filter((r) => r.notas).slice(0, 4).map((r) => `<button type="button" class="est" data-ref="${esc(r.id)}">${r.tags?.[0] ? `<span class="chip">${esc(r.tags[0])}</span>` : ""}<b>${esc(r.nome)}</b><small>${esc(r.notas)}</small></button>`).join("");
}
const abrirEstilos = (id) => { if (id) { S.sel.add(id); renderRefs(); } vista("completa"); $("#refDrop").open = true; $("#cEstilo").scrollIntoView({ block: "start" }); };
$("#iniHero").addEventListener("click", (e) => { const d = e.target.closest("[data-d]"); if (d) { INI.at += +d.dataset.d; renderInicio(); } const a = e.target.closest("[data-abre]"); if (a) a.dataset.abre === "estilos" ? abrirEstilos() : vista(a.dataset.abre); });
$("#iniDots").addEventListener("click", (e) => { const b = e.target.closest("[data-i]"); if (b) { INI.at = +b.dataset.i; renderInicio(); } });
$("#iniHero").addEventListener("pointerdown", (e) => (INI.x0 = e.clientX));
$("#iniHero").addEventListener("pointerup", (e) => { if (INI.x0 != null && Math.abs(e.clientX - INI.x0) > 50) { INI.at += e.clientX < INI.x0 ? 1 : -1; renderInicio(); } INI.x0 = null; });
$("#iniHero").addEventListener("keydown", (e) => { if (e.key === "ArrowLeft" || e.key === "ArrowRight") { INI.at += e.key === "ArrowRight" ? 1 : -1; renderInicio(); } });
$("#iniEst").addEventListener("click", (e) => { const b = e.target.closest("[data-ref]"); if (b) abrirEstilos(b.dataset.ref); });
$("#iniVerEst").onclick = () => abrirEstilos();
// menu do usuário (pílula da barra de cima)
const menuEu = (abre) => { $("#menuEu").hidden = !abre; $("#eu").setAttribute("aria-expanded", abre); };
$("#eu").onclick = () => menuEu($("#menuEu").hidden);
document.addEventListener("click", (e) => { if (!e.target.closest("#eu,#menuEu")) menuEu(false); });
$("#mPessoas").onclick = () => { menuEu(false); vista("pessoas"); };
$("#mSenha").onclick = () => { menuEu(false); $("#trocar").click(); };
$("#mSair").onclick = () => { menuEu(false); $("#sair").click(); };

if (S.senha && S.login) abrir();

// rodinha de atualizar os pedidos na hora (o automático pausa enquanto o app fica em segundo plano)
$("#atualizar").addEventListener("click", async (e) => {
  const b = e.currentTarget; if (b.classList.contains("gira")) return;
  b.classList.add("gira");
  try { await carregar(true); } catch (err) { alert(err.message); } finally { b.classList.remove("gira"); }
});
document.addEventListener("visibilitychange", () => { if (!document.hidden && S.senha) carregar().catch(() => {}); });
