// API pública do motor (window.Estudio)
import * as P from './pixels.js'; import * as R from './render.js'; import * as O from './ops.js'; import { paraPsd, dePsd, blob, MODO_PSD } from './psd.js'; import { inspeciona, contraste } from './qa.js';
async function assetDe(bytes, nome = 'imagem', mime = '') {
  bytes = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes); const ext = (nome.split('.').pop() || '').toLowerCase(); mime ||= { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', cube: 'application/x-cube' }[ext] || 'image/png';
  if (ext === 'cube' || mime.includes('cube')) return { lut: P.parseCube(new TextDecoder().decode(bytes)), bytes, mime: 'application/x-cube', nome };
  let img; if (mime.includes('svg')) { const u = URL.createObjectURL(new Blob([bytes], { type: mime })), i = new Image(); await new Promise((ok, no) => { i.onload = ok; i.onerror = () => no(new Error('SVG inválido: ' + nome)); i.src = u; }); const w = i.naturalWidth || 1000, h = i.naturalHeight || 1000, k = Math.max(1, 1600 / Math.max(w, h)); img = R.novoCanvas(w * k, h * k); R.cx2(img).drawImage(i, 0, 0, img.width, img.height); URL.revokeObjectURL(u); }
  else { try { img = await createImageBitmap(new Blob([bytes], { type: mime })); } catch { throw new Error('Não consegui abrir a imagem: ' + nome); } }
  return { img, bytes, mime, nome, v: Date.now() % 1e7 };
}
async function exporta(doc, assets, tipo = 'png', { qualidade = .92, escala = 1, cache } = {}) {
  if (tipo === 'psd') { const r = await paraPsd(doc, assets); return { blob: new Blob([r.bytes], { type: 'image/vnd.adobe.photoshop' }), avisos: r.avisos }; }
  let c = R.renderiza(doc, assets, { escala, cache }); const mime = { png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp' }[tipo]; if (!mime) throw new Error('Formato não suportado: ' + tipo);
  if (tipo === 'jpg') { const f = R.novoCanvas(c.width, c.height), g = R.cx2(f); g.fillStyle = '#fff'; g.fillRect(0, 0, f.width, f.height); g.drawImage(c, 0, 0); c = f; } const b = await blob(c, mime, qualidade); if (b.type !== mime) throw new Error(`Este navegador não exporta ${tipo}`); return { blob: b, avisos: [] };
}
const Estudio = { ...P, ...R, ...O, P, R, O, paraPsd, dePsd, blob, assetDe, exporta, inspeciona, contraste, MODO_PSD };
if (typeof window !== 'undefined') window.Estudio = Estudio;
export default Estudio;
