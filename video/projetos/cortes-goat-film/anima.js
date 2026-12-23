// Tudo em batidas de 125 BPM. Gramática da referência: troca por desfoque curto, câmera que mergulha no botão, clique que vira preto com ✓.
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), BT = 60 / 125, $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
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


// 2 · link: digita, clica e entra no ar
cam0("s2", 960, 540, 1); chega("#s2t", 9.2); [0, 1, 2, 3, 4].forEach((i) => chega("#ch" + i, 11 + i * 0.3));
const T = $$("#bd s"), passo = 3.4 / T.length; poe("#bv", { opacity: 0 }, 10.2);
T.forEach((e, i) => { const t = 10.2 + i * passo, b = e.querySelector("b"); poe(e, { opacity: 1 }, t); poe(b, { opacity: 1 }, t); poe(b, { opacity: 0 }, i < T.length - 1 ? t + passo : 14.4); });
cam("s2", 14.4, 1.5, 1330, 540, 1.9, { b: 6, r: -1 });
curEntra(14.8, { x: 1700, y: 1120 }); cur(14.9, 1.6, tela("s2", 1480, 545)); clique(17, "#ini");
ft("#ini2", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 17.1); ft("#ini2", { scale: 0.94 }, { scale: 1, duration: 0.7, ease: "back.out(2.5)" }, 17.1); curSai(17.6); fecha("#ini", 17.35);
ft("#s2", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.5 }, 19.6);

// 3 · agenda: o relógio anda, dez minutos antes o jogo entra no ar e o cartão toma a tela
abre("#s3", 20); cam0("s3", 960, 540, 1); chega("#s3t", 20.2); chega("#s3p", 20.8); chega("#rel", 21.4);
[0, 1, 2].forEach((i) => { gsap.set("#jg" + i, { opacity: 0 }); ft("#jg" + i, { opacity: 0, x: 200, rotationY: -24, filter: "blur(12px)" }, { opacity: 1, x: 0, rotationY: -5, filter: "blur(0px)", duration: 1.5, ease: "power3.out" }, 21 + i * 0.6); });
num("#hr", 24, 3, 966, 970, (x) => `16:${String(Math.round(x) - 960).padStart(2, "0")}`);
ft("#st1", { opacity: 1 }, { opacity: 0, duration: 0.3 }, 26.8); ft("#stv", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.8, ease: "back.out(2)" }, 27);
ft("#jg1", { backgroundColor: "#ffffff", borderColor: "#e9e6e1", scale: 1 }, { backgroundColor: "#FFD318", borderColor: "#FFD318", scale: 1.03, duration: 0.5, ease: "power2.out" }, 27);
[0, 1, 2].forEach((k) => ft("#stv i", { opacity: 1 }, { opacity: 0.2, duration: 0.45, yoyo: true, repeat: 1 }, 27.4 + k * 0.9));
const ins = (x, y, w, h, r) => `inset(${y}px ${1920 - x - w}px ${1080 - y - h}px ${x}px round ${r}px)`;
ft("#onda3", { opacity: 1, clipPath: ins(846, 428, 952, 216, 34) }, { opacity: 1, clipPath: ins(0, 0, 1920, 1080, 0), duration: 1, ease: "power3.in" }, 29.6);

// 4 · painel ao vivo
abre("#s4", 30.6); fecha("#s3", 30.6); ft("#s4", { clipPath: ins(900, 500, 120, 80, 40) }, { clipPath: ins(0, 0, 1920, 1080, 0), duration: 0.9, ease: "power3.out" }, 30.6);
poe("#onda3", { opacity: 0 }, 31.6);
// o amarelo fica por baixo enquanto o painel abre
gsap.set("#root", { backgroundColor: "#ffffff" }); poe("#root", { backgroundColor: "#FFD318" }, 30.5); poe("#root", { backgroundColor: "#ffffff" }, 32);
cam0("s4", 960, 578, 1.06); cam("s4", 32.2, 2, 740, 500, 1.5, { b: 3 }); chega("#l4", 33); some("#l4", 38.6);
cam("s4", 39.4, 1.4, 1330, 410, 2.5, { b: 6, r: -0.8 });
let g = 0; M.grito.forEach((x, i) => { const t = 30.5 + i * 0.25 / BT; if (t > 46) return; const k = Math.max(g * 0.6, x); ft("#med", { scaleX: g / 20 }, { scaleX: k / 20, duration: 0.5, ease: "none" }, t); poe("#db", { textContent: Math.round(k) }, t); g = k; });
chega("#l4b", 41); deriva("s4", 41, 4.4, 1.04); some("#l4b", 45);
ft("#s4", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.45 }, 45.2);

// 5 · três sinais viram o gol
abre("#s5", 45.6); cam0("s5", 960, 540, 1); chega("#s5t", 45.8);
gsap.set(["#plc", ".sn"], { opacity: 0 }); gsap.set("#plc", { zIndex: 3 });
ft("#plc", { opacity: 0, scale: 0.8, y: 60, filter: "blur(12px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 1.1, ease: "power3.out" }, 45.8);
ft("#plc", { scale: 1 }, { scale: 1.05, duration: 0.3, yoyo: true, repeat: 1, ease: "power2.out" }, 51.8);
ft("#plc", { scale: 1, y: 0, boxShadow: "0 34px 80px rgba(20,10,60,.28)" }, { scale: 0.225, y: 57, boxShadow: "0 0 0px rgba(20,10,60,0)", duration: 1.1, ease: "power3.inOut" }, 53.4);
some("#s5t", 53.2); chega("#s5u", 53.8); [1, 0, 2].forEach((i, k) => { ft("#sn" + i, { opacity: 0, y: 90, x: 0, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 1.1, ease: "power3.out" }, 53.6 + k * 0.4); });
$$(".oz").forEach((e, i) => { const h = Math.max(0.06, Math.min(1, (M.grito[i + 8] || 0) / 7.4)) * (0.72 + 0.28 * Math.abs(Math.sin(i * 1.9))); gsap.set(e, { scaleY: 0.04 }); ft(e, { scaleY: 0.04 }, { scaleY: h, duration: 0.6, ease: "back.out(2)" }, 54.2 + i * 0.035); });
some("#s5u", 56.8); [450, 0, -450].forEach((x, i) => ft("#sn" + i, { x: 0, scale: 1, opacity: 1, filter: "blur(0px)" }, { x, scale: 0.5, opacity: 0, filter: "blur(10px)", duration: 0.8, ease: "power3.in" }, 56.8));
ft("#plc", { scale: 0.225, opacity: 1 }, { scale: 0.12, opacity: 0, duration: 0.7, ease: "power3.in" }, 56.8);
ft("#gol", { opacity: 0, scale: 0.6, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.9, ease: "back.out(1.6)" }, 57.4); ft("#gol", { scale: 1 }, { scale: 1.03, duration: 1.4, ease: "none" }, 58.3);
ft("#gol", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(16px)", duration: 0.4 }, 59.4);

// 6 · cartão real da lista, prévia em tela cheia, botão do vertical
abre("#s6", 59.7); fecha("#s5", 59.8); cam0("s6", 960, 540, 1); chega("#s6t", 59.8); chega("#kt", 59.9, { y: 120 });
ft("#k2", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 62); ft("#kt", { scale: 1 }, { scale: 1.02, duration: 0.3, yoyo: true, repeat: 1 }, 62); deriva("s6", 61, 4.6, 1.02);
curEntra(62.8, { x: 1500, y: 1120 }); cur(62.9, 1.7, { x: 782, y: 580 }); ft("#kb", { opacity: 0, scale: 1.3 }, { opacity: 1, scale: 1, duration: 0.4, ease: "power2.out" }, 64.4); clique(65, "#kb"); curSai(65.2);
abre("#s6b", 65.2); ft("#s6b", { clipPath: ins(690, 520, 170, 97, 15) }, { clipPath: ins(0, 0, 1920, 1080, 0), duration: 1.1, ease: "power3.inOut" }, 65.2); ft("#cel video", { scale: 1.12 }, { scale: 1, duration: 1.6, ease: "power3.out" }, 65.2);
fecha("#s6", 66.5); [0, 1, 2].forEach((i) => { chega("#q" + i, 67.6 + i * 1.4); some("#q" + i, 72.8); });
ft("#cel", { x: 0, y: 0, scale: 1, borderRadius: 0, transformOrigin: "0 0" }, { x: 365, y: 110, scale: 0.62, borderRadius: 44, duration: 1.2, ease: "power3.inOut" }, 73.2); chega("#gv", 74);
curEntra(74.8, { x: 1700, y: 1120 }); cur(74.9, 1.8, { x: 1240, y: 905 }); clique(77.4, "#gv"); ft("#gv2", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 77.5); ft("#gv2", { scale: 0.96 }, { scale: 1, duration: 0.7, ease: "back.out(2.5)" }, 77.5); curSai(78);

// 7 · a janela anda onde o motor calculou; depois ela sai do quadro e vira o vídeo em pé
abre("#s7", 79.8); ft("#hz", { x: 365, y: 110, scale: 0.62, borderRadius: 44 }, { x: 0, y: 0, scale: 1, borderRadius: 0, duration: 1.1, ease: "power3.inOut" }, 79.8); fecha("#s6b", 80);
const jan = { k: 0 }, j = $("#jan"), e1 = $("#som1"), e2 = $("#som2"), J = M.janela, px = (k) => J[Math.min(J.length - 1, Math.floor(k))] + (J[Math.min(J.length - 1, Math.floor(k) + 1)] - J[Math.min(J.length - 1, Math.floor(k))]) * (k % 1);
const anda = () => { const x = px(jan.k); j.style.transform = `translateX(${x}px)`; e1.style.width = x + "px"; e2.style.width = 1920 - 607 - x + "px"; }; anda();
tl.fromTo(jan, { k: 0 }, { k: J.length - 1, duration: J.length / M.fps, ease: "none", immediateRender: false, onUpdate: anda }, 79.8 * BT);
ft(["#som1", "#som2"], { opacity: 0 }, { opacity: 0.62, duration: 0.7 }, 81.4); ft("#jan", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 81.4);
chega("#l7a", 82.8); some("#l7a", 89.4); chega("#l7b", 90.8); some("#l7b", 99);
const x0 = px((101.2 - 79.8) * BT * M.fps);
poe("#vt", { opacity: 1 }, 101.2); ft("#jan", { opacity: 1 }, { opacity: 0, duration: 0.4 }, 101.2); ft(["#som1", "#som2"], { opacity: 0.62 }, { opacity: 0, duration: 1 }, 101.3);
ft("#hz", { x: 0, y: 0, scale: 1, borderRadius: 0 }, { x: 110, y: 272, scale: 0.58, borderRadius: 44, duration: 1.5, ease: "power3.inOut" }, 101.2);
ft("#vt", { x: x0, y: 0, scale: 1, borderRadius: 0, boxShadow: "0 0 0px rgba(0,0,0,0)" }, { x: 1350, y: 196, scale: 0.72, borderRadius: 44, boxShadow: "0 40px 90px rgba(0,0,0,.3)", duration: 1.5, ease: "power3.inOut" }, 101.2);
chega("#r7", 102.4); chega("#fh", 103); chega("#fv", 103.4);
ft("#s7", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.45 }, 113.5);
abre("#s7b", 114); [0, 1, 2].forEach((i) => { ft("#c" + i, { y: i % 2 ? -1080 : 1080 }, { y: 0, duration: 1, ease: "expo.out" }, 114 + i * 0.6); chega("#cl" + i, 115.2 + i * 0.5); });
ft("#s7b", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.5 }, 121.6);

// 8 · telegram
abre("#s8", 122); fecha("#s7b", 122.2); cam0("s8", 960, 540, 1); chega("#s8t", 122.2); chega("#s8p", 122.8); gsap.set("#fo", { opacity: 0 }); gsap.set(".cb", { zIndex: 3 });
ft("#fo", { opacity: 0, y: 260, rotationY: -28, filter: "blur(12px)" }, { opacity: 1, y: 0, rotationY: -10, filter: "blur(0px)", duration: 1.7, ease: "power3.out" }, 122.4); ft("#fo", { rotationY: -10 }, { rotationY: -3, duration: 9, ease: "sine.inOut" }, 124.2);
[["#m0", 125], ["#mm1", 128]].forEach(([s, t]) => { gsap.set(s, { opacity: 0 }); ft(s, { opacity: 0, scale: 0.7, y: 60 }, { opacity: 1, scale: 1, y: 0, duration: 0.8, ease: "back.out(1.4)" }, t); });
ft(["#m0", "#mm1"], { y: 0 }, { y: -190, duration: 0.9, ease: "power3.inOut" }, 129.2);
ft("#s8", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.45 }, 133.6);

// 9 · sensibilidade e resumos
abre("#s9", 134); fecha("#s8", 134.1); cam0("s9", 960, 540, 1); chega("#s9t", 134); chega("#sld", 134.5); chega("#sv", 134.7); chega([".reg", ".mn9"], 134.8);
LN.forEach((_, i) => { gsap.set("#ln" + i, { scaleY: 0 }); ft("#ln" + i, { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "back.out(1.5)" }, 134.8 + i * 0.05); });
const S = { s: 3 }, sens = () => { $("#sv").textContent = Math.round(S.s); gsap.set("#tri", { scaleX: (S.s - 1) / 9 }); gsap.set("#bol", { x: (S.s - 1) / 9 * 860 }); LN.forEach(([, f], i) => { $(`#ln${i} b`).style.opacity = f > 10 - Math.round(S.s) ? 1 : 0; }); }; sens();
tl.fromTo(S, { s: 3 }, { s: 8, duration: 3 * BT, ease: "power1.inOut", immediateRender: false, onUpdate: sens }, 135.8 * BT); tl.fromTo(S, { s: 8 }, { s: 6, duration: 0.8 * BT, ease: "power2.inOut", immediateRender: false, onUpdate: sens }, 139 * BT);
some(["#s9t", "#sld", "#sv"], 140.2); chega("#s9u", 140.8); ft(".ln", { scaleY: 1 }, { scaleY: 0.25, duration: 0.8, ease: "power3.inOut" }, 140.3);
[0, 1, 2].forEach((i) => { gsap.set("#rs" + i, { opacity: 0 }); ft("#rs" + i, { opacity: 0, y: 160, scale: 0.8, filter: "blur(12px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 1.1, ease: "power3.out" }, 141.2 + i * 1.2); }); deriva("s9", 143, 6, 1.02);
ft("#s9", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(14px)", duration: 0.45 }, 148.8);

// 10 · telas reais
abre("#s10", 149.2); fecha("#s9", 149.3); cam0("s10", 960, 540, 1); chega("#s10t", 149.2); chega("#s10p", 149.5); gsap.set(["#nt", "#fo2"], { opacity: 0 });
ft("#nt", { opacity: 0, y: 160, rotationX: 24, rotationY: 10, filter: "blur(12px)" }, { opacity: 1, y: 0, rotationX: 4, rotationY: 7, filter: "blur(0px)", duration: 1.8, ease: "power3.out" }, 149.4); ft("#fo2", { opacity: 0, x: 220, rotationY: -36, filter: "blur(12px)" }, { opacity: 1, x: 0, rotationY: -13, filter: "blur(0px)", duration: 1.8, ease: "power3.out" }, 149.9);
ft("#nt", { rotationY: 7, rotationX: 4 }, { rotationY: 2, rotationX: 2, duration: 5, ease: "sine.inOut" }, 151.6); ft("#fo2", { rotationY: -13 }, { rotationY: -5, duration: 4.6, ease: "sine.inOut" }, 152);
ft("#fc2", { opacity: 0, x: 370 }, { opacity: 1, x: 0, duration: 0.8, ease: "expo.out" }, 153);
ft("#s10", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(12px)", duration: 0.45 }, 156);
abre("#s11", 156.4); fecha("#s10", 156.5); cam0("s11", 960, 540, 1);
[[60, -360], [-560, -60], [40, -360]].forEach(([a, b], r) => { ft("#fl" + r, { opacity: 0, filter: "blur(12px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.7 }, 156.4 + r * 0.2); ft("#fl" + r, { x: a }, { x: b, duration: 5.4, ease: "none" }, 156.4); });
["01", "13", "21", "02", "14"].forEach((k, i) => { const t = 157 + i * 0.7, pr = $("#fp" + k).classList.contains("pr"); ft(`#fp${k} i`, { opacity: 0 }, { opacity: 1, duration: 0.25 }, t); if (pr) ft(`#fp${k} span`, { color: "#111111" }, { color: "#ffffff", duration: 0.25 }, t); });
ft("#s11", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(12px)", duration: 0.45 }, 160.5);

// 11 · frases e logo: o branco encolhe para dentro do letreiro; (166,346) é o ponto mais largo do traço
abre("#s12", 161); fecha("#s11", 161); frase(3, 161, 163); frase(4, 163, 165); frase(5, 165, 168.5);
abre("#sF", 168); fecha("#s12", 168);
const q = { s: 34, x: 960, y: 540, ox: 166, oy: 346 }, gt = $("#gt"), pg = () => gt.setAttribute("transform", `translate(${q.x} ${q.y}) scale(${q.s}) translate(${-q.ox} ${-q.oy})`); pg();
tl.fromTo(q, { s: 34, ox: 166, oy: 346, x: 960 }, { s: 1, ox: 455, oy: 277, x: 960, duration: 1.7 * BT, ease: "expo.out", immediateRender: false, onUpdate: pg }, 168 * BT);
tl.fromTo(q, { s: 1, x: 960 }, { s: 0.62, x: 1232, duration: BT, ease: "power3.inOut", immediateRender: false, onUpdate: pg }, 169.9 * BT);
ft("#gp", { fill: "#ffffff" }, { fill: "#FFD318", duration: 0.8 }, 170.1);
ft("#edt", { opacity: 0, x: 90, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.9, ease: "power3.out" }, 170.3); ft("#sF", { scale: 1 }, { scale: 1.03, duration: 5, ease: "none" }, 171);
window.__timelines["main"] = tl;
