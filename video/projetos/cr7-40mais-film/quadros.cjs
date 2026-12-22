// node quadros.js 1.2,3.4 saida.jpg — folha rápida de conferência
const {chromium}=require('playwright'),{execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
(async()=>{const T=process.argv[2].split(',').map(Number),o=process.argv[3],d=fs.mkdtempSync('/tmp/q-');const b=await chromium.launch({args:['--allow-file-access-from-files']});const n0=T.length;const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERRO',e.message));await p.goto('file://'+path.resolve('index.html'));await p.evaluate(async()=>{await document.fonts.ready});await p.waitForTimeout(400);
let i=0;for(const t of T){await p.evaluate(t=>{window.__timelines.main.seek(t,false)},t);await p.waitForTimeout(40);await p.screenshot({path:`${d}/${String(i++).padStart(3,'0')}.png`})}await b.close();
execFileSync('ffmpeg',['-v','error','-y','-i',d+'/%03d.png','-vf',`scale=300:-1,tile=6x${Math.ceil(T.length/6)}`,'-frames:v','1',o])})()
