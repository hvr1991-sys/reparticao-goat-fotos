// Conversa com o servidor do Designer GOAT (pedidos, artes e acesso). Usado pela tela de pedidos e pelo editor.
const DG = location.hostname === 'designer-goat.vercel.app' ? '/api/designer' : 'https://designer-goat.vercel.app/api/designer';
const Sessao = { get v() { try { return localStorage.getItem('dg-sessao') || sessionStorage.getItem('dg-sessao') || ''; } catch { return ''; } }, poe(t, lembrar = true) { localStorage.removeItem('dg-sessao'); sessionStorage.removeItem('dg-sessao'); if (t) (lembrar ? localStorage : sessionStorage).setItem('dg-sessao', t); } };
async function api(acao, d = {}) {
  let r; try { r = await fetch(DG, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ acao, sessao: Sessao.v, ...d }) }); } catch { throw new Error('Sem conexão. Confira a internet e tente de novo.'); }
  const j = await r.json().catch(() => ({})); if (!r.ok) { const e = new Error(j.erro || 'Não deu para concluir agora.'); e.status = r.status; throw e; } return j;
}
async function envia(url, corpo) { const r = await fetch(url, { method: 'PUT', body: corpo, headers: { 'content-type': corpo.type || 'application/octet-stream' } }).catch(() => null); if (!r?.ok) throw new Error('O arquivo não subiu. Tente de novo.'); }
