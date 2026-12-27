// node capa.js capa.jpg : capa 1080x1920 = quadro final com o título no lugar da tarja (o essencial cabe no corte 4:5 do centro)
const { chromium } = require("playwright"), path = require("path");
(async () => { const b = await chromium.launch({ args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto("file://" + path.resolve(__dirname, "index.html"));
  await p.evaluate(async () => { await window.__pronto; await document.fonts.load("430px LG"); const AM = "#FFD318"; __seek(DUR); c.fillStyle = "#000"; c.fillRect(0, 1606, 1080, 314); const y = 1492; c.fillStyle = AM; c.fillRect(0, y, 1080, 150); c.fillStyle = "#0b0b0b"; fonte(104); c.textAlign = "center"; c.fillText("GOLS ANO A ANO", X, y + 127); });
  await p.screenshot({ path: process.argv[2], type: "jpeg", quality: 90 }); await b.close(); })();
