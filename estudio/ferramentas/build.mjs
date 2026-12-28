// Gera dist/motor.js (motor empacotado) e site/ (editor publicável). Uso: npm run build
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), p = (...a) => path.join(R, ...a);
fs.mkdirSync(p('dist'), { recursive: true });
await build({ entryPoints: [p('motor/index.js')], bundle: true, minify: true, format: 'iife', outfile: p('dist/motor.js'), legalComments: 'eof' });
if (fs.existsSync(p('app/index.html'))) {
  fs.rmSync(p('site'), { recursive: true, force: true }); fs.mkdirSync(p('site/id'), { recursive: true });
  for (const f of fs.readdirSync(p('app'))) fs.cpSync(p('app', f), p('site', f), { recursive: true });
  fs.copyFileSync(p('dist/motor.js'), p('site/motor.js'));
  const ids = []; // identidades com arquivos copiados para o site
  for (const d of fs.readdirSync(p('identidades'))) { const f = p('identidades', d, 'identidade.json'); if (!fs.existsSync(f)) continue; const id = JSON.parse(fs.readFileSync(f)); if (id.privada) continue; for (const x of [...id.fontes, ...id.logos]) { const o = path.resolve(p('identidades', d), x.src), n = `id/${d}-${path.basename(o)}`; fs.copyFileSync(o, p('site', n)); x.src = n; const tt = x.ps && p('assets/fontes/para-photopea', x.ps + '.ttf'); if (tt && fs.existsSync(tt)) { x.ttf = `id/${d}-${x.ps}.ttf`; fs.copyFileSync(tt, p('site', x.ttf)); } } ids.push(id); }
  ids.sort((a, b) => ({ goat: 0, livre: 1 }[a.id] ?? 2) - ({ goat: 0, livre: 1 }[b.id] ?? 2)); fs.writeFileSync(p('site/identidades.json'), JSON.stringify(ids));
  const cat = p('editorial/referencias/catalogo.json'); fs.writeFileSync(p('site/referencias.json'), JSON.stringify(fs.existsSync(cat) ? JSON.parse(fs.readFileSync(cat)).map(r => ({ titulo: r.titulo, categoria: r.categoria, tags: r.tags, principios: r.analise.principios, nao_reproduzir: r.analise.nao_reproduzir, fonte: r.fonte })) : []));
  const { ESTILOS } = await import('../motor/estilos.js'); fs.writeFileSync(p('site/estilos.json'), JSON.stringify(Object.entries(ESTILOS).map(([id, s]) => ({ id, nome: s.nome, quando: s.quando }))));
  const reg = p('aprendizado/registros.jsonl'); fs.writeFileSync(p('site/licoes.json'), JSON.stringify(fs.existsSync(reg) ? fs.readFileSync(reg, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(l => l.tema).map(l => ({ texto: l.principio, tema: l.tema })) : []));
  const ls = p('assets/luts'); fs.mkdirSync(p('site/luts')); const luts = []; for (const f of fs.readdirSync(ls).filter(f => f.endsWith('.cube'))) { fs.copyFileSync(path.join(ls, f), p('site/luts', f)); luts.push(f); } fs.writeFileSync(p('site/luts.json'), JSON.stringify(luts));
}
console.log('ok:', (fs.statSync(p('dist/motor.js')).size / 1024 | 0) + ' KB motor');
