// Mede cada palavra da v4 (posição de cada letra com kerning, corpo 1000 px) -> assets/medidas.js. Uso: node ferramentas/medir_v4.cjs
const {chromium}=require('playwright'),fs=require('fs'),A=__dirname+'/../assets/';
const L={S:['ELE','GOL','TA','ÇA','AL AHLI','DE UM','TONEY','RONALDO','CR7','AGORA','AL NASSR','FRENTE','GIGANTES','TAÇA','FINAL','SUPERCOPA','SAUDITA','20','23/12','13h',...'0123456789'],
 K:['GOL','GIGANTES','RONALDO','GOLS','CARREIRA','RE','VAN','CHE','FINAL','TONEY','20',...'0123456789'],
 I:['fez','o','mas','a','foi do','lado','o artilheiro','do outro','Cristiano','na','frente','dois','uma','x','a grande','gols na','ao vivo no'],
 B:['GOLS NA LIGA SAUDITA','FINAL DA SUPERCOPA SAUDITA','HORÁRIO DE BRASÍLIA','CANAL GOAT','GOLS NA CARREIRA','IVAN','23 DE DEZEMBRO']};
const F={S:['Playfair-Bold',700],K:['Playfair-Black',900],I:['Playfair-Italic',600],B:['BarlowCondensed-SemiBold',600]};
(async()=>{const b=await chromium.launch(),p=await b.newPage();
 const css=Object.entries(F).map(([k,[f]])=>`@font-face{font-family:${k};src:url(data:font/woff2;base64,${fs.readFileSync(A+'fonts/'+f+'.woff2','base64')})}`).join('');
 await p.setContent(`<style>${css}span{font-size:1000px;white-space:pre;font-variant-numeric:lining-nums;position:absolute;left:0}</style><body></body>`);
 const m=await p.evaluate(async L=>{const o={};for(const f in L){await document.fonts.load(`1000px ${f}`);for(const s of L[f]){const e=document.createElement('span');e.style.fontFamily=f;e.textContent=s;document.body.append(e);const r=document.createRange(),t=e.firstChild;
  o[f+'|'+s]=[...s].map((c,i)=>{r.setStart(t,i);r.setEnd(t,i+1);const q=r.getBoundingClientRect();return Math.round(q.left)}).concat(Math.round(e.getBoundingClientRect().width));e.remove()}}return o},L);
 fs.writeFileSync(A+'medidas.js','window.MED='+JSON.stringify(m)+';');console.log(m['S|ELE'],m['S|TONEY'],m['K|VAN']);await b.close()})();
