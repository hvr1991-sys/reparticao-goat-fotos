// node render.js folha t1,t2,...  |  node render.js video saida.mp4 [fps]
const {chromium}=require("playwright"),{spawn}=require("child_process"),fs=require("fs"),path=require("path");
(async()=>{const [,,modo,alvo,fp]=process.argv,FPS=+(fp||60),b=await chromium.launch({args:["--allow-file-access-from-files"]});
 const pag=async()=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on("pageerror",e=>{console.log("ERRO",e.message);process.exit(1)});await p.goto("file://"+path.resolve("cena.html"));await p.evaluate(()=>pronto);return p};
 const q=async(p,f,fps,s)=>Buffer.from(await p.evaluate(([f,fps,s])=>{desenha(f,fps,s);return cv.toDataURL("image/jpeg",.95).slice(23)},[f,fps,s]),"base64");
 if(modo=="folha"){fs.rmSync("q",{recursive:true,force:true});fs.mkdirSync("q");const T=alvo.split(","),ps=await Promise.all([pag(),pag(),pag(),pag()]);await Promise.all(ps.map(async(p,k)=>{for(let i=k;i<T.length;i+=4)fs.writeFileSync(`q/${String(i).padStart(3,0)}.jpg`,await q(p,Math.round(T[i]*FPS),FPS,3))}))}
 else{const N=8*FPS,n=4,t0=Date.now();fs.rmSync("fr",{recursive:true,force:true});fs.mkdirSync("fr");let prox=0;const ps=await Promise.all([...Array(n)].map(pag));await Promise.all(ps.map(async p=>{while(prox<N){const f=prox++;fs.writeFileSync(`fr/${String(f).padStart(4,0)}.jpg`,await q(p,f,FPS,+process.env.SUB||6))}}));console.log("quadros em",(Date.now()-t0)/1000)}
 await b.close()})();
