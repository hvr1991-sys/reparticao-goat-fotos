// Vinheta GOAT v8 (9:16, 6 s): o logo e o bode são peças 3D e uma câmera de verdade voa por elas.
// Só 3 planos contínuos (bode, escudo, logo). Tudo é função do quadro do vídeo: quadro(q) desenha o quadro q (30 qps). Uma batida = 12 quadros (150 BPM).
import * as THREE from "three";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
THREE.ColorManagement.enabled = false;
const F = window.F, Y = 0xffd318, K = 0x0b0b0b, W = 0xf1f0ec, TOTAL = 180, OBT = .55, LW = 1080, LH = 1920, ESC = +(location.hash.slice(1) || 1), PW = Math.round(LW * ESC), PH = Math.round(LH * ESC);
// fatias de tempo por quadro (borrão de movimento + suavização de borda): mais onde tudo voa
const fatias = (q) => q < 130 ? 32 : 16;
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), p = (f, a, b) => lim((f - a) / (b - a));
const E = { sen: (x) => .5 - Math.cos(Math.PI * x) / 2, l: (x) => x, o: (x) => 1 - (1 - x) ** 4, i: (x) => x ** 3, io: (x) => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, xo: (x) => x >= 1 ? 1 : 1 - 2 ** (-10 * x), xi: (x) => x <= 0 ? 0 : 2 ** (10 * x - 10) };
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

// câmera: olha para (x, y, z), a "d" de distância; guina, sobe e tomba em graus.
// curva suave que passa por todas as chaves sem parar em nenhuma (Hermite); a distância anda em escala logarítmica, para o zoom ter velocidade constante aos olhos
function cv(f, ks) {
  const v = (i, j) => j === 3 ? Math.log(ks[i][1][3]) : ks[i][1][j], n = ks.length - 1; if (f >= ks[n][0]) return ks[n][1]; let i = 0; while (i < n - 1 && f >= ks[i + 1][0]) i++;
  const inc = (k, j) => { if (k === n) return 0; if (k === 0) return (v(1, j) - v(0, j)) / (ks[1][0] - ks[0][0]); const e = (v(k, j) - v(k - 1, j)) / (ks[k][0] - ks[k - 1][0]), d = (v(k + 1, j) - v(k, j)) / (ks[k + 1][0] - ks[k][0]); return e * d <= 0 ? 0 : 2 * e * d / (e + d); };
  const h = ks[i + 1][0] - ks[i][0], u = lim((f - ks[i][0]) / h), u2 = u * u, u3 = u2 * u;
  return ks[0][1].map((_, j) => { const r = (2 * u3 - 3 * u2 + 1) * v(i, j) + (u3 - 2 * u2 + u) * h * inc(i, j) + (3 * u2 - 2 * u3) * v(i + 1, j) + (u3 - u2) * h * inc(i + 1, j); return j === 3 ? Math.exp(r) : r; });
}
const TR = [[0, 22], [48, 70], [120, 90], [144, 14]];   // tremor: [quadro do vídeo, força px]
const SOCO = [[48, 12], [120, 15]];   // a lente abre na pancada e fecha: [quadro, graus]
let QV = 0;
function camera(f, [x, y, z, d, g = 0, s = 0, t = 0], jx, jy) {
  const G = Math.PI / 180, a = g * G, b = s * G, dir = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b));
  cam.position.set(x, y, z).addScaledVector(dir, d); cam.up.set(0, 1, 0); cam.lookAt(x, y, z);
  let sx = 0, sy = 0, sr = 0; for (const [q, v] of TR) if (QV >= q && QV < q + 18) { const u = QV - q, k = v * Math.exp(-u / 3.4); sx += k * Math.sin(u * 2.3 + q); sy += k * Math.cos(u * 2.9 + q * 2); sr += k * .0011 * Math.sin(u * 1.9 + q); }
  cam.fov = 50; for (const [q, v] of SOCO) if (QV >= q && QV < q + 20) cam.fov += v * Math.exp(-(QV - q) / 5); cam.rotateZ(t * G + sr); cam.setViewOffset(LW, LH, sx + jx / ESC, sy + jy / ESC, LW, LH);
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
function fileiras(f, a, b, c, d) { const k = E.o(p(f, a, a + 12)) * (1 - E.i(p(f, b - 8, b))); if (k <= 0) return; for (let i = 0; i < 4; i++) { mini(-330 + i * 92 - (1 - k) * 800, 480, 120, .8, c, d); mini(330 - i * 92 + (1 - k) * 800, -480, 120, .8, c, d); } }

function monta(f, jx = 0, jy = 0) {
  [cabeca, cabeca2, logo, escudo, ...minis, ...lascas, ...aneis, ...paredes].forEach((m) => { m.visible = false; }); nm = 0; logo.material[0].uniforms.luz.value = -9e3;
  let bg = Y, c; const furo = (m, x, y, r) => m.material.forEach((k) => k.uniforms.furo.value.set(x * ESC, y * ESC, r * ESC)); furo(cabeca, 0, 0, 1e5); furo(cabeca2, 0, 0, 1e5);
  if (f < 48) {                                                   // 1. amarelo: um voo só, do olho do bode até a cabeça inteira; o escudo vem chegando de trás da câmera
    pose(cabeca, 0, 0, 0); cabeca.pinta(K, W); pose(cabeca2, 0, 0, -3); cabeca2.pinta(W, W);
    furo(cabeca, -300, 2100, 2900 * E.o(p(f, -3, 11))); furo(cabeca2, -300, 2100, 2900 * E.o(p(f, -5, 8)));
    c = cv(f, [[0, [-110, 110, 0, 250, -46, 10, -22]], [18, [-10, 60, 0, 430, -20, 5, -8]], [36, [0, 0, 0, 1050, 14, -3, 2]], [48, [0, 0, 0, 1240, 6, 0, 0]]]);
    if (f >= 39) { const e = p(f, 39, 48) ** 2.2, b = 1 - e; pose(escudo, 0, 260 * b, 1300 * b + 60, 1, -35 * b, 110 * b, 22 * b); }
  } else if (f < 96) {                                            // 2. branco: o escudo crava, a câmera dá uma volta inteira de lado a lado e mergulha no preto dele
    bg = W; pose(escudo, 0, 0, 60, 1); fileiras(f, 52, 90, K, Y); explode(f, 48, 0, Y, K, 30, 1); onda(48, 0, [Y, K, Y]);
    c = cv(f, [[48, [0, 0, 60, 1080, 4, 0, 0]], [55, [0, 0, 60, 1480, -12, -4, -3]], [65, [0, 0, 60, 1430, -30, -7, -4]], [82, [0, 0, 60, 1300, 28, 7, 4]], [90, [EX * .7, EY * .7, 60, 560, 16, 4, 0]], [96, [EX, EY, 66, 14, 0, 0, -14]]]);
  } else {                                                        // 3. preto: rasante pelas letras amarelas, a câmera recua e o logo crava inteiro em 120; dali em diante só ele, com a câmera chegando devagar
    bg = K; pose(logo, 0, 0, 0, .92); logo.pinta(Y, 0x7a6100);
    if (f < 120) for (let i = 0; i < 16; i++) { const z = -900 + i * 131 + (f - 96) * 16, an = acaso(i) * 6.28; mini(Math.cos(an) * (640 + 260 * acaso(i + 5)), Math.sin(an) * (780 + 300 * acaso(i + 7)), z, 1.1, i % 3 ? W : Y, i % 3 ? 0x8d8a80 : 0x7a6100, i * 20 + f, f * 2.5); }
    c = f < 120 ? cv(f, [[96, [-300, -70, 0, 330, -50, 12, -12]], [110, [190, 40, 0, 470, -34, 7, 2]], [120, [0, 0, 0, 1640, 0, 0, 0]]])
      : cv(f, [[120, [0, 0, 0, 1640, 0, 0, 0]], [127, [0, 0, 0, 2020, 9, -3, 2]], [142, [0, 0, 0, 1960, 15, -5, 1]], [180, [0, 0, 0, 1840, 0, 0, 0]]]);
    estilhaca(f, 120, 0, Y, W); onda(120, 0, [Y, W, Y]); if (f >= 144) logo.material[0].uniforms.luz.value = -900 + 1900 * E.sen(p(f, 144, 164));
  }
  camera(f, c, jx, jy);
  const w = paredes[bg === W ? 1 : 0]; w.visible = true; if (f < 48) { w.position.set(975, 1495, -1500); w.scale.setScalar(1.3); } else { w.position.set(1162, 1722, -1500); w.scale.setScalar(1.55); }   // emendas do desenho espelhado ficam fora do quadro
  w.material.uniforms.a.value.set(bg); w.material.uniforms.b.value.set(PAR[bg]);
  R.setClearColor(bg, 1);
}
const EX = (window.MIOLO[0] - 289.5), EY = (279 - window.MIOLO[1]);
window.TOTAL = TOTAL;
window.quadro = (q, sub = fatias(q)) => {
  R.setRenderTarget(soma); R.setClearColor(0, 0); R.clear(); mSoma.color.setScalar(1 / sub);
  for (let i = 0; i < sub; i++) { QV = q + (i / sub) * OBT; monta(QV, (i * .7549 + .5) % 1 - .5, (i * .5698 + .5) % 1 - .5); R.setRenderTarget(alvo); R.clear(); R.render(cena, cam); R.setRenderTarget(soma); R.render(sSoma, oc); }
  R.setRenderTarget(null); R.setClearColor(0, 1); R.clear(); R.render(sFim, oc);
};
if (!navigator.webdriver) { const t0 = performance.now(); (function anda() { window.quadro(Math.floor((performance.now() - t0) / 1000 * 30) % TOTAL, 2); requestAnimationFrame(anda); })(); }
