---
name: edita-ai-voz
description: Narração em português do Brasil com vozes neurais oficiais do Google (Chirp 3 HD) pelo conector "Edita Aí Vozes". Usar sempre que um vídeo, Reels ou app precisar de locução/voz em pt-BR, para gerar a narração por cena, montar a faixa completa com pausas e encaixar as cenas no tempo da fala.
---

# Narração com o conector Edita Aí Vozes

Voz oficial do Google Cloud Text-to-Speech, servida por um conector MCP próprio (função `edita-voz` no Supabase). É o padrão de narração: nada de Kokoro, Piper ou Edge TTS (soam robóticos ou usam endpoint não oficial).

## Conector
- Vem instalado pelo plugin `edita-ai-kit` (servidor `edita-ai-vozes`). Sem o plugin: Configurações › Conectores › Adicionar conector personalizado, nome **Edita Aí Vozes**.
- URL: `https://llmigqclpddpzcvpeufi.supabase.co/functions/v1/edita-voz`
- Ferramentas:
  - `vozes` → `{motor, vozes:[{nome, genero, tipo}]}` (30 vozes Chirp 3 HD pt-BR, mais WaveNet, Neural2 e Standard).
  - `narrar {texto, voz, velocidade}` → `{mimeType, content (MP3 base64), caracteres, voz}`. Até 4.500 caracteres por chamada; `velocidade` de 0,75 a 1,5.
- Se `teste: true` vier na resposta, o servidor está sem a chave do Google (segredo `GOOGLE_TTS_KEY`) e devolve só um tom de teste.

## Vozes aprovadas
- **Padrão masculina: `pt-BR-Chirp3-HD-Achird`** (escolhida pelo Hugo para divulgação).
- Outras masculinas boas para testar: Charon, Fenrir, Orus. Femininas: Leda, Aoede, Kore.
- Atalhos aceitos pelo servidor: `masculina` (Charon) e `feminina` (Leda). Prefira o nome completo.

## Como gerar a narração de um vídeo
1. Escreva o roteiro em frases curtas e faladas, uma linha por ideia/cena. Nada de preço, prazo ou promessa que o pedido não tenha.
2. Chame `narrar` **uma vez por frase/cena** (com `_save_result_to_file: true` quando a ferramenta oferecer, para o base64 não lotar o contexto). Isso dá o tempo exato de cada cena.
3. Decodifique cada `content` para MP3, converta para WAV mono 24 kHz, corte o silêncio das pontas e concatene com pausas (padrão 0,35–0,6 s; antes de uma virada forte, 0,8–1,0 s). Guarde `falas.json` com início e fim de cada frase.
4. Mix: voz com compressor leve e passa-alta em 70 Hz; trilha abaixada sob a voz por sidechain (−18 a −22 dB); final em −14 LUFS.
5. Anime em cima dos tempos de `falas.json` (regras da skill `motion-narrado`: nada aparece antes de ser dito).

## Dentro de um app (artefato do Claude)
Declare `capabilities: {mcp: {servers: [{server: "Edita Aí Vozes", tools: ["vozes","narrar"]}]}}` e chame:
```js
const mcp = await claude.use("mcp");
const r = await mcp.callTool("Edita Aí Vozes", "narrar", { texto, voz: "pt-BR-Chirp3-HD-Achird" });
let p = r.payload; if (typeof p === "string") p = JSON.parse(p);
const bytes = Uint8Array.from(atob(p.content), c => c.charCodeAt(0));
const url = URL.createObjectURL(new Blob([bytes], { type: p.mimeType }));
```
Exemplo completo e funcionando: `exemplo/teste-de-voz.html` (procura o conector por mais de um nome, lista vozes, gera e toca).

## Custos
Google Chirp 3 HD: 1 milhão de caracteres grátis por mês, depois US$ 30 por milhão. Uma narração de 30 s tem ~500 caracteres.

## Servidor
Código em `servidor/index.ts` (Deno, Supabase Edge Function, `verify_jwt: false`). Segredos: `GOOGLE_TTS_KEY` (obrigatório) e `EDITA_VOZ_CHAVE` (opcional: exige `?chave=` na URL do conector). Antes de abrir para clientes, ligue `EDITA_VOZ_CHAVE` e um limite de uso.
