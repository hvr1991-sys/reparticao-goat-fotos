// Padrão do Canal GOAT para arte sem referência: letra da marca e logo no lugar de sempre. Medido em artes publicadas pelo canal (28/12/2026): logo com 140 px, no centro, a 51 px da base.
const alto = d => d.h / d.w > 1.6, base = d => Math.min(d.w, d.h) / 1080;
/** camada do logo na posição padrão; `topo` quando o pé da arte já tem outra coisa */
export function logoPadrao(doc, { topo = false, asset = 'logo-amarelo' } = {}) { const k = base(doc), w = Math.round(140 * k), h = Math.round(w * 555 / 911), f = Math.round((alto(doc) ? 250 : 51) * k); return { id: 'logo-goat', nome: 'Logo Canal GOAT', tipo: 'imagem', asset, x: Math.round((doc.w - w) / 2), y: topo ? f : doc.h - f - h, w, h }; }
const plana = (ls, on = true) => (ls || []).flatMap(L => { const v = on && L.visivel !== false && (L.opac ?? 1) > .02; return v ? [L, ...plana(L.camadas, v)] : []; });
/** o que está fora do padrão; lista vazia = tudo certo */
export function foraDoPadrao(doc, id) {
  const r = [], L = plana(doc.camadas), T = L.filter(x => x.tipo === 'texto'), nossas = new Set(id.fontes.map(f => f.familia)), fontes = x => [x.fonte, x.destaque?.fonte, ...(x.trechos || []).map(t => t.fonte)].filter(Boolean);
  for (const x of T) for (const f of new Set(fontes(x))) if (!nossas.has(f)) r.push(`"${x.nome}" está em ${f}: use Goatsark nos títulos e Barlow Condensed no resto`);
  const maior = [...T].sort((a, b) => (b.tam || 0) - (a.tam || 0))[0]; if (maior && !fontes(maior).includes(id.papeis.titulo.fonte)) r.push(`o maior texto, "${maior.nome}", precisa estar em ${id.papeis.titulo.fonte}, a letra de título do canal`);
  const logos = L.filter(x => x.tipo === 'imagem' && /^logo-(amarelo|branco|preto)/.test(x.asset || '')), p = logoPadrao(doc); if (!logos.length) r.push(`falta o logo do canal. Lugar padrão: x ${p.x}, y ${p.y}, ${p.w}×${p.h}`);
  else if (!logos.some(l => Math.abs(l.x + l.w / 2 - doc.w / 2) < doc.w * .03 && (l.y + l.h > doc.h * .8 || l.y < doc.h * .17) && l.w > p.w * .8 && l.w < p.w * 1.5)) r.push(`o logo está fora do lugar padrão: centralizado embaixo (x ${p.x}, y ${p.y}, ${p.w}×${p.h}), ou centralizado no topo se o pé da arte estiver ocupado`);
  return r;
}
