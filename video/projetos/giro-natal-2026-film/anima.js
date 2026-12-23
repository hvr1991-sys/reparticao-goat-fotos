// Movimento do Giro GOAT. Gramática da referência: a câmera nunca para; cada frase troca com borrão vertical; letras entram
// uma a uma saindo do desfoque; cartões vêm da lateral; o rabisco se desenha em volta da palavra.
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const ft = (s, a, b, t) => tl.fromTo(s, a, { ...b, immediateRender: false }, t);
const borrao = (t, f, ida = 0.14, volta = 0.22) => {
  tl.set("#mundo", { filter: "url(#borrao)" }, t - ida);
  ft("#fb", { attr: { stdDeviation: "0 0" } }, { attr: { stdDeviation: f }, duration: ida, ease: "power2.in" }, t - ida);
  ft("#fb", { attr: { stdDeviation: f } }, { attr: { stdDeviation: "0 0" }, duration: volta, ease: "power2.out" }, t);
  tl.set("#mundo", { filter: "none" }, t + volta);
};
const letras = (sel, t, passo = 0.035) => ft(sel + " i", { opacity: 0, y: 46, filter: "blur(16px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.32, stagger: passo, ease: "power3.out" }, t);
const risca = (sel, t, d) => ft(sel, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut" }, t);

// ---- vinheta: quatro atletas em cortes secos com GIRO atrás; depois tudo gira e trava no logo
VQ.forEach(([h], k) => {
  const t = k * CQ, s = HR[h].s, d = k ? 1 : -1;
  tl.set("#vq" + k, { opacity: 1 }, t); if (k) tl.set("#vq" + (k - 1), { opacity: 0 }, t);
  ft(`#vq${k} .hv`, { scale: s * (k ? 1.5 : 1.9), rotation: 3 * (k % 2 ? -1 : 1) }, { scale: s * 1.02, rotation: 0, duration: CQ, ease: "expo.out" }, t);
  ft(`#vq${k} .key`, { scale: 0.86 }, { scale: 1.08, duration: CQ, ease: "power2.out" }, t);
});
tl.set("#vq" + (VQ.length - 1), { opacity: 0 }, TL); tl.set("#vfim", { opacity: 1 }, TL);
borrao(TL, "0 34", 0.1, 0.2);
ft("#vanel", { rotation: -150, scale: 0.35, transformOrigin: "50% 50%" }, { rotation: 0, scale: 1, duration: 0.75, ease: "expo.out" }, TL);
ft("#vanel", { rotation: 0 }, { rotation: 38, duration: VIN - TL - 0.75, ease: "none" }, TL + 0.75);
ft("#vlogo", { scale: 2.6, rotation: -14, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.42, ease: "expo.out" }, TL + 0.02);
letras("#vg", TL + 0.3, 0.05);
ft("#vdia", { x: 260, rotation: 14, opacity: 0, filter: "blur(18px)" }, { x: 0, rotation: -4, opacity: 1, filter: "blur(0px)", duration: 0.42, ease: "back.out(1.5)" }, TL + 0.5);
ft("#vcam", { scale: 0.94 }, { scale: 1.03, duration: VIN - TL - 0.16, ease: "none" }, TL);
ft("#vcam", { scale: 1.03 }, { scale: 2.3, duration: 0.16, ease: "power3.in" }, VIN - 0.16);
tl.set("#vin", { opacity: 0 }, VIN);

// ---- notícias
let atual = null, pose = null;
B.forEach((b, i) => {
  const { id, t, f } = b, h = HR[b.heroi], H = "#h-" + b.heroi, s = h.s * b.z, prox = B[i + 1], sinal = i % 2 ? 1 : -1;
  const troca = b.heroi !== atual, fecho = f - (prox ? (prox.heroi !== b.heroi ? 0.16 : 0.14) : 0);
  borrao(t, troca ? "0 46" : "0 30");
  // atleta: em troca de notícia nasce do close e a câmera abre; entre frases a câmera reposiciona
  if (troca) {
    if (atual) tl.set("#h-" + atual, { opacity: 0 }, t);
    tl.set(H, { opacity: 1 }, t);
    ft(H, { scale: s * 2.1, x: b.dx }, { scale: s, x: b.dx, duration: 0.6, ease: "expo.out" }, t);
    if (fecho > t + 0.6) ft(H, { scale: s }, { scale: s * 1.045, duration: fecho - t - 0.6, ease: "none" }, t + 0.6);
  } else {
    ft(H, { scale: pose.s, x: pose.x }, { scale: s, x: b.dx, duration: 0.4, ease: "power3.inOut" }, t - 0.14);
    if (fecho > t + 0.26) ft(H, { scale: s }, { scale: s * 1.045, duration: fecho - t - 0.26, ease: "none" }, t + 0.26);
  }
  pose = { s: s * (fecho > t + (troca ? 0.6 : 0.26) ? 1.045 : 1), x: b.dx };
  if (prox && prox.heroi !== b.heroi) ft(H, { scale: pose.s }, { scale: pose.s * 1.7, duration: 0.16, ease: "power3.in" }, f - 0.16);
  ft(H + " .hb", { rotation: 0.9 * sinal }, { rotation: -0.9 * sinal, duration: f - t, ease: "sine.inOut" }, t);
  atual = b.heroi;
  // fundo: a cor nova abre em círculo de trás do atleta
  if (b.circ) { tl.set(`#${id}o`, { scale: 0 }, 0); ft(`#${id}o`, { scale: 0.05 }, { scale: 1, duration: 0.42, ease: "power3.inOut" }, t - 0.12); }
  // camadas de texto: entram vazias, saem na direção da câmera
  const A = [`#${id}a`, `#${id}b`];
  tl.set(A, { opacity: 1 }, t - 0.02);
  ft(A, { scale: 1 }, { scale: 1.03, duration: f - t - 0.14, ease: "none" }, t);
  if (prox) ft(A, { opacity: 1, scale: 1.03, y: 0 }, { opacity: 0, scale: 1.2, y: -90, duration: 0.2, ease: "power2.in" }, f - 0.14);
  // formas soltas giram o tempo todo
  document.querySelectorAll("#" + id + "a .fm").forEach((e, k) => {
    ft(e, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)" }, Math.min(t + 0.12 + k * 0.09, f - 0.3));
    ft(e, { rotation: -40 }, { rotation: 60 + 40 * k, y: k % 2 ? -24 : 24, duration: f - t, ease: "none" }, t);
  });
  // texto pequeno, palavra a palavra
  if (b.rot) {
    tl.set(`#${id}l`, { opacity: 1 }, Math.max(b.rot[0] - 0.08, t));
    ft(`#${id}l`, { x: -50 }, { x: 0, duration: 0.4, ease: "expo.out" }, Math.max(b.rot[0] - 0.08, t));
    if (b.pil) b.pil.forEach((p, k) => {
      const c = (v) => `inset(0% ${v}% 0% 0% round 50px)`, de = k ? b.pil[k - 1] : 100;
      ft(`#${id}l`, { clipPath: c(de) }, { clipPath: c(p), duration: 0.2, ease: "power3.out" }, Math.max(b.rot[k] - 0.08, t));
    });
    document.querySelectorAll("#" + id + "l .w u").forEach((e, k) => ft(e, { opacity: 0, y: 26, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.22, ease: "power2.out" }, Math.max(b.rot[k] - 0.05, t)));
  }
  b.keys.forEach((k) => {
    if (k.logo) ft("#" + k.id, { opacity: 0, scale: 1.7, rotation: -8, filter: "blur(18px)" }, { opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, k.t);
    else letras("#" + k.id, k.t, Math.min(0.035, 0.3 / document.querySelectorAll("#" + k.id + " i").length));
    ft("#" + k.id, { scaleX: 1 }, { scaleX: 1.02, duration: Math.max((k.out || f) - k.t, 0.2), ease: "none" }, k.t);
    if (k.out) ft("#" + k.id, { opacity: 1, y: 0, filter: "blur(0px)" }, { opacity: 0, y: -90, filter: "blur(14px)", duration: 0.13, ease: "power2.in" }, k.out - 0.03);
  });
  if (b.risco) risca(`#${id}r path`, b.risco, 0.5);
  if (b.tag) {
    ft(`#${id}t`, { opacity: 0, scale: 0.6, y: 60, rotation: 8, filter: "blur(12px)" }, { opacity: 1, scale: 1, y: 0, rotation: -5, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.6)" }, b.tag);
    risca(`#${id}t svg path`, b.tag + 0.18, 0.3);
  }
  if (b.vivo) {
    ft(`#${id}v`, { opacity: 0, x: -200, rotation: -14, filter: "blur(14px)" }, { opacity: 1, x: 0, rotation: -4, filter: "blur(0px)", duration: 0.42, ease: "back.out(1.5)" }, b.vivo);
    ft(`#${id}v i`, { opacity: 1 }, { opacity: 0.15, duration: 0.4, repeat: Math.floor((f - b.vivo - 0.4) / 0.4) - 1, yoyo: true, ease: "sine.inOut" }, b.vivo + 0.3);
  }
  if (b.card) cartao(id, b.card, f);
});

function cartao(id, c, f) {
  const q = `#${id}c`, t = c.t, lado = c.l === "d" ? 1 : -1;
  ft(q, { opacity: 0, x: 260 * lado, rotation: 16 * lado, filter: "blur(16px)" }, { opacity: 1, x: 0, rotation: 5 * lado, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, t);
  if (f > t + 0.7) ft(q, { y: 0 }, { y: -20, duration: f - t, ease: "sine.inOut" }, t);
  const k = t + 0.22;
  if (c.tp === "placar") document.querySelectorAll(q + " b").forEach((e) => ft(e, { textContent: 0 }, { textContent: +e.dataset.n, snap: { textContent: 1 }, duration: 0.26, ease: "none" }, t + 0.12));
  if (c.tp === "tabela") ft(q + " .tb", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, stagger: 0.14, ease: "power3.out" }, k);
  if (c.tp === "checks") { ft(q + " .ck i", { scale: 0 }, { scale: 1, duration: 0.26, stagger: 0.11, ease: "back.out(2.2)" }, k); ft(q + " path", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.2, stagger: 0.11 }, k + 0.12); }
  if (c.tp === "linha") { risca(q + " .gl", k, 0.7); ft(q + " .gs", { opacity: 0, scale: 0.3, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }, k + 0.62); }
  if (c.tp === "calendario") ft(q + " b", { y: 130, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: "expo.out" }, k);
  if (c.tp === "relogio") { ft(q + " .pm", { rotation: -720, svgOrigin: "110 110" }, { rotation: 0, duration: 0.8, ease: "power3.out" }, t); ft(q + " .ph", { rotation: -30, svgOrigin: "110 110" }, { rotation: 30, duration: 0.8, ease: "power3.out" }, t); }
  if (c.tp === "bola") ft(q + " .gb", { rotation: -260, svgOrigin: "110 110" }, { rotation: 40, duration: Math.max(f - t, 0.8), ease: "power2.out" }, t);
  if (c.tp === "troca") { ft(q + " .c1", { x: 0 }, { x: 130, duration: 0.55, ease: "power3.inOut" }, k + 0.25); ft(q + " .c2", { x: 130 }, { x: 0, duration: 0.55, ease: "power3.inOut" }, k + 0.25); }
  if (c.tp === "imped") ft(q + " .li", { x: 30 }, { x: 209, duration: 0.7, ease: "power3.inOut" }, k);
  if (c.tp === "trofeu") ft(q + " svg", { rotation: -18, scale: 0.6, transformOrigin: "50% 90%" }, { rotation: 0, scale: 1, duration: 0.6, ease: "back.out(2.4)" }, t + 0.1);
  if (c.ts) document.querySelectorAll(q + " .cb").forEach((e, n) => ft(e, { opacity: 0, x: 60 }, { opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }, c.ts[n]));
}

// barra de digitação: abre na palavra do assunto, digita, o botão confirma e ela fica até a notícia acabar
BR.forEach((r, i) => {
  const q = "#ba" + i;
  ft(q, { opacity: 0, y: 130, scale: 0.7, filter: "blur(14px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.4)" }, r.t);
  ft(q + " s", { opacity: 0 }, { opacity: 1, duration: 0.01, stagger: 0.035 }, r.t + 0.2);
  ft(q + " b", { scale: 1 }, { scale: 0.78, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out" }, r.t + 0.26 + 0.035 * r.n);
  ft(q + " > svg", { rotation: 0 }, { rotation: 180, duration: r.f - r.t, ease: "none" }, r.t);
  if (i < BR.length - 1) ft(q, { opacity: 1, y: 0 }, { opacity: 0, y: -90, duration: 0.16, ease: "power2.in" }, r.f - 0.16);
});

// neve: queda contínua que dá a volta na tela; bolas balançam
document.querySelectorAll(".neve b").forEach((e, k) => {
  const y0 = +e.dataset.y, v = +e.dataset.v;
  tl.fromTo(e, { y: y0 }, { y: y0 + v * DUR, duration: DUR, ease: "none", modifiers: { y: gsap.utils.unitize(gsap.utils.wrap(-60, 1980), "px") } }, 0);
  const s = 2.2 + (k % 5) * 0.4; tl.fromTo(e, { x: -e.dataset.b }, { x: +e.dataset.b, duration: s, repeat: Math.floor(DUR / s), yoyo: true, ease: "sine.inOut" }, 0);
});
document.querySelectorAll(".bn").forEach((e, k) => tl.fromTo(e, { rotation: -5, svgOrigin: e.dataset.x + " -30" }, { rotation: 5, duration: 1.33 + k * 0.2, repeat: Math.floor(DUR / (1.33 + k * 0.2)), yoyo: true, ease: "sine.inOut" }, 0));

// logo do canto: branco no preto, preto no claro; some quando o logo grande entra
B.forEach((b) => { const g = b.keys[0].logo; tl.set("#logoB", { opacity: b.tema === "d" && !g ? 1 : 0 }, b.t); tl.set("#logoP", { opacity: b.tema !== "d" ? 1 : 0 }, b.t); });
window.__timelines["main"] = tl;
