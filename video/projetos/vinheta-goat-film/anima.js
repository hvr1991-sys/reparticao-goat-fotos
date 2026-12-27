// Vinheta GOAT 9:16. Tudo é função do quadro: desenha(q) monta o quadro q (30 qps).
// "f" é o número do quadro na referência (q + 10): os cortes, piscadas e trocas caem nos mesmos quadros dela.
const Y = "#FFD318", K = "#0b0b0b", W = "#f1f0ec", INI = 10, FIM = 244, TOTAL = FIM - INI;
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const p = (f, a, b) => lim((f - a) / (b - a)), out = (x) => 1 - Math.pow(1 - x, 4), io = (x) => (x < .5 ? 4 * x ** 3 : 1 - Math.pow(-2 * x + 2, 3) / 2);
const entre = (f, a, b) => f >= a && f < b;
const CX = 247, CY = 278;                       // centro da cabeça no desenho (579×558)
const marca = (x, y, s, cor, extra = "") => `<path ${extra} fill="${cor}" fill-rule="evenodd" transform="translate(${x} ${y}) scale(${s}) translate(${-CX} ${-CY})" d="${F.cabeca}"/>`;
const topo = (i, f, cor, o1, o2) => { const d = (f - 10) * .8; return `<g fill="none" stroke="${cor}" transform="translate(${-210 + d * .5} ${-190 - d}) "><path stroke-width="2" opacity="${o1}" d="${F.topo[i][0]}"/><path stroke-width="4" opacity="${o2}" d="${F.topo[i][1]}"/></g>`; };
const escudo = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s}) translate(-289.5 -279)">${F.escudo.map(([c, d]) => `<path fill="${c}" fill-rule="evenodd" d="${d}"/>`).join("")}</g>`;
const txt = (t, x, y, cor, anc = "middle", s = 1) => `<text transform="translate(${x} ${y}) scale(${s})" text-anchor="${anc}" fill="${cor}">${t}</text>`;
const ICO = "M0 0H70V38C70 62 54 78 35 88C16 78 0 62 0 38Z";
// fileiras de escudinhos: entram pela borda aos trancos (posição pula meio passo em quadro ímpar) e saem do mesmo jeito
function icones(f) {
  let k = null, cor = K;
  if (entre(f, 55, 94)) k = out(p(f, 54, 67)); else if (entre(f, 94, 102)) k = 1 - p(f, 93, 102);
  else if (entre(f, 102, 118)) k = out(p(f, 100, 113)); else if (entre(f, 118, 126)) k = 1 - p(f, 117, 126);
  if (k === null) return "";
  if (entre(f, 77, 97)) cor = W; if (entre(f, 97, 102)) cor = "#dddbd4";
  const pas = 104, tr = k < .97 && f % 2 ? pas * .45 : 0, r = Math.round(k * 6) / 6, d = (1 - r) * pas * 3 + tr; let s = "";
  for (let i = 0; i < 3; i++) s += `<path fill="${cor}" d="${ICO}" transform="translate(${-28 + i * pas - d} 576)"/><path fill="${cor}" d="${ICO}" transform="translate(${1038 - i * pas + d} 1546)"/>`;
  return s;
}
function corpo(f) {
  let bg = Y, s = "";
  if (entre(f, 40, 42) || entre(f, 44, 46) || f >= 97) bg = W; if (entre(f, 77, 97)) bg = K;
  s += `<rect width="1080" height="1920" fill="${bg}"/>`;
  if (bg === Y) s += topo(0, f, "#c79a00", .45, .75);
  else if (bg === K) s += topo(0, f, Y, .22, .6);
  else if (f < 97) s += topo(0, f, "#e0b000", .75, 1);
  else s += topo(1, f, "#8d8a80", .22, .42);

  // 1. macro do chifre e do olho revelado por varredura curva: ponta clara, miolo preto
  if (entre(f, 14, 37)) {
    const r1 = 2700 * io(p(f, 9, 24)) + 300, r2 = 2700 * io(p(f, 10.5, 25.5)) + 300, dr = (f - 14) * 1.1, m = (c, e) => marca(610 + dr, 1130 - dr, 5.1, c, e);
    s += `<defs><clipPath id="a"><circle cx="-420" cy="-420" r="${r1}"/></clipPath><clipPath id="b"><circle cx="-420" cy="-420" r="${r2}"/></clipPath><clipPath id="c"><path transform="translate(${610 + dr} ${1130 - dr}) scale(5.1) translate(${-CX} ${-CY})" clip-rule="evenodd" d="${F.cabeca}"/></clipPath></defs>`;
    s += `<g clip-path="url(#a)">${m(W)}</g><g clip-path="url(#b)">${m(K)}</g><g clip-path="url(#a)"><g clip-path="url(#c)">${topo(0, f, "#c79a00", .4, .7)}</g></g>`;
  }
  // 2. rajada de enquadramentos, dois quadros cada
  const T = [[36, 38, 470, 1010, 4.1], [38, 40, 540, 960, 3.0], [40, 42, 250, 1020, 3.0], [42, 44, 860, 900, 2.35], [44, 46, 540, 960, 1.75], [46, 48, 540, 960, 2.0],
  // 4. segunda rajada, no claro
  [106, 108, 640, 1240, 5.6], [108, 110, 560, 1080, 4.4], [110, 112, 520, 330, 3.4], [112, 114, 560, 1640, 3.4], [114, 116, 540, 960, 2.0], [116, 118, 560, 960, 2.45], [120, 121, 540, 960, 2.7], [123, 148, 540, 960, 2.7]];
  const mk = T.filter((t) => entre(f, t[0], t[1])).map((t) => marca(t[2], t[3], t[4], K)).join("");

  // 3. CA / NAL / GOAT sobre a cabeça que pisca; depois as sílabas se espalham em escada
  if (f === 50 || entre(f, 53, 77)) s += marca(540, 960, f < 54 ? 2.0 : 2.3, W);
  const C = [["CA", 770], ["NAL", 1110], ["GOAT", 1450]];
  if (entre(f, 49, 75)) {
    const k = f < 53 ? 1 : 1 - out(p(f, 52, 69)), dx = [170, -150, 70];
    const some = f === 71 || f === 72 ? [1, 2] : f === 73 ? [0] : f === 74 ? [0, 2] : [];
    C.forEach(([t, y], i) => { if (!some.includes(i)) s += txt(t, 540 + dx[i] * k, y, K); });
  }
  if (entre(f, 74, 88)) {
    const c = f < 77 ? K : W;
    if (f < 85) s += txt("CA", 56, 530, c, "start");
    if (f !== 74 && f < 87) s += txt("NAL", 540, 1010, c);
    s += txt("GOAT", 1024, 1490, f < 77 ? c : Y, "end");
  }
  s += icones(f) + mk;

  // 5. escudo oficial: pisca duas vezes, trava crescendo; a cabeça some e a assinatura entra com a varredura do início
  if (f === 130 || f === 132 || f >= 134) {
    const cr = 1.0 + .16 * out(p(f, 130, 146)), hold = 1 + .035 * p(f, 148, FIM), sobe = io(p(f, 150, 159));
    s += escudo(540, 960 - 190 * sobe, cr * hold);
    if (f >= 152) {
      const L = `translate(540 1395) scale(${.8 * hold}) translate(-455.5 -277)`, r = (a) => 900 * io(p(f, a, a + 10)) + 60;
      s += `<defs><clipPath id="d"><circle cx="90" cy="1080" r="${r(151) + 160}"/></clipPath><clipPath id="e"><circle cx="90" cy="1080" r="${r(153.5) + 160}"/></clipPath></defs>
      <g clip-path="url(#d)"><path transform="${L}" fill="${Y}" fill-rule="evenodd" d="${F.logo}"/></g><g clip-path="url(#e)"><path transform="${L}" fill="${K}" fill-rule="evenodd" d="${F.logo}"/></g>`;
    }
  }
  return s;
}
window.TOTAL = TOTAL;
window.desenha = (q) => { document.getElementById("r").innerHTML = `<svg width="1080" height="1920" viewBox="0 0 1080 1920">${corpo(q + INI)}</svg>`; };
desenha(0);
if (!navigator.webdriver) { const t0 = performance.now(); (function anda() { desenha(Math.floor((performance.now() - t0) / 1000 * 30) % TOTAL); requestAnimationFrame(anda); })(); }
