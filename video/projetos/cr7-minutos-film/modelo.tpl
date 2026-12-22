<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{font-family:"Goatsark";src:url("assets/fonts/Goatsark.woff2") format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:700;src:url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:500;src:url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2")}
@font-face{font-family:"League Gothic";src:url("assets/fonts/LeagueGothic.woff2") format("woff2")}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;color:#fff;font-family:"Barlow Condensed";font-weight:700}
.f{position:absolute;inset:0}.a{position:absolute;opacity:0;white-space:nowrap;will-change:transform}
.cut{position:absolute;opacity:0;will-change:transform;transform-origin:50% 40%}
.g{font-family:"Goatsark";font-weight:400;line-height:1;text-transform:uppercase}
.y{color:#FFD400}.k{color:#0b0b0b}
.num{font-weight:700;line-height:.8;font-variant-numeric:tabular-nums}
#cam{position:absolute;inset:0;transform-origin:50% 45%}
#hud{left:64px;top:158px;opacity:1;font-size:112px;line-height:.8;font-variant-numeric:tabular-nums;display:flex;align-items:center;gap:20px}
#hud i{display:block;width:24px;height:24px;border-radius:50%;background:#FFD400}
#hudl{left:64px;top:262px;font-size:32px;letter-spacing:.08em;color:#bdbdbd;font-weight:500}
#leg{left:0;width:1080px;top:1560px;text-align:center;font-size:70px;line-height:1;opacity:1;text-shadow:0 0 14px rgba(0,0,0,.95),0 4px 6px rgba(0,0,0,.9)}
#leg span{display:inline-block;margin:0 9px}
.sh{text-shadow:0 8px 40px rgba(0,0,0,.65)}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="43.5" data-width="1080" data-height="1920">
<div id="cam">
 <div id="bg" class="f" style="background:radial-gradient(ellipse 75% 50% at 50% 42%,#262626 0%,#0b0b0b 100%)"></div>
 <img id="fA" class="cut" src="assets/img/grito-fundo.jpg" alt="" style="inset:0"/>
 <img id="fB" class="cut" src="assets/img/siu-fundo.jpg" alt="" style="left:-2px;top:0"/>
 <svg id="campo" class="f" viewBox="0 0 1080 1920" fill="none" stroke="#fff" stroke-width="4"><rect x="-60" y="120" width="1200" height="1680"/><path d="M-60 960H1140"/><circle cx="540" cy="960" r="250"/><circle cx="540" cy="960" r="9" fill="#fff"/><path d="M200 120v270h680V120M200 1800v-270h680v270M390 390a190 190 0 0 0 300 0M390 1530a190 190 0 0 1 300 0"/></svg>
 <div id="amar" class="f" style="background:#FFD400;clip-path:circle(0 at 50% 50%)"></div>
 <div id="luz" class="f" style="opacity:0;background:radial-gradient(ellipse 60% 40% at 50% 48%,rgba(255,212,0,.55),rgba(255,212,0,0) 100%)"></div>
 <div id="n1" class="a num y" style="left:0;width:1080px;text-align:center;top:300px;font-size:1120px">0</div>
 <div id="mil0" class="a" style="left:0;width:1080px;top:322px;text-align:center;font:400 790px/1 'League Gothic';color:transparent;-webkit-text-stroke:5px rgba(255,255,255,.6)">1000</div>
 <div id="mil1" class="a y" style="left:0;width:1080px;top:322px;text-align:center;font:400 790px/1 'League Gothic'">1000</div>
 <div id="g19" class="a num k" style="left:0;width:1080px;text-align:center;top:330px;font-size:900px;opacity:0">19</div>
 <div id="tras" class="f"></div>
 <img id="cPor" class="cut" src="assets/img/por26.webp" alt=""/><img id="cReal" class="cut" src="assets/img/real.webp" alt=""/><img id="cManu" class="cut" src="assets/img/manu.webp" alt=""/>
 <img id="cSiu" class="cut" src="assets/img/siu.webp" alt=""/><img id="cGrito" class="cut" src="assets/img/grito.webp" alt=""/>
 <img id="cAponta" class="cut" src="assets/img/aponta.webp" alt=""/><img id="cJuve" class="cut" src="assets/img/juve.webp" alt=""/>
 <img id="cNa" class="cut" src="assets/img/cr7-a.png" alt=""/><img id="cNb" class="cut" src="assets/img/cr7-b.png" alt=""/>
 <div id="pe" class="f" style="opacity:0;background:linear-gradient(180deg,rgba(11,11,11,0) 50%,rgba(11,11,11,.88) 72%,#0b0b0b 100%)"></div>
 <canvas id="cv" class="f" width="1080" height="1920"></canvas>
 <div id="txt" class="f"></div>
</div>
<img id="po" class="f" src="assets/img/poeira.png" alt="" style="opacity:.35"/>
<div class="f" style="background:radial-gradient(ellipse 85% 75% at 50% 46%,rgba(0,0,0,0) 55%,rgba(0,0,0,.5) 100%)" id="vig"></div>
<div id="iris" class="f" style="background:#0b0b0b;clip-path:circle(0 at 50% 50%)"></div>
<div id="cort" class="f" style="background:#FFD400;transform:translateX(-101%)"></div>
<div id="fl" class="f" style="background:#fff;opacity:0"></div>

<div id="hud" class="a"><i id="hudp"></i><span id="hudt">00:00</span></div><div id="hudl" class="a"></div>
<div id="leg" class="a"></div>
<img id="mos" src="assets/img/logo-branco.png" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px"/>
<img id="mosk" src="assets/img/logo-preto.png" alt="" style="position:absolute;top:150px;right:56px;width:150px;opacity:0"/>
</div>
<script>
/*DADOS*/
const D=43.5,Y='#FFD400',$=i=>document.getElementById(i),txt=$('txt');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,p)=>a+(b-a)*p;
const out=p=>1-Math.pow(1-p,4),io=p=>p<.5?8*p**4:1-Math.pow(-2*p+2,4)/2,back=p=>1+2.7*Math.pow(p-1,3)+1.7*Math.pow(p-1,2);
const sg=(t,a,b,e=out)=>e(cl((t-a)/(b-a)));
const S=(e,o,x=0,y=0,s=1,r=0)=>{e.style.opacity=o;e.style.transform=o?`translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,0) scale(${s.toFixed(4)}) rotate(${r.toFixed(3)}deg)`:'none'};
const T=(id,html,css,cls='',pai=txt)=>{const d=document.createElement('div');d.id=id;d.className='a '+cls;d.style.cssText=css;d.innerHTML=html;pai.appendChild(d);return d};
// ---------- textos
const q=[T('q1','Existe algum','left:64px;top:1190px;font-size:98px','g sh'),T('q2','minuto','left:64px;top:1292px;font-size:176px','g y sh'),
 T('q3','em que Cristiano','left:64px;top:1230px;font-size:88px','g sh'),T('q3b','Ronaldo','left:64px;top:1325px;font-size:160px','g y sh'),
 T('q4','nunca','left:0;width:1080px;text-align:center;top:1130px;font-size:232px','g y sh'),T('q5','marcou um gol?','left:0;width:1080px;text-align:center;top:1370px;font-size:110px','g sh')];
T('i1','90 minutos.','left:0;width:1080px;text-align:center;top:760px;font-size:150px','g');T('i2','Nenhum','left:0;width:1080px;text-align:center;top:935px;font-size:176px','g y');T('i3','sem gol.','left:0;width:1080px;text-align:center;top:1115px;font-size:176px','g y');
T('l1','Ainda mais','left:64px;top:350px;font-size:70px','g sh');T('l2','letal','left:64px;top:435px;font-size:156px','g y sh');
const HI=[[68,14.95,16.55,17.2,17.9],[76,17.95,18.95,19.35,19.92],[65,19.95,22.05,22.6,23.6]];
HI.forEach(([m],i)=>{T('m'+i,m+"'",'left:58px;top:330px;font-size:250px','g '+(i==2?'k':'sh y'));T('c'+i,'0',`left:64px;top:${i==2?590:610}px;font-size:${i==2?250:210}px`,'num '+(i==2?'k':''));T('d'+i,'gols',`left:${i==2?330:300}px;top:${i==2?708:708}px;font-size:80px`,'g '+(i==2?'k':''))});
T('tag','O minuto mais goleador','left:0;width:1080px;text-align:center;top:1474px;font-size:62px','g k');
T('p1','76:00','left:0;width:1080px;text-align:center;top:350px;font-size:400px','num',$('tras'));T('p2','Ainda mais','left:0;width:1080px;text-align:center;top:1230px;font-size:100px','g sh');T('p3','perigoso','left:0;width:1080px;text-align:center;top:1335px;font-size:178px','g y sh');
T('h1','0','left:58px;top:345px;font-size:310px','num y');T('h2','gols','left:520px;top:334px;font-size:124px','g');T('h3',"do minuto 76 em diante",'left:524px;top:464px;font-size:52px');T('h4','com os acréscimos','left:524px;top:522px;font-size:42px;font-weight:500;color:#bdbdbd');
T('src1','Acréscimos e prorrogação à parte · Fontes: Transfermarkt e Wikipédia · 22/12/2026','left:0;width:1080px;text-align:center;top:1488px;font-size:29px;font-weight:500;color:#a8a8a8');
const CL=[['Sporting',5,null],['Man United',145,'cManu'],['Real Madrid',450,'cReal'],['Juventus',101,'cJuve'],['Al Nassr',144,'cNb'],['Portugal',146,'cPor']],CT=[33.3,33.95,34.6,35.25,35.9,36.55,37.3];
CL.forEach(([n,g],i)=>{T('k'+i,n,`left:0;width:1080px;text-align:center;top:1240px;font-size:${n.length>9?128:150}px`,'g sh');T('kg'+i,g,'left:0;width:1080px;text-align:center;top:330px;font-size:640px','num '+(i%2?'k':'y'),$('tras'));T('kl'+i,i?g+' gols':'5 gols · onde tudo começou','left:0;width:1080px;text-align:center;top:1390px;font-size:92px','y sh')});
T('z1','<span id="z1n">991</span> gols','left:0;width:1080px;text-align:center;top:1090px;font-size:168px','g sh');
T('z2','Faltam 9','left:0;width:1080px;text-align:center;top:1262px;font-size:112px','g y sh');T('z3','para a eternidade.','left:0;width:1080px;text-align:center;top:1376px;font-size:84px','g y sh');
const lg=document.createElement('img');lg.src='assets/img/logo-branco.png';lg.className='a';lg.style.cssText='left:430px;top:1555px;width:220px';txt.appendChild(lg);
T('src2','Gols oficiais até 22/12/2026 · Fontes: Transfermarkt e Wikipédia','left:0;width:1080px;text-align:center;top:1800px;font-size:29px;font-weight:500;color:#a8a8a8');
// ---------- legenda
const leg=$('leg');LEG.forEach((g,i)=>{const d=document.createElement('div');d.id='L'+i;d.style.cssText='position:absolute;left:0;width:1080px;white-space:nowrap;visibility:hidden';d.innerHTML=g.map(w=>`<span>${w[0]}</span>`).join('');leg.appendChild(d)});
// ---------- impactos (tremor + clarão)
const HIT=[[0.02,16],[1.4,18],[2.86,26],[3.2,14],[4.05,12],[9.3,14],[9.75,22],[10.3,26],[14.26,16],[14.97,16],[17.97,18],[20.25,24],[22.12,30],[23.75,10],[26.95,20],[29.4,24],[31.9,12],[33.3,14],[33.95,14],[34.6,16],[35.25,14],[35.9,14],[36.55,18],[37.3,26],[38.05,22],[40.35,20]];
const shake=t=>{let x=0,y=0;for(const[h,a]of HIT){const d=t-h;if(d>=0&&d<.5){const k=a*Math.exp(-9*d);x+=k*Math.sin(d*92+h);y+=k*Math.cos(d*77+h*2)}}return[x,y]};
const FL=[[0,.22],[1.4,.7],[2.8,.7],[9.75,.5],[14.95,.45],[17.95,.5],[22.12,.6],[29.4,.5],[33.95,.5],[34.6,.5],[35.25,.5],[35.9,.5],[36.55,.5],[37.3,.9]];
const slam=(e,t,a,b,k=1.9,ex=.16)=>{const p=cl((t-a)/.2);if(t<a||t>=b)return S(e,0);S(e,cl(p*3)*(1-cl((t-b+ex)/ex)),0,0,mix(k,1,out(p))*(1+.012*(t-a)))};
const side=(e,t,a,b,dx=-160)=>{if(t<a||t>=b)return S(e,0);const p=out(cl((t-a)/.28));S(e,p*(1-cl((t-b+.14)/.14)),dx*(1-p),0)};
const place=(e,h,ar,cx,by,o,s=1,x=0,y=0,r=0)=>{e.style.height=h+'px';e.style.width=h*ar+'px';e.style.left=cx-h*ar/2+'px';e.style.top=by-h+'px';S(e,o,x,y,s,r)};
const AR={cReal:1042/1300,cManu:807/1150,cSiu:770/1500,cGrito:2/3,cAponta:683/1500,cJuve:784/1500,cPor:760/1500,cNa:443/1440,cNb:363/1440};
const cuts=Object.keys(AR).map($);
// ---------- grade → barras (canvas)
const cv=$('cv'),c=cv.getContext('2d');
const cell=i=>[38.5+(i%10)*100.3,350+Math.floor(i/10)*125,94,118];
const P0=4.3,P1=8.75,pm=t=>90*Math.pow(cl((t-P0)/(P1-P0)),1.7),tm=i=>P0+(P1-P0)*Math.pow((i+.6)/90,1/1.7);
const BY=1400,U=30;
function cam2(t){ // zoom x e centro das barras
  let z=1,f=540;const go=(a,m,zz)=>{const p=sg(t,a,a+.55,io);z=mix(z,zz,p);f=mix(f,45+(m-1)*11+4,p)};
  go(14.85,68,6.4);go(17.8,76,6.4);go(19.9,65,6.4);return[z,f]}
function rr(x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,Math.min(r,w/2,h/2));c.fill()}
const tx=(s,x,y,f,col,al='center')=>{c.font=f;c.fillStyle=col;c.textAlign=al;c.textBaseline='middle';c.fillText(s,x,y)};
function grade(t){
  let z=1,cx=540,cy=906;const m=pm(t);
  if(t<9.2){const i=cl(m,0,89.9),q=cell(Math.floor(i)),fx=mix(q[0]+47,540,.25),fr=(i%10)/10; // câmera acompanha a varredura e abre
    const yy=350+(i/10)*125+20,xx=38.5+(i%10)*100.3+47;const w=sg(t,6.4,8.1,io);z=mix(2.35,1,w);
    const lx=540/z;cx=mix(cl(mix(540,xx,.8),lx,1080-lx),540,w);cy=mix(mix(410,yy,1)+60,906,w)}
  z*=1+.03*sg(t,4.05,4.5);const dim=1-.86*sg(t,9.65,9.9);
  c.save();c.globalAlpha=dim*sg(t,4.0,4.2);c.translate(540,mix(906,960,cl(z-1)));c.scale(z,z);c.translate(-cx,-cy);
  for(let i=0;i<90;i++){const[x,y,w,h]=cell(i),a=t-tm(i),n=R[i];const all=cl((t-(9.0+Math.hypot(x-490,y-850)/1500))/.18);
    c.fillStyle='#191919';rr(x,y,w,h,12);
    if(a>=0){const k=cl(a/.3),fl=Math.exp(-7*a);const pop=1+.16*fl;c.save();c.translate(x+w/2,y+h/2);c.scale(pop,pop);
      c.fillStyle=`rgba(255,212,0,${mix(.12+.62*n/19,1,all)})`;rr(-w/2,-h/2,w,h,12);if(fl>.03){c.fillStyle=`rgba(255,255,255,${fl})`;rr(-w/2,-h/2,w,h,12)}
      const dk=all>.5||n>=15;tx(Math.round(n*k),0,17,'700 68px "Barlow Condensed"',dk?'#0b0b0b':'#fff');tx((i+1)+"'",0,-37,'700 27px "Barlow Condensed"',dk?'rgba(0,0,0,.72)':Y);c.restore()}
    else{c.strokeStyle='rgba(255,255,255,.13)';c.lineWidth=2;c.beginPath();c.roundRect(x+1,y+1,w-2,h-2,12);c.stroke();tx((i+1)+"'",x+w/2,y+h/2,'700 34px "Barlow Condensed"','rgba(255,255,255,.3)')}
  }
  if(m>0&&m<90){const i=Math.floor(m),[x,y,w,h]=cell(i);c.shadowColor=Y;c.shadowBlur=34;c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();c.roundRect(x-4,y-4,w+8,h+8,15);c.stroke();c.shadowBlur=0}
  c.restore();const v=cl((z-1.03)*3);if(v>0){let g=c.createLinearGradient(0,150,0,400);g.addColorStop(0,`rgba(11,11,11,${v})`);g.addColorStop(.6,`rgba(11,11,11,${.9*v})`);g.addColorStop(1,'rgba(11,11,11,0)');c.fillStyle=g;c.fillRect(0,-20,1080,420);g=c.createLinearGradient(0,1400,0,1560);g.addColorStop(0,'rgba(11,11,11,0)');g.addColorStop(1,`rgba(11,11,11,${v})`);c.fillStyle=g;c.fillRect(0,1400,1080,560)}}
function barras(t){
  const[z,f]=cam2(t),yel=t>=20.12;const fc=mix(540,330,cl((z-1)/5.4));const inv=yel?1:0;
  let act=-1;if(t>=14.95&&t<17.9)act=0;else if(t>=17.9&&t<20)act=1;else if(t>=20)act=2;
  for(let i=0;i<90;i++){const p=sg(t,11.3+i*.006,12.15+i*.006,io),[x,y,w,h]=cell(i);
    const bx=(45+i*11-f)*z+fc,bw=8*z,g=R[i]*U*sg(t,11.7+i*.004,12.6+i*.004,back);
    const top6=[65,68,76].includes(i+1);const on=act>=0&&HI[act][0]===i+1;
    let bh=g;if(on)bh=R[i]*U*mix(.25,1,sg(t,HI[act][2]-.15,HI[act][3],out));
    const X=mix(x,bx,p),W=mix(w,bw,p),H=mix(h,bh,p),YY=mix(y,BY-bh,p);if(X>1120||X+W<-40)continue;
    let col=Y;if(act>=0)col=on?(inv?'#0b0b0b':Y):(inv?'rgba(11,11,11,.26)':'rgba(255,255,255,.2)');else if(p>=1)col=`rgba(255,212,0,${.5+.5*R[i]/19})`;
    if(on&&!inv){c.shadowColor=Y;c.shadowBlur=50}
    c.fillStyle=col;rr(X,YY,W,H,mix(12,Math.min(3*z,10),p));c.shadowBlur=0;
    if(z>4){const a=cl((z-4)/2);c.globalAlpha=a;tx((i+1)+"'",X+W/2,BY+34,`700 ${on?50:34}px "Barlow Condensed"`,inv?(on?'#0b0b0b':'rgba(11,11,11,.55)'):(on?Y:'rgba(255,255,255,.5)'));c.globalAlpha=1}
  }
  if(t>12.2&&z<2){c.globalAlpha=sg(t,12.2,12.6)*(1-cl((z-1)/.6));for(const m of[1,15,30,45,60,75,90])tx(m+"'",45+(m-1)*11+4,BY+36,'700 36px "Barlow Condensed"','#cfcfcf');c.globalAlpha=1}
  c.fillStyle=inv?'#0b0b0b':'rgba(255,255,255,.55)';c.globalAlpha=sg(t,12,12.4);c.fillRect(0,BY+3,1080,3);c.globalAlpha=1}
// ---------- mapa de calor 76–90+
const HV=[...R.slice(75),AC2],ht=i=>28.05+i*.083;
const heat=n=>{const p=cl((n-6)/14);return p<.5?[mix(74,255,p*1.4),mix(60,200,p*1.4),mix(8,0,p)]:[255,mix(200,212,p),0]};
function calor(t){const o=sg(t,27.8,28.05)*(1-cl((t-33.1)/.15));if(!o)return;
  c.globalAlpha=o;c.fillStyle='rgba(255,255,255,.16)';rr(58,596,964,10,5);c.fillStyle=Y;rr(58,596,964*cl((t-28.05)/1.33)+.1,10,5);
  HV.forEach((n,i)=>{const w=231,h=202,x=58+(i%4)*(w+13.4),y=632+Math.floor(i/4)*(h+13),a=t-ht(i),last=i===15;
    c.fillStyle='#191919';rr(x,y,w,h,16);if(a<0){tx(last?'90+':(76+i)+"'",x+w/2,y+h/2,'700 50px "Barlow Condensed"','rgba(255,255,255,.28)');return}
    const fl=Math.exp(-6*a),pu=last&&t>31.86?.09*Math.abs(Math.sin((t-31.86)*5.2))*(t<33?1:0):0;c.save();c.translate(x+w/2,y+h/2);const s=1+.12*fl+pu;c.scale(s,s);
    const k=last?[255,255,255]:heat(n);if(last||n>=17){c.shadowColor=last?'#fff':Y;c.shadowBlur=26+pu*300}
    c.fillStyle=`rgb(${k.map(Math.round)})`;rr(-w/2,-h/2,w,h,16);c.shadowBlur=0;if(fl>.03){c.fillStyle=`rgba(255,255,255,${fl})`;rr(-w/2,-h/2,w,h,16)}
    const dk=last||n>=10;tx(Math.round(n*cl(a/.25)),0,24,'700 124px "Barlow Condensed"',dk?'#0b0b0b':'#fff');tx(last?'ACRÉSCIMOS':(76+i)+"'",0,-68,'700 38px "Barlow Condensed"',dk?'rgba(0,0,0,.75)':Y);c.restore()});
  c.globalAlpha=1}
// ---------- barra dos mil
function mil(t){const o=sg(t,37.55,37.85);if(!o)return;c.globalAlpha=o;const x=64,w=952,y=1492,h=30,p=sg(t,37.6,38.35,io);
  // 1ª parte: 990 gols em barra contínua; fim ampliado: os 10 últimos um a um
  const w1=560,g=9;c.fillStyle='rgba(255,255,255,.16)';rr(x,y,w1,h,7);c.fillStyle=Y;rr(x,y,w1*p+.1,h,7);const sw=(w-w1-g*10)/10;
  for(let i=0;i<10;i++){const X=x+w1+g+i*(sw+g);if(i===0&&p>=1){c.fillStyle=Y;rr(X,y,sw,h,6)}else{c.strokeStyle=i?`rgba(255,255,255,${.5+.45*Math.max(0,Math.sin(t*6-i*.55))})`:'rgba(255,255,255,.4)';c.lineWidth=3;c.beginPath();c.roundRect(X+1.5,y+1.5,sw-3,h-3,5);c.stroke()}}
  c.globalAlpha=1}
const mmss=m=>{const a=Math.floor(m),s=Math.floor((m-a)*60);return String(a).padStart(2,'0')+':'+String(s).padStart(2,'0')};
function hud(t){let s,l='';
  if(t<4.05){s=mmss((t*37.3)%90);l='TEMPO DE JOGO'}
  else if(t<11.3){s=mmss(pm(t));l='GOLS EM CADA MINUTO'}
  else if(t<14.95){s='90:00';l='GOLS EM CADA MINUTO'}
  else if(t<17.95)s=mmss(mix(90,68,sg(t,14.95,15.5,io)));else if(t<20.1)s=mmss(mix(68,76,sg(t,17.95,18.4,io)));else if(t<23.6)s=mmss(mix(76,65,sg(t,20.1,20.6,io)));
  else if(t<27.8)s='';else if(t<33.3){const m=76+sg(t,28.05,29.2,x=>x)*14;s=m<90?mmss(m):"90+"+Math.floor(1+13*sg(t,29.2,29.9))+"'"}
  else{const i=CT.findIndex((a,j)=>t>=a&&t<CT[j+1]);let ac=0;if(i<0)ac=991;else{for(let j=0;j<i;j++)ac+=CL[j][1];ac+=Math.round(CL[i][1]*sg(t,CT[i],CT[i]+.4))}s=t<37.3?ac:'';l=t<37.3?'GOLS NA CARREIRA':''}
  if(t>=14.95&&t<23.6)l='TEMPO DE JOGO';if(t>=27.8&&t<33.3)l='RETA FINAL';
  const yy=(t>=20.12&&t<23.62)||(t>=33.3&&t<37.3&&CT.findIndex((a,j)=>t>=a&&t<CT[j+1])%2===1),h=$('hud');h.style.opacity=s===''?0:1;$('hudt').textContent=s;h.style.color=yy?'#0b0b0b':'#fff';$('hudp').style.background=yy?'#0b0b0b':Y;$('hudp').style.opacity=(t*2)%1<.6?1:.25;
  const L=$('hudl');L.textContent=l;L.style.opacity=l?1:0;L.style.color=yy?'#0b0b0b':'#cfcfcf';$('mos').style.opacity=yy?0:1-sg(t,41,41.4);$('mosk').style.opacity=yy?1:0}
function draw(t){
  c.clearRect(0,0,1080,1920);cuts.forEach(e=>S(e,0));
  const[sx,sy]=shake(t);$('cam').style.transform=`translate3d(${sx.toFixed(2)}px,${sy.toFixed(2)}px,0) scale(1.03)`;
  let f=0;for(const[h,a]of FL)if(t>=h&&t<h+.3)f=Math.max(f,a*(1-(t-h)/.3)**2);$('fl').style.opacity=f;
  $('po').style.transform=`translateY(${-t*9}px) scale(1.3)`;
  $('campo').style.opacity=t<4?0:(t>=20.1&&t<23.6?.0:.07)+(t>4&&t<11.3?.03:0);$('campo').style.transform=`scale(${1+t*.004})`;
  // CENA 1
  const N=$('n1');if(t<4.05){N.textContent=Math.floor((t*37.3)%90)+1;const b=t>=1.4&&t<2.8;S(N,1,b?0:0,b?10:0,(b?1:1.0)+.05*(t%1.4))}else S(N,0);
  S($('fA'),t<1.4||(t>=2.8&&t<4.05)?1:0,0,0,1.1+.05*t);S($('fB'),t>=1.4&&t<2.8?1:0,mix(24,-24,cl((t-1.4)/1.4)),0,1.12+.05*(t-1.4));
  if(t<1.4)place($('cGrito'),1500,AR.cGrito,mix(585,555,t/1.4),1990,1,1.0+.07*t);
  else if(t<2.8){const p=(t-1.4)/1.4;place($('cSiu'),1420,AR.cSiu,560,1880,1,1.02+.08*p,mix(-26,20,p),mix(60,-10,out(cl(p*2.6))))}
  else if(t<4.05){const p=(t-2.8)/1.25;place($('cGrito'),1500,AR.cGrito,560,2190,1,1.42+.12*p)}
  slam(q[0],t,-.12,1.4);slam(q[1],t,.62,1.4);slam(q[2],t,1.44,2.8);slam(q[3],t,2.1,2.8);slam(q[4],t,2.84,4.05,2.4,.05);slam(q[5],t,3.18,4.05,1.7,.05);
  let pe=t<4.05?1:0;
  // CENA 2
  if(t>=4.0&&t<11.3)grade(t);slam($('i1'),t,9.72,11.3);slam($('i2'),t,10.28,11.3,2.3);slam($('i3'),t,10.55,11.3,2.3);
  side($('src1'),t,8.4,14.7,0);
  // CENA 3
  if(t>=11.3&&t<23.62)barras(t);
  if(t>=12.1&&t<14.95){const p=sg(t,12.1,12.6);place($('cReal'),1060,AR.cReal,mix(1100,800,p),1402,p*(1-cl((t-14.8)/.15)),1+.03*(t-12.1));}
  if(t>=12.1&&t<14.95)pe=.75*sg(t,12.1,12.6);
  side($('l1'),t,13.6,14.92);slam($('l2'),t,14.22,14.92,2.2);
  HI.forEach(([m,a,b,e,z],i)=>{const st=i==2?20.25:a+.1;slam($('m'+i),t,st,z,2);const C=$('c'+i);side(C,t,b,z,-60);C.textContent=Math.round(R[m-1]*sg(t,b,e));side($('d'+i),t,b+.12,z,-60)});
  if(t>=15&&t<17.95){const p=sg(t,15,15.45);place($('cManu'),1030,AR.cManu,mix(1200,775,p),1402,1,1+.025*(t-15),0,0);pe=.7}
  if(t>=17.95&&t<20.12){const p=sg(t,17.97,18.4);place($('cSiu'),1000,AR.cSiu,mix(1200,800,p),1395,1,1+.03*(t-18));pe=.6}
  const ay=t>=19.85&&t<23.75?sg(t,19.88,20.25,io):0;$('amar').style.clipPath=`circle(${ay*1300}px at 330px 1000px)`;
  if(t>=20.12&&t<23.75){const p=sg(t,20.15,20.6);place($('cGrito'),1060,AR.cGrito,mix(1350,770,p),1402,1,(1+.02*(t-20))*(t>22.12?1.03:1));}
  slam($('tag'),t,22.85,23.6,1.4);
  $('iris').style.clipPath='none';$('iris').style.background=t>=23.3&&t<23.62?`radial-gradient(circle at 50% 45%,transparent ${(1-sg(t,23.32,23.6,x=>x*x))*1250}px,#0b0b0b ${(1-sg(t,23.32,23.6,x=>x*x))*1250+2}px)`:'none';
  // CENA 4
  const pr=t>=23.62&&t<27.8;const L=$('luz');L.style.opacity=pr?mix(.1,.95,sg(t,23.8,27.4,x=>x))*(1+.14*Math.sin(t*mix(7,16,(t-23.6)/4.2))):t>=37.3?.55:0;
  const P=$('p1');if(pr){const m=mix(76,90,Math.pow(cl((t-23.7)/3.9),1.35));P.textContent=mmss(m);S(P,sg(t,23.62,23.8),0,0,1+.03*Math.pow(Math.max(0,Math.sin(t*mix(6,12,(t-23.6)/4.2))),6));P.style.color=t>26.1?Y:'#fff';
    place($('cAponta'),1230,AR.cAponta,mix(610,545,sg(t,23.65,24.3)),1790,1,mix(1.0,1.13,(t-23.62)/4.2));pe=1}else S(P,0);
  slam($('p2'),t,26.62,27.8);slam($('p3'),t,27.12,27.8,2.2);
  if(t>=27.75&&t<33.3)calor(t);const hn=HV.reduce((s,n,i)=>s+(t>=ht(i)?Math.round(n*cl((t-ht(i))/.1)):0),0);
  const H=$('h1');H.textContent=hn;if(t>=27.95&&t<33.25)S(H,1,0,0,1+.16*Math.exp(-7*Math.max(0,t-29.4))*(t>=29.4));else S(H,0);
  side($('h2'),t,29.3,33.25);side($('h3'),t,29.75,33.25);side($('h4'),t,31.86,33.25);
  // CENA 5
  const i=CT.findIndex((a,j)=>t>=a&&t<CT[j+1]);$('bg').style.background=i>=0&&i%2?Y:'radial-gradient(ellipse 75% 50% at 50% 42%,#262626 0%,#0b0b0b 100%)';
  CL.forEach(([n,g,im],j)=>{const on=i===j,p=on?(t-CT[j])/(CT[j+1]-CT[j]):0;S($('kg'+j),on?1:0,mix(j%2?70:-70,0,out(p)),0,1+.06*p);S($('k'+j),on?1:0,0,mix(60,0,out(cl(p*3))));S($('kl'+j),on?1:0,0,mix(90,0,out(cl(p*3))));
    if(on){pe=.95;if(im)place($(im),im==='cNb'?1380:im==='cReal'?1080:im==='cManu'?1080:1330,AR[im],mix(j%2?700:380,540,out(cl(p*2.2))),im==='cNb'?1830:im==='cReal'||im==='cManu'?1500:im==='cPor'?1760:1720,1,1+.09*p)}});
  const m0=$('mil0'),m1=$('mil1');if(t>=37.3){const s=mix(1.35,1,sg(t,37.3,37.75))*(1+.006*(t-37.3));S(m0,1,0,0,s);S(m1,1,0,0,s);const fi=mix(0,.86,sg(t,37.5,38.6,io))+.008*Math.sin(t*3);m1.style.clipPath=`inset(${((1-fi)*100).toFixed(2)}% 0 0 0)`;
    place($('cNa'),1400,AR.cNa,540,1900,1,mix(1.18,1.04,sg(t,37.3,37.9))+.012*(t-37.9),0,0);pe=1;mil(t)}else{S(m0,0);S(m1,0)}
  slam($('z1'),t,37.5,D+1);slam($('z2'),t,38.02,D+1,2.2);slam($('z3'),t,39.24,D+1,1.7);S(lg,sg(t,41,41.4),0,mix(40,0,sg(t,41,41.5)),1);S($('src2'),sg(t,37.6,38));
  $('pe').style.opacity=pe;$('vig').style.opacity=t>=20.1&&t<23.6?.35:1;
  // cortinas
  const cur=(a,b)=>t>=a&&t<b?mix(-101,101,(t-a)/(b-a)):null;const cc=cur(3.88,4.22)??cur(27.6,27.98)??cur(33.12,33.46);$('cort').style.transform=`translateX(${cc??-101}%)`;
  hud(t);
  const yl=t>=20.1&&t<23.55;leg.style.textShadow=yl?'none':'';
  LEG.forEach((g,j)=>{const a=g[0][1],nx=LEG[j+1]?LEG[j+1][0][1]:99,b=Math.min(g[g.length-1][2]+.35,nx),e=$('L'+j),on=t>=a-.04&&t<b;e.style.visibility=on?'visible':'hidden';if(!on)return;
    const p=out(cl((t-a+.04)/.14));e.style.transform=`translateY(${(1-p)*18}px) scale(${mix(.94,1,p)})`;[...e.children].forEach((s,k)=>{const w=g[k],act=t>=w[1]-.02&&(k+1<g.length?t<g[k+1][1]-.02:1);s.style.color=yl?(act?'#0b0b0b':'rgba(11,11,11,.5)'):(act?Y:'#fff');s.style.transform=act?`scale(${1+.08*Math.exp(-8*Math.max(0,t-w[1]))})`:'none'})});
  leg.style.top='1575px';
}
let _t=0;const rel={get t(){return _t},set t(v){_t=v;draw(v)}};
window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});tl.to(rel,{t:D,duration:D,ease:'none'},0);window.__timelines["main"]=tl;
draw(0);Promise.all(['400 90px Goatsark','700 90px "Barlow Condensed"','500 30px "Barlow Condensed"','400 90px "League Gothic"'].map(x=>document.fonts.load(x))).then(()=>draw(_t));
</script></body></html>
