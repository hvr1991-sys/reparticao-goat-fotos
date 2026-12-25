window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), BT = 60 / 128, $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const ft = (s, a, b, t) => tl.fromTo(s, a, { ...b, duration: (b.duration ?? 1) * BT, stagger: b.stagger ? b.stagger * BT : 0, immediateRender: false }, t * BT);
const poe = (s, p, t) => tl.set(s, p, t * BT), ve = (s, a, b) => { poe(s, { visibility: "visible" }, a); poe(s, { visibility: "hidden" }, b); };
const clarao = (t, f = 0.7, d = 0.5) => ft("#clarao", { opacity: f }, { opacity: 0, duration: d, ease: "power2.out" }, t);
const digita = (e, t, d = 0.35) => { const s = e.textContent, o = { v: 0 }; e.style.minWidth = "0"; tl.fromTo(o, { v: 0 }, { v: s.length, duration: d * BT, ease: "none", immediateRender: false, onUpdate: () => { e.textContent = s.slice(0, Math.ceil(o.v)) || " "; } }, t * BT); };
const treme = (t, f = 18, s = "#root") => { let r = 7; for (let i = 0; i < 6; i++) { r = (r * 16807) % 2147483647; const k = f * (1 - i / 6); poe(s, { scale: i == 5 ? 1 : 1 + k / 420, x: i == 5 ? 0 : ((r % 200) / 100 - 1) * k, y: i == 5 ? 0 : (((r >> 8) % 200) / 100 - 1) * k }, t + i * 0.075); } };
// letra que chega com rastro vertical borrado
const bate = (s, t, dy = 260, st = 0.07, d = 0.55) => ft(s, { y: dy, opacity: 0, scaleY: 1.9, filter: "blur(16px)" }, { y: 0, opacity: 1, scaleY: 1, filter: "blur(0px)", duration: d, stagger: st, ease: "expo.out" }, t);

// fotos cheias: empurrão de câmera do começo ao fim e giro curto na entrada
for (const [n, a, b, z0, z1, g] of FOTOS) {
  ve("#f-" + n, a, b); ft(`#f-${n} img`, { scale: z0 }, { scale: z1, duration: b - a, ease: "none" }, a);
  if (g) ft(`#f-${n} .gira`, { rotation: g, scale: Math.abs(g) > 45 ? 1.9 : 1.22, filter: "blur(10px)" }, { rotation: 0, scale: 1, filter: "blur(0px)", duration: Math.min(0.3, (b - a) * 0.6), ease: "expo.out" }, a);
  else ft(`#f-${n} .gira`, { scale: 1.16, filter: "blur(6px)" }, { scale: 1, filter: "blur(0px)", duration: 0.22, ease: "expo.out" }, a);
  digita($(`#f-${n} .etq`), a, Math.min(0.16, (b - a) * 0.4));
}
// abertura: 2026 bate logo no começo e se desfaz em pixel
bate("#abre .lt", 0, -420, 0.04, 0.4); clarao(0.12, 0.55, 0.4); treme(0.2, 22); ft("#abre", { scale: 1 }, { scale: 1.12, duration: 1.5, ease: "none" }, 0.5); poe("#abre", { visibility: "hidden" }, 2);
// pixels: quadrados que cobrem e descobrem a tela
const cx = $("#px").getContext("2d"), cc = $("#cf").getContext("2d"), N = 90, ord = []; let sd = 11; for (let i = 0; i < 264; i++) { sd = (sd * 16807) % 2147483647; ord.push((sd % 1000) / 1000); }
const PX = [[1.55, 2, 2.35, "#FFD318"], [9.7, 10, 10.25, "#f2f0ea"], [13.75, 14, 14.25, "#FFD318"], [21.55, 22, 22.3, "#FFD318"]];
const pinta = () => { cx.clearRect(0, 0, 1080, 1920); const b = tl.time() / BT; for (const [a, m, z, c] of PX) if (b > a && b < z) { const p = b < m ? (b - a) / (m - a) : 1 - (b - m) / (z - m); cx.fillStyle = c; for (let i = 0; i < 264; i++) { const x = i % 12, y = (i / 12) | 0, k = b < m ? ord[i] * 0.6 + 0.4 * Math.abs(y - 10.5) / 11 : ord[i]; if (k < p * 1.02) cx.fillRect(x * N, y * N - 30, N + 1, N + 1); } } confete(b); };
// 1 · SAUDI PRO LEAGUE
ve("#spl", 3, 5); bate("#sa", 3, -420); bate("#sb", 3.15, 420); ft("#spR", { y: 900, scale: 1.1 }, { y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 3); ft("#spR", { scale: 1 }, { scale: 1.07, duration: 1.4, ease: "none", transformOrigin: "50% 100%" }, 3.6);
ft("#sa", { x: 0 }, { x: -14, duration: 1.4, ease: "none" }, 3.6); ft("#sb", { x: 0 }, { x: 14, duration: 1.4, ease: "none" }, 3.6); treme(3.1, 12);
// 2 · BUNDESLIGA: palavra maior que a tela correndo
ve("#bun", 6, 8); ft("#bw", { x: 760 }, { x: -2820, duration: 2.0, ease: "power1.inOut" }, 6); ft("#buR", { y: 1300 }, { y: 0, duration: 0.6, ease: "expo.out" }, 6); ft("#buR", { scale: 1 }, { scale: 1.08, duration: 1.4, ease: "none", transformOrigin: "50% 100%" }, 6.6);
poe("#bun", { filter: "invert(1)" }, 7); poe("#bun", { filter: "none" }, 7.16); 
// 3 · SÉRIE B: quadros com alças trocando de imagem
ve("#ser", 11, 13); bate("#st .lt", 11, 300, 0.05); [0, 1, 2, 3].forEach((i) => { ft("#k" + i, { scale: 0, rotation: i % 2 ? 9 : -9 }, { scale: 1, rotation: 0, duration: 0.45, ease: "back.out(1.6)" }, 11.1 + i * 0.2); poe(`#k${i} .tr`, { opacity: 0 }, 11); poe(`#k${i} .tr`, { opacity: 1 }, 12 + i * 0.25); ft("#k" + i, { scale: 1 }, { scale: 1.06, duration: 0.12, yoyo: true, repeat: 1 }, 12 + i * 0.25); });
// 4 · NWSL: letras espalhadas que se juntam
ve("#nws", 15, 17); ft("#nwR", { x: -900, rotation: -10 }, { x: 0, rotation: 0, duration: 0.55, ease: "expo.out" }, 15); ft("#nwR", { x: 0 }, { x: 30, duration: 1.4, ease: "none" }, 15.55);
const NW = ["#nN", "#nW", "#nS", "#nL"], ES = 0.77, lw = NW.map((s) => $(s).offsetWidth * ES), so = lw.reduce((p, q) => p + q, 0); let nx = (1080 - so) / 2;
[[40, 300], [650, 560], [50, 1180], [790, 1130]].forEach(([x, y], i) => { const s = NW[i], fx = nx; nx += lw[i]; poe(s, { opacity: 0, transformOrigin: "0 0" }, 15); ft(s, { x, y: y + 260, opacity: 0, scaleY: 2, filter: "blur(16px)" }, { x, y, opacity: 1, scaleY: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, 15.02 + i * 0.16); ft(s, { x, y, scale: 1 }, { x: fx, y: 1530, scale: ES, duration: 0.42, ease: "expo.inOut" }, 16); });
poe("#nws", { filter: "invert(1)" }, 16.42); poe("#nws", { filter: "none" }, 16.58); treme(16.45, 10);
// 5 · CURAÇAO: vista explodida
ve("#cur", 19, 21); bate("#cw .lt", 19, -300, 0.045); ft(".fat", { y: 1300 }, { y: 0, duration: 0.5, ease: "expo.out" }, 19);
[-185, -80, 15, 105].forEach((y, i) => { ft("#ft" + i, { y: 0 }, { y, duration: 0.45, ease: "expo.inOut" }, 19.65); ft("#ft" + i, { y }, { y: 0, duration: 0.3, ease: "expo.in" }, 20.65); });
$$(".cu").forEach((e, i) => { poe(e, { opacity: 0 }, 19); poe(e, { opacity: 1 }, 19.95 + i * 0.12); digita(e, 19.95 + i * 0.12, 0.25); poe(e, { opacity: 0 }, 20.65); }); treme(20.94, 12);
// mosca preta sobre fundo claro
for (const [x, y] of [[3, 5], [6, 7], [7.16, 8], [15, 16.42], [16.58, 17], [19, 21]]) { poe("#mosca", { filter: "invert(1)" }, x); poe("#mosca", { filter: "none" }, y); }
// 6 · 2027: o 7 é a camisa do Cristiano; o 202 veste a cor de cada camisa
ve("#fim", 22, 99); clarao(22, 0.9, 0.7); treme(22, 30);
const D = $$(".dg");
SETE.forEach(([id, bg, cor], i) => {
  const t = T7[i], f = T7[i + 1] ?? 99; ve("#p" + id, t, f); poe("#painel", { backgroundColor: bg }, t); poe("#textos", { color: cor }, t); poe("#m" + id, { opacity: 1, outline: "6px solid #FFD318" }, t); poe("#m" + id, { opacity: 0.75, outline: "0px solid #FFD318" }, f);
  if (i < 4) { ft("#p" + id, { scale: 1.09, transformOrigin: "862px 1255px" }, { scale: 1, duration: 0.3, ease: "expo.out" }, t); if (i) treme(t, 9, "#palco"); }
});
ft("#painel", { x: -640 }, { x: 0, duration: 0.45, ease: "expo.out" }, 22.5); poe("#painel", { x: -640 }, 22); ft(".mini", { y: 330 }, { y: 0, duration: 0.5, stagger: 0.03, ease: "expo.out" }, 22.1); poe("#tira", { opacity: 1 }, 22); ft("#tira", { opacity: 1, y: 0 }, { opacity: 0, y: 160, duration: 0.5, ease: "power3.in" }, 28.35);
D.forEach((d, i) => { poe(d, { opacity: 0 }, 22); ft(d, { y: -700, opacity: 0, scaleY: 1.8, filter: "blur(14px)" }, { y: 0, opacity: 1, scaleY: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, 22.55 + i * 0.5); });
poe("#feliz .lt", { opacity: 0 }, 22); bate("#feliz .lt", 27.9, -520, 0.06, 0.5); clarao(28, 0.85, 0.8); treme(28.02, 26);
ft("#alca", { scale: 1.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "expo.out" }, 23.2); poe("#alca", { opacity: 0 }, 28);
ft("#palco", { scale: 1, transformOrigin: "50% 100%" }, { scale: 1.035, duration: 8, ease: "sine.out" }, 28);
poe("#logo,#arroba", { opacity: 0 }, 22); ft("#logo", { y: 90, opacity: 0, filter: "blur(12px)" }, { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }, 29); poe("#arroba", { opacity: 1 }, 29.8); digita($("#arroba"), 29.8, 0.8); poe("#mosca", { opacity: 0 }, 28);
// confete quadrado, no mesmo pixel da vinheta
const CF = [...Array(90)].map(() => { const r = () => ((sd = (sd * 16807) % 2147483647) % 10000) / 10000; return [r() * 1080, r(), 0.6 + r() * 1.3, 12 + r() * 22, r()]; });
function confete(b) { cc.clearRect(0, 0, 1080, 1466); if (b < 28) return; const u = (b - 28) * BT; for (const [x, a, v, s, c] of CF) { const y = -80 - a * 900 + u * 520 * v + 60 * u * u; if (y > 1930 || y < -60) continue; const fl = Math.abs(Math.cos(u * 5 * v + c * 6)); if ((x > 700 && x < 1010 && y > 1020) || (x < 640 && y > 660)) continue; cc.fillStyle = x < 610 ? (c < 0.6 ? "#fff6c9" : "#ffffff") : c < 0.6 ? "#FFD318" : "#f2f0ea"; cc.fillRect(x + Math.sin(u * 2 + c * 9) * 26, y, s, 4 + s * fl); } }
tl.set({}, {}, 36 * BT); tl.eventCallback("onUpdate", pinta); window.__timelines.main = tl;
window.__seek = (t) => { tl.time(t, false); pinta(); };
