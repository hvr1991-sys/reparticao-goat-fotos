// Referência: timelapse com a bola TRAVADA no mesmo ponto e a foto trocando atrás dela; número gigante entre a foto e a bola.
// Tudo é função do tempo: __seek(t) desenha o quadro t. 120 BPM (1 batida = 0,5 s).
// KZ: abre um pouco a foto quando o rosto ficaria cortado (a bola da frente continua do mesmo tamanho e cobre a da foto)
const KZ = D.abre || {};
const A = Object.keys(D.gols), AM = "#FFD318", BR = "#fff", X = 540, JAN = { x: 36, y: 262, w: 1008, h: 1000 };  // JAN = janela das fotos
const c = document.getElementById("c").getContext("2d"), IMG = {};
const cl = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - cl(x)) ** 3, io = (x) => ((x = cl(x)), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), out5 = (x) => 1 - (1 - cl(x)) ** 5;
const DUR_ANO = (a) => (a == "2013" ? 2 : a == "2026" ? 1.5 : 1), ERA = ["2003", "2009", "2019", "2021", "2023"];  // anos em que o clube muda: painel novo nasce de uma barra
const T0 = 2; let t0 = T0, soma = 0; const ANOS = A.map((a) => { const o = { a, t: t0, d: DUR_ANO(a), g: D.gols[a], antes: soma }; soma += o.g; t0 += o.d; return o; });
const FIM = t0, DUR = FIM + 5.5; const clube = (a) => { let r = ""; for (const k in D.clube) if (k <= a) r = D.clube[k]; return r; };
// ---- roteiro das trocas de foto: [segundo, foto, começa painel novo?]
const TODAS = A.flatMap((a) => F[a]); const EV = [];
const de = (a, i) => F[a][((i % F[a].length) + F[a].length) % F[a].length];
for (let i = 0; i < 6; i++) EV.push([-1 + i * .01, de(A[24 - i * 2], 0), i == 0 ? 1 : 0]);
for (let i = 0; i < 50; i++) { const a = A[i % 25]; EV.push([i / 30, de(a, i < 25 ? 0 : 1), 0]); }          // abertura: 2002→2026 duas vezes, uma foto por quadro, como na referência
ANOS.forEach((o, n) => {
  const L = F[o.a], novo = n == 0 || ERA.includes(o.a), viz = [...L.slice(1), ...(n && !novo ? F[A[n - 1]].slice(0, 2) : [])], R = 5;  // rajada de 5 fotos em 1/3 s e a principal fica
  if (novo) [...L.slice(1, 4)].reverse().forEach((f, i) => EV.push([o.t - .001 + i * .0001, f, i == 0 ? 1 : 0]));  // painel novo já nasce coberto por várias fotos
  for (let i = 0; i < R; i++) EV.push([o.t + i * .0667, viz.length ? viz[i % viz.length] : L[0], i == 0 && novo && L.length < 2 ? 1 : 0]);
  EV.push([o.t + R * .0667, L[0], 0]);
  if (o.d > 1.2) for (let i = 0; i < 4; i++) EV.push([o.t + 1 + i * .0667, i < 3 && L.length > 1 ? L[1 + (i % (L.length - 1))] : L[0], 0]);
});
for (let i = 0; i < 45; i++) EV.push([FIM + i / 30, de(A[Math.floor(i / 45 * 25)], i), i == 0 ? 1 : 0]);     // fecho: a carreira inteira em 1,5 s
EV.push([FIM + 1.5, FINAL, 0]); EV.sort((a, b) => a[0] - b[0]);
const txt = (s, x, y, px, cor, al = "left", f = "Anton", esp = 0, w = "") => { c.font = `${w} ${px}px ${f}`; c.textAlign = al; c.textBaseline = "alphabetic"; c.letterSpacing = esp + "px"; c.fillStyle = cor; c.fillText(s, x, y); const m = c.measureText(s).width; c.letterSpacing = "0px"; return m; };
const pulo = (t) => 1 + .05 * (1 - out3(t / .22));   // batida: 105% → 100%
function bolaY(t) { return 1085 - 34 * Math.sin((t - T0) * Math.PI / 4); }  // a bola passeia devagar sobre o número, como na referência
function __seek(t) {
  t = Math.min(t, DUR - .001); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920);
  const o = ANOS.findLast((q) => q.t <= t + 1e-6 && t < FIM), fim = t >= FIM, ab = t < T0, by = fim ? 1085 - 34 * Math.sin((FIM - T0) * Math.PI / 4) * (1 - io((t - FIM) / 1)) : bolaY(t);
  let k = EV.length - 1; while (k > 0 && EV[k][0] > t + 1e-6) k--;
  let i0 = k; while (i0 > 0 && !EV[i0][2] && k - i0 < 9) i0--;                      // pilha: as fotos anteriores ficam aparecendo nas bordas
  const ini = EV.findLast((e) => e[2] && e[0] <= t + 1e-6), idade = ini ? t - ini[0] : 9;
  const bat = fim ? (t > FIM + 1.5 ? t - FIM - 1.5 : 9) : o ? (t - o.t > .3335 ? t - o.t - .3335 : 9) : 9, z = .74 * pulo(bat) * (fim && t > FIM + 1.5 ? 1.045 - .022 * io((t - FIM - 1.5) / 4) : o ? 1 + .02 * (t - o.t) : 1);
  // janela: nos clubes novos (e na abertura/fecho) nasce de uma barra fina que abre para os lados
  const ab1 = out5(idade / .3), w = JAN.w * (ini && idade < .3 ? .03 + .97 * ab1 : 1), h = JAN.h * (ini && idade < .3 ? .55 + .45 * ab1 : 1);
  c.save(); c.beginPath(); c.rect(X - w / 2, JAN.y + JAN.h - h, w, h); c.clip();
  if (ini && idade < .3) { const q = EV.findLast((e) => e[0] < ini[0]); if (q) foto(q[1], by, z); }
  if (fim && t > FIM + 1.5) { c.save(); c.filter = "blur(26px) brightness(.8)"; const [n, w, h] = FINAL, e = Math.max(1100 / w, 1100 / h); c.drawImage(IMG[n], X - w * e / 2, 762 - h * e / 2, w * e, h * e); c.restore(); foto(FINAL, by, z); }
  else for (let i = i0; i <= k; i++) foto(EV[i][1], by, z);
  const g = c.createLinearGradient(0, 700, 0, 1262); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.34)"); c.fillStyle = g; c.fillRect(0, 700, 1080, 562); c.restore();
  // número gigante
  const yb = 1092; let s, cor = BR, px = 430, py = 0;
  if (ab) s = A[Math.min(24, Math.floor(t * 30) % 25)], t > 1.65 && (s = "2026"); else if (o) s = o.a;
  if (o) { const q = t - o.t; py = 26 * (1 - out5(q / .2)); }
  if (fim) { const q = t - FIM, n = q < 1.5 ? Math.round(957 * out3(q / 1.5) + 35 * io(q / 1.5)) : 992; s = String(n); cor = AM; px = 640; py = 0; }
  c.save(); const ez = fim && t > FIM + 1.5 ? pulo(t - FIM - 1.5) : 1; c.translate(X, yb + py + (fim ? 28 : 0)); c.scale(ez, ez); c.shadowColor = "rgba(0,0,0,.35)"; c.shadowBlur = 26; txt(s, 0, 0, px, cor, "center", "Anton", fim ? 0 : 4); c.restore();
  // bloco branco que varre o número (assinatura da referência): entre a abertura e 2002, nas trocas de clube e antes do 992
  for (const T of [T0, ...ANOS.filter((q) => ERA.includes(q.a)).map((q) => q.t), FIM]) { const q = t - T; if (q > -.2 && q < .2) { const a = q < 0 ? io((q + .2) / .17) : 1, b = q < 0 ? 0 : io((q + .02) / .19), L = 104, W = 872; c.fillStyle = T == FIM ? AM : BR; if (a > b) c.fillRect(L + W * b, yb - 372, W * (a - b), 372); } }
  // bola sempre na frente de tudo
  const e = EV[k][1]; bola(e[5] ? e : BOLA, by, z);
  // topo
  const L = 56; if (ab) txt("CRISTIANO RONALDO", L, 176, 58, AM, "left", "Barlow", 1, 700); else if (o) txt(clube(o.a), L, 176, 58, AM, "left", "Barlow", 1, 700); else txt("CRISTIANO RONALDO", L, 176, 58, AM, "left", "Barlow", 1, 700);
  if (!(o && o.a == "2013" && t - o.t > .42)) txt(ab ? "DE 2002 A 2026" : fim ? "DE 2002 A 2026" : "GOLS NO ANO, CLUBE + SELEÇÃO", L, 226, 40, BR, "left", "Barlow", 1, 600);
  // linha de baixo
  if (ab) { const p = out5((t - .1) / .3); c.globalAlpha = p; txt("QUANTOS GOLS", X, 1418 + 30 * (1 - p), 128, AM, "center"); txt("EM CADA ANO?", X, 1560 + 30 * (1 - p), 128, BR, "center"); c.globalAlpha = 1; }
  if (o) {
    const q = t - o.t, u = out3(q / .3335), n = Math.max(1, Math.round(o.g * u)), tot = o.antes + Math.round(o.g * u), pz = pulo(q > .3335 ? q - .3335 : 9);
    c.save(); c.translate(L, 1530); c.scale(pz, pz); const m = txt(String(n), 0, 0, 262, AM); c.restore(); txt(o.g == 1 ? "GOL" : "GOLS", L + m + 26, 1530, 92, BR);
    txt("TOTAL", 1024, 1376, 46, BR, "right", "Barlow", 2, 700); txt(String(tot), 1024, 1530, 132, BR, "right");
    if (o.a == "2013") { const p = out5((q - .42) / .25); if (p > 0) { c.fillStyle = AM; c.fillRect(L, 190, 440 * p, 56); if (p > .6) txt("MELHOR ANO DA CARREIRA", L + 14, 233, 43, "#0b0b0b", "left", "Barlow", 0, 700); } }
  }
  if (fim) { const p = out5((t - FIM - 1.55) / .3), p2 = out5((t - FIM - 2.5) / .3); c.globalAlpha = p; txt("GOLS NA CARREIRA", X, 1412 + 26 * (1 - p), 118, BR, "center"); c.globalAlpha = 1;
    if (p2 > 0) { const W = 700 * p2; c.fillStyle = AM; c.fillRect(X - W / 2, 1462, W, 96); if (p2 > .7) txt("FALTAM 8 PARA O GOL 1000", X, 1531, 66, "#0b0b0b", "center", "Barlow", 1, 700); } }
  // barra do total rumo aos 1000
  const tot = ab ? 0 : o ? o.antes + o.g * out3((t - o.t) / .3335) : 992; if (!ab) { c.fillStyle = "#333"; c.fillRect(L, 1586, 968, 12); c.fillStyle = AM; c.fillRect(L, 1586, 968 * tot / 1000, 12); }
  c.drawImage(IMG.mosca, 874, 90, 150, 150 * IMG.mosca.height / IMG.mosca.width);
}
function foto(f, by, z) { const [n, w, h, x, y] = f; z *= KZ[n] || 1; c.drawImage(IMG[n], X - x * z, by - y * z, w * z, h * z); }
function bola(f, by, z) { const [n, w, h, x, y] = f, r = 85 * z * .985; c.save(); c.shadowColor = "rgba(0,0,0,.45)"; c.shadowBlur = 22; c.shadowOffsetY = 8; c.fillStyle = "#222"; c.beginPath(); c.arc(X, by, r - 2, 0, 7); c.fill(); c.restore(); c.save(); c.beginPath(); c.arc(X, by, r, 0, 7); c.clip(); c.drawImage(IMG[n], X - x * z, by - y * z, w * z, h * z); c.restore(); }
window.__dur = DUR; window.__ev = EV.map((e) => e[0]); window.__anos = ANOS; window.__fim = FIM;
window.__pronto = Promise.all([...new Set([...TODAS, FINAL, BOLA].map((f) => f[0])), "mosca"].map((n) => new Promise((r) => { const i = new Image(); i.onload = r; i.onerror = () => { console.log("faltou", n); r(); }; i.src = `assets/img/${n == "mosca" ? "mosca-goat.png" : n + ".jpg"}`; IMG[n] = i; })));
