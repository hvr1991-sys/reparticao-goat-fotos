// Fica no projeto producao-goat (api/designer.ts): empresta a ligação com o Claude ao Designer GOAT.
// A chave do Claude não sai de lá. Só entra quem tem a senha DG_PONTE do Designer (aqui vai apenas a assinatura dela).
import { createHash, timingSafeEqual } from "node:crypto";
const ASSINATURA = "a7f4dd60053b88f6e483e0a205645a721055bd4b98ce5e70e5d97d4bc541c24d";
const r = (o: unknown, status = 200) => Response.json(o, { status, headers: { "Cache-Control": "no-store" } });
export async function POST(req: Request): Promise<Response> {
  const h = createHash("sha256").update((req.headers.get("authorization") ?? "").replace(/^Bearer /, "")).digest();
  if (!timingSafeEqual(h, Buffer.from(ASSINATURA, "hex"))) return r({ ok: false }, 404);
  const b: any = await req.json().catch(() => ({}));
  if (!/^[0-9a-f]{8}-[0-9a-f-]{27}$/.test(b.pedido ?? "") || !/^[0-9a-f]{48}$/.test(b.token ?? "")) return r({ ok: false }, 400);
  const url = process.env.CLAUDE_ROUTINE_URL ?? "https://api.anthropic.com/v1/claude_code/routines/trig_011ECL5ETGdDRZAAsZq693it/fire", key = process.env.CLAUDE_ROUTINE_TOKEN;
  if (!key) return r({ ok: false, status: 401 });
  const x = await fetch(url, { method: "POST", headers: { Authorization: `Bearer ${key}`, "anthropic-version": "2023-06-01", "anthropic-beta": "experimental-cc-routine-2026-04-01", "Content-Type": "application/json" }, body: JSON.stringify({ text: `DESIGNER GOAT (site de artes): ${b.mudanca ? "MUDANÇA em arte já entregue" : "PEDIDO NOVO"}.\npedido=${b.pedido}\ntoken=${b.token}` }) }).catch(() => null);
  if (!x) return r({ ok: false, status: 0 });
  const j: any = await x.json().catch(() => ({}));
  return r({ ok: x.ok, status: x.status, sessao: j.claude_code_session_url ?? null });
}
