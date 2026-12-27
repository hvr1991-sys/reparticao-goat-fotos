window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true }), B = (b) => b * BT, $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
let sem = 7; const rnd = (a, b) => a + (b - a) * ((sem = (sem * 16807) % 2147483647) / 2147483647);
const de = (s, a, b, t, d, ease = "expo.out") => tl.fromTo(s, a, { ...b, duration: B(d), ease, immediateRender: false }, B(t));
const clarao = (t, o) => tl.fromTo("#clarao", { opacity: o }, { opacity: 0, duration: B(0.7), ease: "power2.out", immediateRender: false }, B(t));
const treme = (s, t, f = 14) => { for (let i = 0; i < 6; i++) tl.to(s, { x: i == 5 ? 0 : rnd(-f, f) * (1 - i / 6), y: i == 5 ? 0 : rnd(-f, f) * (1 - i / 6), duration: 0.04, ease: "none" }, B(t) + i * 0.04); };
const gira = (id, t0, t1) => [[".g1", 300], [".g2", -420], [".g3", 700]].forEach(([g, v]) => tl.fromTo(id + " " + g, { rotation: 0, svgOrigin: "0 0" }, { rotation: v, duration: B(t1 - t0), ease: "steps(" + Math.round((t1 - t0) * 6) + ")", immediateRender: false }, B(t0)));
// ---------- 1. ABERTURA (mesmos tempos da referência) ----------
const pos = (s, w, X, Y, Z, r = 0) => gsap.set(s, { width: w, x: X - w / 2, y: Y, z: Z, rotation: r });
pos("#chao1", 9000, 0, 560, -2650); gsap.set("#chao1", { height: 5000 });
pos("#portao", 3300, 0, -1110, -2600); pos("#kombi", 944, 520, 250, -1700);
pos("#to1", 2700, 0, 330, -900); pos("#to2", 2300, 60, 640, -420);
gsap.set("#kombi img", { width: 944 });
const cz = (s, X, Y, Z, r) => gsap.set(s, { xPercent: -50, x: X, y: Y, z: Z, rotation: r });
cz("#k1", -560, 60, -960, -9); cz("#k2", 640, 40, -940, 7); cz("#k3", -330, 330, -480, -6); cz("#k4", 430, 400, -470, 8);
tl.set(["#c2", "#c3"], { autoAlpha: 0 }, 0);
tl.fromTo("#c1 .ceu", { scale: 1.35 }, { scale: 1, duration: B(12), ease: "power1.out" }, 0);
tl.fromTo("#mundo", { z: 1950, y: 0 }, { z: 1880, duration: B(2.3), ease: "none" }, 0);
tl.to("#mundo", { z: 0, duration: B(4.2), ease: "power2.inOut" }, B(2.3));
tl.to("#mundo", { z: -160, x: 60, duration: B(5.5), ease: "power1.out" }, B(6.5));
tl.fromTo("#kombi", { x: 900 }, { x: -40, duration: B(5), ease: "power1.out" }, 0);
tl.fromTo("#g1", { x: 520, y: -160, rotation: 34 }, { x: 0, y: 0, rotation: 24, duration: B(0.5), ease: "back.out(1.5)" }, 0);
tl.fromTo("#g2", { x: -620, y: 260, rotation: -44 }, { x: 0, y: 0, rotation: -24, duration: B(0.55), ease: "back.out(1.5)" }, B(0.08));
tl.to("#g1", { rotation: 27, x: -10, duration: B(1.65), ease: "sine.inOut" }, B(0.6)); tl.to("#g2", { rotation: -27, y: -14, duration: B(1.55), ease: "sine.inOut" }, B(0.65));
tl.to("#g1", { x: 1150, y: 260, rotation: 62, duration: B(0.9), ease: "power3.in" }, B(2.25)); tl.to("#g2", { x: -1250, y: 420, rotation: -66, duration: B(0.9), ease: "power3.in" }, B(2.2));
tl.set(["#g1", "#g2"], { autoAlpha: 0 }, B(3.2));
treme("#palco", 0.12, 12);
tl.to(["#k3", "#k4"], { marginTop: 1500, duration: B(1.1), ease: "power2.in" }, B(5.2));
["#k1", "#k2", "#k3", "#k4"].forEach((k, i) => tl.to(k, { y: "-=26", rotation: "+=" + (i % 2 ? 5 : -5), duration: B(0.5), repeat: 14, yoyo: true, ease: "sine.inOut" }, B(3.6 + i * 0.13)));
["#to1", "#to2"].forEach((k, i) => tl.to(k, { y: "-=18", duration: B(0.5), repeat: 16, yoyo: true, ease: "sine.inOut" }, B(3 + i * 0.25)));
tl.fromTo("#voo", { x: -1150, y: 450 }, { x: 1150, y: 385, duration: B(6.1), ease: "none" }, B(4.4));
tl.fromTo("#voo", { rotation: -1 }, { rotation: 2, duration: B(1), repeat: 5, yoyo: true, ease: "sine.inOut" }, B(4.6));
const ag = (id, x, y, s) => gsap.set(id, { x, y, scale: s });
ag("#ag1", -1400, 960, 0.88); gsap.set([".olho", ".mola"], { scale: 0, transformOrigin: "50% 50%" }); gsap.set(".mola", { scale: 1, scaleY: 0.2, transformOrigin: "50% 100%" });
gsap.set([".mola", ".anx"], { opacity: 0 });
tl.to("#ag1", { x: -240, duration: B(1.5), ease: "power3.out" }, B(5.6)); tl.to("#ag1", { x: -205, duration: B(3), ease: "none" }, B(7.1));
gsap.set("#v1", { x: -640, y: 420, width: 700 }); gsap.set("#v2", { x: 1150, y: 640, width: 700, scaleX: -1 });
tl.to("#v1", { x: -430, duration: B(3), ease: "power2.out" }, B(6)); tl.to("#v2", { x: 900, duration: B(3), ease: "power2.out" }, B(6.2));
tl.to("#ag1 .olho", { scale: 0.45, duration: B(0.25), ease: "back.out(3)" }, B(7.4)); tl.to("#ag1 .olho", { scale: 1, duration: B(0.4), ease: "back.out(2)" }, B(8)); gira("#ag1", 7.4, 12);
const abre = (id, t, dy) => { tl.set([id + " .mola", id + " .anx"], { opacity: 1 }, B(t)); tl.to(id + " .cab", { y: dy, x: -14, rotation: -5, transformOrigin: "35% 62%", duration: B(0.5), ease: "back.out(2.6)" }, B(t)); tl.to(id + " .mola", { scaleY: 1, duration: B(0.5), ease: "back.out(2.6)" }, B(t)); };
abre("#ag1", 8, -190);
tl.to("#ag1 .cab", { y: -165, rotation: -2, duration: B(0.5), repeat: 3, yoyo: true, ease: "sine.inOut" }, B(8.7));
// mergulho no olho-alvo -> tabela
tl.to(["#v1"], { x: -1100, duration: B(1.2), ease: "power2.in" }, B(10.6)); tl.to(["#v2"], { x: 1500, duration: B(1.2), ease: "power2.in" }, B(10.6));
tl.to("#c1", { scale: 22, x: 103, y: 32, duration: B(1.5), ease: "power4.in", transformOrigin: "437px 928px" }, B(10.6));
// ---------- 2. TABELA ----------
tl.set("#c2", { autoAlpha: 1 }, B(12)); tl.set("#c1", { autoAlpha: 0 }, B(12.8)); clarao(12.25, 0.45);
de("#c2", { clipPath: "circle(4% at 50% 50%)" }, { clipPath: "circle(120% at 50% 50%)" }, 11.99, 0.9, "power3.out");
tl.fromTo("#cam2", { scale: 1.35, rotation: 2.5, transformOrigin: "540px 700px" }, { scale: 1, rotation: 0, duration: B(1.1), ease: "expo.out", immediateRender: false }, B(12));
const fimT = FT, ang = [-0.5, 0.45, -0.35, 0.5, -0.45, 0];
ang.forEach((a, i) => tl.to("#cam2", { rotation: a, scale: i == 5 ? 1.02 : 1 + 0.012 * (i % 3), duration: B((fimT - 13.2) / 6), ease: "sine.inOut" }, B(13.2 + ((fimT - 13.2) / 6) * i)));
tl.fromTo("#c2 .ceu", { x: -60 }, { x: 60, duration: B(fimT - 12), ease: "none", immediateRender: false }, B(12));
gsap.set("#poster", { rotation: -0.6 });
["#to3", "#to4"].forEach((k, i) => tl.to(k, { y: -16, duration: B(0.5), repeat: 2 * Math.floor(fimT - 12), yoyo: true, ease: "sine.inOut" }, B(12 + i * 0.25)));
const ks = Object.keys(K);
gsap.set(ks.map((k) => "#r-" + k), { rotation: (i) => [0.35, -0.3, 0.2, -0.4, 0.15][i % 5] });
ks.forEach((k) => { tl.set("#r-" + k, { x: K[k].p[0] % 2 ? 1100 : -1100, zIndex: 20 - K[k].p[0], y: K[k].p[0] * LIN }, 0); });
const cor = (k, on, t) => tl.to("#r-" + k, { backgroundColor: on ? "#FFD318" : "#f6efd9", duration: 0.12 }, t);
for (let r = 1; r <= 14; r++) {
  const t = INI[r], tr = TROCA.includes(r), ult = r == 14, mv = ult ? t + 1 : t + 0.35;
  tl.set("#n" + r, { opacity: 1 }, B(t)); if (r > 1) tl.set("#n" + (r - 1), { opacity: 0 }, B(t));
  de("#n" + r, { scale: 1.7, rotation: r % 2 ? 14 : -14 }, { scale: 1, rotation: 0 }, t, 0.5, "back.out(2)");
  de("#rod", { rotation: r % 2 ? 3 : -9 }, { rotation: -3 }, t, 0.8, "elastic.out(1,.5)");
  if (r > 1) de("#poster", { scale: tr ? 1.045 : 1.022 }, { scale: 1 }, t, tr ? 1.4 : 0.9, "power3.out");
  ks.forEach((k) => {
    const p = K[k].p, q = K[k].q, a = p[r - 1], b = r > 1 ? p[r - 2] : a, el = "#r-" + k;
    if (r == 1) { tl.set(`#p-${k}-1`, { opacity: 1 }, B(12)); de(el, { x: a % 2 ? 1100 : -1100 }, { x: 0 }, 12.2 + a * 0.05, 0.7); return; }
    if (q[r - 1] != q[r - 2]) { let u = r - 1; while (u > 1 && q[u - 1] == q[u - 2]) u--; tl.set(`#p-${k}-${u}`, { opacity: 0 }, B(mv)); tl.set(`#p-${k}-${r}`, { opacity: 1 }, B(mv)); de(`#p-${k}-${r}`, { scale: 1.5 }, { scale: 1 }, mv, 0.4); }
    if (a == b) return;
    const sobe = a < b, d = ult && k == "B04" ? 1 : 0.75;
    tl.set(el, { zIndex: sobe ? 60 + (b - a) : 20 - a }, B(mv));
    tl.to(el, { y: a * LIN, duration: B(d), ease: ult && k == "B04" ? "power4.in" : "power3.inOut" }, B(mv));
    if (sobe) { const g = Math.min(1.05, 1.015 + (b - a) * 0.008); tl.to(el, { scale: g, duration: B(d / 2), ease: "power2.out" }, B(mv)); tl.to(el, { scale: 1, duration: B(d / 2), ease: "power2.in" }, B(mv + d / 2)); }
    const s = (sobe ? "#u-" : "#d-") + k; tl.set(s, { opacity: 1 }, B(mv)); tl.set(s, { opacity: 0 }, B(ult ? FT + 2 : INI[r + 1]));
  });
  const L = ks.find((k) => K[k].p[r - 1] == 0), La = r > 1 && ks.find((k) => K[k].p[r - 2] == 0);
  if (r == 1) cor(L, 1, B(13)); else if (L != La) { cor(La, 0, B(mv)); cor(L, 1, B(mv + (ult ? 0.9 : 0.4))); }
  const ta = r == 1 ? 13 : ult ? t + 2 : t + 0.75, a = "#a" + r;
  tl.set(a, { opacity: 1 }, B(ta)); de(a, { y: 330, rotation: r % 2 ? 9 : -9 }, { y: 0, rotation: r % 2 ? 1.2 : -1.2 }, ta, 0.55, "back.out(1.5)");
  if (!ult) { tl.to(a, { y: 420, rotation: r % 2 ? -8 : 8, duration: B(0.4), ease: "power3.in" }, B(INI[r + 1] + 0.15)); tl.set(a, { opacity: 0 }, B(INI[r + 1] + 0.56)); }
  if (tr && !ult) treme("#poster", mv + 0.75, 9);
  if (ult) { clarao(t + 2, 0.75); treme("#palco", t + 2, 22); }
}
const u = INI[14];
tl.to("#r-B04", { scale: 1.04, duration: B(0.5), ease: "power2.out" }, B(u + 0.4));
// ---------- neve: chega com dezembro (rodada 12) e fica até o fim ----------
$$(".neve i").forEach((e, i) => { const d = rnd(5, 17), x = rnd(-60, 1080), v = rnd(5, 9), t0 = INI[12] + rnd(0, 5); gsap.set(e, { width: d, height: d, x }); tl.set(e, { opacity: rnd(0.7, 1) }, B(t0)); for (let t = t0; t < FIM; t += v) tl.fromTo(e, { y: -40, x }, { y: 1960, x: x + rnd(-120, 120), duration: B(v), ease: "none", immediateRender: false }, B(t)); });
// ---------- 3. FINAL ----------
gsap.set(["#camp", "#t1", "#t2", "#t3"], { y: 1700 }); gsap.set("#voo3", { x: -1000, y: 236 });
tl.set("#c3", { autoAlpha: 1 }, B(FT));
tl.set("#cam2", { transformOrigin: "540px 880px" }, B(FT));
tl.to("#c2", { clipPath: "inset(16.5% 3% 23% 3%)", duration: B(0.5), ease: "power3.out" }, B(FT)); // vira só o cartaz
tl.set("#c2", { clipPath: "inset(16.5% 3% 23% 3%)" }, B(FT + 0.5));
tl.to("#c2", { scale: 0.16, y: 330, rotation: -14, duration: B(1.7), ease: "power3.inOut" }, B(FT + 0.1)); tl.set("#c2", { autoAlpha: 0 }, B(FT + 1.8));
const pux = (s, k, org) => tl.fromTo(s, { scale: k, transformOrigin: org }, { scale: 1, duration: B(2.4), ease: "power3.out", immediateRender: false }, B(FT));
pux("#c3 .ceu", 1.25, "50% 40%"); pux("#portao3", 1.9, "50% 60%"); pux("#to5", 2.6, "50% 0%"); pux("#to6", 3.4, "50% -20%"); 
tl.fromTo("#camp", { y: 1500, rotation: 16 }, { y: 0, rotation: -2.5, duration: B(0.8), ease: "back.out(1.3)", immediateRender: false }, B(FT + 1.5)); clarao(FT + 2, 0.5); treme("#palco", FT + 2.05, 16);
[1, 2, 3].forEach((i) => { const t = FT + 2.5 + i * 0.5, r = [0, -4, 2.5, 5][i]; tl.fromTo("#t" + i, { y: 1300, rotation: r * 4 }, { y: [0, 6, 26, 0][i], rotation: r, duration: B(0.7), ease: "back.out(1.4)", immediateRender: false }, B(t)); tl.to("#t" + i, { rotation: r + 1.6, y: "-=8", duration: B(1), repeat: 11, yoyo: true, ease: "sine.inOut" }, B(t + 0.9)); });
tl.to("#camp", { rotation: -1.3, y: -6, duration: B(2), repeat: 6, yoyo: true, ease: "sine.inOut" }, B(FT + 2.6));
tl.fromTo("#voo3", { x: -1000, y: 236 }, { x: 40, y: 196, duration: B(3), ease: "power1.out", immediateRender: false }, B(FT + 3.6));
tl.to("#voo3", { x: 58, y: 204, rotation: 0.8, duration: B(1.5), repeat: 7, yoyo: true, ease: "sine.inOut" }, B(FT + 6.6));
ag("#ag3", -1100, 1232, 0.68); tl.to("#ag3", { x: 60, duration: B(1.2), ease: "power3.out" }, B(FT + 4.4)); tl.to("#ag3 .olho", { scale: 1, duration: B(0.4), ease: "back.out(2)" }, B(FT + 6)); gira("#ag3", FT + 6, FIM);
gsap.set("#v3", { x: 1100, y: 1050, width: 760, scaleX: -1 }); tl.to("#v3", { x: 880, duration: B(3), ease: "power2.out" }, B(FT + 1));
["#to5", "#to6"].forEach((k, i) => tl.to(k, { y: -16, duration: B(0.5), repeat: 28, yoyo: true, ease: "sine.inOut" }, B(FT + 2.6 + i * 0.25)));
// grão andando como película
tl.fromTo("#grao", { x: -90, y: -90 }, { x: 90, y: 70, duration: B(FIM), ease: "steps(" + Math.round(B(FIM) * 10) + ")" }, 0);
tl.set({}, {}, B(FIM));
window.__timelines["main"] = tl;
