// Análise de lance: o dono envia o vídeo, marca os momentos, aprova a prévia e o MP4 vira clipe do projeto.
// O desenho é feito por video/tools/lance.py na sessão do Claude (precisa de Python e ffmpeg); aqui só a tela.
const LANCE = (() => {
  const v = $("#laVid");
  let it = null, momentos = [], lado = "nosso", ped = null, sig = "", geracao = 0;
  const seg = (t) => t.toFixed(1).replace(".", ",") + " s", msg = (t, tipo = "") => { $("#laMsg").className = "msg " + tipo; $("#laMsg").textContent = t; };
  const noPonto = () => momentos.find((m) => Math.abs(m.t - v.currentTime) < 0.06);
  const pedido = () => (S.peds || []).find((p) => p.id === ped && p.lance);

  // ---------- passo 1: vídeo ----------
  function abrir(src) {
    geracao++; momentos = [];
    if (/^https?:/.test(src)) v.crossOrigin = "anonymous"; else v.removeAttribute("crossorigin");
    v.src = src; desenhar();
  }
  function trocar() { it = null; geracao++; momentos = []; v.removeAttribute("src"); v.load(); $("#laFaixa").style.backgroundImage = ""; msg(""); desenhar(); }
  async function arquivo(f) {
    if (!f) return;
    trocar(); abrir(URL.createObjectURL(f));
    if (f.size > MAX) return msg(`${f.name} passa de 50 MB: dá para marcar os momentos aqui, mas cole também o link do Drive do mesmo vídeo.`, "err");
    const g = geracao, l = []; it = { nome: f.name, enviando: true }; desenhar();
    await upload([f], null, l, () => {});
    if (g !== geracao) return; // trocou o vídeo no meio do envio
    it = l[0] || null; if (!it) msg(`Falha ao enviar ${f.name}: tente de novo.`, "err"); desenhar();
  }
  async function link() {
    const url = $("#laLink").value.trim(), local = !it && v.src.startsWith("blob:"); // arquivo grande já aberto: o link é só a origem
    if (!okUrl(url)) return msg("Use um link que comece com https://", "err");
    $("#laLink").value = ""; const novo = { url, nome: url };
    if (local) { it = novo; msg("Link guardado. O Claude baixa o original por ele.", "ok"); return desenhar(); }
    trocar(); it = novo; const g = geracao; desenhar(); msg(/instagr/.test(url) ? "Baixando o vídeo do Instagram (1 a 3 minutos)…" : "Abrindo o vídeo…");
    try { const src = await abrirLink(novo, () => g === geracao); if (g !== geracao) return; if (src) abrir(src); msg(""); }
    catch (e) { if (g === geracao) msg(e.message + " Você ainda pode pedir a prévia só com o texto.", "err"); }
  }
  $("#laArq").onchange = () => { arquivo($("#laArq").files[0]); $("#laArq").value = ""; };
  $("#laLinkOk").onclick = link; $("#laTrocar").onclick = trocar;

  // ---------- passo 1: marcar no quadro ----------
  v.onloadedmetadata = () => { $("#laQ").style.aspectRatio = `${v.videoWidth}/${v.videoHeight}`; $("#laQ").style.setProperty("--ar", v.videoWidth / v.videoHeight); desenhar(); tira(); };
  v.onerror = () => v.src && msg("Este navegador não abre esse vídeo. Você ainda pode pedir a prévia só com o texto.", "err");
  v.ontimeupdate = v.onseeked = v.onplay = v.onpause = () => agulha();
  function novoMomento() { let m = noPonto(); if (!m) { m = { t: +v.currentTime.toFixed(3), texto: "", pontos: [] }; momentos.push(m); momentos.sort((a, b) => a.t - b.t); } return m; }
  $("#laQ").addEventListener("click", (e) => {
    if (!v.videoWidth) return;
    v.pause(); const p = e.target.closest("[data-p]"), m0 = noPonto();
    if (p && m0) { m0.pontos.splice(+p.dataset.p, 1); return desenhar(); } // tocar de novo na marca apaga
    if (momentos.length >= 12 && !m0) return msg("Até 12 momentos por lance.", "err");
    const r = v.getBoundingClientRect(), m = novoMomento(); if (m.pontos.length >= 8) return;
    m.pontos.push({ x: +((e.clientX - r.left) / r.width).toFixed(4), y: +((e.clientY - r.top) / r.height).toFixed(4), lado }); desenhar();
  });
  $("#laPlay").onclick = () => (v.paused ? v.play().catch(() => {}) : v.pause());
  $("#laMarca").onclick = () => { if (!v.videoWidth) return; v.pause(); const m = novoMomento(); desenhar(); document.querySelector(`[data-mt="${momentos.indexOf(m)}"]`)?.focus(); };
  $("#laPos").oninput = (e) => { v.pause(); v.currentTime = +e.target.value; };
  $("#laLado").addEventListener("click", (e) => { const b = e.target.closest("[data-l]"); if (!b) return; lado = b.dataset.l; for (const x of $("#laLado").children) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); } });
  $("#laMom").addEventListener("input", (e) => { if (e.target.dataset.mt) momentos[+e.target.dataset.mt].texto = e.target.value; });
  $("#laMom").addEventListener("click", (e) => { const x = e.target.closest("[data-mx]"), t = e.target.closest("[data-mi]"); if (x) { momentos.splice(+x.dataset.mx, 1); desenhar(); } else if (t) { v.pause(); v.currentTime = momentos[+t.dataset.mi].t; } });
  function agulha() {
    const d = v.duration || 0; $("#laPos").max = d || 1; if (document.activeElement !== $("#laPos") || !v.paused) $("#laPos").value = v.currentTime;
    $("#laTc").textContent = `${seg(v.currentTime || 0)} / ${seg(d)}`; $("#laPlay").textContent = v.paused ? "Tocar" : "Pausar";
    $("#laFaixa u").style.left = (d ? (v.currentTime / d) * 100 : 0) + "%";
    const m = v.paused && noPonto(); $("#laMks").innerHTML = m ? m.pontos.map((p, i) => `<button type="button" class="mk ${p.lado === "rival" ? "r" : ""}" data-p="${i}" style="left:${p.x * 100}%;top:${p.y * 100}%" aria-label="Apagar esta marca"></button>`).join("") : "";
  }
  function desenhar() {
    const tem = !!v.videoWidth;
    $("#laSem").hidden = !!it; $("#laCom").hidden = !it; $("#laNome").textContent = it ? it.nome + (it.enviando ? " · enviando…" : "") : "";
    $("#laVazio").hidden = !!v.src; $("#laDica").hidden = !tem; $("#laBarra").inert = !tem; $("#laBarra").style.opacity = tem ? 1 : 0.4;
    $("#laMom").innerHTML = momentos.map((m, i) => `<div class="mom"><button type="button" class="tm" data-mi="${i}">${seg(m.t)}</button><span><input class="campo" data-mt="${i}" maxlength="80" value="${esc(m.texto)}" placeholder="Frase curta (opcional)" aria-label="Frase do momento ${seg(m.t)}"><small>${m.pontos.length ? `${m.pontos.length} jogador${m.pontos.length > 1 ? "es" : ""} marcado${m.pontos.length > 1 ? "s" : ""}` : "nenhum jogador marcado"}</small></span><button type="button" class="x2" data-mx="${i}" aria-label="Apagar momento">×</button></div>`).join("") || `<p class="ds">Pare o vídeo no momento e toque nos pés do jogador. Sem marcar, o Claude segue o texto acima.</p>`;
    $("#laDs").innerHTML = v.duration ? momentos.map((m) => `<s style="left:${(m.t / v.duration) * 100}%"></s>`).join("") : "";
    agulha();
  }
  async function tira() { // miniaturas da faixa, tiradas do próprio vídeo
    const g = geracao, n = 12, x = document.createElement("video"), cv = document.createElement("canvas"); cv.width = n * 80; cv.height = 45;
    x.muted = true; x.playsInline = true; if (/^https?:/.test(v.src)) x.crossOrigin = "anonymous"; x.src = v.src;
    const espera = (ev) => new Promise((ok) => { x.addEventListener(ev, ok, { once: true }); setTimeout(ok, 4000); });
    try {
      await espera("loadeddata");
      for (let i = 0; i < n && g === geracao; i++) { x.currentTime = ((i + 0.5) * v.duration) / n; await espera("seeked"); cv.getContext("2d").drawImage(x, i * 80, 0, 80, 45); }
      if (g === geracao) $("#laFaixa").style.backgroundImage = `url(${cv.toDataURL("image/jpeg", 0.6)})`;
    } catch { /* site sem permissão de leitura: faixa sem miniatura */ }
  }

  $("#laPedir").onclick = async () => {
    const destacar = $("#laDest").value.trim(), titulo = $("#laTit").value.trim();
    if (!it) return msg("Envie o vídeo do lance ou cole o link.", "err");
    if (it.enviando) return msg("Espere o vídeo terminar de enviar.", "err");
    if (destacar.length < 3 && !momentos.length) { $("#laDest").focus(); return msg("Diga o que destacar ou marque um momento.", "err"); }
    if (!$("#laDir").checked) return msg("Confirme que o canal pode usar esta imagem.", "err");
    $("#laPedir").disabled = true; msg("Enviando…");
    try {
      const r = await api("criarPedido", { titulo: titulo || "Análise de lance", bruto: [it], mosca: "goat", comLegenda: false, semLegenda: true, direito: true, lance: { destacar, titulo, nomes: $("#laNomes").value.trim(), formato: document.querySelector("input[name=laFmt]:checked").value, momentos } });
      await carregar(true);
      if (!r.disparado) throw new Error("Pedido salvo, mas " + r.motivo);
      trocar(); for (const k of ["laDest", "laTit", "laNomes"]) $("#" + k).value = ""; $("#laDir").checked = false; ver(r.id);
    } catch (e) { msg(e.message, "err"); }
    $("#laPedir").disabled = false;
  };

  // ---------- passos 2 e 3: seguem o pedido ----------
  function ver(id) { ped = id; sig = ""; vista("lance"); }
  const passo = (n) => { $("#vLance").dataset.passo = n; document.querySelectorAll("#laPassos b").forEach((b, i) => { b.classList.toggle("on", i + 1 === n); b.toggleAttribute("aria-current", i + 1 === n); }); };
  const mp4s = (p) => (p.entregas || []).filter((e) => okUrl(e.url) && /\.mp4$/i.test(e.nome));
  function render() {
    const p = pedido(), espera = (S.peds || []).filter((x) => x.lance && !x.arquivado && x.status === "aprovar");
    $("#laEspera").innerHTML = espera.map((x) => `<button type="button" class="b2" data-lance="${esc(x.id)}">Prévia esperando seu ok: <b>${esc(x.titulo)}</b></button>`).join("");
    if (!p) { ped = null; sig = ""; $("#laVer1").innerHTML = $("#laVer2").innerHTML = ""; passo(1); return; }
    const s = JSON.stringify([p.id, p.status, p.notas, p.lance.rodada, mp4s(p).length]); // links assinados mudam sempre: ficam fora
    if (s === sig) return; sig = s; const L = p.lance, fmtT = L.formato === "16:9" ? "deitado" : "em pé";
    const novo = `<button type="button" class="lnk" data-la="nova">Começar outra análise</button>`;
    if (p.status === "aprovar") {
      passo(2);
      $("#laVer1").innerHTML = `<h1>Confira a prévia</h1><p class="ds">O vídeo só é montado depois do seu ok.</p>${p.notas ? `<p class="ds">${esc(p.notas)}</p>` : ""}<span class="lbl">Roteiro</span><div>${(L.resumo || []).map((r) => `<div class="mom"><time>${seg(r.t)}</time><span>${esc(r.texto)}${r.detalhe ? `<small>${esc(r.detalhe)}</small>` : ""}</span></div>`).join("")}</div>
        <label class="lbl" for="laMuda">Quer mudar algo?</label><textarea class="campo" id="laMuda" rows="3" maxlength="2000" placeholder="Ex.: na parada 2, circular o outro jogador"></textarea>
        <button type="button" class="b2" data-la="mudar">Pedir outra prévia</button><button type="button" class="go" data-la="ok">Aprovar e montar</button><p class="msg" id="laMsg2" role="status"></p>
        <p class="aviso">Confira cada círculo e cada nome. As linhas são desenho para explicar a jogada: não medem o campo nem provam impedimento.</p>${novo}`;
      $("#laVer2").innerHTML = `<div class="prv">${(L.previas || []).map((u, i) => (okUrl(u) ? `<figure><a href="${esc(u)}" target="_blank" rel="noopener"><img src="${esc(u)}" alt="Prévia ${i + 1}"></a></figure>` : "")).join("")}</div>`;
    } else if (p.status === "pronto" && mp4s(p).length) {
      passo(3); const e = mp4s(p).pop(), capa = (p.entregas || []).filter((x) => ehImg(x.nome) && okUrl(x.url)).pop();
      $("#laVer1").innerHTML = `<h1>Análise pronta</h1><p class="ds">Também fica guardada em Pedidos.</p><span class="lbl">Arquivo</span><div class="grp"><div class="cell">${esc(e.nome)}</div></div>${p.notas ? `<p class="aviso">${esc(p.notas)}</p>` : ""}
        <span class="lbl">Outra versão</span><button type="button" class="b2" data-la="outro">Fazer também ${L.formato === "16:9" ? "em pé" : "deitado"}</button><p class="msg" id="laMsg2" role="status"></p>${novo}`;
      $("#laVer2").innerHTML = `<div class="fim"><video controls playsinline preload="metadata"${capa ? ` poster="${esc(capa.url)}"` : ""} src="${esc(e.previa || e.url)}"></video><div><h2>Usar como clipe</h2><p>Entra no fim da linha do tempo, como qualquer vídeo: dá para cortar, mover e pôr tarja e legenda.</p><button type="button" class="go" data-la="rapida">Pôr na edição rápida</button><button type="button" class="b2" data-la="completa">Pôr na edição completa</button><a class="b2" href="${esc(e.url)}" download data-baixar="${esc(e.nome)}">Baixar MP4</a><p class="msg" id="laMsg3" role="status"></p></div></div>`;
    } else {
      const montando = !!L.aprovado; passo(montando ? 3 : 2);
      const erro = p.status === "erro";
      $("#laVer1").innerHTML = `<h1>${erro ? "Precisa de ajuda" : montando ? "Montando o vídeo" : "Fazendo a prévia"}</h1><p class="ds">${erro ? esc(p.notas) : montando ? `Prévia aprovada. O vídeo sai ${fmtT}.` : "Pode sair desta tela: você recebe um aviso quando a prévia chegar."}</p>${erro ? `<button type="button" class="b2" data-ir="${esc(p.id)}">Abrir em Pedidos</button>` : ""}${novo}`;
      $("#laVer2").innerHTML = `<p class="prv ds">${erro ? "" : esc(p.notas || "Na fila.")}</p>`;
    }
  }
  $("#vLance").addEventListener("click", async (ev) => {
    const b = ev.target.closest("[data-la]"); if (!b) return; const a = b.dataset.la, p = pedido();
    if (a === "nova") { ped = null; return render(); }
    if (!p) return; const m = $(a === "rapida" || a === "completa" ? "#laMsg3" : "#laMsg2"), diz = (t, tipo = "") => { m.className = "msg " + tipo; m.textContent = t; };
    b.disabled = true; diz("Um instante…");
    try {
      if (a === "ok" || a === "mudar") {
        const texto = $("#laMuda").value.trim();
        if (a === "mudar" && texto.length < 3) throw new Error("Diga o que mudar.");
        if (a === "ok" && texto && !confirm("Você escreveu uma mudança. Aprovar assim mesmo, sem ela?")) { b.disabled = false; return diz(""); }
        const r = await api("lanceResponder", { pedido: p.id, ok: a === "ok", texto }); if (!r.disparado) throw new Error(r.motivo);
        await carregar(true);
      } else if (a === "outro") {
        const f = p.lance.formato === "16:9" ? "em pé (9:16)" : "deitada (16:9)";
        const r = await api("pedirAjuste", { pedido: p.id, texto: `Análise de lance: faça também a versão ${f}, com o mesmo roteiro aprovado.` }); if (!r.disparado) throw new Error(r.motivo);
        await carregar(true);
      } else { // vira clipe normal: cópia própria no bruto e no fim da linha do tempo
        if (S.reedita || S.ajusta) throw new Error("Termine ou cancele a reedição aberta na edição rápida antes.");
        const nome = mp4s(p).pop().nome;
        if (!TL.tem(nome)) { // já está no projeto (a rápida e a completa usam a mesma linha do tempo): só abre
          const c = await api("entregaComoBruto", { pedido: p.id, nome });
          S.bruto.push({ path: c.path, nome: c.nome, tipo: c.tipo }); renderList("bruto"); S.pvVideo = S.pvVideo || "local";
          TL.adicionar(c.src, { nome: c.nome, ref: c.nome });
        }
        diz(""); b.disabled = false; vista(a);
      }
    } catch (e) { b.disabled = false; diz(e.message, "err"); }
  });
  document.addEventListener("click", (e) => { const b = e.target.closest("[data-lance]"); if (b) ver(b.dataset.lance); });
  desenhar();
  return { render };
})();
