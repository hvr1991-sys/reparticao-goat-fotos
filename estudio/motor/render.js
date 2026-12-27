// Motor de composição do Estúdio. O MESMO código roda no editor web e no agente (linha de comando),
// por isso a prévia e o arquivo exportado são o mesmo desenho.
import * as P from './pixels.js';
const { hex, css, clamp } = P;

export const novoCanvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
const cx2 = c => c.getContext('2d', { willReadFrequently: true });
const pega = c => cx2(c).getImageData(0, 0, c.width, c.height);
const poe = (c, d) => cx2(c).putImageData(d, 0, 0);
const copia = c => { const n = novoCanvas(c.width, c.height); cx2(n).drawImage(c, 0, 0); return n; };

// ---------------- geometria ----------------
export function matriz(L) { // caixa x,y,w,h com rotação/inclinação em torno do centro
  const w = L.w || 0, h = L.h || 0, r = (L.rot || 0) * Math.PI / 180, sx = L.flipX ? -1 : 1, sy = L.flipY ? -1 : 1, k = Math.tan((L.inclinar || 0) * Math.PI / 180);
  const co = Math.cos(r), si = Math.sin(r), cx = L.x + w / 2, cy = L.y + h / 2;
  const a = co * sx, b = si * sx, c = (co * -k - si) * sy, d = (si * -k + co) * sy;
  return [a, b, c, d, cx - a * w / 2 - c * h / 2, cy - b * w / 2 - d * h / 2];
}
export const aplicaM = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
export function cantos(L, w = L.w, h = L.h) { if (L.quad) return L.quad; const m = matriz(L); return [[0, 0], [w, 0], [w, h], [0, h]].map(p => aplicaM(m, ...p)); }

function homografia(q) { // quadrado unitário -> quad
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3, z = dx1 * dy2 - dx2 * dy1;
  if (Math.abs(z) < 1e-9) throw new Error('Perspectiva inválida: os quatro cantos estão alinhados');
  const g = (dx3 * dy2 - dx2 * dy3) / z, h = (dx1 * dy3 - dx3 * dy1) / z;
  return [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1];
}
function inv3(m) { const [a, b, c, d, e, f, g, h, i] = m, A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, t = a * A + b * B + c * C; return [A, c * h - b * i, b * f - c * e, B, a * i - c * g, c * d - a * f, C, b * g - a * h, a * e - b * d].map(v => v / t); }
/** redesenha src no destino por mapeamento inverso (u,v em 0..1), com superamostragem 2x2 e filtro bilinear */
function remapa(src, W, H, inv, bb) {
  const S = pega(src), s = P.premul(S.data), sw = src.width, sh = src.height, out = novoCanvas(W, H), D = cx2(out).createImageData(W, H), d = D.data;
  const [x0, y0, x1, y1] = bb.map((v, i) => clamp(i < 2 ? Math.floor(v) : Math.ceil(v), 0, i % 2 ? H : W)), o = [0, 0, 0, 0];
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    o[0] = o[1] = o[2] = o[3] = 0;
    for (let k = 0; k < 4; k++) {
      const uv = inv(x + .25 + (k & 1) * .5, y + .25 + (k >> 1) * .5); if (!uv || uv[0] < 0 || uv[1] < 0 || uv[0] > 1 || uv[1] > 1) continue;
      const fx = uv[0] * sw - .5, fy = uv[1] * sh - .5, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
      for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const p = (clamp(iy + j, 0, sh - 1) * sw + clamp(ix + i, 0, sw - 1)) * 4, w = (i ? tx : 1 - tx) * (j ? ty : 1 - ty); for (let c = 0; c < 4; c++) o[c] += s[p + c] * w; }
    }
    const i = (y * W + x) * 4, a = o[3] / 4; if (a < .5) continue; const m = 255 / o[3];
    d[i] = o[0] * m; d[i + 1] = o[1] * m; d[i + 2] = o[2] * m; d[i + 3] = a;
  }
  cx2(out).putImageData(D, 0, 0); return out;
}
const bbDe = q => [Math.min(...q.map(p => p[0])), Math.min(...q.map(p => p[1])), Math.max(...q.map(p => p[0])), Math.max(...q.map(p => p[1]))];
function emQuad(src, W, H, q) { const m = inv3(homografia(q)); return remapa(src, W, H, (x, y) => { const z = m[6] * x + m[7] * y + m[8]; return [(m[0] * x + m[1] * y + m[2]) / z, (m[3] * x + m[4] * y + m[5]) / z]; }, bbDe(q)); }
/** distorções: arco, onda, bojo, bandeira — sobre a caixa [x,y,w,h] da camada já desenhada */
function distorce(buf, bx, d) {
  const [x, y, w, h] = bx, W = buf.width, H = buf.height, k = (d.valor ?? 30) / 100, fq = d.ciclos ?? 1.5, pad = Math.abs(k) * Math.max(w, h) * .6 + 4, src = novoCanvas(w, h); cx2(src).drawImage(buf, -x, -y);
  const f = { arco: (u, v) => [u, v + k * (1 - 4 * (u - .5) ** 2) * .5 * (w / h) * .5 - k * .125 * (w / h)], onda: (u, v) => [u, v + k * .3 * Math.sin(u * Math.PI * 2 * fq)], bandeira: (u, v) => [u, v + k * .3 * u * Math.sin(u * Math.PI * 2 * fq)], bojo: (u, v) => { const a = u - .5, b = v - .5, r = Math.min(1, Math.hypot(a, b) * 1.6), s = 1 - k * .6 * (1 - r * r); return [.5 + a * s, .5 + b * s]; } }[d.tipo];
  if (!f) throw new Error('Distorção desconhecida: ' + d.tipo);
  return remapa(src, W, H, (px, py) => f((px - x) / w, (py - y) / h), [x - pad, y - pad, x + w + pad, y + h + pad]);
}

// ---------------- pintura: cor / degradê ----------------
function tinta(ctx, t, x, y, w, h) {
  if (!t) return null; if (typeof t === 'string') return css(t);
  const st = P.gradStops(t.cores); let g;
  if (t.estilo === 'radial') { const cx = x + w * (t.cx ?? .5), cy = y + h * (t.cy ?? .5), r = (t.raio ?? .7) * Math.max(w, h); g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r); }
  else { const a = (t.ang ?? 90) * Math.PI / 180, dx = Math.cos(a), dy = -Math.sin(a), L = (Math.abs(w * dx) + Math.abs(h * dy)) / 2 * (t.escala ?? 1), cx = x + w / 2, cy = y + h / 2; g = ctx.createLinearGradient(cx - dx * L, cy - dy * L, cx + dx * L, cy + dy * L); } // ang 90 = de baixo para cima, como no Photoshop
  const N = 24; // paradas densas: interpolação em alfa reto, igual ao Photoshop
  for (let i = 1; i < st.length; i++) for (let k = i === 1 ? 0 : 1; k <= N; k++) { const p = st[i - 1].p + (st[i].p - st[i - 1].p) * k / N, o = []; P.gradAt(st, p, o); g.addColorStop(clamp(p), `rgba(${o[0]},${o[1]},${o[2]},${o[3]})`); }
  return g;
}
export function caminho(L) {
  const p = new Path2D(), { w, h } = L;
  switch (L.forma) {
    case 'elipse': p.ellipse(w / 2, h / 2, w / 2, h / 2, 0, 0, 7); break;
    case 'poligono': L.pontos.forEach((q, i) => p[i ? 'lineTo' : 'moveTo'](q[0] - L.x, q[1] - L.y)); if (L.fechado !== false) p.closePath(); break;
    case 'linha': p.moveTo(0, 0); p.lineTo(w, h); break;
    case 'caminho': return new Path2D(L.d);
    default: { const r = [].concat(L.raio || 0).map(v => Math.min(v, w / 2, h / 2)); r[0] || r.length > 1 ? p.roundRect(0, 0, w, h, r) : p.rect(0, 0, w, h); }
  }
  return p;
}

// ---------------- tipografia ----------------
const FONTES = new Map(); // familia -> {pesos:{peso:{ps}}, semCedilha}
export function registraFonte(f) { const k = f.familia, o = FONTES.get(k) || { pesos: {} }; o.pesos[f.peso || 400] = { ps: f.ps || k.replace(/\s/g, '') }; if (f.semCedilha) o.semCedilha = true; FONTES.set(k, o); }
export async function carregaFonte(f, dados) { // dados: ArrayBuffer ou URL
  const face = new FontFace(f.familia, typeof dados === 'string' ? `url(${JSON.stringify(dados)})` : dados, { weight: String(f.peso || 400), style: f.italico ? 'italic' : 'normal' });
  await face.load(); document.fonts.add(face); registraFonte(f); return face;
}
export const fontesCarregadas = () => [...FONTES].map(([familia, o]) => ({ familia, pesos: Object.keys(o.pesos).map(Number).sort((a, b) => a - b), semCedilha: !!o.semCedilha }));
export const nomePS = (fam, peso) => { const o = FONTES.get(fam); if (!o) return fam.replace(/\s/g, ''); const ks = Object.keys(o.pesos).map(Number), k = ks.reduce((a, b) => Math.abs(b - peso) < Math.abs(a - peso) ? b : a); return o.pesos[k].ps; };
const med = () => med.c || (med.c = novoCanvas(8, 8).getContext('2d'));
const semCed = f => FONTES.get(f)?.semCedilha;
const poeFonte = (c, s, tam) => { c.font = `${s.italico ? 'italic ' : ''}${s.peso} ${tam}px "${s.fonte}", "Barlow Condensed", sans-serif`; c.fontKerning = 'normal'; };
const temLS = () => 'letterSpacing' in CanvasRenderingContext2D.prototype;
function largura(c, t, ls) { if (temLS()) { c.letterSpacing = ls + 'px'; const w = c.measureText(t).width; c.letterSpacing = '0px'; return w; } return c.measureText(t).width + ls * [...t].length; }

export function trechos(L) { // texto com *destaque*, ou L.trechos explícitos
  const base = { fonte: L.fonte || 'Barlow Condensed', peso: L.peso || 700, cor: L.cor || '#FFFFFF', italico: !!L.italico, k: 1 };
  const up = t => L.maiusculas ? t.toLocaleUpperCase('pt-BR') : t;
  if (L.trechos) return L.trechos.map(t => ({ ...base, ...t, k: (t.tam || L.tam) / L.tam, t: up(t.t) }));
  const D = L.destaque || {}, out = []; String(L.texto ?? '').split(/(?<!\\)\*/).forEach((t, i) => { if (t) out.push({ ...base, ...(i % 2 ? { cor: D.cor || base.cor, peso: D.peso || base.peso, fonte: D.fonte || base.fonte, k: D.escala || 1 } : {}), t: up(t.replace(/\\\*/g, '*')) }); });
  return out;
}
function quebra(L, tam) {
  const c = med(), ls = (L.tracking || 0) * tam / 1000, max = L.w || Infinity, linhas = [[]]; let lw = 0;
  const mede = s => { poeFonte(c, s, tam * s.k); return largura(c, semCed(s.fonte) ? s.t.replace(/Ç/g, 'C') : s.t, ls); };
  const poe1 = (s, t) => { const li = linhas[linhas.length - 1], u = li[li.length - 1]; if (u && u.o === s) u.t += t; else li.push({ ...s, o: s, t }); };
  for (const s of trechos(L)) for (const par of s.t.split(/(\n)/)) {
    if (par === '\n') { linhas.push([]); lw = 0; continue; }
    for (const w of par.split(/(\s+)/)) { if (!w) continue; const wd = mede({ ...s, t: w }); if (lw + wd - ls > max + .5 && lw > 0 && w.trim()) { linhas.push([]); lw = 0; } if (!lw && !w.trim()) continue; poe1(s, w); lw += wd; }
  }
  return linhas.map(li => { while (li.length && !li[li.length - 1].t.trim()) li.pop(); if (li.length) li[li.length - 1].t = li[li.length - 1].t.trimEnd(); let x = 0; for (const s of li) { s.x = x; s.w = mede(s); x += s.w; } return { s: li, w: Math.max(0, x - (li.length ? ls : 0)) }; });
}
/** calcula linhas, tamanho final e caixa do texto. y da camada = topo das maiúsculas da 1ª linha (alinhamento óptico) */
export function layoutTexto(L) {
  let tam = L.tam || 60, lin = quebra(L, tam);
  if (L.ajustar && L.w) {
    if (L.ajustar === 'largura') { const mx = Math.max(...lin.map(l => l.w)); let L2 = { ...L, w: null }; const m2 = Math.max(1, ...quebra(L2, 100).map(l => l.w)); tam = 100 * L.w / m2; if (L.tamMax) tam = Math.min(tam, L.tamMax); lin = quebra({ ...L, w: null }, tam); }
    else { const min = L.tamMin || tam * .5, ok = l => l.length <= (L.maxLinhas || 1) && l.every(x => x.w <= L.w + .5); while (tam > min && !ok(lin)) { tam -= Math.max(.5, tam * .015); lin = quebra(L, tam); } }
  }
  const ev = L.esticar || 1, c = med(); poeFonte(c, trechos(L)[0] || { fonte: L.fonte, peso: L.peso || 700 }, tam);
  const mH = c.measureText('H'), cap = mH.actualBoundingBoxAscent * ev, el = tam * (L.entrelinha || 1.05) * ev, larg = Math.max(0, ...lin.map(l => l.w)), al = L.alinhar || 'esquerda';
  const bx = L.w && L.ajustar !== 'largura' ? L.x : al === 'centro' ? L.x + (L.w ? L.w / 2 : 0) - larg / 2 : al === 'direita' ? L.x + (L.w || 0) - larg : L.x, bw = L.w && L.ajustar !== 'largura' ? L.w : larg;
  lin.forEach((l, i) => { l.x = al === 'centro' ? (bw - l.w) / 2 : al === 'direita' ? bw - l.w : 0; l.y = cap + i * el; });
  const desc = lin.some(l => l.s.some(s => /[a-zçÇ,;()gjpqy]/.test(s.t))) ? tam * .2 * ev : 0;
  if (L.curva) { const R = L.curva.raio; return { tam, lin, cap, el, x: L.x - R - cap, y: L.y - R - cap, w: 2 * (R + cap), h: 2 * (R + cap), desc: 0, larg, estourou: false }; }
  return { tam, lin, cap, el, x: bx, y: L.y, w: bw, h: cap + (lin.length - 1) * el, desc, larg, estourou: !!L.w && lin.some(l => l.w > L.w + 1) || !!L.maxLinhas && lin.length > L.maxLinhas };
}
function cedilhas(c, s, x, y, tam, traco) { // a fonte não tem Ç: desenha C e traça a cedilha
  let i = -1; while ((i = s.t.indexOf('Ç', i + 1)) >= 0) {
    const a = c.measureText(s.t.slice(0, i).replace(/Ç/g, 'C')).width, w = c.measureText('C').width, X = x + a + w * .46, u = tam * .045;
    const p = new Path2D(); p.moveTo(X, y - u * .4); p.lineTo(X + u * .1, y + u * 1.1); p.quadraticCurveTo(X + u * 2.7, y + u * 1.3, X + u * 2.1, y + u * 2.9); p.quadraticCurveTo(X + u * 1.2, y + u * 4.4, X - u * 1.8, y + u * 3.7);
    c.save(); c.lineWidth = u * 1.35; c.lineCap = 'butt'; c.lineJoin = 'round'; c.strokeStyle = traco || c.fillStyle; c.stroke(p); c.restore();
  }
}
/** texto sobre um círculo: L.x,L.y = centro; curva{raio, ang (90 = topo), dentro} */
function textoCurva(ctx, L, T) {
  const { raio: R, ang = 90, dentro } = L.curva, ls = (L.tracking || 0) * T.tam / 1000, ev = L.esticar || 1, l = T.lin[0]; let tot = 0; const q = []; for (const s of l.s) { poeFonte(ctx, s, T.tam * s.k); for (const ch of s.t) { const t = semCed(s.fonte) && ch === 'Ç' ? 'C' : ch, w = ctx.measureText(t).width; q.push({ ch, t, s, w }); tot += w + ls; } } tot -= ls; let p = -tot / 2; const d = dentro ? -1 : 1;
  for (const c of q) { const a = -ang * Math.PI / 180 + d * (p + c.w / 2) / R; ctx.save(); ctx.translate(L.x + Math.cos(a) * R, L.y + Math.sin(a) * R); ctx.rotate(a + d * Math.PI / 2); ctx.scale(1, ev); poeFonte(ctx, c.s, T.tam * c.s.k); ctx.textBaseline = 'alphabetic'; ctx.fillStyle = css(c.s.cor); if (L.contorno) { ctx.strokeStyle = css(L.contorno.cor || c.s.cor); ctx.lineWidth = (L.contorno.larg || 2) * (L.contorno.vazado ? 1 : 2); ctx.strokeText(c.t, -c.w / 2, 0); } if (!L.contorno?.vazado) ctx.fillText(c.t, -c.w / 2, 0); if (c.t !== c.ch) cedilhas(ctx, { ...c.s, t: 'Ç' }, -c.w / 2, 0, T.tam * c.s.k, null); ctx.restore(); p += c.w + ls; }
}
function desenhaTexto(ctx, L) {
  const T = layoutTexto(L); if (L.curva) return textoCurva(ctx, L, T); ctx.save(); const ev = L.esticar || 1;
  if (L.rot || L.inclinar || L.flipX || L.flipY) ctx.transform(...matriz({ ...L, x: T.x, y: T.y, w: T.w, h: T.h })); else ctx.translate(T.x, T.y); if (ev !== 1) ctx.scale(1, ev);
  ctx.textBaseline = 'alphabetic'; const ls = (L.tracking || 0) * T.tam / 1000;
  const vaz = L.contorno && L.contorno.vazado;
  for (const l of T.lin) for (const s of l.s) {
    const x = l.x + s.x, y = l.y / ev, tm = T.tam * s.k, tx = semCed(s.fonte) ? s.t.replace(/Ç/g, 'C') : s.t; poeFonte(ctx, s, tm); ctx.fillStyle = css(s.cor);
    const cada = f => { if (!ls || temLS()) { if (temLS()) ctx.letterSpacing = ls + 'px'; f(tx, x, y); } else { let X = x; for (const ch of tx) { f(ch, X, y); X += ctx.measureText(ch).width + ls; } } };
    if (L.contorno) { ctx.lineJoin = 'miter'; ctx.miterLimit = 3; ctx.strokeStyle = css(L.contorno.cor || s.cor); ctx.lineWidth = (L.contorno.larg || 2) * (vaz ? 1 : 2); cada((t, a, b) => ctx.strokeText(t, a, b)); }
    if (!vaz) cada((t, a, b) => ctx.fillText(t, a, b));
    if (semCed(s.fonte) && s.t.includes('Ç')) cedilhas(ctx, s, x, y, tm, vaz ? css(L.contorno.cor || s.cor) : null);
    if (temLS()) ctx.letterSpacing = '0px';
  }
  ctx.restore();
}

/** caixa da camada em coordenadas do documento */
export function limites(L, doc) {
  if (L.tipo === 'grupo') { const b = (L.camadas || []).filter(c => c.visivel !== false && c.tipo !== 'ajuste').map(c => limites(c, doc)); if (!b.length) return { x: 0, y: 0, w: 0, h: 0 }; const x = Math.min(...b.map(q => q.x)), y = Math.min(...b.map(q => q.y)); return { x, y, w: Math.max(...b.map(q => q.x + q.w)) - x, h: Math.max(...b.map(q => q.y + q.h)) - y }; }
  if (['cor', 'degrade', 'ajuste', 'textura'].includes(L.tipo) && L.w == null) return { x: 0, y: 0, w: doc.w, h: doc.h };
  let b = L; if (L.tipo === 'texto') b = layoutTexto(L); if (L.forma === 'poligono') { const [x, y, X, Y] = bbDe(L.pontos); b = { x, y, w: X - x, h: Y - y }; }
  if (L.quad || L.rot || L.inclinar) { const q = bbDe(L.quad || cantos({ ...L, x: b.x, y: b.y, w: b.w, h: b.h })); return { x: q[0], y: q[1], w: q[2] - q[0], h: q[3] - q[1] }; }
  return { x: b.x, y: b.y, w: b.w || 0, h: b.h || 0 };
}

// ---------------- texturas procedurais ----------------
function textura(L, W, H, e) {
  const c = novoCanvas(W, H), g = cx2(c), r = P.prng(L.semente ?? 3), col = hex(L.cor || '#FFFFFF'), q = L.quantidade ?? 1;
  switch (L.textura) {
    case 'grao': { const I = g.createImageData(W, H), d = I.data; for (let i = 0; i < d.length; i += 4) { d[i] = d[i + 1] = d[i + 2] = 128 + (r() + r() + r() - 1.5) * 90 * q; d[i + 3] = 255; } g.putImageData(I, 0, 0); if (L.tamanho > 1) P.aplicaFiltro(I, { tipo: 'desfoque', raio: L.tamanho * .5 * e }), g.putImageData(I, 0, 0); break; }
    case 'nuvens': { // fumaça/poeira: ruído fractal
      const I = g.createImageData(W, H), d = I.data, S = (L.tamanho || 260) * e, N = 256, t = Float32Array.from({ length: N * N }, r), v = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), a = x - X, b = y - Y, s = a * a * (3 - 2 * a), u = b * b * (3 - 2 * b), k = (i, j) => t[((j & 255) << 8) + (i & 255)]; return (k(X, Y) * (1 - s) + k(X + 1, Y) * s) * (1 - u) + (k(X, Y + 1) * (1 - s) + k(X + 1, Y + 1) * s) * u; };
      const lo = L.corte ?? .42, fx = L.esticar || 1; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let n = 0, a = .5, X = x / S / fx, Y = y / S; for (let o = 0; o < 5; o++) { n += v(X, Y) * a; X = X * 2.03 + 17; Y = Y * 2.03 + 9; a *= .5; } const i = (y * W + x) * 4; d[i] = col.r; d[i + 1] = col.g; d[i + 2] = col.b; d[i + 3] = 255 * clamp((n - lo) / (.75 - lo)) * q; } g.putImageData(I, 0, 0); break;
    }
    case 'linhas': { const t = (L.tamanho || 14) * e, a = (L.ang ?? 45) * Math.PI / 180, R = Math.hypot(W, H); g.translate(W / 2, H / 2); g.rotate(-a); g.strokeStyle = css(L.cor || '#FFFFFF'); g.lineWidth = (L.larg || 1.5) * e; for (let y = -R; y < R; y += t) { g.beginPath(); g.moveTo(-R, y); g.lineTo(R, y); g.stroke(); } break; }
    case 'pontos': { const t = (L.tamanho || 16) * e, cx = (L.cx ?? .5) * W, cy = (L.cy ?? .5) * H, R = (L.raio ?? .7) * Math.max(W, H); g.fillStyle = css(L.cor || '#FFFFFF'); let k = 0; for (let y = 0; y < H + t; y += t * .866, k++) for (let x = k % 2 ? t / 2 : 0; x < W + t; x += t) { const z = (1 - Math.hypot(x - cx, y - cy) / R) * t * .55 * q; if (z > .3) { g.beginPath(); g.arc(x, y, z, 0, 7); g.fill(); } } break; }
    case 'riscos': { g.strokeStyle = css(L.cor || '#FFFFFF'); for (let i = 0; i < 160 * q; i++) { const x = r() * W, y = r() * H, n = (20 + r() ** 3 * 380) * e, a = ((L.ang ?? 78) + (r() - .5) * 26) * Math.PI / 180; g.globalAlpha = .08 + r() * .5; g.lineWidth = (.4 + r() * 1.5) * e; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * n / 2 + (r() - .5) * 8 * e, y - Math.sin(a) * n / 2, x + Math.cos(a) * n, y - Math.sin(a) * n); g.stroke(); } for (let i = 0; i < 900 * q; i++) { g.globalAlpha = r() * .5; g.fillStyle = css(L.cor || '#FFFFFF'); g.beginPath(); g.arc(r() * W, r() * H, (.3 + r() ** 4 * 2.4) * e, 0, 7); g.fill(); } break; }
    case 'feixes': { const cx = (L.cx ?? .5) * W, cy = (L.cy ?? -.1) * H, R = Math.hypot(W, H) * 1.3, ab = (L.abertura ?? 100) * Math.PI / 180, dir = -(L.ang ?? -90) * Math.PI / 180; for (let i = 0; i < (L.feixes ?? 9); i++) { const a = dir + (r() - .5) * ab, z = (.02 + r() * .06), f = g.createRadialGradient(cx, cy, 0, cx, cy, R); f.addColorStop(0, css(L.cor || '#FFFFFF', .55 * q * (.4 + r() * .6))); f.addColorStop(1, css(L.cor || '#FFFFFF', 0)); g.fillStyle = f; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a - z) * R, cy + Math.sin(a - z) * R); g.lineTo(cx + Math.cos(a + z) * R, cy + Math.sin(a + z) * R); g.fill(); } const I = pega(c); P.aplicaFiltro(I, { tipo: 'desfoque', raio: (L.suavizar ?? 14) * e }); poe(c, I); break; }
    case 'particulas': { for (let i = 0; i < 130 * q; i++) { const z = r() ** 3, R = (1 + z * 13) * e; const x = r() * W, y = r() * H, f = g.createRadialGradient(x, y, 0, x, y, R); f.addColorStop(0, css(L.cor || '#FFFFFF', .85 - z * .55)); f.addColorStop(.5, css(L.cor || '#FFFFFF', (.85 - z * .55) * .5)); f.addColorStop(1, css(L.cor || '#FFFFFF', 0)); g.fillStyle = f; g.beginPath(); g.ellipse(x, y, R, R, 0, 0, 7); g.fill(); } break; }
    case 'raios': { const n = L.raios ?? 24, cx = (L.cx ?? .5) * W, cy = (L.cy ?? .5) * H, R = Math.hypot(W, H) * 1.5, a0 = (L.ang ?? 0) * Math.PI / 180, cs = L.cores || [L.cor || '#FFFFFF'], irr = L.irregular || 0; for (let i = 0; i < n; i++) { const p = Math.PI * 2 / n, a = a0 + i * p + (r() - .5) * p * irr, z = p * (L.larg ?? .5) * (1 + (r() - .5) * irr * 1.4), r0 = (L.vazio || 0) * Math.max(W, H) * (1 + (r() - .5) * irr); g.fillStyle = css(cs[i % cs.length], Math.min(1, q)); g.beginPath(); g.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); g.lineTo(cx + Math.cos(a - z / 2) * R, cy + Math.sin(a - z / 2) * R); g.lineTo(cx + Math.cos(a + z / 2) * R, cy + Math.sin(a + z / 2) * R); g.fill(); } break; }
    case 'respingos': { // jato de tinta: massa central recortada, gotas com cauda para fora e névoa fina
      const cx = (L.cx ?? .5) * W, cy = (L.cy ?? .5) * H, R = (L.raio ?? .5) * Math.max(W, H), ac = L.achatar ?? 1; g.fillStyle = css(L.cor || '#FFFFFF'); const f = P.ruido(L.semente ?? 3, 4);
      const blob = (x, y, t, irr) => { g.beginPath(); const n = 90, o = r() * 99; for (let i = 0; i <= n; i++) { const b = i / n * Math.PI * 2, k = 1 + (f(o + Math.cos(b) * 2.2, o + Math.sin(b) * 2.2) - .5) * irr; g[i ? 'lineTo' : 'moveTo'](x + Math.cos(b) * t * k, y + Math.sin(b) * t * k * ac); } g.fill(); };
      const massa = (L.massa ?? .16) * R; if (massa > 1) { blob(cx, cy, massa, 1.5); for (let i = 0; i < 46 * q; i++) { const a = r() * Math.PI * 2, c = massa * (1.05 + Math.pow(r(), 2.4) * 2.1), z = massa * (.012 + Math.pow(r(), 2) * .045), X = cx + Math.cos(a) * c, Y = cy + Math.sin(a) * c * ac, n = Math.cos(a + Math.PI / 2) * z, m = Math.sin(a + Math.PI / 2) * z, bx = cx + Math.cos(a) * massa * .7, by = cy + Math.sin(a) * massa * .7 * ac; g.beginPath(); g.moveTo(bx + n * 2.4, by + m * 2.4); g.quadraticCurveTo((bx + X) / 2 + n * .35, (by + Y) / 2 + m * .35, X + n * .55, Y + m * .55); g.lineTo(X - n * .55, Y - m * .55); g.quadraticCurveTo((bx + X) / 2 - n * .35, (by + Y) / 2 - m * .35, bx - n * 2.4, by - m * 2.4); g.fill(); blob(X, Y, z * (.8 + r() * .7), .2); } }
      for (let i = 0; i < 900 * q; i++) { const a = r() * Math.PI * 2, z = massa / R + Math.pow(r(), 1.5) * (1 - massa / R), t = (.5 + Math.pow(r(), 9) * 17 * (1.15 - z)) * e, X = cx + Math.cos(a) * z * R, Y = cy + Math.sin(a) * z * R * ac, cauda = r() < .3 ? t * (1 + r() * 7) : 0; g.beginPath(); g.arc(X, Y, t, 0, 7); g.fill(); if (cauda) { g.beginPath(); g.moveTo(X + Math.sin(a) * t, Y - Math.cos(a) * t); g.lineTo(X - Math.cos(a) * cauda, Y - Math.sin(a) * cauda); g.lineTo(X - Math.sin(a) * t, Y + Math.cos(a) * t); g.fill(); } } break; }
    case 'papel': { // fibra, mancha e vinco em cinza neutro: usar em multiplicar, luz-suave ou sobrepor
      const I = g.createImageData(W, H), d = I.data, f = P.ruido(L.semente ?? 3, 3), m = P.ruido((L.semente ?? 3) + 5, 4), nd = L.dobras ?? 0, ds = Array.from({ length: nd }, (_, i) => { const v = i % 2; return { v, p: (.18 + .64 * (nd < 3 ? .5 : r())) * (v ? W : H), k: (r() - .5) * .025, s: r() < .5 ? -1 : 1 }; }), am = (L.amassado || 0) / 100, base = L.base ?? 128; const am2 = P.ruido((L.semente ?? 3) + 9, 3), alt = (x, y) => Math.abs(am2(x / 170, y / 170) - .5) + Math.abs(am2(x / 90 + 40, y / 90) - .5) * .6; for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) { const X = x / e, Y = y / e; let v = base + (f(X / 2.4, Y / 5) - .5) * 46 * q + (m(X / 210, Y / 210) - .5) * 60 * q; if (am) v += (alt(X, Y) - alt(X + 3, Y + 3)) * 2600 * am; for (const o of ds) { const t = ((o.v ? x - y * o.k : y - x * o.k) - o.p) / e; v += Math.exp(-t * t / 5) * 60 * o.s * q + (t > 0 ? 1 : -1) * Math.exp(-Math.abs(t) / 60) * 14 * q; } d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; } g.putImageData(I, 0, 0); break; }
    case 'listras': { // linhas de op-art dobradas por um eixo
      const t = (L.tamanho || 28) * e, lr = (L.larg ?? .5) * t, k = Math.tan((L.ang ?? 35) * Math.PI / 180), n = Math.max(1, L.dobras ?? 1), seg = W / (n + 1), cm = (L.fase || 0) * t; g.fillStyle = css(L.cor || '#FFFFFF'); const f = x => { const s = x / seg, i = Math.floor(s), u = s - i; return (i % 2 ? 1 - u : u) * seg * k; }; for (let y = -H - Math.abs(k) * seg; y < H * 2; y += t) { g.beginPath(); for (let i = 0; i <= n + 1; i++) g.lineTo(i * seg, y + cm - f(Math.min(i * seg, W - .001)) + 0); for (let i = n + 1; i >= 0; i--) g.lineTo(i * seg, y + cm + lr - f(Math.min(i * seg, W - .001))); g.fill(); } break; }
    case 'relevo': { const I = g.createImageData(W, H), d = I.data, f = P.ruido(L.semente ?? 3, 2), S = L.tamanho || 260, n = L.niveis ?? 14, lg = (L.larg ?? 1.4); const v = (x, y) => f(x / e / S, y / e / S) * n; for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) { const a = v(x, y), gx = v(x + 1, y) - a, gy = v(x, y + 1) - a, z = Math.abs(a - Math.round(a)) / (Math.hypot(gx, gy) + 1e-5); d[i] = col.r; d[i + 1] = col.g; d[i + 2] = col.b; d[i + 3] = 255 * clamp(lg * e / 2 - z + .5) * Math.min(1, q); } g.putImageData(I, 0, 0); break; }
    case 'calor': { const m = new Float32Array(W * H), R = (L.tamanho || 90) * e; let mx = 1e-6; for (const [x, y, z = 1] of L.pontos || []) { const X = x * e, Y = y * e; for (let v = Math.max(0, Y - R * 2.6 | 0); v < Math.min(H, Y + R * 2.6); v++) for (let u = Math.max(0, X - R * 2.6 | 0); u < Math.min(W, X + R * 2.6); u++) { const j = v * W + u; m[j] += z * Math.exp(-((u - X) ** 2 + (v - Y) ** 2) / (R * R)); if (m[j] > mx) mx = m[j]; } } const st = P.gradStops(L.cores || [[0, '#1B3A6B', 0], [.25, '#1FA37A', .7], [.55, '#FFD318', .9], [1, '#E4312B', 1]]), o = [], I = g.createImageData(W, H), d = I.data; for (let j = 0, i = 0; j < m.length; j++, i += 4) { P.gradAt(st, m[j] / mx, o); d[i] = o[0]; d[i + 1] = o[1]; d[i + 2] = o[2]; d[i + 3] = 255 * o[3]; } g.putImageData(I, 0, 0); break; }
    default: throw new Error('Textura desconhecida (use o nome em "textura" e os campos soltos na camada): ' + L.textura);
  }
  return c;
}
export const TEXTURAS = ['grao', 'nuvens', 'linhas', 'pontos', 'riscos', 'feixes', 'particulas', 'raios', 'respingos', 'papel', 'listras', 'relevo', 'calor'];

// ---------------- máscara ----------------
/** devolve Uint8 (0-255) do tamanho do documento, ou null */
export function mascara(M, W, H, e, assets) {
  if (!M || M.ativa === false) return null;
  const partes = M.partes || [M], tot = new Uint8ClampedArray(W * H); let primeiro = true;
  for (const p of partes) {
    const c = novoCanvas(W, H), g = cx2(c);
    if (p.tipo === 'imagem') { const a = assets[p.asset]; if (!a) throw new Error('Máscara sem imagem: ' + p.asset); g.drawImage(a.img, (p.x || 0) * e, (p.y || 0) * e, (p.w || W / e) * e, (p.h || H / e) * e); }
    else {
      g.scale(e, e); const w = W / e, h = H / e;
      if (p.tipo === 'degrade') { const [x0, y0] = p.de, [x1, y1] = p.ate, gr = g.createLinearGradient(x0, y0, x1, y1), a = p.a ?? 1, b = p.b ?? 0; for (let i = 0; i <= 16; i++) { const t = i / 16, s = p.suave === false ? t : t * t * (3 - 2 * t); gr.addColorStop(t, `rgba(255,255,255,${a + (b - a) * s})`); } g.fillStyle = gr; g.fillRect(0, 0, w, h); }
      else if (p.tipo === 'radial') { const R = p.raio, gr = g.createRadialGradient(0, 0, R * (p.dureza ?? .3), 0, 0, R); for (let i = 0; i <= 12; i++) { const t = i / 12; gr.addColorStop(t, `rgba(255,255,255,${1 - t * t * (3 - 2 * t)})`); } g.translate(p.cx, p.cy); g.scale(1, p.achatar ?? 1); g.fillStyle = gr; g.fillRect(-w * 9, -h * 9, w * 18, h * 18); }
      else if (p.tipo === 'pincel') { for (const t of p.tracos) { const d = novoCanvas(W, H), q = cx2(d); q.scale(e, e); q.lineCap = q.lineJoin = 'round'; q.strokeStyle = '#fff'; q.lineWidth = Math.max(.5, t.raio * 2 * (t.dureza ?? .5) + .01); q.beginPath(); t.pts.forEach((z, i) => q[i ? 'lineTo' : 'moveTo'](...z)); if (t.pts.length === 1) q.lineTo(t.pts[0][0] + .01, t.pts[0][1]); q.stroke(); const I = pega(d); P.aplicaFiltro(I, { tipo: 'desfoque', raio: t.raio * (1 - (t.dureza ?? .5)) * .55 * e }); poe(d, I); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = t.forca ?? 1; g.globalCompositeOperation = t.apagar ? 'destination-out' : 'source-over'; g.drawImage(d, 0, 0); g.restore(); } }
      else if (p.tipo === 'poligono') { g.fillStyle = '#fff'; g.beginPath(); p.pontos.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.fill(); }
      else if (p.tipo === 'ret' || p.tipo === 'elipse') { g.fillStyle = '#fff'; g.transform(...matriz(p)); g.fill(caminho({ ...p, forma: p.tipo })); }
      else if (p.tipo === 'textura') { g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(textura({ cor: '#FFFFFF', ...p }, W, H, e), 0, 0); }
      else if (p.tipo === 'rasgo') { // folha rasgada ao longo da linha de→ate; fica o lado esquerdo do sentido
        const I = g.createImageData(W, H), D = I.data, [x0, y0] = p.de, [x1, y1] = p.ate, n = Math.hypot(x1 - x0, y1 - y0) || 1, ux = (x1 - x0) / n, uy = (y1 - y0) / n, f = P.ruido(p.semente ?? 5, 5), f2 = P.ruido((p.semente ?? 5) + 1, 2), A = p.aspereza ?? 26; for (let y = 0, i = 3; y < H; y++) for (let x = 0; x < W; x++, i += 4) { const X = x / e - x0, Y = y / e - y0, u = X * ux + Y * uy, v = X * uy - Y * ux, b = (f2(u / 160, 2) - .5) * A * 2.2 + (f(u / 24, v / 60) - .5) * A; D[i] = 255 * clamp((v - b + (p.recuo || 0)) * e + .5); } g.putImageData(I, 0, 0); }
      else throw new Error('Máscara desconhecida: ' + p.tipo);
    }
    const d = pega(c).data; let m = new Uint8ClampedArray(W * H); // imagem sem transparência usa a luminosidade
    let opaca = p.tipo === 'imagem'; if (opaca) for (let i = 3; i < d.length; i += 4 * 97) if (d[i] < 250) { opaca = false; break; }
    for (let j = 0, i = 0; j < m.length; j++, i += 4) m[j] = opaca ? P.lum(d[i], d[i + 1], d[i + 2]) : d[i + 3];
    if (p.expandir) m = P.morfo(m, W, H, p.expandir * e); if (p.suavizar) m = P.blurMask(m, W, H, p.suavizar * e); if (p.inverter) for (let j = 0; j < m.length; j++) m[j] = 255 - m[j];
    const o = p.op || (primeiro ? 'nova' : 'multiplicar');
    for (let j = 0; j < m.length; j++) tot[j] = o === 'nova' ? m[j] : o === 'somar' ? 255 - (255 - tot[j]) * (255 - m[j]) / 255 : o === 'subtrair' ? tot[j] * (255 - m[j]) / 255 : tot[j] * m[j] / 255;
    primeiro = false;
  }
  let t = tot; if (M.partes) { if (M.expandir) t = P.morfo(t, W, H, M.expandir * e); if (M.suavizar) t = P.blurMask(t, W, H, M.suavizar * e); if (M.inverter) for (let j = 0; j < t.length; j++) t[j] = 255 - t[j]; }
  if (M.densidade != null) for (let j = 0; j < t.length; j++) t[j] = 255 - (255 - t[j]) * M.densidade;
  return t;
}
function aplicaMascara(c, m) { const I = pega(c), d = I.data; for (let i = 3, j = 0; i < d.length; i += 4, j++) d[i] = d[i] * m[j] / 255; poe(c, I); }
export function mascaraCanvas(m, W, H) { const c = novoCanvas(W, H), I = cx2(c).createImageData(W, H); for (let j = 0, i = 0; j < m.length; j++, i += 4) { I.data[i] = I.data[i + 1] = I.data[i + 2] = m[j]; I.data[i + 3] = 255; } poe(c, I); return c; }

// ---------------- conteúdo da camada ----------------
/** imagem de origem já com refino de borda (não destrutivo; em cache) */
const PROC = new Map();
export function fonteImagem(L, assets) {
  const a = assets[L.asset]; if (!a || !a.img) throw new Error(`Imagem não encontrada: ${L.asset} (camada "${L.nome}")`);
  if (!L.borda) return a.img; const k = L.asset + '|' + (a.v || 0) + '|' + a.img.width + '|' + JSON.stringify(L.borda); if (PROC.has(k)) return PROC.get(k);
  const c = copia(a.img), I = pega(c), d = I.data, w = c.width, h = c.height, B = L.borda;
  if (B.descontaminar) P.descontamina(I, B.descontaminar === true ? 3 : B.descontaminar);
  let m = new Uint8ClampedArray(w * h); for (let j = 0; j < m.length; j++) m[j] = d[j * 4 + 3]; if (B.contrair) m = P.morfo(m, w, h, -B.contrair); if (B.suavizar) { const s = P.blurMask(m, w, h, B.suavizar); for (let j = 0; j < m.length; j++) m[j] = Math.min(m[j], s[j] * 1.15); }
  for (let j = 0; j < m.length; j++) d[j * 4 + 3] = m[j]; poe(c, I); if (PROC.size > 24) PROC.delete(PROC.keys().next().value); PROC.set(k, c); return c;
}
export function conteudo(L, doc, assets, e = 1) {
  const W = Math.round(doc.w * e), H = Math.round(doc.h * e); let c = novoCanvas(W, H); const g = cx2(c); g.imageSmoothingQuality = 'high';
  if (L.quad && L.tipo !== 'imagem') { const pl = { ...L, quad: null, rot: 0 }, b = limites(pl, doc), f = novoCanvas(b.w * e, (b.h + (L.tipo === 'texto' ? layoutTexto(pl).desc : 0)) * e), t = conteudo({ ...pl, filtros: null, distorcao: null }, doc, assets, e); cx2(f).drawImage(t, -b.x * e, -b.y * e); c = emQuad(f, W, H, L.quad.map(p => [p[0] * e, p[1] * e])); }
  else switch (L.tipo) {
    case 'imagem': {
      const im = fonteImagem(L, assets), R = L.recorte || { x: 0, y: 0, w: 1, h: 1 }, sx = R.x * im.width, sy = R.y * im.height, sw = R.w * im.width, sh = R.h * im.height;
      if (L.quad) { const f = novoCanvas(Math.min(sw, W * 2), Math.min(sw, W * 2) * sh / sw), q = cx2(f); q.imageSmoothingQuality = 'high'; q.drawImage(im, sx, sy, sw, sh, 0, 0, f.width, f.height); c = emQuad(f, W, H, L.quad.map(p => [p[0] * e, p[1] * e])); }
      else { g.scale(e, e); g.transform(...matriz(L)); g.drawImage(im, sx, sy, sw, sh, 0, 0, L.w, L.h); } break;
    }
    case 'texto': g.scale(e, e); desenhaTexto(g, L); break;
    case 'forma': { g.scale(e, e); const b = L.forma === 'poligono' ? { ...L, ...limites({ ...L, rot: 0, inclinar: 0 }, doc) } : L, p = caminho(b); g.transform(...matriz(b)); if (L.preench) { g.fillStyle = tinta(g, L.preench, 0, 0, b.w, b.h); g.fill(p); } if (L.traco) { g.strokeStyle = tinta(g, L.traco.cor, 0, 0, b.w, b.h); g.lineWidth = L.traco.larg || 2; g.lineCap = L.traco.ponta || 'butt'; if (L.traco.tracejado) g.setLineDash(L.traco.tracejado); g.stroke(p); } break; }
    case 'cor': g.fillStyle = css(L.cor); g.fillRect(0, 0, W, H); break;
    case 'degrade': g.fillStyle = tinta(g, L, 0, 0, W, H); g.fillRect(0, 0, W, H); break;
    case 'textura': c = textura(L, W, H, e); break;
    default: throw new Error('Tipo de camada desconhecido: ' + L.tipo);
  }
  if (L.distorcao) { const b = limites({ ...L, distorcao: null }, doc); const ex = L.tipo === 'texto' ? layoutTexto(L).desc : 0; c = distorce(c, [b.x * e, b.y * e, b.w * e, (b.h + ex) * e], L.distorcao); }
  if (L.filtros) { const I = pega(c); for (const f of L.filtros) if (f.ativo !== false) P.aplicaFiltro(I, { ...escalaF(f, e), _e: e, _assets: assets }); poe(c, I); }
  return c;
}
const escalaF = (f, e) => e === 1 ? f : { ...f, ...Object.fromEntries(['raio', 'distancia', 'tamanho'].filter(k => f[k] && !(k === 'tamanho' && ['desgaste', 'pincel-seco', 'deslocar'].includes(f.tipo))).map(k => [k, f[k] * e])) };

// ---------------- efeitos de camada ----------------
const alfaDe = c => { const d = pega(c).data, m = new Uint8ClampedArray(d.length / 4); for (let j = 0; j < m.length; j++) m[j] = d[j * 4 + 3]; return m; };
function pintaAlfa(m, W, H, cor) { const c = novoCanvas(W, H), I = cx2(c).createImageData(W, H), h = hex(cor); for (let j = 0, i = 0; j < m.length; j++, i += 4) { I.data[i] = h.r; I.data[i + 1] = h.g; I.data[i + 2] = h.b; I.data[i + 3] = m[j]; } poe(c, I); return c; }
const desloca = (m, W, H, dx, dy, fora = 0) => { dx = Math.round(dx); dy = Math.round(dy); if (fora === null) { const o = new Uint8ClampedArray(m.length); for (let y = 0; y < H; y++) { const Y = clamp(y - dy, 0, H - 1) * W; for (let x = 0; x < W; x++) o[y * W + x] = m[Y + clamp(x - dx, 0, W - 1)]; } return o; } const o = new Uint8ClampedArray(m.length).fill(fora); for (let y = 0; y < H; y++) { const Y = y - dy; if (Y < 0 || Y >= H) continue; for (let x = 0; x < W; x++) { const X = x - dx; if (X >= 0 && X < W) o[y * W + x] = m[Y * W + X]; } } return o; };
/** ang = de onde vem a luz (0 = direita, 90 = cima), como no Photoshop */
const vet = (f, e) => { const a = (f.ang ?? 120) * Math.PI / 180, d = (f.dist ?? 0) * e; return [-Math.cos(a) * d, Math.sin(a) * d]; };
const lista = v => v ? [].concat(v).filter(x => x.ativo !== false) : [];
function efeitosAbaixo(E, al, W, H, e) { // sombra e brilho externo
  const out = []; for (const s of lista(E.sombra)) { const [dx, dy] = vet({ dist: 12, ...s }, e); let m = al; if (s.expandir) m = P.morfo(m, W, H, s.expandir * e); m = P.blurMask(m, W, H, (s.tam ?? 20) * e / 2); m = desloca(m, W, H, dx, dy); for (let j = 0; j < m.length; j++) m[j] = m[j] * (255 - al[j]) / 255 + m[j] * al[j] / 255; out.push({ c: pintaAlfa(m, W, H, s.cor || '#000000'), modo: s.mescla || 'multiplicar', op: s.opac ?? .6 }); }
  for (const s of lista(E.brilho)) { let m = s.expandir ? P.morfo(al, W, H, s.expandir * e) : al; m = P.blurMask(m, W, H, (s.tam ?? 24) * e / 2); out.push({ c: pintaAlfa(m, W, H, s.cor || '#FFFFFF'), modo: s.mescla || 'tela', op: s.opac ?? .6 }); }
  return out;
}
function efeitosDentro(E, al, W, H, e, doc) {
  const out = [], dentro = c => { const g = cx2(c); g.globalCompositeOperation = 'destination-in'; g.drawImage(pintaAlfa(al, W, H, '#000'), 0, 0); g.globalCompositeOperation = 'source-over'; return c; };
  for (const s of lista(E.sobreporDegrade)) { const c = novoCanvas(W, H), g = cx2(c); let x0 = W, y0 = H, x1 = 0, y1 = 0; for (let j = 0; j < al.length; j++) if (al[j] > 8) { const x = j % W, y = j / W | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } if (x1 < x0) continue; g.fillStyle = tinta(g, s, x0, y0, x1 - x0 + 1, y1 - y0 + 1); g.fillRect(0, 0, W, H); out.push({ c: dentro(c), modo: s.mescla || 'normal', op: s.opac ?? 1 }); }
  for (const s of lista(E.sobreporCor)) out.push({ c: pintaAlfa(al, W, H, s.cor), modo: s.mescla || 'normal', op: s.opac ?? 1 });
  for (const s of lista(E.brilhoInterno)) { const m = P.blurMask(al.map(v => 255 - v), W, H, (s.tam ?? 16) * e / 2); for (let j = 0; j < m.length; j++) m[j] = m[j] * al[j] / 255; out.push({ c: pintaAlfa(m, W, H, s.cor || '#FFFFFF'), modo: s.mescla || 'tela', op: s.opac ?? .6 }); }
  for (const s of lista(E.sombraInterna)) { const [dx, dy] = vet({ dist: 6, ...s }, e); let m = al.map(v => 255 - v); m = P.blurMask(m, W, H, (s.tam ?? 12) * e / 2); m = desloca(m, W, H, dx, dy, null); for (let j = 0; j < m.length; j++) m[j] = m[j] * al[j] / 255; out.push({ c: pintaAlfa(m, W, H, s.cor || '#000000'), modo: s.mescla || 'multiplicar', op: s.opac ?? .6 }); }
  return out;
}
function efeitoTraco(E, al, W, H, e) { return lista(E.traco).map(s => { const t = (s.tam ?? 4) * e, p = s.posicao || 'fora', a = p === 'dentro' ? al : P.morfo(al, W, H, p === 'centro' ? t / 2 : t), b = p === 'fora' ? al : P.morfo(al, W, H, -(p === 'centro' ? t / 2 : t)), m = new Uint8ClampedArray(al.length); for (let j = 0; j < m.length; j++) m[j] = a[j] * (255 - b[j]) / 255; return { c: pintaAlfa(m, W, H, s.cor || '#FFFFFF'), modo: s.mescla || 'normal', op: s.opac ?? 1 }; }); }

// ---------------- mesclagem ----------------
export function mescla(dest, src, modo = 'normal', op = 1) {
  const m = P.MESCLAS[modo]; if (m === undefined) throw new Error('Modo de mesclagem desconhecido: ' + modo); if (op <= 0) return;
  if (typeof m === 'string') { const g = cx2(dest); g.globalAlpha = op; g.globalCompositeOperation = m; g.drawImage(src, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; }
  else { const D = pega(dest); P.mesclaPx(D.data, pega(src).data, modo, op); poe(dest, D); }
}
function ajusta(dest, L, doc, assets, e, k = 1) { const D = pega(dest); P.aplicaAjuste(D.data, L.ajuste, assets, mascara(L.mascara, dest.width, dest.height, e, assets), (L.opac ?? 1) * k); poe(dest, D); }
const SEM = ['opac', 'mescla', 'visivel', 'nome', 'recortar', 'travada', 'aberto', 'efeitos', 'preenchimento'];
function bufCamada(L, doc, assets, e, cache) { // conteúdo + máscara (com cache)
  let k; if (cache) { const o = { ...L }; for (const s of SEM) delete o[s]; const as = [L.asset, L.mascara && L.mascara.asset, ...((L.mascara && L.mascara.partes) || []).map(p => p.asset)].map(a => a && assets[a] ? assets[a].v || 0 : ''); k = doc.w + 'x' + doc.h + '@' + e + JSON.stringify(o) + as; const h = cache.get(L.id); if (h && h.k === k) return h.c; }
  const c = conteudo(L, doc, assets, e), m = mascara(L.mascara, c.width, c.height, e, assets); if (m) aplicaMascara(c, m); if (cache) cache.set(L.id, { k, c }); return c;
}
export function compor(dest, camadas, doc, assets, e = 1, cache = null) {
  const W = dest.width, H = dest.height;
  for (let i = 0; i < camadas.length; i++) {
    const L = camadas[i]; if (L.recortar && i) continue; // já tratada com a base
    const cl = []; for (let j = i + 1; j < camadas.length && camadas[j].recortar; j++) if (camadas[j].visivel !== false) cl.push(camadas[j]);
    if (L.visivel === false || (L.opac ?? 1) <= 0) continue; const op = L.opac ?? 1, modo = L.mescla || (L.tipo === 'grupo' ? 'atravessar' : 'normal');
    if (L.tipo === 'ajuste') { ajusta(dest, L, doc, assets, e); continue; }
    let buf;
    if (L.tipo === 'grupo') {
      const temFx = L.efeitos && Object.keys(L.efeitos).length;
      if (modo === 'atravessar' && !temFx && !cl.length) {
        const m = mascara(L.mascara, W, H, e, assets); if (!m && op === 1) { compor(dest, L.camadas || [], doc, assets, e, cache); continue; }
        const t = copia(dest); compor(t, L.camadas || [], doc, assets, e, cache); const A = pega(dest), B = pega(t), a = A.data, b = B.data;
        for (let p = 0, j = 0; p < a.length; p += 4, j++) { const k = (m ? m[j] / 255 : 1) * op; if (!k) continue; const aa = a[p + 3] * (1 - k), ba = b[p + 3] * k, z = aa + ba; if (!z) continue; for (let q = 0; q < 3; q++) a[p + q] = (a[p + q] * aa + b[p + q] * ba) / z; a[p + 3] = z; } poe(dest, A); continue;
      }
      buf = novoCanvas(W, H); compor(buf, L.camadas || [], doc, assets, e, cache); const m = mascara(L.mascara, W, H, e, assets); if (m) aplicaMascara(buf, m);
    } else buf = bufCamada(L, doc, assets, e, cache);
    const E = L.efeitos || {}, fx = Object.keys(E).length > 0, m0 = modo === 'atravessar' ? 'normal' : modo, pre = L.preenchimento ?? 1;
    let al = null; if (fx || cl.length) { al = alfaDe(buf); buf = copia(buf); }
    if (fx) for (const f of efeitosAbaixo(E, al, W, H, e)) mescla(dest, f.c, f.modo, f.op * op);
    if (cl.length) { const am = al; const lim = c => { const g = cx2(c); g.globalCompositeOperation = 'destination-in'; g.drawImage(pintaAlfa(am, W, H, '#000'), 0, 0); g.globalCompositeOperation = 'source-over'; }; // mescla os recortados sobre a base opaca e devolve o alfa da base
      const I = pega(buf); for (let p = 3; p < I.data.length; p += 4) if (I.data[p]) I.data[p] = 255; poe(buf, I);
      for (const c of cl) { if (c.tipo === 'ajuste') ajusta(buf, c, doc, assets, e); else if (c.tipo === 'grupo') { const t = novoCanvas(W, H); compor(t, c.camadas, doc, assets, e, cache); const m = mascara(c.mascara, W, H, e, assets); if (m) aplicaMascara(t, m); mescla(buf, t, c.mescla && c.mescla !== 'atravessar' ? c.mescla : 'normal', c.opac ?? 1); } else mescla(buf, bufCamada(c, doc, assets, e, cache), c.mescla || 'normal', c.opac ?? 1); }
      lim(buf); }
    if (fx) { const ds = efeitosDentro(E, al, W, H, e, doc); if (pre < 1) { mescla(dest, buf, m0, op * pre); for (const f of ds) mescla(dest, f.c, f.modo, f.op * op); } else { if (ds.length) { const I = pega(buf); for (let p = 3; p < I.data.length; p += 4) if (I.data[p]) I.data[p] = 255; poe(buf, I); for (const f of ds) mescla(buf, f.c, f.modo, f.op); const g = cx2(buf); g.globalCompositeOperation = 'destination-in'; g.drawImage(pintaAlfa(al, W, H, '#000'), 0, 0); g.globalCompositeOperation = 'source-over'; } mescla(dest, buf, m0, op); } for (const f of efeitoTraco(E, al, W, H, e)) mescla(dest, f.c, f.modo, f.op * op); }
    else mescla(dest, buf, m0, op * pre);
  }
}
/** renderiza o documento inteiro */
export function renderiza(doc, assets, { escala = 1, cache = null, camadas = doc.camadas, fundo = doc.fundo } = {}) {
  const c = novoCanvas(doc.w * escala, doc.h * escala); if (fundo) { const g = cx2(c); g.fillStyle = css(fundo); g.fillRect(0, 0, c.width, c.height); }
  compor(c, camadas, doc, assets, escala, cache); return c;
}
export { pega, poe, copia, cx2, alfaDe, tinta, emQuad };
