// Fotografa o painel GOAT Cortes (versão real) com dados de exemplo: node captura-telas.js <pasta do sistema> <pasta com c1..c3.webm> pc|cel|ed
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [, , SIS, WEB, modo] = process.argv, O = __dirname + '/assets/tela/', U = 'https://cortes.exemplo/', cel = modo === 'cel';
const at = (m) => new Date(Date.parse('2026-12-22T17:20:00Z') + m * 6e4).toISOString();
const c = (id, kind, title, m, seconds, x) => ({ id, kind, title, at: at(m), status: 'pronto', file: `c${id}.mp4`, seconds, etiquetas: [{ gol: 'Gol', manual: 'Manual', resumo: 'Resumo', teaser: 'Teaser', 'melhor momento': 'Lance' }[kind], x?.jogador].filter(Boolean), ...x });
const v = (s, f) => ({ vertical: { status: s, file: f, guide: 'bola e rostos' } }), gol = (x) => c(2, 'gol', "GOL 72' Cristiano Ronaldo", 92, 133, { jogador: 'Cristiano Ronaldo', minute: "72'", ...x });
// O painel põe o mais novo em cima: a lista vai na ordem do jogo.
const base = [c(4, 'melhor momento', 'Placar mudou sem grito · conferir', 58, 91, {}), c(1, 'gol', "GOL 60' Toney", 80, 121, { jogador: 'Toney', ...v('pronto', 'v1.mp4') })];
const tudo = [base[0], c(6, 'resumo', 'Resumo do 1º tempo', 62, 96), base[1], gol(v('pronto', 'v2.mp4')), c(3, 'gol', "GOL 88' Mané", 108, 133, { jogador: 'Mané', ...v('pronto', 'v3.mp4') }), c(7, 'resumo', 'Resumo do jogo', 124, 214), c(8, 'teaser', 'Teaser do jogo', 125, 16)];
let clips = base;
const sess = () => ({ id: 's', ativa: true, kind: 'jogo', title: 'Al Ahli x Al Nassr · Supercopa Saudita', source: 'youtube', league: '', match: '', delay: 0, sensitivity: 5, threshold: 60, status: 'ao vivo', detail: 'Ao vivo · 1920×1080 · 60 fps', createdAt: at(0), folder: null, sync: null, placar: { status: 'lendo', gols: clips.filter((k) => k.kind === 'gol').length }, pausa: { ativa: false, manual: false }, clips });
const ag = [['Bayern', 'Leverkusen', 'Bundesliga', 'capturando', -5], ['Al Ahli', 'Al Nassr', 'Supercopa Saudita', 'agendado', 120], ['Goiás', 'Ceará', 'Brasileirão Série B', 'agendado', 330]].map(([casa, fora, competicao, status, m], i) => ({ id: 'a' + i, casa, fora, competicao, status, quando: at(m), antes: 10, link: 'x' }));
const proj = { nome: 'Gols da Supercopa', formato: '9:16', fps: 30, camadas: [], clips: [1, 2, 3].map((i) => ({ id: 'k' + i, src: `c${i}.mp4`, in: 1, out: [9, 13, 11][i - 1] })) };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: cel ? { width: 390, height: 844 } : { width: 1440, height: 900 }, isMobile: cel, hasTouch: cel, deviceScaleFactor: 2.5, timezoneId: 'America/Sao_Paulo', locale: 'pt-BR' }); p.setDefaultTimeout(8000);
  p.on('pageerror', (e) => console.log('ERRO', e.message));
  await p.route('**/*', async (r) => {
    const u = new URL(r.request().url()), n = decodeURIComponent(u.pathname), js = (o) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(o) });
    if (u.host !== 'cortes.exemplo') return r.abort();
    if (n === '/api/info') return js({ ytDlp: true, narration: true });
    if (n === '/api/sessions') return js([sess()]);
    if (n === '/api/sessions/s') return js(sess());
    if (n === '/api/agenda') return js(ag);
    if (n === '/api/biblioteca') return js([]);
    if (n.endsWith('/events')) return r.abort();
    if (n.endsWith('/montagens')) return js([{ id: 'm1', nome: proj.nome, formato: '9:16', salvoEm: 1, trechos: 3 }]);
    if (n.includes('/montagens/')) return js(proj);
    const f = /\/files\/c([123])\.mp4$/.exec(n);
    if (f) { const bf = fs.readFileSync(`${WEB}/c${f[1]}.webm`), g = /bytes=(\d+)-(\d*)/.exec(r.request().headers().range || 'bytes=0-'), a = +g[1], z = g[2] ? +g[2] : bf.length - 1; return r.fulfill({ status: 206, headers: { 'content-type': 'video/webm', 'accept-ranges': 'bytes', 'content-range': `bytes ${a}-${z}/${bf.length}` }, body: bf.subarray(a, z + 1) }); }
    if (n.endsWith('/miniatura')) return r.fulfill({ contentType: 'image/jpeg', body: require('child_process').execFileSync('ffmpeg', ['-v', 'error', '-ss', u.searchParams.get('t'), '-i', `${WEB}/${u.searchParams.get('f').slice(0, 2)}.webm`, '-frames:v', '1', '-vf', 'scale=200:-2', '-f', 'mjpeg', '-']) });
    if (n.startsWith('/api/')) return r.fulfill({ status: 404, body: '{}' });
    const arq = path.join(path.resolve(SIS), n === '/' ? 'index.html' : n);
    return arq.startsWith(path.resolve(SIS)) && fs.existsSync(arq) ? r.fulfill({ path: arq }) : r.fulfill({ status: 404 });
  });
  const G = {}, s = (n) => p.screenshot({ path: `${O}${n}.jpg`, type: 'jpeg', quality: 93 });
  const q = async (n, sel) => { G[n] = await p.evaluate((s) => [...document.querySelectorAll(s)].map((e) => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map((v) => +v.toFixed(1)); }), sel); };
  if (modo === 'ed') { clips = tudo;
    await p.goto(U + 'editor.html'); await p.evaluate(() => localStorage.setItem('goat-servidor', location.origin)); await p.goto(U + 'editor.html#sessao=s&montagem=m1'); await p.reload(); await p.waitForTimeout(6000);
    await p.evaluate(() => { document.getElementById('toast').hidden = true; }); await p.evaluate(() => { document.querySelector('#scroller').scrollLeft = 420; }); await p.waitForTimeout(1500); await s('ed'); await q('video', '#preview'); await q('faixa', '#track > *'); console.log(await p.evaluate(() => document.querySelector('#tools').innerText));
  } else {
    await p.goto(U); await p.waitForTimeout(1500); console.log(await p.evaluate(() => document.getElementById('server-status').innerText));
    if (!cel) { await p.evaluate(() => document.getElementById('agenda').scrollIntoView({ block: 'start' })); await s('agenda'); }
    await p.evaluate(() => { document.getElementById('server-sessions').value = 's'; document.getElementById('server-follow').click(); });
    const olha = async (n) => { await p.waitForTimeout(3300); await p.evaluate(() => { document.getElementById('srv-status').textContent = 'Ao vivo · 1920×1080 · 60 fps'; document.getElementById('srv-clock').textContent = '15:52:07'; document.getElementById('srv-meter-text').textContent = 'Empolgação do áudio: +2 dB acima do normal da partida.'; document.getElementById('server-workspace').scrollIntoView({ block: 'start' }); window.scrollBy(0, -14); }); await s(n); };
    if (cel) { clips = tudo; await p.addStyleTag({ content: '#srv-mark{display:none!important}' }); await olha('cel1'); await p.evaluate(() => document.querySelector('#srv-clips').scrollIntoView({ block: 'start' })); await s('cel2'); }
    else {
      await p.addStyleTag({ content: '#server-workspace .clips{max-height:872px;overflow:hidden}' });
      await olha('ao0'); await q('video', '#srv-video'); await q('meter', '#server-workspace .meter'); await q('mtexto', '#srv-meter-text'); await q('placar', '#srv-placar'); await q('range', '#srv-sensitivity'); await q('valor', '#srv-sensitivity-value'); await q('marcar', '#srv-mark'); await q('resumo', '#srv-resumo,#srv-teaser');
      await p.setViewportSize({ width: 1440, height: 1900 }); await p.addStyleTag({ content: '#server-workspace .clips{max-height:none!important}' });
      const lista = async (n) => { await olha(n); await q(n, '#srv-clips > *'); await q(n + 'b', '#srv-clips button'); };
      clips = [...base, gol({ status: 'cortando', file: undefined })]; await lista('l1');
      clips = [...base, gol({})]; await lista('l2'); clips = [...base, gol(v('cortando'))]; await lista('l3'); clips = tudo; await lista('l4');
    }
  }
  fs.writeFileSync(`${O}geo-${modo}.json`, JSON.stringify(G)); console.log(JSON.stringify(G).slice(0, 2500)); await b.close();
})().catch((e) => { console.log('FALHOU', e.message.slice(0, 600)); process.exit(1); });
