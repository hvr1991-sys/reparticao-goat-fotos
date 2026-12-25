window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const ft = (s, a, b, t) => tl.fromTo(s, a, { ...b, immediateRender: false }, t);
const poe = (s, p, t) => tl.set(s, p, t), ve = (s, a, b) => { poe(s, { visibility: "visible" }, a); poe(s, { visibility: "hidden" }, b); };
const treme = (t, f, s) => { let r = 7; for (let i = 0; i < 6; i++) { r = (r * 16807) % 2147483647; const k = f * (1 - i / 6); poe(s, { scale: i == 5 ? 1 : 1 + k / 420, x: i == 5 ? 0 : ((r % 200) / 100 - 1) * k, y: i == 5 ? 0 : (((r >> 8) % 200) / 100 - 1) * k }, t + i * 0.034); } };
// quadros dos gols, um por 1/30 s
const QD = [...Array(90)].map((_, i) => { const im = new Image(); im.src = `quadros/${String(i).padStart(3, "0")}.jpg`; return im; });
window.__pronto = Promise.all(QD.map((i) => i.decode()));
const fx = $("#filme").getContext("2d");
// 10, 9, 8: o gol em tela cheia; empurrão de câmera na finalização e outro na comemoração
ve("#gols", 0, 3);
[10, 9, 8].forEach((n, i) => {
  ve("#c" + n, i, i + 1); ve("#g" + n, i, i + 1); treme(i, 16, "#gols");
  ft("#c" + n + " .alg", { scale: i ? 1.55 : 1.22, opacity: i ? 0 : 1, filter: `blur(${i ? 14 : 0}px)` }, { scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.2, stagger: 0.04, ease: "expo.out" }, i);
  ft("#c" + n, { y: 0 }, { y: -14, duration: 0.8, ease: "none" }, i + 0.2);
  ft("#g" + n, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.22, ease: "expo.out" }, i + 0.04);
  ft("#filme", { scale: 1.12 }, { scale: 1.02, duration: 0.25, ease: "expo.out" }, i); ft("#filme", { scale: 1.02 }, { scale: 1.06, duration: 0.38, ease: "none" }, i + 0.25);
  ft("#filme", { scale: 1.18 }, { scale: 1.04, duration: 0.366, ease: "expo.out" }, i + 19 / 30); ft("#clarao", { opacity: 0.45 }, { opacity: 0, duration: 0.2, ease: "power2.out" }, i + 19 / 30);
});
// quadrados que cobrem o último gol e abrem o fundo marfim
const cx = $("#px").getContext("2d"), N = 90, ord = []; let sd = 11; for (let i = 0; i < 264; i++) { sd = (sd * 16807) % 2147483647; ord.push((sd % 1000) / 1000); }
const pinta = () => {
  const t = tl.time(); if (t < 3) fx.drawImage(QD[Math.min(89, Math.floor(t * 30 + 0.01))], 0, 0);
  cx.clearRect(0, 0, 1080, 1920); const [a, m, z] = [2.8, 3, 3.17];
  if (t > a && t < z) { const p = t < m ? (t - a) / (m - a) : 1 - (t - m) / (z - m); cx.fillStyle = "#f1eee7"; for (let i = 0; i < 264; i++) { const x = i % 12, y = (i / 12) | 0, k = t < m ? ord[i] * 0.6 + 0.4 * Math.abs(y - 10.5) / 11 : ord[i]; if (k < p * 1.02) cx.fillRect(x * N, y * N - 30, N + 1, N + 1); } }
};
// 7 a 1: fundo marfim, número preto atrás do Cristiano, fotos trocando cada vez mais rápido e a barra carregando de 2026 a 2027
ve("#fim", 3, 99); poe("#mosca", { filter: "brightness(0)", top: 150, right: 56 }, 3);
for (const id of new Set(SETE)) poe("#p" + id, { visibility: "hidden" }, 3);
SETE.forEach((id, i) => { const t = T7[i]; if (i) poe("#p" + SETE[i - 1], { visibility: "hidden" }, t); poe("#p" + id, { visibility: "visible" }, t); if (i < 12 || i == SETE.length - 1) ft("#p" + id, { scale: 1.035 }, { scale: 1, duration: 0.2, ease: "power3.out" }, t); else poe("#p" + id, { scale: 1 }, t); });
for (let n = 7; n > 0; n--) { const t = 10 - n; ve("#c" + n, t, t + 1); ft(`#c${n} .alg`, { y: 170, clipPath: "inset(0% -5% 100% -5%)" }, { y: 0, clipPath: "inset(0% -5% 0% -5%)", duration: 0.26, ease: "expo.out" }, t); ft(`#c${n} .alg`, { y: 0, clipPath: "inset(0% -5% 0% -5%)" }, { y: -120, clipPath: "inset(100% -5% 0% -5%)", duration: 0.12, ease: "power3.in" }, t + 0.88); }
// a barra dá um passo a cada número e chega a 100% aos 10 s
const c = { v: 0 }, mostra = () => { $("#pct").textContent = Math.round(c.v * 100) + "%"; $("#barra i").style.transform = `scaleX(${c.v})`; };
for (let i = 0; i < 7; i++) tl.fromTo(c, { v: i / 7 }, { v: (i + 1) / 7, duration: 1, ease: i == 6 ? "power2.in" : "power1.inOut", immediateRender: false, onUpdate: mostra }, 3 + i);
poe("#barra,#de,#ate,#pct", { opacity: 1 }, 3);
// 2027: a barra cheia encolhe e vira o fio amarelo embaixo do "Feliz"
poe("#de,#ate,#pct", { opacity: 0 }, 10.06);
ft("#barra", { top: 1600, left: 56, width: 968, height: 30, borderWidth: 4 }, { top: 766, left: 56, width: 432, height: 6, borderWidth: 0, duration: 0.6, ease: "expo.inOut" }, 10.06);
$$(".dg").forEach((d, i) => { poe(d, { clipPath: "inset(0% -5% 100% -5%)" }, 3); ft(d, { y: 150, clipPath: "inset(0% -5% 100% -5%)" }, { y: 0, clipPath: "inset(0% -5% 0% -5%)", duration: 0.4, ease: "expo.out" }, 10 + i * 0.07); });
ft("#palco", { scale: 1 }, { scale: 1.012, duration: 7, ease: "none" }, 3); treme(10, 9, "#fim"); ft("#palco", { scale: 1.03 }, { scale: 1.012, duration: 0.5, ease: "expo.out" }, 10); ft("#palco", { scale: 1.012 }, { scale: 1.024, duration: 5.5, ease: "sine.out" }, 10.5);
poe("#feliz span,#ano span,#arroba", { opacity: 0 }, 3);
poe("#feliz span", { opacity: 1 }, 10.5); ft("#feliz span", { y: 330 }, { y: 0, duration: 0.7, ease: "expo.out" }, 10.5);
poe("#ano span", { opacity: 1 }, 11.5); ft("#ano span", { y: 230 }, { y: 0, duration: 0.8, ease: "expo.out" }, 11.5);
ft("#arroba", { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out" }, 12.3);
tl.set({}, {}, 16); tl.eventCallback("onUpdate", pinta); window.__timelines.main = tl;
window.__seek = (t) => { tl.time(t, false); pinta(); };
