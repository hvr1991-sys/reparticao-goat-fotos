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
ag("#bo1", -1500, 610, 1.03); gsap.set([".olho", ".mola"], { scale: 0, transformOrigin: "50% 50%" }); gsap.set(".mola", { scale: 1, scaleY: 0.2, transformOrigin: "50% 100%" });
gsap.set([".mola", ".anx"], { opacity: 0 });
tl.to("#bo1", { x: -420, duration: B(1.5), ease: "power3.out" }, B(5.6)); tl.to("#bo1", { x: -385, duration: B(3), ease: "none" }, B(7.1));
gsap.set("#v1", { x: -640, y: 420, width: 700 }); gsap.set("#v2", { x: 1150, y: 640, width: 700, scaleX: -1 });
tl.to("#v1", { x: -430, duration: B(3), ease: "power2.out" }, B(6)); tl.to("#v2", { x: 900, duration: B(3), ease: "power2.out" }, B(6.2));
tl.to("#bo1 .olho", { scale: 0.45, duration: B(0.25), ease: "back.out(3)" }, B(7.4)); tl.to("#bo1 .olho", { scale: 1, duration: B(0.4), ease: "back.out(2)" }, B(8)); gira("#bo1", 7.4, 12);
const abre = (id, t, dx) => { tl.set([id + " .mola", id + " .anx"], { opacity: 1 }, B(t)); tl.to(id + " .cab", { x: dx, y: -dx * 0.26, rotation: -4, transformOrigin: "38% 60%", duration: B(0.5), ease: "back.out(2.6)" }, B(t)); tl.to(id + " .mola", { scaleY: 1, duration: B(0.5), ease: "back.out(2.6)" }, B(t)); };
abre("#bo1", 8, 180);
tl.to("#bo1 .cab", { x: 155, y: -30, rotation: -1, duration: B(0.5), repeat: 3, yoyo: true, ease: "sine.inOut" }, B(8.7));
// mergulho no olho-alvo -> tabela
tl.to(["#v1"], { x: -1100, duration: B(1.2), ease: "power2.in" }, B(10.6)); tl.to(["#v2"], { x: 1500, duration: B(1.2), ease: "power2.in" }, B(10.6));
tl.to("#c1", { scale: 22, x: -38, y: -245, duration: B(1.5), ease: "power4.in", transformOrigin: "578px 1205px" }, B(10.6));
// ---------- 2. TABELA: câmera que mergulha, persegue o time que sobe e abre para a tabela inteira ----------
tl.set("#c2", { autoAlpha: 1 }, B(12)); tl.set("#c1", { autoAlpha: 0 }, B(12.8)); clarao(12.25, 0.45);
de("#c2", { clipPath: "circle(4% at 50% 50%)" }, { clipPath: "circle(120% at 50% 50%)" }, 11.99, 0.9, "power3.out");
tl.set("#c2", { clipPath: "none" }, B(12.95));
const ks = Object.keys(K), rowY = (i) => 48 + i * LIN + 25;
gsap.set("#mesa", { scale: 0.25, rotationX: 50, rotationY: -50, rotation: -18 }); gsap.set("#desl", { x: -340, y: -559 });
let fimCam = 0;
// (px,py) = ponto do cartaz que fica no centro da tela; s = zoom; w = borrão de chicote
const cam = (t, d, o, ease = "power3.out") => {
  if (t < fimCam - 1e-6) console.error("câmera sobreposta em", t, fimCam); fimCam = t + d;
  const { px = 340, py = 559, s = 1, rx = 0, ry = 0, rz = 0, w = 0, me } = o;
  tl.to("#mesa", { scale: s, rotationX: rx, rotationY: ry, rotation: rz, duration: B(d), ease }, B(t));
  tl.to("#desl", { x: -px, y: -py, duration: B(d), ease: me || ease }, B(t));
  tl.to("#fundo2", { scale: 1.05 + (s - 1) * 0.45, x: (340 - px) * 0.3 - ry * 5, y: (559 - py) * 0.16 * s + rx * 3, rotation: rz * 0.6, duration: B(d), ease }, B(t));
  if (w) { tl.to("#lente", { filter: "blur(" + w + "px)", duration: B(0.14), ease: "power1.out" }, B(t)); tl.to("#lente", { filter: "blur(0px)", duration: B(0.26), ease: "power1.in" }, B(t + 0.14)); }
};
const aberto = (r, o = {}) => ({ px: 340, py: 543, s: 1.02, ry: r % 2 ? 9 : -9, rz: r % 2 ? -1.6 : 1.6, rx: 3, ...o });
// câmera na mão, o tempo todo
tl.to("#lente", { x: 9, rotation: 0.35, duration: B(1.5), repeat: Math.floor((FT - 12) / 1.5) - 1, yoyo: true, ease: "sine.inOut" }, B(12));
tl.fromTo("#c2 .ceu", { x: -60 }, { x: 60, duration: B(FT - 12), ease: "none", immediateRender: false }, B(12));
["#to3", "#to4"].forEach((k, i) => tl.to(k, { y: -16, duration: B(0.5), repeat: 2 * Math.floor(FT - 13), yoyo: true, ease: "sine.inOut" }, B(12 + i * 0.25)));
gsap.set("#topo", { y: -360 }); tl.to("#topo", { y: 0, duration: B(0.6), ease: "back.out(1.2)" }, B(12.35));
gsap.set(ks.map((k) => "#r-" + k), { rotation: (i) => [0.35, -0.3, 0.2, -0.4, 0.15][i % 5] });
ks.forEach((k) => { tl.set("#r-" + k, { x: K[k].p[0] % 2 ? 1100 : -1100, zIndex: 20 - K[k].p[0], y: K[k].p[0] * LIN }, 0); });
const cor = (k, on, t) => tl.to("#r-" + k, { backgroundColor: on ? "#FFD318" : "#f6efd9", duration: 0.12 }, t);
const foco = (k, on, t) => { tl.to("#r-" + k + " .hl", { opacity: on ? 1 : 0, duration: 0.1 }, B(t)); tl.to("#r-" + k, { color: on ? "#FFD318" : "#0b0b0f", duration: 0.1 }, B(t)); };
// rodada 7: o bodinho entra pela direita e fuça o cartaz
gsap.set("#bo2", { x: 2100, y: 800, scaleX: -0.56, scaleY: 0.56 });
{ const t = INI[7]; tl.to("#bo2", { x: 1385, duration: B(0.7), ease: "back.out(1.3)" }, B(t + 0.2)); tl.to("#bo2 .cab", { rotation: 5, y: 16, transformOrigin: "38% 60%", duration: B(0.25), repeat: 3, yoyo: true, ease: "sine.inOut" }, B(t + 0.9)); tl.to("#bo2", { x: 2100, duration: B(0.45), ease: "power3.in" }, B(t + 1.75)); }
// quem a câmera persegue em cada rodada
const SEGUE = { 2: "FCA", 4: "BVB", 6: "FCB", 8: "SGE", 9: "HSV", 10: "BVB", 11: "SCP", 12: "ELV", 13: "TSG" };
// inclinação de cada perseguição (nunca duas iguais seguidas)
const ANG = { 2: [6, -16, -3], 4: [-8, 18, 4], 6: [14, -10, -6], 8: [0, 22, 3], 9: [10, -22, -4], 10: [-6, 12, 7], 11: [16, 14, -5], 12: [-10, -18, 5], 13: [4, 20, -5] };
for (let r = 1; r <= 14; r++) {
  const t = INI[r], tr = TROCA.includes(r), ult = r == 14, prox = ult ? FT : INI[r + 1];
  const mv = ult ? t + 2 : t + 0.9, dm = tr ? 1.05 : 0.8, L = ks.find((k) => K[k].p[r - 1] == 0), La = r > 1 && ks.find((k) => K[k].p[r - 2] == 0), S = SEGUE[r];
  tl.set("#n" + r, { opacity: 1 }, B(t)); if (r > 1) tl.set("#n" + (r - 1), { opacity: 0 }, B(t));
  de("#n" + r, { scale: 1.7, rotation: r % 2 ? 14 : -14 }, { scale: 1, rotation: 0 }, t, 0.5, "back.out(2)");
  de("#rod", { rotation: r % 2 ? 3 : -9 }, { rotation: -3 }, t, 0.8, "elastic.out(1,.5)");
  // ---- câmera
  if (r == 1) {
    cam(12, 1.3, { s: 1.06, ry: 14, rx: 8, rz: 2 }, "expo.out");
    cam(13.4, 1.5, { s: 1.0, ry: -8, rz: -1 }, "sine.inOut");
    cam(15, 0.7, { s: 1.62, py: 250, ry: -14, rx: 8, rz: -3, w: 5 }); cam(15.7, 2.25, { s: 1.72, py: 270, ry: 6, rx: 4, rz: 1 }, "sine.inOut");
  } else if (ult) {
    cam(t, 0.6, { s: 1.75, px: 330, py: 190, ry: 14, rx: 10, rz: 4, w: 7 }); cam(t + 0.6, 2.35, { s: 2.05, px: 320, py: 150, ry: -5, rx: 0, rz: -2 }, "power1.inOut");
    cam(t + 3, 0.35, { s: 2.35, px: 290, py: 110, rz: 0 }, "back.out(2)");
    cam(t + 3.9, 1.7, { s: 1.03, ry: 10, rx: 4, rz: -1.5 }, "power3.inOut"); cam(t + 5.6, 0.7, { s: 1.0, ry: 4, rz: -0.5 }, "sine.inOut");
    cam(t + 6.3, 0.7, { s: 1.62, py: 250, ry: -12, rx: 4, rz: -2, w: 5 }); cam(t + 7, 0.8, { s: 1.66, py: 270, ry: -8, rz: -1 }, "none");
    cam(t + 7.8, 1.5, { s: 1.62, py: 860, ry: 12, rx: 4, rz: 2 }, "power2.inOut"); cam(t + 9.3, 0.7, { s: 1.66, py: 850, ry: 9, rz: 1 }, "none");
    cam(t + 10, 0.9, { s: 1.03, ry: 0, rz: 0 }, "power3.inOut"); cam(t + 10.9, 1, { s: 1.0 }, "sine.inOut");
  } else if (S) { // persegue a linha que sobe
    const a = K[S].p[r - 1], b = K[S].p[r - 2], [rx, ry, rz] = ANG[r], alvo = (i) => rowY(i) + (i < 4 ? 70 : i > 14 ? -40 : 20), z = r % 3 ? 1.62 : 1.5;
    foco(S, 1, t + 0.25); foco(S, 0, tr ? mv + dm + 0.35 : prox - 0.1);
    cam(t, 0.55, { s: z, py: alvo(b), rx, ry, rz, w: 7 }, "expo.out"); cam(t + 0.55, 0.35, { s: z + 0.05, py: alvo(b), rx, ry: ry * 0.9, rz }, "none");
    cam(mv, dm, { s: z + 0.12, py: alvo(a), rx: -rx * 0.5, ry: -ry * 0.6, rz: -rz * 0.6, me: "power3.inOut" }, "sine.inOut");
    cam(mv + dm, 0.3, { s: z + (tr ? 0.7 : 0.35), px: tr ? 270 : 320, py: rowY(a) + (tr ? 40 : 10), ry: 0, rz: -rz * 0.3 }, "back.out(2)");
    const q = mv + dm + (tr ? 0.75 : 0.55); cam(q, 0.75, aberto(r), "power3.inOut"); cam(q + 0.75, prox - q - 0.75, aberto(r, { s: 1.04, ry: r % 2 ? -4 : 4, rz: 0 }), "sine.inOut");
  } else if (r == 3) { // giro em volta do cartaz enquanto as linhas trocam
    cam(t, 0.7, { s: 1.12, ry: 38, rx: 8, rz: -7, w: 6 }, "expo.out"); cam(t + 0.7, 1.35, { s: 1.2, py: 480, ry: -30, rx: 6, rz: 6 }, "power2.inOut");
    cam(t + 2.05, 0.5, { s: 2.0, px: 280, py: 150, rz: -2, w: 5 }, "back.out(1.4)"); cam(t + 2.8, 2.2, { s: 1.03, py: 543, ry: 7, rz: -1 }, "power2.inOut");
  } else if (r == 5) { // voo rasante: da lanterna até o topo
    cam(t, 0.6, { s: 1.7, py: 960, rx: 46, w: 6 }, "expo.out"); cam(t + 0.6, 1.4, { s: 1.75, py: 150, rx: 34, rz: -3 }, "power2.inOut");
    cam(t + 2, 0.4, { s: 2.1, px: 280, py: 130 }, "back.out(1.5)"); cam(t + 2.8, 0.9, aberto(5), "power3.inOut"); cam(t + 3.7, 1.3, { s: 1.03, py: 543, ry: -4 }, "sine.inOut");
  } else if (r == 7) { // abre tudo, bodinho espia, e desce pela tabela
    cam(t, 0.8, { s: 0.86, ry: -16, rz: 4, rx: 6, px: 440, py: 600 }, "back.out(1.4)"); cam(t + 0.8, 1.2, { s: 0.9, ry: -4, rz: 1, px: 440, py: 590 }, "sine.inOut");
    cam(t + 2, 0.6, { s: 1.62, py: 250, ry: 14, rz: 3, w: 6 }); cam(t + 2.6, 1.4, { s: 1.6, py: 700, ry: -8, rz: -2 }, "power2.inOut");
  }
  // ---- linhas
  ks.forEach((k) => {
    const p = K[k].p, q = K[k].q, a = p[r - 1], b = r > 1 ? p[r - 2] : a, el = "#r-" + k;
    if (r == 1) { tl.set(`#p-${k}-1`, { opacity: 1 }, B(12)); de(el, { x: a % 2 ? 1100 : -1100 }, { x: 0 }, 12.3 + a * 0.06, 0.7); return; }
    if (q[r - 1] != q[r - 2]) { let u = r - 1; while (u > 1 && q[u - 1] == q[u - 2]) u--; tl.set(`#p-${k}-${u}`, { opacity: 0 }, B(mv)); tl.set(`#p-${k}-${r}`, { opacity: 1 }, B(mv)); de(`#p-${k}-${r}`, { scale: 1.5 }, { scale: 1 }, mv, 0.4); }
    if (a == b) return;
    const sobe = a < b, d = ult ? 1 : dm, meu = k == S || (ult && k == "B04");
    tl.set(el, { zIndex: meu ? 90 : sobe ? 60 + (b - a) : 20 - a }, B(mv));
    tl.to(el, { y: a * LIN, duration: B(d), ease: ult && k == "B04" ? "power4.in" : "power3.inOut" }, B(mv));
    if (sobe) { const g = meu ? 1.07 : 1.02; tl.to(el, { scale: g, duration: B(d / 2), ease: "power2.out" }, B(mv)); tl.to(el, { scale: 1, duration: B(d / 2), ease: "power2.in" }, B(mv + d / 2)); }
    tl.set(`#m-${k}-${r}`, { opacity: 1 }, B(mv)); tl.set(`#m-${k}-${r}`, { opacity: 0 }, B(ult ? FT + 2 : prox + 0.9));
  });
  if (r == 1) cor(L, 1, B(14.8)); else if (L != La) { cor(La, 0, B(mv)); cor(L, 1, B(mv + (ult ? 0.95 : dm))); }
  // ---- placa
  const ta = r == 1 ? 15.2 : ult ? t + 3 : tr ? mv + dm : t + 1.7, a = "#a" + r;
  tl.set(a, { opacity: 1 }, B(ta)); de(a, { y: 330, rotation: r % 2 ? 9 : -9 }, { y: 0, rotation: r % 2 ? 1.2 : -1.2 }, ta, 0.55, "back.out(1.5)");
  if (!ult) { tl.to(a, { y: 420, rotation: r % 2 ? -8 : 8, duration: B(0.4), ease: "power3.in" }, B(prox + 0.05)); tl.set(a, { opacity: 0 }, B(prox + 0.46)); }
  if (tr && !ult) treme("#poster", mv + dm, 10);
  if (ult) { clarao(t + 3, 0.7); treme("#palco", t + 3, 22); }
}
foco("B04", 1, INI[14] + 0.4); foco("B04", 0, INI[14] + 3.05);
// ---------- neve: chega com dezembro (rodada 12) e fica até o fim ----------
$$(".neve i").forEach((e, i) => { const d = rnd(5, 17), x = rnd(-60, 1080), v = rnd(5, 9), t0 = INI[12] + rnd(0, 5); gsap.set(e, { width: d, height: d, x }); tl.set(e, { opacity: rnd(0.7, 1) }, B(t0)); for (let t = t0; t < FIM; t += v) tl.fromTo(e, { y: -40, x }, { y: 1960, x: x + rnd(-120, 120), duration: B(v), ease: "none", immediateRender: false }, B(t)); });
// ---------- 3. FINAL ----------
gsap.set(["#camp", "#t1", "#t2", "#t3"], { y: 1700 }); gsap.set("#voo3", { x: -1000, y: 236 });
tl.set("#c3", { autoAlpha: 1 }, B(FT));
tl.set(["#c2 .ceu", "#fundo2", "#c2 .neve", "#to4", "#bo2"], { autoAlpha: 0 }, B(FT)); clarao(FT, 0.5); // o mesmo cenário continua no final; só o cartaz voa
tl.to("#topo", { y: -380, duration: B(0.5), ease: "power3.in" }, B(FT)); tl.to("#a14", { y: 520, rotation: 9, duration: B(0.5), ease: "power3.in" }, B(FT));
tl.to("#mesa", { scale: 0.12, y: 420, rotation: -200, rotationX: 30, duration: B(1.5), ease: "power3.in" }, B(FT + 0.05)); tl.set("#c2", { autoAlpha: 0 }, B(FT + 1.56));
const pux = (s, k, org) => tl.fromTo(s, { scale: k, transformOrigin: org }, { scale: 1, duration: B(2.4), ease: "power3.out", immediateRender: false }, B(FT));
pux("#c3 .ceu", 1.25, "50% 40%"); pux("#portao3", 1.9, "50% 60%"); pux("#to5", 2.6, "50% 0%"); pux("#to6", 3.4, "50% -20%"); 
tl.fromTo("#camp", { y: 1500, rotation: 16 }, { y: 0, rotation: -2.5, duration: B(0.8), ease: "back.out(1.3)", immediateRender: false }, B(FT + 1.5)); clarao(FT + 2, 0.5); treme("#palco", FT + 2.05, 16);
[1, 2, 3].forEach((i) => { const t = FT + 2.5 + i * 0.5, r = [0, -4, 2.5, 5][i]; tl.fromTo("#t" + i, { y: 1300, rotation: r * 4 }, { y: [0, 6, 26, 0][i], rotation: r, duration: B(0.7), ease: "back.out(1.4)", immediateRender: false }, B(t)); tl.to("#t" + i, { rotation: r + 1.6, y: "-=8", duration: B(1), repeat: 9, yoyo: true, ease: "sine.inOut" }, B(t + 0.9)); });
tl.to("#camp", { rotation: -1.3, y: -6, duration: B(2), repeat: 5, yoyo: true, ease: "sine.inOut" }, B(FT + 2.6));
tl.fromTo("#voo3", { x: -1000, y: 236 }, { x: 40, y: 196, duration: B(3), ease: "power1.out", immediateRender: false }, B(FT + 3.6));
tl.to("#voo3", { x: 58, y: 204, rotation: 0.8, duration: B(1.5), repeat: 4, yoyo: true, ease: "sine.inOut" }, B(FT + 6.6));
ag("#bo3", -1150, 1085, 0.72); tl.to("#bo3", { x: -70, duration: B(1.2), ease: "power3.out" }, B(FT + 4.4)); tl.to("#bo3 .olho", { scale: 1, duration: B(0.4), ease: "back.out(2)" }, B(FT + 6)); gira("#bo3", FT + 6, FIM);
abre("#bo3", FT + 6.2, 180); tl.to("#bo3 .cab", { x: 158, y: -32, rotation: -1, duration: B(0.5), repeat: 15, yoyo: true, ease: "sine.inOut" }, B(FT + 6.9));
gsap.set("#v3", { x: 1100, y: 1050, width: 760, scaleX: -1 }); tl.to("#v3", { x: 880, duration: B(3), ease: "power2.out" }, B(FT + 1));
["#to5", "#to6"].forEach((k, i) => tl.to(k, { y: -16, duration: B(0.5), repeat: 23, yoyo: true, ease: "sine.inOut" }, B(FT + 2.6 + i * 0.25)));
// câmera do final: mergulha no líder, abre, bate no olho do bodinho e respira
[[2, 0.5, 1.09, 80, "back.out(1.6)"], [2.5, 1.9, 1, 0, "power2.inOut"], [6.2, 0.45, 1.05, 14, "back.out(1.8)"], [6.9, 1.4, 1, 0, "power2.inOut"], [8.3, 6.7, 1.05, -10, "sine.inOut"]].forEach(([t, d, s, y, e]) => tl.to("#c3", { scale: s, y, duration: B(d), ease: e, transformOrigin: "540px 960px" }, B(FT + t)));
// grão andando como película
tl.fromTo("#grao", { x: -90, y: -90 }, { x: 90, y: 70, duration: B(FIM), ease: "steps(" + Math.round(B(FIM) * 10) + ")" }, 0);
tl.set({}, {}, B(FIM));
window.__timelines["main"] = tl;
