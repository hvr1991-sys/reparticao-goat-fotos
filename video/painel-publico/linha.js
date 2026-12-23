// Linha do tempo das duas edições, como num editor: cada vídeo que entra vira um pedaço no fim da sequência; cada pedaço
// ("clipe") tem começo/fim no seu arquivo e velocidade. Dividir, apagar (fecha o buraco), aparar, duplicar, reordenar
// arrastando, velocidade, marcadores, camadas por cima (camadas.js), ímã, zoom e desfazer/refazer.
// Sai {fontes:[{nome,ref,dur}], seq:[{f,a,b,vel}], marcas}; video/tools/rapido.py e montar.py aplicam no original.
// O resto do painel (tarja, enquadramento, notas) conta no tempo do vídeo montado: v.currentTime aqui devolve esse tempo.
const TL = (() => {
  const tl = $("#tl"), v = $("#pvVid"), lane = $("#tlLane"), rolo = $("#tlRolo"), cam = $("#tlCam"), MIN = 0.2;
  const G = {}; // ganchos: tarja(), cortou(), abriu(), quadro(), trilhaQuadro(), camadas(T), selCam(i)
  const nat = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "currentTime");
  const natT = () => nat.get.call(v), natIr = (t) => nat.set.call(v, t);
  let fontes = [], clips = [], marcas = [], camadas = [], ini = [], T_ = 0, hist = [], fut = [], sel = -1, selC = -1;
  let arrasto = null, arrastoC = null, zoom = 1, cur = -1, alvoT = 0, trocando = false, querTocar = false, srcAtual = "";
  let fila = Promise.resolve(), filaT = Promise.resolve(), geracao = 0, pend = 0, guardado = null, avisarAbriu = false;
  const dedos = new Map(); let pinca = null;

  const tc = (s) => { s = Math.max(0, s || 0); const m = Math.floor(s / 60); return `${String(m).padStart(2, "0")}:${(s - m * 60).toFixed(2).padStart(5, "0").replace(".", ",")}`; };
  const len = (c) => (c.b - c.a) / c.vel;
  const calc = () => { ini = []; let s = 0; for (const c of clips) { ini.push(s); s += len(c); } return (T_ = s); };
  const pct = (t) => (T_ ? (t / T_) * 100 : 0) + "%";
  const achar = (T) => { for (let i = clips.length - 1; i >= 0; i--) if (T >= ini[i] - 1e-6) return i; return clips.length ? 0 : -1; };
  const aqui = () => achar(v.currentTime), alvo = () => (sel >= 0 && clips[sel] ? sel : aqui());
  const limita = (x, a, b) => Math.min(b, Math.max(a, x));
  const foto = () => JSON.stringify({ clips, marcas, camadas });
  const guardar = () => { hist.push(foto()); if (hist.length > 80) hist.shift(); fut = []; };

  // ---------- o player: tempo montado → pedaço → arquivo (troca o arquivo do <video> quando o pedaço é de outro) ----------
  function posicionar(T, tocar = !v.paused) {
    if (!clips.length) return;
    T = limita(T, 0, T_); alvoT = T;
    const i = achar(T), c = clips[i], F = fontes[c.f], t = c.a + Math.min((T - ini[i]) * c.vel, c.b - c.a);
    cur = i; querTocar = tocar;
    if (F.src !== srcAtual) {
      srcAtual = F.src; trocando = true;
      if (/^https?:/.test(F.src)) v.crossOrigin = "anonymous"; else v.removeAttribute("crossorigin");
      v.preload = /[?&](drive|midia)=/.test(F.src) ? "metadata" : "auto"; // Drive: só baixa o que for tocado
      v.src = F.src;
      v.addEventListener("loadedmetadata", () => {
        if (srcAtual !== F.src) return;
        natIr(t); trocando = false; v.playbackRate = clips[cur]?.vel || 1;
        if (avisarAbriu) { avisarAbriu = false; G.abriu?.(); }
        if (querTocar) v.play().then(() => requestAnimationFrame(passo)).catch(() => {}); else agulha();
      }, { once: true });
    } else {
      natIr(t); v.playbackRate = c.vel;
      if (tocar && v.paused) v.play().then(() => requestAnimationFrame(passo)).catch(() => {});
    }
  }
  Object.defineProperty(v, "currentTime", {
    configurable: true,
    get() { const c = clips[cur]; if (!c || trocando) return alvoT; return (alvoT = ini[cur] + (limita(natT(), c.a, c.b) - c.a) / c.vel); },
    set(T) { posicionar(+T || 0, false); },
  });
  v.onerror = () => { if (srcAtual) erro(srcAtual); };
  const erro = (src) => { $("#goMsg").className = "msg err"; $("#goMsg").textContent = /[?&](drive|midia)=/.test(src) ? "Não deu para abrir um vídeo do Drive: deixe o link como \"qualquer pessoa com o link\" ou escolha o arquivo do aparelho (o pedido segue com o vídeo inteiro)." : "Este navegador não abre um dos vídeos para a prévia (tente o Safari ou o Chrome atualizado). O pedido segue com o vídeo inteiro."; };
  // tocar: no fim de cada pedaço pula para o próximo (mesmo arquivo emendado continua sem pular)
  function passo() {
    if (trocando) return void requestAnimationFrame(passo);
    if (v.paused) return agulha();
    const c = clips[cur];
    if (c && natT() >= c.b - 0.03) {
      const n = clips[cur + 1];
      if (!n) { v.pause(); posicionar(0, false); return agulha(); }
      if (n.f === c.f && Math.abs(n.a - c.b) < 0.05 && n.vel === c.vel) cur++; else posicionar(ini[cur + 1], true);
    }
    agulha(); seguir(); requestAnimationFrame(passo);
  }
  v.addEventListener("ended", () => { if (clips[cur + 1] && !trocando) posicionar(ini[cur + 1], true); });
  function tocar() {
    if (!T_) return;
    if (trocando) { querTocar = !querTocar; return; }
    if (!v.paused) { v.pause(); return; }
    if (v.currentTime >= T_ - 0.05) posicionar(0, false);
    v.muted = false; v.play().then(() => requestAnimationFrame(passo)).catch(() => {});
  }

  // ---------- abrir vídeos ----------
  const meta = (src) => new Promise((ok) => {
    const x = document.createElement("video"); let feito = false;
    const fim = (d) => { if (feito) return; feito = true; x.removeAttribute("src"); x.load(); ok(d); };
    x.preload = "metadata"; x.muted = true; if (/^https?:/.test(src)) x.crossOrigin = "anonymous";
    x.onloadedmetadata = () => fim(isFinite(x.duration) ? x.duration : 0); x.onerror = () => fim(0); setTimeout(() => fim(0), 30000);
    x.src = src;
  });
  // vídeo novo vai para o fim da sequência (um de cada vez, na ordem em que foram escolhidos)
  function adicionar(src, info = {}) {
    if (!src || fontes.some((F) => F.src === src)) return fila;
    const g = geracao; pend++; render();
    return (fila = fila.then(async () => {
      const dur = await meta(src); pend--;
      if (g !== geracao) return;
      if (!dur) { erro(src); render(); return; }
      const f = fontes.push({ src, nome: info.nome || `Vídeo ${fontes.length + 1}`, ref: info.ref || info.nome || "", dur }) - 1;
      clips.push({ f, a: 0, b: dur, vel: 1 });
      if (f === 0) avisarAbriu = true;
      mudou(f === 0 ? 0 : alvoT); tiras(f);
      if (f > 0) aviso(`${info.nome || "Vídeo"} entrou no fim da sequência.`, true);
    }));
  }
  // reedição/legado: vários vídeos de uma vez, com a montagem salva
  function abrir(lista, seq = null, extra = {}) {
    limpar(); guardado = extra.guardado || null;
    const g = geracao; pend++; render();
    return (fila = fila.then(async () => {
      const F = [];
      for (const x of lista) { const d = x.src ? await meta(x.src) : 0; if (g !== geracao) return; if (!d) { pend--; if (x.src) erro(x.src); render(); return; } F.push({ src: x.src, nome: x.nome || `Vídeo ${F.length + 1}`, ref: x.ref || "", dur: d, durOrig: x.durOrig || 0 }); }
      pend--; if (!F.length) return render(); // nada para abrir: fica o que estava salvo (guardado)
      guardado = null; fontes = F;
      clips = (seq || []).filter((c) => F[c.f] && c.b - c.a > 0.05).map((c) => ({ f: c.f, a: Math.min(c.a, F[c.f].dur), b: Math.min(c.b, F[c.f].dur), vel: c.vel || 1 }));
      if (!clips.length) clips = F.map((x, f) => ({ f, a: 0, b: x.dur, vel: 1 }));
      marcas = extra.marcas || []; camadas = extra.camadas || [];
      avisarAbriu = true; mudou(0); F.forEach((_, f) => tiras(f));
    }));
  }
  // compatível com o modelo antigo: um vídeo e trechos que ficam
  function carregar(url, cortes = null, durFonte = 0) {
    if (!url) return limpar();
    abrir([{ src: url, durOrig: durFonte }], cortes ? cortes.map(([a, b]) => ({ f: 0, a, b, vel: 1 })) : null, { guardado: cortes ? { cortes, durFonte, fontes: null, seq: null } : null });
  }
  function limpar() {
    v.pause(); geracao++; fontes = []; clips = []; marcas = []; camadas = []; hist = []; fut = []; sel = selC = cur = -1;
    alvoT = 0; T_ = 0; srcAtual = ""; trocando = false; guardado = null; pend = 0; fila = Promise.resolve();
    zoom = 1; $("#tlZ").style.setProperty("--z", 1); $("#tlZoom").value = 1; rolo.scrollLeft = 0;
    tl.removeAttribute("style"); v.removeAttribute("src"); v.load();
    render(); G.cortou?.(); G.abriu?.();
  }
  // tira o vídeo (removido da lista de bruto): some da sequência
  function remover(ref) {
    const fs = fontes.map((F, i) => (F.ref === ref ? i : -1)).filter((i) => i >= 0); if (!fs.length) return;
    const resto = clips.filter((c) => !fs.includes(c.f));
    if (!resto.length) return limpar();
    guardar(); clips = resto; sel = -1; mudou(0);
  }

  // miniaturas: uma tira por vídeo, feita no navegador; cada pedaço mostra a sua parte da tira
  const quadros = (F) => Math.max(4, Math.min(/[?&](drive|midia)=/.test(F.src) ? 8 : 40, Math.round(F.dur / 2)));
  function tiras(f) {
    const g = geracao;
    filaT = filaT.then(async () => {
      const F = fontes[f]; if (!F || g !== geracao) return;
      const remoto = /[?&](drive|midia)=/.test(F.src), n = quadros(F), cw = 72, ch = 128;
      const cv = document.createElement("canvas"); cv.width = n * cw; cv.height = ch;
      const ctx = cv.getContext("2d"), x = document.createElement("video");
      x.muted = true; x.playsInline = true; x.preload = remoto ? "metadata" : "auto";
      if (/^https?:/.test(F.src)) x.crossOrigin = "anonymous";
      x.src = F.src;
      const espera = (ev) => new Promise((ok) => { x.addEventListener(ev, ok, { once: true }); x.addEventListener("error", ok, { once: true }); setTimeout(ok, 4000); });
      await espera("loadeddata");
      await x.play().catch(() => {}); x.pause(); // Safari no iPhone só entrega quadros depois de um play
      try {
        for (let i = 0; i < n && g === geracao && x.videoWidth; i++) {
          x.currentTime = ((i + 0.5) * F.dur) / n; await espera("seeked");
          const s = Math.max(cw / x.videoWidth, ch / x.videoHeight), w = x.videoWidth * s, h = x.videoHeight * s;
          ctx.save(); ctx.beginPath(); ctx.rect(i * cw, 0, cw, ch); ctx.clip(); ctx.drawImage(x, i * cw + (cw - w) / 2, (ch - h) / 2, w, h); ctx.restore();
        }
        if (g === geracao) tl.style.setProperty("--f" + f, `url(${cv.toDataURL("image/jpeg", 0.6)})`);
      } catch { /* vídeo de outro site sem permissão de leitura: sem miniaturas, o corte funciona igual */ }
      x.removeAttribute("src"); x.load();
      await onda(f, g);
    });
  }
  // onda do áudio embaixo das miniaturas, como nos editores
  // shortcut: só arquivo do aparelho (blob:) e até 15 min; link remoto baixaria o vídeo inteiro de novo
  async function onda(f, g) {
    const F = fontes[f]; if (!F?.src.startsWith("blob:") || F.dur > 900) return;
    try {
      const au = await new OfflineAudioContext(1, 2, 22050).decodeAudioData(await (await fetch(F.src)).arrayBuffer());
      const d = au.getChannelData(0), n = 600, H = 40, cv = document.createElement("canvas"), ctx = cv.getContext("2d"), pas = Math.max(1, Math.floor(d.length / n));
      cv.width = n * 2; cv.height = H; ctx.fillStyle = "rgba(255,255,255,.7)";
      for (let i = 0; i < n; i++) { let m = 0; for (let j = i * pas; j < (i + 1) * pas && j < d.length; j += 8) m = Math.max(m, Math.abs(d[j])); const h = Math.max(1, m * H); ctx.fillRect(i * 2, (H - h) / 2, 1, h); }
      if (g === geracao) tl.style.setProperty("--w" + f, `url(${cv.toDataURL()})`);
    } catch { /* sem áudio ou formato que o navegador não decodifica: fica sem onda */ }
  }

  // ---------- desenho ----------
  function agulha() {
    const T = v.currentTime;
    $("#tlPh").style.left = pct(T);
    $("#tlTc").innerHTML = `<b>${tc(T)}</b> / ${tc(T_)}`;
    $("#stageTc").innerHTML = T_ ? `<b>${tc(T)}</b> / ${tc(T_)}` : "";
    lane.setAttribute("aria-valuenow", T.toFixed(1)); lane.setAttribute("aria-valuetext", `${tc(T)} de ${tc(T_)}`);
    const c = clips[alvo()]; if (c && document.activeElement !== $("#tlVel")) $("#tlVel").value = String(c.vel);
    $("#icPlay").setAttribute("d", v.paused && !querTocar ? "M5 3l8 5-8 5z" : "M4 3h3v10H4zM9 3h3v10H9z");
    G.quadro?.(); G.camadas?.(T); G.agulha2?.();
  }
  function trilhas() { // tarja e legenda no tempo do vídeo montado
    const t = G.tarja?.();
    $("#tlTarja").hidden = !t || !T_;
    if (t && T_) { const b = t.b == null ? T_ : Math.min(t.b, T_); Object.assign($("#tlTarja").style, { left: pct(t.a), width: pct(Math.max(0, b - t.a)) }); $("#tlTarja").textContent = t.rotulo; }
    $("#tlLeg").hidden = !T_;
    if (T_) { Object.assign($("#tlLeg").style, { left: "0%", width: "100%" }); $("#tlLeg").textContent = $("#comLeg").checked ? "Automática, palavra a palavra · feita depois dos cortes" : "Sem legenda"; }
    G.trilhaQuadro?.(); G.linha2?.();
  }
  const nomeCam = (c) => (c.tipo === "texto" ? (c.texto || "Texto").replace(/\n/g, " ") : c.nome || (c.tipo === "video" ? "Vídeo" : "Imagem"));
  function render() {
    $("#tl").classList.toggle("vazio", !T_);
    $("#vazioV").hidden = !!(fontes.length || pend || guardado);
    if (!T_) { $("#tlSegs").innerHTML = ""; $("#tlRuler").innerHTML = ""; $("#tlTrim").hidden = true; $("#tlInfo").textContent = pend ? "abrindo…" : ""; cam.innerHTML = ""; trilhas(); agulha(); return; }
    $("#tlTrim").hidden = false;
    const varios = fontes.length > 1;
    $("#tlSegs").innerHTML = clips.map((c, i) => {
      const F = fontes[c.f], k = c.b - c.a, sobra = F.dur - k;
      return `<i class="cl${i === sel ? " on" : ""}" data-i="${i}" style="left:${pct(ini[i])};width:${pct(len(c))};background-image:var(--w${c.f},linear-gradient(#0000,#0000)),var(--f${c.f});background-size:${(F.dur / k) * 100}% 30%,${(F.dur / k) * 100}% 70%;background-position:${sobra > 0.01 ? (c.a / sobra) * 100 : 0}% 100%,${sobra > 0.01 ? (c.a / sobra) * 100 : 0}% 0">${c.vel !== 1 ? `<b>${String(c.vel).replace(".", ",")}×</b>` : ""}${varios ? `<small>${esc(F.nome)}</small>` : ""}</i>`;
    }).join("") + marcas.map((m) => `<u class="mk" style="left:${pct(m.t)}" title="${esc(m.texto || "Marcador")} · ${tc(m.t)}"></u>`).join("");
    const i0 = sel >= 0 ? sel : 0, i1 = sel >= 0 ? sel : clips.length - 1; // moldura amarela: o pedaço selecionado (ou a sequência toda)
    Object.assign($("#tlTrim").style, { left: pct(ini[i0]), width: pct(ini[i1] + len(clips[i1]) - ini[i0]) });
    $("#tlTrim").classList.toggle("sel", sel >= 0);
    $("#tlRedo").disabled = !fut.length; $("#tlUndo").disabled = !hist.length;
    const passo = [0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600].find((p) => T_ / p <= 10 * zoom) || 1200;
    $("#tlRuler").innerHTML = Array.from({ length: Math.floor(T_ / passo) + 1 }, (_, i) => `<span style="left:${pct(i * passo)}">${i ? (passo >= 60 ? i * passo / 60 + "min" : i * passo) : "0s"}</span>`).join("");
    $("#tlInfo").textContent = `${varios ? fontes.length + " vídeos · " : ""}${clips.length} pedaço${clips.length > 1 ? "s" : ""} · fica ${tc(T_)}`;
    lane.setAttribute("aria-valuemax", T_.toFixed(1));
    // camadas: blocos em linhas, sem sobrepor
    const fins = [], ord = camadas.map((c, i) => i).sort((p, q) => camadas[p].T0 - camadas[q].T0), lin = [];
    for (const i of ord) { let r = fins.findIndex((f) => f <= camadas[i].T0 + 1e-3); if (r < 0) r = fins.push(0) - 1; fins[r] = camadas[i].T1; lin[i] = r; }
    cam.innerHTML = camadas.map((c, i) => `<b data-c="${i}" class="${c.tipo}${i === selC ? " on" : ""}" style="left:${pct(c.T0)};width:${pct(c.T1 - c.T0)};top:${lin[i] * 22}px">${esc(nomeCam(c))}</b>`).join("");
    const h = Math.max(1, fins.length) * 22 + "px"; cam.style.height = h; $("#tnCam").style.height = h;
    trilhas(); agulha();
  }
  function mudou(T) {
    calc(); if (sel >= clips.length) sel = -1; if (selC >= camadas.length) selC = -1;
    for (const c of camadas) { c.T1 = Math.min(c.T1, T_); c.T0 = Math.min(c.T0, Math.max(0, c.T1 - MIN)); }
    posicionar(T ?? alvoT, false); render(); G.cortou?.(); G.selCam?.(selC);
  }

  // ---------- zoom: régua, pinça (celular/trackpad) e Ctrl + rodinha; o ponto da agulha fica parado na tela ----------
  function seguir() { const x = (v.currentTime / T_) * lane.clientWidth; if (zoom > 1 && (x < rolo.scrollLeft || x > rolo.scrollLeft + rolo.clientWidth - 30)) rolo.scrollLeft = x - rolo.clientWidth * 0.2; }
  function zoomPara(z, xTela = null) {
    z = limita(z, 1, 30); if (!T_ || Math.abs(z - zoom) < 0.01) return;
    if (xTela == null) { const x = (v.currentTime / T_) * lane.clientWidth - rolo.scrollLeft; xTela = x >= 0 && x <= rolo.clientWidth ? x : rolo.clientWidth / 2; }
    const frac = (rolo.scrollLeft + xTela) / lane.clientWidth;
    zoom = z; $("#tlZ").style.setProperty("--z", z); $("#tlZoom").value = z;
    rolo.scrollLeft = frac * lane.clientWidth - xTela; render();
  }
  $("#tlZoom").addEventListener("input", (e) => zoomPara(+e.target.value));
  rolo.addEventListener("wheel", (e) => { if (!e.ctrlKey || !T_) return; e.preventDefault(); zoomPara(zoom * Math.exp(-e.deltaY * 0.01), e.clientX - rolo.getBoundingClientRect().left); }, { passive: false });
  $("#tlPlay").onclick = tocar;
  $("#prev").addEventListener("click", (e) => { if (!e.target.closest(".vazioV,.cmd") && !G.arrastou?.()) tocar(); });
  v.addEventListener("pause", agulha);
  v.addEventListener("seeked", () => { if (v.paused) agulha(); });

  // ---------- arrastar na trilha do vídeo: alças (aparar), pedaço selecionado (mudar de lugar) ou agulha (com ímã) ----------
  const ir = (t) => { v.pause(); v.currentTime = limita(t, 0, T_); agulha(); };
  const tempoX = (x) => { const r = lane.getBoundingClientRect(); return limita(((x - r.left) / r.width) * T_, 0, T_); };
  lane.addEventListener("pointerdown", (e) => {
    if (!T_) return;
    dedos.set(e.pointerId, e.clientX);
    if (dedos.size === 2) { // dois dedos: pinça de zoom (desfaz o que o primeiro dedo começou)
      if (arrasto?.lado) ({ clips } = JSON.parse(hist.pop()));
      const [a, b] = [...dedos.values()]; pinca = { d: Math.abs(a - b) || 1, z: zoom }; arrasto = null; mudou(); return;
    }
    const r = lane.getBoundingClientRect(), px = (t) => r.left + (t / T_) * r.width;
    const i0 = sel >= 0 ? sel : 0, i1 = sel >= 0 ? sel : clips.length - 1;
    const dI = e.clientX - px(ini[i0]), dF = px(ini[i1] + len(clips[i1])) - e.clientX; // as alças ficam por dentro da moldura
    const lado = dI > -10 && dI < 24 && dI <= dF ? "a" : dF > -10 && dF < 24 ? "b" : null;
    if (lado) { const i = lado === "a" ? i0 : i1; arrasto = { lado, i, c0: { ...clips[i] }, ini0: ini[i], len0: len(clips[i]), snap: foto() }; guardar(); }
    else if (sel >= 0 && achar(tempoX(e.clientX)) === sel) arrasto = { mover: sel, x0: e.clientX };
    else arrasto = { agulha: true, x0: e.clientX };
    v.pause(); querTocar = false; lane.setPointerCapture(e.pointerId); mover(e);
  });
  function mover(e) {
    if (dedos.has(e.pointerId)) dedos.set(e.pointerId, e.clientX);
    if (pinca && dedos.size === 2) { const [a, b] = [...dedos.values()]; zoomPara(pinca.z * Math.abs(a - b) / pinca.d, (a + b) / 2 - rolo.getBoundingClientRect().left); return; }
    if (!arrasto) return;
    const r = rolo.getBoundingClientRect();
    if (zoom > 1) rolo.scrollLeft += e.clientX > r.right - 30 ? 14 : e.clientX < r.left + 30 ? -14 : 0;
    const T = tempoX(e.clientX);
    if (arrasto.lado) { // sempre a partir do começo do arrasto: ir e voltar não deixa sobras
      ({ clips } = JSON.parse(arrasto.snap)); const c = clips[arrasto.i], k = arrasto.c0;
      if (arrasto.lado === "a") c.a = limita(k.a + (T - arrasto.ini0) * c.vel, 0, c.b - MIN * c.vel);
      else c.b = limita(k.b + (T - arrasto.ini0 - arrasto.len0) * c.vel, c.a + MIN * c.vel, fontes[c.f].dur);
      calc(); posicionar(arrasto.lado === "a" ? ini[arrasto.i] : ini[arrasto.i] + len(c) - 0.04, false); render();
    } else if (arrasto.mover != null) {
      if (!arrasto.moveu && Math.abs(e.clientX - arrasto.x0) < 6) return;
      arrasto.moveu = true;
      let j = clips.findIndex((c, k) => k !== arrasto.mover && ini[k] + len(c) / 2 > T); if (j < 0) j = clips.length;
      arrasto.para = j; $("#tlIns").hidden = false; $("#tlIns").style.left = pct(j < clips.length ? ini[j] : T_);
      const el = $(`#tlSegs .cl[data-i="${arrasto.mover}"]`); if (el) { el.style.transform = `translateX(${e.clientX - arrasto.x0}px)`; el.classList.add("arr"); }
    } else {
      if (Math.abs(e.clientX - arrasto.x0) > 4) arrasto.moveu = true;
      const tol = (8 / lane.getBoundingClientRect().width) * T_, ima = [...ini, T_, ...marcas.map((m) => m.t), ...camadas.flatMap((c) => [c.T0, c.T1])].find((p) => Math.abs(p - T) < tol);
      v.currentTime = ima ?? T; agulha();
    }
  }
  lane.addEventListener("pointermove", mover);
  const solta = (e) => {
    dedos.delete(e.pointerId); if (dedos.size < 2) pinca = null;
    const a = arrasto; arrasto = null; $("#tlIns").hidden = true;
    if (!a) return;
    if (a.lado) return mudou();
    if (a.mover != null) {
      if (a.moveu && a.para != null) {
        let j = a.para; const i = a.mover;
        if (j === i || j === i + 1) return render();
        guardar(); const [c] = clips.splice(i, 1); if (j > i) j--; clips.splice(j, 0, c); sel = j; calc(); return mudou(ini[j]);
      }
      if (e.type === "pointerup") { sel = -1; v.currentTime = tempoX(e.clientX); render(); } // toque no selecionado: solta
      return;
    }
    if (!a.moveu && e.type === "pointerup") { const i = aqui(); sel = i === sel ? -1 : i; render(); } // toque: seleciona o pedaço
  };
  lane.addEventListener("pointerup", solta); lane.addEventListener("pointercancel", solta);

  // ---------- trilha das camadas: tocar seleciona, arrastar muda o tempo, pontas mudam entrada/saída ----------
  cam.addEventListener("pointerdown", (e) => {
    if (!T_) return;
    const b = e.target.closest("b[data-c]");
    if (!b) { selC = -1; render(); G.selCam?.(-1); return; }
    const i = +b.dataset.c, c = camadas[i], r = b.getBoundingClientRect();
    arrastoC = { i, modo: e.clientX - r.left < 12 ? "T0" : r.right - e.clientX < 12 ? "T1" : "mover", x0: e.clientX, T0: c.T0, T1: c.T1, snap: foto() };
    selC = i; G.selCam?.(i); v.pause(); cam.setPointerCapture(e.pointerId); render();
  });
  cam.addEventListener("pointermove", (e) => {
    const a = arrastoC; if (!a) return;
    if (!a.moveu && Math.abs(e.clientX - a.x0) < 4) return;
    if (!a.moveu) { a.moveu = true; hist.push(a.snap); fut = []; }
    const c = camadas[a.i], dT = ((e.clientX - a.x0) / lane.clientWidth) * T_, d = a.T1 - a.T0;
    if (a.modo === "mover") { c.T0 = limita(a.T0 + dT, 0, T_ - d); c.T1 = c.T0 + d; }
    else if (a.modo === "T0") c.T0 = limita(a.T0 + dT, 0, c.T1 - MIN); else c.T1 = limita(a.T1 + dT, c.T0 + MIN, T_);
    render();
  });
  const soltaC = () => {
    const a = arrastoC; arrastoC = null; if (!a) return;
    const c = camadas[a.i]; if (a.moveu) mudou(c.T0 + 0.01); else if (v.currentTime < c.T0 || v.currentTime >= c.T1) ir(c.T0 + 0.01);
  };
  cam.addEventListener("pointerup", soltaC); cam.addEventListener("pointercancel", soltaC);

  // ---------- ferramentas ----------
  let avisoT = 0;
  const aviso = (t, ok) => { const el = $("#tlMsg"); el.textContent = t; el.className = "tlMsg" + (ok ? " ok" : ""); clearTimeout(avisoT); avisoT = setTimeout(() => (el.textContent = ""), 4000); };
  function dividir() {
    if (!T_) return; const T = v.currentTime, i = aqui(), c = clips[i];
    if (T - ini[i] < MIN || ini[i] + len(c) - T < MIN) return aviso("Muito perto de uma divisão: mova a agulha um pouco.");
    const t = c.a + (T - ini[i]) * c.vel;
    guardar(); clips.splice(i, 1, { ...c, b: t }, { ...c, a: t }); sel = i + 1; mudou(T);
    aviso("Dividido. O pedaço da direita ficou selecionado: Apagar tira ele (ou toque em outro pedaço).", true);
  }
  function apagar() {
    if (selC >= 0) { guardar(); camadas.splice(selC, 1); selC = -1; return mudou(); } // camada selecionada: apaga ela
    if (!T_) return; const i = alvo();
    if (clips.length === 1) return aviso("Precisa sobrar pelo menos um pedaço. Divida antes (ou arraste as pontas amarelas).");
    guardar(); clips.splice(i, 1); sel = -1; calc(); mudou(ini[Math.min(i, clips.length - 1)]);
    aviso("Pedaço apagado e o buraco fechado. Ctrl+Z desfaz.", true);
  }
  function aparar(lado) { // Q / W: tira do pedaço da agulha tudo antes (ou depois) dela
    if (!T_) return; const T = v.currentTime, i = aqui(), c = clips[i];
    if (lado === "a" ? T - ini[i] < MIN : ini[i] + len(c) - T < MIN) return aviso("A agulha está colada na ponta do pedaço.");
    const t = c.a + (T - ini[i]) * c.vel;
    guardar(); if (lado === "a") c.a = t; else c.b = t; calc(); mudou(lado === "a" ? ini[i] : T - 0.04);
  }
  function duplicar() { if (!T_) return; const i = alvo(); guardar(); clips.splice(i + 1, 0, { ...clips[i] }); sel = i + 1; calc(); mudou(ini[i + 1]); aviso("Pedaço duplicado logo depois dele.", true); }
  function velocidade(x) {
    if (!T_) return; const i = alvo(); if (clips[i].vel === x) return;
    guardar(); clips[i].vel = x; calc(); mudou(ini[i]); aviso(`Pedaço em ${String(x).replace(".", ",")}× (${tc(len(clips[i]))}).`, true);
  }
  function marcar() {
    if (!T_) return; const T = v.currentTime, j = marcas.findIndex((m) => Math.abs(m.t - T) < 0.15);
    if (j >= 0) { guardar(); marcas.splice(j, 1); return mudou(T); }
    const texto = prompt("Nota do marcador (opcional; o editor lê):", ""); if (texto === null) return;
    guardar(); marcas.push({ t: T, texto: texto.trim().slice(0, 200) }); marcas.sort((a, b) => a.t - b.t); mudou(T);
  }
  const pular = (d) => { const T = v.currentTime, ps = [...new Set([...ini, T_, ...marcas.map((m) => m.t)])].sort((a, b) => a - b); const p = d > 0 ? ps.find((x) => x > T + 0.02) : ps.reverse().find((x) => x < T - 0.02); if (p != null) ir(p); };
  const volta = (de, para) => { if (!de.length) return; para.push(foto()); ({ clips, marcas, camadas } = JSON.parse(de.pop())); sel = selC = -1; mudou(); };
  $("#tlDiv").onclick = dividir; $("#tlDel").onclick = apagar; $("#tlDup").onclick = duplicar; $("#tlMarca").onclick = marcar;
  $("#tlIni").onclick = () => aparar("a"); $("#tlFim").onclick = () => aparar("b");
  $("#tlVel").onchange = (e) => velocidade(+e.target.value);
  $("#tlUndo").onclick = () => volta(hist, fut); $("#tlRedo").onclick = () => volta(fut, hist);
  // atalhos (computador): espaço/K/L tocar, J volta 2 s, S dividir, Delete apagar, Q/W aparar, Ctrl+D duplicar, M marcador,
  // ↑/↓ pedaço ou marcador anterior/seguinte, ←/→ quadro a quadro (Shift: 1 s), +/− zoom, Ctrl+Z / Ctrl+Shift+Z
  document.addEventListener("keydown", (e) => {
    if (!T_ || tl.classList.contains("nova") || e.repeat && e.key === " " || !$("#tl").offsetParent || e.target.closest("input:not([type=range]),textarea,select,[contenteditable]") || e.altKey) return;
    const k = e.key.toLowerCase(), cmd = e.ctrlKey || e.metaKey;
    const f = cmd ? { z: e.shiftKey ? $("#tlRedo").onclick : $("#tlUndo").onclick, y: $("#tlRedo").onclick, d: duplicar }[k]
      : { " ": tocar, k: () => v.pause(), l: () => v.paused && tocar(), j: () => ir(v.currentTime - 2), s: dividir, delete: apagar, backspace: apagar,
          q: () => aparar("a"), w: () => aparar("b"), m: marcar, escape: () => { sel = selC = -1; render(); G.selCam?.(-1); },
          arrowup: () => pular(-1), arrowdown: () => pular(1), "+": () => zoomPara(zoom * 1.5), "=": () => zoomPara(zoom * 1.5), "-": () => zoomPara(zoom / 1.5),
          arrowleft: () => ir(v.currentTime - (e.shiftKey ? 1 : 1 / 30)), arrowright: () => ir(v.currentTime + (e.shiftKey ? 1 : 1 / 30)), home: () => ir(0), end: () => ir(T_ - 0.04) }[k];
    if (f) { e.preventDefault(); f(); }
  });
  new ResizeObserver(() => T_ && render()).observe(lane);

  // ---------- o que vai no pedido ----------
  function estado() {
    if (!T_) return guardado || { fontes: null, seq: null, marcas: null, cortes: null, durFonte: null };
    const usadas = [...new Set(clips.map((c) => c.f))].sort((a, b) => a - b), idx = new Map(usadas.map((f, i) => [f, i])), r3 = (x) => +x.toFixed(3);
    return { fontes: usadas.map((f) => ({ nome: fontes[f].nome, ref: fontes[f].ref, dur: r3(fontes[f].durOrig || fontes[f].dur) })),
      seq: clips.map((c) => ({ f: idx.get(c.f), a: r3(c.a), b: r3(c.b), vel: c.vel })), marcas: marcas.map((m) => ({ t: r3(m.t), texto: m.texto })), cortes: null, durFonte: null };
  }
  // um vídeo, em ordem, sem velocidade: vira a lista simples de trechos que ficam (ajuste de vídeo entregue)
  const cortesSimples = () => (fontes.length === 1 && clips.every((c, i) => c.vel === 1 && (!i || c.a >= clips[i - 1].b - 1e-3)) ? clips.map((c) => [+c.a.toFixed(3), +c.b.toFixed(3)]) : null);
  // tempo de fonte 0 (modelo antigo: enquadramento salvo em segundos do original) → tempo montado
  const deFonte = (t) => { for (let i = 0; i < clips.length; i++) { const c = clips[i]; if (c.f === 0 && t >= c.a && t <= c.b) return ini[i] + (t - c.a) / c.vel; } return limita(t, 0, T_); };
  const paraFonte = (T) => { const i = achar(T), c = clips[i]; return c ? c.a + Math.min((T - ini[i]) * c.vel, c.b - c.a) : T; };
  render();
  return {
    G, carregar, abrir, adicionar, remover, limpar, estado, cortesSimples, deFonte, paraFonte, total: () => T_, agora: () => (T_ ? v.currentTime : 0), tc, pct, ir,
    dur: () => T_, src: () => srcAtual, tem: (ref) => fontes.some((F) => F.ref === ref),
    trechos: () => clips.map((c, i) => ({ src: fontes[c.f].src, a: c.a, b: c.b, vel: c.vel, T0: ini[i] })),
    descricao: () => clips.map((c, i) => `${fontes.length > 1 ? fontes[c.f].nome + " " : ""}${tc(c.a)}–${tc(c.b)}${c.vel !== 1 ? ` a ${c.vel}×` : ""}`).join(", "),
    camadas: () => camadas, selC: () => selC, guardar, mexeuCam: () => mudou(), selecionarCam: (i) => { selC = i; sel = -1; render(); G.selCam?.(i); },
    render: () => T_ && trilhas(), redesenha: render,
    // linha do tempo nova (linha2.js): lê e grava aqui, no mesmo formato; camada que já existe é a mesma (o envio dela pode estar em curso)
    dados: () => ({ clips, camadas, marcas, fontes: fontes.map((F) => ({ nome: F.nome, dur: F.dur, quadros: quadros(F) })) }),
    por: (d, T) => { clips = d.clips; marcas = d.marcas; camadas = d.camadas.map((n) => { const c = camadas.find((x) => x.id === n.id); return c ? Object.assign(c, { T0: n.T0, T1: n.T1 }) : { ...n }; }); sel = -1; selC = Math.min(selC, camadas.length - 1); mudou(T); },
  };
})();

// conferência rápida da conta de tempo (roda no carregamento; erro aparece no console)
console.assert(TL.tc(65.5) === "01:05,50", "TL.tc");
