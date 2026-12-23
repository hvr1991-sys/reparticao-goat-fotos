// Tudo em batidas de 118 BPM. Gramática da referência: troca por desfoque curto, câmera que mergulha no botão, clique que vira preto com ✓.
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), BT = 60 / 118, $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const ft = (s, a, b, t) => tl.fromTo(s, a, { ...b, duration: (b.duration ?? 1) * BT, stagger: b.stagger ? b.stagger * BT : 0, immediateRender: false }, t * BT);
const poe = (s, p, t) => tl.set(s, p, t * BT);
const chega = (s, t, o = {}) => { gsap.set(s, { opacity: 0 }); ft(s, { opacity: 0, y: o.y ?? 34, scale: o.s ?? 1, filter: "blur(12px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: o.d ?? 1.3, stagger: o.p ?? 0, ease: "power3.out" }, t); };
const some = (s, t, d = 0.5) => ft(s, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: d, ease: "power2.in" }, t);
const abre = (s, t) => poe(s, { opacity: 1 }, t), fecha = (s, t) => poe(s, { opacity: 0 }, t);
// câmera: ponto do mundo que vai para o centro da tela
const C = {}, lente = {};
const pose = (px, py, s) => ({ x: 960 - px * s, y: 540 - py * s, scale: s });
const cam0 = (id, px, py, s) => { C[id] = pose(px, py, s); lente[id] = 1; gsap.set(`#${id}M`, C[id]); };
const cam = (id, t, d, px, py, s, o = {}) => {
  const p = pose(px, py, s);
  ft(`#${id}M`, C[id], { ...p, duration: d, ease: o.e || "power3.inOut" }, t); C[id] = p;
  ft(`#${id}L`, { filter: "blur(0px)", rotation: 0, scale: lente[id] }, { filter: `blur(${o.b ?? 5}px)`, rotation: o.r ?? 0, scale: 1 + (lente[id] - 1) / 2, duration: d / 2, ease: "power2.in" }, t);
  ft(`#${id}L`, { filter: `blur(${o.b ?? 5}px)`, rotation: o.r ?? 0, scale: 1 + (lente[id] - 1) / 2 }, { filter: "blur(0px)", rotation: 0, scale: 1, duration: d / 2, ease: "power2.out" }, t + d / 2); lente[id] = 1;
};
const deriva = (id, t, d, s = 1.03) => { ft(`#${id}L`, { scale: 1 }, { scale: s, duration: d, ease: "none" }, t); lente[id] = s; };
// cursor em coordenadas da tela
let K = { x: 1500, y: 1100 };
const tela = (id, px, py) => ({ x: C[id].x + px * C[id].scale, y: C[id].y + py * C[id].scale });
const cur = (t, d, p) => { ft("#cursor", K, { ...p, duration: d, ease: "power2.inOut" }, t); K = p; };
const curEntra = (t, p) => { K = p; poe("#cursor", { opacity: 1, ...p }, t); }, curSai = (t) => ft("#cursor", { opacity: 1 }, { opacity: 0, duration: 0.4 }, t);
const clique = (t, bt) => { ft("#cursor svg", { scale: 1, transformOrigin: "20% 12%" }, { scale: 0.78, duration: 0.18, yoyo: true, repeat: 1 }, t - 0.18); if (bt) ft(bt, { scale: 1 }, { scale: 0.94, duration: 0.18, yoyo: true, repeat: 1 }, t - 0.18); };
const num = (s, t, d, ini, fim, f) => { const o = { v: ini }, e = $(s); f = f || ((v) => String(Math.round(v))); tl.fromTo(o, { v: ini }, { v: fim, duration: d * BT, ease: "power2.out", immediateRender: false, onUpdate: () => { e.textContent = f(o.v); } }, t * BT); };

// 1 · palavras
gsap.set("#s1", { opacity: 1 }); gsap.set("#f0", { opacity: 1 });
const frase = (i, t, f) => {
  if (i) ft("#f" + i, { opacity: 0, filter: "blur(22px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "power2.out" }, t);
  ft(`#f${i} p`, { scale: 0.97 }, { scale: 1.03, duration: f - t, ease: "none" }, t);
  if (f) ft("#f" + i, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(22px)", duration: 0.35, ease: "power2.in" }, f - 0.3);
};
frase(0, 0, 2); frase(1, 2, 4); frase(2, 4, 6);
poe("#lock", { opacity: 1 }, 6);
ft("#lockI", { scale: 0.3, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.9, ease: "back.out(1.5)" }, 6);
ft("#lockT", { opacity: 0, x: -50, filter: "blur(18px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.9, ease: "power3.out" }, 6.15);
ft("#lockT", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(16px)", duration: 0.4, ease: "power2.in" }, 7.6);
ft("#lockI", { x: 0 }, { x: 400, duration: 0.7, ease: "power3.inOut" }, 7.6);
// a marca vira janela: anel amarelo cresce e o painel aparece dentro
const corte = (w, h, r) => `inset(${540 - h}px ${960 - w}px ${540 - h}px ${960 - w}px round ${r}px)`;
gsap.set("#s2", { clipPath: corte(0, 0, 40) });
poe("#anel", { opacity: 1 }, 8.2); poe("#s2", { opacity: 1 }, 8.2);
ft("#anel", { clipPath: corte(90, 90, 42) }, { clipPath: corte(98, 98, 44), duration: 0.5, ease: "power2.out" }, 8.2);
ft("#s2", { clipPath: corte(0, 0, 40) }, { clipPath: corte(68, 68, 22), duration: 0.5, ease: "power2.out" }, 8.2);
ft("#anel", { clipPath: corte(98, 98, 44) }, { clipPath: corte(1000, 590, 60), duration: 1.02, ease: "power3.in" }, 8.7);
ft("#s2", { clipPath: corte(68, 68, 22) }, { clipPath: corte(970, 560, 34), duration: 1.02, ease: "power3.in" }, 8.7);
poe("#s2", { clipPath: "none" }, 9.72); fecha("#anel", 9.75); fecha("#s1", 9.75);

// 2 · painel
cam0("s2", 960, 540, 1);
ft("#s2M", { scale: 0.5, x: 480, y: 270 }, { scale: 1, x: 0, y: 0, duration: 1.9, ease: "power3.out" }, 8.2);
chega(".mn", 8.6, { p: 0.12, y: 14 }); [0, 1, 2].forEach((i) => chega("#vc" + i, 8.2 + i * 0.45, { y: 60 }));
ft("#pbar", { scaleX: 0.04 }, { scaleX: 0.72, duration: 3.6, ease: "power2.out" }, 9.8);
cam("s2", 12.8, 1.7, 1700, 190, 2.6, { b: 7, r: -1.2 });
curEntra(14.2, { x: 1700, y: 900 }); cur(14.3, 1.4, tela("s2", 1712, 124)); clique(16, "#novo");
some(["#s2t", "#s2p", "#vc0", "#vc1", "#vc2"], 16.4, 0.6); curSai(16.5);

// 3 · pedido: o botão vira a barra
cam0("s3", 960, 540, 1); const b0 = tela("s2", 1712, 118);
gsap.set(["#miolo", "#cdl", ".est"], { opacity: 0 }); gsap.set("#barra", { opacity: 0 });
abre("#s3", 17); fecha("#s2", 17);
ft("#novo2", { x: b0.x - 960, y: b0.y - 440, scale: 2.6 }, { x: 0, y: 0, scale: 1, duration: 1.1, ease: "power3.inOut" }, 17);
ft("#novo2", { opacity: 1 }, { opacity: 0, duration: 0.3 }, 18.05);
const cb = (x, y) => `inset(${y}px ${x}px ${y}px ${x}px round 80px)`;
ft("#barra", { opacity: 1, clipPath: cb(622, 28), backgroundColor: "#FFD318" }, { opacity: 1, clipPath: cb(0, 0), backgroundColor: "#ffffff", duration: 0.9, ease: "power3.inOut" }, 18);
ft("#miolo", { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.7 }, 18.5);
chega("#cdl", 18.7); [0, 1, 2, 3].forEach((i) => chega("#e" + i, 18.8 + i * 0.22, { y: 70 }));
cam("s3", 20, 1.2, 720, 520, 1.62);
poe("#bv", { opacity: 0 }, 21);
const T = $$("#bd s"); T.forEach((e, i) => { const t = 21 + i * 0.145; poe(e, { opacity: 1 }, t); poe(e.querySelector("b"), { opacity: 1 }, t); if (i < T.length - 1) poe(e.querySelector("b"), { opacity: 0 }, t + 0.145); }); poe(T[T.length - 1].querySelector("b"), { opacity: 0 }, 24.8);
cam("s3", 24, 1, 960, 590, 1.5, { b: 3 });
curEntra(24, { x: 1500, y: 1120 }); cur(24.1, 0.9, tela("s3", 780, 715));
// arrasta o cartão: sobe inclinado, deixa a vaga tracejada e encaixa no campo Estilo
gsap.set("#e1", { zIndex: 5 });
poe("#vaz", { opacity: 1 }, 25.2);
ft("#e1", { x: 0, y: 0, rotation: 0, scale: 1, boxShadow: "0 0 0 rgba(0,0,0,0)" }, { x: 40, y: -40, rotation: -4, scale: 1.05, boxShadow: "0 34px 60px rgba(0,0,0,.22)", duration: 0.5, ease: "power2.out" }, 25.1);
ft("#e1", { x: 40, y: -40, rotation: -4 }, { x: 380, y: -262, rotation: 3, duration: 2, ease: "power2.inOut" }, 25.6);
cur(25.1, 0.5, tela("s3", 820, 675)); cur(25.6, 2, tela("s3", 1160, 453));
ft("#e1", { opacity: 1, scale: 1.05, rotation: 3 }, { opacity: 0, scale: 0.6, rotation: 0, duration: 0.4, ease: "power2.in" }, 27.7);
poe("#ev", { opacity: 0 }, 27.9); ft("#ed", { opacity: 0, scale: 1.2, transformOrigin: "0 50%" }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)" }, 28);
ft("#pr1", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 28.1); curSai(28.3); fecha("#pr0", 28.6);
some(["#cdl", "#e0", "#e2", "#e3", "#vaz"], 28.6, 0.6);
cam("s3", 28.8, 1.6, 960, 905, 0.97, { b: 5 });
[0, 1, 2, 3, 4, 5].forEach((i) => chega("#o" + i, 29.6 + i * 0.35, { y: 90 }));
cam("s3", 35.4, 1.6, 960, 1040, 1.12, { b: 1.5 });
const cic = (pre, n, t0, p) => { for (let i = 0; i < n; i++) { ft(`#${pre}${i} i`, { opacity: 0 }, { opacity: 1, duration: 0.25 }, t0 + i * p); if (i < n - 1) ft(`#${pre}${i} i`, { opacity: 1 }, { opacity: 0, duration: 0.25 }, t0 + (i + 1) * p); } };
cic("vz", 4, 31, 2.4); cic("tr", 8, 31.5, 1.2); cic("al", 5, 84, 1.3);
[0, 1, 2, 3, 4].forEach((i) => ft(`#mt${i} i`, { opacity: 0 }, { opacity: 1, duration: 0.4 }, 34 + i * 1.1));
$$(".on1").forEach((e, i) => { let a = 0.2; for (let k = 0; k < 24; k++) { const h = 0.12 + 0.88 * Math.abs(Math.sin(i * 1.7 + k * 2.3) * Math.sin(i * 0.31 + k * 0.9)); ft(e, { scaleY: a }, { scaleY: h, duration: 0.5, ease: "sine.inOut" }, 30.5 + k * 0.5); a = h; } });
const FS = [0.32, 0.49, 0.58, 0.97], F = [[140, 248], [212, 265], [250, 250], [420, 236]]; poe("#fn0", { opacity: 1 }, 30);
F.forEach(([w, h], i) => { if (!i) return; const [a, c] = F[i - 1], t = 32 + i * 2, q = (w, h) => ({ width: w, height: h, x: (140 - w) / 2, y: (248 - h) / 2 }); ft("#fmt", q(a, c), { ...q(w, h), duration: 0.8, ease: "expo.inOut" }, t); ft("#fmtV", { scale: FS[i - 1] }, { scale: FS[i], duration: 0.8, ease: "expo.inOut" }, t); poe("#fn" + (i - 1), { opacity: 0 }, t + 0.4); poe("#fn" + i, { opacity: 1 }, t + 0.4); });
gsap.set("#fmtV", { scale: 0.32 });
gsap.set("#vinY", { clipPath: "circle(0% at 50% 50%)" }); gsap.set("#lgP", { opacity: 0 });
ft("#lgA", { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.9, ease: "back.out(1.6)" }, 32); ft("#vinY", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(80% at 50% 50%)", duration: 0.8, ease: "power2.inOut" }, 37); poe("#lgP", { opacity: 1 }, 37.35); ft("#lgP", { scale: 0.86 }, { scale: 1.08, duration: 5, ease: "power2.out" }, 37.35);
ft("#mleg", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5 }, 35);
cam("s3", 41.8, 1.8, 1571, 440, 2.3, { b: 7, r: 1 });
curEntra(43, { x: 1500, y: 1120 }); cur(43.1, 1.4, tela("s3", 1590, 452)); clique(45, "#pr1");
fecha("#pr1", 45.3); ft("#pr2", { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 45.1); curSai(45.8);

// 4 · área de trabalho: a câmera sai do mesmo botão
cam0("s4", 1367, 72, 2.3 * 282 / 190);
abre("#s4", 46.8); fecha("#s3", 46.8);
cam("s4", 46.8, 1.9, 990, 545, 0.96, { b: 5 });
gsap.set("#tl0", { opacity: 1 }); chega("#s4t", 48); chega("#s4p", 48.2); [0, 1, 2, 3].forEach((k) => chega("#st" + k, 48.3 + k * 0.25)); chega("#s4b", 49.3);
gsap.set("#tela", { opacity: 1 }); $$(".st span + span").forEach((e) => gsap.set(e, { opacity: 0 }));
const troca = (k, de, pa, t) => { const e = $$(`#st${k} span`); ft(e[de], { opacity: 1, y: 0, filter: "blur(0px)" }, { opacity: 0, y: -26, filter: "blur(6px)", duration: 0.4 }, t); ft(e[pa], { opacity: 0, y: 26, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power2.out" }, t + 0.15); };
const tc = (v) => { const q = Math.round(v * 30), z = (n) => String(n).padStart(2, "0"); return `00:00:${z(Math.floor(q / 30))}:${z(q % 30)}`; };
const PX0 = 1144.2 / 47.811, PX1 = 1144.2 / 43.811, X = (t, p) => 250 + t * p;
const relogio = (t0, t1, a, b) => { const o = { v: a }, el = $("#tc"); tl.fromTo(o, { v: a }, { v: b, duration: (t1 - t0) * BT, ease: "none", immediateRender: false, onUpdate: () => { el.textContent = tc(o.v); } }, t0 * BT); };
const agulha = (t0, t1, a, p, b, e = "none") => { b = b ?? a + (t1 - t0) * BT; ft("#ag", { x: X(a, p) }, { x: X(b, p), duration: t1 - t0, ease: e }, t0); relogio(t0, t1, a, b); };
gsap.set("#ag", { x: X(15, PX0) });
const s0 = 47, r = (t) => 15 + (t - s0) * BT; // tempo do vídeo na agulha, tocando desde a batida 47
agulha(47, 56.9, 15, PX0);
cam("s4", 49.4, 1.7, 50 + X(17.5, PX0) + 40, 850, 2.05, { b: 5, r: 0.8 });
const tecla = (k, t, f) => { chega(["#tk" + k, `#tk${k}e`].filter($), t, { y: 24, p: 0.15, d: 0.6 }); some(["#tk" + k, `#tk${k}e`].filter($), f, 0.4); };
const lampejo = (i, x, t) => { gsap.set("#lp" + i, { left: x - 2 }); ft("#lp" + i, { opacity: 1, scaleY: 1.25 }, { opacity: 0, scaleY: 1, duration: 1.1, ease: "power2.out" }, t); };
tecla(0, 51.1, 55.6); ft("#tk0", { y: 0 }, { y: 6, duration: 0.15, yoyo: true, repeat: 1 }, 51.85); ft("#tk0", { y: 0 }, { y: 6, duration: 0.15, yoyo: true, repeat: 1 }, 53.85);
abre("#tl1", 52); lampejo(0, X(17.5, PX0), 52);
cam("s4", 52.8, 1.2, 50 + 640, 800, 1.45, { b: 2.5 });
abre("#tl2", 54); lampejo(1, X(8, PX0), 54); lampejo(2, X(30.5, PX0), 54);
cam("s4", 55.4, 1.2, 50 + 420, 850, 2.1, { b: 4 });
tecla(1, 56, 58.8); ft("#tk1", { y: 0 }, { y: 6, duration: 0.15, yoyo: true, repeat: 1 }, 56.8);
abre("#tl3", 57); agulha(57, 59.4, r(57) - 4, PX1);
ft("#tl3", { scaleX: 1.044, transformOrigin: "250px 800px" }, { scaleX: 1, duration: 0.6, ease: "power3.out" }, 57);
agulha(59.4, 60, r(59.4) - 4, PX1, 14.2, "power2.inOut"); agulha(60, 71.5, 14.2, PX1);
abre("#tl4", 60); cam("s4", 59.2, 1.5, 1035, 580, 1.08, { b: 5, r: -0.8 });
ft("#camTx", { opacity: 0, scale: 1.7, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 60.5); tecla(2, 60.4, 62.2);
troca(0, 0, 1, 57.4); troca(1, 0, 1, 52.2); troca(1, 1, 2, 54.2); troca(2, 0, 1, 57.4); troca(3, 0, 1, 60.6);
// mergulho na prévia, três colunas em tela cheia, volta
cam("s4", 61.6, 1.4, 50 + 930, 150 + 330, 5.2, { b: 9, e: "power3.in" });
abre("#sB", 63); [0, 1, 2].forEach((k) => { const t = 63 + k * 1.5; abre("#tri" + k, t); if (k) fecha("#tri" + (k - 1), t); $$(`#tri${k} video`).forEach((e, j) => ft(e, { scale: 1.02 }, { scale: 1.1 - (j % 2) * 0.04, duration: 1.5, ease: "none" }, t)); });
fecha("#sB", 67.5); abre("#tl5", 63.2); fecha("#camTx", 66);
cam0("s4", 1040, 560, 1.7); gsap.set("#s4M", pose(1367, 72, 2.3 * 282 / 190)); poe("#s4M", C.s4, 67.4);
cam("s4", 67.5, 1.5, 50 + 330, 150 + 420, 2, { b: 6 });
curEntra(68.6, { x: 1400, y: 1100 }); cur(68.6, 1.2, tela("s4", 300, 712)); clique(70, null);
ft("#env", { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 70.1); curSai(70.7);
ft("#s4", { opacity: 1 }, { opacity: 0, duration: 0.5 }, 71.2);

// 5 · edição rápida
abre("#s5", 71.6); cam0("s5", 960, 540, 1); chega("#s5t", 71.6); chega("#s5p", 71.9); [0, 1, 2].forEach((i) => chega("#q" + i, 71.8 + i * 0.4, { y: 90 })); deriva("s5", 72, 9.4, 1.035);
const alterna = (pre, ts, f) => ts.forEach((t, i) => { ft(pre + i, { opacity: 0, y: 40, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "back.out(1.6)" }, t); const s = ts[i + 1] ?? f; if (s) ft(pre + i, { opacity: 1 }, { opacity: 0, duration: 0.2 }, s - 0.2); });
alterna("#tj", [73, 75.5, 78]); alterna("#ms", [73.5, 76, 78.7]); alterna("#lg", [73, 75.5, 78]);
[[73.1, 73.6], [75.6], [78.1, 78.9]].forEach((l, i) => l.forEach((t, k) => { const e = $$(`#lg${i} i`)[k]; poe(e, { opacity: 1 }, t); if (l[k + 1]) poe(e, { opacity: 0 }, l[k + 1]); }));
ft("#s5", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: 0.5 }, 81.6);

// 6 · enquadrar: o quadro 9:16 segue o cobrador e depois a bola
abre("#s6", 82); cam0("s6", 960, 540, 1); chega("#s6t", 82); chega("#s6p", 82.3); chega("#enqA", 82.1, { y: 80 }); chega("#s6s", 83, { s: 0.4, y: 0 }); chega("#enqB", 83, { y: 100 }); chega("#s6c", 83.4);
const Q = [[0, 0.4], [1, 0.39], [1.67, 0.38], [2, 0.37], [2.33, 0.41], [2.67, 0.5], [3.1, 0.56]];
const qx = (c) => c * 1060 - 168, vx = (c) => -(c * 1326 - 210);
gsap.set("#qd", { x: qx(0.4) }); gsap.set("#enqV", { x: vx(0.4) });
Q.slice(1).forEach(([t, c], i) => { const [a, d] = Q[i], o = { duration: (t - a) / BT, ease: "sine.inOut" }; ft("#qd", { x: qx(d) }, { x: qx(c), ...o }, 82 + a / BT); ft("#enqV", { x: vx(d) }, { x: vx(c), ...o }, 82 + a / BT); });
deriva("s6", 84.5, 6, 1.025);
ft("#qd", { opacity: 1 }, { opacity: 0, duration: 0.4 }, 90.4);
cam("s6", 90.4, 1.6, 670, 598, 1920 / 1060, { b: 6, e: "power3.in" });

// 7 · lance em tela cheia: congela, circula, explica; a prévia vira cartão para aprovar
abre("#s7", 92); cam0("s7", 960, 540, 1); fecha("#s6", 92.1);
gsap.set("#s7t", { opacity: 0 }); gsap.set("#apr", { opacity: 0 });
const L = 92 + 0.45 / BT, LF = 92 + 3.6 / BT; // congelado entre L e LF
const lg = (id, t, f) => { ft(id, { opacity: 0, y: 26, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "power3.out" }, t); ft(id, { opacity: 1 }, { opacity: 0, duration: 0.2 }, f - 0.2); };
lg("#lg7a", L, 94); lg("#lg7b", 94, 96.2); lg("#lg7c", 96.2, LF);
ft("#lanceCx video", { scale: 1 }, { scale: 1, duration: 0.1 }, 92); poe("#cort", { opacity: 1 }, L + 0.1); fecha("#cort", LF);
ft("#an0", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }, 94); ft("#an1", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }, 95);
chega("#le0", 96.4, { y: 20, d: 0.7 }); chega("#le1", 97.4, { y: 20, d: 0.7 }); some(["#le0", "#le1", "#gx"], LF - 0.4, 0.4);
ft("#lanceCx", { scale: 1, y: 0, borderRadius: "0px" }, { scale: 0.62, y: -20, borderRadius: "46px", duration: 1.8, ease: "power3.inOut" }, 99); chega("#s7t", 100); chega("#apr", 100.4);
curEntra(101.8, { x: 1500, y: 1110 }); cur(101.9, 1.6, { x: 980, y: 960 }); clique(104, "#apr"); fecha("#apr", 104.3); ft("#apr2", { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 104.1); curSai(104.9);
ft("#s7", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: 0.5 }, 105.8);

// 8 · entrega: três cartões que inclinam
gsap.set(["#grr", "#r0b"], { scaleX: 0, transformOrigin: "0 0" }); gsap.set("#r0p", { scale: 0 }); abre("#s8", 106.2); cam0("s8", 960, 540, 1); chega("#s8t", 106.2); chega("#s8p", 106.5);
[0, 1, 2].forEach((i) => { gsap.set("#r" + i, { opacity: 0 }); ft("#r" + i, { opacity: 0, x: 170, rotationY: -28, filter: "blur(12px)" }, { opacity: 1, x: 0, rotationY: 0, filter: "blur(0px)", duration: 1.6, ease: "power3.out" }, 106.4 + i * 0.6); });
ft("#r0b", { scaleX: 0 }, { scaleX: 0.32, duration: 2, ease: "power2.out" }, 107.6); ft("#r0p", { scale: 0 }, { scale: 1, duration: 0.8, ease: "back.out(2.5)" }, 109); chega("#r0k", 110);
ft("#grr", { scaleX: 0, transformOrigin: "0 0" }, { scaleX: 1, duration: 3, ease: "power2.inOut" }, 108); num("#nl", 108, 3, 0, 78); num("#nv", 108.4, 3, 0, 112); num("#ns", 108.6, 2.6, 0, 47);
["#r0", "#r1", "#r2"].forEach((s, i) => ft(s, { rotationY: 0, rotationX: 0, z: 0 }, { rotationY: [7, 3, -11][i], rotationX: 2, z: [0, 20, 90][i], duration: 6, ease: "sine.inOut" }, 111));
deriva("s8", 108, 9, 1.03);
curEntra(113, { x: 1840, y: 1110 }); cur(113.1, 1.5, { x: 1510, y: 928 }); clique(115, "#bx"); curSai(115.7);
ft("#s8", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(10px)", duration: 0.5 }, 117.4);

// 9 · telas reais
abre("#s9", 117.8); cam0("s9", 960, 540, 1); chega("#s9t", 117.8); chega("#s9p", 118.1);
gsap.set(["#nt", "#fo"], { opacity: 0 });
ft("#nt", { opacity: 0, y: 160, rotationX: 24, rotationY: 10, filter: "blur(12px)" }, { opacity: 1, y: 0, rotationX: 4, rotationY: 7, filter: "blur(0px)", duration: 2, ease: "power3.out" }, 118);
ft("#fo", { opacity: 0, x: 220, rotationY: -36, filter: "blur(12px)" }, { opacity: 1, x: 0, rotationY: -13, filter: "blur(0px)", duration: 2, ease: "power3.out" }, 118.6);
ft("#nt", { rotationY: 7, rotationX: 4 }, { rotationY: 2, rotationX: 2, duration: 8, ease: "sine.inOut" }, 120.6); ft("#fo", { rotationY: -13 }, { rotationY: -5, duration: 8, ease: "sine.inOut" }, 120.6);
ft("#fo1", { opacity: 0, x: 370 }, { opacity: 1, x: 0, duration: 0.8, ease: "expo.out" }, 121.4); ft("#fo2", { opacity: 0, x: 370 }, { opacity: 1, x: 0, duration: 0.8, ease: "expo.out" }, 123.5);
ft("#av", { opacity: 0, y: -80, scale: 0.8, filter: "blur(10px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.9, ease: "back.out(1.5)" }, 125);
ft("#s9", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(12px)", duration: 0.5 }, 128.5);

// 9b · o resto das funções: fileiras correm em sentidos opostos e uma acende a cada batida
abre("#s9b", 128.9); cam0("s9b", 960, 540, 1);
[[60, -560], [-640, -60], [40, -500]].forEach(([a, b], r) => { ft("#fl" + r, { opacity: 0, filter: "blur(12px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.7 }, 128.9 + r * 0.2); ft("#fl" + r, { x: a }, { x: b, duration: 6.2, ease: "none" }, 128.9); });
["01", "13", "22", "04", "12", "23"].forEach((k, i) => { const t = 129.6 + i * 0.85, pr = $("#fp" + k).classList.contains("pr"); ft(`#fp${k} i`, { opacity: 0 }, { opacity: 1, duration: 0.25 }, t); if (pr) ft(`#fp${k} span`, { color: "#111111" }, { color: "#ffffff", duration: 0.25 }, t); });
ft("#s9b", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(12px)", duration: 0.45 }, 134.5);

// 10 · frases e logo
abre("#s10", 135); fecha("#s9b", 135); frase(3, 135, 138); frase(4, 138, 141); frase(5, 141, 144.4);
// o branco encolhe para dentro do letreiro; (166,346) é o ponto mais largo do traço
abre("#sF", 144); fecha("#s10", 144);
const g = { s: 34, x: 960, y: 540, ox: 166, oy: 346 }, gt = $("#gt"), pg = () => gt.setAttribute("transform", `translate(${g.x} ${g.y}) scale(${g.s}) translate(${-g.ox} ${-g.oy})`); pg();
tl.fromTo(g, { s: 34, ox: 166, oy: 346, x: 960 }, { s: 1, ox: 455, oy: 277, x: 960, duration: 1.7 * BT, ease: "expo.out", immediateRender: false, onUpdate: pg }, 144 * BT);
tl.fromTo(g, { s: 1, x: 960 }, { s: 0.62, x: 1232, duration: 1 * BT, ease: "power3.inOut", immediateRender: false, onUpdate: pg }, 145.9 * BT);
ft("#gp", { fill: "#ffffff" }, { fill: "#FFD318", duration: 0.8 }, 146.1);
ft("#edt", { opacity: 0, x: 90, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.9, ease: "power3.out" }, 146.3);
ft("#sF", { scale: 1 }, { scale: 1.03, duration: 8, ease: "none" }, 147);
window.__timelines["main"] = tl;
