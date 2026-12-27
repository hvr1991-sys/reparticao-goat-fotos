// PSD de verdade: camadas, textos, formas vetoriais, objetos inteligentes, máscaras, ajustes e efeitos editáveis.
import { writePsd, readPsd } from 'ag-psd';
import * as P from './pixels.js';
import * as R from './render.js';
const { hex } = P;
export const MODO_PSD = { normal: 'normal', multiplicar: 'multiply', tela: 'screen', sobrepor: 'overlay', 'luz-suave': 'soft light', 'luz-forte': 'hard light', escurecer: 'darken', clarear: 'lighten', 'subexposicao-cor': 'color burn', 'superexposicao-cor': 'color dodge', diferenca: 'difference', exclusao: 'exclusion', matiz: 'hue', saturacao: 'saturation', cor: 'color', luminosidade: 'luminosity', 'superexposicao-linear': 'linear dodge', 'subexposicao-linear': 'linear burn', 'luz-brilhante': 'vivid light', 'luz-linear': 'linear light', 'luz-direta': 'pin light', 'mistura-solida': 'hard mix', subtrair: 'subtract', dividir: 'divide', dissolver: 'dissolve', atravessar: 'pass through' };
const DE_PSD = Object.fromEntries(Object.entries(MODO_PSD).map(([a, b]) => [b, a]));
const rgb = c => { const h = hex(c); return { r: h.r, g: h.g, b: h.b }; };
const px = v => ({ units: 'Pixels', value: v });
const blob = (c, t = 'image/png', q) => new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('Falha ao codificar imagem')), t, q));
const bytesPng = async c => new Uint8Array(await (await blob(c)).arrayBuffer());
const guid = () => 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, () => (Math.random() * 16 | 0).toString(16));
const CH = ['vermelhos', 'amarelos', 'verdes', 'cianos', 'azuis', 'magentas'], CHP = ['reds', 'yellows', 'greens', 'cyans', 'blues', 'magentas'];

function gradPsd(t, nome = 'Degradê') { const st = P.gradStops(t.cores); return { type: 'solid', name: nome, smoothness: 0, colorStops: st.map(s => ({ color: { r: s.r, g: s.g, b: s.b }, location: s.p, midpoint: .5 })), opacityStops: st.map(s => ({ opacity: s.a, location: s.p, midpoint: .5 })), style: t.estilo === 'radial' ? 'radial' : 'linear', angle: t.estilo === 'radial' ? 0 : t.ang ?? 90, scale: t.escala ?? 1, dither: true, reverse: false, align: true, ...(t.estilo === 'radial' ? { offset: { x: (t.cx ?? .5) - .5, y: (t.cy ?? .5) - .5 } } : {}) }; }
const deGrad = g => { const cs = g.colorStops, os = g.opacityStops || [], op = p => { if (!os.length) return 1; const s = [...os].sort((a, b) => a.location - b.location); if (p <= s[0].location) return s[0].opacity; for (let i = 1; i < s.length; i++) if (p <= s[i].location) { const f = (p - s[i - 1].location) / Math.max(1e-6, s[i].location - s[i - 1].location); return s[i - 1].opacity + (s[i].opacity - s[i - 1].opacity) * f; } return s[s.length - 1].opacity; }, cor = p => { const o = []; P.gradAt(P.gradStops(cs.map(s => [s.location, P.toHex(s.color.r, s.color.g, s.color.b)])), p, o); return P.toHex(o[0], o[1], o[2]); }; const ps = [...new Set([...cs, ...os].map(s => +s.location.toFixed(4)))].sort((a, b) => a - b); return { estilo: g.style === 'radial' ? 'radial' : 'linear', ang: g.angle ?? 90, escala: g.scale ?? 1, cores: (g.reverse ? ps.map(p => [1 - p, cor(p), op(p)]).reverse() : ps.map(p => [p, cor(p), op(p)])), ...(g.style === 'radial' && g.offset ? { cx: .5 + g.offset.x, cy: .5 + g.offset.y } : {}) }; };

function ajustePsd(a, assets, av) {
  const cv = p => (p || [[0, 0], [255, 255]]).map(q => ({ input: q[0], output: q[1] })), lv = (c = {}) => ({ shadowInput: c.inB ?? 0, highlightInput: c.inW ?? 255, midtoneInput: c.gama ?? 1, shadowOutput: c.outB ?? 0, highlightOutput: c.outW ?? 255 });
  switch (a.tipo) {
    case 'curvas': return { type: 'curves', channels: [cv(a.pontos), cv(a.r), cv(a.g), cv(a.b)] };
    case 'niveis': return { type: 'levels', channels: [lv(a), lv(a.r), lv(a.g), lv(a.b)] };
    case 'exposicao': return { type: 'exposure', exposure: a.exposicao || 0, offset: a.offset || 0, gamma: a.gama || 1 };
    case 'brilho-contraste': av('Brilho/contraste: a fórmula do Photoshop é um pouco diferente'); return { type: 'brightness/contrast', brightness: a.brilho || 0, contrast: a.contraste || 0, useLegacy: true, meanValue: 127, labColorOnly: false, auto: false };
    case 'matiz-saturacao': { const m = { hue: a.colorir ? 0 : a.matiz || 0, saturation: a.colorir ? 0 : a.saturacao || 0, lightness: a.colorir ? 0 : a.luminosidade || 0 }, o = { type: 'hue/saturation', colorize: !!a.colorir, colorization: a.colorir ? { hue: a.matiz || 0, saturation: a.saturacao || 0, lightness: a.luminosidade || 0 } : { hue: 0, saturation: 25, lightness: 0 }, master: m }; CH.forEach((k, i) => { const f = (a.faixas || {})[k] || {}, c = i * 60; o[CHP[i]] = { a: (c - 45 + 360) % 360, b: (c - 15 + 360) % 360, c: c + 15, d: c + 45, hue: f.matiz || 0, saturation: f.saturacao || 0, lightness: f.luminosidade || 0 }; }); return o; }
    case 'vibracao': av('Vibração: a fórmula do Photoshop é proprietária; a cor pode variar um pouco'); return { type: 'vibrance', vibrance: a.vibracao || 0, saturation: a.saturacao || 0 };
    case 'balanco-cor': { av('Balanço de cores: a fórmula do Photoshop é proprietária; a cor pode variar um pouco'); const v = q => ({ cyanRed: (q || [0])[0] | 0, magentaGreen: (q || [0, 0])[1] | 0, yellowBlue: (q || [0, 0, 0])[2] | 0 }); return { type: 'color balance', shadows: v(a.sombras), midtones: v(a.meios), highlights: v(a.luzes), preserveLuminosity: a.preservarLuz !== false }; }
    case 'filtro-foto': return { type: 'photo filter', color: rgb(a.cor || '#EC8A00'), density: a.densidade ?? 25, preserveLuminosity: a.preservarLuz !== false };
    case 'preto-branco': { const o = { type: 'black & white', useTint: !!a.tinta, tintColor: rgb(a.tinta || '#E1D3B3') }, d = [40, 60, 40, 60, 20, 80]; CH.forEach((k, i) => o[CHP[i]] = a[k] ?? d[i]); return o; }
    case 'mapa-degrade': { const g = gradPsd({ cores: a.cores || [[0, '#000000'], [1, '#FFFFFF']] }); return { type: 'gradient map', name: 'Mapa', gradientType: 'solid', reverse: !!a.inverter, dither: false, smoothness: 0, colorStops: g.colorStops, opacityStops: g.opacityStops, method: 'classic' }; }
    case 'misturador': { const v = q => ({ red: q[0], green: q[1], blue: q[2], constant: q[3] || 0 }); return { type: 'channel mixer', monochrome: false, red: v(a.r || [100, 0, 0]), green: v(a.g || [0, 100, 0]), blue: v(a.b || [0, 0, 100]), gray: v([40, 40, 20]) }; }
    case 'lut': { const t = assets[a.asset]; av('LUT: vai como camada "Pesquisa de cores" com o .cube embutido; se o Photoshop não aplicar ao abrir, carregue o mesmo .cube na camada'); return { type: 'color lookup', lookupType: '3dlut', name: t.nome || a.asset, dither: true, lutFormat: 'cube', dataOrder: 'rgb', tableOrder: 'rgb', lut3DFileData: t.bytes, lut3DFileName: (t.nome || a.asset).replace(/\.cube$/i, '') + '.cube' }; }
    case 'inverter': return { type: 'invert' };
    case 'posterizar': return { type: 'posterize', levels: a.niveis || 4 };
    case 'limiar': return { type: 'threshold', level: a.nivel ?? 128 };
  }
}
function deAjuste(a, av) {
  const cv = c => c && c.length ? c.map(q => [q.input, q.output]) : null, neutra = p => !p || p.length === 2 && p[0][0] === 0 && p[0][1] === 0 && p[1][0] === 255 && p[1][1] === 255, lv = c => ({ inB: c.shadowInput, inW: c.highlightInput, gama: c.midtoneInput, outB: c.shadowOutput, outW: c.highlightOutput });
  switch (a.type) {
    case 'curves': { const o = { tipo: 'curvas' }; ['pontos', 'r', 'g', 'b'].forEach((k, i) => { const p = cv(a.channels?.[i]); if (!neutra(p)) o[k] = p; }); return o; }
    case 'levels': { const c = a.channels || [], o = { tipo: 'niveis', ...(c[0] ? lv(c[0]) : {}) }; ['r', 'g', 'b'].forEach((k, i) => { const q = c[i + 1]; if (q && (q.shadowInput || q.highlightInput !== 255 || q.midtoneInput !== 1 || q.shadowOutput || q.highlightOutput !== 255)) o[k] = lv(q); }); return o; }
    case 'exposure': return { tipo: 'exposicao', exposicao: a.exposure, offset: a.offset, gama: a.gamma };
    case 'brightness/contrast': return { tipo: 'brilho-contraste', brilho: a.brightness, contraste: a.contrast };
    case 'hue/saturation': { const m = a.colorize ? a.colorization : a.master, o = { tipo: 'matiz-saturacao', colorir: !!a.colorize, matiz: m.hue, saturacao: m.saturation, luminosidade: m.lightness }, f = {}; CHP.forEach((k, i) => { const q = a[k]; if (q && (q.hue || q.saturation || q.lightness)) f[CH[i]] = { matiz: q.hue, saturacao: q.saturation, luminosidade: q.lightness }; }); if (Object.keys(f).length) o.faixas = f; return o; }
    case 'vibrance': return { tipo: 'vibracao', vibracao: a.vibrance, saturacao: a.saturation };
    case 'color balance': { const v = q => q ? [q.cyanRed, q.magentaGreen, q.yellowBlue] : [0, 0, 0]; return { tipo: 'balanco-cor', sombras: v(a.shadows), meios: v(a.midtones), luzes: v(a.highlights), preservarLuz: a.preserveLuminosity }; }
    case 'photo filter': return { tipo: 'filtro-foto', cor: a.color.r != null ? P.toHex(a.color.r, a.color.g, a.color.b) : '#EC8A00', densidade: a.density, preservarLuz: a.preserveLuminosity };
    case 'black & white': { const o = { tipo: 'preto-branco' }; CHP.forEach((k, i) => o[CH[i]] = a[k]); if (a.useTint && a.tintColor?.r != null) o.tinta = P.toHex(a.tintColor.r, a.tintColor.g, a.tintColor.b); return o; }
    case 'gradient map': return a.colorStops ? { tipo: 'mapa-degrade', cores: deGrad({ ...a, reverse: false }).cores, inverter: !!a.reverse } : null;
    case 'channel mixer': { const v = q => [q.red, q.green, q.blue, q.constant]; return { tipo: 'misturador', r: v(a.red), g: v(a.green), b: v(a.blue) }; }
    case 'invert': return { tipo: 'inverter' }; case 'posterize': return { tipo: 'posterizar', niveis: a.levels }; case 'threshold': return { tipo: 'limiar', nivel: a.level };
    case 'color lookup': if (a.lut3DFileData && (a.lutFormat || 'cube') === 'cube') return { tipo: 'lut', _dados: a.lut3DFileData, _nome: a.lut3DFileName };
  }
  av(`Ajuste "${a.type}" não tem equivalente aqui e foi ignorado`); return null;
}
function efeitosPsd(E) {
  if (!E || !Object.keys(E).length) return; const l = v => v ? [].concat(v) : [], b = (f, m, o) => ({ present: true, showInDialog: true, enabled: f.ativo !== false, blendMode: MODO_PSD[f.mescla || m], opacity: f.opac ?? o }), out = { scale: 1 };
  const som = (f, d, t) => ({ ...b(f, 'multiplicar', .6), color: rgb(f.cor || '#000000'), angle: f.ang ?? 120, distance: px(f.dist ?? d), size: px(f.tam ?? t), choke: px(0), useGlobalLight: false, antialiased: false, layerConceals: true, contour: { name: 'Linear', curve: [{ x: 0, y: 0 }, { x: 255, y: 255 }] } });
  if (E.sombra) out.dropShadow = l(E.sombra).map(f => som(f, 12, 20)); if (E.sombraInterna) out.innerShadow = l(E.sombraInterna).map(f => { const o = som(f, 6, 12); delete o.layerConceals; return o; });
  const glow = (f, t) => ({ ...b(f, 'tela', .6), color: rgb(f.cor || '#FFFFFF'), size: px(f.tam ?? t), choke: px(0), technique: 'softer', antialiased: false, noise: 0, range: .5, jitter: 0, contour: { name: 'Linear', curve: [{ x: 0, y: 0 }, { x: 255, y: 255 }] } });
  if (E.brilho) out.outerGlow = glow(l(E.brilho)[0], 24); if (E.brilhoInterno) out.innerGlow = { ...glow(l(E.brilhoInterno)[0], 16), source: 'edge' };
  if (E.sobreporCor) out.solidFill = l(E.sobreporCor).map(f => ({ ...b(f, 'normal', 1), color: rgb(f.cor) }));
  if (E.sobreporDegrade) out.gradientOverlay = l(E.sobreporDegrade).map(f => { const g = gradPsd(f); return { ...b(f, 'normal', 1), align: true, scale: g.scale, dither: true, reverse: false, type: g.style, angle: g.angle, gradient: { type: 'solid', name: 'Degradê', smoothness: 0, colorStops: g.colorStops, opacityStops: g.opacityStops } }; });
  if (E.traco) out.stroke = l(E.traco).map(f => ({ ...b(f, 'normal', 1), size: px(f.tam ?? 4), position: { fora: 'outside', dentro: 'inside', centro: 'center' }[f.posicao || 'fora'], fillType: 'color', color: rgb(f.cor || '#FFFFFF') }));
  return out;
}
function deEfeitos(e, av) {
  if (!e || e.disabled) return; const o = {}, cor = c => c && c.r != null ? P.toHex(c.r, c.g, c.b) : '#000000', b = f => ({ mescla: DE_PSD[f.blendMode] || 'normal', opac: f.opacity ?? 1 }), v = u => u?.value ?? 0, on = x => (x ? [].concat(x) : []).filter(f => f.enabled !== false), u = a => a.length === 1 ? a[0] : a;
  const s = on(e.dropShadow).map(f => ({ cor: cor(f.color), ang: f.angle, dist: v(f.distance), tam: v(f.size), ...b(f) })); if (s.length) o.sombra = u(s);
  const i = on(e.innerShadow).map(f => ({ cor: cor(f.color), ang: f.angle, dist: v(f.distance), tam: v(f.size), ...b(f) })); if (i.length) o.sombraInterna = u(i);
  for (const [k, n] of [['outerGlow', 'brilho'], ['innerGlow', 'brilhoInterno']]) for (const f of on(e[k])) o[n] = { cor: cor(f.color), tam: v(f.size), ...b(f) };
  const c = on(e.solidFill).map(f => ({ cor: cor(f.color), ...b(f) })); if (c.length) o.sobreporCor = u(c);
  const g = on(e.gradientOverlay).filter(f => f.gradient?.type === 'solid').map(f => ({ ...deGrad({ ...f.gradient, style: f.type, angle: f.angle, scale: f.scale, reverse: f.reverse }), ...b(f) })); if (g.length) o.sobreporDegrade = u(g);
  const t = on(e.stroke).filter(f => f.fillType === 'color').map(f => ({ cor: cor(f.color), tam: v(f.size), posicao: { outside: 'fora', inside: 'dentro', center: 'centro' }[f.position], ...b(f) })); if (t.length) o.traco = u(t);
  for (const k of ['bevel', 'satin', 'patternOverlay']) if (on(e[k]).length) av(`Efeito "${k}" não tem equivalente aqui`);
  return Object.keys(o).length ? o : undefined;
}

function nos(L) { // forma -> nós de Bézier no documento
  const K = .5522847498, m = R.matriz(L), { w, h } = L, T = (x, y) => R.aplicaM(m, x, y), kn = (x, y, ax = x, ay = y, bx = x, by = y) => ({ linked: ax !== x || ay !== y, points: [...T(ax, ay), ...T(x, y), ...T(bx, by)] });
  if (L.forma === 'elipse') { const a = w / 2, b = h / 2; return [kn(a, 0, a - a * K, 0, a + a * K, 0), kn(w, b, w, b - b * K, w, b + b * K), kn(a, h, a + a * K, h, a - a * K, h), kn(0, b, 0, b + b * K, 0, b - b * K)]; }
  if (L.forma === 'poligono') return L.pontos.map(p => kn(p[0] - L.x, p[1] - L.y));
  if (L.forma === 'linha') return [kn(0, 0), kn(w, h)];
  let r = [].concat(L.raio || 0); if (r.length < 4) r = [r[0], r[1] ?? r[0], r[2] ?? r[0], r[3] ?? r[1] ?? r[0]]; r = r.map(v => Math.min(v, w / 2, h / 2)); const [a, b, c, d] = r, q = 1 - K, o = [];
  a ? o.push(kn(0, a, 0, a, 0, a * q), kn(a, 0, a * q, 0, a, 0)) : o.push(kn(0, 0)); b ? o.push(kn(w - b, 0, w - b, 0, w - b * q, 0), kn(w, b, w, b * q, w, b)) : o.push(kn(w, 0));
  c ? o.push(kn(w, h - c, w, h - c, w, h - c * q), kn(w - c, h, w - c * q, h, w - c, h)) : o.push(kn(w, h)); d ? o.push(kn(d, h, d, h, d * q, h), kn(0, h - d, 0, h - d * q, 0, h - d)) : o.push(kn(0, h)); return o;
}
function textoPsd(L) {
  const T = R.layoutTexto(L), al = { esquerda: 'left', centro: 'center', direita: 'right' }[L.alinhar || 'esquerda'], x0 = al === 'left' ? 0 : al === 'center' ? T.w / 2 : T.w, est = s => ({ font: { name: R.nomePS(s.fonte, s.peso) }, fontSize: T.tam * s.k, leading: T.el, autoLeading: false, tracking: Math.round(L.tracking || 0), autoKerning: true, ...(L.esticar && L.esticar !== 1 ? { verticalScale: L.esticar } : {}), fillColor: rgb(s.cor), fillFlag: !L.contorno?.vazado, strokeFlag: !!L.contorno, ...(L.contorno ? { strokeColor: rgb(L.contorno.cor || s.cor), outlineWidth: L.contorno.larg || 2 } : {}) });
  let txt = ''; const runs = []; T.lin.forEach((l, i) => { l.s.forEach(s => { txt += s.t; runs.push({ length: s.t.length, style: est(s) }); }); if (i < T.lin.length - 1) { txt += '\n'; if (runs.length) runs[runs.length - 1].length++; } });
  const m = R.matriz({ ...L, x: T.x, y: T.y, w: T.w, h: T.h }), p = R.aplicaM(m, x0, T.cap);
  return { text: txt, transform: [m[0], m[1], m[2], m[3], p[0], p[1]], antiAlias: 'smooth', shapeType: 'point', style: runs[0]?.style, styleRuns: runs, paragraphStyle: { justification: al } };
}

/** documento -> bytes PSD. Devolve também os avisos do que não é 100% editável no Photoshop. */
export async function paraPsd(doc, assets, { composto } = {}) {
  const avisos = new Set(), av = t => avisos.add(t), ligados = new Map(), W = doc.w, H = doc.h;
  const aparado = c => { const d = R.pega(c).data; let x0 = W, y0 = H, x1 = -1, y1 = -1; for (let y = 0, i = 3; y < H; y++) for (let x = 0; x < W; x++, i += 4) if (d[i]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } if (x1 < 0) { const v = R.novoCanvas(1, 1); return { canvas: v, left: 0, top: 0, right: 1, bottom: 1 }; } const n = R.novoCanvas(x1 - x0 + 1, y1 - y0 + 1); R.cx2(n).drawImage(c, -x0, -y0); return { canvas: n, left: x0, top: y0, right: x1 + 1, bottom: y1 + 1 }; };
  const masc = m => m ? { top: 0, left: 0, bottom: H, right: W, defaultColor: 0, canvas: R.mascaraCanvas(m, W, H) } : undefined;
  async function inteligente(L) { // objeto inteligente com o arquivo original dentro
    const a = assets[L.asset], im = R.fonteImagem(L, assets), rc = L.recorte, plano = L.quad && rc; let src = im, k = L.asset + JSON.stringify(L.borda || 0) + (plano ? JSON.stringify(rc) : '');
    if (plano) { src = R.novoCanvas(rc.w * im.width, rc.h * im.height); R.cx2(src).drawImage(im, -rc.x * im.width, -rc.y * im.height); }
    if (!ligados.has(k)) { const orig = !L.borda && !plano && a.bytes && /png|jpe?g/.test(a.mime || ''); ligados.set(k, { id: guid(), name: (a.nome || L.asset).replace(/\.\w+$/, '') + (orig && /jpe?g/.test(a.mime) ? '.jpg' : '.png'), type: orig && /jpe?g/.test(a.mime) ? 'JPEG' : 'png ', creator: '8BIM', data: orig ? a.bytes : await bytesPng(src.getContext ? src : (() => { const c = R.novoCanvas(src.width, src.height); R.cx2(c).drawImage(src, 0, 0); return c; })()) }); }
    let q; if (L.quad) q = L.quad; else { const r = rc || { x: 0, y: 0, w: 1, h: 1 }, m = R.matriz(L), fw = L.w / r.w, fh = L.h / r.h, x = -r.x * fw, y = -r.y * fh; q = [[x, y], [x + fw, y], [x + fw, y + fh], [x, y + fh]].map(p => R.aplicaM(m, ...p)); }
    const t = q.flat(); return { id: ligados.get(k).id, placed: guid(), type: 'raster', pageNumber: 1, totalPages: 1, frameStep: { numerator: 0, denominator: 600 }, duration: { numerator: 0, denominator: 600 }, frameCount: 1, transform: t, nonAffineTransform: t, width: src.width, height: src.height, resolution: { units: 'Density', value: 72 }, warp: { style: 'none', value: 0, perspective: 0, perspectiveOther: 0, rotate: 'horizontal', uOrder: 4, vOrder: 4, bounds: { top: px(0), left: px(0), bottom: px(src.height), right: px(src.width) } } };
  }
  async function camada(L) {
    const o = { name: L.nome || L.tipo, hidden: L.visivel === false, opacity: L.opac ?? 1, blendMode: MODO_PSD[L.mescla || (L.tipo === 'grupo' ? 'atravessar' : 'normal')], clipping: !!L.recortar, fillOpacity: L.preenchimento ?? 1, effects: efeitosPsd(L.efeitos) };
    if (L.travada) o.protected = { transparency: true, composite: true, position: true }; const m = R.mascara(L.mascara, W, H, 1, assets); if (m) o.mask = masc(m);
    if (L.tipo === 'grupo') { o.opened = L.aberto !== false; o.children = (await todas(L.camadas || [])); return [o]; }
    if (L.tipo === 'ajuste') { o.adjustment = ajustePsd(L.ajuste, assets, av); return [o]; }
    const viva = !(L.filtros || []).some(f => f.ativo !== false) && !L.distorcao && !L.curva; Object.assign(o, aparado(R.conteudo(L, doc, assets))); const extra = [];
    if (L.tipo === 'imagem') {
      if (viva) { o.placedLayer = await inteligente(L); if (L.recorte && !L.quad) { const r = { tipo: 'ret', x: L.x, y: L.y, w: L.w, h: L.h, rot: L.rot, flipX: L.flipX, flipY: L.flipY }; o.mask = masc(R.mascara(L.mascara ? { partes: [r, ...(L.mascara.partes || [L.mascara]).map(p => ({ op: 'multiplicar', ...p }))], inverter: false } : r, W, H, 1, assets)); if (L.mascara?.inverter || L.mascara?.suavizar) { const a = R.mascara(r, W, H, 1, assets); for (let i = 0; i < a.length; i++) a[i] = a[i] * m[i] / 255; o.mask = masc(a); } } }
      else { av(`"${L.nome}": filtros aplicados em pixels; o original vai junto numa camada oculta`); extra.push({ name: `${L.nome} · original`, hidden: true, opacity: 1, blendMode: 'normal', ...aparado(R.conteudo({ ...L, filtros: null, distorcao: null }, doc, assets)), placedLayer: await inteligente(L) }); }
    } else if (L.tipo === 'texto') { if (viva && !L.quad) { o.text = textoPsd(L); if (R.trechos(L).some(s => R.fontesCarregadas().find(f => f.familia === s.fonte)?.semCedilha && s.t.includes('Ç'))) av(`"${L.nome}": a fonte não tem Ç; a cedilha é desenhada aqui e some se o texto for editado no Photoshop`); } else av(`"${L.nome}": texto com distorção/perspectiva vai em pixels`); }
    else if (L.tipo === 'forma') { if (viva && !L.quad && L.forma !== 'caminho') { const b = L.forma === 'poligono' ? { ...L, ...R.limites({ ...L, rot: 0, inclinar: 0 }, doc) } : L, vc = t => typeof t === 'string' ? { type: 'color', color: rgb(t) } : gradPsd(t); o.vectorMask = { paths: [{ open: L.forma === 'linha' || L.fechado === false, operation: 'combine', fillRule: 'non-zero', knots: nos(b) }] }; o.vectorFill = vc(L.preench || L.traco?.cor || '#000000'); o.vectorStroke = { strokeEnabled: !!L.traco, fillEnabled: !!L.preench, lineWidth: px(L.traco?.larg || 1), lineDashOffset: px(0), miterLimit: 100, lineCapType: L.traco?.ponta === 'round' ? 'round' : 'butt', lineJoinType: 'miter', lineAlignment: 'center', scaleLock: false, strokeAdjust: false, lineDashSet: (L.traco?.tracejado || []).map(v => ({ units: 'None', value: v / (L.traco.larg || 1) })), blendMode: 'normal', opacity: 1, content: vc(L.traco?.cor || '#000000'), resolution: 72 }; if (hex(typeof L.preench === 'string' ? L.preench : '#000').a < 1) av(`"${L.nome}": transparência da cor da forma deve ir na opacidade da camada`); } else av(`"${L.nome}": forma vai em pixels`); }
    else if (viva && !m && L.tipo === 'cor') o.vectorFill = { type: 'color', color: rgb(L.cor) };
    else if (viva && L.tipo === 'degrade' && L.estilo !== 'radial') o.vectorFill = gradPsd(L);
    return [...extra, o];
  }
  async function todas(ls) { const r = []; for (const L of ls) r.push(...await camada(L)); return r; }
  const children = await todas(doc.camadas); if (doc.fundo) { const c = R.novoCanvas(W, H), g = R.cx2(c); g.fillStyle = P.css(doc.fundo); g.fillRect(0, 0, W, H); children.unshift({ name: 'Fundo', canvas: c, left: 0, top: 0, right: W, bottom: H, blendMode: 'normal', opacity: 1, vectorFill: { type: 'color', color: rgb(doc.fundo) } }); }
  const canvas = composto || R.renderiza(doc, assets);
  const buf = writePsd({ width: W, height: H, channels: 3, bitsPerChannel: 8, colorMode: 3, children, canvas, linkedFiles: [...ligados.values()], imageResources: { resolutionInfo: { horizontalResolution: 72, horizontalResolutionUnit: 'PPI', widthUnit: 'Inches', verticalResolution: 72, verticalResolutionUnit: 'PPI', heightUnit: 'Inches' } } }, { generateThumbnail: true, noBackground: true });
  return { bytes: new Uint8Array(buf), avisos: [...avisos] };
}

/** PSD -> documento + assets, mantendo o que dá para editar */
export async function dePsd(bytes, nome = 'PSD importado') {
  const psd = readPsd(bytes, { skipThumbnail: true }), avisos = new Set(), av = t => avisos.add(t), assets = {}, doc = { versao: 1, nome, w: psd.width, h: psd.height, fundo: null, identidade: 'livre', fontes: [], assets: {}, camadas: [] }; let n = 0;
  if (psd.colorMode !== 3) av('O arquivo não está em RGB; as cores podem mudar');
  const guarda = async (c, nm) => { const id = 'psd' + ++n; assets[id] = { img: c, bytes: await bytesPng(c), mime: 'image/png', nome: nm + '.png' }; return id; };
  const ps = f => { const nm = f || ''; for (const x of R.fontesCarregadas()) for (const p of x.pesos) if (R.nomePS(x.familia, p) === nm) return { fonte: x.familia, peso: p }; const [fam, st = ''] = nm.split('-'); av(`Fonte ausente: ${nm}`); return { fonte: fam.replace(/([a-z])([A-Z])/g, '$1 $2'), peso: /black|heavy/i.test(st) ? 900 : /extrabold/i.test(st) ? 800 : /semi/i.test(st) ? 600 : /bold/i.test(st) ? 700 : /medium/i.test(st) ? 500 : /light/i.test(st) ? 300 : 400 }; };
  async function conv(l) {
    const L = { id: 'c' + ++n, nome: l.name || 'Camada' }; if (l.hidden) L.visivel = false; if ((l.opacity ?? 1) < 1) L.opac = +l.opacity.toFixed(4); if (l.clipping) L.recortar = true; if ((l.fillOpacity ?? 1) < 1) L.preenchimento = +l.fillOpacity.toFixed(4);
    const md = DE_PSD[l.blendMode]; if (md && md !== 'normal') L.mescla = md; else if (l.children && l.blendMode === 'normal') L.mescla = 'normal'; if (!md && l.blendMode) av(`Modo "${l.blendMode}" trocado por normal`);
    const ef = deEfeitos(l.effects, av); if (ef) L.efeitos = ef;
    if (l.mask?.canvas && !l.mask.disabled) { const m = l.mask, c = R.novoCanvas(psd.width, psd.height), g = R.cx2(c); g.fillStyle = m.defaultColor ? '#fff' : '#000'; g.fillRect(0, 0, c.width, c.height); g.drawImage(m.canvas, m.left, m.top); const id = await guarda(c, 'máscara ' + L.nome); L.mascara = { tipo: 'imagem', asset: id, x: 0, y: 0, w: psd.width, h: psd.height, ...(m.userMaskFeather ? { suavizar: m.userMaskFeather } : {}), vinculada: false }; }
    if (l.children) { L.tipo = 'grupo'; L.aberto = !!l.opened; L.camadas = []; for (const c of l.children) { const r = await conv(c); if (r) L.camadas.push(r); } return L; }
    if (l.adjustment) { const a = deAjuste(l.adjustment, av); if (!a) return null; if (a._dados) { const id = 'lut' + ++n; assets[id] = { lut: P.parseCube(new TextDecoder().decode(a._dados)), bytes: a._dados, mime: 'application/x-cube', nome: a._nome }; a.asset = id; delete a._dados; delete a._nome; } L.tipo = 'ajuste'; L.ajuste = a; return L; }
    if (l.text && l.text.text != null) {
      const t = l.text, m = t.transform || [1, 0, 0, 1, 0, 0], k = Math.hypot(m[0], m[1]), base = t.style || {}, runs = t.styleRuns?.length ? t.styleRuns : [{ length: t.text.length, style: {} }], c0 = c => c && c.r != null ? P.toHex(c.r, c.g, c.b) : '#000000', al = { left: 'esquerda', center: 'centro', right: 'direita' }[t.paragraphStyle?.justification || t.paragraphStyleRuns?.[0]?.style?.justification || 'left'] || 'esquerda';
      const s0 = { ...base, ...runs[0].style }, tam = (s0.fontSize || 12) * k; let i = 0; const tr = runs.map(r => { const s = { ...base, ...r.style }, q = t.text.slice(i, i += r.length); return { t: q.replace(/\r\n?|\u0003/g, '\n'), ...ps(s.font?.name), cor: c0(s.fillColor), tam: (s.fontSize || 12) * k }; }).filter(r => r.t);
      if (tr.length && !(t.warp && t.warp.style && t.warp.style !== 'none')) { Object.assign(L, { tipo: 'texto', tam, fonte: tr[0].fonte, peso: tr[0].peso, cor: tr[0].cor, alinhar: al, tracking: s0.tracking || 0, entrelinha: s0.autoLeading === false && s0.leading ? s0.leading * k / tam / (s0.verticalScale || 1) : 1.2, ...(s0.verticalScale && s0.verticalScale !== 1 ? { esticar: s0.verticalScale } : {}) }); if (s0.strokeFlag && s0.strokeColor) L.contorno = { cor: c0(s0.strokeColor), larg: s0.outlineWidth || 1, vazado: s0.fillFlag === false }; if (tr.length > 1) L.trechos = tr; else L.texto = tr[0].t.replace(/\*/g, '\\*'); const cap = R.layoutTexto({ ...L, x: 0, y: 0 }).cap; const rot = Math.atan2(m[1], m[0]) * 180 / Math.PI, co = m[0] / k, si = m[1] / k, inc = Math.atan2(-(co * m[2] + si * m[3]), co * m[3] - si * m[2]) * 180 / Math.PI; L.x = m[4]; L.y = m[5] - cap; if (t.shapeType === 'box' && t.boxBounds) { L.x = m[4] + t.boxBounds[1] * k; L.y += t.boxBounds[0] * k + cap * .0; L.w = (t.boxBounds[3] - t.boxBounds[1]) * k; } if (Math.abs(rot) > .05 || Math.abs(inc) > .05 && Math.abs(inc) < 60) { if (Math.abs(rot) > .05) L.rot = +rot.toFixed(2); if (Math.abs(inc) > .05 && Math.abs(inc) < 60) L.inclinar = +inc.toFixed(2); const T = R.layoutTexto(L), xl = al === 'esquerda' ? 0 : al === 'centro' ? T.w / 2 : T.w, M = R.matriz({ ...L, x: 0, y: 0, w: T.w, h: T.h }), p = R.aplicaM(M, xl, T.cap); L.x = m[4] - p[0] + xl; L.y = m[5] - p[1]; } return L; }
    }
    if (l.vectorFill?.type === 'color' && !l.vectorMask && l.vectorFill.color.r != null) { L.tipo = 'cor'; L.cor = P.toHex(l.vectorFill.color.r, l.vectorFill.color.g, l.vectorFill.color.b); return L; }
    if (l.vectorFill?.type === 'solid' && !l.vectorMask) { L.tipo = 'degrade'; Object.assign(L, deGrad(l.vectorFill)); return L; }
    if (l.vectorMask && l.vectorFill && l.vectorMask.paths.length && (l.vectorFill.type === 'color' || l.vectorFill.type === 'solid')) { // forma vetorial -> caminho editável
      const f = z => z.toFixed(2), d = l.vectorMask.paths.map(p => { const k = p.knots; if (!k.length) return ''; let s = `M${f(k[0].points[2])} ${f(k[0].points[3])}`; const N = p.open ? k.length - 1 : k.length; for (let j = 0; j < N; j++) { const a = k[j].points, b = k[(j + 1) % k.length].points; s += `C${f(a[4])} ${f(a[5])} ${f(b[0])} ${f(b[1])} ${f(b[2])} ${f(b[3])}`; } return s + (p.open ? '' : 'Z'); }).join(''), xs = l.vectorMask.paths.flatMap(p => p.knots.map(k => k.points)), x0 = Math.min(...xs.map(p => p[2])), y0 = Math.min(...xs.map(p => p[3])), cor = c => c.type === 'color' ? P.toHex(c.color.r, c.color.g, c.color.b) : deGrad(c), vs = l.vectorStroke; const path = d.replace(/(-?[\d.]+) (-?[\d.]+)/g, (_, a, b) => `${f(a - x0)} ${f(b - y0)}`);
      Object.assign(L, { tipo: 'forma', forma: 'caminho', d: path, x: x0, y: y0, w: Math.max(...xs.map(p => p[2])) - x0, h: Math.max(...xs.map(p => p[3])) - y0 }); if (vs?.fillEnabled !== false) L.preench = cor(l.vectorFill); if (vs?.strokeEnabled) L.traco = { cor: vs.content ? cor(vs.content) : '#000000', larg: vs.lineWidth?.value || 1 }; return L;
    }
    const lk = l.placedLayer && (psd.linkedFiles || []).find(f => f.id === l.placedLayer.id);
    if (lk?.data && /\.(png|jpe?g|webp)$/i.test(lk.name)) { const id = 'so_' + lk.id.slice(0, 8), mime = /png$/i.test(lk.name) ? 'image/png' : /webp$/i.test(lk.name) ? 'image/webp' : 'image/jpeg'; if (!assets[id]) assets[id] = { img: await createImageBitmap(new Blob([lk.data], { type: mime })), bytes: lk.data, mime, nome: lk.name }; const t = l.placedLayer.transform, q = [[t[0], t[1]], [t[2], t[3]], [t[4], t[5]], [t[6], t[7]]]; Object.assign(L, { tipo: 'imagem', asset: id, inteligente: true }); if (Math.abs(q[0][1] - q[1][1]) < .5 && Math.abs(q[0][0] - q[3][0]) < .5 && q[1][0] > q[0][0] && q[3][1] > q[0][1] && Math.abs(q[2][0] - q[1][0]) < .5) Object.assign(L, { x: q[0][0], y: q[0][1], w: q[1][0] - q[0][0], h: q[3][1] - q[0][1] }); else L.quad = q; return L; }
    if (l.placedLayer) av(`"${L.nome}": objeto inteligente aberto como pixels`); if (!l.canvas) return null;
    return Object.assign(L, { tipo: 'imagem', asset: await guarda(l.canvas, L.nome), x: l.left, y: l.top, w: l.canvas.width, h: l.canvas.height });
  }
  for (const l of psd.children || []) { const L = await conv(l); if (L) doc.camadas.push(L); }
  if (!doc.camadas.length && psd.canvas) doc.camadas.push({ id: 'c1', nome: 'Imagem', tipo: 'imagem', asset: await guarda(psd.canvas, 'Imagem'), x: 0, y: 0, w: psd.width, h: psd.height });
  for (const [k, a] of Object.entries(assets)) doc.assets[k] = { nome: a.nome, mime: a.mime }; return { doc, assets, avisos: [...avisos], composto: psd.canvas };
}
export { blob, bytesPng };
