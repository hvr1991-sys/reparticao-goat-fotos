// node render.js <pasta dos quadros> : fotografa cada quadro em PNG (4 páginas em paralelo)
const { chromium } = require("playwright"), path = require("path"), fs = require("fs");
(async () => {
  const dir = process.argv[2]; fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(), N = 4;
  await Promise.all([...Array(N).keys()].map(async (n) => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto("file://" + path.join(__dirname, "index.html")); await p.evaluate(() => document.fonts.load("900 430px B"));
    const T = await p.evaluate(() => TOTAL);
    for (let q = n; q < T; q += N) { await p.evaluate((q) => desenha(q), q); await p.screenshot({ path: `${dir}/${String(q).padStart(4, "0")}.png` }); }
  }));
  await b.close();
})();
