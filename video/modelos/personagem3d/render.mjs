// Renderiza uma cena Three.js (cena.js: export W,H,FPS,DUR,prepara(canvas) → desenha(t)) em vídeo mudo.
// node render.mjs <pasta>/cena.js folha 0.5,1.2,...   → folha.jpg na pasta, para conferir antes
// node render.mjs <pasta>/cena.js saida.mp4 [de a]    → vídeo (ou só o trecho de..a, em segundos)
import { createRequire } from "node:module"; import { execFileSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const { chromium } = createRequire(import.meta.url)("playwright"), AQUI = path.dirname(fileURLToPath(import.meta.url)), VIDEO = path.resolve(AQUI, "../..");
const [cena, saida, a1, a2] = process.argv.slice(2), pasta = path.dirname(path.resolve(cena)), T3 = path.join(VIDEO, "node_modules/three"), TIPO = { js: "text/javascript", html: "text/html", json: "application/json", glb: "model/gltf-binary" };
const HTML = `<!doctype html><style>*{margin:0}</style><canvas id=c></canvas><script type=importmap>{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/","boneco3d":"/modelo/boneco3d.js"}}</script><script type=module>
const c=document.getElementById("c");(async()=>{const C=await import("/${path.basename(cena)}");window.C={W:C.W,H:C.H,FPS:C.FPS,DUR:C.DUR};const d=await C.prepara(c);window.q=t=>{d(t);return c.toDataURL("image/jpeg",.95).slice(23)};window.ok=1})().catch(e=>{window.falha=e.stack})</script>`;
const nav = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const aba = async () => { const p = await nav.newPage(); p.on("pageerror", (e) => { console.error("ERRO na cena:", e.stack); process.exit(1); }); p.on("console", (m) => m.type() === "error" && console.error(m.text()));
  await p.route("**/*", (r) => { const u = decodeURIComponent(new URL(r.request().url()).pathname); if (u === "/favicon.ico") return r.fulfill({ status: 204 }); if (u === "/") return r.fulfill({ body: HTML, contentType: "text/html" });
    const [raiz, rel] = u.startsWith("/npm/opentype.js") /* o TTFLoader pede ao CDN; usamos a cópia local */ ? [VIDEO, "node_modules/opentype.js/dist/opentype.module.js"] : u.startsWith("/three/") ? [T3, u.slice(7)] : u.startsWith("/modelo/") ? [AQUI, u.slice(8)] : [pasta, u.slice(1)], f = path.join(raiz, rel); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: TIPO[f.split(".").pop()] || "application/octet-stream" }) : (console.error("não achei:", f), r.fulfill({ status: 404, body: "" })); });
  await p.goto("http://cena.local/"); await p.waitForFunction(() => window.ok || window.falha, null, { timeout: 120000 }); const f = await p.evaluate(() => window.falha); if (f) { console.error("ERRO na cena:", f); process.exit(1); } return p; };
const abas = await Promise.all([...Array(os.cpus().length)].map(aba)), C = await abas[0].evaluate(() => window.C), folha = saida === "folha", tmp = fs.mkdtempSync(path.join(os.tmpdir(), "q3d-"));
const de = folha ? 0 : Math.round((a1 ?? 0) * C.FPS), T = folha ? a1.split(",").map(Number) : [...Array(Math.round((a2 ?? C.DUR) * C.FPS) - de)].map((_, i) => (i + de) / C.FPS); let prox = 0; const t0 = Date.now();
await Promise.all(abas.map(async (p) => { while (prox < T.length) { const i = prox++; fs.writeFileSync(`${tmp}/${String(i).padStart(5, 0)}.jpg`, Buffer.from(await p.evaluate((t) => window.q(t), T[i]), "base64")); } })); await nav.close();
console.log(`${T.length} quadros em ${((Date.now() - t0) / 1000).toFixed(0)} s`);
const ff = (...a) => execFileSync("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" }), n = Math.min(T.length, 5);
// brilho das luzes fortes feito no ffmpeg: no navegador custaria o dobro do tempo por quadro
const BRILHO = "scale=in_range=pc,format=gbrp,split[a][b];[b]scale=iw/4:-2,lutrgb=r='max(val-205,0)*3':g='max(val-205,0)*3':b='max(val-205,0)*3',gblur=9,scale=" + C.W + ":" + C.H + "[b2];[a][b2]blend=all_mode=screen:all_opacity=.45";
if (folha) ff("-i", `${tmp}/%05d.jpg`, "-vf", `${BRILHO},scale=${C.W > C.H ? 640 : 360}:-2,tile=${n}x${Math.ceil(T.length / n)}:padding=6`, "-frames:v", "1", "-q:v", "2", path.join(pasta, "folha.jpg"));
else ff("-framerate", `${C.FPS}`, "-i", `${tmp}/%05d.jpg`, "-vf", `${BRILHO},scale=out_range=tv:out_color_matrix=bt709,format=yuv420p`, "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", saida);
fs.rmSync(tmp, { recursive: true });
