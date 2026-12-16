// animações no estilo da referência (estúdio claro)
// troca de cena: o quadro inteiro desfoca forte com leve zoom e volta nítido (pico em t)
function troca(t) {
  tl.fromTo("#world", { filter: "blur(0px)", scale: 1 }, { filter: "blur(28px)", scale: 1.07, duration: 0.15, ease: "power2.in", immediateRender: false }, t - 0.15);
  tl.fromTo("#world", { filter: "blur(28px)", scale: 1.07 }, { filter: "blur(0px)", scale: 1, duration: 0.24, ease: "power2.out", immediateRender: false }, t);
}
// palavra gigante: letras entram da esquerda com desfoque, em sequência (como "ED" → "EDITING")
function letras(sel, t) {
  const el = document.querySelector(sel);
  if (!el.dataset.sp) {
    el.dataset.sp = 1;
    const tx = el.textContent; el.textContent = "";
    for (const c of tx) { const s = document.createElement("span"); s.className = "lt"; s.textContent = c === " " ? " " : c; el.appendChild(s); }
  }
  tl.set(sel, { opacity: 1 }, t);
  tl.fromTo(el.querySelectorAll(".lt"), { opacity: 0, x: -70, filter: "blur(14px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.2, ease: "power3.out", stagger: 0.035, immediateRender: false }, t);
  tl.fromTo(sel, { scale: 1.06 }, { scale: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, t);
}
function pilula(sel, t, rot = 0) {
  tl.fromTo(sel, { opacity: 0, scale: 0.3, rotation: rot - 8 }, { opacity: 1, scale: 1, rotation: rot, duration: 0.3, ease: "back.out(2.4)", immediateRender: false }, t);
}
function tipo(sel, t) {
  tl.fromTo(sel, { opacity: 0, y: 14, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.14, ease: "power2.out", immediateRender: false }, t);
}
// cartão entra de lado/baixo com desfoque e giro, e passa a flutuar
function cartao(sel, t, rot = 0, dx = 0) {
  tl.fromTo(sel, { opacity: 0, x: 220 * dx, y: dx ? 40 : 160, rotation: rot - 10 * (dx || 1), scale: 0.82, filter: "blur(16px)" },
    { opacity: 1, x: 0, y: 0, rotation: rot, scale: 1, filter: "blur(0px)", duration: 0.42, ease: "back.out(1.5)", immediateRender: false }, t);
}
function flutua(sel, a, b, rot = 0) {
  if (b - a < 0.3) return;
  tl.to(sel, { keyframes: { y: [0, -14, 6, -8, 0], rotation: [rot, rot + 1.2, rot - 0.6, rot + 0.5, rot] }, duration: b - a, ease: "sine.inOut" }, a);
}
function conta(sel, t, n0, n1, d = 0.6) {
  const o = { v: n0 };
  tl.fromTo(o, { v: n0 }, { v: n1, duration: d, ease: "power2.out", immediateRender: false, onUpdate: () => { document.querySelector(sel).textContent = Math.round(o.v); } }, t);
}
function item(sel, t) {
  tl.fromTo(sel, { opacity: 0, x: -50, filter: "blur(10px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }, t);
  tl.fromTo(sel + " .ck", { scale: 0 }, { scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false }, t + 0.12);
}
// caixa de comentário digitando
function digita(sel, txt, t, d) {
  const o = { n: 0 };
  tl.fromTo(o, { n: 0 }, { n: txt.length, duration: d, ease: "none", immediateRender: false, onUpdate: () => { document.querySelector(sel).textContent = txt.slice(0, Math.round(o.n)); } }, t);
}
