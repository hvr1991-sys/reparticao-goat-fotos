// Exemplo: o atacante persegue uma bola que foge apavorada, chuta e comemora. 9:16, 7,4 s, 4 planos.
import * as THREE from "three"; import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { cria, acoes, mix, suave, trecho, junta } from "boneco3d";
export const W = 1080, H = 1920, FPS = 30, DUR = 7.4;
const { sin, cos, PI } = Math, rnd = ((s) => () => (s = (s * 16807) % 2147483647) / 2147483647)(77);

export function bola(r) { // gomos por Voronoi de 32 pontos: 12 pretos + 20 brancos
  const f = (1 + Math.sqrt(5)) / 2, P = [], n = (x, y, z) => { const l = Math.hypot(x, y, z); return [x / l, y / l, z / l]; };
  for (const a of [-1, 1]) for (const b of [-f, f]) P.push(n(0, a, b), n(a, b, 0), n(b, 0, a));
  for (const a of [-1, 1]) for (const b of [-1, 1]) { for (const c of [-1, 1]) P.push(n(a, b, c)); P.push(n(0, a / f, b * f), n(a / f, b * f, 0), n(a * f, 0, b / f)); }
  const cv = document.createElement("canvas"), w = (cv.width = 768), h = (cv.height = 384), x = cv.getContext("2d"), im = x.createImageData(w, h);
  for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k += 4) { const u = i / w * 2 * PI, v = j / h * PI, d = [-cos(u) * sin(v), cos(v), sin(u) * sin(v)]; let m1 = -2, m2 = -2, q = 0; P.forEach((p, n) => { const s = p[0] * d[0] + p[1] * d[1] + p[2] * d[2] + (n < 12 ? -.012 : 0); if (s > m1) { m2 = m1; m1 = s; q = n; } else if (s > m2) m2 = s; }); const c = m1 - m2 < .012 ? 120 : q < 12 ? 24 : 246; im.data.set([c, c, c, 255], k); }
  x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), new THREE.MeshStandardMaterial({ map: t, roughness: .38 }));
}

export async function prepara(canvas) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = .92;
  const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(35, W / H, .1, 260); S.fog = new THREE.Fog("#e8a06a", 40, 150); S.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .42;
  // céu de fim de tarde
  const ceu = document.createElement("canvas"); ceu.width = 4; ceu.height = 512; const g = ceu.getContext("2d"), gr = g.createLinearGradient(0, 0, 0, 512); [[0, "#123a86"], [.28, "#4a73c4"], [.42, "#f0a274"], [.5, "#ffd9a0"], [1, "#ffd9a0"]].forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(0, 0, 4, 512); const tc = new THREE.CanvasTexture(ceu); tc.colorSpace = THREE.SRGBColorSpace; S.add(new THREE.Mesh(new THREE.SphereGeometry(200, 32, 24), new THREE.MeshBasicMaterial({ map: tc, side: THREE.BackSide, fog: false })));
  const sol = new THREE.DirectionalLight("#ffe2b8", 3.4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 40 }); sol.shadow.radius = 5; sol.shadow.normalBias = .03; S.add(sol, sol.target);
  const contra = new THREE.DirectionalLight("#ff9a5a", 2.2); S.add(contra, contra.target); S.add(new THREE.HemisphereLight("#dbe6ff", "#6f9a50", 1.15));
  // gramado listrado com linhas
  const gv = document.createElement("canvas"); gv.width = gv.height = 1024; const q = gv.getContext("2d"); for (let i = 0; i < 2; i++) { q.fillStyle = i ? "#3f9a35" : "#2f8429"; q.fillRect(0, i * 512, 1024, 512); } for (let i = 0; i < 42000; i++) { q.fillStyle = `rgba(${rnd() < .5 ? "10,50,10" : "170,220,100"},${.1 + rnd() * .16})`; q.fillRect(rnd() * 1024, rnd() * 1024, 2, 5 + rnd() * 9); }
  const tg = new THREE.CanvasTexture(gv); tg.colorSpace = THREE.SRGBColorSpace; tg.wrapS = tg.wrapT = THREE.RepeatWrapping; tg.repeat.set(24, 24); tg.anisotropy = 8; const chao = new THREE.Mesh(new THREE.PlaneGeometry(192, 192), new THREE.MeshStandardMaterial({ map: tg, roughness: .95 })); chao.rotation.x = -PI / 2; chao.receiveShadow = true; S.add(chao);
  const branco = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: .6 }), linha = (x, z, l, c) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(l, c), branco); m.rotation.x = -PI / 2; m.position.set(x, .012, z); m.receiveShadow = true; S.add(m); };
  linha(0, 40, 70, .14); linha(0, 29, 26, .14); linha(-13, 34.5, .14, 11); linha(13, 34.5, .14, 11); linha(-35, 0, .14, 80); linha(35, 0, .14, 80);
  const pau = (x, y, l, d) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, l, 16), branco); m.position.set(x, y, 40); if (d) m.rotation.z = PI / 2; m.castShadow = true; S.add(m); }; pau(-4.6, 1.7, 3.4); pau(4.6, 1.7, 3.4); pau(0, 3.4, 9.3, 1);
  const rl = []; for (let i = 0; i <= 30; i++) { const x = -4.6 + i * 9.2 / 30; rl.push(x, 3.4, 40, x, 0, 42.4); } for (let i = 0; i <= 12; i++) { const k = i / 12; rl.push(-4.6, 3.4 * (1 - k), 40 + 2.4 * k, 4.6, 3.4 * (1 - k), 40 + 2.4 * k); } const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(rl, 3)); S.add(new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: "#ffffff", transparent: true, opacity: .55 })));
  // arquibancada: degraus + torcida (instâncias que pulam)
  const deg = new THREE.MeshStandardMaterial({ color: "#8a4e4a", roughness: .9 }), NT = 5200, tor = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.26, .42, 3, 8), new THREE.MeshStandardMaterial({ roughness: .85 }), NT), cab = new THREE.InstancedMesh(new THREE.SphereGeometry(.2, 8, 6), new THREE.MeshStandardMaterial({ roughness: .7 }), NT), lug = [], cor = new THREE.Color();
  for (let d = 0; d < 13; d++) { const r = 50 + d * 1.5, y = 1.4 + d * .85; const m = new THREE.Mesh(new THREE.CylinderGeometry(r + .8, r + .8, .85, 96, 1, true), deg); m.material.side = THREE.DoubleSide; m.position.y = y - .4; m.scale.z = 1.05; S.add(m); for (let i = 0; i < NT / 13; i++) { const a = (i + rnd() * .5) / (NT / 13) * 2 * PI; lug.push([r * cos(a), y + .5, r * 1.05 * sin(a), rnd() * 6, .3 + rnd()]); } }
  lug.forEach((_, i) => { tor.setColorAt(i, cor.set(["#f4c51c", "#1c49c9", "#ffffff", "#d8433a", "#f4c51c", "#22a06b"][Math.floor(rnd() * 6)])); cab.setColorAt(i, cor.set(["#8d5a3a", "#c98d63", "#e7b48c", "#5b3825"][Math.floor(rnd() * 4)])); }); S.add(tor, cab); tor.frustumCulled = cab.frustumCulled = false;
  const tel = new THREE.Mesh(new THREE.TorusGeometry(72, 2.2, 8, 96), new THREE.MeshStandardMaterial({ color: "#f3ead9", roughness: .7 })); tel.rotation.x = PI / 2; tel.position.y = 19; S.add(tel); const ref = new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 3.6, 2.8) }); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(3.4, .9, .5), ref), a = i / 40 * 2 * PI; m.position.set(69.5 * cos(a), 17.6, 69.5 * sin(a)); m.lookAt(0, 6, 0); S.add(m); }
  // confete
  const NC = 420, conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(.09, .15), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .5 }), NC), cd = [...Array(NC)].map((_, i) => { conf.setColorAt(i, cor.set(["#f4c51c", "#1c49c9", "#ffffff", "#ff5a4a"][i % 4])); return [rnd() * 9 - 4.5, rnd() * 7, rnd() * 7 - 4, rnd() * 6, rnd() * 2 + 1]; }); conf.frustumCulled = false; S.add(conf);

  const heroi = cria(S, { numero: 10 }), RB = .62, bo = cria(S, { membro: "#23242c", chuteira: "#ff4b3a", cabelo: "#1a1a1a", pele: "#efefef", olho: "#1668c9", objeto: { malha: bola(RB), largura: RB * 2, altura: RB * 2, sup: (x, y) => Math.sqrt(Math.max(0, RB * RB - x * x - y * y)), rosto: .95 } });
  const cH = heroi.passo(acoes.correr), cB = bo.passo(acoes.apavorado), VEL = 6.2, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), U = new THREE.Vector3(1, 1, 1);
  const olha = (px, py, pz, ax, ay, az, fov, rola = 0) => { cam.position.set(px, py, pz); cam.fov = fov; cam.up.set(sin(rola), cos(rola), 0); cam.lookAt(ax, ay, az); cam.updateProjectionMatrix(); };
  return (t) => {
    const festa = t > 4.5 ? 1 : .35, mao = (f) => sin(t * f) * .02 + sin(t * f * 1.7) * .013;
    lug.forEach(([x, y, z, f, v], i) => { const p = festa * .55 * Math.max(0, sin(t * (6 + v * 3) + f)); M.makeTranslation(x, y + p, z); tor.setMatrixAt(i, M); M.makeTranslation(x, y + p + .62, z); cab.setMatrixAt(i, M); }); tor.instanceMatrix.needsUpdate = cab.instanceMatrix.needsUpdate = true; conf.visible = t > 4.5;
    const corre = (ini) => { const z = ini + VEL * t; heroi.raiz.position.set(t < 2.2 ? -.78 : 0, 0, z); heroi.pose({ ...acoes.correr((VEL * t / cH) % 1), olhaY: -.35, olhaX: t < 2.2 ? .5 : 0, vira: t < 2.2 ? 10 : 0 }); return z; }, foge = (z, x = .15) => { bo.raiz.position.set(x, 0, z); bo.pose({ ...acoes.apavorado((VEL * t / cB) % 1), olhaX: sin(t * 9) * .7 }); };
    heroi.raiz.visible = bo.raiz.visible = true; heroi.raiz.rotation.y = bo.raiz.rotation.y = 0; let foco = 0;
    if (t < 2.2) { // 1: perseguição de frente, câmera recua com eles
      const z = corre(-22), aperto = mix(3.4, 2.1, suave(t / 2.2)); foge(z + aperto, .5); foco = z; olha(.12 + mao(5), 1.15 + mao(4), z + aperto + 5.6, .02, 1.4, z, 37, .035);
    } else if (t < 3.5) { // 2: de lado, colado na bola apavorada
      const z = corre(-22); foge(z + 1.7, .1); foco = z + 1; olha(4.4, 1.1 + mao(5), z + 6.6, .1, 1.35, z + .95, 34, -.04);
    } else if (t < 4.6) { // 3: chute visto de baixo, a bola explode para a câmera
      const k = trecho(t, 3.5, 4.75), hit = 3.5 + 1.25 * .47, u = t - hit; heroi.raiz.position.set(0, 0, 24); heroi.pose(acoes.chutar(k)); foco = 25;
      if (u < 0) { bo.raiz.position.set(-.16, 0, 24.95); bo.raiz.rotation.y = -.5; bo.pose({ ...acoes.apavorado(.12), voo: 0, coxaE: 0, coxaD: 0, joelhoE: 8, joelhoD: 8, rola: sin(t * 50) * 2 }); } else { bo.raiz.position.set(-.16 - u * 6.2, u * 1.1, 24.95 + u * 9); bo.raiz.visible = u < .5; bo.pose({ ...acoes.apavorado(u * 2 % 1), voo: 0, estica: 1 - .3 * Math.exp(-u * 14), rola: -u * 260 }); }
      const tr = u > 0 ? .16 * Math.exp(-u * 7) * sin(u * 70) : 0; olha(-3.5 + tr, .62 + Math.abs(tr), 29.2, -.05, 1.5 + tr, 24.6, 39, .05);
    } else { // 4: comemoração com confete, câmera gira e sobe
      const k = trecho(t, 4.6, DUR), a = mix(-.55, .4, suave(k)); heroi.raiz.position.set(0, 0, 24); heroi.pose(acoes.comemorar(t - 4.6)); heroi.raiz.position.x = -.35; bo.raiz.position.set(.95, 0, 24.9); bo.raiz.rotation.y = -.35; bo.pose({ ...acoes.parado(t), coxaE: 82, coxaD: 82, joelhoE: 4, joelhoD: 4, y: -.14, ombroE: 10, ombroD: 10, sorriso: -.9, sobe: .7, pisca: .35, olhaX: -.8, olhaY: .4, bracoE: 20, bracoD: 20 }); foco = 24;
      cd.forEach(([x, y, z, f, v], i) => { const yy = ((y - (t - 4.6) * v * 1.1) % 7 + 7) % 7; E.set(t * v * 3 + f, f, t * v * 2); M.compose(V.set(x + .3 * sin(t * v + f), yy, 24 + z), Q.setFromEuler(E), U); conf.setMatrixAt(i, M); }); conf.instanceMatrix.needsUpdate = true;
      olha(6.6 * sin(a), mix(.7, 1.9, k), 24 + 6.6 * cos(a), .3, 1.6, 24, 40);
    }
    sol.position.set(5, 9, foco + 7); sol.target.position.set(0, 0, foco); contra.position.set(-6, 5, foco - 8); contra.target.position.set(0, 1, foco); R.render(S, cam);
  };
}
