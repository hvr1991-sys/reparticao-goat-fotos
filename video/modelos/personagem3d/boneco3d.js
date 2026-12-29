// Personagem 3D de corpo inteiro, original, feito só por código (Three.js). Uso e exemplos: LEIA-ME.md
// Olha para +z, pés em y=0, ~2,8 de altura. Lado "e" = esquerda DELE (+x). Ângulos em graus, positivo = para a frente/dobrar.
import * as THREE from "three";
const G = Math.PI / 180, { sin, cos, max, min, abs, sqrt, PI } = Math;
export const mix = (a, b, k) => a + (b - a) * k, lim = (x, a = 0, b = 1) => min(b, max(a, x));
export const suave = (x) => { x = lim(x); return x * x * (3 - 2 * x); };
export const trecho = (t, a, b) => lim((t - a) / (b - a)); // 0→1 entre os tempos a e b

export const PADRAO = { pele: "#dda27a", cabelo: "#2a1a12", corte: "curto", olho: "#5a3418", camisa: "#f4c51c", detalhe: "#1c49c9", calcao: "#1c49c9", meia: "#f4c51c", chuteira: "#e9b23a", numero: "", cabeca: 1.04, fonte: "Arial Black, sans-serif" };

const NEUTRA = { y: 0, voo: 0, x: 0, giro: 0, tomba: 0, rola: 0, tronco: 0, torce: 0, pende: 0, pescoco: 0, vira: 0, inclina: 0, estica: 1,
  coxaE: 0, coxaD: 0, abreE: 4, abreD: 4, joelhoE: 3, joelhoD: 3, peE: 0, peD: 0, ombroE: 0, ombroD: 0, bracoE: 12, bracoD: 12, cotE: 15, cotD: 15,
  olhaX: 0, olhaY: 0, pisca: 0, sobe: 0, brava: 0, boca: 0, sorriso: .4, largo: 1, esbugalha: 1 };
export const junta = (a, b, k) => { const o = {}; for (const c in NEUTRA) o[c] = mix(a[c] ?? NEUTRA[c], b[c] ?? NEUTRA[c], k); return o; };
// chaves(k, [[0, pose], [.4, pose], ...]): passa de uma pose à outra com entrada e saída suaves
export const chaves = (k, L) => { let i = 0; while (i < L.length - 2 && k > L[i + 1][0]) i++; return junta(L[i][1], L[i + 1][1], suave(trecho(k, L[i][0], L[i + 1][0]))); };

// ---- ações: f = fase do ciclo (0→1 e repete) ou andamento do gesto (0→1)
const passada = (f, c, j, base, omb, cot) => { const a = 2 * PI * f, q = (a) => ({ c: base + c * sin(a), j: 12 + j * max(0, cos(a - .25)), o: -omb * sin(a) }), e = q(a), d = q(a + PI);
  return { coxaE: e.c, coxaD: d.c, joelhoE: e.j, joelhoD: d.j, peE: -8 * sin(a), peD: 8 * sin(a), ombroE: e.o, ombroD: d.o, cotE: cot, cotD: cot, torce: -c * .16 * sin(a), pende: 2 * cos(a) }; };
export const acoes = {
  parado: (t) => ({ y: 0, tronco: 1 + sin(t * 2), ombroE: 2 * sin(t * 2), ombroD: 2 * sin(t * 2 + .4), pescoco: sin(t * 1.3), pisca: (t % 2.7) < .12 ? 1 : 0 }),
  andar: (f) => ({ ...passada(f, 24, 48, 3, 24, 22), tronco: 2 }),
  correr: (f) => ({ ...passada(f, 46, 88, 16, 48, 88), tronco: 14, pescoco: -8, voo: .1 * max(0, -cos(4 * PI * f + .6)), brava: .5, sorriso: .1 }),
  apavorado: (f) => ({ ...passada(f, 44, 90, 18, 0, 20), ombroE: 165 + 14 * sin(4 * PI * f), ombroD: 165 - 14 * sin(4 * PI * f), bracoE: 28, bracoD: 28, cotE: 30, cotD: 30, voo: .1 * max(0, -cos(4 * PI * f + .6)), boca: 1, sorriso: -.5, sobe: 1, esbugalha: 1.22 }),
  chutar: (k) => chaves(k, [[0, { coxaD: 10, joelhoD: 30, tronco: 8 }],
    [.35, { coxaD: -48, joelhoD: 95, coxaE: 14, joelhoE: 20, tronco: 4, torce: -22, ombroE: 50, bracoE: 70, ombroD: -45, bracoD: 30, brava: 1 }],
    [.5, { coxaD: 30, joelhoD: 12, peD: -30, coxaE: 0, joelhoE: 14, tronco: 10, torce: 10, ombroE: 10, bracoE: 80, ombroD: 10, bracoD: 40, brava: 1, boca: .5 }],
    [.68, { coxaD: 96, joelhoD: 8, peD: -25, coxaE: -6, joelhoE: 4, peE: -20, tronco: -12, torce: 26, ombroE: -30, bracoE: 60, ombroD: 60, bracoD: 40, brava: .8, boca: .7 }],
    [1, { coxaD: 24, joelhoD: 20, tronco: 4, sorriso: .9 }]]),
  bicicleta: (k) => chaves(k, [[0, { coxaE: 60, joelhoE: 90, coxaD: 60, joelhoD: 90, tronco: 30, ombroE: -50, ombroD: -50 }],
    [.3, { tomba: -55, voo: .9, coxaE: 95, joelhoE: 25, coxaD: 10, joelhoD: 60, ombroE: 20, ombroD: 20, bracoE: 80, bracoD: 80, brava: 1 }],
    [.52, { tomba: -105, voo: 1.35, coxaE: 15, joelhoE: 60, coxaD: 105, joelhoD: 4, peD: -30, bracoE: 95, bracoD: 95, brava: 1, boca: .8 }],
    [.75, { tomba: -95, voo: .55, coxaE: 60, joelhoE: 40, coxaD: 70, joelhoD: 30, bracoE: 80, bracoD: 80, boca: .4 }],
    [1, { tomba: -88, voo: 0, coxaE: 45, joelhoE: 60, coxaD: 20, joelhoD: 30, bracoE: 70, bracoD: 70, sorriso: 1 }]]),
  comemorar: (t) => { const p = abs(sin(t * 2 * PI * .85)), q = 1 - p; return { voo: .6 * p, coxaE: 10 + 32 * q, joelhoE: 12 + 62 * q, coxaD: -8 + 48 * q, joelhoD: 42 * p + 66 * q, tronco: -4 + 16 * q, ombroE: 168, ombroD: 160, bracoE: 24, bracoD: 26, cotE: 12 + 40 * q, cotD: 14 + 40 * q, pescoco: -10, boca: .9, sorriso: 1, sobe: .6 }; },
};

const std = (cor, rug = .7, o = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, ...o });
const poe = (pai, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; pai.add(m); return m; };
const no = (pai, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); pai.add(g); return g; };
// membro arredondado de r1 (em cima, y=0) a r2 (embaixo, y=-l)
const membro = (r1, r2, l) => { const p = []; for (let i = 0; i <= 10; i++) { const a = -PI / 2 + i / 10 * PI / 2; p.push(new THREE.Vector2(r2 * cos(a), -l + r2 * sin(a))); } for (let i = 0; i <= 10; i++) { const a = i / 10 * PI / 2; p.push(new THREE.Vector2(r1 * cos(a), r1 * sin(a))); } return new THREE.LatheGeometry(p, 24); };
const tubo = (r1, r2, l, aba = .02) => new THREE.LatheGeometry([[r1 * .5, .05], [r1 * .92, .03], [r1, -.03], [mix(r1, r2, .6), -l * .6], [r2, -l], [r2 - aba, -l], [r2 - aba, -l * .7]].reverse().map(([x, y]) => new THREE.Vector2(x, y)), 28);

// ---- rosto: serve para a cabeça e para qualquer objeto; sup(x,y) devolve o z da superfície
function rosto(pai, sup, cor, e = 1, o = {}) {
  const pele = std(cor.pele, .5), g = no(pai), R = .15 * e, dx = (o.dx ?? .185) * e, oy = (o.oy ?? .04) * e, by = (o.by ?? -.25) * e, olhos = [];
  for (const s of [1, -1]) {
    const c = no(g, s * dx, oy, sup(s * dx, oy) - R * (o.fundo ?? .7)); c.rotation.y = s * (o.abreOlho ?? .16);
    poe(c, new THREE.SphereGeometry(R, 28, 20), std("#ffffff", .12)).castShadow = false;
    const iris = no(c), disco = (r, a, m) => { const d = poe(iris, new THREE.SphereGeometry(R * r, 24, 8, 0, 2 * PI, 0, a), m); d.rotation.x = PI / 2; d.castShadow = false; };
    disco(1.012, .56, std(cor.olho, .15)); disco(1.022, .3, std("#0a0606", .1));
    const luz = poe(c, new THREE.SphereGeometry(R * .13, 10, 8), new THREE.MeshBasicMaterial({ color: "#ffffff" }), R * .3, R * .34, R * .93); luz.castShadow = false;
    const palp = poe(c, new THREE.SphereGeometry(R * 1.07, 28, 14, 0, 2 * PI, 0, PI / 2), pele), baixo = poe(c, new THREE.SphereGeometry(R * 1.05, 28, 14, 0, 2 * PI, PI / 2, PI / 2), pele);
    const by2 = oy + R * 1.42, sob = no(g, s * dx, by2, sup(s * dx, by2) + .012 * e);
    const curva = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-s * R * .85, -.01 * e, .02 * e), new THREE.Vector3(0, R * .42, .035 * e), new THREE.Vector3(s * R * .95, -.015 * e, -.05 * e));
    poe(sob, new THREE.TubeGeometry(curva, 14, .03 * e, 8), std(cor.cabelo, .8)); for (const p of [0, 1]) { const v = curva.getPoint(p); poe(sob, new THREE.SphereGeometry(.03 * e, 10, 8), std(cor.cabelo, .8), v.x, v.y, v.z); }
    olhos.push({ s, c, iris, palp, baixo, sob, y: by2 });
  }
  const NU = 28, NV = 18, geo = new THREE.PlaneGeometry(1, 1, NU, NV), cores = new Float32Array((NU + 1) * (NV + 1) * 3); geo.setAttribute("color", new THREE.BufferAttribute(cores, 3));
  const boca = poe(g, geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .4, side: THREE.DoubleSide })); boca.castShadow = false; boca.frustumCulled = false;
  const C = { dente: new THREE.Color("#fffaf0"), lingua: new THREE.Color("#d8505a"), fundo: new THREE.Color("#3a0a10") };
  return (p) => {
    for (const { s, c, iris, palp, baixo, sob, y } of olhos) {
      iris.rotation.set(-p.olhaY * .5, p.olhaX * .55 - s * .1, 0); c.scale.setScalar(p.esbugalha);
      palp.rotation.x = mix(-48 - 22 * max(0, p.sobe) + 26 * max(0, p.brava), 62, p.pisca) * G; palp.rotation.z = s * p.brava * -.28; baixo.rotation.x = mix(50 - 12 * max(0, p.sorriso), 0, p.pisca) * G;
      sob.position.y = y + (.09 * p.sobe - .045 * p.brava) * e * p.esbugalha; sob.rotation.z = s * (p.brava * .42 - max(0, -p.sorriso) * .3);
    }
    const P = geo.attributes.position, larg = .15 * e * p.largo * (1 + .22 * max(0, p.sorriso)), ab = lim(p.boca);
    for (let j = 0, n = 0; j <= NV; j++) for (let i = 0; i <= NU; i++, n++) {
      const u = i / NU * 2 - 1, v = j / NV, meio = by + p.sorriso * .075 * e * (u * u - .35), h = ((.2 * ab) * max(0, 1 - u * u) ** .55 + .011 * sqrt(max(0, 1 - u ** 6))) * e;
      const x = u * larg, yy = mix(meio + h * .28, meio - h, v), q = ab < .18 ? C.fundo : v < .26 ? C.dente : v > .7 && abs(u) < .72 ? C.lingua : C.fundo;
      P.setXYZ(n, x, yy, sup(x, yy) + .008 * e); cores.set([q.r, q.g, q.b], n * 3);
    }
    P.needsUpdate = geo.attributes.color.needsUpdate = true;
  };
}

// cria(cena, {cores, corte, numero...}) ou cria(cena, {objeto:{malha, largura, altura, frente}}) para dar vida a um objeto
export function cria(pai, cfg = {}) {
  const c = { ...PADRAO, ...cfg }, ob = c.objeto, raiz = no(pai), corpo = no(raiz), J = {}, pele = std(c.pele, .52), camisa = std(c.camisa, .82), det = std(c.detalhe, .8), calcao = std(c.calcao, .85), meia = std(c.meia, .88), pe = std(c.chuteira, .32);
  const L = ob ? { coxa: .3, canela: .3, br: .3, ant: .28 } : { coxa: .42, canela: .42, br: .34, ant: .32 }, HY = L.coxa + L.canela + .13, fino = std(c.membro ?? c.pele, .55);
  const quadril = no(corpo, 0, HY), tronco = no(quadril); let face = () => {}, cab = no(tronco, 0, .84);
  if (ob) { // objeto com rosto, braços e pernas de borracha
    ob.malha.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); const g = no(tronco, 0, ob.altura / 2); g.add(ob.malha); cab = g;
    face = rosto(g, ob.sup ?? (() => ob.frente), c, ob.rosto ?? min(1.6, ob.largura * 1.1), { dx: .16, abreOlho: 0, fundo: .25, ...ob.face });
  } else {
    // camisa: perfil girado e achatado; raioT(y) serve para colar o número nas costas
    const perf = [[.2, -.1], [.3, -.09], [.305, 0], [.3, .15], [.335, .38], [.345, .52], [.3, .66], [.17, .76], [.1, .8]], curva = new THREE.SplineCurve(perf.map(([x, y]) => new THREE.Vector2(x, y))), pts = curva.getPoints(40), ACH = .74;
    poe(tronco, new THREE.LatheGeometry(pts, 40), camisa).scale.z = ACH;
    const raioT = (y) => { let i = pts.findIndex((p) => p.y >= y); i = max(1, i); return mix(pts[i - 1].x, pts[i].x, lim((y - pts[i - 1].y) / (pts[i].y - pts[i - 1].y || 1))); };
    const gola = poe(tronco, new THREE.TorusGeometry(.125, .03, 10, 28), det, 0, .77); gola.rotation.x = PI / 2; gola.scale.y = .9;
    poe(tronco, membro(.1, .11, .14), pele, 0, .84);
    if (c.numero !== "") for (const [s, tam, y0] of [[-1, .4, .4], [1, .17, .5]]) {
      const cv = document.createElement("canvas"); cv.width = cv.height = 256; const x = cv.getContext("2d"); x.font = `900 ${String(c.numero).length > 1 ? 170 : 220}px ${c.fonte}`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = c.detalhe; x.fillText(c.numero, 128, 138);
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const q = new THREE.PlaneGeometry(tam, tam, 14, 14), P = q.attributes.position;
      for (let i = 0; i < P.count; i++) { const X = P.getX(i) + (s > 0 ? .13 : 0), Y = P.getY(i) + y0, r = raioT(Y) + .006; P.setXYZ(i, X * s, Y, s * ACH * sqrt(max(0, r * r - X * X))); }
      q.computeVertexNormals(); const m = poe(tronco, q, std("#ffffff", .8, { map: tx, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 })); m.castShadow = false; if (s > 0) m.scale.x = 1;
    }
    poe(quadril, new THREE.SphereGeometry(.28, 28, 18), calcao, 0, -.1).scale.set(1, .6, .76);
    // cabeça: bochecha larga e queixo mais fino; sup() é a mesma conta da malha
    cab.scale.setScalar(c.cabeca); const cz = no(cab, 0, .5), A = .47, B = .53, D = .46, qx = (y) => 1 - .13 * suave(-y / B) + .03 * suave(y / B), sup = (x, y) => { const k = sqrt(max(0, 1 - (y / B) ** 2)) * qx(y); return D * k * sqrt(max(0, 1 - (x / (A * k || 1)) ** 2)); };
    const esf = (nu, nv) => new THREE.SphereGeometry(1, nu, nv), g = esf(56, 40), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const y = P.getY(i) * B; P.setXYZ(i, P.getX(i) * A * qx(y), y, P.getZ(i) * D * qx(y)); } g.computeVertexNormals(); poe(cz, g, pele);
    poe(cz, esf(20, 14), pele, 0, -.075, sup(0, -.075) + .02).scale.set(.07, .06, .075); for (const s of [1, -1]) { const o = poe(cz, esf(20, 14), pele, s * .465, -.03, -.03); o.scale.set(.055, .12, .085); o.rotation.y = s * .35; }
    face = rosto(cz, sup, c);
    if (c.corte !== "careca") { // touca de cabelo: o que fica abaixo da linha do cabelo entra para dentro da cabeça
      const pelo = std(c.cabelo, .72), h = esf(120, 84), H = h.attributes.position, longo = c.corte === "longo";
      for (let i = 0; i < H.count; i++) { const x = H.getX(i), y = H.getY(i), z = H.getZ(i), a = Math.atan2(abs(x), z), linha = mix(.46, longo ? -.75 : -.42, suave((a - .75) / 1.3)) + .025 * sin(a * 9), k = mix(.9, 1.075 + .015 * sin(x * 21) * sin(z * 17), suave((y - linha) / .17 + .5)), Y = y * B; H.setXYZ(i, x * A * qx(Y) * k, Y * k, z * D * qx(Y) * k); }
      h.computeVertexNormals(); poe(cz, h, pelo);
      const tufo = (x, y, z, r, sx = 1, sy = 1, sz = 1, rz = 0, rx = 0) => { const m = poe(cz, esf(18, 12), pelo, x, y, z); m.scale.set(r * sx, r * sy, r * sz); m.rotation.set(rx, 0, rz); };
      if (c.corte === "cacheado") for (let i = 0; i < 90; i++) { const v = 1 - i / 90 * 1.15, a = i * 2.39996, r = sqrt(max(0, 1 - v * v)), z = r * cos(a), x = r * sin(a); if (z > .35 && v < .52) continue; tufo(x * .5, v * .56, z * .49, .115 + .02 * sin(i * 7)); }
      else for (let i = 0; i < 9; i++) { const u = i / 8 - .5; tufo(u * .5, .47 - u * u * .42 + .03 * sin(i * 5), .24 - abs(u) * .16, .13, .85, .62, 1.35, -u * 1.1, -.5); } // topete
      if (longo) for (const s of [1, -1]) tufo(s * .4, -.28, -.16, .2, .7, 1.9, .9, s * .1);
    }
  }
  for (const [n, s] of [["E", 1], ["D", -1]]) {
    const q = J["q" + n] = no(quadril, s * (ob ? ob.largura * .22 : .145), ob ? .02 : -.02), jo = J["j" + n] = no(q, 0, -L.coxa), to = J["t" + n] = no(jo, 0, -L.canela);
    if (ob) { poe(q, membro(.055, .05, L.coxa), fino); poe(jo, membro(.05, .045, L.canela), fino); }
    else { poe(q, membro(.135, .095, L.coxa), pele); poe(q, tubo(.175, .2, .33), calcao); poe(jo, membro(.095, .07, L.canela), pele); poe(jo, tubo(.105, .078, L.canela - .02, .01), meia, 0, -.09).scale.y = .8; const f = poe(jo, new THREE.TorusGeometry(.1, .016, 8, 24), det, 0, -.13); f.rotation.x = PI / 2; }
    poe(to, new THREE.SphereGeometry(1, 24, 16), pe, 0, -.03, .07).scale.set(.1, .085, .19); poe(to, new THREE.SphereGeometry(1, 20, 12), pe, 0, .0, -.02).scale.set(.09, .11, .1); poe(to, new THREE.SphereGeometry(1, 24, 10), std("#f3f3f3", .6), 0, -.09, .07).scale.set(.1, .03, .195);
    const o = J["o" + n] = no(tronco, s * (ob ? ob.largura * .5 : .325), ob ? ob.altura * .45 : .62), co = J["c" + n] = no(o, 0, -L.br);
    if (ob) { poe(o, membro(.05, .045, L.br), fino); poe(co, membro(.045, .04, L.ant), fino); }
    else { poe(o, membro(.095, .07, L.br), pele); poe(o, membro(.125, .1, .05), camisa); poe(o, tubo(.125, .125, .2), camisa); const b = poe(o, new THREE.TorusGeometry(.118, .014, 8, 24), det, 0, -.195); b.rotation.x = PI / 2; poe(co, membro(.07, .052, L.ant), pele); }
    const m = J["m" + n] = no(co, 0, -L.ant - .04), pm = ob ? std(c.luva ?? "#ffffff", .7) : pele; poe(m, new THREE.SphereGeometry(1, 18, 14), pm, 0, -.03).scale.set(.055, .085, .075);
    for (let i = 0; i < 3; i++) poe(m, membro(.024, .021, .055), pm, 0, -.09, (i - 1) * .042).rotation.x = -(i - 1) * .12; const pol = poe(m, membro(.024, .02, .05), pm, 0, -.02, .065); pol.rotation.x = -.8;
  }
  const v = new THREE.Vector3(), sola = (n, z) => J["t" + n].localToWorld(v.set(0, -.12, z)).y;
  // pose(p): aplica a pose inteira (o que faltar volta ao neutro) e encosta o pé mais baixo no chão; `voo` tira do chão, `y` soma altura
  const pose = (q = {}) => {
    const p = { ...NEUTRA, ...q }, e = p.estica; corpo.position.set(p.x, 0, 0); corpo.rotation.set(0, p.giro * G, 0); quadril.position.y = HY; quadril.rotation.set(p.tomba * G, 0, p.rola * G); tronco.rotation.set(p.tronco * G, p.torce * G, p.pende * G);
    if (!ob) cab.rotation.set(p.pescoco * G, p.vira * G - p.torce * G, p.inclina * G); corpo.scale.set(1 / sqrt(e), e, 1 / sqrt(e)); face(p);
    for (const [n, s] of [["E", 1], ["D", -1]]) { J["q" + n].rotation.set(-p["coxa" + n] * G, 0, s * p["abre" + n] * G); J["j" + n].rotation.x = p["joelho" + n] * G; J["t" + n].rotation.x = (p["coxa" + n] * .35 - p["joelho" + n] * .35 - p["pe" + n]) * G;
      J["o" + n].rotation.set(-p["ombro" + n] * G, 0, s * p["braco" + n] * G, "XZY"); J["c" + n].rotation.x = -p["cot" + n] * G; }
    raiz.updateMatrixWorld(true); const base = raiz.getWorldPosition(v).y, k = raiz.getWorldScale(v).y, baixo = min(sola("E", .2), sola("E", -.08), sola("D", .2), sola("D", -.08)), deitado = suave((abs(p.tomba) - 50) / 35);
    corpo.position.y = p.y + p.voo + mix((base - baixo) / k, .3 - HY, deitado); raiz.updateMatrixWorld(true);
  };
  // quanto o corpo anda por ciclo sem o pé escorregar: ponha z = ciclos * passo(acoes.correr)
  const passo = (acao) => { let d = 0, za = null, qual = null; for (let i = 0; i <= 120; i++) { pose(acao(i / 120)); const E = J.tE.localToWorld(new THREE.Vector3(0, -.12, .05)), D = J.tD.localToWorld(new THREE.Vector3(0, -.12, .05)), n = E.y < D.y ? "E" : "D", z = raiz.worldToLocal(n === "E" ? E : D).z; if (n === qual) d += max(0, za - z); za = z; qual = n; } return d; };
  pose(); return { raiz, corpo, cabeca: cab, maoE: J.mE, maoD: J.mD, peE: J.tE, peD: J.tD, pose, passo };
}
