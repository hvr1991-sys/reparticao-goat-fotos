// Vinheta GOAT v7 (9:16, 6 s): o logo e o bode são peças 3D e uma câmera de verdade voa por elas.
// Tudo é função do quadro: quadro(q) desenha o quadro q (30 qps). Compasso: uma batida = 12 quadros (150 BPM). As cenas contam num tempo próprio (f) e tempo() converte o quadro do vídeo para ele.
import * as THREE from "three";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
THREE.ColorManagement.enabled = false;
const F = window.F, Y = 0xffd318, K = 0x0b0b0b, W = 0xf1f0ec, TOTAL = 180, OBT = .55, LW = 1080, LH = 1920, ESC = +(location.hash.slice(1) || 1), PW = Math.round(LW * ESC), PH = Math.round(LH * ESC);
// fatias de tempo por quadro (borrão de movimento + suavização de borda): mais onde tudo voa
const fatias = (q) => q < 146 ? 32 : 16;
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), p = (f, a, b) => lim((f - a) / (b - a));
const E = { l: (x) => x, o: (x) => 1 - (1 - x) ** 4, i: (x) => x ** 3, io: (x) => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, xo: (x) => x >= 1 ? 1 : 1 - 2 ** (-10 * x), xi: (x) => x <= 0 ? 0 : 2 ** (10 * x - 10) };
const entre = (f, a, b) => f >= a && f < b;

const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
R.outputColorSpace = THREE.LinearSRGBColorSpace; R.setSize(PW, PH, false); document.body.appendChild(R.domElement); R.autoClear = false;
const cena = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, LW / LH, 2, 9000);
const alvo = new THREE.WebGLRenderTarget(PW, PH), soma = new THREE.WebGLRenderTarget(PW, PH, { type: THREE.HalfFloatType, depthBuffer: false });
const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), tela = (m) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return s; };
const mSoma = new THREE.MeshBasicMaterial({ map: alvo.texture, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true });
const sSoma = tela(mSoma), sFim = tela(new THREE.MeshBasicMaterial({ map: soma.texture, depthTest: false }));

// cor chapada; "furo" = círculo na tela (x, y, raio em px) dentro do qual a peça aparece (varredura curva da abertura)
const cor = (c) => new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color(c) }, furo: { value: new THREE.Vector3(0, 0, 1e5) }, luz: { value: -9e3 }, cl: { value: new THREE.Color(W) } }, side: THREE.DoubleSide,
  vertexShader: "varying vec2 o;void main(){o=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
  fragmentShader: "varying vec2 o;uniform vec3 c,furo,cl;uniform float luz;void main(){if(distance(gl_FragCoord.xy,furo.xy)>furo.z)discard;gl_FragColor=vec4(mix(c,cl,step(abs(o.x+o.y*.45-luz),62.)),1.);}" });
const L = new SVGLoader(), formas = (d) => L.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path fill-rule="evenodd" d="${d}"/></svg>`).paths.flatMap((q) => SVGLoader.createShapes(q));
function peca(d, cx, cy, prof, seg = 4) {                       // letra/forma com espessura: frente e lado com cores próprias
  const g = new THREE.ExtrudeGeometry(formas(d), { depth: prof, bevelEnabled: false, curveSegments: seg }); g.translate(-cx, -cy, -prof); g.rotateX(Math.PI);
  g.translate(0, 0, -prof); const m = new THREE.Mesh(g, [cor(K), cor(W)]); m.pinta = (a, b) => { m.material[0].uniforms.c.value.set(a); m.material[1].uniforms.c.value.set(b); }; cena.add(m); return m;
}
const cabeca = peca(F.cabeca, 247, 278, 46), cabeca2 = peca(F.cabeca, 247, 278, 46), logo = peca(F.logo, 455.5, 277, 70);
const escudo = new THREE.Group(); cena.add(escudo);
{ const lado = new THREE.Mesh(new THREE.ExtrudeGeometry(formas(F.escudo[0][1]), { depth: 60, bevelEnabled: false, curveSegments: 4 }), [cor(W), cor(0xb98f00)]); lado.geometry.translate(-289.5, -279, 0); lado.geometry.rotateX(Math.PI); escudo.add(lado);
  F.escudo.forEach(([c, d], i) => { const g = new THREE.ShapeGeometry(formas(d), 4); g.translate(-289.5, -279, 0); g.rotateX(Math.PI); g.translate(0, 0, 1 + i * 1.2); escudo.add(new THREE.Mesh(g, cor(c))); }); }
const ICO = "M0 0H70V38C70 62 54 78 35 88C16 78 0 62 0 38Z", minis = [...Array(64)].map(() => { const m = peca(ICO, 35, 44, 16, 5); return m; });

// parede de curvas de nível, longe no fundo: é ela que entrega o movimento da câmera
const paredes = F.topo.map(([a, b]) => { const c = document.createElement("canvas"); c.width = 1500; c.height = 2300; const x = c.getContext("2d"); x.fillStyle = "#000"; x.fillRect(0, 0, 1500, 2300); x.strokeStyle = "#fff";
  x.globalAlpha = .55; x.lineWidth = 2.4; x.stroke(new Path2D(a)); x.globalAlpha = 1; x.lineWidth = 4.5; x.stroke(new Path2D(b));
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.repeat.set(6, 6); t.anisotropy = 2;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(9000, 13800), new THREE.ShaderMaterial({ uniforms: { t: { value: t }, a: { value: new THREE.Color() }, b: { value: new THREE.Color() } }, depthWrite: false,
    vertexShader: "varying vec2 u;void main(){u=uv*6.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "varying vec2 u;uniform sampler2D t;uniform vec3 a,b;void main(){gl_FragColor=vec4(mix(a,b,texture2D(t,u).r),1.);}" }));
  m.renderOrder = -1; cena.add(m); return m; });
const PAR = { [Y]: 0xc99c00, [K]: 0x5c4b0c, [W]: 0xc9c6bb };

// câmera: olha para (x, y, z), a "d" de distância; guina, sobe e tomba em graus
const cv = (f, ks) => { let i = ks.length - 1; while (i > 0 && f < ks[i][0]) i--; if (i === ks.length - 1) return ks[i][1]; const [a, va] = ks[i], [b, vb, e = "io"] = ks[i + 1], k = E[e](p(f, a, b)); return va.map((v, j) => v + (vb[j] - v) * k); };
const TR = [[0, 34], [12, 30], [15, 24], [18, 24], [21, 24], [24, 80], [33, 38], [42, 42], [48, 50], [60, 64], [72, 48], [75, 26], [78, 26], [81, 26], [84, 44], [96, 100], [108, 40], [120, 105], [132, 46], [138, 46], [144, 120]];   // tremor: [quadro do vídeo, força px]
const SOCO = [[24, 15], [33, 7], [42, 7], [60, 10], [84, 8], [96, 17], [120, 18], [132, 9], [138, 9], [144, 20]];   // a lente abre na pancada e fecha: [quadro, graus]
let QV = 0;
function camera(f, [x, y, z, d, g = 0, s = 0, t = 0], jx, jy) {
  const G = Math.PI / 180, a = g * G, b = s * G, dir = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b));
  cam.position.set(x, y, z).addScaledVector(dir, d); cam.up.set(0, 1, 0); cam.lookAt(x, y, z);
  let sx = 0, sy = 0, sr = 0; for (const [q, v] of TR) if (QV >= q && QV < q + 18) { const u = QV - q, k = v * Math.exp(-u / 3.4); sx += k * Math.sin(u * 2.3 + q); sy += k * Math.cos(u * 2.9 + q * 2); sr += k * .0011 * Math.sin(u * 1.9 + q); }
  cam.fov = 50; for (const [q, v] of SOCO) if (QV >= q && QV < q + 20) cam.fov += v * Math.exp(-(QV - q) / 3); cam.rotateZ(t * G + sr); cam.setViewOffset(LW, LH, sx + jx / ESC, sy + jy / ESC, LW, LH);
}
const pose = (m, x, y, z, s = 1, gx = 0, gy = 0, gz = 0) => { m.visible = true; m.position.set(x, y, z); m.scale.setScalar(s); m.rotation.set(gx * Math.PI / 180, gy * Math.PI / 180, gz * Math.PI / 180); };
const acaso = (i) => { const v = Math.sin(i * 127.1 + 3.7) * 43758.5453; return v - Math.floor(v); };
let nm = 0;
const mini = (x, y, z, s, a, b, gz = 0, gy = 0) => { const m = minis[nm++]; if (!m) return; pose(m, x, y, z, s, 0, gy, gz); m.pinta(a, b); };
// estilhaços: escudinhos que explodem do ponto do impacto em direção à câmera
function explode(f, f0, y, a, b, n = 24, v = 1) { const u = f - f0; if (u < 0 || u > 26) return; for (let i = 0; i < n; i++) { const an = i / n * 6.283 + acaso(i) * .5, r = 150 + (1 - Math.exp(-u / 7)) * (700 + 800 * acaso(i + 40)) * v; mini(Math.cos(an) * r, y + Math.sin(an) * r * 1.25, -80 + u * 22 * acaso(i + 80), (.7 + acaso(i + 9)) * (1 - p(u, 16, 26)), a, b, u * (acaso(i) - .5) * 40, u * 16); } }
// lascas lisas (sem forma de escudo) para o impacto do logo final: a última tela é só o logo
const lascas = [...Array(26)].map((_, i) => peca(i % 2 ? "M0 0L70 14L22 60Z" : "M0 12L84 0L70 26L8 34Z", 35, 25, 14, 1));
function estilhaca(f, f0, y, a, b) { const u = f - f0; if (u < 0 || u > 22) return; lascas.forEach((m, i) => { const an = i / 26 * 6.283 + acaso(i) * .5, r = 200 + (1 - Math.exp(-u / 6)) * (800 + 800 * acaso(i + 40)); pose(m, Math.cos(an) * r, y + Math.sin(an) * r * 1.25, -80 + u * 22 * acaso(i + 80), (.8 + acaso(i + 9)) * (1 - p(u, 12, 22)) + .001, 0, u * 16, u * (acaso(i) - .5) * 40); i % 3 ? m.pinta(a, b) : m.pinta(b, a); }); }
// ondas de choque: anéis que abrem do ponto do impacto
const aneis = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 96), cor(K)); cena.add(m); return m; });
function onda(q0, y, cores) { const u = QV - q0; if (u < 0 || u > 14) return; cores.forEach((k, i) => { const e = E.o(p(u, i * 1.5, 12 + i)), m = aneis[i]; if (e <= 0 || e >= 1) return; m.visible = true; m.position.set(0, y, -330 - i * 5); m.scale.setScalar(200 + 2300 * e); m.material.uniforms.c.value.set(k); }); }
// fileiras de escudinhos da referência, agora em planos de profundidade diferentes
function fileiras(f, a, b, c, d) { const k = E.o(p(f, a, a + 12)) * (1 - E.i(p(f, b - 8, b))); if (k <= 0) return; for (let i = 0; i < 4; i++) { mini(-640 + i * 125 - (1 - k) * 700, 600, 190, 1.15, c, d); mini(640 - i * 125 + (1 - k) * 700, -600, 190, 1.15, c, d); } }

function monta(f, jx = 0, jy = 0) {
  [cabeca, cabeca2, logo, escudo, ...minis, ...lascas, ...aneis, ...paredes].forEach((m) => { m.visible = false; }); nm = 0; logo.material[0].uniforms.luz.value = -9e3;
  let bg = Y, c; const furo = (m, x, y, r) => m.material.forEach((k) => k.uniforms.furo.value.set(x * ESC, y * ESC, r * ESC)); furo(cabeca, 0, 0, 1e5); furo(cabeca2, 0, 0, 1e5);
  if (f < 28) {                                                   // 1. voo rasante pelo chifre e pelo olho do bode, revelado pela varredura curva
    pose(cabeca, 0, 0, 0); cabeca.pinta(K, W); pose(cabeca2, 0, 0, -3); cabeca2.pinta(W, W);
    furo(cabeca, -300, 2100, 2900 * E.o(p(f, -2.5, 7))); furo(cabeca2, -300, 2100, 2900 * E.o(p(f, -4, 4.5)));
    c = cv(f, [[0, [-120, 120, 0, 210, -48, 10, -26]], [14, [-20, 30, 0, 380, 6, 2, 2], "l"], [28, [70, -10, 0, 560, 44, -8, 14], "i"]]);
  } else if (f < 42) {                                            // 2. rajada de ângulos, um por semicolcheia da trilha (3,5 quadros), sempre com a câmera andando; o logo vem voando por cima
    const T = [[28, 31.5, -130, 60, 420, -46, -14, -14, W], [31.5, 35, 60, -60, 620, 34, 22, 10, Y], [35, 38.5, 0, 20, 900, -34, 8, -8, W], [38.5, 42, 0, 0, 1350, 0, 0, 0, Y]];
    const q = T.find((v) => f < v[1]) || T[3], u = p(f, q[0], q[1]); bg = q[8]; pose(cabeca, 0, 0, 0); cabeca.pinta(bg === W ? K : K, bg === W ? Y : W);
    c = [q[2], q[3], 0, q[4] * (1.12 - .2 * u), q[5] * (1 - .35 * u), q[6], q[7] * (1 - .5 * u)];
    if (f >= 36) { const e = E.i(p(f, 36, 42)); pose(logo, 0, -900 * (1 - e), 1500 * (1 - e), .92, 70 * (1 - e), -60 * (1 - e), 25 * (1 - e)); logo.pinta(K, W); }
  } else if (f < 84) {                                            // 3. o logo crava; a câmera dá a volta nele e mergulha no preto da letra
    pose(logo, 0, 0, 0, .92); logo.pinta(K, W);
    const b = E.o(p(f, 44, 52)); pose(cabeca, 0, 20, -420 - 500 * (1 - b), 2.25 * b + .01, 0, 0, 0); cabeca.pinta(W, 0xd9a900); if (f < 44 || entre(f, 45, 46)) cabeca.visible = false;
    fileiras(f, 46, 80, K, W); explode(f, 42, 0, K, W, 34, 1.1); onda(24, 0, [W, K, W]);
    c = cv(f, [[42, [0, 0, 0, 1750, 0, 0, 0]], [46, [0, 0, 0, 2060, -10, -4, -3], "o"], [56, [0, 0, 0, 1980, -34, 10, -6]], [59, [0, 0, 0, 1830, -24, 6, 2], "o"], [70, [0, 0, 0, 1900, 34, -10, 6]], [73, [40, 10, 0, 1700, 24, -6, -3], "o"], [82.8, [PX, PY, 0, 14, 0, 0, -38], "xi"]]);
  } else if (f < 112) {                                           // 4. dentro do preto: rasante pelas letras amarelas, chicote para a frente e um escudo engole a tela
    bg = K; pose(logo, 0, 0, 0, .92); logo.pinta(Y, 0x7a6100);
    for (let i = 0; i < 22; i++) { const z = -700 + ((i * 131 + (f - 84) * 42) % 2300), an = acaso(i) * 6.28; mini(Math.cos(an) * (620 + 260 * acaso(i + 5)), Math.sin(an) * (780 + 300 * acaso(i + 7)), z, 1.1, i % 3 ? W : Y, i % 3 ? 0x8d8a80 : 0x7a6100, i * 20 + f * 2, f * 5); }
    c = cv(f, [[84, [-330, -60, 0, 260, -66, 14, -14]], [97, [330, 120, 0, 330, -58, 10, 10], "l"], [101, [0, 0, 0, 1880, 14, 4, 4], "xo"], [112, [0, 0, 0, 1680, 2, 0, -3], "l"]]);
    if (f >= 103) { const m = minis[63], e = E.i(p(f, 103, 111)); pose(m, 0, -500 * (1 - e), 100 + 1480 * e, 1.4 + 7 * e, 0, 0, 200 * (1 - e)); m.pinta(W, W); }
  } else if (f < 140) {                                           // 5. mundo claro: segunda rajada e a câmera arranca para trás girando
    bg = W; fileiras(f, 111, 138, K, Y); pose(cabeca, 0, 0, 0); cabeca.pinta(K, Y);
    if (f < 126) { const T = [[112, 115.5, -110, 90, 230, 40, 8, 20], [115.5, 119, 120, 20, 330, -44, -10, -18], [119, 122.5, 0, 170, 520, 20, 34, 8], [122.5, 126, 0, -120, 620, -26, -30, -8]], q = T.find((v) => f < v[1]) || T[3], u = p(f, q[0], q[1]);
      c = [q[2] + 40 * u, q[3], 0, q[4] * (1.15 - .25 * u), q[5] * (1 - .4 * u), q[6] * (1 - .4 * u), q[7] * (1 - .5 * u)]; }
    else c = cv(f, [[126, [0, 0, 0, 380, 30, 10, -70]], [140, [0, 0, 0, 1150, 0, 0, 0], "o"]]);
    if (f >= 132) { const e = E.i(p(f, 132, 140)); pose(escudo, 0, 300 * (1 - e), 1300 * (1 - e) + 90 * e, .62, -40 * (1 - e), 150 * (1 - e), 30 * (1 - e)); escudo.visible = f >= 133; }
  } else {                                                        // 6. escudo crava e é arremessado para fora por cima da câmera; o logo entra voando e crava sozinho no centro; empurrões no compasso até travar
    bg = W; const ab = E.o(p(f, 140, 147)); 
    if (f < 160.9) { const s = p(f, 154, 160.9) ** 2.2; pose(escudo, -500 * s, 1500 * s, 90 + 900 * s, .62 + .3 * E.io(p(f, 140, 154)), -50 * s, -70 * s, 60 * s); }
    if (f < 150.5) { pose(cabeca, 0, 0, -60 * ab); cabeca.pinta(K, Y); }
    if (f < 160.9) explode(f, 140, 0, Y, K, 40, 1); onda(96, 0, [Y, K, Y]);
    if (f >= 154) { const e = p(f, 154, 161) ** 1.7, b = 1 - e; pose(logo, 900 * b, -60 - 700 * b, 90 + 1100 * b, .88, -30 * b, -75 * b, -20 * b); logo.pinta(K, Y); }
    if (QV >= 120) { bg = QV < 132 ? Y : QV < 144 ? W : K; bg === K ? logo.pinta(Y, 0x8a6f00) : logo.pinta(K, bg === Y ? W : Y); }
    estilhaca(f, 161, -60, K, W); if (QV >= 144) { estilhaca(161 + (QV - 144) * .75, 161, -60, Y, W); logo.material[0].uniforms.luz.value = -900 + 1900 * p(QV, 149, 163); }
    onda(120, -60, [K, W, K]); onda(144, -60, [Y, W, Y]);
    c = cv(f, [[140, [0, 0, 0, 960, 0, 0, 0]], [145, [0, 0, 0, 1230, 12, -8, 5], "o"], [150.5, [0, 0, 0, 1330, 26, -12, 3]], [161, [0, -60, 0, 2010, -22, 12, -4], "io"], [165, [0, -60, 0, 2180, -26, 9, 2], "o"], [175, [0, -60, 0, 2140, -16, 6, 1]], [178, [0, -60, 0, 1960, -8, 2, -2], "o"],
      [189, [0, -60, 0, 2080, 24, -8, 0]], [192, [0, -60, 0, 1940, 19, -5, 2], "o"], [203, [0, -60, 0, 2100, -14, 6, 0]], [208, [0, -60, 0, 2000, -9, 3, -1], "o"], [245, [0, -60, 0, 1830, 0, 0, 0], "io"]]);
  }
  camera(f, c, jx, jy);
  const w = paredes[bg === W ? 1 : 0]; w.visible = true; if (f < 140) { w.position.set(975, 1495, -1500); w.scale.setScalar(1.3); } else { w.position.set(1162, 1722, -1500); w.scale.setScalar(1.55); }   // emendas do desenho espelhado ficam fora do quadro
  w.material.uniforms.a.value.set(bg); w.material.uniforms.b.value.set(PAR[bg]);
  R.setClearColor(bg, 1);
}
const PX = (window.MIOLO[0] - 455.5) * 1.02, PY = (277 - window.MIOLO[1]) * .92;
window.TOTAL = TOTAL;
// quadro do vídeo -> tempo da cena: cada par cai numa batida (12) ou semicolcheia (3) da trilha; 24/33/42/48 é o 3-3-2 do trap
const MAPA = [[0, 0], [12, 28], [24, 42], [33, 56], [42, 70], [48, 84], [60, 98], [72, 112], [84, 126], [96, 140], [108, 154], [120, 161], [132, 175], [138, 189], [144, 203], [180, 245]];
const tempo = (q) => { let i = 0; while (i < MAPA.length - 2 && q >= MAPA[i + 1][0]) i++; const [a, x] = MAPA[i], [b, y] = MAPA[i + 1]; return x + (y - x) * (q - a) / (b - a); };
window.quadro = (q, sub = fatias(q)) => {
  R.setRenderTarget(soma); R.setClearColor(0, 0); R.clear(); mSoma.color.setScalar(1 / sub);
  for (let i = 0; i < sub; i++) { QV = q + (i / sub) * OBT; monta(tempo(QV), (i * .7549 + .5) % 1 - .5, (i * .5698 + .5) % 1 - .5); R.setRenderTarget(alvo); R.clear(); R.render(cena, cam); R.setRenderTarget(soma); R.render(sSoma, oc); }
  R.setRenderTarget(null); R.setClearColor(0, 1); R.clear(); R.render(sFim, oc);
};
if (!navigator.webdriver) { const t0 = performance.now(); (function anda() { window.quadro(Math.floor((performance.now() - t0) / 1000 * 30) % TOTAL, 2); requestAnimationFrame(anda); })(); }
