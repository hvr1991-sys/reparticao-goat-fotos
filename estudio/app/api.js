// Conversa com o servidor do Designer GOAT (pedidos, artes e acesso). Usado pela tela de pedidos e pelo editor.
const DG = location.hostname === 'designer-goat.vercel.app' ? '/api/designer' : 'https://designer-goat.vercel.app/api/designer';
const Sessao = { get v() { try { return localStorage.getItem('dg-sessao') || sessionStorage.getItem('dg-sessao') || ''; } catch { return ''; } }, poe(t, lembrar = true) { localStorage.removeItem('dg-sessao'); sessionStorage.removeItem('dg-sessao'); if (t) (lembrar ? localStorage : sessionStorage).setItem('dg-sessao', t); } };
async function api(acao, d = {}) {
  let r; try { r = await fetch(DG, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ acao, sessao: Sessao.v, ...d }) }); } catch { throw new Error('Sem conexão. Confira a internet e tente de novo.'); }
  const j = await r.json().catch(() => ({})); if (!r.ok) { const e = new Error(j.erro || 'Não deu para concluir agora.'); e.status = r.status; throw e; } return j;
}
async function envia(url, corpo) { const r = await fetch(url, { method: 'PUT', body: corpo, headers: { 'content-type': corpo.type || 'application/octet-stream' } }).catch(() => null); if (!r?.ok) throw new Error('O arquivo não subiu. Tente de novo.'); }
// Projeto da arte: as fotos ficam guardadas uma vez por pedido, e cada versão aponta para elas pelo código (_r).
const deB64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), paraB64 = b => { let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s); };
async function lerProjeto(url, pecas = {}) {
  const r = await fetch(url).catch(() => null); if (!r?.ok) throw new Error('O projeto não abriu. Atualize a página e tente de novo.'); const t = await r.text(), quer = new Set(), P = {}; JSON.parse(t, (k, v) => { if (v && v._r) quer.add(v._r); return v; });
  await Promise.all([...quer].map(async k => { const x = pecas[k] && await fetch(pecas[k]).catch(() => null); if (!x?.ok) throw new Error('Uma foto do projeto não abriu. Atualize a página e tente de novo.'); P[k] = new Uint8Array(await x.arrayBuffer()); }));
  return JSON.parse(t, (k, v) => v && v._b ? deB64(v._b) : v && v._r ? P[v._r] : v);
}
async function subirProjeto(proj, pede) { // pede({ nome } ou { peca }) devolve o lugar do envio
  const G = new Map(), junta = v => { if (v instanceof Uint8Array) { if (v.length > 49152) G.set(v, ''); } else if (v && typeof v === 'object') Object.values(v).forEach(junta); }; junta(proj);
  for (const v of G.keys()) G.set(v, [...new Uint8Array(await crypto.subtle.digest('SHA-256', v))].map(x => x.toString(16).padStart(2, '0')).join(''));
  const unicas = new Map([...G].map(([v, h]) => [h, v])); await Promise.all([...unicas].map(async ([h, v]) => { const r = await pede({ peca: h }); if (!r.ja) await envia(r.envio, new Blob([v], { type: 'application/octet-stream' })); }));
  const r = await pede({ nome: 'arte.estudio' }); await envia(r.envio, new Blob([JSON.stringify(proj, (k, v) => v instanceof Uint8Array ? G.has(v) ? { _r: G.get(v) } : { _b: paraB64(v) } : v)], { type: 'application/json' })); return { path: r.path, pecas: [...unicas.keys()] };
}
