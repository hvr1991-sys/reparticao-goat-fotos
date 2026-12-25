// Teste da linha de comando de ponta a ponta, em pasta temporária e com registros isolados.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { execFileSync } from 'node:child_process'; import { RAIZ } from '../agente.mjs';
const T = fs.mkdtempSync(path.join(os.tmpdir(), 'cli-')), res = [], cli = (...a) => execFileSync('node', [path.join(RAIZ, 'cli.mjs'), ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
const t = (n, f) => { let ok = false, d = ''; try { const r = f(); ok = r !== false; d = typeof r === 'string' ? r : ''; } catch (e) { d = (e.stderr || e.message).toString().trim().split('\n').pop(); } res.push({ n, ok, d }); console.log(ok ? '  ok ' : 'FALHA', n, d); };
const P = path.join(T, 'p'), J = P + '/projeto.json', ler = () => JSON.parse(fs.readFileSync(J));
t('novo projeto na identidade livre', () => { cli('novo', P, '--identidade', 'livre', '--formato', 'quadrado', '--nome', 'Teste'); return ler().w === 1080 && ler().h === 1080 && ler().identidade === 'livre'; });
t('operações em lote', () => { cli('op', J, JSON.stringify([{ op: 'adicionar', camada: { nome: 'Título', tipo: 'texto', texto: 'Olá', x: 80, y: 120, tam: 260, fonte: 'Gloock', peso: 400, cor: '#1B2A22' } }, { op: 'pincelada', camada: 'Título', cor: '#E4B02D' }, { op: 'alinhar', camadas: ['Título'], h: 'centro' }])); return ler().camadas.length === 2; });
t('desfazer e refazer', () => { cli('desfazer', J); const a = ler().camadas.find(c => c.nome === 'Título').x; cli('refazer', J); return a === 80 && ler().camadas.find(c => c.nome === 'Título').x !== 80; });
t('árvore de camadas e histórico', () => /Título \[texto\]/.test(cli('camadas', J)) && cli('historico', J).length > 20);
t('operação inválida dá erro e não altera', () => { const a = fs.readFileSync(J, 'utf8'); try { cli('op', J, '[{"op":"nada"}]'); return false; } catch { return fs.readFileSync(J, 'utf8') === a; } });
t('final: PNG, PSD, relatório e reabertura', () => { cli('final', J, '--formatos', 'png,psd'); const r = JSON.parse(fs.readFileSync(P + '/relatorio.json')); return fs.existsSync(P + '/arte.psd') && fs.existsSync(P + '/arte.png') && JSON.stringify(r.psd).slice(0, 90); });
t('importar PSD como projeto', () => { cli('importar', P + '/arte.psd', T + '/q'); const d = JSON.parse(fs.readFileSync(T + '/q/projeto.json')); return d.camadas.some(c => c.tipo === 'texto' && c.texto === 'Olá'); });
t('render em JPG e WebP', () => { cli('render', J, '--formatos', 'jpg,webp', '--saida', 'x'); return fs.existsSync(P + '/x.jpg') && fs.existsSync(P + '/x.webp'); });
t('recorte por cor', () => { cli('recortar', P + '/arte.png', T + '/r.png', '--metodo', 'cor', '--cor', '#F4F1EA'); return fs.statSync(T + '/r.png').size > 500; });
t('identidades', () => /goat/.test(cli('identidade', 'listar')) && /livre/.test(cli('identidade', 'listar')));
t('consulta ao catálogo', () => { const x = cli('referencias', 'recorde número', '--n', '3'); return /Shalulile|Hoffenheim|Yazici/.test(x) && /[Nn]ão/.test(x); });
fs.rmSync(T, { recursive: true }); fs.writeFileSync(path.join(RAIZ, 'testes/resultado-cli.json'), JSON.stringify({ quando: new Date().toISOString(), ok: res.filter(r => r.ok).length, total: res.length, testes: res }, null, 1)); console.log(`${res.filter(r => r.ok).length}/${res.length}`); process.exit(res.every(r => r.ok) ? 0 : 1);
