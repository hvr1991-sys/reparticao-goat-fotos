// Editor de tarjas da edição rápida: prévia ao vivo; o que se vê aqui vira as camadas PNG que o vídeo usa
// (camada = tarja + textos, durante o tempo pedido; fixo = mosca, o vídeo todo). video/tools/rapido.py só as sobrepõe.
const ED = (() => {
  let W = 1080, H = 1920, F = "9:16";
  // posição original de cada modelo no quadro 1080×1920 e textos [x, y, tamanho] relativos ao canto da tarja
  const MOD = {
    aspas: { x: 167, y: 1199, t: [[381, 136, 82], [381, 231, 36]] },
    simples: { x: 167, y: 1227, t: [[373, 118, 82], [373, 196, 36]] },
    dividida: { x: 0, y: 878, t: [[555, 139, 82], [555, 202, 38]], div: true },
    "dividida-sem": { x: 0, y: 906, t: [[555, 111, 82], [555, 174, 38]], div: true },
    sem: { x: 0, y: 0, t: [[0, 0, 82], [0, 0, 36]], sem: true }, // vídeo limpo: só mosca e legenda
  };
  const MOD16 = { aspas: { x: 588, y: 714 }, simples: { x: 588, y: 759 } }; // 16:9 (1920×1080): tarja centrada no terço de baixo
  const MOSCA = { unifor: "tarjas/mosca-goat-unifor.png", goat: "tarjas/mosca-goat.png", amarelo: "tarjas/logo-amarelo.png" };
  // 16:9: moscas horizontais do dono (kit/artes-goat/img/mosca-16x9-*.png, quadro 1920×1080) recortadas, com o lugar padrão delas
  const MOSCA16 = { goat: "tarjas/mosca16-goat.png", amarelo: "tarjas/mosca16-amarelo.png" };
  const POS16 = { goat: [1648, 54, 161], amarelo: [1643, 50, 172], unifor: [1660, 54, 150], propria: [1660, 54, 150], sem: [1660, 54, 150] };
  const COR = { branco: "#ffffff", amarelo: "#FFD318" };
  const IM = {};
  let C;

  const padrao = (m, velho = C) => ({
    modelo: m, tx: (F === "16:9" && MOD16[m] || MOD[m]).x, ty: (F === "16:9" && MOD16[m] || MOD[m]).y, ts: 100,
    textos: MOD[m].t.map(([dx, dy, tam], i) => ({ t: velho?.textos?.[i]?.t ?? "", dx, dy, tam, cor: velho?.textos?.[i]?.cor ?? (i ? "amarelo" : "branco") })),
    mx: velho?.mx ?? (F === "16:9" ? POS16[moscaSel()][0] : 874), my: velho?.my ?? (F === "16:9" ? POS16[moscaSel()][1] : 150), mw: velho?.mw ?? (F === "16:9" ? POS16[moscaSel()][2] : 150),
    legY: MOD[m].div ? 780 : velho?.legY ?? (F === "16:9" ? 960 : 1090), legTam: velho?.legTam ?? 64, legEstilo: velho?.legEstilo ?? "palavra", vz: velho?.vz ?? 100, vx: velho?.vx ?? 0, vy: velho?.vy ?? 0, legCor: MOD[m].div ? "amarelo" : velho?.legCor ?? "branco",
    inicio: MOD[m].div ? 0 : velho?.inicio ?? 0, duracao: MOD[m].div ? 0 : velho?.duracao || 6, camada: velho?.camada, fixo: velho?.fixo, foto: velho?.foto,
  });
  const div = () => !!MOD[C.modelo].div;
  const sem = () => !!MOD[C.modelo].sem;
  const moscaSrc = () => (moscaSel() === "sem" ? null : moscaSel() === "propria" ? S.moscaPrev : F === "16:9" && MOSCA16[moscaSel()] || MOSCA[moscaSel()]);
  const altTarja = () => (IM[`tarjas/${C.modelo}.png`]?.height || 230) * C.ts / 100;
  // faixa ocupada pela tarja (com as aspas) e meia altura da legenda (uma linha: rapido.py quebra grupos largos)
  const faixa = () => sem() ? null : [Math.round(C.ty) - 10, Math.round(C.ty + altTarja()) + 10];
  const caixa = () => C.legEstilo === "caixa";
  const meiaLeg = () => Math.round(C.legTam * (caixa() ? 0.65 : 0.62));
  // a legenda nunca encosta na tarja: se entrar na faixa, pula para o lado mais perto (acima ou abaixo)
  function afastaLegenda() {
    if (sem()) return false;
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
  const prontas = () => Promise.all([carregaImg(sem() ? null : `tarjas/${C.modelo}.png`), carregaImg(moscaSrc()), document.fonts.load('700 80px "GOAT Barlow"')]);

  function linhas(ctx, txt, x, y, px, cor, alfa = 1) {
    const ls = txt.split("\n"), lh = px * 0.98;
    ctx.save(); ctx.globalAlpha = alfa;
    ctx.font = `700 ${px}px "GOAT Barlow"`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(0,0,0,.45)"; ctx.shadowBlur = px * 0.12; ctx.shadowOffsetY = px * 0.04; ctx.fillStyle = COR[cor];
    ls.forEach((l, i) => ctx.fillText(l, x, y + (i - (ls.length - 1) / 2) * lh));
    ctx.restore();
  }
  function tarja(ctx, previa = false) {
    if (sem()) return;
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
    if (caixa()) { // caixa preta de cantos arredondados do tamanho do texto (mesma proporção do rapido.py)
      const h = px * 1.1; ctx.fillStyle = "#0b0b0b"; ctx.beginPath(); ctx.roundRect(x - px * 0.38, C.legY - h / 2, larg + px * 0.76, h, h * 0.32); ctx.fill();
    }
    ws.forEach((w, i) => {
      if (!caixa()) { ctx.lineWidth = 8; ctx.strokeStyle = "#0b0b0b"; ctx.strokeText(w, x, C.legY); }
      ctx.fillStyle = COR[i === ws.length - 1 ? outra : C.legCor]; ctx.fillText(w, x, C.legY);
      x += ctx.measureText(w).width + esp;
    });
    ctx.restore();
  }

  // fundo da prévia: o vídeo bruto (linha.js cuida dele) e a foto de baixo na tela dividida
  function fundo() {
    const c = corte() / H * 100, top = $("#pvTop"), bot = $("#pvBot");
    top.style.top = "0"; top.style.height = div() ? c + "%" : "100%";
    bot.hidden = !div(); bot.style.top = c + "%"; bot.style.height = 100 - c + "%";
    if (bot.dataset.src !== (S.pvFoto || "")) { bot.dataset.src = S.pvFoto || ""; bot.innerHTML = S.pvFoto ? `<img alt="" src="${esc(S.pvFoto)}">` : ""; }
  }

  // formato do pedido (9:16 Reel ou 16:9 YouTube): muda o quadro, a prévia e as posições padrão
  function formato() {
    F = fmt(); [W, H] = F === "16:9" ? [1920, 1080] : [1080, 1920];
    Object.assign($("#pvCv"), { width: W, height: H }); $("#vRapida").dataset.fmt = F;
    sliders(); TL.G.abriu?.(); // aba Enquadrar só existe no 9:16
  }
  let pedido = 0;
  async function desenhar() {
    $("#slMosca").hidden = moscaSel() === "sem";
    if (fmt() !== F) { // trocou o formato: tarja, mosca e legenda voltam ao lugar padrão do quadro novo
      formato();
      if (C) { C = padrao(div() && F === "16:9" ? "aspas" : C.modelo, { ...C, mx: undefined, my: undefined, mw: undefined, legY: undefined }); return sincronizar(); }
    }
    const n = ++pedido;
    await prontas();
    if (n !== pedido) return;
    if (afastaLegenda()) { $("#sl-legY").value = C.legY; $("#o-legY").textContent = C.legY; }
    const ctx = $("#pvCv").getContext("2d");
    ctx.clearRect(0, 0, W, H);
    fundo();
    // escala do vídeo: 100% = preenche o quadro; menos mostra fundo preto; X/Y em pixels do quadro final (mesmo que o rapido.py)
    const k = $("#prev").clientWidth / W;
    $("#pvVid").style.transform = C.vz === 100 && !C.vx && !C.vy ? "" : `translate(${C.vx * k}px,${C.vy * k}px) scale(${C.vz / 100})`;
    if ($("#comLeg").checked) legendaExemplo(ctx);
    tarja(ctx, true); mosca(ctx);
    TL.render(); renderSum();
  }

  // ---------- controles ----------
  const GRUPOS = () => [ // [lugar, título, seletor de cor, sliders]; limites conforme o quadro (9:16 ou 16:9)
    ["slVideo", "Escala do vídeo", null, [["vz", "Escala %", 50, 250], ["vx", "X", -W / 2, W / 2], ["vy", "Y", -H / 2, H / 2]]],
    ["slTarja", "Posição", null, [["tx", "X", -540, W], ["ty", "Y", 0, H - 20], ["ts", "Tamanho %", 40, 180]]],
    ["slTx0", "Posição", "0.cor", [["0.dx", "X", -300, 1300], ["0.dy", "Y", -700, 900], ["0.tam", "Tamanho", 20, 240]]],
    ["slTx1", "Posição", "1.cor", [["1.dx", "X", -300, 1300], ["1.dy", "Y", -700, 900], ["1.tam", "Tamanho", 14, 200]]],
    ["slMosca", "Posição", null, [["mx", "X", 0, W - 20], ["my", "Y", 0, H - 40], ["mw", "Tamanho", 40, 500]]],
    ["slLeg", "Posição", "legCor", [["legY", "Y", 150, H - 120], ["legTam", "Tamanho", 30, 140]]],
  ];
  const ler = (k) => (k.includes(".") ? C.textos[k[0]][k.slice(2)] : C[k]);
  const gravar = (k, v) => { if (k.includes(".")) C.textos[k[0]][k.slice(2)] = v; else C[k] = v; };
  const sliders = () => { for (const [lugar, nome, cor, sl] of GRUPOS()) $("#" + lugar).innerHTML = `<div class="slg"><h4>${nome}${cor ? `<select data-k="${cor}" aria-label="Cor"><option value="branco">Branco</option><option value="amarelo">Amarelo</option></select>` : ""}</h4>${sl.map(([k, r, a, z]) => `<div class="sl"><label for="sl-${k}">${r}</label><input type="range" id="sl-${k}" data-k="${k}" min="${a}" max="${z}" step="1"><output id="o-${k}"></output></div>`).join("")}</div>`; };
  sliders();

  function sincronizar() {
    document.querySelectorAll(".sls [data-k]").forEach((el) => { el.value = ler(el.dataset.k); const o = document.getElementById("o-" + el.dataset.k); if (o) o.textContent = Math.round(el.value); });
    $("#tx0").value = C.textos[0].t; $("#tx1").value = C.textos[1].t;
    document.querySelector(`input[name=tModelo][value="${C.modelo}"]`).checked = true;
    $("#fotoDrop").hidden = !div();
    $("#slTarja").hidden = $("#tTempo").hidden = $("#tReset").hidden = sem(); $("#vRapida").dataset.sem = sem() ? "1" : "";
    // tela dividida: a tarja esconde a emenda do 1º ao último quadro
    $("#tIni").value = div() ? 0 : C.inicio; $("#tIni").disabled = div();
    $("#tTodo").checked = div() || !C.duracao; $("#tTodo").disabled = div();
    $("#tDur").value = C.duracao || 6; $("#tDur").disabled = $("#tTodo").checked;
    desenhar();
  }
  $("#vRapida").addEventListener("input", (e) => {
    const k = e.target.closest(".sls") && e.target.dataset.k; if (!k) return;
    gravar(k, e.target.type === "range" ? +e.target.value : e.target.value);
    const o = document.getElementById("o-" + k); if (o) o.textContent = e.target.value;
    desenhar();
  });
  $("#tx0").addEventListener("input", (e) => { C.textos[0].t = e.target.value; desenhar(); });
  $("#tx1").addEventListener("input", (e) => { C.textos[1].t = e.target.value; desenhar(); });
  document.querySelectorAll("input[name=tModelo]").forEach((r) => r.addEventListener("change", () => { C = padrao(r.value); sincronizar(); }));
  $("#tReset").onclick = () => { C = padrao(C.modelo); sincronizar(); };
  $("#vReset").onclick = () => { Object.assign(C, { vz: 100, vx: 0, vy: 0 }); sincronizar(); };
  $("#tIni").oninput = () => { C.inicio = Math.max(0, +$("#tIni").value || 0); TL.render(); };
  $("#tDur").oninput = () => { C.duracao = Math.max(0.5, +$("#tDur").value || 6); TL.render(); };
  $("#tTodo").onchange = () => { C.duracao = $("#tTodo").checked ? 0 : Math.max(0.5, +$("#tDur").value || 6); $("#tDur").disabled = $("#tTodo").checked; TL.render(); };
  $("#tAqui").onclick = () => { if (div()) return; C.inicio = +TL.agora().toFixed(1); $("#tIni").value = C.inicio; TL.render(); };
  // abas do estúdio (no celular viram a barra de ferramentas debaixo da prévia)
  const aba = (t) => { $("#vRapida").dataset.tab = t; document.querySelectorAll(".tabs [data-tab]").forEach((b) => b.classList.toggle("on", b.dataset.tab === t)); };
  document.querySelector(".tabs").addEventListener("click", (e) => { const b = e.target.closest("[data-tab]"); if (b) aba(b.dataset.tab); });
  // barra de espaço e demais atalhos: linha.js
  document.querySelectorAll("input[name=fmt]").forEach((r) => r.addEventListener("change", desenhar));
  // no 16:9 cada mosca tem o seu lugar padrão (o do quadro horizontal do dono)
  document.querySelectorAll("input[name=mosca]").forEach((r) => r.addEventListener("change", () => { if (F === "16:9") [C.mx, C.my, C.mw] = POS16[moscaSel()]; sincronizar(); }));
  $("#comLeg").addEventListener("change", desenhar);

  // prévias locais: o arquivo escolhido abre na hora na prévia e na linha do tempo, sem esperar subir
  const primeiro = (fs, tipo) => [...(fs || [])].find((f) => (f.type || (/\.(mov|mp4|m4v|webm)$/i.test(f.name) ? "video/" : "")).startsWith(tipo));
  // vários vídeos: cada um entra no fim da sequência da linha do tempo, na ordem em que foram escolhidos
  const local = (fs) => { for (const f of [...(fs || [])].filter((f) => primeiro([f], "video/"))) { S.pvVideo = S.pvVideo || "local"; TL.adicionar(URL.createObjectURL(f), { nome: f.name, ref: f.name }); } desenhar(); };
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
    const fixo = moscaSel() === "sem" ? null : IM[moscaSrc()] ? await subir(await png(mosca), "fixo.png") : C.fixo ?? null; // mosca própria sem arquivo à mão: mantém a anterior
    const linha = TL.estado();
    return { ...C, ...linha, camadas: TL.total() ? await CM.exportar() : linha.camadas ?? null, formato: F, vinheta: F === "16:9" && $("#vinheta").checked, quadro: F === "9:16" ? QD.estado() : null, corte: corte(), faixa: faixa(), camada, fixo, foto: div() ? (S.foto?.path ? S.foto : C.foto ?? null) : null };
  }

  function sairReedicao() {
    TL.G.ajuste?.(false);
    if (S.ajusta) { S.ajusta = S.ajustaFmt = null; delete $("#vRapida").dataset.modo; $("#abaAjuste").hidden = true; $("#reCancel").textContent = "Cancelar a reedição"; aba("video"); }
    S.reedita = null; $("#f").classList.remove("reed"); $("#reBanner").hidden = true; $("#reCancel").hidden = true;
    $("#go").textContent = "Produzir";
  }
  async function reenviar() {
    const msg = $("#goMsg"); $("#go").disabled = true; msg.className = "msg"; msg.textContent = "Gerando a tarja nova…";
    try {
      const r = await api("pedirAjuste", { pedido: S.reedita, texto: "Tarjas e textos reeditados no painel.", tarja: await exportar() });
      msg.className = r.disparado ? "msg ok" : "msg err";
      msg.textContent = r.disparado ? "Reedição enviada: a versão nova aparece no pedido em alguns minutos." : r.motivo;
      if (r.disparado) { sairReedicao(); limpar(); await carregar(true); vista("pedidos"); }
    } catch (err) { msg.className = "msg err"; msg.textContent = err.message; }
    $("#go").disabled = false;
  }
  function reeditar(p, ab = "tarja") {
    sairReedicao(); $("#goMsg").textContent = "";
    const md = S.midia?.[p.id] || {};
    document.querySelector("input[name=tipo][value=rapida]").checked = true;
    const mr = document.querySelector(`input[name=mosca][value="${p.mosca}"]`); if (mr) mr.checked = true;
    const fr = document.querySelector(`input[name=fmt][value="${p.tarja.formato || "9:16"}"]`); if (fr) fr.checked = true;
    $("#vinheta").checked = !!p.tarja.vinheta; $("#vinCell").hidden = p.tarja.formato !== "16:9";
    formato();
    S.reedita = p.id; S.foto = null; S.pvVideo = md.fundo || null; S.pvFoto = md.foto || null; S.moscaPrev = md.mosca || null;
    const t = p.tarja;
    QD.carregar(t.quadro || null, t.seq ? null : TL.deFonte); // modelo antigo: enquadramento em segundos do original
    if (t.seq) { // linha do tempo nova: um endereço por vídeo (md.fundos) ou o único (md.fundo)
      const srcs = md.fundos || [md.fundo];
      S.pvVideo = srcs.every(Boolean) ? srcs[0] : null;
      const guardado = { fontes: t.fontes, seq: t.seq, marcas: t.marcas, camadas: t.camadas, cortes: null, durFonte: null };
      if (S.pvVideo) TL.abrir(t.fontes.map((F, i) => ({ src: srcs[i], nome: F.nome, ref: F.ref, durOrig: F.dur })), t.seq, { marcas: t.marcas || [], camadas: CM.restaurar(t.camadas, md.camadas), guardado });
      else { TL.limpar(); TL.abrir([], null, { guardado }); }
    } else TL.carregar(S.pvVideo, t.cortes || null, t.durFonte || 0);
    C = { ...padrao(p.tarja.modelo, p.tarja), ...p.tarja, textos: p.tarja.textos.map((t) => ({ ...t })) };
    while (C.textos.length < 2) C.textos.push({ ...padrao(C.modelo).textos[C.textos.length] });
    $("#f").classList.add("reed"); $("#reBanner").hidden = false;
    $("#reBanner").textContent = `Reeditando "${p.titulo}". Mexa à vontade (cortes, tarja, textos) e aperte "Renderizar de novo".` + (S.pvVideo ? "" : " Este pedido não tem cópia leve do vídeo: os cortes anteriores ficam como estão.");
    $("#go").textContent = "Renderizar de novo"; $("#reCancel").hidden = false;
    vista(); sincronizar(); aba(ab);
  }
  // ---------- ajuste na linha do tempo de um vídeo já entregue (edição completa) ----------
  let notas = []; // t = segundo do vídeo entregue: cortar ou mudar a ordem depois não tira a nota do lugar
  const noEntregue = () => +TL.paraFonte(TL.agora()).toFixed(2);
  const renderNotas = () => {
    $("#ajNotas").innerHTML = notas.map((n, i) => `<li><button type="button" class="bt tc" data-ajir="${i}">${TL.tc(TL.deFonte(n.t))}</button><span>${esc(n.texto)}</span><button type="button" class="x2" data-ajx="${i}" aria-label="Apagar nota">×</button></li>`).join("");
  };
  $("#ajMarcar").onclick = () => {
    const texto = $("#ajNota").value.trim(); if (!texto) return $("#ajNota").focus();
    notas.push({ t: noEntregue(), texto }); notas.sort((a, b) => a.t - b.t); $("#ajNota").value = ""; renderNotas();
  };
  $("#ajNotas").addEventListener("click", (e) => {
    const b = e.target.closest("[data-ajir],[data-ajx]"); if (!b) return;
    if (b.dataset.ajx) { notas.splice(+b.dataset.ajx, 1); renderNotas(); } else TL.ir(TL.deFonte(notas[+b.dataset.ajir].t));
  });
  $("#pvVid").addEventListener("timeupdate", () => { if (S.ajusta) $("#ajTc").textContent = TL.tc($("#pvVid").currentTime); });
  $("#pvVid").addEventListener("seeked", () => { if (S.ajusta) $("#ajTc").textContent = TL.tc($("#pvVid").currentTime); });
  const FMTS = { "9:16": 9 / 16, "4:5": 4 / 5, "1:1": 1, "16:9": 16 / 9 }; // o quadro do ajuste é o do vídeo entregue: as camadas saem no lugar certo
  $("#pvVid").addEventListener("loadedmetadata", (e) => {
    if (!S.ajusta) return; const r = e.target.videoWidth / e.target.videoHeight || 9 / 16;
    S.ajustaFmt = Object.keys(FMTS).sort((a, b) => Math.abs(FMTS[a] - r) - Math.abs(FMTS[b] - r))[0]; desenhar(); CM.desenhar();
  });
  function ajustar(p, e) {
    sairReedicao(); limpar(); notas = []; renderNotas(); $("#ajNota").value = ""; $("#ajGeral").value = "";
    S.ajusta = p.id; S.ajustaFmt = null;
    document.querySelector("input[name=tipo][value=rapida]").checked = true;
    $("#vRapida").dataset.modo = "ajuste"; $("#abaAjuste").hidden = false;
    $("#f").classList.add("reed"); $("#reBanner").hidden = false; $("#reBanner").textContent = `Ajustando "${p.titulo}" (${e.nome}).`;
    $("#go").textContent = "Enviar ajuste"; $("#reCancel").textContent = "Cancelar o ajuste"; $("#reCancel").hidden = false; $("#goMsg").textContent = "";
    TL.abrir([{ src: e.previa || e.url, nome: e.nome, ref: e.nome }]); vista(); aba("ajuste"); TL.G.ajuste?.(true);
  }
  async function enviarAjuste() {
    const msg = $("#goMsg"), cortes = TL.cortesSimples(), dur = TL.estado().fontes?.[0]?.dur || TL.dur(), ordem = cortes ? null : TL.descricao(), geral = $("#ajGeral").value.trim();
    const pend = $("#ajNota").value.trim(); if (pend) $("#ajMarcar").click(); // nota escrita e não anotada: vale no ponto da agulha
    const L = [];
    if (ordem) L.push(`Montagem nova (tempos do vídeo entregue, que tem ${TL.tc(dur)}), na ordem: ${ordem}; o resto sai.`);
    if (cortes && !(cortes.length === 1 && cortes[0][0] < 0.05 && cortes[0][1] > dur - 0.05)) L.push(`Cortes (tempos do vídeo entregue, que tem ${TL.tc(dur)}): manter só ${cortes.map(([a, b]) => TL.tc(a) + "–" + TL.tc(b)).join(", ")}; o resto sai.`);
    const N = [...notas, ...(TL.estado().marcas || []).filter((m) => m.texto).map((m) => ({ t: +TL.paraFonte(m.t).toFixed(2), texto: m.texto }))].sort((a, b) => a.t - b.t).slice(0, 40);
    for (const n of N) L.push(`Aos ${TL.tc(n.t)} do vídeo entregue: ${n.texto}`);
    if (TL.camadas().length) L.push(`Por cima (tempos do vídeo já montado): ${TL.camadas().map((c) => `${c.tipo === "texto" ? `texto "${c.texto.replace(/\n/g, " ").slice(0, 60)}"` : `${c.tipo === "video" ? "vídeo" : "imagem"} ${(c.nome || "").slice(0, 40)}`} de ${TL.tc(c.T0)} a ${TL.tc(c.T1)}`).join("; ")}.`);
    if (geral) L.push("Geral: " + geral);
    msg.className = "msg err"; if (!L.length) { msg.textContent = "Mude algo na linha do tempo ou deixe uma nota."; return; }
    const texto = ("Ajuste feito na linha do tempo do painel.\n" + L.join("\n")).slice(0, 3900);
    $("#go").disabled = true; msg.className = "msg"; msg.textContent = "Enviando o ajuste…";
    try {
      const r = await api("pedirAjuste", { pedido: S.ajusta, texto, linha: await montagem() });
      msg.className = r.disparado ? "msg ok" : "msg err"; msg.textContent = r.disparado ? "Ajuste enviado: a versão nova aparece no pedido quando o Claude terminar." : r.motivo;
      if (r.disparado) { sairReedicao(); limpar(); await carregar(true); vista("pedidos"); }
    } catch (err) { msg.className = "msg err"; msg.textContent = err.message; }
    $("#go").disabled = false;
  }
  $("#peds").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-ajtl]"); if (!b) return;
    const p = (S.peds || []).find((x) => x.id === b.dataset.ajtl), vs = (p?.entregas || []).filter((x) => /\.(mp4|mov|webm)$/i.test(x.nome)), e = vs.filter((x) => !/sem-legenda/i.test(x.nome)).pop() || vs.pop(); // a mais nova, de preferência com legenda
    if (!p || (TL.src() && !S.reedita && !S.ajusta && !confirm("Abrir este pedido na linha do tempo? A edição que está aberta será descartada."))) return;
    // edição rápida: volta o projeto dela (vídeo bruto, tarja, textos); sem cópia do bruto, ajusta em cima do vídeo entregue
    if (p.tarja) { reeditar(p, "video"); TL.G.ajuste?.(true); if (S.pvVideo || !e) return; }
    if (e) ajustar(p, e);
  });

  $("#reCancel").onclick = () => { sairReedicao(); limpar(); $("#goMsg").textContent = ""; };
  $("#peds").addEventListener("click", (e) => {
    const b = e.target.closest("[data-reed]"); if (!b) return;
    const p = (S.peds || []).find((x) => x.id === b.dataset.reed); if (p?.tarja) reeditar(p);
  });

  function limpar() {
    C = undefined; C = padrao("aspas"); S.foto = null; S.pvVideo = null; S.pvFoto = null; $("#fotoMsg").textContent = "";
    QD.carregar(null); TL.carregar(null);
    sincronizar();
  }
  C = padrao("aspas");
  sincronizar();
  const NOME = { aspas: "Aspas", simples: "Simples", dividida: "Tela dividida", "dividida-sem": "Dividida sem aspas", sem: "Sem tarja" };
  // tarja na linha do tempo, em segundos do vídeo já cortado (b = null: até o fim)
  const tempoTarja = () => C && !sem() && { a: div() ? 0 : C.inicio, b: div() || !C.duracao ? null : C.inicio + C.duracao, rotulo: `${NOME[C.modelo]}${C.textos[0].t ? ` · “${C.textos[0].t.replace(/\n/g, " ").slice(0, 40)}”` : ""}` };
  Object.assign(TL.G, { tarja: tempoTarja, cortou: () => { renderSum(); if (S.ajusta) renderNotas(); } });
  return { exportar, reenviar, enviarAjuste, limpar, desenhar, local, dividida: div, semTarja: sem, temFoto: () => !!(S.foto?.path || C.foto) };
})();
