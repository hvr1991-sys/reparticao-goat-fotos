// Ponte do agente: abre o motor num Chromium sem tela e executa as operações de verdade.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
export const RAIZ = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
export function playwright() { for (const t of [() => require('playwright'), () => require('playwright-core'), () => createRequire(path.join(process.execPath, '../../lib/node_modules/'))('playwright')]) try { return t(); } catch {} throw new Error('Playwright não encontrado. Neste ambiente ele já vem instalado; em outro computador: npm i -g playwright && npx playwright install chromium'); }
const ler = f => JSON.parse(fs.readFileSync(f, 'utf8'));
export const identidades = () => fs.readdirSync(path.join(RAIZ, 'identidades')).filter(d => fs.existsSync(path.join(RAIZ, 'identidades', d, 'identidade.json')));
export function identidade(id) { const d = path.join(RAIZ, 'identidades', id || 'livre'); if (!/^[\w-]+$/.test(id || 'livre') || !fs.existsSync(path.join(d, 'identidade.json'))) throw new Error(`Identidade "${id}" não existe. Disponíveis: ${identidades().join(', ')}`); const o = ler(path.join(d, 'identidade.json')); for (const x of [...o.fontes, ...o.logos]) x.arquivo = path.resolve(d, x.src); return o; }

export class Estudio {
  static async abrir({ depurar = false } = {}) {
    const { chromium } = playwright(), e = new Estudio(); e.nav = await chromium.launch({ args: ['--disable-gpu', '--force-color-profile=srgb'] });
    e.pag = await e.nav.newPage(); e.erros = []; e.pag.on('pageerror', x => e.erros.push(x.message)); if (depurar) e.pag.on('console', m => console.error('[motor]', m.text()));
    await e.pag.setContent('<!doctype html><meta charset="utf-8"><title>motor</title>'); await e.pag.addScriptTag({ path: path.join(RAIZ, 'dist/motor.js') }); await e.pag.evaluate(() => { window.A = {}; window.D = null; }); e.fontes = new Set(); return e;
  }
  async fechar() { await this.nav.close(); }
  async fonte(f, base = RAIZ) { const arq = f.arquivo || path.resolve(base, f.src), k = `${f.familia}|${f.peso}|${arq}`; if (this.fontes.has(k)) return; await this.pag.evaluate(async ([f, b]) => { await Estudio.carregaFonte(f, Uint8Array.from(atob(b), c => c.charCodeAt(0)).buffer); }, [{ familia: f.familia, peso: f.peso, ps: f.ps, semCedilha: f.semCedilha, italico: f.italico }, fs.readFileSync(arq).toString('base64')]); this.fontes.add(k); }
  async asset(id, arq, extra = {}) { if (!fs.existsSync(arq)) throw new Error('Arquivo não encontrado: ' + arq); await this.pag.evaluate(async ([id, b, n, x]) => { A[id] = { ...await Estudio.assetDe(Uint8Array.from(atob(b), c => c.charCodeAt(0)), n), ...x }; }, [id, fs.readFileSync(arq).toString('base64'), path.basename(arq), extra]); }
  /** carrega documento, fontes, logos e imagens. `base` = pasta do projeto */
  async carregar(doc, base) {
    this.doc = doc; this.base = base; this.id = identidade(doc.identidade); await this.pag.evaluate(() => { window.A = {}; });
    for (const f of [...this.id.fontes, ...(doc.fontes || [])]) await this.fonte(f, base);
    const usados = new Set(); const v = o => { if (o && typeof o === 'object') { if (typeof o.asset === 'string') usados.add(o.asset); Object.values(o).forEach(v); } }; v(doc.camadas);
    for (const k of usados) { const a = (doc.assets || {})[k], l = this.id.logos.find(l => l.id === k); if (a) await this.asset(k, path.resolve(base, a.src), { ...(a.marca ? { marca: a.marca } : {}), nome: a.nome || path.basename(a.src) }); else if (l) await this.asset(k, l.arquivo, { marca: 'identidade' }); else throw new Error(`Imagem "${k}" não está em assets do projeto nem na identidade ${this.id.id}`); }
    this.doc = await this.pag.evaluate(d => { window.D = Estudio.normaliza(d); return D; }, doc); return this;
  }
  async exportar(tipo = 'png', op = {}) { const r = await this.pag.evaluate(async ([t, o]) => { const r = await Estudio.exporta(D, A, t, o), b = new Uint8Array(await r.blob.arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return { b: btoa(s), avisos: r.avisos }; }, [tipo, op]); return { bytes: Buffer.from(r.b, 'base64'), avisos: r.avisos }; }
  async inspecionar() { return this.pag.evaluate(id => Estudio.inspeciona(D, A, id), this.id); }
  /** reabre o PSD, recompõe a partir das camadas e mede a diferença para a arte */
  async conferirPsd(bytes) { return this.pag.evaluate(async b => { const r = await Estudio.dePsd(Uint8Array.from(atob(b), c => c.charCodeAt(0))); const x = Estudio.pega(Estudio.renderiza(D, A)).data, y = Estudio.pega(Estudio.renderiza(r.doc, r.assets)).data, z = r.composto ? Estudio.pega(r.composto).data : null; let s = 0, g = 0, sc = 0; for (let i = 0; i < x.length; i += 4) { let m = 0; for (let c = 0; c < 3; c++) { const d = Math.abs(x[i + c] - y[i + c]); s += d; m = Math.max(m, d); if (z) sc += Math.abs(x[i + c] - z[i + c]); } if (m > 24) g++; } const n = x.length / 4, t = { texto: 0, imagem: 0, inteligente: 0, forma: 0, ajuste: 0, grupo: 0, cor: 0, degrade: 0, mascara: 0, recortadas: 0, efeitos: 0, total: 0 }; for (const { L } of Estudio.percorre(r.doc.camadas)) { t.total++; t[L.tipo]++; if (L.inteligente) t.inteligente++; if (L.mascara) t.mascara++; if (L.recortar) t.recortadas++; if (L.efeitos) t.efeitos++; } return { difMedia: +(s / n / 3).toFixed(3), pixelsDiferentes: +(g / n * 100).toFixed(2), difComposto: +(sc / n / 3).toFixed(4), camadas: t, avisos: r.avisos, textos: [...Estudio.percorre(r.doc.camadas)].filter(q => q.L.tipo === 'texto').map(q => q.L.texto ?? q.L.trechos.map(s => s.t).join('')) }; }, Buffer.from(bytes).toString('base64')); }
  async importarPsd(arq, pasta) { const r = await this.pag.evaluate(async ([b, n]) => { const r = await Estudio.dePsd(Uint8Array.from(atob(b), c => c.charCodeAt(0)), n), o = {}; for (const [k, a] of Object.entries(r.assets)) { let s = ''; for (let i = 0; i < a.bytes.length; i += 32768) s += String.fromCharCode(...a.bytes.subarray(i, i + 32768)); o[k] = { b: btoa(s), nome: a.nome }; } return { doc: r.doc, o, avisos: r.avisos }; }, [fs.readFileSync(arq).toString('base64'), path.basename(arq)]); fs.mkdirSync(path.join(pasta, 'assets'), { recursive: true }); r.doc.assets = {}; for (const [k, a] of Object.entries(r.o)) { const ext = path.extname(a.nome || '.png').replace(/[^\w.]/g, '') || '.png', f = `assets/${k}${ext}`; fs.writeFileSync(path.join(pasta, f), Buffer.from(a.b, 'base64')); r.doc.assets[k] = { src: f, nome: a.nome }; } fs.writeFileSync(path.join(pasta, 'projeto.json'), JSON.stringify(r.doc, null, 1)); return r; }
}
export const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
/** renderiza, inspeciona, exporta, reabre o PSD e grava tudo na pasta do projeto */
export async function produzir(est, doc, pasta, { formatos = ['png', 'psd'], nome = 'arte' } = {}) {
  fs.mkdirSync(pasta, { recursive: true }); await est.carregar(doc, pasta); fs.writeFileSync(path.join(pasta, 'projeto.json'), JSON.stringify(est.doc, null, 1)); const rel = { quando: new Date().toISOString(), arquivos: {}, qa: await est.inspecionar() };
  for (const f of formatos) { const r = await est.exportar(f), a = path.join(pasta, `${nome}.${f}`); fs.writeFileSync(a, r.bytes); rel.arquivos[f] = { bytes: r.bytes.length, avisos: r.avisos }; if (f === 'psd') rel.psd = await est.conferirPsd(r.bytes); }
  fs.writeFileSync(path.join(pasta, 'relatorio.json'), JSON.stringify(rel, null, 1)); return rel;
}
