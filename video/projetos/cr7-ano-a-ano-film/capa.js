// node capa.js capa.jpg : capa 1080x1920 = quadro final com o título no lugar da tarja (o essencial cabe no corte 4:5 do centro)
const { chromium } = require("playwright"), path = require("path");
(async () => { const b = await chromium.launch({ args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto("file://" + path.resolve(__dirname, "index.html"));
  await p.evaluate(async () => { await window.__pronto; await document.fonts.load("430px LG"); __seek(DUR); c.shadowColor = "transparent"; c.fillStyle = AM; c.fillRect(40, 1548, 1000, 122); txt("GOLS ANO A ANO", X, 1648, 80, "#0b0b0b"); });
  await p.screenshot({ path: process.argv[2], type: "jpeg", quality: 90 }); await b.close(); })();
