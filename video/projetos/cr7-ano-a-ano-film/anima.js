// v5 (pedido do dono): uma foto por ano, sempre do próprio ano, tela cheia; troca só na virada do ano (a nova sobe empurrando a anterior).
// Da referência ficam o número branco gigante, a bola amarela girando que sobe pelo vão e o bloco que empurra; BOLA_Y = altura da bola no GIF, 38 quadros = 1,5 s.
// __seek(t) desenha o quadro t (25 qps). 120 BPM: os gols de cada ano travam no quadro 19, na batida o.t.
const X = 540, W0 = 1080, H0 = 1920, R = 165, CAPN = 410, VOLTA = 1.5, FPS = 25;
const c = document.getElementById("c").getContext("2d"), IMG = {};
const cl = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - cl(x)) ** 3, io = (x) => ((x = cl(x)), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), mix = (a, b, p) => a + (b - a) * p;
const BOLA_Y = [[1, 126], [7, 123], [11, 119], [16, 104], [20, 93], [24, 81], [28, 71], [32, 58], [36, 47], [38, 39], [40, 33], [42, 27], [44, 23], [50, 20]];
const lin = (T, f, k = 1) => { if (f <= T[0][0]) return T[0][k]; for (let i = 1; i < T.length; i++) if (f <= T[i][0]) return mix(T[i - 1][k], T[i][k], (f - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T.at(-1)[k]; };
const A = Object.keys(D.gols); let soma = 0;
const T1 = 2.5, ANOS = A.map((a, i) => { const o = { a, t: T1 + i * VOLTA, g: D.gols[a], antes: soma }; soma += o.g; return o; });
const TF = T1 + 25 * VOLTA, TR = TF + 1, DUR = TR + 4.5; // TF = bloco final chega; TR = 992 trava
// ---- fotos: UMA por ano, do próprio ano (assets/ano/<ano>.jpg, 1188x2112), tela cheia, com aproximação lenta
const BL = [], novo = (b) => BL.push(b);
// fotos com bola de verdade [x, y, raio] em px da foto 1188x2112: a amarela gira no lugar dela, no pé dele (nunca duas bolas); nas outras, sobe pelo vão do número
const REAL = { 2002: [515, 1991, 134], 2005: [293, 1972, 124], 2009: [490, 1698, 108], 2010: [160, 1870, 127], 2013: [1064, 1991, 115], 2022: [725, 1797, 105], 2023: [670, 1937, 115], 2026: [1050, 1962, 121] };
novo({ ab: 1, a: "2024", de: 0, fr: () => 19 }); // abertura: uma foto só, com o título
ANOS.forEach((o) => novo({ o, a: o.a, de: o.t - 13 * VOLTA / 38, fr: (t) => 19 + (t - o.t) / VOLTA * 38 }));
novo({ fim: 1, de: TF - 13 * VOLTA / 38, fr: (t) => Math.min(24, 19 + (t - TF) / VOLTA * 38) });
const ENTRA = .32, sobe = (t) => 1920 * (1 - out3(t / ENTRA)); // a foto nova sobe inteira e empurra a anterior
// ---- texto
let CAP = .72; const fonte = (cap) => (c.font = `${cap / CAP}px LG`);
function txt(s, x, y, cap, al = "center", sx = 1) { fonte(cap); c.save(); c.translate(x, y); c.scale(sx, 1); c.textAlign = al; c.textBaseline = "alphabetic"; c.letterSpacing = cap * .012 + "px"; c.lineJoin = "miter"; c.miterLimit = 3; c.fillStyle = c.strokeStyle = "#fff"; c.lineWidth = cap * .022; c.strokeText(s, 0, 0); c.fillText(s, 0, 0); c.restore(); }
const larg = (s, cap) => { fonte(cap); c.letterSpacing = cap * .012 + "px"; const m = c.measureText(s).width; c.letterSpacing = "0px"; return m; };
const ajusta = (s, w) => w / larg(s, 100) * 100; // altura da letra para a palavra ficar com a largura w
const ESC = (b, t) => { const k = b.o ? t - b.o.t : -1; return (1080 / 1188) * (1 + .055 * cl((t - b.de) / 2) + .025 * Math.exp(-Math.max(0, k) * 9) * (k >= 0)); }; // cresce devagar, com um toque na batida em que os gols travam
function foto(b, t) { const z = ESC(b, t); c.drawImage(IMG["a" + b.a], X - 594 * z, 560 - 616 * z, 1188 * z, 2112 * z); }
function bola(y, k, r = R, X = 540) { const i = ((k * 7) % 24 + 24) % 24; c.drawImage(IMG.bola, i % 6 * 320, Math.floor(i / 6) * 320, 320, 320, X - r, y - r, 2 * r, 2 * r); }
function gols(g, a, y) { // "60 (bola) GOLS / EM 2011": número à esquerda, texto à direita, a bola passa no vão
  const base = y + CAPN / 2, s = String(g); txt(s, 396, base, CAPN, "right", .94); const x = 688, w = 356, c1 = ajusta("GOLS", w), t2 = "EM " + a, c2 = ajusta(t2, w), k = 1; c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; txt(g == 1 ? "GOL" : "GOLS", x, base - CAPN + c1, c1, "left"); txt(t2, x, base, c2, "left"); c.shadowColor = "transparent"; }
const DX = 230; // foto final puxada para a esquerda: rosto do Cristiano no meio, longe da mosca
const BY = (f) => f < 19 ? 1470 : mix(1470, 740, (lin(BOLA_Y, 19) - lin(BOLA_Y, f)) / (lin(BOLA_Y, 19) - 20));
function bloco(b, t, n, prox) {
  const f = b.fr(t), fim = b.fim, tr = fim ? t - TR : -1, cresce = fim ? io((t - TR + .12) / .4) : 0, m = 1050;
  const dy = (b.ab ? 0 : sobe(t - b.de)) - (prox && t > prox.de ? (1920 - sobe(t - prox.de)) : 0), zf = 1920 / FINAL[2] * (1.004 + .035 * out3((t - b.de) / 5.5));
  c.save(); c.translate(0, dy); c.beginPath(); c.rect(0, 0, 1080, 1920); c.clip();
  if (fim) c.drawImage(IMG[FINAL[0]], X - DX - FINAL[3] * zf, 0, FINAL[1] * zf, FINAL[2] * zf); else foto(b, t);
  const g = c.createLinearGradient(0, 700, 0, 1500); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(.4, "rgba(0,0,0,.42)"); g.addColorStop(.75, "rgba(0,0,0,.42)"); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.fillRect(0, 700, 1080, 800);
  c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 30;
  if (fim) { const v = t >= TR ? 992 : Math.min(991, Math.round(992 * out3((t - b.de) / (TR - b.de)))), e = tr >= 0 ? 1 + .07 * (1 - out3(tr / .25)) : 1, cap = mix(CAPN, 500, cresce), y = mix(m, 860, cresce);
    c.save(); c.translate(X, y); c.scale(e, e); txt(String(v), 0, cap / 2, cap); c.restore(); }
  else if (b.ab) { const e = 1 + .12 * Math.exp(-t * 9); c.save(); c.translate(X, m); c.scale(e, e); const w = 900, c1 = ajusta("GOLS DO", w * .62), c2 = ajusta("CRISTIANO", w), c3 = 92; txt("GOLS DO", 0, -c2 / 2 - 34, c1); txt("CRISTIANO", 0, c2 / 2, c2); txt("ANO A ANO", 0, c2 / 2 + 34 + c3, c3); c.restore(); }
  else if (f < 13) txt(b.a, X, m + CAPN / 2, CAPN);
  else { const k = f - 19, e = k >= 0 ? 1 + .05 * Math.exp(-k * .5) : 1; c.save(); c.translate(X, m); c.scale(e, e); c.translate(-X, -m); gols(f >= 19 ? b.o.g : Math.max(1, Math.round(b.o.g * (f - 12.5) / 6.5)), b.o.a, m); c.restore(); }
  c.shadowColor = "transparent";
  if (fim) bola(FINAL[4] * zf, t > TR ? Math.floor(TR * FPS) : n, R * mix(1, .8, cresce), X - DX); else if (!b.ab) { const q = REAL[b.a], z = ESC(b, t); if (q) bola(560 + (q[1] - 616) * z, n, q[2] * z * 1.13, X + (q[0] - 594) * z); else bola(BY(f), n); }
  c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; if (fim && tr > .35) txt("GOLS NA CARREIRA", X, 1242, 96); if (fim && tr > 1) txt("FALTAM 8 PARA O GOL 1000", X, 1334, 60); c.shadowColor = "transparent"; c.restore();
}
function __seek(t) {
  t = Math.min(t, DUR - .001); const n = Math.floor(t * FPS + .01); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920); c.letterSpacing = "0px";
  c.font = "1000px LG"; CAP = c.measureText("H").actualBoundingBoxAscent / 1000; BL.forEach((b, i) => { const p = BL[i + 1]; if (t >= b.de - .001 && (!p || t < p.de + ENTRA)) bloco(b, t, n, p); }); // a que entra empurra a que sai: nunca sobra preto
  c.drawImage(IMG.mosca, 874, 150, 150, 150 * IMG.mosca.height / IMG.mosca.width);
}
window.__dur = DUR;
window.__pronto = Promise.all([[FINAL[0], `assets/cor/${FINAL[0]}.jpg`], ["mosca", "assets/img/mosca-goat.png"], ["bola", "assets/img/bola.png"], ...A.map((a) => ["a" + a, `assets/ano/${a}.jpg`])].map(([n, s]) => new Promise((r) => { const i = new Image(); i.onload = r; i.onerror = () => { console.log("faltou", n); r(); }; i.src = s; IMG[n] = i; })));