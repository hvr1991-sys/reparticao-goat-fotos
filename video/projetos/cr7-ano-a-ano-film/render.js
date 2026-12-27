// node render.js saida.mp4            -> vídeo (4 navegadores em paralelo) | node render.js folha.jpg b1 b2 ... -> folha de contato por segundo
const { chromium } = require("playwright"), { execFileSync, spawn } = require("child_process"), fs = require("fs"), path = require("path"), os = require("os");
const [, , out, ...bs] = process.argv, FPS = +(process.env.FPS || 25), DUR = +(process.env.DUR || 34), D = fs.mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "r-")), T = bs.length ? bs.map((b) => +b) : [...Array(Math.round(DUR * FPS))].map((_, i) => i / FPS);
(async () => {
  await Promise.all([0, 1, 2, 3].map(async (w) => {
    const b = await chromium.launch({ args: ["--allow-file-access-from-files"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => console.log("ERRO", e.message)); p.on("console", (m) => console.log(m.text()));
    await p.goto("file://" + path.resolve(__dirname, "index.html")); await p.evaluate(async () => { await document.fonts.ready; await window.__pronto; await Promise.all(["430px LG"].map((f)=>document.fonts.load(f))); await Promise.all([...document.images].map((i) => i.decode().catch(() => console.log(i.src)))); });
    for (let i = w; i < T.length; i += 4) { await p.evaluate((t) => { __seek(t); return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); }, T[i] + 0.0005); await p.screenshot({ path: `${D}/${String(i).padStart(5, "0")}.jpg`, type: "jpeg", quality: 95 }); }
    await b.close();
  }));
  if (bs.length) execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${D}/%05d.jpg`, "-vf", `scale=${process.env.L || 270}:-1,tile=${process.env.C || 7}x${Math.ceil(bs.length / (process.env.C || 7))}:padding=4:color=red`, "-frames:v", "1", "-q:v", "3", out]);
  else execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", FPS, "-i", `${D}/%05d.jpg`, "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", "-vf", "scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out]);
  fs.rmSync(D, { recursive: true });
})();
