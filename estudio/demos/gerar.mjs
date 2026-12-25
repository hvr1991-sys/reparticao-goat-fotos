// Demonstrações do estúdio. Uso: node estudio/demos/gerar.mjs [filtro]
import path from 'node:path'; import fs from 'node:fs'; import { Estudio, produzir, RAIZ } from '../agente.mjs';
const Y = '#FFD318', K = '#08080A', W = '#FFFFFF', G = '#B3B3B3', BC = 'Barlow Condensed', GK = { fonte: 'Goatsark', peso: 400 }, F = '../../../fotos/', DV = '../../assets/derivados/', FT = '../../assets/fontes/';
const t = (nome, texto, x, y, tam, o = {}) => ({ nome, tipo: 'texto', texto, x, y, tam, fonte: BC, peso: 700, cor: W, ...o });
const img = (nome, asset, x, y, w, h, o = {}) => ({ nome, tipo: 'imagem', asset, x, y, w, h, ...o }), ret = (nome, x, y, w, h, preench, o = {}) => ({ nome, tipo: 'forma', forma: 'ret', x, y, w, h, preench, ...o });
const grupo = (nome, camadas, o = {}) => ({ nome, tipo: 'grupo', camadas, ...o }), aj = (nome, ajuste, o = {}) => ({ nome, tipo: 'ajuste', ajuste, ...o }), escuro = (nome, de, ate, cor = K, o = {}) => ({ nome, tipo: 'cor', cor, mascara: { tipo: 'degrade', de: ate, ate: de }, ...o });
const logo = (x, y, w, id = 'logo-amarelo') => img('Logo Canal GOAT', id, x, y, w, w * 555 / 911), feed = (nome, camadas, assets = {}, o = {}) => ({ versao: 1, nome, w: 1080, h: 1350, fundo: K, identidade: 'goat', fontes: [], assets, camadas, ...o });
const f1 = 'fotos/993a165c-a39a-49dd-a8f7-65f5154e0881-j421/'.replace('fotos/', F), P = {};

// 1. Dia de jogo: a bandeira da torcida já diz o nome do mandante; a arte só completa a frase.
{ const s = .58, ox = -700, oy = -6;
  P['01-dia-de-jogo'] = feed('Dia de jogo · Hertha x Karlsruher', [
    grupo('Fundo', [img('Torcida', 'torcida', ox, oy, 3500 * s, 2332 * s), aj('Torcida sem cor', { tipo: 'matiz-saturacao', saturacao: -72 }), aj('Torcida escura', { tipo: 'curvas', pontos: [[0, 0], [70, 14], [160, 52], [255, 92]] }), escuro('Escurece topo', [0, 420], [0, 0], K, { opac: .8 }), escuro('Escurece base', [0, 820], [0, 1120])]),
    t('Data', '28.11', 1030, 150, 440, { alinhar: 'direita', cor: Y, tracking: -10 }),
    grupo('Bandeira', [img('Bandeira do Hertha', 'bandeira', ox + 1100 * s, oy + 420 * s, 2150 * s, 1400 * s, { efeitos: { sombra: { cor: '#000000', ang: 90, dist: 26, tam: 60, opac: .75 } } }), aj('Contraste do tecido', { tipo: 'curvas', pontos: [[0, 0], [64, 52], [190, 205], [255, 255]] }, { recortar: true })]),
    t('Dia', 'SÁBADO', 1026, 66, 70, { peso: 400, alinhar: 'direita', tracking: 20 }),
    t('Adversário', 'X KARLSRUHER', 54, 1080, 208, { ...GK, w: 972, ajustar: 'largura', trechos: [{ t: 'X ', cor: Y }, { t: 'KARLSRUHER' }] }),
    t('Competição', '2. BUNDESLIGA', 54, 1262, 34, { peso: 500, tracking: 120, cor: G }), logo(906, 1226, 120)],
    { torcida: { src: F + 'oficial-hertha-berlim-202611251428/1.jpg' }, bandeira: { src: DV + 'hertha-bandeira.png' } }); }

// 2. Número protagonista: o 73 é a janela para a foto do título.
P['02-numero'] = feed('73 pontos', [
  grupo('Número', [t('73', '73', 540, 60, 1200, { alinhar: 'centro', cor: Y, tracking: -14 }), img('Festa do título', 'festa', -330, 10, 1590, 1060, { recortar: true }), aj('Foto com mais corte', { tipo: 'curvas', pontos: [[0, 0], [60, 42], [180, 205], [255, 255]] }, { recortar: true })], { mescla: 'normal' }),
  t('Pontos', 'PONTOS', 54, 962, 132, { ...GK, cor: Y }), t('Campanha', '21 VITÓRIAS\n10 EMPATES\n7 DERROTAS', 1026, 956, 47, { alinhar: 'direita', peso: 500, entrelinha: 1.08 }),
  ret('Fio', 54, 1110, 972, 3, Y), t('Frase', 'Novorizontino, *campeão da Série B 2026*', 54, 1146, 56, { peso: 300, destaque: { peso: 700 } }),
  t('Título', 'Primeiro título nacional do clube', 54, 1206, 38, { peso: 400, cor: G }), logo(906, 1226, 120)], { festa: { src: f1 + '3.jpg' } });

// 3. Apresentação de atleta: nome na vertical, do tamanho da arte, e o jogador na frente.
{ const w = 830, h = w * 2178 / 1268;
  P['03-apresentacao'] = feed('Mateo Retegui · Al Qadsiah', [
    { nome: 'Luz do fundo', tipo: 'degrade', estilo: 'radial', cx: .68, cy: .36, escala: 1.3, cores: [[0, '#FFE470'], [.55, Y], [1, '#F0B800']] },
    t('Retegui', 'RETEGUI', 0, 0, 470, { ...GK, rot: -90, w: 1090, ajustar: 'largura', tamMax: 700, cor: K, tracking: -8, decorativo: true, _v: [176, 599] }),
    grupo('Atleta', [img('Sombra no fundo', 'retegui', 330, 190, w, h, { opac: .35, mescla: 'multiplicar', efeitos: { sobreporCor: { cor: '#7A4A00' } }, filtros: [{ tipo: 'desfoque', raio: 28 }] }), img('Mateo Retegui', 'retegui', 300, 176, w, h, { borda: { contrair: 1, suavizar: .6, descontaminar: 3 } }), aj('Recorte de luz', { tipo: 'curvas', pontos: [[0, 0], [70, 58], [185, 200], [255, 255]] }, { recortar: true })]),
    escuro('Base escura', [0, 980], [0, 1190]),
    t('Nome', 'MATEO *RETEGUI*', 1026, 1192, 56, { ...GK, alinhar: 'direita', destaque: { cor: Y } }), t('Clube', 'ATACANTE DO AL QADSIAH', 1026, 1262, 36, { alinhar: 'direita', peso: 500, tracking: 60 }), logo(54, 1196, 150)],
    { retegui: { src: DV + 'retegui-borda-limpa.png' } }); }

// 4. Campeão: o ano atrás da taça, o grito na frente.
{ const s = .52, ox = -1130 * s, oy = -210 * s;
  P['04-campeao'] = feed('Novorizontino campeão', [
    img('Time com a taça', 'time', ox, oy, 4200 * s, 2800 * s),
    { nome: 'Céu fechado', tipo: 'degrade', ang: 90, cores: [[0, '#0B1A3A', 0], [.46, '#0B1A3A', 0], [.62, '#0B1A3A', .9], [1, '#050B1C', .97]], mescla: 'multiplicar' },
    t('2026', '2026', 40, 250, 620, { alinhar: 'centro', cor: Y, w: 1000, ajustar: 'largura', tracking: -10, decorativo: true, mascara: { tipo: 'degrade', de: [0, 560], ate: [0, 740] } }),
    img('Taça e braços', 'taca', ox + 1300 * s, oy + 200 * s, 1500 * s, 1600 * s, { mascara: { tipo: 'degrade', de: [0, 620], ate: [0, 700] }, efeitos: { sombra: { cor: '#02060F', ang: 90, dist: 14, tam: 34, opac: .6 } } }),
    aj('Cor geral', { tipo: 'curvas', pontos: [[0, 0], [60, 46], [190, 205], [255, 255]] }), escuro('Base escura', [0, 860], [0, 1160]),
    t('Campeão', 'CAMPEÃO', 54, 1030, 300, { fonte: 'Goatsark', peso: 400, w: 972, ajustar: 'largura' }), t('Clube', 'NOVORIZONTINO', 54, 1230, 50, { ...GK, cor: Y }), t('Competição', 'BRASILEIRÃO SÉRIE B', 54, 1284, 32, { peso: 400, tracking: 70 }), logo(906, 1226, 120)],
    { time: { src: f1 + '2.jpg' }, taca: { src: DV + 'novorizontino-taca-bracos.png' } }); }

// 5. Tabela densa: a barra de cada linha é a própria pontuação.
{ const L = [['Novorizontino', 73, 21, 10, 7, 67, 32], ['Juventude', 71, 20, 11, 7, 51, 26], ['Vila Nova', 66, 19, 9, 10, 53, 39], ['Fortaleza', 65, 17, 14, 7, 45, 33], ['Criciúma', 62, 18, 8, 12, 38, 32], ['Atlético-GO', 61, 16, 13, 9, 46, 35], ['CRB', 59, 17, 8, 13, 58, 52], ['Goiás', 58, 17, 7, 14, 39, 44], ['Sport', 58, 15, 13, 10, 53, 42], ['Operário-PR', 57, 16, 9, 13, 51, 50], ['São Bernardo', 53, 14, 11, 13, 54, 44], ['Botafogo-SP', 51, 14, 9, 15, 45, 41], ['Athletic', 48, 11, 15, 12, 46, 46], ['Cuiabá', 47, 11, 14, 13, 34, 33], ['Náutico', 46, 12, 10, 16, 41, 51], ['Ceará', 44, 11, 11, 16, 39, 48], ['Avaí', 43, 12, 7, 19, 37, 47], ['Londrina', 35, 9, 8, 21, 47, 59], ['América-MG', 29, 8, 5, 25, 27, 57], ['Ponte Preta', 15, 3, 6, 29, 21, 81]];
  for (const [n, p, v, e, d] of L) if (p !== 3 * v + e || v + e + d !== 38) throw new Error('Conta não fecha: ' + n);
  const y0 = 250, a = 47.5, cs = [], X = [660, 740, 820, 900, 1012]; L.forEach((l, i) => { const y = y0 + i * a + (i >= 4 ? 8 : 0) + (i >= 16 ? 8 : 0), sobe = i < 4, cai = i > 15, c = i === 0 ? K : W; cs.push(grupo(`${i + 1}. ${l[0]}`, [ret('Barra ' + l[0], 54, y, 972 * l[1] / 73, a - 5, i === 0 ? Y : sobe ? '#5C4C0C' : cai ? '#5A1D18' : '#242427'), t('Pos ' + l[0], String(i + 1), 100, y + 11, 30, { alinhar: 'direita', peso: 500, cor: i === 0 ? K : sobe || cai ? W : G }), t('Time ' + l[0], l[0], 122, y + 9.5, 35, { peso: sobe ? 700 : 600, cor: c }), t('Pts ' + l[0], String(l[1]), 560, y + 8, 38, { alinhar: 'direita', cor: i === 0 ? K : sobe ? Y : W }), ...[l[2], l[3], l[4], l[5] - l[6]].map((v, k) => t(['V ', 'E ', 'D ', 'SG '][k] + l[0], (k === 3 && v > 0 ? '+' : '') + String(v).replace('-', '−'), k === 3 ? X[4] : X[k] , y + 11, 30, { alinhar: 'direita', peso: 400, cor: c }))])); });
  P['05-tabela'] = feed('Série B 2026 · classificação final', [{ nome: 'Fundo', tipo: 'degrade', ang: 90, cores: [[0, '#0C0C0E'], [1, '#161618']] },
    t('Título', 'SÉRIE B *COMO TERMINOU*', 54, 72, 104, { ...GK, w: 972, ajustar: 'largura', destaque: { cor: Y } }), t('Legenda sobe', 'AMARELO: SOBE PARA A SÉRIE A', 54, 164, 31, { peso: 500, cor: Y, tracking: 20 }), t('Legenda cai', 'VERMELHO: CAI PARA A SÉRIE C', 450, 164, 31, { peso: 500, cor: '#F04438', tracking: 20 }),
    grupo('Cabeçalho', [['PTS', 560], ['V', X[0]], ['E', X[1]], ['D', X[2]], ['SALDO', X[4]]].map(([n, x]) => t('Col ' + n, n, x, 216, 30, { alinhar: 'direita', peso: 500, cor: G }))), grupo('Tabela', cs),
    t('Nota', '3º e 4º subiram nos playoffs de acesso. Barra = pontos.', 54, 1256, 32, { peso: 400, cor: G }), logo(906, 1226, 120)]); }

// 6. Capa minimalista, identidade livre: silêncio, papel e uma foto.
P['06-capa'] = { ...feed('Capa · Antes do jogo', [
  img('Gramado', 'gramado', -30, 610, 1470, 1470 * 2768 / 4500), aj('Verde contido', { tipo: 'matiz-saturacao', saturacao: -12, faixas: { verdes: { saturacao: -22, luminosidade: -6 } } }, { recortar: true }), escuro('Grama mais funda', [0, 1130], [0, 1300], '#0E1F10', { opac: .72, mescla: 'multiplicar' }),
  t('Título', 'Antes\ndo jogo', 60, 76, 282, { fonte: 'Gloock', peso: 400, cor: '#17211A', entrelinha: .86, tracking: -18 }),
  t('Chamada', 'O gramado, o vestiário e a luz:\nquem trabalha para a bola rolar.', 60, 1224, 38, { fonte: 'Instrument Sans', peso: 400, cor: '#F3EFE4', entrelinha: 1.3 })], { gramado: { src: F + 'f5e82219-1078-40b3-ac9b-f186e8880c51-j40/1.jpg' } },
  { identidade: 'livre', fundo: '#EDE8DA', fontes: [{ familia: 'Gloock', peso: 400, ps: 'Gloock-Regular', src: FT + 'Gloock-Regular.ttf' }, { familia: 'Instrument Sans', peso: 400, ps: 'InstrumentSans-Regular', src: FT + 'InstrumentSans-Regular.ttf' }] }) };

// 7. Carrossel: um fio amarelo atravessa os três quadros.
{ const abra = 'fotos/382526f7-de1a-402f-b53b-d4969c321eda-j210/1.png'; const fio = (n, y) => ret('Fio contínuo', n === 1 ? 54 : 0, y, n === 1 ? 1026 : n === 3 ? 850 : 1080, 6, Y);
  P['07-carrossel-1'] = feed('Carrossel 1', [img('Comemoração', 'gol', -190, -20, 1472, 1472 * 854 / 1280), aj('Mais corte', { tipo: 'curvas', pontos: [[0, 0], [70, 44], [180, 190], [255, 250]] }), escuro('Base escura', [0, 640], [0, 1040]), t('Título', 'O ATAQUE QUE\n*FEZ O CAMPEÃO*', 54, 940, 150, { ...GK, entrelinha: 1.0, w: 972, ajustar: 'largura', destaque: { cor: Y } }), fio(1, 1206), t('Apoio', 'Novorizontino na Série B 2026', 54, 1248, 44, { peso: 400 }), logo(906, 1232, 120)], { gol: { src: '../../../' + abra } });
  const pts = (nome, n, x, y, cor, cols = 17) => ({ nome, tipo: 'grupo', camadas: Array.from({ length: n }, (_, i) => ({ nome: `${nome} ${i + 1}`, tipo: 'forma', forma: 'elipse', x: x + i % cols * 57.6, y: y + Math.floor(i / cols) * 57.6, w: 46, h: 46, preench: cor })) });
  P['07-carrossel-2'] = feed('Carrossel 2', [{ nome: 'Fundo', tipo: 'cor', cor: '#0E0E10' }, t('67', '67', 54, 64, 420, { cor: Y, tracking: -10 }), t('Gols feitos', 'GOLS\n*FEITOS*', 470, 214, 100, { entrelinha: .92, peso: 300, destaque: { peso: 700 } }), pts('Gol feito', 67, 54, 410, Y), t('32', '32', 54, 716, 420, { tracking: -10 }), t('Gols sofridos', 'GOLS\n*SOFRIDOS*', 470, 866, 100, { entrelinha: .92, peso: 300, destaque: { peso: 700 } }), pts('Gol sofrido', 32, 54, 1062, W), fio(2, 1206), t('Apoio', 'Mais que o dobro do que levou', 54, 1248, 44, { peso: 400 }), logo(906, 1232, 120)]);
  const bar = (nome, y, partes, k = 44) => { let x = 54; return partes.map(([n, cor, rot, ct]) => { const g = grupo(`${nome} ${rot}`, [ret(`Barra ${nome} ${rot}`, x, y, n * k - 6, 150, cor), t(`Valor ${nome} ${rot}`, String(n), x + 22, y + 32, 124, { cor: ct })]); x += n * k; return g; }); };
  P['07-carrossel-3'] = feed('Carrossel 3', [{ nome: 'Fundo', tipo: 'cor', cor: '#0E0E10' }, t('Título', 'DOIS NOMES,\n*29 DOS 67 GOLS*', 54, 76, 150, { ...GK, entrelinha: 1.05, w: 972, ajustar: 'largura', destaque: { cor: Y } }), t('Robson', 'ROBSON', 54, 478, 88), ...bar('Robson', 572, [[17, Y, 'gols', K]]), t('Rótulo Robson', '17 gols', 54, 748, 40, { peso: 400, cor: G }), t('Rômulo', 'RÔMULO', 54, 868, 88), ...bar('Rômulo', 962, [[12, Y, 'gols', K], [10, '#D0D0D0', 'assistências', K]]), t('Rótulo gols Rômulo', '12 gols', 54, 1138, 40, { peso: 400, cor: G }), t('Rótulo assistências Rômulo', '10 assistências', 582, 1138, 40, { peso: 400, cor: G }), fio(3, 1206), t('Apoio', 'Rômulo somou 22 participações diretas', 54, 1248, 44, { peso: 400 }), logo(906, 1232, 120)]); }

// 8. Campanha fora do esporte: a informação da feira está nas lombadas dos livros.
{ const B = 1218, lb = (nome, x, w, h, cor, txt, o = {}) => { const { rot = 0, extra = [], ...tx } = o, tam = tx.tam || 90; return grupo(nome, [ret('Lombada ' + nome, x, B - h, w, h, cor, { raio: [6, 6, 0, 0] }), ret('Dobra ' + nome, x + w - 9, B - h, 9, h, '#000000', { opac: .14 }), ...extra, { nome: 'Texto ' + nome, tipo: 'texto', texto: txt, _v: [x + w / 2, B - h / 2 + (tx.dy || 0)], tam, rot: -90, alinhar: 'esquerda', ...tx }], rot ? {} : {}); };
  const fs8 = [['Gloock', 400, 'Gloock-Regular'], ['Big Shoulders', 700, 'BigShoulders-Bold'], ['Bricolage Grotesque', 700, 'BricolageGrotesque-Bold'], ['Bricolage Grotesque', 400, 'BricolageGrotesque-Regular'], ['Instrument Serif', 400, 'InstrumentSerif-Regular'], ['Young Serif', 400, 'YoungSerif-Regular']].map(([familia, peso, ps]) => ({ familia, peso, ps, src: FT + ps + '.ttf' }));
  P['08-campanha-feira'] = { ...feed('Campanha · Feira do Livro (evento fictício)', [
    t('Título', 'Puxe um', 60, 78, 250, { fonte: 'Gloock', peso: 400, cor: '#1D1B4B', w: 960, ajustar: 'largura', tamMax: 250, tracking: -14 }),
    ret('Prateleira', 0, B, 1080, 26, '#1D1B4B'),
    lb('Feira', 60, 172, 860, '#E4432D', 'FEIRA DO LIVRO', { fonte: 'Big Shoulders', peso: 700, tam: 158, cor: '#FFF4DF' }),
    lb('Data', 240, 108, 700, '#1D1B4B', '12 a 21 de março', { fonte: 'Instrument Serif', peso: 400, tam: 92, cor: '#FFC845' }),
    lb('Horário', 356, 84, 620, '#FFC845', 'das 10h às 21h', { fonte: 'Bricolage Grotesque', peso: 700, tam: 56, cor: '#1D1B4B' }),
    lb('Local', 448, 150, 780, '#2F7D6B', 'Praça da Matriz', { fonte: 'Young Serif', peso: 400, tam: 92, cor: '#FFF4DF' }),
    lb('Entrada', 606, 96, 560, '#F4A7B9', 'ENTRADA LIVRE', { fonte: 'Big Shoulders', peso: 700, tam: 78, cor: '#1D1B4B' }),
    { ...lb('Troca', 0, 118, 690, '#4A6FE3', 'traga um, leve outro', { fonte: 'Bricolage Grotesque', peso: 700, tam: 62, cor: '#FFF4DF' }), _inclina: [806, -10] },
    t('Assinatura', 'Evento fictício, peça de demonstração', 60, 1278, 32, { fonte: 'Bricolage Grotesque', peso: 400, cor: '#1D1B4B' })], {},
    { identidade: 'livre', fundo: '#F6E9CF', fontes: fs8 }) }; }
const medidas = { '1.png': null }; export { P };

if (process.argv[1].endsWith('gerar.mjs')) {
  const q = process.argv[2] || '', nomes = Object.keys(P).filter(k => k.includes(q)); const roda = async lista => { const e = await Estudio.abrir(); for (const k of lista) { try { const d = P[k], pasta = path.join(RAIZ, 'projetos', k); fs.mkdirSync(pasta, { recursive: true });
    for (const f of d.fontes) await e.fonte(f, pasta); // textos de lombada: centraliza depois de medir
    const fix = async ls => { for (const L of ls) { if (L._v) { const m = await e.pag.evaluate(l => { const t = Estudio.layoutTexto(l); return [t.w, t.h, t.cap]; }, { ...L, x: 0, y: 0 }); L.x = L._v[0] - m[0] / 2; L.y = L._v[1] - m[1] / 2; delete L._v; delete L.dy; } if (L.camadas) await fix(L.camadas); } }; await fix(d.camadas);
    for (const L of d.camadas) if (L._inclina) { const [x, g] = L._inclina, R = L.camadas; delete L._inclina; const px = g > 0 ? x + 118 : x, py = 1218, a = g * Math.PI / 180; for (const c of R) { const w = c.w ?? 0, h = c.h ?? 0, md = c.tipo === 'texto' ? await e.pag.evaluate(l => { const t = Estudio.layoutTexto(l); return [t.w, t.h]; }, c) : [w, h]; const cx = c.x + x + md[0] / 2 - px, cy = c.y + md[1] / 2 - py; c.x = px + cx * Math.cos(a) - cy * Math.sin(a) - md[0] / 2; c.y = py + cx * Math.sin(a) + cy * Math.cos(a) - md[1] / 2; c.rot = (c.rot || 0) + g; } }
    const r = await produzir(e, d, pasta); console.log(`\n${k}: ${r.qa.erros} erros, ${r.qa.avisos} avisos · PSD ${r.psd.camadas.total} camadas, dif ${r.psd.difMedia}, ${r.psd.pixelsDiferentes}%`); for (const i of r.qa.itens) console.log('  ', i.nivel, i.regra, i.camada || '', i.msg); r.arquivos.psd.avisos.forEach(a => console.log('   psd:', a)); } catch (x) { console.log(k, 'FALHOU', x.message.slice(0, 400)); } } await e.fechar(); };
  const n = 4; await Promise.all(Array.from({ length: n }, (_, i) => nomes.filter((_, j) => j % n === i)).filter(l => l.length).map(roda));
}
