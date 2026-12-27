// node ver.cjs saida.jpg t1,t2,... : folha de contato para conferir
const {chromium}=require('playwright');const {execSync}=require('child_process');const fs=require('fs');
(async()=>{const ts=process.argv[3].split(',').map(Number),W=+(process.argv[4]||360);const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:W/1080});
p.on('pageerror',e=>console.log('ERRO',e.message));p.on('requestfailed',r=>console.log('faltou',r.url()));await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
const d=fs.mkdtempSync('/tmp/ver');for(let i=0;i<ts.length;i++){await p.evaluate(t=>{window.__timelines.main.seek(t,false)},ts[i]);await p.waitForTimeout(40);await p.screenshot({path:`${d}/${String(i).padStart(3,'0')}.jpg`,type:'jpeg',quality:88});}
await b.close();const c=Math.min(ts.length,+(process.argv[5]||8));execSync(`ffmpeg -v error -y -i ${d}/%03d.jpg -vf "tile=${c}x${Math.ceil(ts.length/c)}:padding=6" -frames:v 1 ${process.argv[2]}`);})();
