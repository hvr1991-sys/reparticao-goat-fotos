// Notificações no celular e no computador (Web Push), sem biblioteca: assinatura VAPID (RFC 8292) e corpo cifrado (RFC 8291).
import { q } from "./_base.js";
type B = Uint8Array<ArrayBuffer>;
const te = new TextEncoder(), sub = crypto.subtle, EC = { name: "ECDH", namedCurve: "P-256" };
export const b64 = (b: ArrayBuffer | Uint8Array) => Buffer.from(b as Uint8Array).toString("base64url"), de64 = (s: string): B => new Uint8Array(Buffer.from(s, "base64url"));
const junta = (...l: Uint8Array[]): B => new Uint8Array(Buffer.concat(l));
const hkdf = async (sal: B, ikm: B, info: Uint8Array, n: number) => new Uint8Array(await sub.deriveBits({ name: "HKDF", hash: "SHA-256", salt: sal, info: info as B }, await sub.importKey("raw", ikm, "HKDF", false, ["deriveBits"]), n * 8));

/** corpo cifrado só para o aparelho que tem p256dh e auth. `fixo` existe para conferir com o exemplo da norma */
export async function cifra(texto: string, p256dh: string, auth: string, fixo?: { sal: B; par: CryptoKeyPair }) {
  const ua = de64(p256dh), sal = fixo?.sal ?? crypto.getRandomValues(new Uint8Array(16)), par = fixo?.par ?? await sub.generateKey(EC, true, ["deriveBits"]) as CryptoKeyPair, as = new Uint8Array(await sub.exportKey("raw", par.publicKey));
  const segredo = new Uint8Array(await sub.deriveBits({ name: "ECDH", public: await sub.importKey("raw", ua, EC, false, []) }, par.privateKey, 256)), ikm = await hkdf(de64(auth), segredo, junta(te.encode("WebPush: info\0"), ua, as), 32);
  const chave = await sub.importKey("raw", await hkdf(sal, ikm, te.encode("Content-Encoding: aes128gcm\0"), 16), "AES-GCM", false, ["encrypt"]), iv = await hkdf(sal, ikm, te.encode("Content-Encoding: nonce\0"), 12);
  return junta(sal, new Uint8Array([0, 0, 16, 0, as.length]), as, new Uint8Array(await sub.encrypt({ name: "AES-GCM", iv }, chave, junta(te.encode(texto), new Uint8Array([2])))));
}

/** par de chaves do site: nasce no primeiro uso e fica só no banco */
async function chaves(): Promise<{ publica: string; privada: JsonWebKey }> {
  const le = async () => (await q("select valor from dg_config where nome = 'vapid'"))[0]?.valor; let v = await le();
  if (!v) { const p = await sub.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]) as CryptoKeyPair; await q("insert into dg_config (nome, valor) values ('vapid', $1) on conflict do nothing", [JSON.stringify({ publica: b64(await sub.exportKey("raw", p.publicKey)), privada: await sub.exportKey("jwk", p.privateKey) })]); v = await le(); }
  return JSON.parse(v);
}
export const chavePublica = async () => (await chaves()).publica;

/** só os serviços de aviso dos navegadores: Chrome e Android, Safari e iPhone, Firefox, Edge */
export const enderecoBom = (e: unknown): e is string => { try { const u = new URL(String(e)); return u.protocol === "https:" && !u.port && !u.username && String(e).length < 1200 && (u.hostname === "fcm.googleapis.com" || /\.(push\.apple\.com|push\.services\.mozilla\.com|notify\.windows\.com)$/.test(u.hostname)); } catch { return false; } };

/** avisa os aparelhos da pessoa. Nunca derruba quem chamou; aparelho que não existe mais sai da lista */
export async function avisa(usuario: string | null, aviso: { titulo: string; texto: string; url: string; tag?: string }, so?: string) {
  if (!usuario) return 0;
  try {
    const l = (await q("select endpoint, p256dh, auth from dg_avisos where usuario = $1", [usuario])).filter((x) => !so || x.endpoint === so); if (!l.length) return 0;
    const k = await chaves(), assina = await sub.importKey("jwk", k.privada, { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
    const r = await Promise.all(l.map(async (x) => {
      try {
        const m = b64(te.encode(JSON.stringify({ typ: "JWT", alg: "ES256" }))) + "." + b64(te.encode(JSON.stringify({ aud: new URL(x.endpoint).origin, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: "https://designer-goat.vercel.app" })));
        const jwt = m + "." + b64(await sub.sign({ name: "ECDSA", hash: "SHA-256" }, assina, te.encode(m)));
        const z = await fetch(x.endpoint, { method: "POST", redirect: "error", signal: AbortSignal.timeout(6000), headers: { Authorization: `vapid t=${jwt}, k=${k.publica}`, "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream", TTL: "86400", Urgency: "high" }, body: await cifra(JSON.stringify(aviso), x.p256dh, x.auth) });
        if (z.status === 404 || z.status === 410) await q("delete from dg_avisos where endpoint = $1", [x.endpoint]); else if (!z.ok) console.error("aviso", new URL(x.endpoint).hostname, z.status);
        return z.ok;
      } catch (e) { console.error("aviso", (e as Error).name); return false; }
    }));
    return r.filter(Boolean).length;
  } catch (e) { console.error("avisos", (e as Error).message); return 0; }
}
