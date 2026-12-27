// Operações de pixel: ajustes, mesclas, filtros, LUT. Tudo opera em Uint8ClampedArray RGBA (sRGB 8 bits, alfa reto).
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const lum = (r, g, b) => 0.299 * r + 0.587 * g + 0.114 * b;

export function hex(c) {
  if (Array.isArray(c)) return { r: c[0], g: c[1], b: c[2], a: c[3] ?? 1 };
  let s = String(c || '#000').replace('#', '');
  if (s.length === 3 || s.length === 4) s = [...s].map(x => x + x).join('');
  if (!/^([0-9a-f]{6}|[0-9a-f]{8})$/i.test(s)) throw new Error('Cor inválida (use #RRGGBB): ' + c);
  return { r: parseInt(s.slice(0, 2), 16), g: parseInt(s.slice(2, 4), 16), b: parseInt(s.slice(4, 6), 16), a: s.length === 8 ? parseInt(s.slice(6), 16) / 255 : 1 };
}
export const toHex = (r, g, b) => '#' + [r, g, b].map(v => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('').toUpperCase();
export const css = (c, a = 1) => { const h = hex(c); return `rgba(${h.r},${h.g},${h.b},${h.a * a})`; };

export function rgb2hsl(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
  if (!d) return [0, 0, l];
  const s = l > .5 ? d / (2 - mx - mn) : d / (mx + mn);
  const h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, s, l];
}
export function hsl2rgb(h, s, l) {
  h = ((h % 360) + 360) % 360 / 360;
  if (!s) return [l * 255, l * 255, l * 255];
  const q = l < .5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
  const f = t => { t = (t + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < .5 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
  return [f(h + 1 / 3) * 255, f(h) * 255, f(h - 1 / 3) * 255];
}

// ---------- curvas (spline cúbica natural, como no Photoshop) ----------
export function curveTable(pts) {
  const p = [...pts].map(q => Array.isArray(q) ? q : [q.input, q.output]).sort((a, b) => a[0] - b[0]);
  const n = p.length, out = new Uint8ClampedArray(256);
  if (n < 2) { for (let i = 0; i < 256; i++) out[i] = i; return out; }
  const y2 = Array(n).fill(0), u = Array(n).fill(0);
  for (let i = 1; i < n - 1; i++) {
    const sg = (p[i][0] - p[i - 1][0]) / (p[i + 1][0] - p[i - 1][0]), q = sg * y2[i - 1] + 2;
    y2[i] = (sg - 1) / q;
    u[i] = (6 * ((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]) - (p[i][1] - p[i - 1][1]) / (p[i][0] - p[i - 1][0])) / (p[i + 1][0] - p[i - 1][0]) - sg * u[i - 1]) / q;
  }
  for (let k = n - 2; k >= 0; k--) y2[k] = y2[k] * y2[k + 1] + u[k];
  for (let x = 0; x < 256; x++) {
    if (x <= p[0][0]) { out[x] = p[0][1]; continue; }
    if (x >= p[n - 1][0]) { out[x] = p[n - 1][1]; continue; }
    let k = 1; while (p[k][0] < x) k++;
    const h = p[k][0] - p[k - 1][0], a = (p[k][0] - x) / h, b = (x - p[k - 1][0]) / h;
    out[x] = Math.round(a * p[k - 1][1] + b * p[k][1] + ((a ** 3 - a) * y2[k - 1] + (b ** 3 - b) * y2[k]) * h * h / 6);
  }
  return out;
}
export const levelsTable = (c = {}) => {
  const { inB = 0, inW = 255, gama = 1, outB = 0, outW = 255 } = c, t = new Uint8ClampedArray(256);
  for (let i = 0; i < 256; i++) t[i] = Math.round(outB + (outW - outB) * Math.pow(clamp((i - inB) / Math.max(1, inW - inB)), 1 / gama));
  return t;
};

// ---------- LUT .cube ----------
export function parseCube(txt) {
  let size = 0, dim = 3, nome = 'LUT', min = [0, 0, 0], max = [1, 1, 1]; const v = [];
  for (let l of String(txt).split(/\r?\n/)) {
    l = l.trim(); if (!l || l[0] === '#') continue;
    const a = l.split(/\s+/);
    if (a[0] === 'TITLE') nome = l.slice(5).trim().replace(/^"|"$/g, '');
    else if (a[0] === 'LUT_3D_SIZE') size = +a[1];
    else if (a[0] === 'LUT_1D_SIZE') { size = +a[1]; dim = 1; }
    else if (a[0] === 'DOMAIN_MIN') min = a.slice(1, 4).map(Number);
    else if (a[0] === 'DOMAIN_MAX') max = a.slice(1, 4).map(Number);
    else if (a.length >= 3 && !isNaN(+a[0])) v.push(+a[0], +a[1], +a[2]);
  }
  if (!size || size > 129 && dim === 3) throw new Error('Arquivo .cube inválido: tamanho ausente ou grande demais');
  if (v.length !== (dim === 3 ? size ** 3 : size) * 3) throw new Error('Arquivo .cube incompleto');
  return { size, dim, nome, min, max, data: new Float32Array(v) };
}
function lutSample(L, r, g, b, o) {
  const n = L.size, m = n - 1, D = L.data;
  const X = clamp((r / 255 - L.min[0]) / (L.max[0] - L.min[0])) * m, Y = clamp((g / 255 - L.min[1]) / (L.max[1] - L.min[1])) * m, Z = clamp((b / 255 - L.min[2]) / (L.max[2] - L.min[2])) * m;
  const x = Math.min(X | 0, m), y = Math.min(Y | 0, m), z = Math.min(Z | 0, m), fx = X - x, fy = Y - y, fz = Z - z;
  if (L.dim === 1) { [[x, fx], [y, fy], [z, fz]].forEach(([i, f], c) => { const j = Math.min(i + 1, m); o[c] = 255 * (D[i * 3 + c] * (1 - f) + D[j * 3 + c] * f); }); return; }
  const x1 = x < m ? 1 : 0, y1 = y < m ? n : 0, z1 = z < m ? n * n : 0, i0 = x + y * n + z * n * n;
  // interpolação tetraédrica
  let a, bb, w0, w1, w2, w3;
  if (fx >= fy) { if (fy >= fz) { a = x1; bb = x1 + y1; w0 = 1 - fx; w1 = fx - fy; w2 = fy - fz; w3 = fz; } else if (fx >= fz) { a = x1; bb = x1 + z1; w0 = 1 - fx; w1 = fx - fz; w2 = fz - fy; w3 = fy; } else { a = z1; bb = x1 + z1; w0 = 1 - fz; w1 = fz - fx; w2 = fx - fy; w3 = fy; } }
  else { if (fz >= fy) { a = z1; bb = y1 + z1; w0 = 1 - fz; w1 = fz - fy; w2 = fy - fx; w3 = fx; } else if (fz >= fx) { a = y1; bb = y1 + z1; w0 = 1 - fy; w1 = fy - fz; w2 = fz - fx; w3 = fx; } else { a = y1; bb = x1 + y1; w0 = 1 - fy; w1 = fy - fx; w2 = fx - fz; w3 = fz; } }
  for (let c = 0; c < 3; c++) o[c] = 255 * (D[i0 * 3 + c] * w0 + D[(i0 + a) * 3 + c] * w1 + D[(i0 + bb) * 3 + c] * w2 + D[(i0 + x1 + y1 + z1) * 3 + c] * w3);
}

const FAIXAS = { vermelhos: 0, amarelos: 60, verdes: 120, cianos: 180, azuis: 240, magentas: 300 };
export function gradStops(stops) {
  const s = stops.map(x => Array.isArray(x) ? { p: x[0], c: x[1], a: x[2] ?? 1 } : x).sort((a, b) => a.p - b.p);
  return s.map(x => ({ p: x.p, ...hex(x.c), a: (x.a ?? 1) * hex(x.c).a, cor: x.c }));
}
export function gradAt(st, t, o) {
  if (t <= st[0].p) { o[0] = st[0].r; o[1] = st[0].g; o[2] = st[0].b; o[3] = st[0].a; return; }
  for (let i = 1; i < st.length; i++) if (t <= st[i].p) {
    const f = (t - st[i - 1].p) / Math.max(1e-6, st[i].p - st[i - 1].p), A = st[i - 1], B = st[i];
    o[0] = A.r + (B.r - A.r) * f; o[1] = A.g + (B.g - A.g) * f; o[2] = A.b + (B.b - A.b) * f; o[3] = A.a + (B.a - A.a) * f; return;
  }
  const z = st[st.length - 1]; o[0] = z.r; o[1] = z.g; o[2] = z.b; o[3] = z.a;
}

/** Monta a função de ajuste: (r,g,b,o) => escreve o[0..2] (0-255). */
export function ajusteFn(a, assets = {}) {
  const tab = (R, G, B) => (r, g, b, o) => { o[0] = R[r]; o[1] = G[g]; o[2] = B[b]; };
  switch (a.tipo) {
    case 'niveis': {
      const m = levelsTable(a), k = c => a[c] ? levelsTable(a[c]) : null, f = c => { const t = k(c); return t ? t.map(v => m[v]) : m; };
      return tab(f('r'), f('g'), f('b'));
    }
    case 'curvas': {
      const m = curveTable(a.pontos || [[0, 0], [255, 255]]), f = c => a[c] ? curveTable(a[c]).map(v => m[v]) : m;
      return tab(f('r'), f('g'), f('b'));
    }
    case 'exposicao': {
      const e = 2 ** (a.exposicao || 0), of = a.offset || 0, ig = 1 / (a.gama || 1), t = new Uint8ClampedArray(256);
      for (let i = 0; i < 256; i++) { const l = Math.pow(i / 255, 2.2) * e + of; t[i] = Math.round(255 * Math.pow(Math.pow(clamp(l), ig), 1 / 2.2)); }
      return tab(t, t, t);
    }
    case 'brilho-contraste': {
      const t = new Uint8ClampedArray(256), b = a.brilho || 0, c = (a.contraste || 0) / 100, k = c >= 0 ? 1 + c * 1.5 : 1 + c;
      for (let i = 0; i < 256; i++) t[i] = Math.round((i + b - 127.5) * k + 127.5);
      return tab(t, t, t);
    }
    case 'matiz-saturacao': {
      const { matiz = 0, saturacao = 0, luminosidade = 0, colorir = false } = a;
      const fx = Object.entries(a.faixas || {}).map(([k, v]) => ({ c: FAIXAS[k], ...v }));
      const luz = (l, v) => v >= 0 ? l + (1 - l) * v / 100 : l * (1 + v / 100);
      return (r, g, b, o) => {
        let [h, s, l] = rgb2hsl(r, g, b), dh = matiz, ds = saturacao, dl = luminosidade;
        if (colorir) { h = matiz; s = clamp(saturacao / 100); l = luz(l, luminosidade); }
        else {
          if (s > 0) for (const f of fx) { let d = Math.abs(((h - f.c + 540) % 360) - 180); const w = d <= 15 ? 1 : d >= 45 ? 0 : (45 - d) / 30; dh += (f.matiz || 0) * w; ds += (f.saturacao || 0) * w; dl += (f.luminosidade || 0) * w; }
          h += dh; s = ds >= 0 ? clamp(s / Math.max(.004, 1 - ds / 101)) : s * Math.max(0, 1 + ds / 100); l = clamp(luz(l, clamp(dl, -100, 100)));
        }
        const q = hsl2rgb(h, clamp(s), clamp(l)); o[0] = q[0]; o[1] = q[1]; o[2] = q[2];
      };
    }
    case 'vibracao': {
      const v = (a.vibracao || 0) / 100, s = (a.saturacao || 0) / 100;
      return (r, g, b, o) => {
        const mx = Math.max(r, g, b), mn = Math.min(r, g, b), sat = mx ? (mx - mn) / mx : 0, y = lum(r, g, b);
        const pele = r > g && g > b ? 1 - .5 * clamp((r - b) / 120) : 1; // protege tons de pele
        const k = 1 + s + v * (1 - sat) * (v > 0 ? pele : 1);
        o[0] = y + (r - y) * k; o[1] = y + (g - y) * k; o[2] = y + (b - y) * k;
      };
    }
    case 'balanco-cor': {
      const S = a.sombras || [0, 0, 0], M = a.meios || [0, 0, 0], H = a.luzes || [0, 0, 0], pl = a.preservarLuz !== false;
      return (r, g, b, o) => {
        const y = lum(r, g, b) / 255, ws = clamp((.333 - y) / .25 + .5) * .7, wh = clamp((y - .667) / .25 + .5) * .7, wm = clamp(1 - Math.abs(y - .5) * 1.6) * .7 + .1;
        const n = [r, g, b].map((v, i) => clamp(v + (S[i] * ws + M[i] * wm + H[i] * wh), 0, 255));
        if (pl) { const d = y * 255 - lum(...n); n.forEach((v, i) => n[i] = v + d); }
        o[0] = n[0]; o[1] = n[1]; o[2] = n[2];
      };
    }
    case 'filtro-foto': {
      const c = hex(a.cor || '#EC8A00'), d = (a.densidade ?? 25) / 100, pl = a.preservarLuz !== false;
      return (r, g, b, o) => {
        let R = r * (1 - d + d * c.r / 255), G = g * (1 - d + d * c.g / 255), B = b * (1 - d + d * c.b / 255);
        if (pl) { const k = lum(r, g, b) - lum(R, G, B); R += k; G += k; B += k; }
        o[0] = R; o[1] = G; o[2] = B;
      };
    }
    case 'preto-branco': {
      const w = { vermelhos: 40, amarelos: 60, verdes: 40, cianos: 60, azuis: 20, magentas: 80, ...a };
      const tint = a.tinta ? rgb2hsl(...(({ r, g, b }) => [r, g, b])(hex(a.tinta))) : null;
      return (r, g, b, o) => {
        const mx = Math.max(r, g, b), mn = Math.min(r, g, b), md = r + g + b - mx - mn;
        const p = mx === r ? w.vermelhos : mx === g ? w.verdes : w.azuis, s = mn === b ? w.amarelos : mn === r ? w.cianos : w.magentas;
        const y = clamp(mn + (md - mn) * s / 100 + (mx - md) * p / 100, 0, 255);
        if (tint) { const q = hsl2rgb(tint[0], tint[1], y / 255); o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; } else o[0] = o[1] = o[2] = y;
      };
    }
    case 'mapa-degrade': {
      const st = gradStops(a.cores || [[0, '#000000'], [1, '#FFFFFF']]), t = []; for (let i = 0; i < 256; i++) { const q = []; gradAt(st, i / 255, q); t.push(q); }
      return (r, g, b, o) => { let y = Math.round(lum(r, g, b)); if (a.inverter) y = 255 - y; const q = t[y]; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; };
    }
    case 'misturador': {
      const R = a.r || [100, 0, 0], G = a.g || [0, 100, 0], B = a.b || [0, 0, 100], f = (m, r, g, b) => (m[0] * r + m[1] * g + m[2] * b) / 100 + (m[3] || 0) * 2.55;
      return (r, g, b, o) => { o[0] = f(R, r, g, b); o[1] = f(G, r, g, b); o[2] = f(B, r, g, b); };
    }
    case 'lut': {
      const L = a._lut || (assets[a.asset] && assets[a.asset].lut); if (!L) throw new Error('LUT não encontrada: ' + a.asset);
      return (r, g, b, o) => lutSample(L, r, g, b, o);
    }
    case 'inverter': return (r, g, b, o) => { o[0] = 255 - r; o[1] = 255 - g; o[2] = 255 - b; };
    case 'posterizar': { const n = Math.max(2, a.niveis || 4), t = new Uint8ClampedArray(256); for (let i = 0; i < 256; i++) t[i] = Math.round(Math.min(n - 1, Math.floor(i * n / 256)) * 255 / (n - 1)); return tab(t, t, t); }
    case 'limiar': return (r, g, b, o) => { o[0] = o[1] = o[2] = lum(r, g, b) >= (a.nivel ?? 128) ? 255 : 0; };
  }
  throw new Error('Ajuste desconhecido: ' + a.tipo);
}
export const AJUSTES = ['niveis', 'curvas', 'exposicao', 'brilho-contraste', 'matiz-saturacao', 'vibracao', 'balanco-cor', 'filtro-foto', 'preto-branco', 'mapa-degrade', 'misturador', 'lut', 'inverter', 'posterizar', 'limiar'];

export function aplicaAjuste(d, a, assets, mask, forca = 1) {
  const f = ajusteFn(a, assets), o = [0, 0, 0];
  for (let i = 0, j = 0; i < d.length; i += 4, j++) {
    if (!d[i + 3]) continue;
    const k = mask ? mask[j] / 255 * forca : forca; if (!k) continue;
    f(d[i], d[i + 1], d[i + 2], o);
    d[i] += (clamp(o[0], 0, 255) - d[i]) * k; d[i + 1] += (clamp(o[1], 0, 255) - d[i + 1]) * k; d[i + 2] += (clamp(o[2], 0, 255) - d[i + 2]) * k;
  }
}

// ---------- mesclas que o canvas não tem ----------
export const MESCLAS = { normal: 'source-over', multiplicar: 'multiply', tela: 'screen', sobrepor: 'overlay', 'luz-suave': 'soft-light', 'luz-forte': 'hard-light', escurecer: 'darken', clarear: 'lighten', 'subexposicao-cor': 'color-burn', 'superexposicao-cor': 'color-dodge', diferenca: 'difference', exclusao: 'exclusion', matiz: 'hue', saturacao: 'saturation', cor: 'color', luminosidade: 'luminosity', 'superexposicao-linear': 1, 'subexposicao-linear': 1, 'luz-brilhante': 1, 'luz-linear': 1, 'luz-direta': 1, 'mistura-solida': 1, subtrair: 1, dividir: 1, dissolver: 1 };
const burn = (b, s) => s <= 0 ? (b >= 255 ? 255 : 0) : 255 - Math.min(255, (255 - b) * 255 / s), dodge = (b, s) => s >= 255 ? (b <= 0 ? 0 : 255) : Math.min(255, b * 255 / (255 - s));
const B = {
  'superexposicao-linear': (b, s) => b + s, 'subexposicao-linear': (b, s) => b + s - 255,
  'luz-brilhante': (b, s) => s < 128 ? burn(b, 2 * s) : dodge(b, 2 * s - 255), 'luz-linear': (b, s) => b + 2 * s - 255,
  'luz-direta': (b, s) => s < 128 ? Math.min(b, 2 * s) : Math.max(b, 2 * s - 255), 'mistura-solida': (b, s) => b + s >= 255 ? 255 : 0,
  subtrair: (b, s) => b - s, dividir: (b, s) => s <= 0 ? 255 : b * 255 / s,
};
/** mescla pixel a pixel (fundo d, fonte s), com alfa correto (W3C compositing) */
export function mesclaPx(d, s, modo, op) {
  const f = B[modo], rnd = modo === 'dissolver' ? prng(7) : null;
  for (let i = 0; i < d.length; i += 4) {
    let as = s[i + 3] / 255 * op; if (!as) continue;
    if (rnd) { if (rnd() > as) continue; d[i] = s[i]; d[i + 1] = s[i + 1]; d[i + 2] = s[i + 2]; d[i + 3] = 255; continue; }
    const ab = d[i + 3] / 255, ao = as + ab * (1 - as);
    for (let c = 0; c < 3; c++) {
      const m = (1 - ab) * s[i + c] + ab * clamp(f(d[i + c], s[i + c]), 0, 255);
      d[i + c] = (as * m + (1 - as) * ab * d[i + c]) / ao;
    }
    d[i + 3] = ao * 255;
  }
}

export function prng(seed) { let t = seed >>> 0; return () => { t += 0x6D2B79F5; let r = Math.imul(t ^ t >>> 15, 1 | t); r ^= r + Math.imul(r ^ r >>> 7, 61 | r); return ((r ^ r >>> 14) >>> 0) / 4294967296; }; }

// ---------- desfoques (3 passagens de caixa ≈ gaussiano), em alfa pré-multiplicado ----------
function boxes(sigma) { const n = 3, w = Math.sqrt(12 * sigma * sigma / n + 1); let l = Math.floor(w); if (l % 2 === 0) l--; const u = l + 2, m = Math.round((12 * sigma * sigma - n * l * l - 4 * n * l - 3 * n) / (-4 * l - 4)); return [0, 1, 2].map(i => ((i < m ? l : u) - 1) / 2); }
function boxPass(src, dst, w, h, ch, r, vert) {
  const n = vert ? h : w, m = vert ? w : h, st = (vert ? w : 1) * ch, ln = (vert ? 1 : w) * ch, k = 1 / (2 * r + 1);
  for (let j = 0; j < m; j++) for (let c = 0; c < ch; c++) {
    const o = j * ln + c; let acc = 0; const f = src[o], l = src[o + (n - 1) * st];
    for (let i = -r; i <= r; i++) acc += src[o + clamp(i, 0, n - 1) * st];
    for (let i = 0; i < n; i++) { dst[o + i * st] = acc * k; acc += (i + r + 1 < n ? src[o + (i + r + 1) * st] : l) - (i - r >= 0 ? src[o + (i - r) * st] : f); }
  }
}
export function blurF(a, w, h, ch, sigma) { if (sigma < .3) return a; let s = a, t = new Float32Array(a.length); for (const r of boxes(sigma)) if (r > 0) { boxPass(s, t, w, h, ch, r, false); boxPass(t, s, w, h, ch, r, true); } return s; }
export function premul(d) { const o = new Float32Array(d.length); for (let i = 0; i < d.length; i += 4) { const a = d[i + 3] / 255; o[i] = d[i] * a; o[i + 1] = d[i + 1] * a; o[i + 2] = d[i + 2] * a; o[i + 3] = d[i + 3]; } return o; }
export function unpremul(f, d) { for (let i = 0; i < d.length; i += 4) { const a = f[i + 3]; d[i + 3] = a; if (a > .01) { const k = 255 / a; d[i] = f[i] * k; d[i + 1] = f[i + 1] * k; d[i + 2] = f[i + 2] * k; } else d[i] = d[i + 1] = d[i + 2] = 0; } }
export const blurMask = (m, w, h, s) => { const f = blurF(Float32Array.from(m), w, h, 1, s), o = new Uint8ClampedArray(m.length); for (let i = 0; i < o.length; i++) o[i] = f[i]; return o; };

/** contrai (n<0) ou expande (n>0) um canal alfa, com borda suave: distância euclidiana aproximada (chamfer) */
export function morfo(m, w, h, n) {
  if (!n) return m;
  const inv = n < 0, r = Math.abs(n), D = new Float32Array(m.length);
  for (let i = 0; i < m.length; i++) { const v = (inv ? 255 - m[i] : m[i]) / 255; D[i] = v >= .5 ? .5 - v + 0 : v > 0 ? 1.5 - v - .5 : 1e6; }
  const a = 1, b = Math.SQRT2;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; let v = D[i]; if (x) v = Math.min(v, D[i - 1] + a); if (y) { v = Math.min(v, D[i - w] + a); if (x) v = Math.min(v, D[i - w - 1] + b); if (x < w - 1) v = Math.min(v, D[i - w + 1] + b); } D[i] = v; }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) { const i = y * w + x; let v = D[i]; if (x < w - 1) v = Math.min(v, D[i + 1] + a); if (y < h - 1) { v = Math.min(v, D[i + w] + a); if (x < w - 1) v = Math.min(v, D[i + w + 1] + b); if (x) v = Math.min(v, D[i + w - 1] + b); } D[i] = v; }
  const o = new Uint8ClampedArray(m.length);
  for (let i = 0; i < o.length; i++) { const v = 255 * clamp(r - D[i] + .5); o[i] = inv ? 255 - v : v; }
  return o;
}

/** distância (px) de cada ponto até a área opaca; 0 dentro */
export function distancia(m, w, h) { const D = new Float32Array(m.length), b = Math.SQRT2; for (let i = 0; i < m.length; i++) D[i] = m[i] > 127 ? 0 : 1e6; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; let v = D[i]; if (!v) continue; if (x) v = Math.min(v, D[i - 1] + 1); if (y) { v = Math.min(v, D[i - w] + 1); if (x) v = Math.min(v, D[i - w - 1] + b); if (x < w - 1) v = Math.min(v, D[i - w + 1] + b); } D[i] = v; } for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) { const i = y * w + x; let v = D[i]; if (!v) continue; if (x < w - 1) v = Math.min(v, D[i + 1] + 1); if (y < h - 1) { v = Math.min(v, D[i + w] + 1); if (x < w - 1) v = Math.min(v, D[i + w + 1] + b); if (x) v = Math.min(v, D[i + w - 1] + b); } D[i] = v; } return D; }
/** ruído fractal 0–1 como função de (x,y) */
export function ruido(semente = 3, oitavas = 4) { const r = prng(semente), t = Float32Array.from({ length: 65536 }, r), v = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), a = x - X, b = y - Y, s = a * a * (3 - 2 * a), u = b * b * (3 - 2 * b), k = (i, j) => t[((j & 255) << 8) + (i & 255)]; return (k(X, Y) * (1 - s) + k(X + 1, Y) * s) * (1 - u) + (k(X, Y + 1) * (1 - s) + k(X + 1, Y + 1) * s) * u; }; let tot = 0; for (let o = 0, a = 1; o < oitavas; o++, a *= .5) tot += a; return (x, y) => { let n = 0, a = 1; for (let o = 0; o < oitavas; o++) { n += v(x, y) * a; x = x * 2.03 + 17; y = y * 2.03 + 9; a *= .5; } return n / tot; }; }
const alfa = d => { const m = new Uint8ClampedArray(d.length / 4); for (let j = 0; j < m.length; j++) m[j] = d[j * 4 + 3]; return m; };

/** filtros aplicados à camada (não destrutivos: ficam em layer.filtros e são recalculados) */
export function aplicaFiltro(img, f) {
  const { width: w, height: h, data: d } = img;
  const conv = fn => { const p = premul(d); fn(p); unpremul(p, d); };
  switch (f.tipo) {
    case 'desfoque': { const p = blurF(premul(d), w, h, 4, f.raio ?? 4); unpremul(p, d); break; }
    case 'desfoque-movimento': {
      const p = premul(d), o = new Float32Array(p.length), n = Math.max(2, Math.round(f.distancia ?? 30)), a = -(f.angulo || 0) * Math.PI / 180, dx = Math.cos(a), dy = Math.sin(a);
      for (let k = 0; k < n; k++) { const t = k - (n - 1) / 2, ox = Math.round(dx * t), oy = Math.round(dy * t); for (let y = 0; y < h; y++) { const yy = y + oy; if (yy < 0 || yy >= h) continue; for (let x = 0; x < w; x++) { const xx = x + ox; if (xx < 0 || xx >= w) continue; const i = (y * w + x) * 4, j = (yy * w + xx) * 4; o[i] += p[j]; o[i + 1] += p[j + 1]; o[i + 2] += p[j + 2]; o[i + 3] += p[j + 3]; } } }
      for (let i = 0; i < o.length; i++) o[i] /= n; unpremul(o, d); break;
    }
    case 'desfoque-zoom': {
      const p = premul(d), o = new Float32Array(p.length), n = 24, q = (f.quantidade ?? 20) / 100, cx = (f.cx ?? .5) * w, cy = (f.cy ?? .5) * h;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; for (let k = 0; k < n; k++) { const s = 1 - q * k / n, j = ((clamp(cy + (y - cy) * s, 0, h - 1) | 0) * w + (clamp(cx + (x - cx) * s, 0, w - 1) | 0)) * 4; o[i] += p[j]; o[i + 1] += p[j + 1]; o[i + 2] += p[j + 2]; o[i + 3] += p[j + 3]; } }
      for (let i = 0; i < o.length; i++) o[i] /= n; unpremul(o, d); break;
    }
    case 'nitidez': {
      const b = new Uint8ClampedArray(d.length), p = blurF(premul(d), w, h, 4, f.raio ?? 1.2), k = (f.quantidade ?? 80) / 100, lim = f.limiar ?? 0; unpremul(p, b);
      for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { const y = lum(d[i], d[i + 1], d[i + 2]) - lum(b[i], b[i + 1], b[i + 2]); if (Math.abs(y) >= lim) for (let c = 0; c < 3; c++) d[i + c] += y * k; } break; // só na luminosidade: não cria franja de cor
    }
    case 'claridade': { // contraste local em meios-tons
      const b = new Uint8ClampedArray(d.length), p = blurF(premul(d), w, h, 4, f.raio ?? 40), k = (f.quantidade ?? 25) / 100; unpremul(p, b);
      for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { const L = lum(d[i], d[i + 1], d[i + 2]), m = 1 - Math.abs(L / 127.5 - 1) ** 2, y = (L - lum(b[i], b[i + 1], b[i + 2])) * k * m; for (let c = 0; c < 3; c++) d[i + c] += y; } break;
    }
    case 'alta-frequencia': { const k = f.metade ? .5 : 1, p = blurF(premul(d), w, h, 4, f.raio ?? 3), b = new Uint8ClampedArray(d.length); unpremul(p, b); for (let i = 0; i < d.length; i += 4) for (let c = 0; c < 3; c++) d[i + c] = (d[i + c] - b[i + c]) * k + 127.5; break; }
    case 'reduzir-ruido': { // suaviza só onde a diferença para a vizinhança é pequena: preserva contornos
      const T = f.quantidade ?? 14, p = blurF(premul(d), w, h, 4, f.raio ?? 1.6), b = new Uint8ClampedArray(d.length); unpremul(p, b); for (let i = 0; i < d.length; i += 4) { const e = Math.abs(lum(d[i], d[i + 1], d[i + 2]) - lum(b[i], b[i + 1], b[i + 2])) / Math.max(1, T), m = Math.exp(-e * e); for (let c = 0; c < 3; c++) d[i + c] += (b[i + c] - d[i + c]) * m; } break; }
    case 'granulado': {
      const r = prng(f.semente ?? 1), q = (f.quantidade ?? 8) * 2.55, mono = f.mono !== false, tam = f.tamanho ?? 1, g = () => (r() + r() + r() + r() - 2) * .87;
      let campo = null; if (tam > 1) { campo = new Float32Array(w * h); for (let i = 0; i < campo.length; i++) campo[i] = g(); campo = blurF(campo, w, h, 1, tam * .55); let s = 0; for (const v of campo) s += v * v; s = Math.sqrt(s / campo.length) || 1; for (let i = 0; i < campo.length; i++) campo[i] *= .5 / s; }
      for (let i = 0, j = 0; i < d.length; i += 4, j++) { if (!d[i + 3]) continue; const L = lum(d[i], d[i + 1], d[i + 2]) / 255, k = q * (f.uniforme ? 1 : .35 + 1.3 * (1 - Math.abs(2 * L - 1)) * .5); if (mono) { const n = (campo ? campo[j] : g()) * k; d[i] += n; d[i + 1] += n; d[i + 2] += n; } else { d[i] += g() * k; d[i + 1] += g() * k; d[i + 2] += g() * k; } } break;
    }
    case 'pixelizar': { const t = Math.max(2, f.tamanho ?? 12) | 0; conv(p => { for (let y = 0; y < h; y += t) for (let x = 0; x < w; x += t) { const s = [0, 0, 0, 0]; let n = 0; for (let v = y; v < Math.min(h, y + t); v++) for (let u = x; u < Math.min(w, x + t); u++, n++) for (let c = 0; c < 4; c++) s[c] += p[(v * w + u) * 4 + c]; for (let v = y; v < Math.min(h, y + t); v++) for (let u = x; u < Math.min(w, x + t); u++) for (let c = 0; c < 4; c++) p[(v * w + u) * 4 + c] = s[c] / n; } }); break; }
    case 'meio-tom': {
      const t = f.tamanho ?? 8, an = (f.angulo ?? 45) * Math.PI / 180, ca = Math.cos(an), sa = Math.sin(an), k = hex(f.tinta || '#000000'), pp = f.papel ? hex(f.papel) : null, s = new Uint8ClampedArray(d);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const u = (x * ca + y * sa) / t, v = (-x * sa + y * ca) / t, cu = Math.floor(u) + .5, cv = Math.floor(v) + .5, px = clamp((cu * ca - cv * sa) * t, 0, w - 1) | 0, py = clamp((cu * sa + cv * ca) * t, 0, h - 1) | 0, j = (py * w + px) * 4, i = (y * w + x) * 4, L = lum(s[j], s[j + 1], s[j + 2]) / 255, r = Math.sqrt((1 - L) * s[j + 3] / 255) * .72, dist = Math.hypot(u - cu, v - cv), c = clamp((r - dist) * t + .5); if (pp) { for (let q = 0; q < 3; q++) d[i + q] = [pp.r, pp.g, pp.b][q] * (1 - c) + [k.r, k.g, k.b][q] * c; } else { d[i] = k.r; d[i + 1] = k.g; d[i + 2] = k.b; d[i + 3] = 255 * c; } } break;
    }
    case 'aberracao': { const s = new Uint8ClampedArray(d), n = Math.round(f.distancia ?? 3); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; d[i] = s[(y * w + clamp(x - n, 0, w - 1)) * 4]; d[i + 2] = s[(y * w + clamp(x + n, 0, w - 1)) * 4 + 2]; } break; }
    // ----- acabamento de impresso, colagem e pintura (f._e = escala da prévia, para o desenho não mudar com o zoom) -----
    case 'papel-rasgado': { // vira a folha rasgada em volta do recorte: borda externa irregular, miolo branco e fibras
      const e = f._e || 1, L = (f.largura ?? 22) * e, A = (f.aspereza ?? 14) * e, D = distancia(alfa(d), w, h), g = ruido(f.semente ?? 5, 2), n = ruido((f.semente ?? 5) + 1, 5), k = hex(f.cor || '#F3F0E8'), fb = ruido((f.semente ?? 5) + 2, 2);
      for (let y = 0, j = 0; y < h; y++) for (let x = 0; x < w; x++, j++) { const i = j * 4; if (D[j] > L * 2 + A * 2) { d[i + 3] = 0; continue; } const X = x / e, Y = y / e, lim = L * (.45 + 1.1 * g(X / 90, Y / 90)) + A * (n(X / 22, Y / 22) - .5) * 2, c = clamp(lim - D[j] + .5), fora = lim - D[j], t = .94 + .1 * fb(X / 2.2, Y / 3) - .1 * clamp(1 - fora / (5 * e)) * n(X / 6, Y / 6); d[i] = k.r * t; d[i + 1] = k.g * t; d[i + 2] = k.b * t; d[i + 3] = 255 * c; } break; }
    case 'tesoura': { // contorno cortado à tesoura: margem em volta do recorte, em linhas retas; vãos grandes continuam abertos
      const e = f._e || 1, corte = (f.corte ?? 16) * e, L = (f.largura ?? 24) * e + corte * .5, D = distancia(alfa(d), w, h), k = hex(f.cor || '#FFFFFF'), dentro = (x, y) => x >= 0 && y >= 0 && x < w && y < h && D[y * w + x] <= L;
      const lig = new Map(), W1 = w + 1, liga = (a, b) => { const v = lig.get(a); v ? v.push(b) : lig.set(a, [b]); };
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (!dentro(x, y)) continue; const a = y * W1 + x; if (!dentro(x, y - 1)) liga(a, a + 1); if (!dentro(x + 1, y)) liga(a + 1, a + 1 + W1); if (!dentro(x, y + 1)) liga(a + 1 + W1, a + W1); if (!dentro(x - 1, y)) liga(a + W1, a); }
      const reta = p => { const n = p.length; let q = 0, m = 0; for (let i = 0; i < n; i++) { const z = (p[i][0] - p[0][0]) ** 2 + (p[i][1] - p[0][1]) ** 2; if (z > m) { m = z; q = i; } } const fica = new Set([0, q]), pl = [[0, q], [q, n]]; while (pl.length) { const [a, b] = pl.pop(), A = p[a], B = p[b % n], dx = B[0] - A[0], dy = B[1] - A[1], c = Math.hypot(dx, dy) || 1; let mx = 0, j = -1; for (let i = a + 1; i < b; i++) { const z = Math.abs((p[i][0] - A[0]) * dy - (p[i][1] - A[1]) * dx) / c; if (z > mx) { mx = z; j = i; } } if (mx > corte) { fica.add(j); pl.push([a, j], [j, b]); } } return [...fica].sort((a, b) => a - b).map(i => p[i]); };
      const T = new OffscreenCanvas(w, h), g = T.getContext('2d'); g.fillStyle = '#000'; g.beginPath(); for (const [ini] of lig) while (lig.get(ini)?.length) { const p = []; let v = ini; do { p.push([v % W1, Math.floor(v / W1)]); const s = lig.get(v); v = s.pop(); } while (v !== ini && lig.get(v)?.length); let ar = 0; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; ar += a[0] * b[1] - b[0] * a[1]; }); if (ar / 2 < 0 && -ar / 2 < (L * 2.2) ** 2 || p.length < 4) continue; reta(p).forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.closePath(); } g.fill();
      const o = g.getImageData(0, 0, w, h).data; for (let i = 0; i < d.length; i += 4) { d[i] = k.r; d[i + 1] = k.g; d[i + 2] = k.b; d[i + 3] = o[i + 3]; } break;
    }
    case 'borda-rasgada': { const e = f._e || 1, A = (f.aspereza ?? 10) * e, inv = alfa(d).map(v => 255 - v), D = distancia(inv, w, h), g = ruido(f.semente ?? 5, 5); for (let y = 0, j = 0; y < h; y++) for (let x = 0; x < w; x++, j++) if (d[j * 4 + 3]) d[j * 4 + 3] *= clamp(D[j] - A * 2 * Math.max(0, g(x / e / 26, y / e / 26) - .35) + .5); break; }
    case 'desgaste': { // tinta falhada: come o alfa em ilhas e pontos
      const e = f._e || 1, q = (f.quantidade ?? 40) / 100, S = f.tamanho ?? 70, g = ruido(f.semente ?? 9, 5), n = ruido((f.semente ?? 9) + 4, 2); for (let y = 0, j = 0; y < h; y++) for (let x = 0; x < w; x++, j++) if (d[j * 4 + 3]) { const X = x / e, Y = y / e, z = g(X / S, Y / S) * .62 + n(X / 2.6, Y / 2.6) * .38, lim = .28 + q * .34; d[j * 4 + 3] *= clamp((z - lim) * 14 + .5); } break; }
    case 'pincel-seco': { // cerdas: falhas compridas na direção do gesto, mais abertas no fim
      const e = f._e || 1, q = (f.quantidade ?? 45) / 100, a = -(f.angulo || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), S = f.tamanho ?? 7, g = ruido(f.semente ?? 11, 3), n = ruido((f.semente ?? 11) + 3, 4); let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (let y = 0, j = 3; y < h; y++) for (let x = 0; x < w; x++, j += 4) if (d[j] > 30) { const u = x * ca + y * sa, v = y * ca - x * sa; if (u < u0) u0 = u; if (u > u1) u1 = u; if (v < v0) v0 = v; if (v > v1) v1 = v; }
      for (let y = 0, j = 3; y < h; y++) for (let x = 0; x < w; x++, j += 4) if (d[j]) { const u = x * ca + y * sa, v = y * ca - x * sa, t = (u - u0) / (u1 - u0 || 1), b = Math.min(v - v0, v1 - v) / e, z = g(u / e / 260, v / e / S), lim = .2 + q * (.12 + .42 * t * t); const ponta = (t > .5 ? (u1 - u) : (u - u0)) / e, irr = n(7, v / e / (S * 1.6)) * 130 * q * (t > .5 ? 1.5 : .6), lat = n(u / e / 60, 3) * 16 * q + g(u / e / 14, 5) * 5; d[j] *= clamp((z - lim) * 16 + .5) * clamp((ponta - irr) / 3 + .5) * clamp((b - lat) / 2 + .5); } break; }
    case 'gravura': { // traço de cobre: a espessura da linha é a sombra da foto; hachura cruzada nos escuros
      const e = f._e || 1, t = f.tamanho ?? 7 * e, an = (f.angulo ?? 20) * Math.PI / 180, k = hex(f.tinta || '#1A1410'), pp = f.papel ? hex(f.papel) : null, pr = blurF(premul(d), w, h, 4, t * .45), s = new Uint8ClampedArray(d.length); unpremul(pr, s); const lin = (x, y, a, amp, l) => { const v = (-x * Math.sin(a) + y * Math.cos(a)) / t + amp * l; return Math.abs(v - Math.floor(v) - .5) * 2; };
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (!d[i + 3]) continue; const l = clamp((lum(s[i], s[i + 1], s[i + 2]) / 255 - .5) * (f.contraste ?? 1.25) + .5), a = lin(x, y, an, 1.6, l), c1 = clamp((a - l * 1.05 - .02) * t * .55 + .5), c2 = l < .34 ? clamp((lin(x, y, an + 1.15, 1, l) - .45 - l * 1.7) * t * .55 + .5) : 0, c = Math.max(c1, c2); if (pp) { d[i] = pp.r + (k.r - pp.r) * c; d[i + 1] = pp.g + (k.g - pp.g) * c; d[i + 2] = pp.b + (k.b - pp.b) * c; } else { d[i] = k.r; d[i + 1] = k.g; d[i + 2] = k.b; d[i + 3] *= c; } } break; }
    case 'deslocar': { // acompanha relevo (dobra, tecido, água): ruído ou imagem de relevo
      const e = f._e || 1, q = (f.quantidade ?? 12) * e, S = f.tamanho ?? 120, g = ruido(f.semente ?? 13, 3), g2 = ruido((f.semente ?? 13) + 7, 3), p = premul(d), o = new Float32Array(p.length); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const X = clamp(x + (g(x / e / S, y / e / S) - .5) * 2 * q, 0, w - 1.01), Y = clamp(y + (g2(x / e / S, y / e / S) - .5) * 2 * q, 0, h - 1.01), a = X | 0, b = Y | 0, u = X - a, v = Y - b, i = (y * w + x) * 4, j = (b * w + a) * 4; for (let c = 0; c < 4; c++) o[i + c] = (p[j + c] * (1 - u) + p[j + 4 + c] * u) * (1 - v) + (p[j + w * 4 + c] * (1 - u) + p[j + w * 4 + 4 + c] * u) * v; } unpremul(o, d); break; }
    case 'volume': { // só a lateral do bloco: a face continua sendo a camada original, por cima
      const n = Math.max(1, Math.round(f.distancia ?? 40)), a = (f.angulo ?? -45) * Math.PI / 180, dx = Math.cos(a), dy = -Math.sin(a), m = alfa(d), c0 = hex(f.cor || '#5A4A00'), c1 = hex(f.corFim || f.cor || '#1C1700'); const o = new Float32Array(m.length), T = new Float32Array(m.length); for (let k = n; k >= 0; k--) { const ox = Math.round(dx * k), oy = Math.round(dy * k); for (let y = Math.max(0, oy); y < Math.min(h, h + oy); y++) for (let x = Math.max(0, ox); x < Math.min(w, w + ox); x++) { const v = m[(y - oy) * w + x - ox]; if (v) { const j = y * w + x; if (v >= o[j] || v > 127) { T[j] = k / n; o[j] = Math.max(o[j], v); } } } } for (let j = 0, i = 0; j < m.length; j++, i += 4) { const t = T[j]; d[i] = c0.r + (c1.r - c0.r) * t; d[i + 1] = c0.g + (c1.g - c0.g) * t; d[i + 2] = c0.b + (c1.b - c0.b) * t; d[i + 3] = o[j]; } break; }
    case 'ajuste': aplicaAjuste(d, f.ajuste, f._assets || {}, null, f.forca ?? 1); break;
    default: throw new Error('Filtro desconhecido: ' + f.tipo);
  }
  return img;
}
export const FILTROS = ['reduzir-ruido', 'desfoque', 'desfoque-movimento', 'desfoque-zoom', 'nitidez', 'claridade', 'alta-frequencia', 'granulado', 'pixelizar', 'meio-tom', 'aberracao', 'papel-rasgado', 'tesoura', 'borda-rasgada', 'desgaste', 'pincel-seco', 'gravura', 'deslocar', 'volume'];

// ---------- seleções ----------
/** seleção por faixa de cor */
export function selCor(img, cor, tol = 40, suav = 20) { const c = hex(cor), d = img.data, m = new Uint8ClampedArray(d.length / 4); for (let i = 0, j = 0; i < d.length; i += 4, j++) { const e = Math.sqrt(((d[i] - c.r) ** 2 * 2 + (d[i + 1] - c.g) ** 2 * 4 + (d[i + 2] - c.b) ** 2 * 3) / 9); m[j] = 255 * clamp(1 - (e - tol) / Math.max(1, suav)) * d[i + 3] / 255; } return m; }
/** varinha: preenchimento contíguo a partir de x,y */
export function selVarinha(img, x, y, tol = 32) { const { width: w, height: h, data: d } = img, m = new Uint8ClampedArray(w * h); x |= 0; y |= 0; if (x < 0 || y < 0 || x >= w || y >= h) return m; const k = (y * w + x) * 4, r = [d[k], d[k + 1], d[k + 2], d[k + 3]], st = [y * w + x]; m[st[0]] = 255; while (st.length) { const p = st.pop(), px = p % w; for (const q of [px ? p - 1 : -1, px < w - 1 ? p + 1 : -1, p - w, p + w]) { if (q < 0 || q >= m.length || m[q]) continue; const i = q * 4; if (Math.max(Math.abs(d[i] - r[0]), Math.abs(d[i + 1] - r[1]), Math.abs(d[i + 2] - r[2]), Math.abs(d[i + 3] - r[3])) <= tol) { m[q] = 255; st.push(q); } } } return m; }
/** seleção por luminosidade (luzes, sombras, meios) */
export function selLuz(img, faixa = 'luzes') { const d = img.data, m = new Uint8ClampedArray(d.length / 4); for (let i = 0, j = 0; i < d.length; i += 4, j++) { const y = lum(d[i], d[i + 1], d[i + 2]) / 255; m[j] = 255 * (faixa === 'sombras' ? 1 - y : faixa === 'meios' ? 4 * y * (1 - y) : y); } return m; }

/** remove a cor do fundo antigo da borda do recorte: puxa a cor do interior sólido para os pixels semitransparentes */
export function descontamina(img, raio = 3) {
  const { width: w, height: h, data: d } = img, p = new Float32Array(d.length);
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] >= 250) { p[i] = d[i]; p[i + 1] = d[i + 1]; p[i + 2] = d[i + 2]; p[i + 3] = 255; }
  // interior seguro: exige vizinhança opaca
  const al = new Uint8ClampedArray(w * h); for (let j = 0; j < al.length; j++) al[j] = d[j * 4 + 3]; const ero = morfo(al, w, h, -raio);
  for (let j = 0; j < al.length; j++) if (ero[j] < 200) p[j * 4] = p[j * 4 + 1] = p[j * 4 + 2] = p[j * 4 + 3] = 0;
  const f = blurF(p, w, h, 4, raio * 1.6);
  for (let j = 0; j < al.length; j++) { const i = j * 4; if (!al[j] || ero[j] >= 200 || f[i + 3] < 1) continue; const k = 255 / f[i + 3], t = clamp(1 - al[j] / 255 + .35) * clamp(f[i + 3] / 20); for (let c = 0; c < 3; c++) d[i + c] += (f[i + c] * k - d[i + c]) * t; }
}
/** máscara de luz de fundo (light wrap): faixa interna da borda */
export function faixaBorda(al, w, h, raio) { const b = blurMask(al, w, h, raio), o = new Uint8ClampedArray(al.length); for (let i = 0; i < o.length; i++) o[i] = al[i] * clamp(2 * (255 - b[i]) / 255); return o; }
export function estatisticas(img, r) { const { width: w, data: d } = img; let [x, y, W, H] = r || [0, 0, w, img.height]; const h = new Uint32Array(256); let n = 0, s = 0, s2 = 0, R = 0, G = 0, Bb = 0; for (let j = y | 0; j < Math.min(img.height, y + H); j++) for (let i = x | 0; i < Math.min(w, x + W); i++) { const k = (j * w + i) * 4; if (d[k + 3] < 8) continue; const l = lum(d[k], d[k + 1], d[k + 2]); h[l | 0]++; n++; s += l; s2 += l * l; R += d[k]; G += d[k + 1]; Bb += d[k + 2]; } const m = s / (n || 1); const q = p => { let a = 0; for (let i = 0; i < 256; i++) { a += h[i]; if (a >= n * p) return i; } return 255; }; return { n, media: m, desvio: Math.sqrt(Math.max(0, s2 / (n || 1) - m * m)), rgb: [R / n, G / n, Bb / n], p1: q(.01), p50: q(.5), p99: q(.99), pretoEstourado: h[0] / n, brancoEstourado: h[255] / n }; }
