// v2, refeita pela referência quadro a quadro: fundo preto; bloco de foto que nasce de uma barra fina embaixo, abre até a largura toda, SOBE SEM PARAR
// e fecha em barra no alto enquanto o próximo já entra; bola grande travada nas fotos, que passa de baixo para cima do número; bloco branco que varre o número na saída.
// __seek(t) desenha o quadro t. 120 BPM. O número de cada ano trava na batida o.t.
const KZ = D.abre || {}, A = Object.keys(D.gols), AM = "#FFD318", BR = "#fff", X = 540, H = 1250, R = 118, Q = 1 / 30;
const c = document.getElementById("c").getContext("2d"), IMG = {};
const cl = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - cl(x)) ** 3, in3 = (x) => cl(x) ** 3, io = (x) => ((x = cl(x)), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), out5 = (x) => 1 - (1 - cl(x)) ** 5, mix = (a, b, p) => a + (b - a) * p;
const ENT = .4667, T0 = 2; let t0 = T0, soma = 0;
const ANOS = A.map((a) => { const o = { a, t: t0, d: a == "2013" ? 2 : 1, g: D.gols[a], antes: soma }; soma += o.g; t0 += o.d; return o; });
const FIM = t0, TR = FIM + 1, DUR = FIM + 5; // TR = o 992 trava
const TODAS = A.flatMap((a) => F[a]), RUINS = ["f-2002-1", "f-2018-2", "f-2025-6", "f-2021-3", "f-2024-1", "f-2008-1", "f-2012-3", "f-2013-0", "f-2013-1", "f-2025-1", "f-2023-2"];
const COMB = TODAS.filter((f) => f[5] && !RUINS.includes(f[0]));
// escala: fechada = a bola da foto no tamanho da bola da tela; aberta = Cristiano inteiro com o rosto acima do número
const ZF = 2 * R / 170, ZA = 1.0;
const foto1 = (f, aberta) => ({ f, z: aberta ? ZA * (KZ[f[0]] || 1) : f[5] ? ZF : .8 });
// ---- blocos: cada um com as próprias trocas de foto [segundo, foto]
const BL = [];
{ const ev = []; for (let i = 0; i < 30; i++) ev.push([i * 2 * Q, foto1(COMB[(i * 17 + 5) % COMB.length], false)]);
  ev[0][1] = foto1(FINAL, true); ev[1][1] = foto1(FINAL, true); ev.unshift([-1, foto1(COMB[3], false)]); BL.push({ tipo: "ab", in: -1, t: -.6, out: T0 - ENT, ev }); }
ANOS.forEach((o, n) => {
  const L = F[o.a].filter((f) => !RUINS.includes(f[0])), viz = n ? F[A[n - 1]].filter((f) => !RUINS.includes(f[0])) : [], prox = n < 24 ? F[A[n + 1]].filter((f) => !RUINS.includes(f[0])) : [];
  let P = L.map((f) => foto1(f, false)); if (P.length < 4) P = [...P, ...(+o.a < 2009 && +o.a != 2003 ? [] : viz).slice(0, 3).map((f) => foto1(f, false))]; if (P.length < 4) P = [...P, ...L.map((f) => ({ ...foto1(f, true), z: 1.3 }))];
  const ev = []; for (let i = 0; i < 7; i++) ev.push([o.t - ENT + i * 2 * Q, P[(i + 1) % P.length]]);
  const hero = foto1(F[o.a][0], true); ev.push([o.t, hero]); let k = 2; if (o.a == "2008") ev[6][1] = foto1(F["2008"][1], false);
  const rajada = (a, b) => { for (let x = a; x < b - 1e-6; x += 2 * Q) ev.push([x, P[k++ % P.length]]); };
  if (o.d > 1) { rajada(o.t + .6, o.t + 1); ev.push([o.t + 1, hero]); }
  rajada(o.t + o.d - .6, o.t + o.d); BL.push({ tipo: "ano", o, in: o.t - ENT, t: o.t, out: o.t + o.d - ENT, ev });
});
{ const ev = []; for (let i = 0; i < 22; i++) ev.push([FIM - ENT + i * 2 * Q, foto1(COMB[Math.floor(i / 22 * COMB.length)], false)]); { const q = foto1(FINAL, true); q.z *= 1.085; ev.push([TR, q]); }; BL.push({ tipo: "fim", in: FIM - ENT, t: FIM, out: 1e9, ev }); }
// ---- desenho
let CAP = .72; const fonte = (px, f = "LG", w = "") => (c.font = `${w} ${px}px ${f}`);
function txt(s, x, y, cap, cor, al = "center") { fonte(cap / CAP); c.textAlign = al; c.textBaseline = "alphabetic"; c.letterSpacing = cap * .022 + 'px'; c.lineJoin = 'miter'; c.miterLimit = 3; c.strokeStyle = c.fillStyle = cor; if (cap > 100) { c.lineWidth = cap * .03; c.strokeText(s, x, y); } c.shadowColor = cap > 100 ? 'transparent' : c.shadowColor; c.fillText(s, x, y); const m = c.measureText(s).width; c.letterSpacing = '0px'; return m; }
const larg = (s, cap) => (fonte(cap / CAP), c.measureText(s).width);
const pulo = (q) => (q < 0 ? 1 : 1 + .055 * (1 - out3(q / .2)));
function drawFoto(p, by) { const [n, w, h, x, y] = p.f, z = p.z; c.drawImage(IMG[n], X - x * z, by - y * z, w * z, h * z); }
function bola(f, by, t) { const propria = f[5], [n, w, h, x, y] = propria ? f : BOLA, z = ZF * 1.02;
  c.save(); c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = 26; c.shadowOffsetY = 10; c.fillStyle = "#222"; c.beginPath(); c.arc(X, by, R - 3, 0, 7); c.fill(); c.restore();
  c.save(); c.beginPath(); c.arc(X, by, R - 1, 0, 7); c.clip(); c.translate(X, by); if (!propria) c.rotate(t * 1.1); c.drawImage(IMG[n], -x * z, -y * z, w * z, h * z); c.restore(); }
function bloco(b, t) {
  if (t < b.in || t > b.out + ENT) return; const fim = b.tipo == "fim", ab = b.tipo == "ab";
  // largura: barra fina -> tela toda -> barra fina; altura não muda (como na referência)
  const pe = (t - b.in) / (b.t - b.in), ps = (t - b.out) / ENT, meio = cl((t - b.t) / (Math.min(b.out, b.t + 4) - b.t));
  const s2 = (p) => ((p = cl(p)), p < .4 ? p * p / .4 : 1 - (1 - p) ** 2 / .6);  // mesma curva na saída e na entrada: um bloco empurra o outro, encostados
  let w = pe < 1 ? 1080 * mix(.012, .9, io(.12 + pe * .88)) : mix(972, 1080, out3((t - b.t) / .2)); if (ps > 0) w = 1080 * mix(1, .012, io(ps * .95 + .05));
  let cy = pe < 1 ? mix(2290, 1010, s2(pe)) : mix(1010, fim ? 960 : 925, meio); if (ps > 0) cy = mix(925, -345, s2(ps));
  const h = fim ? mix(H, 1420, io((t - TR + .1) / .5)) : H, top = cy - h / 2;
  // a bola (e a foto presa nela) sobe mais que o bloco: começa embaixo do número e sai por cima
  const rel = pe < 1 ? 1100 : ps > 0 ? mix(1075, 330, io(ps * 1.1)) : mix(1100, 1075, meio), by = top + rel + (fim ? 105 * (h - H) / 170 : 0);
  let k = b.ev.length - 1; while (k > 0 && b.ev[k][0] > t + 1e-6) k--;
  const p = b.ev[k][1], push = fim && t > TR ? 1 + .006 * out3((t - TR) / 4) : 1;
  c.save(); c.beginPath(); c.rect(X - w / 2, top, w, h); c.clip(); 
  for (let i = Math.max(0, k - 7); i <= k; i++) drawFoto(i == k ? { f: p.f, z: p.z * push } : b.ev[i][1], by); c.restore();
  // números: por cima do bloco, sem serem cortados por ele
  const nb = fim ? top + mix(1020, 1062, (h - H) / 170) : cy + 400, sh = () => { c.shadowColor = "rgba(0,0,0,.4)"; c.shadowBlur = 30; }; c.save(); sh();
  const cobre = ps > 0 ? io(ps / .24) : 0, solta = ps > 0 ? io((ps - .2) / .3) : 0; let L1, cap1 = 262, L2, cap2 = 312, cor1 = BR, cor2 = AM;
  if (ab) { L1 = A[t < .1 ? 0 : Math.min(24, Math.floor((t - .1) / 1.35 * 25))]; cap1 = 420; L2 = "GOLS POR ANO"; cap2 = 178; }
  else if (fim) { const n = t < TR ? Math.round(957 * out3((t - b.in) / (TR - b.in)) + 35 * cl((t - b.in) / (TR - b.in))) : 992; L1 = String(Math.min(992, n)); cap1 = 600; cor1 = AM; L2 = t >= TR ? "GOLS NA CARREIRA" : ""; cap2 = 128; cor2 = BR; }
  else { const o = b.o, g = Math.max(1, Math.round(o.g * out3((t - b.in) / ENT))); L1 = o.a; L2 = `${g} ${g == 1 ? "GOL" : "GOLS"}`; if (o.d > 1 && t > o.t + 1) { L1 = "MELHOR ANO"; cap1 = 205; } }
  const y2 = nb, y1 = y2 - cap2 - 34, wmax = Math.max(larg(L1, cap1), larg(L2 || "0", cap2), 600);
  if (cobre < 1) { const e = pulo(t - (fim ? TR : b.t)) * (fim && t > TR ? 1 + .035 * io((t - TR) / 4) : 1), e1 = b.o && b.o.d > 1 ? pulo(t >= b.t + 1 ? t - b.t - 1 : t - b.t) : e; c.save(); c.translate(X, y1); c.scale(e1, e1); txt(L1, 0, 0, cap1, cor1); c.restore(); c.save(); c.translate(X, y2); c.scale(e, e); if (fim) c.scale(1 / Math.max(1, e / 1.03), 1 / Math.max(1, e / 1.03)); if (L2) txt(L2, 0, 0, cap2, cor2); c.restore(); }
  c.restore();
  if (cobre > 0 && solta < 1) { const x0 = X - wmax / 2 - 14, x1 = X + wmax / 2 + 14, W = x1 - x0; c.fillStyle = BR; c.fillRect(x0 + W * solta, y1 - cap1 - 14, W * (cobre - solta), y2 - y1 + cap1 + 28); }
  if (b.o && b.o.d > 1) { const q = t - b.t - 1, a = q < 0 ? io((q + .22) / .2) : 1, z = io((q + .02) / .22); if (a > z) { const W = 900; c.fillStyle = AM; c.fillRect(X - W / 2 + W * z, y1 - 276, W * (a - z), 290); } }
  bola(p.f, by, k);
  if (fim && t > TR + .5) { const q = out5((t - TR - .5) / .3), W = 800 * q; c.fillStyle = AM; c.fillRect(X - W / 2, top + h - 112, W, 112); if (q > .75) txt("FALTAM 8 PARA O GOL 1000", X, top + h - 26, 62, "#0b0b0b"); }
}
function __seek(t) {
  t = Math.min(t, DUR - .001); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920);
  fonte(1000); CAP = c.measureText("H").actualBoundingBoxAscent / 1000; for (const b of BL) bloco(b, t);
  // única informação fixa: o total subindo, na linha da mosca
  c.save(); c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 18; const o = ANOS.findLast((q) => q.t - ENT <= t);
  if (!o) txt("CRISTIANO RONALDO", 56, 232, 74, BR, "left"); else if (t < FIM - ENT) { const n = o.antes + Math.round(o.g * out3((t - o.t + ENT) / ENT)); const m = txt("TOTAL", 56, 232, 74, BR, "left"); txt(String(n), 56 + m + 22, 232, 74, AM, "left"); }
  else txt("CRISTIANO RONALDO", 56, 232, 74, BR, "left");
  c.restore(); c.drawImage(IMG.mosca, 874, 150, 150, 150 * IMG.mosca.height / IMG.mosca.width);
}
window.__dur = DUR;
window.__pronto = Promise.all([...new Set([...TODAS, FINAL, BOLA].map((f) => f[0])), "mosca"].map((n) => new Promise((r) => { const i = new Image(); i.onload = r; i.onerror = () => { console.log("faltou", n); r(); }; i.src = `assets/img/${n == "mosca" ? "mosca-goat.png" : n + ".jpg"}`; IMG[n] = i; })));
