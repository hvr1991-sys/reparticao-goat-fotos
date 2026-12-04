// Editor de tarjas da edição rápida: prévia ao vivo; o que se vê aqui vira as camadas PNG que o vídeo usa
// (camada = tarja + textos, durante o tempo pedido; fixo = mosca, o vídeo todo). video/tools/rapido.py só as sobrepõe.
const ED = (() => {
  const W = 1080, H = 1920;
  // posição original de cada modelo no quadro 1080×1920 e textos [x, y, tamanho] relativos ao canto da tarja
  const MOD = {
    aspas: { x: 167, y: 1199, t: [[381, 136, 82], [381, 231, 36]] },
    simples: { x: 167, y: 1227, t: [[373, 118, 82], [373, 196, 36]] },
    dividida: { x: 0, y: 878, t: [[555, 139, 82], [555, 202, 38]], div: true },
    "dividida-sem": { x: 0, y: 906, t: [[555, 111, 82], [555, 174, 38]], div: true },
  };
  const MOSCA = { unifor: "tarjas/mosca-goat-unifor.png", goat: "tarjas/mosca-goat.png", amarelo: "tarjas/logo-amarelo.png" };
  const COR = { branco: "#ffffff", amarelo: "#FFD318" };
  const IM = {};
  let C;

  const padrao = (m, velho = C) => ({
    modelo: m, tx: MOD[m].x, ty: MOD[m].y, ts: 100,
    textos: MOD[m].t.map(([dx, dy, tam], i) => ({ t: velho?.textos?.[i]?.t ?? "", dx, dy, tam, cor: velho?.textos?.[i]?.cor ?? (i ? "amarelo" : "branco") })),
    mx: velho?.mx ?? 874, my: velho?.my ?? 150, mw: velho?.mw ?? 150,
    legY: MOD[m].div ? 780 : velho?.legY ?? 1090, legTam: velho?.legTam ?? 64, legCor: MOD[m].div ? "amarelo" : velho?.legCor ?? "branco",
    inicio: MOD[m].div ? 0 : velho?.inicio || 0.3, duracao: MOD[m].div ? 0 : velho?.duracao || 6, camada: velho?.camada, fixo: velho?.fixo, foto: velho?.foto,
  });
  const div = () => !!MOD[C.modelo].div;
  const moscaSrc = () => (moscaSel() === "propria" ? S.moscaPrev : MOSCA[moscaSel()]);
  const altTarja = () => (IM[`tarjas/${C.modelo}.png`]?.height || 230) * C.ts / 100;
  // faixa ocupada pela tarja (com as aspas) e meia altura da legenda (uma linha: rapido.py quebra grupos largos)
  const faixa = () => [Math.round(C.ty) - 10, Math.round(C.ty + altTarja()) + 10];
  const meiaLeg = () => Math.round(C.legTam * 0.62);
  // a legenda nunca encosta na tarja: se entrar na faixa, pula para o lado mais perto (acima ou abaixo)
  function afastaLegenda() {
    const [a, b] = faixa(), m = meiaLeg();
    if (C.legY + m <= a || C.legY - m >= b) return false;
    const acima = a - m, abaixo = b + m, cabeAcima = acima - m >= 0, cabeAbaixo = abaixo + m <= H;
    C.legY = cabeAcima && (!cabeAbaixo || C.legY - acima <= abaixo - C.legY) ? acima : abaixo;
    return true;
  }
  const corte = () => Math.round(C.ty + altTarja() / 2); // tela dividida: emenda escondida no meio da tarja

  function carregaImg(src) {
    if (!src || IM[src]) return Promise.resolve();
    return new Promise((ok) => {
      const i = new Image();
      if (/^https?:/.test(src)) i.crossOrigin = "anonymous";
      i.onload = () => { IM[src] = i; ok(); }; i.onerror = () => ok(); i.src = src;
    });
  }
  const prontas = () => Promise.all([carregaImg(`tarjas/${C.modelo}.png`), carregaImg(moscaSrc()), document.fonts.load('700 80px "GOAT Barlow"')]);

  function linhas(ctx, txt, x, y, px, cor, alfa = 1) {
    const ls = txt.split("\n"), lh = px * 0.98;
    ctx.save(); ctx.globalAlpha = alfa;
    ctx.font = `700 ${px}px "GOAT Barlow"`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(0,0,0,.45)"; ctx.shadowBlur = px * 0.12; ctx.shadowOffsetY = px * 0.04; ctx.fillStyle = COR[cor];
    ls.forEach((l, i) => ctx.fillText(l, x, y + (i - (ls.length - 1) / 2) * lh));
    ctx.restore();
  }
  function tarja(ctx, previa = false) {
    const im = IM[`tarjas/${C.modelo}.png`], s = C.ts / 100;
    if (im) ctx.drawImage(im, C.tx, C.ty, im.width * s, im.height * s);
    C.textos.forEach((t, i) => {
      const txt = t.t || (previa ? [$("#tx0"), $("#tx1")][i].placeholder : "");
      if (txt) linhas(ctx, txt, C.tx + t.dx * s, C.ty + t.dy * s, t.tam * s, t.cor, t.t ? 1 : 0.35);
    });
  }
  function mosca(ctx) {
    const m = IM[moscaSrc()];
    if (m) ctx.drawImage(m, C.mx, C.my, C.mw, m.height * C.mw / m.width);
  }
  function legendaExemplo(ctx) { // só na prévia: a legenda real vem da fala, palavra a palavra
    const ws = ["AQUI", "VAI", "A", "LEGENDA"], px = C.legTam, outra = C.legCor === "amarelo" ? "branco" : "amarelo";
    ctx.save(); ctx.font = `700 ${px}px "GOAT Barlow"`; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
    const esp = ctx.measureText(" ").width, larg = ws.reduce((a, w) => a + ctx.measureText(w).width, 0) + esp * (ws.length - 1);
    let x = W / 2 - larg / 2;
    ws.forEach((w, i) => {
      ctx.lineWidth = 8; ctx.strokeStyle = "#0b0b0b"; ctx.strokeText(w, x, C.legY);
      ctx.fillStyle = COR[i === ws.length - 1 ? outra : C.legCor]; ctx.fillText(w, x, C.legY);
      x += ctx.measureText(w).width + esp;
    });
    ctx.restore();
  }

  // fundo da prévia: o vídeo bruto (e a foto de baixo na tela dividida)
  function fundo() {
    const c = corte() / H * 100, top = $("#pvTop"), bot = $("#pvBot");
    top.style.top = "0"; top.style.height = div() ? c + "%" : "100%";
    bot.hidden = !div(); bot.style.top = c + "%"; bot.style.height = 100 - c + "%";
    if (top.dataset.src !== (S.pvVideo || "")) {
      top.dataset.src = S.pvVideo || "";
      top.innerHTML = S.pvVideo ? `<video muted playsinline autoplay loop src="${esc(S.pvVideo)}"></video>` : "";
    }
    if (bot.dataset.src !== (S.pvFoto || "")) { bot.dataset.src = S.pvFoto || ""; bot.innerHTML = S.pvFoto ? `<img alt="" src="${esc(S.pvFoto)}">` : ""; }
  }

  let pedido = 0;
  async function desenhar() {
    const n = ++pedido;
    await prontas();
    if (n !== pedido) return;
    if (afastaLegenda()) { $("#sl-legY").value = C.legY; $("#o-legY").textContent = C.legY; }
    const ctx = $("#pvCv").getContext("2d");
    ctx.clearRect(0, 0, W, H);
    fundo();
    if ($("#comLeg").checked) legendaExemplo(ctx);
    tarja(ctx, true); mosca(ctx);
  }

  // ---------- controles ----------
  const GRUPOS = [
    ["Tarja", null, [["tx", "X", -540, 1080], ["ty", "Y", 0, 1900], ["ts", "Tamanho %", 40, 180]]],
    ["Texto principal", "0.cor", [["0.dx", "X", -300, 1300], ["0.dy", "Y", -700, 900], ["0.tam", "Tamanho", 20, 240]]],
    ["Crédito / 2ª linha", "1.cor", [["1.dx", "X", -300, 1300], ["1.dy", "Y", -700, 900], ["1.tam", "Tamanho", 14, 200]]],
    ["Mosca", null, [["mx", "X", 0, 1060], ["my", "Y", 0, 1880], ["mw", "Tamanho", 40, 500]]],
    ["Legenda (exemplo; nunca encosta na tarja)", "legCor", [["legY", "Y", 150, 1800], ["legTam", "Tamanho", 30, 140]]],
  ];
  const ler = (k) => (k.includes(".") ? C.textos[k[0]][k.slice(2)] : C[k]);
  const gravar = (k, v) => { if (k.includes(".")) C.textos[k[0]][k.slice(2)] = v; else C[k] = v; };
  $("#sl").innerHTML = GRUPOS.map(([nome, cor, sl]) => `<div class="slg"><h4>${nome}${cor ? `<select data-k="${cor}" aria-label="Cor: ${nome}"><option value="branco">Branco</option><option value="amarelo">Amarelo</option></select>` : ""}</h4>${sl.map(([k, r, a, z]) => `<div class="sl"><label for="sl-${k}">${r}</label><input type="range" id="sl-${k}" data-k="${k}" min="${a}" max="${z}" step="1"><output id="o-${k}"></output></div>`).join("")}</div>`).join("");

  function sincronizar() {
    document.querySelectorAll("#sl [data-k]").forEach((el) => { el.value = ler(el.dataset.k); const o = document.getElementById("o-" + el.dataset.k); if (o) o.textContent = Math.round(el.value); });
    $("#tx0").value = C.textos[0].t; $("#tx1").value = C.textos[1].t;
    document.querySelector(`input[name=tModelo][value="${C.modelo}"]`).checked = true;
    $("#fotoDrop").hidden = !div();
    // tela dividida: a tarja esconde a emenda do 1º ao último quadro
    $("#tIni").value = div() ? 0 : C.inicio; $("#tIni").disabled = div();
    $("#tTodo").checked = div() || !C.duracao; $("#tTodo").disabled = div();
    $("#tDur").value = C.duracao || 6; $("#tDur").disabled = $("#tTodo").checked;
    desenhar();
  }
  $("#sl").addEventListener("input", (e) => {
    const k = e.target.dataset.k; if (!k) return;
    gravar(k, e.target.type === "range" ? +e.target.value : e.target.value);
    const o = document.getElementById("o-" + k); if (o) o.textContent = e.target.value;
    desenhar();
  });
  $("#tx0").addEventListener("input", (e) => { C.textos[0].t = e.target.value; desenhar(); });
  $("#tx1").addEventListener("input", (e) => { C.textos[1].t = e.target.value; desenhar(); });
  document.querySelectorAll("input[name=tModelo]").forEach((r) => r.addEventListener("change", () => { C = padrao(r.value); sincronizar(); }));
  $("#tReset").onclick = () => { C = padrao(C.modelo); sincronizar(); };
  $("#tIni").oninput = () => { C.inicio = Math.max(0, +$("#tIni").value || 0); };
  $("#tDur").oninput = () => { C.duracao = Math.max(0.5, +$("#tDur").value || 6); };
  $("#tTodo").onchange = () => { C.duracao = $("#tTodo").checked ? 0 : Math.max(0.5, +$("#tDur").value || 6); $("#tDur").disabled = $("#tTodo").checked; };
  document.querySelectorAll("input[name=mosca]").forEach((r) => r.addEventListener("change", desenhar));
  $("#comLeg").addEventListener("change", desenhar);

  // prévias locais: o arquivo escolhido aparece na hora, antes de terminar de subir
  const primeiro = (fs, tipo) => [...(fs || [])].find((f) => f.type.startsWith(tipo));
  const verBruto = (fs) => { const f = primeiro(fs, "video/"); if (f) { S.pvVideo = URL.createObjectURL(f); desenhar(); } };
  $("#brutoDrop").addEventListener("change", (e) => verBruto(e.target.files), true);
  $("#brutoDrop").addEventListener("drop", (e) => verBruto(e.dataTransfer?.files), true);
  $("#moscaDrop").addEventListener("change", (e) => { const f = primeiro(e.target.files, "image/"); if (f) { S.moscaPrev = URL.createObjectURL(f); desenhar(); } }, true);
  $("#fotoFile").onchange = async () => {
    const f = $("#fotoFile").files[0], m = $("#fotoMsg"); $("#fotoFile").value = "";
    if (!f) return;
    S.pvFoto = URL.createObjectURL(f); desenhar();
    S.foto = { enviando: true }; m.className = "msg"; m.textContent = "Enviando a foto…";
    const l = []; await upload([f], null, l, () => {});
    S.foto = l[0]?.path ? l[0] : null;
    m.className = S.foto ? "msg ok" : "msg err"; m.textContent = S.foto ? "Foto pronta: " + f.name : "Falha ao enviar a foto.";
  };

  // ---------- exportar e reeditar ----------
  async function subir(blob, nome) {
    const l = [];
    await upload([new File([blob], nome, { type: "image/png" })], null, l, () => {});
    if (!l[0]?.path) throw new Error("Falha ao enviar a tarja.");
    return { path: l[0].path, nome };
  }
  const png = (fn) => { const c = document.createElement("canvas"); c.width = W; c.height = H; fn(c.getContext("2d")); return new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error("Não deu para gerar a tarja."))), "image/png")); };
  async function exportar() {
    if (S.foto?.enviando) throw new Error("Espere a foto terminar de enviar.");
    await prontas(); afastaLegenda();
    const camada = await subir(await png((x) => tarja(x)), "camada.png");
    const fixo = IM[moscaSrc()] ? await subir(await png(mosca), "fixo.png") : C.fixo ?? null; // mosca própria sem arquivo à mão: mantém a anterior
    return { ...C, corte: corte(), faixa: faixa(), camada, fixo, foto: div() ? (S.foto?.path ? S.foto : C.foto ?? null) : null };
  }

  function sairReedicao() {
    S.reedita = null; $("#f").classList.remove("reed"); $("#reBanner").hidden = true; $("#reCancel").hidden = true;
    $("#go").textContent = "Produzir com Claude";
  }
  async function reenviar() {
    const msg = $("#goMsg"); $("#go").disabled = true; msg.className = "msg"; msg.textContent = "Gerando a tarja nova…";
    try {
      const r = await api("pedirAjuste", { pedido: S.reedita, texto: "Tarjas e textos reeditados no painel.", tarja: await exportar() });
      msg.className = r.disparado ? "msg ok" : "msg err";
      msg.textContent = r.disparado ? "Reedição enviada: a versão nova aparece no pedido em alguns minutos." : r.motivo;
      if (r.disparado) { sairReedicao(); limpar(); await carregar(true); $("#pedidos").scrollIntoView({ behavior: "smooth" }); }
    } catch (err) { msg.className = "msg err"; msg.textContent = err.message; }
    $("#go").disabled = false;
  }
  function reeditar(p) {
    const md = S.midia?.[p.id] || {};
    document.querySelector("input[name=tipo][value=rapida]").checked = true;
    const mr = document.querySelector(`input[name=mosca][value="${p.mosca}"]`); if (mr) mr.checked = true;
    S.reedita = p.id; S.foto = null; S.pvVideo = md.fundo || null; S.pvFoto = md.foto || null; S.moscaPrev = md.mosca || null;
    C = { ...padrao(p.tarja.modelo, p.tarja), ...p.tarja, textos: p.tarja.textos.map((t) => ({ ...t })) };
    while (C.textos.length < 2) C.textos.push({ ...padrao(C.modelo).textos[C.textos.length] });
    $("#f").classList.add("reed"); $("#reBanner").hidden = false;
    $("#reBanner").textContent = `Reeditando "${p.titulo}". Mexa à vontade e aperte "Renderizar de novo".`;
    $("#go").textContent = "Renderizar de novo"; $("#reCancel").hidden = false;
    mostrarTipo(); sincronizar();
    $("#tarjaBlk").scrollIntoView({ behavior: "smooth" });
  }
  $("#reCancel").onclick = () => { sairReedicao(); limpar(); $("#goMsg").textContent = ""; };
  $("#peds").addEventListener("click", (e) => {
    const b = e.target.closest("[data-reed]"); if (!b) return;
    const p = (S.peds || []).find((x) => x.id === b.dataset.reed); if (p?.tarja) reeditar(p);
  });

  function limpar() {
    C = undefined; C = padrao("aspas"); S.foto = null; S.pvVideo = null; S.pvFoto = null; $("#fotoMsg").textContent = "";
    sincronizar();
  }
  C = padrao("aspas");
  sincronizar();
  return { exportar, reenviar, limpar, desenhar, dividida: div, temFoto: () => !!(S.foto?.path || C.foto) };
})();
