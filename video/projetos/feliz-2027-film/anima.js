window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
// O = atraso somado a tudo o que vem depois dos gols (G = segundos por gol; a contagem 7…1 foi desenhada para começar no 3)
const G = 5, FIMG = 3 * G; let O = 0;
const ft = (s, a, b, t) => tl.fromTo(s, a, { ...b, immediateRender: false }, t + O);
const poe = (s, p, t) => tl.set(s, p, t + O), ve = (s, a, b) => { poe(s, { visibility: "visible" }, a); poe(s, { visibility: "hidden" }, b); };
const treme = (t, f, s) => { let r = 7; for (let i = 0; i < 6; i++) { r = (r * 16807) % 2147483647; const k = f * (1 - i / 6); poe(s, { scale: i == 5 ? 1 : 1 + k / 420, x: i == 5 ? 0 : ((r % 200) / 100 - 1) * k, y: i == 5 ? 0 : (((r >> 8) % 200) / 100 - 1) * k }, t + i * 0.034); } };
// quadros dos gols, um por 1/30 s
const QD = [...Array(FIMG * 30)].map((_, i) => { const im = new Image(); im.src = `quadros/${String(i).padStart(3, "0")}.jpg`; return im; });
window.__pronto = Promise.all(QD.map((i) => i.decode()));
const fx = $("#filme").getContext("2d");
// 10 (gol 990), 9 (991) e 8 (992) = gols que faltam para o 1000: 5 s por gol, finalização inteira e comemoração; o número bate grande e encolhe embaixo da placa, no alto, para não tapar o lance
const CORTE = [2.9, 3.5, 3]; // segundo, dentro de cada gol, em que entra a comemoração (igual ao clipes.sh)
ve("#gols", 0, FIMG);
[10, 9, 8].forEach((n, k) => {
  const i = k * G, q = i + CORTE[k];
  ve("#c" + n, i, i + G); ve("#g" + n, i, i + G); treme(i, 16, "#gols");
  ft("#c" + n + " .alg", { scale: k ? 1.55 : 1.22, opacity: k ? 0 : 1, filter: `blur(${k ? 14 : 0}px)` }, { scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.2, stagger: 0.04, ease: "expo.out" }, i);
  ft("#c" + n + " .falta", { y: -80, opacity: k ? 0 : 1 }, { y: 0, opacity: 1, duration: 0.25, ease: "expo.out" }, i);
  ft("#c" + n, { scale: 1, y: 0 }, { scale: 0.42, y: -690, duration: 0.45, ease: "expo.inOut" }, i + 0.5);
  ft("#g" + n, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.22, ease: "expo.out" }, i + 0.04);
  ft("#filme", { scale: 1.12 }, { scale: 1, duration: 0.3, ease: "expo.out" }, i); ft("#filme", { scale: 1 }, { scale: 1.05, duration: CORTE[k] - 0.3, ease: "none" }, i + 0.3);
  ft("#filme", { scale: 1.16 }, { scale: 1.02, duration: 0.4, ease: "expo.out" }, q); ft("#filme", { scale: 1.02 }, { scale: 1.07, duration: G - CORTE[k] - 0.4, ease: "none" }, q + 0.4);
  ft("#clarao", { opacity: 0.45 }, { opacity: 0, duration: 0.2, ease: "power2.out" }, q);
});
O = FIMG - 3;
// quadrados que cobrem o último gol e abrem o fundo marfim
const cx = $("#px").getContext("2d"), N = 90, ord = []; let sd = 11; for (let i = 0; i < 264; i++) { sd = (sd * 16807) % 2147483647; ord.push((sd % 1000) / 1000); }
const pinta = () => {
  const t = tl.time(); if (t < FIMG) fx.drawImage(QD[Math.min(FIMG * 30 - 1, Math.floor(t * 30 + 0.01))], 0, 0);
  cx.clearRect(0, 0, 1080, 1920); const [a, m, z] = [FIMG - 0.2, FIMG, FIMG + 0.17];
  if (t > a && t < z) { const p = t < m ? (t - a) / (m - a) : 1 - (t - m) / (z - m); cx.fillStyle = "#f1eee7"; for (let i = 0; i < 264; i++) { const x = i % 12, y = (i / 12) | 0, k = t < m ? ord[i] * 0.6 + 0.4 * Math.abs(y - 10.5) / 11 : ord[i]; if (k < p * 1.02) cx.fillRect(x * N, y * N - 30, N + 1, N + 1); } }
};
// 7 a 1: número gigante no centro, Cristiano na frente com o corpo até a base da tela, fotos trocando cada vez mais rápido e a barra de 2026 a 2027
ve("#fim", 3, 10); poe("#mosca", { filter: "brightness(0)", top: 150, right: 56 }, 3);
for (const id of new Set(SETE)) poe("#p" + id, { visibility: "hidden" }, 3);
SETE.forEach((id, i) => { const t = T7[i]; if (i) poe("#p" + SETE[i - 1], { visibility: "hidden" }, t); poe("#p" + id, { visibility: "visible" }, t); if (i < 12) ft("#p" + id, { scale: 1.05 }, { scale: 1, duration: 0.2, ease: "power3.out" }, t); else poe("#p" + id, { scale: 1 }, t); });
for (let n = 7; n > 0; n--) { const t = 10 - n; ve("#c" + n, t, t + 1); ft(`#c${n} .alg`, { scale: 1.25, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.22, ease: "expo.out" }, t); treme(t, 5, "#fim .palco"); }
const c = { v: 0 }, mostra = () => { const n = Math.max(1, 7 - Math.floor(c.v * 7 + 1e-6)); $("#pct").textContent = n > 1 ? `faltam ${n} gols` : "falta 1 gol"; $("#barra i").style.transform = `scaleX(${c.v})`; };
for (let i = 0; i < 7; i++) tl.fromTo(c, { v: i / 7 }, { v: (i + 1) / 7, duration: 1, ease: i == 6 ? "power2.in" : "power1.inOut", immediateRender: false, onUpdate: mostra }, 3 + i + O);
// 10 s, cartaz 1: FELIZ / 20 / 2[7]. Os números batem um a um e as fotos ainda trocam até travar o 7
ve("#c2027", 10, 13); ft("#clarao", { opacity: 0.8 }, { opacity: 0, duration: 0.3, ease: "power2.out" }, 10); treme(10, 14, "#c2027");
$$(".dg").forEach((d, i) => ft(d, { scale: 1.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.26, ease: "expo.out" }, 10 + i * 0.125));
const TK = [10, 10.25, 10.5, 10.75, 11, 11.25];
CARTAZ.forEach((id, i) => { ve("#k" + id, TK[i], TK[i + 1] || 13); ft("#k" + id, { scale: i == 5 ? 1.09 : 1.04 }, { scale: 1, duration: i == 5 ? 0.4 : 0.2, ease: "expo.out" }, TK[i]); });
treme(11.25, 12, "#c2027");
poe("#feliz span", { y: 400 }, 3); ft("#feliz span", { y: 400 }, { y: 0, duration: 0.6, ease: "expo.out" }, 11.25);
// a câmera entra na camisa amarela e sai da camisa do cartaz 2
ft("#zoom", { scale: 1 }, { scale: 1.025, duration: 1.3, ease: "none" }, 11.25);
ft("#zoom", { scale: 1.025, filter: "blur(0px)" }, { scale: 13, filter: "blur(5px)", duration: 0.45, ease: "power3.in" }, 12.55);
// 13 s, cartaz 2: a conta sobe de 992 e trava no 1000 aos 14 s
ve("#c1000", 13, 99); ft("#recuo", { scale: 13, filter: "blur(5px)" }, { scale: 1, filter: "blur(0px)", duration: 0.5, ease: "power3.out" }, 13);
const TM = [13, 13.375, 13.5, 13.6, 13.7, 13.8, 13.87, 13.94, 14];
for (let i = 0; i < 9; i++) ve("#m" + (992 + i), TM[i], TM[i + 1] || 99);
ft("#m1000 .alg", { scale: 1.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.28, ease: "expo.out", stagger: 0.03 }, 14); treme(14, 16, "#c1000"); ft("#clarao", { opacity: 0.6 }, { opacity: 0, duration: 0.3, ease: "power2.out" }, 14);
ft("#p1000", { scale: 1.07 }, { scale: 1, duration: 0.5, ease: "expo.out" }, 14);
poe("#ano span,#arroba", { opacity: 0 }, 3);
poe("#ano .a", { opacity: 1 }, 13.4); ft("#ano .a", { x: -90, clipPath: "inset(0% 100% 0% 0%)" }, { x: 0, clipPath: "inset(0% 0% 0% 0%)", duration: 0.45, ease: "expo.out" }, 13.4);
poe("#ano .b", { opacity: 1 }, 14.25); ft("#ano .b", { y: 120, clipPath: "inset(0% 0% 100% 0%)" }, { y: 0, clipPath: "inset(0% 0% -10% 0%)", duration: 0.6, ease: "expo.out" }, 14.25);
ft("#arroba", { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out" }, 14.9);
ft("#recuo", { scale: 1 }, { scale: 1.02, duration: 3, ease: "sine.out" }, 14.5);
tl.set({}, {}, 17.5 + O); tl.eventCallback("onUpdate", pinta); window.__timelines.main = tl;
window.__seek = (t) => { tl.time(t, false); pinta(); };
