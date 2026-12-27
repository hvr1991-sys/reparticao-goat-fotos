/* Tempos em segundos. Batida da trilha: 0,28 + 0,466·k; golpe final em 23,75 ("GOAT"). Voz começa em 0,25. */
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const FIM = 27.5, B = k => +(0.28 + 0.466 * k).toFixed(3);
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
ver("#p1", 0, 3.15);
cut(0, 0, -130, .95, 0);
gsap.set("#clas,#sico", { opacity: 0 });
tl.fromTo("#ano", { x: -700, scale: .8 }, { x: 0, scale: 1, duration: .32, ease: eo }, 0);
tl.fromTo("#novo", { x: 800, scale: .8 }, { x: 0, scale: 1, duration: .32, ease: eo }, .1);
tl.fromTo("#p1mapa", { scale: .25 }, { scale: 1.06, duration: .7, ease: eo }, .12);
tl.to("#p1mapa", { scale: 1.2, duration: 2, ease: "none" }, 1.2);
tl.fromTo("#p1cr", { scale: 0, rotation: -14, y: 260 }, { scale: 1, rotation: 0, y: 0, duration: .5, ease: "back.out(1.3)" }, B(1) - .06);
cortina("#p1pin", B(1) + .25, .4);
cam(B(1) - .1, .6, 0, 40, 1, -2, io);
cam(B(2) + .1, .8, -20, -20, 1.18, 3, "power2.inOut");
// clássico: troca seca das letras com blocos na batida
bloco(B(4) - .13, [0, 2, 3, 5]);
some("#ano,#novo", B(4) - .02); tl.set("#clas,#sico", { opacity: 1 }, B(4) - .02);
tl.fromTo("#clas", { x: -130 }, { x: 0, duration: .5, ease: eo, immediateRender: false }, B(4)); tl.fromTo("#sico", { x: 150 }, { x: 0, duration: .5, ease: eo, immediateRender: false }, B(4));
cut(B(4), 0, -10, 1.12, -3); cam(B(4), .7, 0, 60, .94, 0, eo);
gsap.set("#p1ver", { opacity: 0 });
cresce("#p1lua", B(4) + .1, .5, .2); tl.fromTo("#p1vs", { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: .4, ease: eo }, B(4) + .2);
pess(B(5) - .1); cam(B(5) + .05, .45, 0, 330, 1.5, -6, "power2.in"); cla(B(6) - .08, .22);

/* ===== P2 3,08–6,4: campo gira, craques, escudos ===== */
ver("#p2", 3.0, 6.36);
cla(.0, .16); cut(3.0, 0, 1900, 2.3, -96);
risca("#campo .d", 2.98, .55, .035);
cam(3.02, 1.0, 0, 1900, .585, -86, eo); cortina("#p2ln", 3.2, .4); cortina("#p2lh", B(8) + .1, .4); some("#p2ln,#p2lh", B(9) + .2);
tl.fromTo("#p2mapa", { scale: 0 }, { scale: 1, duration: .55, ease: eo }, 3.06);
tl.fromTo("#p2n", { scale: 0 }, { scale: 1, duration: .45, ease: "back.out(1.6)" }, 3.14);
tl.fromTo("#p2lua", { scale: 0 }, { scale: 1, duration: .55, ease: eo }, B(8) - .1);
tl.fromTo("#p2h", { scale: 0 }, { scale: 1, duration: .45, ease: "back.out(1.6)" }, B(8) - .04);
cam(B(8), .5, 0, 1900, .62, -80, "power2.inOut");
cam(B(9), .62, 0, 2110, .94, 0, "expo.inOut");
tl.to("#p2n", { x: -40, y: -900, scale: 1.5, duration: .5, ease: "power3.in" }, B(9) + .08); tl.to("#p2h", { x: 60, y: 1300, scale: 1.5, duration: .5, ease: "power3.in" }, B(9) + .08);
some("#p2n,#p2h", B(9) + .6);
cresce("#p2en", B(9) + .3, .45, 1.5, eo); cresce("#p2eh", B(9) + .4, .45, 1.5, eo);
tl.fromTo("#vs1", { x: -330, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: eo }, B(9) + .34); tl.fromTo("#vs2", { x: 330, opacity: 0 }, { x: 0, opacity: 1, duration: .5, ease: eo }, B(9) + .34);
tl.fromTo("#p2t", { opacity: 0 }, { opacity: 1, duration: .01 }, B(10)); cortina("#p2pin", B(10), .4); digita("#derbi", B(10), .3);
cortina("#riade", 5.68, .35);
cam(B(10) + .35, 1.1, 0, 2090, 1.0, 0, "none");

/* ===== P3 6,34–9,55: jornal do líder ===== */
ver("#p3", 6.3, 9.62); ver("#p3n2", B(20) - .02, 11.95);
cla(B(13) - .02, .22);
cut(6.34, 1120, -60, .5, 5); cam(6.34, .55, 1120, -190, .92, -1.5, eo);
reta("#p3 .r", 6.4, .6); cortina("#p3nome", 6.62, .5);
tl.fromTo("#p3m", { y: 300 }, { y: 0, duration: .6, ease: eo }, 6.5); cresce("#p3a", 6.9, .4, .3); cresce("#p3esc", 7.3, .4, 0);
cam(6.95, .8, 1110, -300, 1.0, 1.2, "power2.inOut");
digita("#lider", 7.32, .22); risca("#ris1", 7.45, .5);
some("#p3tx,#p3a", 7.9); cam(7.7, .5, 1120, 780, 1.04, 0, io);
cresce("#ov1", 7.86, .4, .6); cresce("#p3n", 8.12, .45, 1.6, eo);
cresce("#p3b", 8.0, .4, .5, eo); cresce("#p3c", 8.1, .4, .5, eo); risca("#ris2", 8.7, .5);
cam(8.3, .9, 1120, 860, 1.08, -1.5, "power2.inOut");
bloco(B(20) - .2);
/* 9,6–11,9: vice */
cut(B(20) - .02, 1180, 2200, 1.5, 5); cam(B(20) - .02, .6, 1120, 2080, .96, 0, eo);
reta("#p3n2 .r", 9.55, .5); tl.fromTo("#p3mp", { scale: .3 }, { scale: 1, duration: .6, ease: eo }, 9.55); cortina("#p3nn", 9.72, .45);
tl.fromTo("#p3f", { y: 420, scale: .9 }, { y: 0, scale: 1, duration: .55, ease: eo }, 9.6);
digita("#vice", B(21), .2); cam(10.2, .72, 1120, 2100, 1.03, -1.2, "none"); risca("#ris3", B(21) + .1, .5); cresce("#p3esc2", B(21) + .1, .4, 0); cresce("#p3d", 10.7, .4, .3);
cresce("#ov2", 11.0, .4, .6);
cam(10.95, .55, 1100, 2640, 1.06, 0, io);

/* ===== P4 11,93–16,2: se vencer, tudo igual ===== */
ver("#p4", 11.88, 21.25);
gsap.set("#v43", { opacity: 0 }); gsap.set("#p5", { opacity: 0 });
bloco(11.8, [1, 3, 5]);
cut(11.92, -1150, 480, 1.9, 9); cam(11.92, .75, -1150, 433, .9, 0, eo);
tl.fromTo("#p4cr", { y: 160 }, { y: 0, duration: .6, ease: eo }, 11.92);
reta(".q4", 11.95, .6); digita("#seo", 11.98, .22); digita("#vencer", 12.36, .3);
tl.fromTo("#cxa", { clipPath: "inset(0% 50% 100% 50%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: .5, ease: eo }, 12.5);
cresce("#ta", 12.7, .35, .8, eo); cresce("#tb", 12.85, .35, .8, eo);
cresce("#g1", 13.0, .4, .4); cresce("#g2", 13.15, .4, .4); cresce("#g3", 13.3, .4, .4);
tl.fromTo("#cap1,#cap2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .4, stagger: .1, ease: po }, 13.2);
roda("#g1", 13.8, 21.2, .7); roda("#g2", 14.15, 21.2, .7); roda("#g3", 14.0, 21.2, .7);
risca("#circ1", 13.7, .45); cam(12.7, .9, -1150, 405, .935, 0, "none");
cam(13.62, .5, -1390, 180, 1.34, 0, io);
cam(14.2, .5, -910, 180, 1.4, 0, io);
risca("#circ2", 14.6, .45);
some("#v40", B(31)); tl.set("#v43", { opacity: 1 }, B(31)); tl.fromTo("#v43", { scale: 1.7 }, { scale: 1, duration: .4, ease: eo, immediateRender: false }, B(31)); neg(B(31) - .02, .07);
cam(15.12, .5, -1150, 433, .9, 0, io);
cresce("#ti1", B(32), .35, 1.4, eo); cresce("#ti2", B(32) + .12, .35, 1.4, eo); risca("#ris4", 15.4, .45);

/* ===== P5 16,2–21,2: data e hora ===== */
cla(B(34) - .06, .25); tl.set("#p5", { opacity: 1 }, 16.0);
cut(B(34) - .03, -1150, -800, 1.25, -4); cam(B(34) - .03, .7, -1150, -800, 1.0, 0, eo);
tl.fromTo("#esc", { scale: 0 }, { scale: 1, duration: .5, ease: eo }, 16.15);
cortina("#d01", 16.72, .35); cortina("#m01", 17.3, .4);
digita("#sexta", 18.0, .4); cam(16.55, .45, -1290, -1000, 1.6, 3, io); cam(17.12, .5, -960, -800, 1.55, -3, io); cam(17.72, .55, -1150, -690, 1.0, 0, io); cam(18.4, .5, -1150, -700, 1.04, 0, 'none'); cam(18.92, .32, -1150, -480, 1.12, 0, 'power4.in'); cam(19.24, .45, -1150, -560, 1.0, 0, eo);
cortina("#hpin", 19.02, .35); tl.fromTo("#hora", { scale: 1.9, opacity: 0 }, { scale: 1, opacity: 1, duration: .32, ease: "power4.in" }, 18.92);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -16, 12, -6, 0], y: [0, 12, -9, 4, 0] }, duration: .3, immediateRender: false }, 19.24);
tl.fromTo("#bras", { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: .4, ease: eo }, 20.1);
cam(19.75, .75, -1150, -23, .66, 0, io); cam(20.5, .75, -1150, -14, .67, 0, "none");

/* ===== montagem 21,25–23,58 ===== */
const tela = (id, a, b, im) => { ver(id, a, b); tl.fromTo(id + " img", { scale: 1.18 }, { scale: 1, duration: b - a + .1, ease: po, immediateRender: false }, a); };
cla(21.22, .22); tela("#m1", 21.25, 21.6); tela("#m2", 21.6, B(47) - .02); neg(B(47) - .06, .08);
tela("#m3", B(47) - .02, 22.42); tela("#m4", 22.42, B(48) + .06); bloco(B(48) - .14, [1, 2, 4]);
// visão geral inclinada
ver("#p1", B(48), 23.62); ver("#p2", B(48), 23.62); ver("#p3", B(48), 23.62); ver("#p3n2", B(48), 23.62); ver("#p4", B(48), 23.62);
tl.set("#p1ver", { opacity: 1 }, B(48));
cut(B(48), 60, 330, .5, 16); cam(B(48), .72, 0, 100, .74, 9, eo); cam(23.36, .24, 0, 0, 1.5, 4, "power3.in");

/* ===== P7 23,58–27,5: cartela final ===== */
ver("#p7", 23.5); bloco(23.46, [4, 3, 2, 0]); cla(23.74, .3);
cut(23.58, 0, -2700, 1.12, 0); cam(23.58, .7, 0, -2700, 1, 0, eo); cam(24.3, 3.2, 0, -2700, 1.012, 0, "none");
tl.set("#mosca", { opacity: 0 }, 23.55);
tl.fromTo("#f7g", { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: "power4.in" }, 23.55);
tl.fromTo("#mao", { x: 0, y: 0 }, { keyframes: { x: [0, -20, 15, -8, 4, 0], y: [0, 16, -12, 6, -2, 0] }, duration: .4, immediateRender: false }, 23.75);
tl.fromTo("#f7p", { scale: .2 }, { scale: 1, duration: .45, ease: eo }, 23.58); tl.fromTo("#f7a", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: .3, ease: eo }, 23.58);
tl.fromTo("#f7m,#f7l", { scale: .3 }, { scale: 1, duration: .7, ease: eo }, 23.7);
tl.fromTo("#f7c", { x: -500 }, { x: 0, duration: .55, ease: eo }, 23.85); tl.fromTo("#f7w", { x: 500 }, { x: 0, duration: .55, ease: eo }, 23.92);
tl.fromTo("#f7t", { clipPath: "inset(0% 0% 100% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: .5, ease: eo }, 24.0);
tl.fromTo("#f7c,#f7w", { y: 0 }, { y: -14, duration: 3, ease: "none", immediateRender: false }, 24.5);

/* ===== papel vivo: grão e papel trocam 12x por segundo ===== */
const R = [0, -70, 40, -120, 90, -30, 110, -90, 20, 60, -50, 0], Q = [0, 60, -90, 30, -50, 100, -20, 70, -110, 10, 40, 0];
tl.fromTo("#grao", { x: 0, y: 0 }, { keyframes: { x: R, y: Q }, duration: 1, ease: "steps(12)", repeat: Math.ceil(FIM) - 1 }, 0);
tl.set({}, {}, FIM);
window.__timelines["main"] = tl;
