// v6 (pedido do dono: a v5 ficou lenta; manter a troca de fotos, de forma natural): 1 s por ano (2 batidas) e DUAS fotos do próprio ano.
// A 1ª foto sobe com o ano; a 2ª entra na batida em que os gols travam (rosto no mesmo lugar, fusão curta com a câmera avançando). A bola voa de uma para a outra.
// __seek(t) desenha o quadro t (30 qps, com borrão de movimento nas viradas). 120 BPM: tudo em múltiplos de 0,5 s.
const X = 540, W0 = 1080, H0 = 1920, R = 165, CAPN = 410, Q = 1.5 / 38, FPS = 30;
const c = document.getElementById("c").getContext("2d"), IMG = {};
const cl = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - cl(x)) ** 3, io = (x) => ((x = cl(x)), x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), mix = (a, b, p) => a + (b - a) * p;
const A = Object.keys(D.gols); let soma = 0;
let tt = 2; const LONGO = { 2002: 1.5, 2013: 1.5 }, ANOS = A.map((a) => { const o = { a, t: tt, g: D.gols[a] }; tt += LONGO[a] || 1; return o; }); // 2002 (apresenta o formato) e 2013 (recorde) respiram meio segundo a mais
const TF = tt, TR = TF + 1, DUR = TR + 4; // TF = bloco final chega; TR = 992 trava
// ---- fotos: UMA por ano, do próprio ano (assets/ano/<ano>.jpg, 1188x2112), tela cheia, com aproximação lenta
const BL = [], novo = (b) => BL.push(b);
// fotos com bola de verdade [x, y, raio] em px da foto 1188x2112: a amarela gira no lugar dela, no pé dele (nunca duas bolas); nas outras, sobe pelo vão do número
const REAL = { 2002: [515, 1991, 134], 2005: [293, 1972, 124], 2009: [490, 1698, 108], 2010: [160, 1870, 127], 2013: [1064, 1991, 115], 2022: [725, 1797, 105], 2023: [670, 1937, 115], 2026: [1050, 1962, 121], "2003b": [130, 2005, 135], "2010b": [715, 1965, 110] };
novo({ ab: 1, a: "2024", de: 0, fr: () => 19 }); // abertura: uma foto só, com o título
const ANT = .46; ANOS.forEach((o) => novo({ o, a: o.a, de: o.t - ANT, fr: (t) => 19 + (t - o.t) / Q }));
novo({ fim: 1, de: TF - ANT, fr: (t) => Math.min(24, 19 + (t - TF) / Q) });
const suave = (x) => { x = cl(x); return x < .35 ? 2.9 * x * x : 1 - (1 - .35525) * ((1 - x) / .65) ** 3.1; }, ENTRA = .4, sobe = (t) => 1920 * (1 - suave(t / ENTRA)); // a foto nova sobe inteira e empurra a anterior
// ---- texto
let CAP = .72; const fonte = (cap) => (c.font = `${cap / CAP}px LG`);
function txt(s, x, y, cap, al = "center", sx = 1) { fonte(cap); c.save(); c.translate(x, y); c.scale(sx, 1); c.textAlign = al; c.textBaseline = "alphabetic"; c.letterSpacing = cap * .012 + "px"; c.lineJoin = "miter"; c.miterLimit = 3; c.fillStyle = c.strokeStyle = "#fff"; c.lineWidth = cap * .022; c.strokeText(s, 0, 0); c.fillText(s, 0, 0); c.restore(); }
const larg = (s, cap) => { fonte(cap); c.letterSpacing = cap * .012 + "px"; const m = c.measureText(s).width; c.letterSpacing = "0px"; return m; };
const ajusta = (s, w) => w / larg(s, 100) * 100; // altura da letra para a palavra ficar com a largura w
const T2 = -.12, FUSAO = .17; // a 2ª foto começa a entrar 0,12 s antes da batida
const zA = (b, t) => (1080 / 1188) * (1 + .03 * cl((t - b.de) / .5) + (b.o ? .1 * cl((t - b.o.t - T2) / FUSAO) ** 2 : .06 * cl(t / 2)));
const zB = (b, t) => { const k = t - b.o.t - T2; return (1080 / 1188) * (1.01 + .07 * (1 - out3(k / .45)) + .03 * k); };
const poe = (n, z) => c.drawImage(IMG["a" + n], X - 594 * z, 560 - 616 * z, 1188 * z, 2112 * z);
function foto(b, t) { const p = b.o ? cl((t - b.o.t - T2) / FUSAO) : 0; if (p < 1) poe(b.a, zA(b, t)); if (p > 0) { c.globalAlpha = p * p * (3 - 2 * p); poe(b.a + "b", zB(b, t)); c.globalAlpha = 1; } }
const lugar = (n, z, pad) => { const q = REAL[n]; return q ? [X + (q[0] - 594) * z, 560 + (q[1] - 616) * z, q[2] * z * 1.13] : pad; };
function bolaAno(b, t, k) { const de = lugar(b.a, zA(b, t), [X, 1480, 150]), ate = lugar(b.a + "b", zB(b, t), [X, 1050 - 26 * cl((t - b.o.t) / 1.2), 136]), p = io((t - b.o.t + .2) / .34); bola(mix(de[1], ate[1], p) - 90 * Math.sin(Math.PI * p) * (REAL[b.a] ? 1 : 0), k, mix(de[2], ate[2], p), mix(de[0], ate[0], p)); }
function bola(y, k, r = R, X = 540) { const i = ((k * 7) % 24 + 24) % 24; c.drawImage(IMG.bola, i % 6 * 320, Math.floor(i / 6) * 320, 320, 320, X - r, y - r, 2 * r, 2 * r); }
function gols(g, a, y) { // "60 (bola) GOLS / EM 2011": número à esquerda, texto à direita, a bola passa no vão
  const base = y + CAPN / 2, s = String(g); txt(s, 396, base, CAPN, "right", .94); const x = 688, w = 356, c1 = ajusta("GOLS", w), t2 = "EM " + a, c2 = ajusta(t2, w), k = 1; c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; txt(g == 1 ? "GOL" : "GOLS", x, base - CAPN + c1, c1, "left"); txt(t2, x, base, c2, "left"); c.shadowColor = "transparent"; }
const DX = 230; // foto final puxada para a esquerda: rosto do Cristiano no meio, longe da mosca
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
  else if (f < 16) txt(b.a, X, m + CAPN / 2, CAPN);
  else { const k = f - 19, e = k >= 0 ? 1 + .05 * Math.exp(-k * .5) : 1; c.save(); c.translate(X, m); c.scale(e, e); c.translate(-X, -m); gols(f >= 19 ? b.o.g : Math.max(1, Math.round(b.o.g * (f - 15.5) / 3.5)), b.o.a, m); c.restore(); }
  c.shadowColor = "transparent";
  if (fim) bola(FINAL[4] * zf, t > TR ? Math.floor(TR * FPS) : n, R * mix(1, .8, cresce), X - DX); else if (!b.ab) bolaAno(b, t, n);
  c.shadowColor = "rgba(0,0,0,.75)"; c.shadowBlur = 22; if (fim && tr > .35) txt("GOLS NA CARREIRA", X, 1242, 96); if (fim && tr > 1) txt("FALTAM 8 PARA O GOL 1000", X, 1334, 60); c.shadowColor = "transparent"; c.restore();
}
function quadro(t) {
  t = Math.min(t, DUR - .001); const n = Math.floor(t * 25 + .01); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920); c.letterSpacing = "0px";
  c.font = "1000px LG"; CAP = c.measureText("H").actualBoundingBoxAscent / 1000; BL.forEach((b, i) => { const p = BL[i + 1]; if (t >= b.de - .001 && (!p || t < p.de + ENTRA)) bloco(b, t, n, p); }); // a que entra empurra a que sai: nunca sobra preto
  c.drawImage(IMG.mosca, 874, 150, 150, 150 * IMG.mosca.height / IMG.mosca.width);
}
const V = document.getElementById("c"), M = Object.assign(document.createElement("canvas"), { width: 1080, height: 1920 }), mc = M.getContext("2d");
function __seek(t) { // borrão de movimento: na virada de ano, média de 12 instantes dentro do quadro (obturador de 180 graus)
  if (!BL.some((b) => !b.ab && t > b.de - .04 && t < b.de + ENTRA)) return quadro(t);
  for (let i = 0; i < 12; i++) { quadro(t + i / 12 * .5 / FPS); mc.globalAlpha = 1 / (i + 1); mc.drawImage(V, 0, 0); } c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(M, 0, 0); }
window.__dur = DUR;
window.__pronto = Promise.all([[FINAL[0], `assets/cor/${FINAL[0]}.jpg`], ["mosca", "assets/img/mosca-goat.png"], ["bola", "assets/img/bola.png"], ...A.flatMap((a) => [a, a + "b"]).map((a) => ["a" + a, `assets/ano/${a}.jpg`])].map(([n, s]) => new Promise((r) => { const i = new Image(); i.onload = r; i.onerror = () => { console.log("faltou", n); r(); }; i.src = s; IMG[n] = i; })));