// Põe (ou repõe) a ponte do Designer no producao-goat: republica exatamente o que está no ar lá mais api/designer.ts.
// Mexe em um site que não é este: rode só com autorização. Uso: VERCEL_TEAM=… node ferramentas/ponte.mjs
import fs from 'node:fs'; import { createHash } from 'node:crypto'; import { execFileSync } from 'node:child_process';
const q = '?teamId=' + process.env.VERCEL_TEAM, api = (m, u, b) => JSON.parse(execFileSync('curl', ['-sS', '--retry', '2', '-X', m, 'https://api.vercel.com' + u + q, '-H', 'content-type: application/json', ...(b ? ['--data-binary', '@-'] : [])], { input: b && JSON.stringify(b), maxBuffer: 2e8 }));
const vivo = () => api('GET', '/v4/aliases/producao-goat.vercel.app').deploymentId, id = vivo(), files = [];
const anda = (l, p) => { for (const x of l) { const n = [...p, x.name]; if (x.type === 'directory') anda(x.children, n); else { const data = api('GET', `/v7/deployments/${id}/files/${x.uid}`).data; if (createHash('sha1').update(Buffer.from(data, 'base64')).digest('hex') !== x.uid) throw new Error('arquivo não confere: ' + n.join('/')); files.push({ file: n.join('/'), data, encoding: 'base64' }); } } };
anda(api('GET', `/v6/deployments/${id}/files`).find(x => x.name === 'src').children, []); const antes = files.length, resto = files.filter(f => f.file !== 'api/designer.ts');
resto.push({ file: 'api/designer.ts', data: fs.readFileSync(new URL('../servidor/ponte/designer.ts', import.meta.url)).toString('base64'), encoding: 'base64' });
if (vivo() !== id) throw new Error('o producao-goat foi publicado agora mesmo por outra pessoa: rode de novo');
let d = api('POST', '/v13/deployments', { name: 'producao-goat', project: 'producao-goat', target: 'production', files: resto, projectSettings: { framework: null } }); if (d.error) throw new Error(d.error.message);
for (let i = 0; i < 40 && !['READY', 'ERROR', 'CANCELED'].includes(d.readyState); i++) { await new Promise(z => setTimeout(z, 2000)); d = api('GET', `/v13/deployments/${d.id}`); }
console.log(d.readyState, `${antes} arquivos antes, ${resto.length} agora; anterior: ${id}; no ar: ${vivo()}; nova: ${d.id}`);
