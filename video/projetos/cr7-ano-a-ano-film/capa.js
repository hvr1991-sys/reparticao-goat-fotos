// node capa.js capa.jpg : capa 1080x1920 (o essencial cabe no corte 4:5 do centro)
const { chromium } = require("playwright"), path = require("path");
(async () => { const b = await chromium.launch({ args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto("file://" + path.resolve(__dirname, "index.html"));
  await p.evaluate(async () => { await window.__pronto; await Promise.all(["430px Anton", "700 50px Barlow"].map((f) => document.fonts.load(f))); const f = FINAL, z = 1.0;
    c.fillStyle = "#000"; c.fillRect(0, 0, 1080, 1920); c.save(); c.beginPath(); c.rect(36, 300, 1008, 1000); c.clip(); c.filter = "blur(26px)"; c.drawImage(IMG[f[0]], -300, 100, 1700, 1300); c.filter = "none"; foto(f, 1130, .785); c.restore();
    c.shadowColor = "rgba(0,0,0,.4)"; c.shadowBlur = 26; txt("992", 540, 1158, 640, AM, "center"); c.shadowBlur = 0; bola(f, 1130, .74);
    txt("GOLS ANO A ANO", 540, 1470, 150, BR, "center"); c.fillStyle = AM; c.fillRect(200, 1505, 680, 84); txt("CRISTIANO, DE 2002 A 2026", 540, 1566, 60, "#0b0b0b", "center", "Barlow", 1, 700);
    c.drawImage(IMG.mosca, 874, 150, 150, 150 * IMG.mosca.height / IMG.mosca.width); });
  await p.screenshot({ path: process.argv[2], type: "jpeg", quality: 90 }); await b.close(); })();
