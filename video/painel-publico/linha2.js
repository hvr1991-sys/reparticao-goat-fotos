// Linha do tempo nova (kit 0.5.1), numa aba ao lado da atual. Não tem projeto próprio: lê e grava no TL (linha.js), então o
// formato salvo, a prévia, o desfazer e a exportação são os mesmos. No vídeo os pedaços ficam sempre encostados.
// Fora daqui, porque a exportação não aplica: transições, pontos de animação, volume por faixa e faixas de áudio extras.
const M2 = (() => { // regras puras (teste-linha2.js)
  const MIN = 0.2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), len = (c) => (c.b - c.a) / c.vel;
  const inis = (cs) => { let s = 0; return cs.map((c) => { const i = s; s += len(c); return i; }); };
  const total = (cs) => cs.reduce((s, c) => s + len(c), 0);
  function corta(cs, T, min = MIN) { const I = inis(cs); return cs.flatMap((c, i) => { if (T - I[i] < min || I[i] + len(c) - T < min) return [c]; const t = c.a + (T - I[i]) * c.vel; return [{ ...c, b: t }, { ...c, a: t }]; }); }
  function tiraVideo(cs, a, b) { cs = corta(corta(cs, a, 0.001), b, 0.001); const I = inis(cs); return cs.filter((c, i) => !(I[i] >= a - 0.002 && I[i] + len(c) <= b + 0.002)); }
  function tira(d, a, b) { // fecha o espaço em tudo: vídeo, camadas e marcadores
    const p = (t) => (t <= a ? t : t < b ? a : t - (b - a));
    return { clips: tiraVideo(d.clips, a, b), camadas: d.camadas.map((c) => ({ ...c, T0: p(c.T0), T1: p(c.T1) })).filter((c) => c.T1 - c.T0 > 0.05), marcas: d.marcas.filter((m) => m.t <= a || m.t >= b).map((m) => ({ ...m, t: p(m.t) })) };
  }
  function insere(cs, novos, T) { cs = corta(cs, T, 0.1); const I = inis(cs); let j = I.findIndex((s, i) => s + len(cs[i]) / 2 > T); if (j < 0) j = cs.length; return { clips: [...cs.slice(0, j), ...novos, ...cs.slice(j)], j }; }
  function move(cs, idx, T, copia) { // o grupo vai, na ordem, para antes do primeiro pedaço (de fora) que tem o meio depois de T
    const I = inis(cs), g = idx.map((i) => cs[i]), fora = cs.map((c, i) => i).filter((i) => copia || !idx.includes(i));
    let k = fora.findIndex((i) => I[i] + len(cs[i]) / 2 > T); if (k < 0) k = fora.length; const r = fora.map((i) => cs[i]);
    return { clips: [...r.slice(0, k), ...g.map((c) => ({ ...c })), ...r.slice(k)], j: k, guia: k < fora.length ? I[fora[k]] : total(cs) };
  }
  const troca = (cs, i, x) => cs.map((c, k) => (k === i ? { ...c, ...x } : c));
  const apara = (cs, i, lado, d, dur) => { const c = cs[i]; return troca(cs, i, lado === "l" ? { a: lim(c.a + d * c.vel, 0, c.b - MIN * c.vel) } : { b: lim(c.b + d * c.vel, c.a + MIN * c.vel, dur(c.f)) }); };
  function rola(cs, i, d, dur) { // corte entre i e i+1: um ganha o que o outro perde; o total não muda
    const p = cs[i], q = cs[i + 1]; if (!q) return cs;
    d = lim(d, Math.max(MIN - len(p), -q.a / q.vel), Math.min(len(q) - MIN, (dur(p.f) - p.b) / p.vel));
    return troca(troca(cs, i, { b: p.b + d * p.vel }), i + 1, { a: q.a + d * q.vel });
  }
  const estica = (cs, i, novo) => troca(cs, i, { vel: lim(Math.round(((cs[i].b - cs[i].a) / Math.max(0.05, novo)) * 20) / 20, 0.25, 4) });
  const escorrega = (cs, i, d, dur) => { const c = cs[i], x = lim(-d * c.vel, -c.a, dur(c.f) - c.b); return troca(cs, i, { a: c.a + x, b: c.b + x }); };
  // faixa de cada camada: a de cima cobre a de baixo, na mesma ordem em que a exportação desenha
  const faixas = (cam) => { const f = []; cam.forEach((c, i) => { f[i] = cam.reduce((m, o, k) => (k < i && o.T0 < c.T1 - 1e-3 && o.T1 > c.T0 + 1e-3 ? Math.max(m, f[k] + 1) : m), 0); }); return f; };
  return { MIN, lim, len, inis, total, corta, tiraVideo, tira, insere, move, apara, rola, estica, escorrega, faixas };
})();
if (typeof module !== "undefined") module.exports = M2;
else (() => {
  const { lim, len, inis, total } = M2, tl = $("#tl"), raiz = $("#t2"), D = {
    sel: "M5 3l14 8-6 2-3 6z", trk: "M3 12h12M11 7l5 5-5 5M20 5v14", rol: "M12 4v16M8 8l-4 4 4 4M16 8l4 4-4 4", vel: "M4 6h16v12H4zM8 15l3-6 2 4 3-4", lam: "M12 3v18M7 7l5 5 5-5M7 17l5-5 5 5", esc: "M3 6h18v12H3zM10 9.5L7.5 12l2.5 2.5M14 9.5l2.5 2.5-2.5 2.5", txt: "M5 6V4h14v2M12 4v16M9 20h6",
    play: "M7 4l12 8-12 8z", pausa: "M7 4v16M17 4v16", div: "M12 3v18M3 8h6v8H3zM15 8h6v8h-6z", q: "M5 4v16M9 8h12v8H9M9 12h6", w: "M19 4v16M15 8H3v8h12M15 12H9", cop: "M8 8h12v12H8zM4 16V4h12", col: "M8 4h8v4H8zM16 6h3v14H5V6h3M12 11v6M9 14l3 3 3-3", del: "M5 7h14M9 7V4h6v3M7 7l1 13h8l1-13", un: "M4 9h11a5 5 0 010 10H9M8 5L4 9l4 4", re: "M20 9H9a5 5 0 000 10h6M16 5l4 4-4 4",
    ima: "M6 4v8a6 6 0 0012 0V4M6 8h4M14 8h4M10 4v8a2 2 0 004 0V4", mar: "M6 4h12v10l-6 6-6-6z", cad: "M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 017 0v3", cadA: "M6 11h12v9H6zM8.5 11V7a3.5 3.5 0 016.7-1.4" };
  const sv = (d, n = 15) => `<svg width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="${d}"/></svg>`;
  const FERR = [["sel", "Selecionar, mover e aparar (V)"], ["trk", "Selecionar tudo à frente (A)"], ["rol", "Mover o ponto de corte (N)"], ["vel", "Esticar a velocidade (R)"], ["lam", "Lâmina (C)"], ["esc", "Escorregar o conteúdo (Y)"], ["txt", "Texto (T)"]];
  let ferr = "sel", sel = new Set(), ima = true, zoom = 1, alt = 1, ent = null, sai = null, mem = null, drag = null, caixa = null, guia = null, ult = "", novoId = Date.now();
  const trava = new Set(), ligada = () => tl.classList.contains("nova") && !!tl.offsetParent;
  const dados = () => { const d = TL.dados(); return { clips: d.clips, camadas: d.camadas, marcas: d.marcas, fontes: d.fontes }; };
  const dur = (f) => TL.dados().fontes[f].dur, vista_ = () => drag?.D || Math.max(5, TL.total() * 1.04), pc = (t) => (t / vista_()) * 100 + "%";
  const tcF = (t) => { const q = Math.round(t * 30), p = (x) => String(x).padStart(2, "0"); return `${p(Math.floor(q / 108000))}:${p(Math.floor(q / 1800) % 60)}:${p(Math.floor(q / 30) % 60)}:${p(q % 30)}`; };
  let avT = 0; const avisa = (t) => { $("#t2Msg").textContent = t; clearTimeout(avT); avT = setTimeout(() => ($("#t2Msg").textContent = ""), 4000); };
  // seleção: "v3" = pedaço 3 do vídeo; "c<id>" = camada
  const vs = (S = sel) => [...S].filter((k) => k[0] === "v").map((k) => +k.slice(1)).sort((a, b) => a - b), cs = (S = sel) => [...S].filter((k) => k[0] === "c").map((k) => +k.slice(1));
  function escolhe(S) { sel = S; const c = cs(), i = c.length === 1 && S.size === 1 ? dados().camadas.findIndex((x) => x.id === c[0]) : -1; TL.selecionarCam(i); if (i >= 0 && document.body.dataset.v === "rapida") document.querySelector(".tabs [data-tab=camadas]")?.click(); desenha(); }
  function faz(novo, T, S = new Set()) { TL.guardar(); sel = S; TL.por({ ...dados(), ...novo }, T); }
  const alvo = () => { if (sel.size) return sel; if (trava.has("V1")) return new Set(); const d = dados(), T = TL.agora(), I = inis(d.clips); const i = d.clips.findIndex((c, k) => T >= I[k] - 1e-6 && T < I[k] + len(c)); return new Set(i >= 0 ? ["v" + i] : []); };

  // ---------- comandos ----------
  function divide(T = TL.agora(), S = sel) {
    const d = dados(), so = cs(S); let mudou = false;
    const camadas = d.camadas.flatMap((c) => { if (!so.includes(c.id) || T - c.T0 < 0.2 || c.T1 - T < 0.2) return [c]; if (c.tipo === "video") { avisa("Vídeo por cima não divide: ele sempre começa do início."); return [c]; } mudou = true; return [{ ...c, T1: T }, { ...c, id: ++novoId, T0: T, arq: undefined, chave: undefined }]; });
    const clips = trava.has("V1") || (so.length && !vs(S).length) ? d.clips : M2.corta(d.clips, T); if (clips.length !== d.clips.length) mudou = true;
    if (!mudou) return avisa("Muito perto de um corte: mova o cursor um pouco.");
    const i = clips.length !== d.clips.length ? inis(clips).findIndex((s) => Math.abs(s - T) < 0.01) : -1;
    faz({ clips, camadas }, T, new Set(i >= 0 ? ["v" + i] : []));
  }
  function apaga() {
    if (!sel.size && ent != null && sai != null && sai > ent) { if (trava.has("V1") || trava.has("CAM")) return avisa("Destrave as faixas para tirar o trecho."); const n = M2.tira(dados(), ent, sai), t = ent; if (!n.clips.length) return avisa("Precisa sobrar pelo menos um pedaço."); ent = sai = null; return faz(n, t); }
    const S = alvo(), d = dados(), v = vs(S), c = cs(S); if (!S.size) return;
    const clips = d.clips.filter((_, i) => !v.includes(i)); if (!clips.length) return avisa("Precisa sobrar pelo menos um pedaço.");
    faz({ clips, camadas: d.camadas.filter((x) => !c.includes(x.id)) }, v.length ? inis(d.clips)[v[0]] : TL.agora());
  }
  function borda(lado) {
    const S = alvo(), T = TL.agora(), d = dados(), I = inis(d.clips); let clips = d.clips, t = T, ok = false;
    const i = vs(S).find((k) => T > I[k] + M2.MIN && T < I[k] + len(clips[k]) - M2.MIN);
    if (i != null) { ok = true; clips = M2.apara(clips, i, lado, lado === "l" ? T - I[i] : T - I[i] - len(clips[i]), dur); if (lado === "l") t = I[i]; else t = T - 0.04; }
    const camadas = d.camadas.map((c) => (cs(S).includes(c.id) && T > c.T0 + M2.MIN && T < c.T1 - M2.MIN ? ((ok = true), lado === "l" ? { ...c, T0: T } : { ...c, T1: T }) : c));
    if (ok) faz({ clips, camadas }, t, sel); else avisa("O cursor precisa estar dentro do pedaço.");
  }
  function copia() { const S = alvo(), d = dados(), c = d.camadas.filter((x) => cs(S).includes(x.id)); if (!S.size) return; const t0 = Math.min(...c.map((x) => x.T0)); mem = { clips: vs(S).map((i) => ({ ...d.clips[i] })), camadas: c.map((x) => ({ ...x, T0: x.T0 - t0, T1: x.T1 - t0 })) }; avisa("Copiado."); return true; }
  function cola(porCima) { // , ou Ctrl+V empurra; . grava por cima
    if (!mem) return avisa("Copie um pedaço antes (Ctrl C)."); if (trava.has("V1") && mem.clips.length) return avisa("A faixa de vídeo está travada.");
    const d = dados(), T = TL.agora(), n = total(mem.clips); let clips = d.clips, S = new Set(), camadas = d.camadas;
    if (mem.clips.length) {
      if (mem.clips.some((c) => !d.fontes[c.f])) return avisa("O vídeo copiado não está mais no projeto.");
      if (porCima) clips = M2.tiraVideo(clips, T, T + n);
      const r = M2.insere(clips, mem.clips.map((c) => ({ ...c })), T); clips = r.clips; S = new Set(mem.clips.map((_, k) => "v" + (r.j + k)));
    }
    const fim = total(clips), novas = mem.camadas.map((c) => ({ ...c, id: ++novoId, arq: undefined, chave: undefined, T0: T + c.T0, T1: Math.min(fim, T + c.T1) })).filter((c) => c.T1 - c.T0 > 0.1);
    novas.forEach((c) => S.add("c" + c.id)); faz({ clips, camadas: [...camadas, ...novas] }, n ? Math.min(fim - 0.04, T + n) : T, S);
  }
  const pula = (d) => { const x = dados(), T = TL.agora(), p = [...new Set([...inis(x.clips), TL.total(), ...x.marcas.map((m) => m.t), ...x.camadas.flatMap((c) => [c.T0, c.T1])])].sort((a, b) => a - b), q = d > 0 ? p.find((k) => k > T + 0.02) : p.reverse().find((k) => k < T - 0.02); if (q != null) TL.ir(q); };
  const clica = (id) => $(id).onclick(), poeZoom = (z, cx) => { const r = $("#t2Rolo"), t = cx ?? lim((TL.agora() / vista_()) * r.scrollWidth - r.scrollLeft, 0, r.clientWidth), f = (r.scrollLeft + t) / r.scrollWidth; zoom = lim(z, 1, 40); desenha(); r.scrollLeft = f * r.scrollWidth - t; };
  const ACOES = [["div", "Dividir no cursor (Ctrl K)", () => divide()], ["q", "Tirar antes do cursor (Q)", () => borda("l")], ["w", "Tirar depois do cursor (W)", () => borda("r")], ["cop", "Copiar (Ctrl C)", copia], ["col", "Colar no cursor (Ctrl V)", () => cola()], ["del", "Apagar e fechar o espaço (Delete)", apaga], ["un", "Desfazer (Ctrl Z)", () => { sel = new Set(); clica("#tlUndo"); }], ["re", "Refazer (Ctrl Shift Z)", () => { sel = new Set(); clica("#tlRedo"); }]];
  const ferramenta = (f) => { ferr = f; desenha(); };

  // ---------- desenho ----------
  raiz.innerHTML = `<div class="t2F" role="group" aria-label="Ferramentas">${FERR.map(([id, n]) => `<button type="button" data-f="${id}" title="${n}" aria-label="${n}">${sv(D[id])}</button>`).join("")}</div>
  <div class="t2C"><div class="t2B"><button type="button" id="t2Play" title="Tocar e pausar (espaço)" aria-label="Tocar e pausar">${sv(D.play)}</button><span id="t2Info"></span><span id="t2Msg" role="status"></span><span class="flex"></span><select id="t2Vel" aria-label="Velocidade do pedaço" title="Velocidade do pedaço">${$("#tlVel").innerHTML}</select>${ACOES.map(([id, n], i) => `<button type="button" data-a="${i}" title="${n}" aria-label="${n}">${sv(D[id], 14)}</button>`).join("")}</div>
  <div class="t2M"><div class="t2H"><div class="t2T"><b id="t2Tc"></b><div><button type="button" id="t2Ima" title="Ímã (S)" aria-label="Ímã">${sv(D.ima, 13)}</button><button type="button" id="t2Mar" title="Marcador (M)" aria-label="Marcador">${sv(D.mar, 13)}</button></div></div><div id="t2Nomes"></div></div>
  <div class="t2R" id="t2Rolo"><div id="t2Z"><div class="t2Reg" id="t2Reg"></div><div id="t2Lanes"></div><div id="t2Cur" aria-hidden="true"><svg width="11" height="14" viewBox="0 0 11 14"><path d="M0 0h11v8l-5.5 6L0 8z" fill="#ffd318"/></svg></div><i id="t2Guia" hidden></i><i id="t2Cx" hidden></i></div></div></div>
  <div class="t2P"><div><button type="button" data-alt="-1" title="Faixas mais baixas" aria-label="Faixas mais baixas">−</button><button type="button" data-alt="1" title="Faixas mais altas" aria-label="Faixas mais altas">+</button></div><div id="t2Barra" title="Arraste para rolar, puxe as pontas para dar zoom"><div data-b="m"><i data-b="l"></i><i data-b="r"></i></div></div></div></div>`;
  function bloco(k, cls, a, b, nome, dentro = "", alcas = true) { return `<div class="t2c ${cls}${sel.has(k) ? " on" : ""}" ${k ? `data-c="${k}"` : ""} style="left:${pc(a)};width:${pc(b - a)}" title="${esc(nome)}">${dentro}<span>${esc(nome)}</span>${alcas ? '<i data-h="l"></i><i data-h="r"></i>' : ""}</div>`; }
  function desenha() {
    if (!ligada()) return;
    const d = dados(), T = TL.total(), V = vista_(), larg = $("#t2Rolo").clientWidth * zoom, I = inis(d.clips), varios = d.fontes.length > 1;
    sel = new Set([...sel].filter((k) => (k[0] === "v" ? d.clips[+k.slice(1)] : d.camadas.some((c) => "c" + c.id === k))));
    raiz.toggleAttribute("inert", !T); raiz.classList.toggle("vazio", !T); $("#t2Z").style.width = zoom * 100 + "%"; raiz.dataset.f = ferr;
    raiz.querySelectorAll("[data-f]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.f === ferr)); $("#t2Ima").setAttribute("aria-pressed", ima);
    $("#t2Info").textContent = T ? `${d.clips.length} pedaço${d.clips.length > 1 ? "s" : ""} · ${tcF(T)}` : "Abra um vídeo para começar";
    const passo = [0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600].find((p) => (p / V) * larg > 92) || 1200;
    $("#t2Reg").style.backgroundSize = `${(passo / 10 / V) * 100}% 5px`;
    $("#t2Reg").innerHTML = (ent != null || sai != null ? `<u class="io" style="left:${pc(ent ?? 0)};width:${pc(Math.max(0, (sai ?? T) - (ent ?? 0)))}"></u>` : "") + Array.from({ length: Math.floor(V / passo) + 1 }, (_, i) => `<span style="left:${pc(i * passo)}">${tcF(i * passo)}</span>`).join("") + d.marcas.map((m) => `<svg style="left:${pc(m.t)}" width="8" height="12" viewBox="0 0 8 12" role="img" aria-label="Marcador"><title>${esc(m.texto || "Marcador")}</title><path d="M0 0h8v8L4 12 0 8z" fill="#5fb053"/></svg>`).join("");
    const fx = M2.faixas(d.camadas), nf = Math.max(1, ...fx.map((x) => x + 1)), hs = { cam: 24 * alt, v: 62 * alt, a: 38 * alt }, tj = TL.G.tarja?.(), L = [];
    L.push({ id: "TJ", cod: "T", nome: "Tarja", h: 20, cls: "soR", html: tj && T ? bloco("", "tj", tj.a, tj.b == null ? T : Math.min(T, tj.b), tj.rotulo, "", false) : "" });
    L.push({ id: "LG", cod: "L", nome: "Legenda", h: 20, cls: "soR", html: T ? bloco("", "lg", 0, T, $("#comLeg").checked ? "Automática, feita depois dos cortes" : "Sem legenda", "", false) : "" });
    for (let f = nf - 1; f >= 0; f--) L.push({ id: "CAM", cod: "V" + (f + 2), nome: nf > 1 ? `Camadas ${f + 1}` : "Camadas", h: hs.cam, cls: "", html: d.camadas.map((c, i) => (fx[i] === f ? bloco("c" + c.id, "cm", c.T0, c.T1, c.tipo === "texto" ? c.texto || "Texto" : c.nome || "Imagem") : "")).join("") });
    const hq = hs.v - 18, wq = hq * 72 / 128, nomeC = (c) => (varios || c.vel !== 1 ? [varios && d.fontes[c.f].nome, c.vel !== 1 && String(c.vel).replace(".", ",") + "×"].filter(Boolean).join(" · ") : d.fontes[c.f].nome);
    L.push({ id: "V1", cod: "V1", nome: "Vídeo", h: hs.v, cls: "", html: d.clips.map((c, i) => { // miniaturas: quadros reais da tira do TL
      const F = d.fontes[c.f], px = (len(c) / V) * larg, n = Math.min(80, Math.ceil(px / wq)); let q = "";
      for (let k = 0; k < n; k++) { const t = c.a + ((k + 0.5) / n) * (c.b - c.a); q += `<u style="background-image:var(--f${c.f});background-position-x:${-Math.min(F.quadros - 1, Math.floor((t / F.dur) * F.quadros)) * wq}px"></u>`; }
      return bloco("v" + i, "vd", I[i], I[i] + len(c), nomeC(c), `<em>${q}</em>`); }).join("") });
    L.push({ id: "V1", cod: "A1", nome: "Áudio do vídeo", h: hs.a, cls: "", html: d.clips.map((c, i) => { const F = d.fontes[c.f], k = c.b - c.a, sobra = F.dur - k; return bloco("v" + i, "ad", I[i], I[i] + len(c), nomeC(c), `<s style="--o:var(--w${c.f},linear-gradient(#0000,#0000));-webkit-mask-size:${(F.dur / k) * 100}% 100%;mask-size:${(F.dur / k) * 100}% 100%;-webkit-mask-position:${sobra > 0.01 ? (c.a / sobra) * 100 : 0}% 0;mask-position:${sobra > 0.01 ? (c.a / sobra) * 100 : 0}% 0"></s>`); }).join("") });
    $("#t2Nomes").innerHTML = L.map((r) => `<div class="${r.cls}" style="height:${r.h}px">${r.id.length > 2 || r.id === "V1" ? `<button type="button" data-tr="${r.id}" aria-pressed="${trava.has(r.id)}" title="${trava.has(r.id) ? "Destravar" : "Travar"} ${r.nome}" aria-label="${trava.has(r.id) ? "Destravar" : "Travar"} ${r.nome}">${sv(trava.has(r.id) ? D.cad : D.cadA, 11)}</button>` : "<i></i>"}<b>${r.cod}</b><span>${r.nome}</span></div>`).join("");
    $("#t2Lanes").innerHTML = L.map((r) => `<div class="t2L ${r.cls}${trava.has(r.id) ? " tr" : ""}" style="height:${r.h}px">${r.html}</div>`).join("");
    $("#t2Lanes").style.setProperty("--wq", wq + "px"); const v = vs()[0]; if (document.activeElement !== $("#t2Vel")) { const x = v != null ? d.clips[v].vel : 1; $("#t2Vel").value = String(x); }
    $("#t2Vel").disabled = v == null; $("#t2Guia").hidden = guia == null; if (guia != null) $("#t2Guia").style.left = pc(guia);
    $("#t2Cx").hidden = !caixa; if (caixa) Object.assign($("#t2Cx").style, { left: caixa[0] + "px", top: caixa[1] + "px", width: caixa[2] + "px", height: caixa[3] + "px" });
    cursor(); barra();
  }
  function cursor() {
    if (!ligada()) return; const T = TL.agora(), r = $("#t2Rolo"), x = (T / vista_()) * r.scrollWidth; $("#t2Cur").style.left = pc(T); $("#t2Tc").textContent = tcF(T);
    const p = $("#pvVid").paused; if (String(p) !== ult) { ult = String(p); $("#t2Play").innerHTML = sv(p ? D.play : D.pausa); }
    if (!p && (x > r.scrollLeft + r.clientWidth * 0.95 || x < r.scrollLeft)) r.scrollLeft = x - r.clientWidth * 0.1;
  }
  function barra() { const r = $("#t2Rolo"), m = $("#t2Barra [data-b=m]"); m.style.left = (r.scrollLeft / r.scrollWidth) * 100 + "%"; m.style.width = Math.max(3, (r.clientWidth / r.scrollWidth) * 100) + "%"; }

  // ---------- mouse ----------
  const Z = $("#t2Z"), tempo = (x) => { const r = Z.getBoundingClientRect(); return ((x - r.left) / r.width) * vista_(); };
  function gruda(t, fora = new Set(), pontos = true) { // ímã: cursor, começo, fim, marcadores, cortes e camadas
    if (!ima) return [t, null]; const d = drag?.d0 || dados(), I = inis(d.clips); let m = (8 / Z.clientWidth) * vista_(), r = [t, null];
    for (const p of [TL.agora(), 0, total(d.clips), ...d.marcas.map((x) => x.t), ...(pontos ? I : []), ...d.camadas.filter((c) => !fora.has("c" + c.id)).flatMap((c) => [c.T0, c.T1])]) if (Math.abs(p - t) < m) { m = Math.abs(p - t); r = [p, p]; }
    return r;
  }
  const copiaD = () => JSON.parse(JSON.stringify(dados()));
  Z.addEventListener("pointerdown", (e) => {
    if (e.button || !TL.total()) return; e.preventDefault(); document.activeElement?.blur?.(); $("#pvVid").pause(); Z.setPointerCapture(e.pointerId);
    const t = lim(tempo(e.clientX), 0, TL.total()), el = e.target.closest("[data-c]"), base = { D: vista_(), x: e.clientX, y: e.clientY, t };
    if (e.target.closest("#t2Reg")) { drag = { ...base, m: "cab" }; return TL.ir(t); }
    if (ferr === "txt") { ferr = "sel"; TL.ir(t); $("#cmTexto").onclick(); const c = TL.camadas().at(-1); if (c) sel = new Set(["c" + c.id]); return desenha(); }
    if (!el) { drag = { ...base, m: "caixa", antes: e.shiftKey ? new Set(sel) : new Set() }; return escolhe(drag.antes); }
    const k = el.dataset.c, v = k[0] === "v"; if (trava.has(v ? "V1" : "CAM")) return avisa("Faixa travada.");
    if (ferr === "lam") { const [p] = gruda(t, new Set(), false); return divide(p, new Set([k])); }
    const h = ferr === "trk" ? null : e.target.dataset.h, d0 = copiaD(), I = inis(d0.clips);
    if (ferr === "trk") { const de = v ? I[+k.slice(1)] : d0.camadas.find((c) => "c" + c.id === k).T0; escolhe(new Set([...(trava.has("V1") ? [] : d0.clips.map((_, i) => "v" + i).filter((_, i) => I[i] >= de - 1e-6)), ...(trava.has("CAM") ? [] : d0.camadas.filter((c) => c.T0 >= de - 1e-6).map((c) => "c" + c.id))])); }
    else if (e.shiftKey) { const S = new Set(sel); if (S.has(k)) S.delete(k); else S.add(k); escolhe(S); if (!S.has(k)) return; }
    else if (!sel.has(k) || h) escolhe(new Set([k]));
    drag = { ...base, m: h || (ferr === "esc" ? "esc" : "mov"), k, v, i: v ? +k.slice(1) : d0.camadas.findIndex((c) => "c" + c.id === k), d0, I, S: new Set(sel), copia: e.altKey };
  });
  Z.addEventListener("pointermove", (e) => {
    const g = drag; if (!g) return; const r = $("#t2Rolo").getBoundingClientRect();
    if (zoom > 1 && g.m !== "caixa") $("#t2Rolo").scrollLeft += e.clientX > r.right - 24 ? 14 : e.clientX < r.left + 24 ? -14 : 0;
    const t = tempo(e.clientX); if (g.m === "cab") return TL.ir(gruda(lim(t, 0, TL.total()))[0]);
    if (!g.mexeu && Math.hypot(e.clientX - g.x, e.clientY - g.y) < 4) return;
    if (g.m === "caixa") {
      g.mexeu = true; const z = Z.getBoundingClientRect(), a = [Math.min(g.x, e.clientX), Math.min(g.y, e.clientY), Math.max(g.x, e.clientX), Math.max(g.y, e.clientY)]; caixa = [a[0] - z.left, a[1] - z.top, a[2] - a[0], a[3] - a[1]];
      sel = new Set(g.antes); Z.querySelectorAll("[data-c]").forEach((x) => { const b = x.getBoundingClientRect(); if (!trava.has(x.dataset.c[0] === "v" ? "V1" : "CAM") && b.left < a[2] && b.right > a[0] && b.top < a[3] && b.bottom > a[1]) sel.add(x.dataset.c); }); return desenha();
    }
    const { d0, i, I } = g, c = g.v ? d0.clips[i] : d0.camadas[i]; let d = t - g.t, novo = null, T = null; guia = null;
    if (g.v && g.m === "mov") { // muda de lugar só ao soltar; a guia mostra onde entra
      g.mexeu = true; g.r = M2.move(d0.clips, vs(g.S), t, g.copia); guia = g.r.guia; desenha();
      const f = (e.clientX - g.x); for (const k of g.S) if (k[0] === "v") Z.querySelectorAll(`[data-c="${k}"]`).forEach((x) => { x.style.transform = `translateX(${f}px)`; x.classList.add("arr"); }); return;
    }
    if (!g.mexeu) { g.mexeu = true; TL.guardar(); }
    if (g.v) {
      const fim = I[i] + len(c); if (g.m === "r" || g.m === "l") { const b = g.m === "r" ? fim : I[i], [p, q] = gruda(b + d, new Set(), false); d = p - b; if (g.m === "r" || ferr === "rol") guia = q; }
      if (g.m === "esc") novo = M2.escorrega(d0.clips, i, d, dur);
      else if (ferr === "rol") { const k = g.m === "r" ? i : i - 1; if (k < 0 || k >= d0.clips.length - 1) return avisa("Este lado não tem corte vizinho."); novo = M2.rola(d0.clips, k, d, dur); T = inis(novo)[k + 1]; }
      else if (ferr === "vel") { novo = M2.estica(d0.clips, i, len(c) + (g.m === "r" ? d : -d)); T = I[i]; }
      else { novo = M2.apara(d0.clips, i, g.m, d, dur); T = g.m === "l" ? I[i] : I[i] + len(novo[i]) - 0.04; }
      sel = new Set(["v" + i]); return TL.por({ ...d0, clips: novo }, T ?? I[i]);
    }
    const Tt = total(d0.clips);
    if (g.m === "l" || g.m === "r" ) { const b = g.m === "l" ? c.T0 : c.T1, [p, q] = gruda(b + d, g.S); guia = q; novo = d0.camadas.map((x) => (x.id === c.id ? (g.m === "l" ? { ...x, T0: lim(p, 0, c.T1 - M2.MIN) } : { ...x, T1: lim(p, c.T0 + M2.MIN, Tt) }) : x)); }
    else {
      if (g.m === "esc") return; const G = d0.camadas.filter((x) => g.S.has("c" + x.id)), [a, qa] = gruda(c.T0 + d, g.S), [b, qb] = gruda(c.T1 + d, g.S);
      if (qa != null) { d = a - c.T0; guia = qa; } else if (qb != null) { d = b - c.T1; guia = qb; }
      d = lim(d, -Math.min(...G.map((x) => x.T0)), Tt - Math.max(...G.map((x) => x.T1))); g.ids = g.ids || new Map(G.map((x) => [x.id, ++novoId]));
      const anda = (x) => ({ ...x, T0: x.T0 + d, T1: x.T1 + d });
      novo = g.copia ? [...d0.camadas, ...G.map((x) => ({ ...anda(x), id: g.ids.get(x.id), arq: undefined, chave: undefined }))] : d0.camadas.map((x) => (g.S.has("c" + x.id) ? anda(x) : x));
      if (g.copia) sel = new Set([...g.ids.values()].map((n) => "c" + n));
    }
    TL.por({ ...d0, camadas: novo }, novo.find((x) => x.id === c.id).T0 + 0.01);
  });
  const solta = (e) => {
    const g = drag; if (!g) return; drag = null; guia = caixa = null;
    if (g.v && g.m === "mov" && g.r && e.type === "pointerup" && JSON.stringify(g.r.clips) !== JSON.stringify(g.d0.clips)) { const n = vs(g.S).length; return faz({ clips: g.r.clips }, inis(g.r.clips)[g.r.j], new Set(Array.from({ length: n }, (_, k) => "v" + (g.r.j + k)))); }
    if (g.m !== "cab" && g.m !== "caixa" && !g.mexeu && !e.shiftKey && ferr === "sel" && g.S.size > 1) return escolhe(new Set([g.k])); // clique num do grupo: fica só ele
    desenha();
  };
  Z.addEventListener("pointerup", solta); Z.addEventListener("pointercancel", solta);
  $("#t2Rolo").addEventListener("scroll", barra);
  $("#t2Rolo").addEventListener("wheel", (e) => { if (!e.ctrlKey && !e.altKey) return; e.preventDefault(); poeZoom(zoom * Math.exp(-e.deltaY * 0.01), e.clientX - $("#t2Rolo").getBoundingClientRect().left); }, { passive: false });
  let br = null; const B = $("#t2Barra");
  B.addEventListener("pointerdown", (e) => { const b = e.target.dataset.b; if (!b) return; B.setPointerCapture(e.pointerId); br = { b, x: e.clientX, s: $("#t2Rolo").scrollLeft, f: 1 / zoom }; });
  B.addEventListener("pointermove", (e) => { if (!br) return; const r = $("#t2Rolo"), d = (e.clientX - br.x) / B.clientWidth; if (br.b === "m") r.scrollLeft = br.s + d * r.scrollWidth; else poeZoom(1 / lim(br.f + (br.b === "r" ? d : -d), 0.025, 1)); });
  for (const ev of ["pointerup", "pointercancel"]) B.addEventListener(ev, () => (br = null));
  raiz.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return; b.blur(); // o espaço continua tocando/pausando
    if (b.dataset.f) ferramenta(b.dataset.f); else if (b.dataset.a) ACOES[+b.dataset.a][2]();
    else if (b.dataset.tr) { const k = b.dataset.tr; trava.has(k) ? trava.delete(k) : trava.add(k); escolhe(new Set([...sel].filter((x) => x[0] !== (k === "V1" ? "v" : "c")))); }
    else if (b.dataset.alt) { alt = lim(alt + b.dataset.alt * 0.25, 0.75, 2); desenha(); }
    else if (b.id === "t2Play") clica("#tlPlay"); else if (b.id === "t2Ima") { ima = !ima; desenha(); } else if (b.id === "t2Mar") clica("#tlMarca");
  });
  $("#t2Vel").onchange = (e) => { const S = vs(), d = dados(); if (S.length) faz({ clips: d.clips.map((c, i) => (S.includes(i) ? { ...c, vel: +e.target.value } : c)) }, inis(d.clips)[S[0]], new Set(sel)); e.target.blur(); };

  // ---------- teclado ----------
  document.addEventListener("keydown", (e) => {
    if (!ligada() || !TL.total() || e.altKey || (e.repeat && e.key === " ") || e.target.closest("input:not([type=range]),textarea,select,[contenteditable]")) return;
    const k = e.key.toLowerCase(), v = $("#pvVid"), cmd = e.ctrlKey || e.metaKey, T = TL.agora();
    if (cmd && k === "c" && String(getSelection())) return; // texto selecionado na página: copia o texto
    const f = cmd ? { z: ACOES[e.shiftKey ? 7 : 6][2], y: ACOES[7][2], k: () => divide(), c: copia, x: () => copia() && apaga(), v: () => cola(), a: () => { const d = dados(); escolhe(new Set([...(trava.has("V1") ? [] : d.clips.map((_, i) => "v" + i)), ...(trava.has("CAM") ? [] : d.camadas.map((c) => "c" + c.id))])); } }[k]
      : { v: () => ferramenta("sel"), a: () => ferramenta("trk"), n: () => ferramenta("rol"), r: () => ferramenta("vel"), c: () => ferramenta("lam"), y: () => ferramenta("esc"), t: () => ferramenta("txt"),
          q: () => borda("l"), w: () => borda("r"), i: () => { ent = T; if (sai != null && sai <= T) sai = null; sel = new Set(); desenha(); }, o: () => { sai = T; if (ent != null && ent >= T) ent = null; sel = new Set(); desenha(); }, ",": () => cola(), ".": () => cola(true),
          delete: apaga, backspace: apaga, s: () => { ima = !ima; desenha(); }, m: () => clica("#tlMarca"), " ": () => clica("#tlPlay"), k: () => v.pause(), l: () => v.paused && clica("#tlPlay"), j: () => TL.ir(T - 2),
          arrowleft: () => TL.ir(T - (e.shiftKey ? 1 : 1 / 30)), arrowright: () => TL.ir(T + (e.shiftKey ? 1 : 1 / 30)), arrowup: () => pula(-1), arrowdown: () => pula(1), home: () => TL.ir(0), end: () => TL.ir(TL.total() - 0.04), "+": () => poeZoom(zoom * 1.5), "=": () => poeZoom(zoom * 1.5), "-": () => poeZoom(zoom / 1.5), escape: () => { ent = sai = null; ferr = "sel"; escolhe(new Set()); } }[k];
    if (f) { e.preventDefault(); f(); }
  });

  // ---------- aba ao lado da atual ----------
  const largo = matchMedia("(min-width:821px)"), guardada = () => { try { return localStorage.getItem("goatTL2") === "1"; } catch { return false; } };
  let ajuste = false; // "Ajustar na linha do tempo" de um pedido abre sempre na nova, sem mudar a aba que a pessoa usa nas edições
  function aba(nova) { tl.classList.toggle("nova", nova && largo.matches); for (const b of $("#tlAbas").children) b.setAttribute("aria-pressed", (b.dataset.tl === "2") === tl.classList.contains("nova")); if (nova) desenha(); else TL.redesenha(); }
  $("#tlAbas").addEventListener("click", (e) => { const b = e.target.closest("[data-tl]"); if (!b) return; const nova = b.dataset.tl === "2"; if (!ajuste) try { localStorage.setItem("goatTL2", nova ? "1" : ""); } catch { /* sem armazenamento: vale só agora */ } aba(nova); });
  Object.assign(TL.G, { linha2: desenha, agulha2: cursor, ajuste: (on) => { ajuste = on; aba(on || guardada()); } });
  largo.addEventListener("change", () => aba(ajuste || guardada())); new ResizeObserver(desenha).observe($("#t2Rolo"));
  aba(guardada());
})();
