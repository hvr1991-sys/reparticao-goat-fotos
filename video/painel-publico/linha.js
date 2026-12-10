// Linha do tempo de corte da edição rápida. O navegador abre o arquivo do próprio aparelho (nada sobe para cortar)
// e devolve os trechos que ficam, em segundos do vídeo original: {cortes:[[a,b],…], durFonte}. O Claude aplica esses
// cortes no original (arquivo enviado ou link do Drive) antes da legenda; ver video/tools/rapido.py.
const TL = (() => {
  const v = $("#pvVid"), lane = $("#tlLane"), film = $("#tlFilm"), MIN = 0.2;
  const G = {}; // ganchos que o editor de tarjas preenche: tarja() → posição na trilha, cortou() → atualizar o resumo
  const rolo = $("#tlRolo");
  let dur = 0, segs = [], hist = [], fut = [], sel = -1, src = "", guardado = null, arrasto = null, zoom = 1, geracao = 0, tirasT = 0;
  const dedos = new Map(); let pinca = null;

  const tc = (s) => { s = Math.max(0, s || 0); const m = Math.floor(s / 60); return `${String(m).padStart(2, "0")}:${(s - m * 60).toFixed(2).padStart(5, "0").replace(".", ",")}`; };
  // trechos que ficam, emendando os vizinhos
  const kept = () => segs.reduce((k, s) => { if (!s.off) { const l = k[k.length - 1]; if (l && Math.abs(l[1] - s.a) < 1e-6) l[1] = s.b; else k.push([s.a, s.b]); } return k; }, []);
  const total = () => (dur ? kept().reduce((a, [x, y]) => a + y - x, 0) : 0);
  const paraEditado = (t) => kept().reduce((a, [x, y]) => a + Math.max(0, Math.min(t, y) - x), 0);
  const paraFonte = (e) => { const k = kept(); for (const [x, y] of k) { if (e <= y - x) return x + e; e -= y - x; } return k.length ? k[k.length - 1][1] : 0; };
  const pct = (t) => (dur ? (t / dur) * 100 : 0) + "%";
  const ini = () => segs[0].a, fim = () => segs[segs.length - 1].b;
  const aqui = () => { const t = v.currentTime; return segs.findIndex((s, i) => t >= s.a && (t < s.b || (i === segs.length - 1 && t <= s.b))); };
  const guardar = () => { hist.push(JSON.stringify(segs)); if (hist.length > 60) hist.shift(); fut = []; };
  const naAgulha = () => (sel >= 0 && segs[sel] ? sel : aqui());
  // tira pedaços vazios e junta apagados vizinhos (trechos que ficam continuam separados: são as divisões)
  const arruma = () => { segs = segs.filter((x) => x.b - x.a > 1e-3).reduce((l, x) => { const u = l[l.length - 1]; if (u && u.off && x.off) u.b = x.b; else l.push(x); return l; }, []); if (sel >= segs.length) sel = -1; };
  // move a borda de segs[i] ("a" = começo, "b" = fim) para t: apagado vizinho encolhe/cresce; encolhendo junto a um
  // trecho que fica, o pedaço vira apagado; crescendo, come apagados até o próximo trecho que fica
  function borda(i, lado, t) {
    const c = segs[i], d = lado === "b" ? 1 : -1;
    let lim = d > 0 ? dur : 0;
    for (let k = i + d; k >= 0 && k < segs.length; k += d) if (!segs[k].off) { lim = d > 0 ? segs[k].b - MIN : segs[k].a + MIN; break; }
    if (d > 0) {
      t = Math.min(Math.max(t, c.a + MIN), lim);
      const n = segs[i + 1];
      if (t < c.b && n && !n.off) segs.splice(i + 1, 0, { a: t, b: c.b, off: true });
      for (let k = i + 1; k < segs.length && segs[k].a < t; k++) segs[k].a = Math.min(t, segs[k].b);
      c.b = t;
    } else {
      t = Math.max(Math.min(t, c.b - MIN), lim);
      const n = segs[i - 1];
      if (t > c.a && n && !n.off) { segs.splice(i, 0, { a: c.a, b: t, off: true }); i++; }
      for (let k = i - 1; k >= 0 && segs[k].b > t; k--) segs[k].b = Math.max(t, segs[k].a);
      c.a = t;
    }
    const alvo = segs[i]; arruma(); return segs.indexOf(alvo);
  }
  const deLista = (cortes) => { // reedição: trechos que ficaram → segmentos (os buracos entre eles voltam como "apagado")
    const c = cortes.map(([a, b]) => [Math.min(a, dur), Math.min(b, dur)]).filter(([a, b]) => b - a > 0.05);
    if (!c.length) return [{ a: 0, b: dur, off: false }];
    return c.flatMap(([a, b], i) => (i ? [{ a: c[i - 1][1], b: a, off: true }] : []).concat({ a, b, off: false })).filter((s) => s.b - s.a > 1e-3);
  };

  function agulha() {
    const e = paraEditado(v.currentTime), T = total();
    $("#tlPh").style.left = pct(v.currentTime);
    $("#tlTc").innerHTML = `<b>${tc(e)}</b> / ${tc(T)}`;
    $("#stageTc").innerHTML = dur ? `<b>${tc(e)}</b> / ${tc(T)}` : "";
    lane.setAttribute("aria-valuenow", v.currentTime.toFixed(1)); lane.setAttribute("aria-valuetext", `${tc(e)} de ${tc(T)}`);
    const i = naAgulha(); $("#tlDelT").textContent = i >= 0 && segs[i].off ? "Restaurar" : "Apagar";
    $("#icPlay").setAttribute("d", v.paused ? "M5 3l8 5-8 5z" : "M4 3h3v10H4zM9 3h3v10H9z");
    G.quadro?.();
  }
  function trilhas() { // tarja e legenda desenhadas no tempo do vídeo original, como o resto da linha
    const t = G.tarja?.();
    $("#tlTarja").hidden = !t || !dur;
    if (t && dur) {
      const a = paraFonte(t.a), b = t.b == null ? fim() : paraFonte(Math.min(t.b, total()));
      Object.assign($("#tlTarja").style, { left: pct(a), width: pct(Math.max(0, b - a)) }); $("#tlTarja").textContent = t.rotulo;
    }
    const leg = $("#comLeg").checked;
    $("#tlLeg").hidden = !dur;
    if (dur) { Object.assign($("#tlLeg").style, { left: pct(ini()), width: pct(fim() - ini()) }); $("#tlLeg").textContent = leg ? "Automática, palavra a palavra · feita depois dos cortes" : "Sem legenda"; }
    G.trilhaQuadro?.();
  }
  function render() {
    $("#tl").classList.toggle("vazio", !dur);
    $("#vazioV").hidden = !!src;
    if (!dur) { $("#tlSegs").innerHTML = ""; $("#tlRuler").innerHTML = ""; $("#tlTrim").hidden = true; $("#tlInfo").textContent = ""; trilhas(); agulha(); return; }
    $("#tlTrim").hidden = false;
    $("#tlSegs").innerHTML = `<i class="fora" style="left:0;width:${pct(ini())}"></i><i class="fora" style="left:${pct(fim())};right:0"></i>` +
      segs.map((s, i) => (s.off ? `<i class="apag" style="left:${pct(s.a)};width:${pct(s.b - s.a)}"></i>` : "") + (i ? `<i class="div" style="left:${pct(s.a)}"></i>` : "")).join("");
    const m = segs[sel]; // moldura amarela: o pedaço selecionado (ou o vídeo todo)
    Object.assign($("#tlTrim").style, { left: pct(m ? m.a : ini()), width: pct(m ? m.b - m.a : fim() - ini()) });
    $("#tlTrim").classList.toggle("sel", !!m); $("#tlTrim").classList.toggle("off", !!m?.off);
    $("#tlRedo").disabled = !fut.length; $("#tlUndo").disabled = !hist.length;
    const passo = [0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600].find((p) => dur / p <= 10 * zoom) || 1200;
    $("#tlRuler").innerHTML = Array.from({ length: Math.floor(dur / passo) + 1 }, (_, i) => `<span style="left:${pct(i * passo)}">${i ? (passo >= 60 ? i * passo / 60 + "min" : i * passo) : "0s"}</span>`).join("");
    $("#tlInfo").textContent = `original ${tc(dur)} · fica ${tc(total())}`;
    lane.setAttribute("aria-valuemax", dur.toFixed(1));
    trilhas(); agulha();
  }
  const mudou = () => { render(); G.cortou?.(); };

  // miniaturas: uma cópia leve feita no próprio navegador, quadro a quadro
  // (com zoom, refaz com mais quadros num canvas à parte e troca no fim, sem piscar)
  async function tiras(url, refazer = false) {
    const remoto = /[?&](drive|midia)=/.test(url); // Drive passa pelo servidor e gasta a cota de transferência: poucas miniaturas
    if (remoto && refazer) return;
    const g = ++geracao, n = Math.max(6, Math.min(remoto ? 8 : 60, Math.round(lane.clientWidth / 64) || 12)), cw = 72, ch = 128;
    const alvo = refazer ? document.createElement("canvas") : film;
    alvo.width = n * cw; alvo.height = ch;
    const ctx = alvo.getContext("2d"), x = document.createElement("video");
    x.muted = true; x.playsInline = true; x.preload = remoto ? "metadata" : "auto";
    if (/^https?:/.test(url)) x.crossOrigin = "anonymous";
    x.src = url;
    const espera = (ev) => new Promise((ok) => { x.addEventListener(ev, ok, { once: true }); x.addEventListener("error", ok, { once: true }); setTimeout(ok, 4000); });
    await espera("loadeddata");
    await x.play().catch(() => {}); x.pause(); // Safari no iPhone só entrega quadros depois de um play
    try {
      for (let i = 0; i < n && src === url && g === geracao && x.videoWidth; i++) {
        x.currentTime = ((i + 0.5) * dur) / n; await espera("seeked");
        const s = Math.max(cw / x.videoWidth, ch / x.videoHeight), w = x.videoWidth * s, h = x.videoHeight * s;
        ctx.save(); ctx.beginPath(); ctx.rect(i * cw, 0, cw, ch); ctx.clip();
        ctx.drawImage(x, i * cw + (cw - w) / 2, (ch - h) / 2, w, h); ctx.restore();
      }
      if (refazer && g === geracao && src === url) { film.width = alvo.width; film.height = ch; film.getContext("2d").drawImage(alvo, 0, 0); }
    } catch { /* vídeo de outro site sem permissão de leitura: a linha fica sem miniaturas, o corte funciona igual */ }
    x.removeAttribute("src"); x.load();
  }

  // abre um vídeo (arquivo do aparelho ou cópia leve da reedição); cortes = trechos que ficaram na edição anterior
  function carregar(url, cortes = null, durFonte = 0) {
    if (url === src && !cortes) return;
    v.pause(); src = url || ""; dur = 0; segs = []; hist = []; fut = []; sel = -1; guardado = cortes ? { cortes, durFonte } : null; geracao++;
    zoom = 1; $("#tlZ").style.setProperty("--z", 1); $("#tlZoom").value = 1; rolo.scrollLeft = 0;
    film.getContext("2d").clearRect(0, 0, film.width, film.height);
    if (!url) { v.removeAttribute("src"); v.load(); render(); G.cortou?.(); G.abriu?.(); return; }
    if (/^https?:/.test(url)) v.crossOrigin = "anonymous"; else v.removeAttribute("crossorigin");
    v.preload = /[?&](drive|midia)=/.test(url) ? "metadata" : "auto"; // Drive: só baixa o que for tocado
    v.src = url;
    v.onloadedmetadata = () => {
      if (!isFinite(v.duration) || src !== url) return;
      dur = v.duration; segs = cortes ? deLista(cortes) : [{ a: 0, b: dur, off: false }];
      v.currentTime = ini() + 0.01; mudou(); tiras(url); G.abriu?.();
    };
    v.onerror = () => { if (src === url) { $("#goMsg").className = "msg err"; $("#goMsg").textContent = /[?&](drive|midia)=/.test(url) ? "Não deu para abrir o vídeo do Drive: deixe o link como \"qualquer pessoa com o link\" ou escolha o arquivo do aparelho (o pedido segue com o vídeo inteiro)." : "Este navegador não abre esse vídeo para a prévia (tente o Safari ou o Chrome atualizado). O corte fica indisponível, mas o pedido segue com o vídeo inteiro."; } };
    render();
  }
  // o que vai no pedido: null = vídeo inteiro
  function estado() {
    if (!dur) return guardado ? { cortes: guardado.cortes, durFonte: guardado.durFonte } : { cortes: null, durFonte: null };
    const k = kept().map(([a, b]) => [+a.toFixed(3), +b.toFixed(3)]);
    const inteiro = k.length === 1 && k[0][0] < 0.05 && k[0][1] > dur - 0.05;
    return { cortes: inteiro ? null : k, durFonte: +(guardado?.durFonte || dur).toFixed(3) }; // reedição: vale a duração do original, não a da cópia leve
  }

  // ---------- tocar só o que fica ----------
  function passo() {
    if (v.paused) { agulha(); return; }
    const t = v.currentTime, i = aqui();
    if (t >= fim() - 0.02 || t < ini() - 0.05) { v.pause(); v.currentTime = ini(); }
    else if (i >= 0 && segs[i].off) { const n = segs.slice(i).find((s) => !s.off); if (n) v.currentTime = n.a; else { v.pause(); v.currentTime = ini(); } }
    agulha(); seguir(); requestAnimationFrame(passo);
  }
  // com zoom, a tela acompanha a agulha enquanto toca
  function seguir() {
    const x = (v.currentTime / dur) * lane.clientWidth;
    if (zoom > 1 && (x < rolo.scrollLeft || x > rolo.scrollLeft + rolo.clientWidth - 30)) rolo.scrollLeft = x - rolo.clientWidth * 0.2;
  }

  // ---------- zoom: régua, gesto de pinca (celular/trackpad) e Ctrl + rodinha; o ponto da agulha fica parado na tela ----------
  function zoomPara(z, xTela = null) {
    z = Math.min(12, Math.max(1, z)); if (!dur || Math.abs(z - zoom) < 0.01) return;
    if (xTela == null) { const x = (v.currentTime / dur) * lane.clientWidth - rolo.scrollLeft; xTela = x >= 0 && x <= rolo.clientWidth ? x : rolo.clientWidth / 2; }
    const frac = (rolo.scrollLeft + xTela) / lane.clientWidth;
    zoom = z; $("#tlZ").style.setProperty("--z", z); $("#tlZoom").value = z;
    rolo.scrollLeft = frac * lane.clientWidth - xTela;
    render(); clearTimeout(tirasT); tirasT = setTimeout(() => dur && tiras(src, true), 500);
  }
  $("#tlZoom").addEventListener("input", (e) => zoomPara(+e.target.value));
  rolo.addEventListener("wheel", (e) => { if (!e.ctrlKey || !dur) return; e.preventDefault(); zoomPara(zoom * Math.exp(-e.deltaY * 0.01), e.clientX - rolo.getBoundingClientRect().left); }, { passive: false });
  function tocar() {
    if (!dur) return;
    if (!v.paused) { v.pause(); return; }
    if (v.currentTime >= fim() - 0.05 || v.currentTime < ini()) v.currentTime = ini();
    v.muted = false; v.play().then(() => requestAnimationFrame(passo)).catch(() => {});
  }
  $("#tlPlay").onclick = tocar;
  $("#prev").addEventListener("click", (e) => { if (!e.target.closest(".vazioV") && !G.arrastou?.()) tocar(); });
  v.addEventListener("pause", agulha);
  v.addEventListener("seeked", () => { if (v.paused) agulha(); });

  // ---------- arrastar: pontas do corte ou agulha ----------
  const ir = (t) => { v.pause(); v.currentTime = Math.min(dur, Math.max(0, t)); agulha(); };
  const tempoX = (x) => { const r = lane.getBoundingClientRect(); return Math.min(dur, Math.max(0, ((x - r.left) / r.width) * dur)); };
  lane.addEventListener("pointerdown", (e) => {
    if (!dur) return;
    dedos.set(e.pointerId, e.clientX);
    if (dedos.size === 2) { // dois dedos: pinca de zoom (desfaz o que o primeiro dedo começou a arrastar)
      if (arrasto?.lado) segs = JSON.parse(hist.pop());
      const [a, b] = [...dedos.values()]; pinca = { d: Math.abs(a - b) || 1, z: zoom }; arrasto = null; render(); return;
    }
    const r = lane.getBoundingClientRect(), px = (t) => r.left + (t / dur) * r.width;
    const m = segs[sel], i0 = m ? sel : 0, i1 = m ? sel : segs.length - 1; // alças da moldura: pedaço selecionado ou o vídeo todo
    const dI = e.clientX - px(segs[i0].a), dF = px(segs[i1].b) - e.clientX; // as alças ficam por dentro da moldura
    const lado = dI > -10 && dI < 24 && dI <= dF ? "a" : dF > -10 && dF < 24 ? "b" : null;
    arrasto = lado ? { lado, i: lado === "a" ? i0 : i1, snap: JSON.stringify(segs), sel } : { agulha: true, x0: e.clientX };
    if (lado) guardar();
    v.pause(); lane.setPointerCapture(e.pointerId); mover(e);
  });
  function mover(e) {
    if (dedos.has(e.pointerId)) dedos.set(e.pointerId, e.clientX);
    if (pinca && dedos.size === 2) { const [a, b] = [...dedos.values()]; zoomPara(pinca.z * Math.abs(a - b) / pinca.d, (a + b) / 2 - rolo.getBoundingClientRect().left); return; }
    if (!arrasto) return;
    const r = rolo.getBoundingClientRect(); // arrastando perto da borda, a linha anda junto
    if (zoom > 1) rolo.scrollLeft += e.clientX > r.right - 30 ? 14 : e.clientX < r.left + 30 ? -14 : 0;
    const t = tempoX(e.clientX);
    if (arrasto.lado) { // sempre a partir do estado do começo do arrasto: ir e voltar não deixa sobras
      segs = JSON.parse(arrasto.snap); const j = borda(arrasto.i, arrasto.lado, t); if (arrasto.sel >= 0) sel = j;
      v.currentTime = arrasto.lado === "a" ? segs[j].a : Math.max(segs[j].a, segs[j].b - 0.04); render();
    } else { if (Math.abs(e.clientX - arrasto.x0) > 4) arrasto.moveu = true; v.currentTime = t; agulha(); }
  }
  lane.addEventListener("pointermove", mover);
  const solta = (e) => {
    dedos.delete(e.pointerId); if (dedos.size < 2) pinca = null;
    if (arrasto?.lado) mudou();
    else if (arrasto && !arrasto.moveu && e.type === "pointerup") { const i = aqui(); sel = i === sel ? -1 : i; render(); } // toque: seleciona o pedaço (de novo: solta)
    arrasto = null;
  };
  lane.addEventListener("pointerup", solta); lane.addEventListener("pointercancel", solta);

  // ---------- ferramentas: dividir, apagar/restaurar, aparar até a agulha, desfazer/refazer ----------
  let avisoT = 0;
  const aviso = (t, ok) => { const el = $("#tlMsg"); el.textContent = t; el.className = "tlMsg" + (ok ? " ok" : ""); clearTimeout(avisoT); avisoT = setTimeout(() => (el.textContent = ""), 4000); };
  function dividir() {
    const i = aqui(), t = v.currentTime; if (!dur) return; if (i < 0) return aviso("Ponha a agulha dentro do vídeo para dividir.");
    const s = segs[i]; if (t - s.a < MIN || s.b - t < MIN) return aviso("Muito perto de uma divisão: mova a agulha um pouco.");
    guardar(); segs.splice(i, 1, { a: s.a, b: t, off: s.off }, { a: t, b: s.b, off: s.off }); sel = i + 1; mudou();
    aviso("Dividido. O pedaço da direita ficou selecionado: Apagar tira ele (ou toque em outro pedaço).", true);
  }
  function apagar() {
    const i = naAgulha(); if (!dur) return; if (i < 0) return aviso("Toque no pedaço que quer apagar.");
    if (!segs[i].off && segs.filter((s) => !s.off).length === 1) return aviso(segs.length === 1 ? "Divida antes (ou arraste as pontas amarelas) para separar o que vai sair." : "Precisa sobrar pelo menos um pedaço.");
    guardar(); const x = segs[i]; x.off = !x.off; sel = -1; arruma(); mudou();
    if (x.off) { const n = segs.find((s) => !s.off && s.a >= x.b) || segs.find((s) => !s.off); if (n) v.currentTime = n.a; agulha(); }
  }
  function aparar(lado) { // [ / ]: tira do pedaço da agulha tudo antes (ou depois) dela
    const i = naAgulha(), t = v.currentTime; if (!dur || i < 0 || segs[i].off) return aviso("Ponha a agulha sobre um pedaço que fica.");
    if (lado === "a" ? t - segs[i].a < MIN : segs[i].b - t < MIN) return aviso("A agulha está colada na ponta do pedaço.");
    guardar(); const j = borda(i, lado, t); if (sel >= 0) sel = j; mudou();
  }
  const volta = (de, para) => { if (!de.length) return; para.push(JSON.stringify(segs)); segs = JSON.parse(de.pop()); sel = -1; mudou(); };
  $("#tlDiv").onclick = dividir; $("#tlDel").onclick = apagar;
  $("#tlIni").onclick = () => aparar("a"); $("#tlFim").onclick = () => aparar("b");
  $("#tlUndo").onclick = () => volta(hist, fut); $("#tlRedo").onclick = () => volta(fut, hist);
  // atalhos de editor (computador): S dividir, Delete apagar, Q/W aparar, Ctrl+Z / Ctrl+Shift+Z, ←/→ quadro a quadro
  document.addEventListener("keydown", (e) => {
    if (!dur || document.body.dataset.v !== "rapida" || e.target.closest("input:not([type=range]),textarea,select,[contenteditable]") || e.altKey) return;
    const k = e.key.toLowerCase(), cmd = e.ctrlKey || e.metaKey;
    const f = cmd ? (k === "z" ? (e.shiftKey ? $("#tlRedo").onclick : $("#tlUndo").onclick) : k === "y" ? $("#tlRedo").onclick : null)
      : { s: dividir, delete: apagar, backspace: apagar, q: () => aparar("a"), w: () => aparar("b"), escape: () => { sel = -1; render(); },
          arrowleft: () => ir(v.currentTime - (e.shiftKey ? 1 : 1 / 30)), arrowright: () => ir(v.currentTime + (e.shiftKey ? 1 : 1 / 30)), home: () => ir(ini()), end: () => ir(fim() - 0.04) }[k];
    if (f) { e.preventDefault(); f(); }
  });
  new ResizeObserver(() => dur && render()).observe(lane);

  // tempo da agulha no vídeo já cortado (para "Entrar no ponto da agulha")
  const agora = () => (dur ? paraEditado(v.currentTime) : 0);
  render();
  return { G, carregar, estado, total, agora, tc, pct, ir, dur: () => dur, src: () => src, trechos: () => (dur ? kept() : []), render: () => dur && trilhas() };
})();

// conferência rápida da conta de tempo (roda no carregamento; erro aparece no console)
console.assert(TL.tc(65.5) === "01:05,50", "TL.tc");
