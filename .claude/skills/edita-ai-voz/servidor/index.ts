// Edita Aí Voz — servidor MCP (conector do Claude) que gera narração para o app Edita Aí.
// Ferramentas: "vozes" (lista as vozes pt-BR) e "narrar" (texto -> MP3 em base64).
// Motor: Google Cloud Text-to-Speech (oficial). Segredo GOOGLE_TTS_KEY na função.
// Sem a chave, "narrar" devolve um tom de teste (para conferir o caminho app -> conector -> áudio).
// Segredo opcional EDITA_VOZ_CHAVE: se existir, a URL do conector precisa terminar com ?chave=<valor>.

const KEY = Deno.env.get("GOOGLE_TTS_KEY") ?? "";
const CHAVE = Deno.env.get("EDITA_VOZ_CHAVE") ?? "";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS, DELETE" };
const VOZ_PADRAO = { feminina: "pt-BR-Chirp3-HD-Leda", masculina: "pt-BR-Chirp3-HD-Charon" };

const TOOLS = [
  {
    name: "vozes",
    description: "Lista as vozes de narração em português do Brasil disponíveis no Edita Aí Voz. Devolve JSON {vozes:[{nome, genero, tipo}], motor}.",
    inputSchema: { type: "object", properties: {} },
  },
  {
    name: "narrar",
    description: "Gera a narração de um texto em português do Brasil e devolve o áudio. Devolve JSON {mimeType, content (MP3 em base64), caracteres, voz, teste}. Use um texto por cena.",
    inputSchema: {
      type: "object",
      properties: {
        texto: { type: "string", description: "Texto a ser lido, até 4500 caracteres." },
        voz: { type: "string", description: "Nome de uma voz de 'vozes', ou 'feminina' / 'masculina'." },
        velocidade: { type: "number", description: "0.75 a 1.5; 1 = normal." },
      },
      required: ["texto"],
    },
  },
];

function b64(bytes: Uint8Array) {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}
// Tom de teste (WAV mono 16 kHz) quando ainda não há chave do Google
function tomTeste(seg: number) {
  const sr = 16000, n = Math.floor(sr * seg), buf = new ArrayBuffer(44 + n * 2), v = new DataView(buf);
  const w = (o: number, s: string) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  w(0, "RIFF"); v.setUint32(4, 36 + n * 2, true); w(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, sr, true); v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, "data"); v.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) { const t = i / sr, env = Math.min(1, t * 20, (seg - t) * 20); v.setInt16(44 + i * 2, Math.sin(2 * Math.PI * (440 + 220 * Math.floor(t * 4) % 440) * t) * 9000 * env, true); }
  return new Uint8Array(buf);
}

async function vozes() {
  if (!KEY) return { motor: "teste", vozes: [{ nome: "feminina", genero: "FEMALE", tipo: "teste" }, { nome: "masculina", genero: "MALE", tipo: "teste" }] };
  const r = await fetch(`https://texttospeech.googleapis.com/v1/voices?languageCode=pt-BR&key=${KEY}`);
  const j = await r.json();
  if (!r.ok) throw new Error(j?.error?.message ?? `Google ${r.status}`);
  const tipo = (n: string) => /Chirp3-HD/.test(n) ? "Chirp 3 HD" : /Neural2/.test(n) ? "Neural2" : /Wavenet/.test(n) ? "WaveNet" : /Studio/.test(n) ? "Studio" : /Standard/.test(n) ? "Standard" : "outra";
  return { motor: "google", vozes: (j.voices ?? []).filter((x: any) => (x.languageCodes ?? []).includes("pt-BR")).map((x: any) => ({ nome: x.name, genero: x.ssmlGender, tipo: tipo(x.name) })) };
}

async function narrar(a: any) {
  const texto = String(a?.texto ?? "").trim().slice(0, 4500);
  if (!texto) throw new Error("Escreva o texto.");
  const vel = Math.min(1.5, Math.max(0.75, Number(a?.velocidade) || 1));
  let voz = String(a?.voz ?? "feminina");
  voz = (VOZ_PADRAO as any)[voz] ?? voz;
  if (!KEY) {
    const seg = Math.min(12, Math.max(1, texto.length / 15));
    return { mimeType: "audio/wav", content: b64(tomTeste(seg)), caracteres: texto.length, voz: "teste", teste: true };
  }
  const body = { input: { text: texto }, voice: { languageCode: "pt-BR", name: voz }, audioConfig: { audioEncoding: "MP3", speakingRate: vel, sampleRateHertz: 24000 } };
  const r = await fetch(`https://texttospeech.googleapis.com/v1/text:synthesize?key=${KEY}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json();
  if (!r.ok) throw new Error(j?.error?.message ?? `Google ${r.status}`);
  return { mimeType: "audio/mpeg", content: j.audioContent, caracteres: texto.length, voz, teste: false };
}

const resp = (id: unknown, result: unknown) => new Response(JSON.stringify({ jsonrpc: "2.0", id, result }), { headers: { ...CORS, "Content-Type": "application/json" } });
const erro = (id: unknown, code: number, message: string) => new Response(JSON.stringify({ jsonrpc: "2.0", id, error: { code, message } }), { headers: { ...CORS, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (CHAVE && new URL(req.url).searchParams.get("chave") !== CHAVE) return new Response("Chave inválida", { status: 401, headers: CORS });
  if (req.method === "GET") return new Response(JSON.stringify({ nome: "Edita Aí Voz", motor: KEY ? "google" : "teste" }), { headers: { ...CORS, "Content-Type": "application/json" } });
  if (req.method === "DELETE") return new Response(null, { status: 204, headers: CORS });
  let m: any;
  try { m = await req.json(); } catch { return erro(null, -32700, "JSON inválido"); }
  if (Array.isArray(m)) return erro(null, -32600, "Lote não suportado");
  const { id, method, params } = m ?? {};
  if (id === undefined || id === null) return new Response(null, { status: 202, headers: CORS }); // notificação
  if (method === "initialize") return resp(id, { protocolVersion: params?.protocolVersion ?? "2025-06-18", capabilities: { tools: { listChanged: false } }, serverInfo: { name: "edita-ai-voz", version: "0.1.0" }, instructions: "Narração em português do Brasil para o app Edita Aí." });
  if (method === "ping") return resp(id, {});
  if (method === "tools/list") return resp(id, { tools: TOOLS });
  if (method === "tools/call") {
    try {
      const nome = params?.name, a = params?.arguments ?? {};
      const out = nome === "vozes" ? await vozes() : nome === "narrar" ? await narrar(a) : null;
      if (!out) return erro(id, -32602, "Ferramenta desconhecida");
      return resp(id, { content: [{ type: "text", text: JSON.stringify(out) }], structuredContent: out, isError: false });
    } catch (e) {
      return resp(id, { content: [{ type: "text", text: String((e as Error).message ?? e) }], isError: true });
    }
  }
  return erro(id, -32601, "Método não encontrado");
});
