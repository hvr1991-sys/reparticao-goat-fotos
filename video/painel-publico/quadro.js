// Enquadramento de vídeo horizontal (16:9) no Reel (9:16): uma janela vertical anda pelo quadro seguindo pontos
// (keyframes) em segundos do vídeo original. Pontos manuais: arrastar a prévia. Automático: rostos e/ou bola,
// detectados aqui no navegador (MediaPipe) e já convertidos em pontos editáveis. video/tools/rapido.py aplica igual.
const QD = (() => {
  const v = $("#pvVid"), prev = $("#prev"), lane = $("#tlQuadro");
  let kf = []; // [[t, x, modo]]: x = centro da janela (0–1 da largura); modo de chegar ao ponto: "s" suave, "l" linear, "c" corte seco
  let sel = -1, arrasto = null, arrastou = false, guardado = null, conv = null, grav = null, mirando = false;

  const horizontal = () => v.videoWidth > v.videoHeight;
  const ativo = () => !!TL.dur() && horizontal() && fmt() === "9:16"; // no 16:9 o vídeo deitado já cabe inteiro
  // mesma conta do rapido.py (quadro_x)
  const xEm = (t) => {
    if (!kf.length) return 0.5;
    if (t <= kf[0][0]) return kf[0][1];
    for (let i = 1; i < kf.length; i++) {
      const [ta, xa] = kf[i - 1], [tb, xb, modo] = kf[i];
      if (t < tb) { if (modo === "c") return xa; const u = (t - ta) / Math.max(tb - ta, 1e-6); return xa + (xb - xa) * (modo === "l" ? u : u * u * (3 - 2 * u)); }
    }
    return kf[kf.length - 1][1];
  };
  // largura da janela 9:16 em fração da largura do vídeo (depende da altura da prévia: tela dividida usa só a parte de cima)
  const janela = () => { const b = $("#pvTop").getBoundingClientRect(); return Math.min(1, (v.videoHeight * b.width) / (b.height || 1) / (v.videoWidth || 1)); };
  const limita = (x) => { const j = janela() / 2; return Math.min(1 - j, Math.max(j, x)); };

  function aplicar(x = grav ? grav.x : arrasto ? arrasto.x : xEm(v.currentTime)) {
    if (!ativo() || !kf.length && !arrasto && !grav) { v.style.objectPosition = ""; return; }
    const j = janela();
    v.style.objectPosition = j >= 1 ? "" : `${(Math.min(1, Math.max(0, (x - j / 2) / (1 - j))) * 100).toFixed(2)}% 50%`;
  }
  function trilha() {
    const on = ativo();
    lane.hidden = $("#tnQuadro").hidden = !on;
    if (!on) return;
    lane.innerHTML = kf.map(([t, , m], i) => `<b data-i="${i}" class="${m === "c" ? "c" : ""}${m === "l" ? " auto" : ""}${i === sel ? " on" : ""}" style="left:${TL.pct(t)}" title="${TL.tc(t)}"></b>`).join("");
  }
  const mudou = () => { sel = Math.min(sel, kf.length - 1); trilha(); aplicar(); botoes(); renderSum(); };
  const botoes = () => {
    const p = kf[sel];
    $("#qdApagar").disabled = !p; $("#qdCorte").disabled = !p || sel === 0;
    $("#qdCorte").textContent = p?.[2] === "c" ? "Deslizar até este ponto" : "Corte seco neste ponto";
    $("#qdLimpar").hidden = !kf.length;
  };
  // ponto no tempo da agulha (perto de um existente, ajusta ele)
  function marcar(x) {
    const t = +v.currentTime.toFixed(2);
    let i = kf.findIndex(([tk]) => Math.abs(tk - t) < 0.25);
    if (i >= 0) { kf[i][1] = x; if (kf[i][2] === "l") kf[i][2] = "s"; }
    else { kf.push([t, x, "s"]); kf.sort((a, b) => a[0] - b[0]); i = kf.findIndex((k) => k[0] === t); }
    sel = i; mudou();
  }

  // ---------- manual: arrastar a prévia na aba Enquadrar ----------
  const naAba = () => $("#vRapida").dataset.tab === "quadro";
  prev.addEventListener("pointerdown", (e) => {
    if (!naAba() || !ativo() || e.target.closest(".vazioV")) return;
    if (mirando) return mirar(e);
    if (grav) { arrasto = { id: e.pointerId, x0: e.clientX, base: grav.x, x: grav.x, grav: true }; arrastou = true; prev.setPointerCapture(e.pointerId); return; }
    v.pause(); arrastou = false;
    arrasto = { id: e.pointerId, x0: e.clientX, x: limita(xEm(v.currentTime)), base: limita(xEm(v.currentTime)) };
    prev.setPointerCapture(e.pointerId);
  });
  prev.addEventListener("pointermove", (e) => {
    if (!arrasto || e.pointerId !== arrasto.id) return;
    const dx = e.clientX - arrasto.x0; if (Math.abs(dx) > 3) arrastou = true;
    // arrastar a imagem para a direita mostra mais da esquerda
    arrasto.x = limita(arrasto.base - (dx / prev.clientWidth) * janela());
    if (arrasto.grav) { if (grav) grav.x = arrasto.x; return; } // gravando: o laço de gravação aplica e anota
    aplicar();
  });
  const solta = (e) => { if (!arrasto || e.pointerId !== arrasto.id) return; const a = arrasto; arrasto = null; if (a.grav) return; if (arrastou) marcar(+a.x.toFixed(4)); else aplicar(); };
  prev.addEventListener("pointerup", solta); prev.addEventListener("pointercancel", solta);
  lane.addEventListener("click", (e) => { const b = e.target.closest("b[data-i]"); if (!b) return; sel = +b.dataset.i; TL.ir(kf[sel][0]); mudou(); });
  $("#qdApagar").onclick = () => { if (kf[sel]) { kf.splice(sel, 1); if (kf[0]?.[2] === "c") kf[0][2] = "s"; mudou(); } };
  $("#qdCorte").onclick = () => { const p = kf[sel]; if (p && sel > 0) { p[2] = p[2] === "c" ? "s" : "c"; mudou(); } };
  // ---------- gravar: o vídeo toca e o movimento do dedo/mouse vira o caminho da câmera ----------
  const bGrav = $("#qdGravar");
  function gravar() {
    if (grav) return parar();
    if (!ativo()) return;
    const t0 = TL.dur() && v.currentTime >= TL.dur() - 0.3 ? 0 : v.currentTime;
    if (t0 !== v.currentTime) TL.ir(t0);
    grav = { x: limita(xEm(t0)), pts: [] };
    bGrav.textContent = "■ Parar gravação"; bGrav.classList.add("rec"); $("#qdMsg").className = "msg"; $("#qdMsg").textContent = "Gravando: arraste o vídeo para os lados enquanto ele toca.";
    v.play().catch(() => parar());
    const passo = () => { if (!grav) return; if (!v.paused) { grav.pts.push([v.currentTime, grav.x]); aplicar(); } requestAnimationFrame(passo); };
    requestAnimationFrame(passo);
  }
  function parar() {
    const g = grav; grav = null; v.pause();
    bGrav.textContent = "● Gravar movimento"; bGrav.classList.remove("rec");
    const B = g.pts.filter((p, i, l) => i === l.length - 1 || l[i + 1][0] > p[0] + 0.001); // um valor por quadro
    // média de ±0,15 s: tira o tremido da mão sem atrasar o movimento
    const P = B.map(([t], i) => { const viz = B.filter(([u]) => Math.abs(u - t) <= 0.15); return [t, viz.reduce((s, q) => s + q[1], 0) / viz.length]; });
    if (P.length < 2) { $("#qdMsg").textContent = ""; mudou(); return; }
    const a = P[0][0], b = P[P.length - 1][0], novos = [];
    // trecho cortado pulado no meio da gravação: corte seco em vez de deslizar
    let ini = 0;
    const fecha = (fim) => { const S = P.slice(ini, fim + 1), fica = simplifica(S, 0.012); S.forEach((p, i) => { if (fica[i]) novos.push([+p[0].toFixed(2), +p[1].toFixed(4), i === 0 ? (novos.length ? "c" : "s") : "l"]); }); };
    for (let i = 1; i < P.length; i++) if (P[i][0] - P[i - 1][0] > 0.35) { fecha(i - 1); ini = i; }
    fecha(P.length - 1);
    kf = [...kf.filter(([t]) => t < a - 0.05 || t > b + 0.05), ...novos].sort((p, q) => p[0] - q[0]); sel = -1;
    $("#qdMsg").className = "msg ok"; $("#qdMsg").textContent = `Gravado de ${TL.tc(a)} a ${TL.tc(b)}. Dê play para conferir; grave de novo por cima para refazer um trecho.`;
    mudou();
  }
  bGrav.onclick = gravar;
  v.addEventListener("pause", () => { if (grav) parar(); });

  $("#qdLimpar").onclick = () => { if (confirm("Apagar todos os pontos de enquadramento? O vídeo volta a ficar centralizado.")) { kf = []; sel = -1; mudou(); } };

  // Douglas-Peucker: marca os pontos [t, x] que precisam ficar para o caminho não desviar mais que tol
  function simplifica(P, tol) {
    const fica = new Array(P.length).fill(false); fica[0] = fica[P.length - 1] = true;
    const dp = (i, j) => { let m = -1, d = tol; for (let k = i + 1; k < j; k++) { const u = (P[k][0] - P[i][0]) / (P[j][0] - P[i][0] || 1), e = Math.abs(P[k][1] - (P[i][1] + (P[j][1] - P[i][1]) * u)); if (e > d) { d = e; m = k; } } if (m > 0) { fica[m] = true; dp(i, m); dp(m, j); } };
    if (P.length > 2) dp(0, P.length - 1);
    return fica;
  }

  // ---------- automático ----------
  const MP = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.3.0";
  const MODELOS = "https://storage.googleapis.com/mediapipe-models";
  let det = null;
  async function detectores() {
    if (det) return det;
    const vis = await import(`${MP}/vision_bundle.mjs`), fs = await vis.FilesetResolver.forVisionTasks(`${MP}/wasm`);
    const criar = async (delegate) => ({
      face: await vis.FaceDetector.createFromOptions(fs, { baseOptions: { modelAssetPath: `${MODELOS}/face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite`, delegate }, minDetectionConfidence: 0.5 }),
      obj: await vis.ObjectDetector.createFromOptions(fs, { baseOptions: { modelAssetPath: `${MODELOS}/object_detector/efficientdet_lite2/float16/latest/efficientdet_lite2.tflite`, delegate }, scoreThreshold: 0.2, maxResults: 40, categoryAllowlist: ["person", "sports ball"] }),
    });
    det = await criar("GPU").catch(() => criar("CPU"));
    return det;
  }
  const quadroEm = (x, t) => new Promise((ok) => { const f = () => { x.removeEventListener("seeked", f); ok(); }; x.addEventListener("seeked", f); x.currentTime = t; setTimeout(f, 5000); });

  // analisa o vídeo a cada 0,5 s (só os trechos que ficam) e devolve as amostras para planejar()
  async function amostrar(modo, progresso) {
    const { face, obj } = await detectores();
    const x = document.createElement("video");
    x.muted = true; x.playsInline = true; x.preload = "auto";
    const abre = async (src) => { // cada pedaço pode ser de outro vídeo
      if (x.dataset.src === src) return; x.dataset.src = src;
      if (/^https?:/.test(src)) x.crossOrigin = "anonymous"; else x.removeAttribute("crossorigin");
      x.src = src;
      await new Promise((ok, erro) => { x.onloadeddata = ok; x.onerror = () => erro(new Error("Não deu para ler o vídeo.")); });
      await x.play().catch(() => {}); x.pause(); // Safari só entrega quadros depois de um play
    };
    const pedacos = TL.trechos(); await abre(pedacos[0].src);
    const W = Math.min(1920, x.videoWidth), H = Math.round((x.videoHeight * W) / x.videoWidth);
    const c = document.createElement("canvas"); c.width = W; c.height = H; const ctx = c.getContext("2d", { willReadFrequently: true });
    const p = document.createElement("canvas"); p.width = 32; p.height = 18; const pc = p.getContext("2d", { willReadFrequently: true });
    // amostra a cada 0,5 s do vídeo montado: s = segundo no arquivo, t = no montado, p = pedaço (troca de pedaço = troca de cena)
    const tempos = pedacos.flatMap((q, p) => Array.from({ length: Math.max(1, Math.floor((q.b - q.a) / q.vel / 0.5)) }, (_, i) => ({ p, src: q.src, s: q.a + (0.25 + i * 0.5) * q.vel, t: q.T0 + 0.25 + i * 0.5 })).filter((u) => u.s < q.b));
    const out = []; let antes = null, cena = 0;
    const tile = document.createElement("canvas"), tc = tile.getContext("2d");
    for (let n = 0; n < tempos.length; n++) {
      const { t, s, src } = tempos[n]; await abre(src); await quadroEm(x, s); ctx.drawImage(x, 0, 0, W, H);
      pc.drawImage(c, 0, 0, 32, 18); const px = pc.getImageData(0, 0, 32, 18).data;
      // histograma de cor: muda pouco quando a câmera só gira, muda muito no corte da transmissão
      const hist = new Array(48).fill(0); for (let i = 0; i < 576; i++) for (let k = 0; k < 3; k++) hist[k * 16 + (px[i * 4 + k] >> 4)]++;
      if (antes && hist.reduce((s, h, i) => s + Math.abs(h - antes[i]), 0) / (576 * 3) > 0.5) cena++;
      if (n && tempos[n].p !== tempos[n - 1].p) cena++; // outro pedaço: corte
      antes = hist;
      const faces = modo === "bola" ? [] : face.detect(c).detections.map((d) => ({ x: (d.boundingBox.originX + d.boundingBox.width / 2) / W, h: d.boundingBox.height / H }));
      const achados = [];
      const roda = (sx, sy, sw, sh) => { tile.width = sw; tile.height = sh; tc.drawImage(c, sx, sy, sw, sh, 0, 0, sw, sh);
        for (const d of obj.detect(tile).detections) { const b = d.boundingBox; achados.push({ cat: d.categories[0].categoryName, s: d.categories[0].score, x: (b.originX + sx + b.width / 2) / W, y: (b.originY + sy + b.height / 2) / H, w: b.width / W, h: b.height / H }); } };
      roda(0, 0, W, H);
      const close = faces.some((f) => f.h > 0.12);
      if (modo !== "rostos" && (!close || modo === "alvo")) // câmera aberta (ou alvo marcado): a bola é pequena, procura de novo em 6 recortes ampliados
        for (const sy of [0, H / 2 - H / 10]) for (let k = 0; k < 3; k++) roda(Math.round(k * (W / 3) - (k ? W / 16 : 0)), Math.round(sy), Math.round(W / 3 + W / 16), Math.round(H / 2 + H / 10));
      out.push({ t, cena, faces, close, bolas: achados.filter((a) => a.cat === "sports ball" && a.w < 0.08).map(({ x, y, s }) => ({ x, y, s })),
        pessoas: achados.filter((a) => a.cat === "person" && a.s > 0.3).map((a) => ({ x: a.x, y: a.y, h: a.h, s: a.s })) });
      progresso((n + 1) / tempos.length);
    }
    const janela = Math.min(1, (x.videoHeight * 9) / 16 / x.videoWidth); // antes de soltar o vídeo (depois vira 0/0)
    x.removeAttribute("src"); x.load();
    return { amostras: out, janela };
  }

  // amostras → pontos: rosto nos closes, bola na câmera aberta (com o "centro da jogada" quando ela some), suavizado por cena
  // segue um objeto amostra a amostra a partir de i0, pegando o candidato mais perto do último lugar conhecido;
  // refaz: se sumir por 3 s, recomeça pelo candidato mais forte (bola); sem refaz, perdeu = acabou (alvo marcado)
  function seguir(C, i0, ini, refaz) {
    const r = new Array(C.length).fill(null); r[i0] = ini;
    for (const dir of [1, -1]) {
      let ult = ini, gap = 0;
      for (let i = i0 + dir; i >= 0 && i < C.length; i += dir) {
        gap++;
        const perto = C[i].filter((b) => Math.hypot(b.x - ult.x, (b.y - ult.y) * 0.56) < 0.12 * gap + 0.04);
        const c = perto.sort(refaz ? (p, q) => q.s - p.s : (p, q) => Math.hypot(p.x - ult.x, p.y - ult.y) - Math.hypot(q.x - ult.x, q.y - ult.y))[0];
        if (c) { r[i] = c; ult = c; gap = 0; } else if (gap > 6) {
          if (!refaz) break;
          const n = C[i].filter((b) => b.s > 0.45).sort((p, q) => q.s - p.s)[0]; if (n) { r[i] = n; ult = n; gap = 0; }
        }
      }
    }
    // buracos curtos entre duas posições: liga em linha reta
    for (let i = 0, j; i < r.length; i++) if (!r[i] && i > 0 && r[i - 1]) {
      for (j = i; j < r.length && !r[j]; j++);
      if (j < r.length && j - i <= 5) for (let k = i; k < j; k++) { const u = (k - i + 1) / (j - i + 1); r[k] = { x: r[i - 1].x + (r[j].x - r[i - 1].x) * u, y: r[i - 1].y + (r[j].y - r[i - 1].y) * u }; }
    }
    return r;
  }

  function planejar(amostras, modo, jan, marca = null) {
    // o que foi tocado: o achado (bola ou jogador) mais perto do toque, na amostra mais perto do instante
    let mk = null;
    if (marca && modo === "alvo" && amostras.length) {
      const am = amostras.reduce((m, a) => (Math.abs(a.t - marca.t) < Math.abs(m.t - marca.t) ? a : m));
      const d = (b) => Math.hypot(b.x - marca.x, (b.y - marca.y) * 0.56);
      const c = [...am.bolas.map((b) => ({ ...b, bola: true })), ...am.pessoas].filter((b) => d(b) < 0.08).sort((p, q) => d(p) - d(q))[0];
      if (Math.abs(am.t - marca.t) < 0.6) mk = { amostra: am, bola: c ? !!c.bola : true, ini: c || { x: marca.x, y: marca.y, s: 1 } }; // nada no toque: objeto pequeno, trata como bola
      marca.bola = mk?.bola ?? true;
    }
    // o que aparece sempre no mesmo lugar (marca d'água, placar) não é bola
    const fixo = new Map(), chave = (b) => `${Math.round(b.x * 40)},${Math.round(b.y * 40)}`;
    for (const a of amostras) for (const k of new Set(a.bolas.map(chave))) fixo.set(k, (fixo.get(k) || 0) + 1);
    const limite = Math.max(4, amostras.length * 0.12);
    for (const a of amostras) a.bolas = a.bolas.filter((b) => fixo.get(chave(b)) < limite);
    const mediana = (l) => { const s = [...l].sort((a, b) => a - b); return s.length ? s[Math.floor(s.length / 2)] : null; };
    const pontos = [];
    const cenas = [...new Set(amostras.map((a) => a.cena))];
    for (const ce of cenas) {
      const A = amostras.filter((a) => a.cena === ce);
      // bola: parte do achado mais confiável da cena e segue para os dois lados pegando o candidato mais perto
      let ancora = -1, melhor = 0.35, ini = null;
      A.forEach((a, i) => a.bolas.forEach((b) => { if (b.s > melhor) { melhor = b.s; ancora = i; ini = b; } }));
      const bola = ancora >= 0 ? seguir(A.map((a) => a.bolas), ancora, ini, true) : new Array(A.length).fill(null);
      // alvo marcado: na cena dele, segue o objeto tocado; nas outras, se era a bola, segue a bola
      const i0 = mk ? A.indexOf(mk.amostra) : -1;
      const marcado = i0 >= 0 ? seguir(A.map((a) => (mk.bola ? a.bolas : a.pessoas)), i0, mk.ini, false) : null;
      const alvo = A.map((a, i) => {
        const rosto = a.faces.length ? a.faces.reduce((p, q) => (q.h > p.h ? q : p)) : null;
        const jogada = mediana(a.pessoas.map((p) => p.x));
        if (modo === "rostos") return rosto?.x ?? jogada;
        if (modo === "alvo") return (marcado ? marcado[i]?.x : mk?.bola ? bola[i]?.x : null) ?? rosto?.x ?? jogada;
        if (modo === "bola") return bola[i]?.x ?? jogada;
        return (a.close && rosto ? rosto.x : null) ?? bola[i]?.x ?? (rosto && rosto.h > 0.06 ? rosto.x : null) ?? jogada;
      });
      // sem nada na cena inteira: centro
      for (let i = 0; i < alvo.length; i++) if (alvo[i] == null) alvo[i] = alvo.slice(0, i).reverse().find((x) => x != null) ?? alvo.slice(i).find((x) => x != null) ?? 0.5;
      // suaviza nos dois sentidos (sem atraso) e respeita as bordas
      const a1 = 0.45, f = [...alvo];
      for (let i = 1; i < f.length; i++) f[i] = f[i - 1] + a1 * (f[i] - f[i - 1]);
      for (let i = f.length - 2; i >= 0; i--) f[i] = f[i + 1] + a1 * (f[i] - f[i + 1]);
      const lim = (x) => Math.min(1 - jan / 2, Math.max(jan / 2, x));
      // poucos pontos: só onde o caminho muda de direção (Douglas-Peucker, tolerância de 2,5% da largura)
      const P = A.map((a, i) => [a.t, lim(f[i])]), fica = simplifica(P, 0.025);
      P.forEach((p, i) => { if (fica[i]) pontos.push([+(i === 0 && pontos.length ? A[0].t - 0.25 : p[0]).toFixed(2), +p[1].toFixed(4), i === 0 ? (pontos.length ? "c" : "s") : "l"]); });
    }
    return pontos;
  }

  let alvo = null;
  async function auto(modo) {
    const msg = $("#qdMsg"), bt = $("#qdAuto");
    if (!ativo()) return;
    if (kf.some((k) => k[2] !== "l") && !confirm("Substituir os pontos atuais pelo enquadramento automático?")) return;
    bt.disabled = true; msg.className = "msg"; msg.textContent = "Carregando o detector…";
    try {
      const { amostras, janela: j } = await amostrar(modo, (f) => { msg.textContent = `Analisando o vídeo… ${Math.round(f * 100)}%`; });
      kf = planejar(amostras, modo, j, alvo); sel = -1; mudou();
      msg.className = "msg ok"; msg.textContent = `Pronto: ${kf.length} pontos. Toque no play para conferir e arraste a prévia onde quiser corrigir.`;
      if (modo === "alvo") msg.textContent = `Pronto: seguindo ${alvo.bola ? "a bola" : "o jogador"} marcado (${kf.length} pontos). Onde ele some, o quadro vai para os rostos.`;
    } catch (e) { msg.className = "msg err"; msg.textContent = "Não deu para enquadrar sozinho: " + (e.message || e) + " Marque os pontos à mão."; }
    bt.disabled = false;
  }
  $("#qdAuto").onclick = () => auto(document.querySelector("input[name=qdModo]:checked").value);
  // marcar alvo: toca no objeto (bola, jogador) na prévia; o automático passa a seguir ele
  $("#qdAlvo").onclick = () => {
    if (!ativo()) return;
    mirando = !mirando; v.pause(); $("#qdAlvo").classList.toggle("on", mirando);
    $("#qdMsg").className = "msg"; $("#qdMsg").textContent = mirando ? "Pare num quadro onde o alvo aparece e toque nele na prévia." : "";
  };
  function mirar(e) {
    mirando = false; arrastou = true; $("#qdAlvo").classList.remove("on"); // arrastou: o toque não dá play
    const r = $("#pvTop").getBoundingClientRect(), j = janela();
    const esq = kf.length ? Math.min(Math.max(limita(xEm(v.currentTime)) - j / 2, 0), 1 - j) : (1 - j) / 2; // pedaço do vídeo que aparece
    alvo = { t: v.currentTime, x: esq + ((e.clientX - r.left) / r.width) * j, y: (e.clientY - r.top) / r.height };
    const m = $("#qdMira"), pr = prev.getBoundingClientRect();
    Object.assign(m.style, { left: e.clientX - pr.left + "px", top: e.clientY - pr.top + "px" }); m.hidden = false; setTimeout(() => (m.hidden = true), 2500);
    if (kf.some((k) => k[2] !== "l")) kf = kf.filter((k) => k[2] === "l"); // o alvo manda: sem perguntar de novo
    auto("alvo");
  }

  // ---------- ligação com a linha do tempo e o pedido ----------
  Object.assign(TL.G, {
    quadro: () => aplicar(),
    trilhaQuadro: trilha,
    arrastou: () => { const a = arrastou; arrastou = false; return a; },
    abriu: () => { // vídeo novo: aba só para vídeo horizontal; na reedição, os pontos salvos voltam
      kf = ativo() && guardado ? guardado.map((k) => [conv ? +conv(k[0]).toFixed(2) : k[0], k[1], k[2]]) : []; guardado = conv = null; sel = -1;
      $("#abaQuadro").hidden = !ativo();
      if (!ativo() && $("#vRapida").dataset.tab === "quadro") document.querySelector(".tabs [data-tab=video]").click();
      $("#qdMsg").textContent = ""; mudou();
    },
  });
  new ResizeObserver(() => aplicar()).observe(prev);
  botoes();
  return {
    estado: () => (ativo() && kf.length ? kf.map(([t, x, m]) => [+t.toFixed(2), +x.toFixed(4), m]) : null),
    carregar: (l, c = null) => { guardado = Array.isArray(l) && l.length ? l : null; conv = c; },
    resumo: () => (ativo() && kf.length ? `enquadramento com ${kf.length} ponto${kf.length > 1 ? "s" : ""}` : ""),
    planejar, amostrar, xEm: (t) => xEm(t), _pontos: (l) => { kf = l; mudou(); },
  };
})();
