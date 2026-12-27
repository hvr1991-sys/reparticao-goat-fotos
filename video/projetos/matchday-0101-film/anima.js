/* v2 (ajuste 1). Os tempos de cada cena são os da v1; OFF desloca a cena para a narração nova.
   Trilha: batida 0,19 + 0,466·k, golpe final em 30,65 ("GOAT"). Voz começa em 0,25. */
window.__timelines = window.__timelines || {};
const real = gsap.timeline({ paused: true }); let OFF = 0;
const tl = { to: (q, v, t) => real.to(q, v, t + OFF), set: (q, v, t) => real.set(q, v, t + OFF), fromTo: (q, a, b, t) => real.fromTo(q, a, b, t + OFF) };
const FIM = 34.5, B = k => +(0.28 + 0.466 * k).toFixed(3);
const eo = "expo.out", io = "expo.inOut", po = "power3.out";
// ---- câmera: um mundo só; x,y = ponto do mundo no centro da tela
const cut = (t, x, y, s, r = 0) => { tl.set("#mundo", { x: 540 - x, y: 960 - y }, t); tl.set("#zoom", { scale: s, rotation: r }, t); };
const cam = (t, d, x, y, s, r = 0, e = io) => { tl.to("#mundo", { x: 540 - x, y: 960 - y, duration: d, ease: e }, t); tl.to("#zoom", { scale: s, rotation: r, duration: d, ease: e }, t); };
const ver = (id, a, b) => { tl.set(id, { visibility: "visible" }, a); if (b) tl.set(id, { visibility: "hidden" }, b); };
const cresce = (q, t, d = .5, de = 0, e = "back.out(1.5)") => tl.fromTo(q, { scale: de, opacity: 0 }, { scale: 1, opacity: 1, duration: d, ease: e, immediateRender: true }, t);
const risca = (q, t, d = .45, st = 0) => tl.fromTo(q, { strokeDasharray: "1 1", strokeDashoffset: 1, opacity: 0 }, { strokeDashoffset: 0, opacity: 1, duration: d, stagger: st, ease: "power2.inOut" }, t);
const reta = (q, t, d = .5) => tl.fromTo(q, { scaleX: 0 }, { scaleX: 1, duration: d, stagger: .05, ease: eo }, t);
const digita = (q, t, d) => { const el = document.querySelector(q), tx = el.textContent; el.textContent = ""; for (const c of tx) { const b = document.createElement("b"); b.style.fontWeight = "inherit"; b.innerHTML = c === " " ? "&nbsp;" : c; el.appendChild(b); } gsap.set(el.children, { opacity: 0 }); tl.to(el.children, { opacity: 1, duration: .01, stagger: d / tx.length }, t); };
const cortina = (q, t, d = .45, de = "inset(0% 100% 0% 0%)") => tl.fromTo(q, { clipPath: de }, { clipPath: "inset(0% 0% 0% 0%)", duration: d, ease: eo }, t);
const some = (q, t) => tl.set(q, { opacity: 0 }, t);
// ---- transições da referência: clarão, negativo, silhueta pêssego, blocos pixelados com retícula
const cla = (t, d = .3) => tl.fromTo("#cla", { opacity: 1 }, { opacity: 0, duration: d, ease: "power2.in", immediateRender: false }, t);
const neg = (t, d = .09) => { tl.set("#neg", { opacity: 1 }, t); tl.set("#neg", { opacity: 0 }, t + d); };
const pess = (t, d = .1) => { tl.set("#pess", { opacity: .86 }, t); tl.set("#pess", { opacity: 0 }, t + d); };
const bloco = (t, seq = [0, 1, 2, 3, 5]) => seq.forEach((n, i) => { tl.set("#b" + n, { opacity: .95 }, t + i * .067); tl.set("#b" + n, { opacity: 0 }, t + (i + 1) * .067); });
const roda = (q, a, b, p) => { const im = document.querySelectorAll(q + " img"); gsap.set(im, { opacity: i => i ? 0 : 1 }); let k = 0; for (let t = a; t < b; t += p) { k++; tl.set(im, { opacity: i => i === k % im.length ? 1 : 0 }, t); } };

/* ===== P1 0–3,1: ANO NOVO -> CLÁSSICO ===== */
ver("#p1", 0, 3.95);
cut(0, 0, -130, .95, 0);
gsap.set("#clas,#sico", { opacity: 0 });
tl.fromTo("#ano", { x: -700, scale: .8 }, { x: 0, scale: 1, duration: .32, ease: eo }, 0);
tl.fromTo("#novo", { x: 800, scale: .8 }, { x: 0, scale: 1, duration: .32, ease: eo }, .1);
tl.fromTo("#p1mapa", { scale: .25 }, { scale: 1.06, duration: .7, ease: eo }, .12);
tl.to("#p1mapa", { scale: 1.2, duration: 2, ease: "none" }, 1.2);
tl.fromTo("#p1cr", { scale: 0, rotation: -14, y: 260 }, { scale: 1, rotation: 0, y: 0, duration: .5, ease: "back.out(1.3)" }, B(1) - .06);
cortina("#p1pin", B(1) + .25, .4);
cam(B(1) - .1, .6, 0, 40, 1, -2, io);
cam(B(2) + .1, 1.6, -10, -40, 1.08, 2, "power2.inOut");
OFF = .83;
// clássico: troca seca das letras com blocos na batida
bloco(B(4) - .13, [0, 2, 3, 5]);
some("#ano,#novo", B(4) - .02); tl.set("#clas,#sico", { opacity: 1 }, B(4) - .02);
tl.fromTo("#clas", { x: -130 }, { x: 0, duration: .5, ease: eo, immediateRender: false }, B(4)); tl.fromTo("#sico", { x: 150 }, { x: 0, duration: .5, ease: eo, immediateRender: false }, B(4));
cut(B(4), 0, -10, 1.12, -3); cam(B(4), .7, 0, 20, .94, 0, eo);
gsap.set("#p1ver", { opacity: 0 });
cresce("#p1lua", B(4) + .1, .5, .2); tl.fromTo("#p1vs", { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: .4, ease: eo }, B(4) + .2);
pess(B(5) - .1); cam(B(5) + .05, .45, 0, 330, 1.5, -6, "power2.in"); cla(B(6) - .08, .22);

/* ===== PG 3,85–6,0: NA TELA DO CANAL GOAT ===== */
OFF = 0; ver("#pg", 3.84, 6.02); tl.set("#mosca", { opacity: 0 }, 3.5);
cut(3.84, 2600, 1900, 1.3, 5); cam(3.84, .6, 2600, 1900, 1, -2, eo);
cortina("#pga", 3.86, .4); tl.fromTo("#pgl", { scale: .2, rotation: -60 }, { scale: 1, rotation: 0, duration: .8, ease: eo }, 3.9);
tl.fromTo("#pgp", { scale: .1, rotation: 20 }, { scale: 1, rotation: 0, duration: .5, ease: eo }, 4.35);
tl.fromTo("#pgg", { scale: 2.6, opacity: 0 }, { scale: 1, opacity: 1, duration: .26, ease: "power4.in" }, 4.62); cla(4.86, .22);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -20, 15, -8, 4, 0], y: [0, 16, -12, 6, -2, 0] }, duration: .4, immediateRender: false }, 4.88);
tl.fromTo("#pgt", { opacity: 0 }, { opacity: 1, duration: .01 }, 4.3); reta("#pgt .r", 4.3, .4); cortina("#pg1", 4.32, .35); cortina("#pgpin", 4.92, .35); tl.fromTo("#pg2", { opacity: 0, scale: 1.4 }, { opacity: 1, scale: 1, duration: .22, ease: "power3.in" }, 4.78);
cam(4.9, .95, 2600, 1900, 1.05, 0, "power2.out"); cam(5.82, .2, 2600, 1800, 1.7, -8, "power3.in"); tl.set("#mosca", { opacity: 1 }, 6.0);
OFF = 3.0;

/* ===== P2 3,08–6,4: campo gira, craques, escudos ===== */
ver("#p2", 3.0, 6.58);
cla(3.0, .2); cut(3.0, 0, 1900, 2.3, -96);
risca("#campo .d", 2.98, .55, .035);
cam(3.02, 1.0, 0, 1900, .585, -86, eo); cortina("#p2ln", 3.2, .4); cortina("#p2lh", B(8) + .1, .4); some("#p2ln,#p2lh", B(9) + .2);
tl.fromTo("#p2mapa", { scale: 0 }, { scale: 1, duration: .55, ease: eo }, 3.06);
tl.fromTo("#p2n", { scale: 0 }, { scale: 1, duration: .45, ease: "back.out(1.6)" }, 3.14);
tl.fromTo("#p2lua", { scale: 0 }, { scale: 1, duration: .55, ease: eo }, B(8) - .1);
tl.fromTo("#p2h", { scale: 0 }, { scale: 1, duration: .45, ease: "back.out(1.6)" }, B(8) - .04);
cam(B(8), .5, 0, 1900, .62, -80, "power2.inOut");
OFF = 3.17;
cam(B(9), .62, 0, 2110, .94, 0, "expo.inOut");
tl.to("#p2n", { x: -40, y: -900, scale: 1.5, duration: .5, ease: "power3.in" }, B(9) + .08); tl.to("#p2h", { x: 60, y: 1300, scale: 1.5, duration: .5, ease: "power3.in" }, B(9) + .08);
some("#p2n,#p2h", B(9) + .6);
cresce("#p2en", B(9) + .3, .45, 1.5, eo); cresce("#p2eh", B(9) + .4, .45, 1.5, eo);
tl.fromTo("#vs1", { x: -330, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: eo }, B(9) + .34); tl.fromTo("#vs2", { x: 330, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: eo }, B(9) + .34);
tl.fromTo("#p2t", { opacity: 0 }, { opacity: 1, duration: .01 }, B(10)); cortina("#p2pin", B(10), .4); digita("#derbi", B(10), .3);
cortina("#riade", 5.68, .35);
cam(B(10) + .35, 1.1, 0, 2090, 1.0, 0, "none");

/* ===== P3 6,34–9,55: jornal do líder ===== */
OFF = 3.2; ver("#p3", 6.3, 9.92); ver("#p3n2", 9.8, 12.95);
cla(B(13) - .02, .22);
cut(6.34, 1120, -60, .5, 5); cam(6.34, .55, 1120, -190, .92, -1.5, eo);
reta("#p3 .r", 6.4, .6); cortina("#p3nome", 6.62, .5);
tl.fromTo("#p3m", { y: 300 }, { y: 0, duration: .6, ease: eo }, 6.5); cresce("#p3a", 6.9, .4, .3); cresce("#p3esc", 7.3, .4, 0);
cam(6.95, .8, 1110, -300, 1.0, 1.2, "power2.inOut");
digita("#lider", 7.32, .22); risca("#ris1", 7.45, .5);
OFF = 3.9; some("#p3tx,#p3a", 7.9); cam(7.7, .5, 1120, 780, 1.04, 0, io);
cresce("#ov1", 7.86, .4, .6); cresce("#p3n", 8.12, .45, 1.6, eo);
cresce("#p3b", 8.0, .4, .5, eo); cresce("#p3c", 8.1, .4, .5, eo); risca("#ris2", 8.7, .5);
cam(8.3, .9, 1120, 860, 1.08, -1.5, "power2.inOut");
OFF = 3.5; bloco(B(20) - .2);
/* 9,6–11,9: vice */
cut(B(20) - .02, 1180, 2200, 1.5, 5); cam(B(20) - .02, .6, 1120, 2050, .96, 0, eo);
reta("#p3n2 .r", 9.55, .5); tl.fromTo("#p3mp", { scale: .3 }, { scale: 1, duration: .6, ease: eo }, 9.55); cortina("#p3nn", 9.72, .45);
tl.fromTo("#p3f", { y: 420, scale: .9 }, { y: 0, scale: 1, duration: .55, ease: eo }, 9.6);
OFF = 3.7; digita("#vice", B(21), .2); cam(10.2, 1.2, 1120, 2050, 1.02, -.6, "none"); risca("#ris3", B(21) + .1, .5); cresce("#p3esc2", B(21) + .1, .4, 0); cresce("#p3d", 10.7, .4, .3);
OFF = 4.3; cresce("#ov2", 11.0, .4, .6);
tl.to("#p3esc2", { scale: 0, duration: .15 }, 10.95); cam(10.95, .5, 1120, 2420, .9, 0, io);

/* ===== P4 11,93–16,2: se vencer, tudo igual ===== */
OFF = 4.18; ver("#p4", 11.88, 20.5);
gsap.set("#v43", { opacity: 0 }); gsap.set("#p5", { opacity: 0 });
bloco(11.8, [1, 3, 5]);
cut(11.92, -1150, 480, 1.9, 9); cam(11.92, .75, -1150, 433, .9, 0, eo);
tl.fromTo("#p4cr", { y: 160 }, { y: 0, duration: .6, ease: eo }, 11.92);
reta(".q4", 11.95, .6); digita("#seo", 11.98, .22);
tl.fromTo("#cxa", { clipPath: "inset(0% 50% 100% 50%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: .5, ease: eo }, 12.2);
cresce("#ta", 12.35, .35, .8, eo); cresce("#tb", 12.5, .35, .8, eo);
cresce("#g1", 12.6, .4, .4); cresce("#g2", 12.75, .4, .4); cresce("#g3", 12.9, .4, .4);
tl.fromTo("#cap1,#cap2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .4, stagger: .1, ease: po }, 12.8);
OFF = 0;
roda("#g1", 17.6, 24.6, .7); roda("#g2", 17.95, 24.6, .7); roda("#g3", 17.8, 24.6, .7);
cam(16.86, .95, -1150, 405, .95, 0, "none"); risca("#circ1", 17.0, .45); digita("#vencer", 17.5, .22);
cam(17.84, .45, -910, 180, 1.4, 0, io); risca("#circ2", 18.45, .4);
some("#v40", 18.3); tl.set("#v43", { opacity: 1 }, 18.3); tl.fromTo("#v43", { scale: 1.7 }, { scale: 1, duration: .4, ease: eo, immediateRender: false }, 18.3); neg(18.28, .07);
cam(18.76, .5, -1150, 433, .9, 0, io); cam(19.3, .9, -1150, 433, .925, 0, "none");
cresce("#ti1", 18.95, .35, 1.4, eo); cresce("#ti2", 19.07, .35, 1.4, eo); risca("#ris4", 19.3, .45);

/* ===== P5 20,2–24,6: data e hora ===== */
cla(20.18, .25); tl.set("#p5", { opacity: 1 }, 20.1);
cut(20.2, -1150, -800, 1.25, -4); cam(20.2, .3, -1150, -800, 1.0, 0, eo);
tl.fromTo("#esc", { scale: 0 }, { scale: 1, duration: .45, ease: eo }, 20.2);
cortina("#d01", 20.35, .35); cortina("#m01", 20.75, .4); digita("#sexta", 21.3, .35);
cam(20.42, .38, -1290, -1000, 1.5, 3, io); cam(20.78, .42, -960, -800, 1.45, -3, io); cam(21.18, .5, -1150, -690, 1.0, 0, io);
cam(21.9, .3, -1150, -480, 1.12, 0, "power4.in"); cam(22.2, .45, -1150, -560, 1.0, 0, eo);
cortina("#hpin", 21.98, .35); tl.fromTo("#hora", { scale: 1.9, opacity: 0 }, { scale: 1, opacity: 1, duration: .3, ease: "power4.in" }, 21.9);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -16, 12, -6, 0], y: [0, 12, -9, 4, 0] }, duration: .3, immediateRender: false }, 22.2);
tl.fromTo("#bras", { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: .4, ease: eo }, 23.2);
cam(22.7, .5, -1150, -575, 1.02, 0, "none"); cam(23.65, .6, -1150, -23, .66, 0, io); cam(24.25, .35, -1150, -14, .67, 0, "none");

/* ===== 24,6–30,45: larga a rabanada / 2027 começa com clássico / e começa aqui ===== */
const bate = (q, t, x, y, e = eo) => tl.fromTo(q, { x, y, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .32, ease: e }, t);
const tela = (id, a, b, im) => { ver(id, a, b); tl.fromTo(id + " img", { scale: 1.18 }, { scale: 1, duration: b - a + .1, ease: po, immediateRender: false }, a); };
cla(24.56, .22); ver("#m1", 24.58, 25.62); bate("#r1", 24.6, -700, 0); tl.fromTo("#r2f", { scaleX: 0 }, { scaleX: 1, duration: .3, ease: eo }, 24.86); tl.fromTo("#r2", { rotation: -9, scale: .4, opacity: 0 }, { rotation: 0, scale: 1, opacity: 1, duration: .42, ease: "back.out(2.2)" }, 24.94);
neg(25.58, .08); tela("#m2", 25.62, 26.1); tl.fromTo("#vem", { scale: 1.7, opacity: 0 }, { scale: 1, opacity: 1, duration: .16, ease: "power3.in" }, 25.62);
bloco(25.98, [1, 2, 4]); tela("#m0", 26.1, 27.4); bate("#a20", 26.15, 0, -900); bate("#a27", 26.8, 0, 900);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -16, 12, -6, 0], y: [0, 12, -9, 4, 0] }, duration: .3, immediateRender: false }, 26.9);
tl.fromTo("#m0", { scale: 1 }, { scale: 1.06, duration: 1.2, ease: "none" }, 26.2);
cla(27.38, .18); tela("#m3", 27.4, 27.82); neg(27.8, .07); tela("#m4", 27.82, 28.16); bloco(28.02, [1, 2, 4]);
OFF = 28.15 - B(48);
// visão geral inclinada
ver("#p1", B(48), 23.62); ver("#p2", B(48), 23.62); ver("#p3", B(48), 23.62); ver("#p3n2", B(48), 23.62); ver("#p4", B(48), 23.62);
cut(B(48), 60, 330, .5, 16); cam(B(48), .72, 0, 100, .74, 9, eo); cam(23.36, .24, 0, 0, 1.5, 4, "power3.in");

OFF = 0; neg(29.1, .08); ver("#m5", 29.14, 30.46); bate("#q1", 29.16, -600, 0); cortina("#qp", 29.44, .35); tl.fromTo("#q2", { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: "power4.in" }, 29.4);
tl.fromTo("#m5", { scale: 1 }, { scale: 1.08, duration: .9, ease: "none" }, 29.55);
OFF = 6.9;

/* ===== P7 23,58–27,5: cartela final ===== */
ver("#p7", 23.5); bloco(23.46, [4, 3, 2, 0]); cla(23.74, .3);
cut(23.58, 0, -2700, 1.12, 0); cam(23.58, .7, 0, -2700, 1, 0, eo); cam(24.3, 3.2, 0, -2700, 1.012, 0, "none");
tl.set("#mosca", { opacity: 0 }, 23.55);
tl.fromTo("#f7g", { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: "power4.in" }, 23.55);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -20, 15, -8, 4, 0], y: [0, 16, -12, 6, -2, 0] }, duration: .4, immediateRender: false }, 23.75);
tl.fromTo("#f7p", { scale: .2 }, { scale: 1, duration: .45, ease: eo }, 23.58); tl.fromTo("#f7a", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: .3, ease: eo }, 23.58);
cortina("#f7pin", 23.9, .4); tl.fromTo("#f7k", { opacity: 0, scale: 1.5 }, { opacity: 1, scale: 1, duration: .25, ease: "power3.in" }, 23.85); tl.fromTo("#f7d", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: .3, ease: eo }, 24.05);
tl.fromTo("#f7m,#f7l", { scale: .3 }, { scale: 1, duration: .7, ease: eo }, 23.7);
tl.fromTo("#f7c", { x: -500 }, { x: 0, duration: .55, ease: eo }, 23.85); tl.fromTo("#f7w", { x: 500 }, { x: 0, duration: .55, ease: eo }, 23.92);
tl.fromTo("#f7t", { clipPath: "inset(0% 0% 100% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: .5, ease: eo }, 24.0);
tl.fromTo("#f7c,#f7w", { y: 0 }, { y: -14, duration: 3, ease: "none", immediateRender: false }, 24.5);

OFF = 0;
/* ===== papel vivo: grão e papel trocam 12x por segundo ===== */
const R = [0, -70, 40, -120, 90, -30, 110, -90, 20, 60, -50, 0], Q = [0, 60, -90, 30, -50, 100, -20, 70, -110, 10, 40, 0];
tl.fromTo("#grao", { x: 0, y: 0 }, { keyframes: { x: R, y: Q }, duration: 1, ease: "steps(12)", repeat: Math.ceil(FIM) - 1 }, 0);
tl.set({}, {}, FIM);
window.__timelines["main"] = real;
