// Avisos de arte pronta neste aparelho. Cada celular ou computador é ligado uma vez; a pessoa desliga quando quiser.
const Aviso = (() => {
  const guarda = v => { try { v ? localStorage.setItem('dg-aviso', v) : localStorage.removeItem('dg-aviso'); } catch {} }, lido = () => { try { return localStorage.getItem('dg-aviso'); } catch { return null; } };
  const ios = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), instalado = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  const tem = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window, ligado = () => tem() && Notification.permission === 'granted' && lido() === D?.quem?.id;
  const reg = async () => { await navigator.serviceWorker.register('sw.js'); return navigator.serviceWorker.ready; }, atual = async () => { const r = tem() && await navigator.serviceWorker.getRegistration(); return r ? r.pushManager.getSubscription() : null; };
  const bytes = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
  async function inscreve(teste) {
    const { chave } = await api('avisoChave'), r = await reg(), k = bytes(chave); let s = await r.pushManager.getSubscription(); const v = s?.options?.applicationServerKey && new Uint8Array(s.options.applicationServerKey);
    if (s && v && (v.length !== k.length || v.some((x, i) => x !== k[i]))) { await s.unsubscribe(); s = null; }
    s ||= await r.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: k }); const j = s.toJSON(), x = await api('avisoLigar', { endpoint: s.endpoint, p256dh: j.keys.p256dh, auth: j.keys.auth, teste }); guarda(D.quem.id); return x;
  }
  const passos = (t, l) => abreD(el('h2', {}, t), el('ol', { class: 'pas' }, l.map(x => el('li', {}, x))), el('div', { class: 'fim' }, el('button', { class: 'go', onclick: fecha }, 'Entendi')));
  async function liga() {
    if (!tem()) return ios() && !instalado() ? passos('No iPhone, instale o site primeiro', ['No Safari, toque em Compartilhar (o quadrado com a seta para cima).', 'Escolha “Adicionar à Tela de Início”.', 'Abra o Designer GOAT pelo ícone novo e entre com seu e-mail.', 'Toque de novo em “Avisar quando ficar pronta” e permita.']) : avisa('Este navegador não recebe avisos. Use Chrome, Edge, Firefox ou Safari atualizado.', true);
    const p = Notification.permission === 'default' ? await Notification.requestPermission() : Notification.permission; // pedido ligado ao toque: o Safari exige
    if (p === 'denied') return passos('Os avisos estão bloqueados', instalado() ? ['Abra os Ajustes do aparelho e procure Designer GOAT.', 'Em Notificações, permita.', 'Volte aqui e toque de novo.'] : ['Toque no ícone ao lado do endereço do site.', 'Em Notificações, escolha Permitir.', 'Recarregue a página e toque de novo.']);
    if (p !== 'granted') return avisa('Sem a permissão, o aviso não chega.', true);
    let x; try { x = await inscreve(true); } catch (e) { if (e.status) throw e; throw new Error('O navegador não conseguiu ligar os avisos. Confira a internet e tente de novo; em janela anônima eles não funcionam.'); }
    dispensa(); redesenha(); avisa(x.enviado ? 'Avisos ligados. Mandei um de teste para este aparelho' : 'Avisos ligados neste aparelho');
  }
  async function solta() { const s = await atual().catch(() => null); if (!s) return null; await s.unsubscribe().catch(() => 0); return s.endpoint; }
  async function desliga() { const e = await solta(); guarda(null); if (e) await api('avisoDesligar', { endpoint: e }); redesenha(); avisa('Avisos desligados neste aparelho'); }
  const troca = e => tenta(ligado() ? desliga : liga, e.currentTarget), dispensa = () => { try { localStorage.setItem('dg-aviso-nao', '1'); } catch {} }, dispensado = () => { try { return !!localStorage.getItem('dg-aviso-nao'); } catch { return true; } };
  const redesenha = () => { document.querySelectorAll('.sino').forEach(b => b.replaceWith(botao())); document.querySelectorAll('.convite').forEach(c => c.remove()); };
  const botao = () => el('button', { type: 'button', class: 'sino', 'aria-pressed': String(ligado()), title: 'Vale para este aparelho', onclick: troca }, ligado() ? 'Avisos ligados' : 'Avisar quando ficar pronta');
  const convite = () => ligado() || dispensado() ? null : el('div', { class: 'convite' }, el('span', {}, 'Quer receber um aviso neste aparelho quando a arte ficar pronta, mesmo com o site fechado?'), el('button', { class: 'go', onclick: e => tenta(liga, e.currentTarget) }, 'Quero ser avisado'), el('button', { class: 'lnk', onclick: () => { dispensa(); redesenha(); } }, 'Agora não'));
  /** ao abrir o site: renova o endereço deste aparelho e esquece o de outra pessoa que usava o mesmo navegador */
  async function acerta() { if (!tem()) return; navigator.serviceWorker.onmessage = e => { if (typeof e.data?.abrir === 'string') ir(e.data.abrir.slice(1)); }; if (ligado()) await inscreve(false); else if (lido() && lido() !== D.quem.id) { await solta(); guarda(null); } }
  async function sai() { const endpoint = await solta(); guarda(null); return endpoint; }
  return { botao, convite, acerta, sai, ligado, troca };
})();
