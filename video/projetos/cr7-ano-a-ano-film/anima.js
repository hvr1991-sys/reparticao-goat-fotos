// v4: fotos na tela INTEIRA (pedido do dono: nada de preto em cima e embaixo). O bloco novo sobe abrindo por cima do anterior, que segue cheio até ser coberto.
// Medidas da referência: POS = topo e largura do bloco em cada quadro do GIF (38 quadros = 1 volta = 1,5 s), BOLA_Y = altura da bola dentro do bloco.
// Uma foto nova a cada quadro, empilhadas e presas na bola; um número branco só; bola sempre a mesma, girando; bloco branco que tapa e solta o número na saída.
// __seek(t) desenha o quadro t (25 qps). 120 BPM: os gols de cada ano travam no quadro 19, na batida o.t.
const X = 540, W0 = 1080, H0 = 1920, K = 940 / 161, KX = 1080 / 248, R = 165, CAPN = 410, VOLTA = 1.5, FPS = 25;
const c = document.getElementById("c").getContext("2d"), IMG = {};
const cl = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - cl(x)) ** 3, io = (x) => ((x = cl(x)), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), mix = (a, b, p) => a + (b - a) * p;
// medido no GIF (tela de 250): [quadro, topo, largura]
const POS = [[1, 252, 0], [2, 224, 1], [3, 197, 7], [4, 172, 20], [5, 154, 43], [6, 137, 83], [7, 111, 121], [8, 98, 150], [9, 89, 171], [10, 82, 187], [11, 75, 200], [12, 70, 212], [13, 65, 221], [14, 61, 228], [15, 57, 234], [16, 55, 238], [17, 53, 243], [18, 51, 246], [19, 49, 248], [20, 47.5, 248], [22, 45.5, 248], [24, 44.3, 248], [28, 43.4, 248], [30, 42, 248], [32, 40, 247], [33, 38, 246], [34, 36, 243], [35, 34, 241], [36, 31, 237], [37, 28, 232], [38, 24, 224], [39, 19, 216], [40, 14, 205], [41, 8, 192], [42, 0, 177], [43, -9, 157], [44, -20, 129], [45, -33, 90], [46, -51, 49], [47, -76, 21], [48, -109, 7], [49, -137, 1], [50, -165, 0]];
const BOLA_Y = [[1, 126], [7, 123], [11, 119], [16, 104], [20, 93], [24, 81], [28, 71], [32, 58], [36, 47], [38, 39], [40, 33], [42, 27], [44, 23], [50, 20]];
const lin = (T, f, k = 1) => { if (f <= T[0][0]) return T[0][k]; for (let i = 1; i < T.length; i++) if (f <= T[i][0]) return mix(T[i - 1][k], T[i][k], (f - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T.at(-1)[k]; };
const A = Object.keys(D.gols); let soma = 0;
const T1 = 2.5, ANOS = A.map((a, i) => { const o = { a, t: T1 + i * VOLTA, g: D.gols[a], antes: soma }; soma += o.g; return o; });
const TF = T1 + 25 * VOLTA, TR = TF + 1, DUR = TR + 4.5; // TF = bloco final chega; TR = 992 trava
// ---- fotos. CARA = rosto [x, y, altura da cabeça] nas folhas de contato, em px da miniatura (240x264)
const FORA = ["f-2005-1", "f-2006-1", "f-2008-1", "f-2012-3", "f-2013-1", "f-2021-3", "f-2021-8", "f-2024-1", "f-2025-1", "f-2025-4", "f-2025-6", "f-2004-1", "f-2013-3", "f-2017-1"]; // 2017-1: quem aparece no centro é outro jogador
const CARA = { "f-2002-0": [100, 45, 85], "f-2002-1": [125, 60, 90], "f-2003-0": [110, 50, 48], "f-2003-1": [120, 50, 36], "f-2004-0": [112, 48, 34], "f-2004-2": [110, 50, 44], "f-2005-0": [115, 50, 36], "f-2005-2": [105, 50, 48], "f-2006-0": [125, 60, 44], "f-2006-3": [110, 55, 44], "f-2007-1": [120, 55, 46], "f-2008-2": [95, 95, 95], "f-2008-3": [125, 60, 78], "f-2012-0": [150, 55, 68], "f-2012-2": [100, 45, 58], "f-2014-0": [102, 60, 36], "f-2014-1": [92, 35, 42], "f-2015-1": [92, 35, 42], "f-2015-2": [115, 45, 68], "f-2016-0": [86, 35, 48], "f-2016-1": [125, 22, 50], "f-2017-2": [135, 30, 48], "f-2018-0": [92, 65, 58], "f-2018-1": [133, 60, 62], "f-2018-2": [130, 58, 130], "f-2019-1": [100, 75, 44] };
const VIZ = { 2003: [2004, 2005], 2004: [2003, 2005], 2005: [2004], 2007: [2006], 2008: [2007], 2013: [2012], 2014: [2015], 2015: [2014], 2016: [2017], 2017: [2016], 2018: [2017], 2019: [2020], 2020: [2019], 2022: [2021] };
const usa = (a) => (F[a] || []).filter((f) => !FORA.includes(f[0])), rnd = (s) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const ZB = [1.5, 1.22, 1.7, 1.3, 1.6];
// camada: foto f; z = tamanho; modo "b" = presa na bola; "a" = rosto no alto; "r" = rosto no canto de baixo (a bola já subiu)
function escolhe(P, fr, s, i) { const nb = P.filter((f) => f[5]), nc = P.filter((f) => CARA[f[0]]); let L = P, tarde = fr > 30;
  if (tarde && nc.length && i % 2) L = nc; else if (nb.length > 1) L = i % 4 == 3 && nc.length ? nc : nb;
  const f = L[(i * (L.length > 6 ? 5 : L.length > 3 ? 3 : 1) + s) % L.length], q = rnd(s * 50 + i), q2 = rnd(s * 31 + i * 7), m = CARA[f[0]];
  const cx = 1, cy = [1, 1, 1, .7, 1][(i + s) % 5];
  if (!f[5]) { const zc = Math.max(1080 / f[1], 1920 / f[2]), z = zc * [1, 1.35, 1.12, 1.6, 1.22][(i + s) % 5]; let ax = f[1] / 2, ay = f[2] / 2;
    if (m) { const sc = Math.min(240 / f[1], 264 / f[2]); ax = m[0] / sc + (q2 - .5) * 300 / z; ay = m[1] / sc + (960 - mix(470, 640, q)) / z; } else ay = f[2] * (.3 + .4 * q);
    const mx = 540 / z, my = 960 / z; return { f, z, ax: Math.max(mx, Math.min(f[1] - mx, ax)), ay: Math.max(my, Math.min(f[2] - my, ay)), m: "c", cx: 1, cy: 1 }; }
  return { f, z: ZB[(i + s) % 5], ax: f[3], ay: f[4], m: "b", cx, cy }; }
function pilha(b, n0, n1) { const L = []; for (let n = n0; n <= n1; n++) { const fr = b.fr(n / FPS), pool = typeof b.P == "function" ? b.P(n / FPS) : b.P; L.push([n, escolhe(pool, b.fim ? 10 : fr, b.s, n - n0)]); } return L; }
const TODAS = A.flatMap(usa).filter((f) => f[5]), BL = [];
const novo = (b) => { b.n0 = Math.max(-12, Math.ceil(b.de * FPS)); b.L = pilha(b, b.n0, Math.floor(b.ate * FPS)); BL.push(b); };
novo({ ab: 1, de: -.4, ate: 2.6, s: 3, P: TODAS, fr: (t) => t < 1 ? 17 + 2 * t : 19 + (t - 1) / VOLTA * 38 });
ANOS.forEach((o, i) => { const fr = (t) => 19 + (t - o.t) / VOLTA * 38; let P = usa(o.a); if (P.length < 5) P = [...P, ...(VIZ[o.a] || []).flatMap(usa)]; novo({ o, s: i + 1, P, fr, de: o.t - 18 * VOLTA / 38, ate: o.t + 38 * VOLTA / 38 }); });
novo({ fim: 1, de: TF - 18 * VOLTA / 38, ate: TR - .001, s: 9, P: TODAS, fr: (t) => Math.min(24, 19 + (t - TF) / VOLTA * 38) });
// ---- texto
let CAP = .72; const fonte = (cap) => (c.font = `${cap / CAP}px LG`);
function txt(s, x, y, cap, al = "center", sx = 1) { fonte(cap); c.save(); c.translate(x, y); c.scale(sx, 1); c.textAlign = al; c.textBaseline = "alphabetic"; c.letterSpacing = cap * .012 + "px"; c.lineJoin = "miter"; c.miterLimit = 3; c.fillStyle = c.strokeStyle = "#fff"; c.lineWidth = cap * .022; c.strokeText(s, 0, 0); c.fillText(s, 0, 0); c.restore(); }
const larg = (s, cap) => { fonte(cap); c.letterSpacing = cap * .012 + "px"; const m = c.measureText(s).width; c.letterSpacing = "0px"; return m; };
const ajusta = (s, w) => w / larg(s, 100) * 100; // altura da letra para a palavra ficar com a largura w
// foto cheia mostrando só o que fica acima da bola dela (assim nunca aparecem duas bolas): cobre de y0 até y1
function cobre(f, y0, y1) { const util = f[5] ? f[4] - 105 : f[2], h = y1 - y0, z = Math.max(1080 / f[1], h / util), m = CARA[f[0]], sc = m && Math.min(240 / f[1], 264 / f[2]), mx = 540 / z, sobra = util - h / z;
  const ax = Math.max(mx, Math.min(f[1] - mx, m ? m[0] / sc : f[3])), y = m ? Math.max(0, Math.min(sobra, m[1] / sc - h * .4 / z)) : sobra * .55; c.drawImage(IMG[f[0]], ax - mx, y, 1080 / z, h / z, 0, y0, 1080, h); }
function camada(l, by, baixo) { const [n, w, hh] = l.f, z = l.z, ay = l.m == "b" ? by : 960; c.save();
  if (l.m == "b") { const fim = by + (hh - l.ay) * z; if (l.cx < 1 || l.cy < 1) { c.beginPath(); c.rect(X - 540 * l.cx, by - 1500 * l.cy, 1080 * l.cx, 3000); c.clip(); } if (fim < 1920) cobre(baixo, fim, 1920); }
  c.drawImage(IMG[n], X - l.ax * z, ay - l.ay * z, w * z, hh * z); c.restore(); }
function bola(y, k, r = R, X = 540) { const i = ((k * 7) % 24 + 24) % 24; c.drawImage(IMG.bola, i % 6 * 320, Math.floor(i / 6) * 320, 320, 320, X - r, y - r, 2 * r, 2 * r); }
function gols(g, a, y) { // "60 (bola) GOLS / EM 2011": número à esquerda, texto à direita, a bola passa no vão
  const base = y + CAPN / 2, s = String(g); txt(s, 396, base, CAPN, "right", .94); const x = 688, w = 356, c1 = ajusta("GOLS", w), t2 = "EM " + a, c2 = ajusta(t2, w), k = 1; c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; txt(g == 1 ? "GOL" : "GOLS", x, base - CAPN + c1, c1, "left"); txt(t2, x, base, c2, "left"); c.shadowColor = "transparent"; }
const DX = 230; // foto final puxada para a esquerda: rosto do Cristiano no meio, longe da mosca
const BY = (f) => f < 19 ? 1470 + (lin(POS, f) - 49) * K : mix(1470, 400, (lin(BOLA_Y, 19) - lin(BOLA_Y, f)) / (lin(BOLA_Y, 19) - 20)) - Math.max(0, f - 40) * 45;
function bloco(b, t, n) {
  const f = b.fr(t); if (f < 1.5 || f > 57 || t < b.de - .01 || (!b.fim && t > b.ate + .04)) return; const fim = b.fim, tr = fim ? t - TR : -1, cresce = fim ? io((t - TR + .12) / .4) : 0;
  const w = b.ab || f > 17 ? 1080 : Math.min(1080, lin(POS, f, 2) * KX * 1.07), top = b.ab ? 0 : 1920 * (1 - out3((f - 1) / 10)), cy = 960 + (lin(POS, f) + 80.5 - 125) * K, zf = 1920 / FINAL[2] * (1.004 + .035 * out3(tr / 4.5)), by = tr >= -.02 && fim ? FINAL[4] * zf : BY(f);
  c.save(); c.beginPath(); c.rect(X - w / 2, top, w, 1920 - top); c.clip();
  if (fim && tr >= -.02) { c.drawImage(IMG[FINAL[0]], X - DX - FINAL[3] * zf, 0, FINAL[1] * zf, FINAL[2] * zf); const g = c.createLinearGradient(0, 450, 0, 1450); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(.35, "rgba(0,0,0,.42)"); g.addColorStop(.85, "rgba(0,0,0,.5)"); g.addColorStop(1, "rgba(0,0,0,0)"); c.globalAlpha = cl(tr / .3); c.fillStyle = g; c.fillRect(0, 0, 1080, 1920); }
  else { let i = 0; while (i + 1 < b.L.length && b.L[i + 1][0] <= n) i++; const viz = (k) => b.L[Math.max(0, k)][1].f, face = (k) => { for (let j = 0; j < 9; j++) if (CARA[viz(k - j)[0]]) return viz(k - j); return viz(k - 2); };
    cobre(face(i - 6), 0, 1920); for (let j = Math.max(0, i - 4); j <= i; j++) camada(b.L[j][1], by, face(j - 1)); }
  c.restore();
  const m = cy; if (f >= 2.5 && f < (fim ? 99 : 46)) { c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 30;
    if (f >= 42.5) { } else if (b.ab) txt(A[Math.max(0, Math.min(24, Math.floor(t / 1.62 * 25)))], X, m + CAPN / 2, CAPN);
    else if (fim) { const g = t >= TR ? 992 : Math.min(991, Math.round(992 * out3((t - b.de) / (TR - b.de)))), e = tr >= 0 ? 1 + .07 * (1 - out3(tr / .25)) : 1, cap = mix(CAPN, 500, cresce), y = mix(cy, 860, cresce);
      c.save(); c.translate(X, y); c.scale(e, e); txt(String(g), 0, cap / 2, cap); c.restore(); }
    else if (f < 13) txt(b.o.a, X, m + CAPN / 2, CAPN);
    else gols(f >= 19 ? b.o.g : Math.max(1, Math.round(b.o.g * (f - 12.5) / 6.5)), b.o.a, m);
    c.shadowColor = "transparent"; if (!fim) { const x0 = b.ab ? 150 : 14, x1 = b.ab ? 930 : 1052, L = x1 - x0, q = f < 36.5 ? 0 : f < 38.5 ? [0, .07] : f < 40.5 ? [0, .54] : f < 42.5 ? [0, 1] : f < 44.5 ? [.27, 1] : f < 45.7 ? [.72, 1] : 0;
      if (q) { c.fillStyle = "#fff"; c.fillRect(x0 + L * q[0], m - CAPN / 2 - 12, L * (q[1] - q[0]), CAPN + 24); } } }
  if (f < 52) bola(by, fim && t > TR ? Math.floor(TR * FPS) : n, fim ? R * mix(1, .8, cresce) : R, fim && tr >= -.02 ? X - DX : X);
  c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; if (fim && tr > .35) txt("GOLS NA CARREIRA", X, 1242, 96); if (fim && tr > 1) txt("FALTAM 8 PARA O GOL 1000", X, 1334, 60); c.shadowColor = "transparent";
}
function __seek(t) {
  t = Math.min(t, DUR - .001); const n = Math.floor(t * FPS + .01); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920); c.letterSpacing = "0px";
  c.font = "1000px LG"; CAP = c.measureText("H").actualBoundingBoxAscent / 1000; for (const b of BL) bloco(b, t, n); // o que entra cobre o que sai: nunca sobra preto
  if (t < 1.72) { c.shadowColor = "rgba(0,0,0,.8)"; c.shadowBlur = 26; txt("GOLS DO CRISTIANO", X, 470, 116); txt("ANO A ANO", X, 566, 66); c.shadowColor = "transparent"; }
  c.drawImage(IMG.mosca, 874, 150, 150, 150 * IMG.mosca.height / IMG.mosca.width);
}
window.__dur = DUR;
window.__pronto = Promise.all([...new Set([...A.flatMap((a) => F[a]), FINAL].map((f) => f[0])), "mosca", "bola"].map((n) => new Promise((r) => { const i = new Image(); i.onload = r; i.onerror = () => { console.log("faltou", n); r(); }; i.src = n == "mosca" ? "assets/img/mosca-goat.png" : n == "bola" ? "assets/img/bola.png" : `assets/cor/${n}.jpg`; IMG[n] = i; })));
