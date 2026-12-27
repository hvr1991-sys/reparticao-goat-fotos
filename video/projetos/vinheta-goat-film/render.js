// node render.js <pasta> [quadros "0,14,42"] [escala] : empacota cena.js e fotografa os quadros em PNG (4 navegadores em paralelo)
const { chromium } = require("playwright"), path = require("path"), fs = require("fs");
(async () => {
  const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true });
  require("../../node_modules/esbuild").buildSync({ entryPoints: [path.join(__dirname, "cena.js")], bundle: true, format: "iife", outfile: path.join(__dirname, "pacote.js"), nodePaths: [path.join(__dirname, "../../node_modules")], logLevel: "error" });
  const N = 4;
  const e = +(process.argv[4] || 1), Q = process.argv[3] ? process.argv[3].split(",").map(Number) : [...Array(180).keys()];
  await Promise.all([...Array(N).keys()].map(async (n) => {
    const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });   // um navegador por núcleo: cada um tem o seu processo gráfico
    const p = await b.newPage({ viewport: { width: Math.round(1080 * e), height: Math.round(1920 * e) } }); p.on("pageerror", (e) => { console.error(e); process.exit(1); }); p.on("console", (m) => m.type() === "error" && console.error(m.text()));
    await p.goto("file://" + path.join(__dirname, "index.html") + "#" + e);
    for (let k = n; k < Q.length; k += N) { await p.evaluate((q) => quadro(q), Q[k]); await p.screenshot({ path: `${dir}/${String(Q[k]).padStart(4, "0")}.png` }); }
    await b.close();
  }));
})();
