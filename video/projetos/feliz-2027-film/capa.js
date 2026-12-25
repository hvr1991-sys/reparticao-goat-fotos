// node capa.js capa.jpg : quadro final com a mosca, texto dentro do corte 4:5 do feed
const { chromium } = require("playwright"), path = require("path");
(async () => { const b = await chromium.launch({ args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.resolve(__dirname, "index.html")); await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map((i) => i.decode().catch(() => 0))); __seek(22.2); document.querySelector("#mosca").style.cssText = "opacity:1;top:300px;right:70px;filter:brightness(0)"; for (const s of ["#logo", "#arroba"]) document.querySelector(s).style.display = "none"; });
  await p.waitForTimeout(200); await p.screenshot({ path: process.argv[2], type: "jpeg", quality: 92 }); await b.close(); })();
