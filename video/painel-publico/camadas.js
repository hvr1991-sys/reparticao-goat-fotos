// Camadas da linha do tempo (as duas edições): texto, imagem ou vídeo por cima do vídeo, com entrada e saída.
// Prévia: elementos sobre #prev (arrastar muda a posição). No pedido: texto e imagem viram PNG do quadro inteiro
// (o que se vê é o que sai); vídeo vai como arquivo com posição/largura. video/tools/rapido.py aplica.
const CM = (() => {
  const prev = $("#prev"), camada = $("#cmdLayer");
  const els = new Map(); // id → elemento da prévia
  let n = 0, arr = null;
  const L = () => TL.camadas(), sel = () => L()[TL.selC()];
  const quadro = () => ({ "16:9": [1920, 1080], "4:5": [1080, 1350], "1:1": [1080, 1080] })[fmt()] || [1080, 1920];
  const fonte = (c) => `700 ${c.tam}px "GOAT Barlow"`;

  // texto: caixa medida no quadro (px) e desenho centrado em (cx, cy)
  function medir(c, ctx) {
    ctx.font = fonte(c); const ls = (c.texto || " ").split("\n"), lh = c.tam * 1.05, p = c.fundo ? c.tam * 0.3 : c.tam * 0.12;
    return { ls, lh, w: Math.ceil(Math.max(...ls.map((l) => ctx.measureText(l).width)) + 2 * p), h: Math.ceil(ls.length * lh + 2 * p) };
  }
  function pintarTexto(ctx, c, cx, cy) {
    const m = medir(c, ctx);
    if (c.fundo) { ctx.fillStyle = c.fundo; ctx.beginPath(); ctx.roundRect(cx - m.w / 2, cy - m.h / 2, m.w, m.h, c.tam * 0.18); ctx.fill(); }
    ctx.font = fonte(c); ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = c.cor || "#fff";
    if (!c.fundo) { ctx.shadowColor = "rgba(0,0,0,.55)"; ctx.shadowBlur = c.tam * 0.12; ctx.shadowOffsetY = c.tam * 0.03; }
    m.ls.forEach((l, i) => ctx.fillText(l, cx, cy + (i - (m.ls.length - 1) / 2) * m.lh));
    ctx.shadowColor = "transparent";
  }

  // ---------- prévia ----------
  function elemento(c) {
    let el = els.get(c.id);
    if (!el || el.dataset.tipo !== c.tipo) {
      el?.remove();
      el = document.createElement(c.tipo === "texto" ? "canvas" : c.tipo === "video" ? "video" : "img");
      el.className = "cmd"; el.dataset.tipo = c.tipo; el.dataset.id = c.id;
      if (c.tipo === "video") { el.muted = true; el.playsInline = true; el.preload = "auto"; }
      if (c.tipo !== "texto") { if (/^https?:/.test(c.src || "")) el.crossOrigin = "anonymous"; el.src = c.src || ""; el.onload = el.onloadedmetadata = () => { c.ar = (el.naturalHeight || el.videoHeight) / (el.naturalWidth || el.videoWidth) || c.ar || 1; desenhar(); }; }
      camada.append(el); els.set(c.id, el);
    }
    return el;
  }
  function desenhar() {
    const [W, H] = quadro(), vivos = new Set(); $("#vMonta").dataset.fmt = $("#vCompleta").dataset.fmt = fmt(); // a prévia da completa segue o formato
    for (const c of L()) {
      vivos.add(c.id); const el = elemento(c);
      let w, h;
      if (c.tipo === "texto") {
        const m = medir(c, el.getContext("2d")); el.width = m.w; el.height = m.h;
        pintarTexto(el.getContext("2d"), c, m.w / 2, m.h / 2); w = m.w; h = m.h;
      } else { w = c.w * W; h = w * (c.ar || 1); }
      Object.assign(el.style, { left: ((c.x * W - w / 2) / W) * 100 + "%", top: ((c.y * H - h / 2) / H) * 100 + "%", width: (w / W) * 100 + "%" });
      el.classList.toggle("on", c === sel());
    }
    for (const [id, el] of els) if (!vivos.has(id)) { el.remove(); els.delete(id); }
    agora(TL.agora());
  }
  function agora(T) { // quem aparece na agulha; vídeo por cima acompanha o principal
    const tocando = !$("#pvVid").paused;
    for (const c of L()) {
      const el = els.get(c.id); if (!el) continue;
      const ve = T >= c.T0 && T < c.T1; el.hidden = !ve;
      if (c.tipo !== "video") continue;
      if (!ve) { if (!el.paused) el.pause(); continue; }
      const t = T - c.T0;
      if (tocando) { if (el.paused) el.play().catch(() => {}); if (Math.abs(el.currentTime - t) > 0.3) el.currentTime = t; }
      else { if (!el.paused) el.pause(); if (Math.abs(el.currentTime - t) > 0.05) el.currentTime = t; }
    }
  }

  // ---------- arrastar na prévia ----------
  camada.addEventListener("pointerdown", (e) => {
    const el = e.target.closest(".cmd"); if (!el) return;
    e.stopPropagation();
    const i = L().findIndex((c) => c.id === +el.dataset.id); if (i < 0) return;
    TL.selecionarCam(i); painel(); abrirAba();
    const c = L()[i]; arr = { c, x0: e.clientX, y0: e.clientY, x: c.x, y: c.y, moveu: false };
    camada.setPointerCapture(e.pointerId);
  });
  camada.addEventListener("pointermove", (e) => {
    if (!arr) return; const r = prev.getBoundingClientRect(), dx = e.clientX - arr.x0, dy = e.clientY - arr.y0;
    if (!arr.moveu && Math.hypot(dx, dy) < 3) return;
    if (!arr.moveu) { arr.moveu = true; TL.guardar(); }
    arr.c.x = +(arr.x + dx / r.width).toFixed(4); arr.c.y = +(arr.y + dy / r.height).toFixed(4); desenhar();
  });
  const solta = () => { arr = null; };
  camada.addEventListener("pointerup", solta); camada.addEventListener("pointercancel", solta);

  // ---------- painel ----------
  const abrirAba = () => { if (document.body.dataset.v === "rapida") document.querySelector(".tabs [data-tab=camadas]")?.click(); };
  function nova(c) {
    const T = TL.agora(), d = Math.min(4, Math.max(0.5, TL.total() - T));
    TL.guardar(); L().push({ id: ++n, x: 0.5, y: 0.3, w: 0.4, tam: 90, cor: "#ffffff", fundo: "", texto: "", T0: Math.max(0, Math.min(T, TL.total() - d)), T1: 0, ...c });
    const k = L()[L().length - 1]; k.T1 = k.T0 + d;
    TL.selecionarCam(L().length - 1); TL.mexeuCam(); abrirAba();
  }
  $("#cmTexto").onclick = () => { if (!TL.total()) return msg("Abra o vídeo primeiro.", true); nova({ tipo: "texto", texto: "TEXTO" }); $("#cmTx").focus(); $("#cmTx").select(); };
  $("#cmArq").onchange = async () => {
    const f = $("#cmArq").files[0]; $("#cmArq").value = ""; if (!f) return;
    if (!TL.total()) return msg("Abra o vídeo primeiro.", true);
    const tipo = /^video\//.test(f.type) || /\.(mov|mp4|m4v|webm)$/i.test(f.name) ? "video" : "img";
    nova({ tipo, nome: f.name, src: URL.createObjectURL(f), enviando: true, w: tipo === "video" ? 0.45 : 0.35 });
    const c = sel(), l = []; msg(`Enviando ${f.name}…`);
    await upload([f], null, l, () => {});
    delete c.enviando; c.fonte = l[0]?.path ? { path: l[0].path, nome: f.name } : null;
    msg(c.fonte ? `${f.name} pronto.` : `Falha ao enviar ${f.name}.`, !c.fonte);
  };
  const msg = (t, err) => { $("#cmMsg").className = "msg" + (err ? " err" : " ok"); $("#cmMsg").textContent = t; };
  function painel() {
    const c = sel(); $("#cmEd").hidden = !c; if (!c) return;
    $("#cmTit").textContent = c.tipo === "texto" ? "Texto" : c.tipo === "video" ? "Vídeo por cima: " + (c.nome || "") : "Imagem: " + (c.nome || "");
    for (const el of document.querySelectorAll("#cmEd [data-so]")) el.hidden = el.dataset.so !== (c.tipo === "texto" ? "texto" : "midia");
    if (document.activeElement !== $("#cmTx")) $("#cmTx").value = c.texto;
    $("#cmTam").value = c.tam; $("#cmLarg").value = Math.round(c.w * 100); $("#cmCor").value = c.cor; $("#cmFundo").value = c.fundo;
    $("#cmTempo").textContent = `Entra aos ${TL.tc(c.T0)} · sai aos ${TL.tc(c.T1)}. Na linha do tempo: arraste o bloco ou as pontas.`;
  }
  const muda = (fn, guarda = true) => { const c = sel(); if (!c) return; if (guarda) TL.guardar(); fn(c); delete c.arq; TL.mexeuCam(); };
  $("#cmTx").addEventListener("focus", () => TL.guardar());
  $("#cmTx").addEventListener("input", (e) => muda((c) => (c.texto = e.target.value), false));
  $("#cmTam").addEventListener("pointerdown", () => TL.guardar()); $("#cmTam").addEventListener("input", (e) => muda((c) => (c.tam = +e.target.value), false));
  $("#cmLarg").addEventListener("pointerdown", () => TL.guardar()); $("#cmLarg").addEventListener("input", (e) => muda((c) => (c.w = +e.target.value / 100), false));
  $("#cmCor").onchange = (e) => muda((c) => (c.cor = e.target.value));
  $("#cmFundo").onchange = (e) => muda((c) => (c.fundo = e.target.value));
  $("#cmIn").onclick = () => muda((c) => { c.T0 = Math.min(TL.agora(), c.T1 - 0.2); });
  $("#cmOut").onclick = () => muda((c) => { c.T1 = Math.max(TL.agora(), c.T0 + 0.2); });
  $("#cmCentro").onclick = () => muda((c) => { c.x = 0.5; });
  $("#cmDel").onclick = () => { if (sel()) $("#tlDel").click(); };

  // ---------- pedido ----------
  async function exportar() {
    const [W, H] = quadro(), out = [], r3 = (x) => +x.toFixed(3);
    await document.fonts.load('700 80px "GOAT Barlow"');
    for (const c of L()) {
      if (c.enviando) throw new Error("Espere as camadas terminarem de enviar.");
      const base = { tipo: c.tipo, T0: r3(c.T0), T1: r3(c.T1), x: c.x, y: c.y, w: c.w, texto: c.texto, tam: c.tam, cor: c.cor, fundo: c.fundo, fonte: c.fonte || null };
      if (c.tipo === "video") { if (c.fonte) out.push({ ...base, arq: c.fonte }); continue; }
      const chave = JSON.stringify([base, W, H]);
      if (!(c.arq && c.chave === chave)) { // texto/imagem: PNG do quadro inteiro, transparente
        const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const ctx = cv.getContext("2d");
        if (c.tipo === "texto") pintarTexto(ctx, c, c.x * W, c.y * H);
        else { const im = els.get(c.id); if (!im?.naturalWidth) continue; const w = c.w * W, h = w * (c.ar || 1); ctx.drawImage(im, c.x * W - w / 2, c.y * H - h / 2, w, h); }
        const blob = await new Promise((ok) => cv.toBlob(ok, "image/png")), l = [];
        await upload([new File([blob], `camada-${c.id}.png`, { type: "image/png" })], null, l, () => {});
        if (!l[0]?.path) throw new Error("Falha ao enviar uma camada.");
        c.arq = { path: l[0].path, nome: `camada-${c.id}.png` }; c.chave = chave;
      }
      out.push({ ...base, arq: c.arq });
    }
    return out;
  }
  // reedição: camadas salvas voltam editáveis (srcs = links das imagens/vídeos originais)
  const restaurar = (lista, srcs = []) => (lista || []).map((c, i) => ({ ...c, id: ++n, src: srcs[i] || "", chave: undefined }));

  Object.assign(TL.G, { camadas: agora, selCam: () => { painel(); desenhar(); } });
  new ResizeObserver(desenhar).observe(prev);
  document.querySelectorAll("input[name=fmt]").forEach((r) => r.addEventListener("change", desenhar));
  return { exportar, restaurar, desenhar, pintarTexto };
})();
