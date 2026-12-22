<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{font-family:"Six Caps";src:url("assets/fonts/SixCaps.woff2") format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:700;src:url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2")}
@font-face{font-family:"Barlow Semi Condensed";font-weight:800;src:url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2")}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;font-family:"Barlow Condensed",sans-serif;font-weight:700;color:#fff;text-transform:uppercase;perspective:1800px}
.sc{position:absolute;inset:0;overflow:hidden;background:#0b0b0b;opacity:0}
.am{background:#ffd318}.br{background:#e9e7e1}
.cam{position:absolute;inset:0;transform-origin:50% 42%}
.a{position:absolute}
.cx{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}
.num{font-family:"Six Caps",sans-serif;font-weight:400;color:#ffd318;line-height:1;letter-spacing:.02em}
.b8{font-family:"Barlow Semi Condensed",sans-serif;font-weight:800;line-height:1;white-space:nowrap}
.pr{color:#0b0b0b}.am-t{color:#ffd318}
.oc{color:transparent;-webkit-text-stroke:4px #ffd318}
.op{color:transparent;-webkit-text-stroke:5px #0b0b0b}
img.pp{position:absolute;filter:drop-shadow(0 26px 40px rgba(0,0,0,.5))}
.som{position:absolute;left:0;bottom:0;width:1080px;height:720px;background:linear-gradient(180deg,rgba(11,11,11,0) 0%,rgba(11,11,11,.93) 48%,#0b0b0b 100%)}
.bgf{position:absolute;left:-60px;top:-60px;width:1200px;height:2040px;object-fit:cover}
.rol{position:absolute;overflow:hidden}.rol>div{position:absolute;left:0;top:0;width:100%;text-align:center}
.rol span{display:block}
.dg{display:inline-block;overflow:hidden;vertical-align:top}
.vl{position:absolute;transform:skewX(-20deg)}
.bl{position:absolute;top:0;width:181px;height:1920px;background:#fff}
.tl{position:absolute;width:271px;height:275px;background:#ffd318}
.porta{position:absolute;left:0;width:1080px;height:962px;background:#0b0b0b}
.bar{position:absolute;overflow:hidden}
.bola{position:absolute;border-radius:50%}
.wall{position:absolute;width:330px}.wall img{display:block;width:330px;height:440px;object-fit:cover;object-position:50% 20%;margin-bottom:22px}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="33.6" data-width="1080" data-height="1920">

<!-- 1: quarenta anos -->
<div class="sc" id="s1" style="opacity:1"><div class="cam" id="c1">
  <div class="cx num" id="n40" style="top:275px;font-size:1160px;letter-spacing:.16em;padding-left:.16em">40</div>
  <img class="pp" id="i1" src="assets/img/est-a.webp" alt="" style="left:130px;top:745px;width:820px"/>
  </div><div class="som"></div>
  <div class="cx b8" id="anos" style="top:1390px;font-size:260px">anos</div>
  <div id="regua" class="a" style="left:0;top:1440px;width:1080px;height:240px;overflow:hidden"><div id="reg" class="a" style="left:540px;top:0">{{REGUA}}</div>
   <div class="a" id="pino" style="left:534px;top:0;width:12px;height:112px;background:#ffd318"></div></div>
  <div class="a" id="pausa" style="left:420px;top:1400px;width:240px;height:260px"><i class="a" style="left:0;top:0;width:88px;height:260px;background:#ffd318"></i><i class="a" style="left:152px;top:0;width:88px;height:260px;background:#ffd318"></i></div>
</div>

<!-- 2: acelerou -->
<div class="sc" id="s2a"><div class="cam" id="c2a">
  <div class="cx num" id="w2a" style="top:300px;font-size:475px"><span style="display:inline-block;transform:scaleY(1.45);transform-origin:50% 0">Cristiano</span></div>
  <img class="pp" id="i2a" src="assets/img/aquece.webp" alt="" style="left:190px;top:790px;width:700px"/></div></div>
<div class="sc br" id="s2b"><div class="cam" id="c2b">
  <div class="cx num pr" id="w2b" style="top:300px;font-size:580px"><span style="display:inline-block;transform:scaleY(1.3);transform-origin:50% 0">Ronaldo</span></div>
  <img class="pp" id="i2b" src="assets/img/corre.webp" alt="" style="left:70px;top:900px;width:940px"/></div></div>
<div class="sc am" id="s2c"><div class="cam" id="c2c">
  <div id="vels" class="a" style="inset:0">{{VEL}}</div>
  <img class="pp" id="i2c" src="assets/img/chute.webp" alt="" style="left:30px;top:460px;width:1020px"/>
  <div class="a" id="acel" style="left:-120px;top:1330px;width:1320px;height:330px;background:#0b0b0b;transform:skewX(-12deg)"><div class="b8 am-t" style="text-align:center;font-size:216px;padding-top:46px">acelerou!</div></div></div></div>

<!-- 3: 2025 -->
<div class="sc" id="s3"><div class="cam" id="c3">
  <img class="bgf" id="b3" src="assets/img/fundo-capitao.jpg" alt=""/>
  <div class="a b8" id="a2025" style="left:60px;top:160px;font-size:250px;height:250px">{{D2025}}</div>
  <img class="pp" id="i3" src="assets/img/completa.webp" alt="" style="left:332px;top:445px;width:690px;-webkit-mask-image:linear-gradient(#000 80%,transparent 98%);mask-image:linear-gradient(#000 80%,transparent 98%)"/></div>
  <div class="som"></div>
  <div class="a num" id="n41" style="left:70px;top:1010px;font-size:720px;line-height:.9">41</div>
  <div class="a b8" id="g41" style="left:500px;top:1390px;font-size:230px">gols</div>
</div>

<!-- 4: 2026 -->
<div class="sc am" id="s4"><div class="cam" id="c4">
  <div class="a b8 pr" id="a2026" style="left:60px;top:160px;font-size:250px;height:250px">{{D2026}}</div>
  <div class="a num pr" id="n3" style="left:55px;top:560px;font-size:1080px;line-height:.95">3</div>
  <div class="a num pr" id="n4" style="right:45px;top:560px;font-size:1080px;line-height:.95">4</div>
  <img class="pp" id="i4" src="assets/img/comemora.webp" alt="" style="left:260px;top:470px;width:590px"/></div>
  <div class="cx b8 pr" id="g34" style="top:1625px;font-size:200px;display:none">gols</div>
  <div class="a" id="fita1" style="left:-200px;top:1330px;width:1500px;height:170px;background:#0b0b0b;transform:rotate(-5deg);overflow:hidden"><div class="a b8 am-t" id="ft1" style="left:0;top:18px;font-size:124px">gols gols gols gols gols gols gols gols gols gols</div></div>
  <div class="a" id="fita2" style="left:-200px;top:1500px;width:1500px;height:130px;background:#fff;transform:rotate(3deg);overflow:hidden"><div class="a b8 pr" id="ft2" style="left:0;top:14px;font-size:92px">e contando + e contando + e contando + e contando + e contando +</div></div>
</div>

<!-- 5: barras -->
<div class="sc" id="s5"><div class="cam" id="c5">
  <div class="a b8" id="t5a" style="left:64px;top:160px;font-size:150px">2 anos</div>
  <div class="a b8 am-t" id="t5b" style="left:64px;top:305px;font-size:150px">seguidos</div>
  <img class="pp" id="i5a" src="assets/img/est-b.webp" alt="" style="left:140px;top:500px;width:370px"/>
  <img class="pp" id="i5b" src="assets/img/est-c.webp" alt="" style="left:575px;top:612px;width:360px"/>
  <div class="a" id="tapa5" style="left:0;top:1500px;width:1080px;height:420px;background:#0b0b0b"></div>
  <div class="bar" id="b25" style="left:130px;top:803px;width:390px;height:697px;background:#ffd318"><div class="b8 pr" style="text-align:center;padding-top:222px;font-size:230px" id="v25">41</div><div class="b8 pr" style="text-align:center;padding-top:100px;font-size:84px">2025</div></div>
  <div class="bar" id="b26" style="left:560px;top:922px;width:390px;height:578px;background:#fff"><div class="b8 pr" style="text-align:center;padding-top:103px;font-size:230px" id="v26">34</div><div class="b8 pr" style="text-align:center;padding-top:100px;font-size:84px">2026</div></div>
  <div id="ln" class="a" style="left:40px;top:985px;width:930px;height:10px;background:repeating-linear-gradient(90deg,#e0261b 0 34px,transparent 34px 54px)"></div>
  <div class="a b8" id="l30" style="left:890px;top:925px;font-size:92px;background:#e0261b;color:#fff;padding:8px 22px 18px">30</div>
  <div class="cx b8" id="d40" style="top:1530px;font-size:128px">depois dos <span class="am-t">40</span></div>
</div></div>

<!-- 6: 41 + 34 = 75 -->
<div class="sc" id="s6"><div class="cam" id="c6">
  <div class="a" id="k41" style="left:70px;top:560px;width:440px;height:700px;background:#ffd318"><div class="num pr" style="text-align:center;font-size:640px;padding-top:24px">41</div></div>
  <div class="a" id="k34" style="left:570px;top:560px;width:440px;height:700px;background:#fff"><div class="num pr" style="text-align:center;font-size:640px;padding-top:24px">34</div></div>
  <div class="a b8" id="mais" style="left:465px;top:835px;width:150px;height:150px;background:#0b0b0b;border-radius:50%"><i class="a" style="left:30px;top:66px;width:90px;height:18px;background:#fff"></i><i class="a" style="left:66px;top:30px;width:18px;height:90px;background:#fff"></i></div>
  <div class="cx num" id="n75" style="top:290px;font-size:1080px;letter-spacing:.1em;padding-left:.1em">75</div>
  <img class="pp" id="i6" src="assets/img/cabeca.webp" alt="" style="left:60px;top:890px;width:860px"/></div>
  <div class="som" id="som6"></div>
  <div class="cx b8" id="g75" style="top:1400px;font-size:260px">gols</div>
  <div id="cacos" class="a" style="inset:0">{{CACOS}}</div>
</div>
<div class="sc" id="s6b"><div class="cam" id="c6b">
  <img class="bgf" id="b6" src="assets/img/fundo-costas.jpg" alt=""/>
  <img class="pp" id="i6b" src="assets/img/costas.webp" alt="" style="left:-30px;top:880px;width:1090px"/></div>
  <div class="cx num" id="fimA" style="top:285px;font-size:560px;color:#fff;clip-path:polygon(0 0,100% 0,100% 38%,0 66%)">o fim?</div>
  <div class="cx num" id="fimB" style="top:285px;font-size:560px;color:#fff;clip-path:polygon(0 66%,100% 38%,100% 110%,0 110%)">o fim?</div>
  <div class="a" id="corte" style="left:-40px;top:655px;width:1180px;height:14px;background:#ffd318;transform:rotate(-8.3deg);transform-origin:0 50%"></div>
</div>

<!-- 7: carreira 991 -->
<div class="sc" id="s7"><div class="cam" id="c7">
  <div class="a" id="muro" style="left:-140px;top:-260px;width:1400px;height:2500px;transform:rotate(-9deg)">{{MURO}}</div>
  <div class="a" id="veu7" style="inset:-100px;background:#0b0b0b;opacity:.25"></div>
  <div class="cx" id="n991" style="top:330px;height:1010px">{{D991}}</div>
  <img class="pp" id="i7" src="assets/img/est-c.webp" alt="" style="left:235px;top:1010px;width:610px"/></div>
  <div class="som" id="som7"></div>
  <div class="cx b8" id="g991" style="top:1420px;font-size:230px">gols</div>
</div>

<!-- 8: gol mil, faltam 9 -->
<div class="sc" id="s8"><div class="cam" id="c8">
  <div class="cx num oc" id="mO" style="top:430px;font-size:900px">1.000</div>
  <div class="cx num" id="mC" style="top:430px;font-size:900px">1.000</div>
  <div class="a" id="trilho" style="left:90px;top:1440px;width:900px;height:44px;border:5px solid #fff"><i class="a" id="enche" style="left:0;top:0;height:34px;width:882px;background:#ffd318;transform-origin:0 50%"></i></div>
  <div class="cx b8" id="g1000" style="top:1520px;font-size:120px"><span id="k1000">991</span> <span style="opacity:.55">/ 1.000</span></div>
</div></div>
<div class="sc am" id="s8b"><div class="cam" id="c8b">
  <div class="a b8 pr" id="fs" style="left:60px;top:165px;font-size:178px;line-height:.92">faltam<br/>só</div>
  <div class="cx num pr" id="n9" style="top:400px;font-size:1420px">9</div>
  <img class="pp" id="i8" src="assets/img/corre.webp" alt="" style="left:380px;top:900px;width:740px"/>
  <div id="nove">{{BOLAS}}</div></div>
</div>

<!-- 9: a idade passa, o Cris fica -->
<div class="sc" id="s9"><div class="cam" id="c9">
  <div class="rol" id="rl" style="left:0;top:360px;width:1080px;height:1100px"><div class="num" id="rlt" style="font-size:1100px;line-height:1100px">{{IDADES}}</div></div>
  <div class="cx b8" id="passa" style="top:1450px;font-size:150px">a idade passa</div></div>
</div>
<div class="sc" id="st"><img class="a" id="st0" src="assets/img/foto-capitao.jpg" alt="" style="inset:0;width:1080px;height:1920px;object-fit:cover"/><img class="a" id="st1" src="assets/img/foto-comemora.jpg" alt="" style="inset:0;width:1080px;height:1920px;object-fit:cover"/><img class="a" id="st2" src="assets/img/foto-corre.jpg" alt="" style="inset:0;width:1080px;height:1920px;object-fit:cover"/></div>
<div class="sc" id="s10"><div class="cam" id="c10">
  <div class="cx num" id="cris" style="top:290px;font-size:900px;letter-spacing:.035em;padding-left:.035em">Cris</div>
  <img class="pp" id="i10" src="assets/img/est-a.webp" alt="" style="left:90px;top:900px;width:900px"/></div>
  <div class="som"></div>
  <div class="cx b8" id="fica" style="top:1385px;font-size:330px">fica.</div>
</div>

<div id="portas"><div class="porta" id="p1" style="top:0;border-bottom:16px solid #fff"></div><div class="porta" id="p2" style="top:958px;border-top:16px solid #fff"></div></div>
<div id="blinds">{{BLINDS}}</div>
<div id="grid">{{GRID}}</div>
<div id="wedge" class="a" style="left:-900px;top:-300px;width:260px;height:2600px;background:#ffd318;transform:rotate(14deg)"></div>
<div id="flash"></div>
<div style="position:absolute;inset:0;overflow:hidden;pointer-events:none"><img id="grain" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.09;mix-blend-mode:overlay"/></div>
<img id="logo" data-layout-ignore src="assets/img/mosca-goat.png" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:50;filter:drop-shadow(0 2px 6px rgba(0,0,0,.75))"/>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="33.6" data-track-index="10" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
const F=(s,a,b,t)=>tl.fromTo(s,a,{...b,immediateRender:false},t), E=(s,a,b,t)=>tl.fromTo(s,a,b,t), T=(s,b,t)=>tl.to(s,b,t);
const on=(s,t)=>tl.set(s,{opacity:1},t), off=(s,t)=>tl.set(s,{opacity:0},t), cut=(a,b,t)=>{off(a,t);on(b,t)};
const fl=(t,o=.5,d=.2)=>F("#flash",{opacity:o},{opacity:0,duration:d,ease:"power2.out"},t);
const treme=(c,t,k=1)=>T(c,{keyframes:{x:[0,-22*k,15*k,-9*k,4*k,0],y:[0,10*k,-8*k,4*k,0,0],rotation:[0,-.7*k,.5*k,-.2*k,0,0]},duration:.36,ease:"none"},t);
const conta=(id,de,ate,t,d)=>{const o={v:de},e=document.querySelector(id);tl.fromTo(o,{v:de},{v:ate,duration:d,ease:"power2.out",immediateRender:false,onUpdate(){e.textContent=Math.round(o.v)}},t)};
const zoom=(c,a,b,t,d,e="none")=>F(c,{scale:a},{scale:b,duration:d,ease:e},t);

// 1. bate o 40; régua de idades corre e para; pausa
E("#n40",{scale:1.7,opacity:.85},{scale:1,opacity:1,duration:.24,ease:"expo.in"},.02);fl(.26,.7);treme("#c1",.27,1.3);
E("#i1",{y:1300},{y:0,duration:.55,ease:"expo.out"},.12);
E("#anos",{opacity:0,scaleY:0,transformOrigin:"50% 100%"},{opacity:1,scaleY:1,duration:.26,ease:"back.out(2)"},.66);
T("#anos",{opacity:0,y:120,duration:.18,ease:"power3.in"},1.24);
E("#regua",{opacity:0},{opacity:1,duration:.15},1.4);
E("#reg",{x:0},{x:-3300,duration:1.88,ease:"power2.out"},1.4);
zoom("#c1",1,1.1,.7,2.6);
// parou: congela, perde a cor
T("#i1",{filter:"grayscale(1) brightness(.7) drop-shadow(0 26px 40px rgba(0,0,0,.5))",duration:.14},3.27);T("#n40",{color:"#5d5d5d",duration:.14},3.27);
off("#regua",3.3);E("#pausa",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.16,ease:"power4.in"},3.18);treme("#c1",3.34,.6);
// 2. solta: três fotos, três fundos; cada palavra na hora em que é dita
F("#s1",{x:0,filter:"blur(0px)"},{x:-1080,filter:"blur(22px)",duration:.16,ease:"power3.in"},3.64);cut("#s1","#s2a",3.8);
F("#c2a",{x:1000,filter:"blur(20px)"},{x:0,filter:"blur(0px)",duration:.26,ease:"expo.out"},3.8);
E("#w2a",{scaleX:1.5},{scaleX:1,duration:.4,ease:"expo.out"},3.8);zoom("#i2a",1,1.12,3.8,.5);
on("#s2b",4.27);F("#s2b",{clipPath:"polygon(0 100%,100% 130%,100% 130%,0 100%)"},{clipPath:"polygon(0 -30%,100% 0%,100% 130%,0 100%)",duration:.2,ease:"power3.inOut"},4.21);
E("#i2b",{y:420,scale:.9},{y:0,scale:1,duration:.4,ease:"expo.out"},4.27);zoom("#c2b",1,1.08,4.35,.85);
E("#w2b",{y:-500},{y:0,duration:.3,ease:"back.out(1.5)"},4.29);
on("#s2c",5.08);F("#s2c",{clipPath:"polygon(100% 0,130% 0,130% 100%,130% 100%)"},{clipPath:"polygon(-40% 0,130% 0,130% 100%,0% 100%)",duration:.2,ease:"power3.inOut"},5.04);
E("#i2c",{x:760,rotation:5},{x:0,rotation:0,duration:.36,ease:"expo.out"},5.08);
E("#acel",{x:1300},{x:0,duration:.24,ease:"expo.out"},5.2);fl(5.24,.35);treme("#c2c",5.26,1.4);
T("#i2c",{x:-60,duration:.6,ease:"none"},5.45);off(["#s2a","#s2b"],5.4);
for(let i=0;i<14;i++)F("#vl"+i,{x:1500},{x:-1700,duration:.42+.06*(i%5),ease:"none",repeat:2},5.05+(i%7)*.06);
// 3. portas que fecham e abrem -> 2025 em odômetro
E("#p1",{y:-970},{y:0,duration:.16,ease:"power3.in"},5.78);E("#p2",{y:970},{y:0,duration:.16,ease:"power3.in"},5.78);cut("#s2c","#s3",5.95);
F("#p1",{y:0},{y:-970,duration:.28,ease:"power4.inOut"},5.99);F("#p2",{y:0},{y:970,duration:.28,ease:"power4.inOut"},5.99);
E("#i3",{scale:1.35,transformOrigin:"50% 20%"},{scale:1,duration:.6,ease:"expo.out"},6.0);
for(let i=0;i<4;i++)E("#a2025 .r"+i,{y:0},{y:-(9*250),duration:.7+.12*i,ease:"power4.inOut"},6.02);
F("#b3",{scale:1.12,x:-30},{scale:1,x:30,duration:3.7,ease:"none"},5.95);zoom("#c3",1,1.07,6.6,3);
E("#n41",{y:900},{y:0,duration:.3,ease:"back.out(1.4)"},8.16);fl(8.27,.5);treme("#c3",8.27,1.3);conta("#n41",12,41,8.16,.42);
E("#g41",{x:900,skewX:-25},{x:0,skewX:0,duration:.34,ease:"expo.out"},8.78);
// 4. cubo 3D -> 2026 em amarelo
F("#s3",{rotationY:0,x:0,transformOrigin:"100% 50% 0"},{rotationY:-88,x:-1080,duration:.4,ease:"power3.inOut"},9.3);
on("#s4",9.31);F("#s4",{rotationY:88,x:1080,transformOrigin:"0% 50% 0"},{rotationY:0,x:0,duration:.4,ease:"power3.inOut"},9.3);off("#s3",9.7);
for(let i=0;i<4;i++)E("#a2026 .r"+i,{y:0},{y:-(9*250),duration:.6+.1*i,ease:"power4.inOut"},9.6);
E("#i4",{y:1500},{y:0,duration:.55,ease:"expo.out"},9.62);T("#i4",{keyframes:{y:[0,-34,0]},duration:.3,ease:"sine.inOut"},11.55);
E("#n3",{x:-600},{x:0,duration:.26,ease:"power4.in"},11.38);E("#n4",{x:600},{x:0,duration:.26,ease:"power4.in"},11.38);fl(11.64,.55);treme("#c4",11.64,1.4);
E("#fita1",{x:-1600},{x:0,duration:.34,ease:"expo.out"},12.28);F("#ft1",{x:0},{x:-420,duration:2,ease:"none"},12.28);
E("#fita2",{x:1600},{x:0,duration:.34,ease:"expo.out"},13.1);F("#ft2",{x:-500},{x:-160,duration:1,ease:"none"},13.1);zoom("#c4",1,1.05,9.8,4.1);
// 5. persianas -> barras
for(let i=0;i<6;i++){E("#bl"+i,{scaleY:0,transformOrigin:i%2?"50% 100%":"50% 0%"},{scaleY:1,duration:.18,ease:"power3.in"},13.72+i*.025);F("#bl"+i,{scaleY:1,transformOrigin:i%2?"50% 0%":"50% 100%"},{scaleY:0,duration:.24,ease:"power3.out"},14.06+i*.025)}
cut("#s4","#s5",14.04);
E("#t5a",{x:-700},{x:0,duration:.32,ease:"expo.out"},14.14);E("#t5b",{x:-900},{x:0,duration:.34,ease:"expo.out"},14.62);
E("#b25",{y:760},{y:0,duration:.5,ease:"back.out(1.2)"},14.2);E("#i5a",{y:1100},{y:0,duration:.6,ease:"back.out(1.2)"},14.26);
E("#b26",{y:640},{y:0,duration:.5,ease:"back.out(1.2)"},14.5);E("#i5b",{y:1100},{y:0,duration:.6,ease:"back.out(1.2)"},14.56);
E("#ln",{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.4,ease:"power2.inOut"},15.5);E("#l30",{scale:0,rotation:-30},{scale:1,rotation:0,duration:.26,ease:"back.out(2.4)"},15.84);
T(["#v25","#v26"],{keyframes:{scale:[1,1.14,1]},duration:.32,ease:"sine.inOut"},15.98);
E("#d40",{opacity:0,rotationX:-90,y:60,transformPerspective:900},{opacity:1,rotationX:0,y:0,duration:.34,ease:"back.out(1.7)"},16.92);treme("#c5",17.3,.5);zoom("#c5",1,1.03,14.4,3.4);
// 6. cunha diagonal -> cartas 41 e 34 batem e viram 75
F("#wedge",{x:0},{x:2500,duration:.42,ease:"power2.inOut"},17.68);
on("#s6",17.7);F("#s6",{clipPath:"polygon(-60% 0,-60% 0,-95% 100%,-95% 100%)"},{clipPath:"polygon(-60% 0,150% 0,115% 100%,-95% 100%)",duration:.42,ease:"power2.inOut"},17.68);off("#s5",18.12);
E("#k41",{x:-700,rotation:-25},{x:0,rotation:-4,duration:.4,ease:"back.out(1.4)"},18.0);E("#k34",{x:700,rotation:25},{x:0,rotation:4,duration:.4,ease:"back.out(1.4)"},18.35);
E("#mais",{scale:0,rotation:-180},{scale:1,rotation:0,duration:.35,ease:"back.out(2)"},18.75);
T("#k41",{x:-70,rotation:-9,duration:.3,ease:"power2.out"},19.25);T("#k34",{x:70,rotation:9,duration:.3,ease:"power2.out"},19.25);
T("#k41",{x:250,rotation:0,duration:.17,ease:"power4.in"},19.58);T("#k34",{x:-250,rotation:0,duration:.17,ease:"power4.in"},19.58);off(["#k41","#k34","#mais"],19.76);
E("#n75",{opacity:0,scale:.2},{opacity:1,scale:1,duration:.34,ease:"back.out(2)"},19.75);fl(19.76,.85,.26);treme("#c6",19.78,1.7);
for(let i=0;i<22;i++){const g=i*2.399,r=700+(i*173)%700;tl.set("#cc"+i,{opacity:1},19.76);E("#cc"+i,{x:0,y:0,rotation:0,opacity:0},{x:Math.cos(g)*r,y:Math.sin(g)*r*1.3,rotation:(i%2?1:-1)*500,opacity:1,duration:.6,ease:"power2.out"},19.76);tl.set("#cc"+i,{opacity:0},20.36)}
E("#som6",{opacity:0},{opacity:1,duration:.2},19.8);
E("#i6",{y:1500},{y:0,duration:.5,ease:"expo.out"},19.86);E("#g75",{scale:0},{scale:1,duration:.3,ease:"back.out(2)"},20.28);zoom("#c6",1,1.07,20.15,1.1);
// quem disse que era o fim? -> fatia o texto
for(let k=0;k<4;k++)tl.set("#s6",{x:[-70,90,-40,0][k],filter:["hue-rotate(0deg) contrast(1.6)","invert(1)","contrast(1.8)","none"][k]},21.02+k*.045);
cut("#s6","#s6b",21.2);F("#c6b",{scale:1.45},{scale:1.06,duration:.45,ease:"expo.out"},21.2);zoom("#c6b",1.06,1,21.66,1.1);
E(["#fimA","#fimB"],{y:-900},{y:0,duration:.3,ease:"power4.in"},21.72);treme("#c6b",22.02,.8);
E("#corte",{scaleX:0},{scaleX:1,duration:.1,ease:"power4.in"},22.24);tl.set("#corte",{opacity:0},22.42);fl(22.33,.5,.15);
T("#fimA",{x:130,y:-60,rotation:5,duration:.42,ease:"power2.out"},22.34);T("#fimB",{x:-130,y:110,rotation:-7,duration:.42,ease:"power2.out"},22.34);
T(["#fimA","#fimB"],{opacity:0,duration:.1},22.56);
// 7. mergulho pelo número das costas -> muro de fotos -> 991
F("#s6b",{scale:1,transformOrigin:"50% 56%",filter:"blur(0px)"},{scale:4.5,filter:"blur(14px)",duration:.24,ease:"power3.in"},22.56);cut("#s6b","#s7",22.8);
F("#c7",{scale:.6,rotation:6},{scale:1,rotation:0,duration:.5,ease:"expo.out"},22.8);
for(let i=0;i<4;i++)F("#mu"+i,{y:i%2?-700:0},{y:i%2?0:-700,duration:2.9,ease:"power1.out"},22.8);
T("#veu7",{opacity:.86,duration:.3},23.8);
on("#n991",23.8);E("#n991",{opacity:0},{opacity:1,duration:.08},23.8);
for(let i=0;i<3;i++)E("#n991 .r"+i,{y:0},{y:-9*1010,duration:.55+.18*i,ease:"power4.out"},23.8);
fl(24.05,.5);treme("#c7",24.68,1.2);E("#som7",{opacity:0},{opacity:1,duration:.2},23.8);
E("#i7",{y:1300},{y:0,duration:.5,ease:"expo.out"},24.3);E("#g991",{y:300,opacity:0},{y:0,opacity:1,duration:.3,ease:"back.out(1.6)"},25.08);
// 8. mosaico -> 1.000 enchendo -> 9
for(let i=0;i<28;i++){const d=((i%4)+Math.floor(i/4))*.022;E("#tl"+i,{scale:0},{scale:1.02,duration:.16,ease:"power2.in"},25.42+d);F("#tl"+i,{scale:1.02},{scale:0,duration:.2,ease:"power2.out"},25.82+d)}
cut("#s7","#s8",25.8);
E("#mC",{clipPath:"inset(100% 0 0 0)"},{clipPath:"inset(12% 0 0 0)",duration:1.05,ease:"power2.inOut"},25.86);E("#enche",{scaleX:0},{scaleX:.991,duration:1.05,ease:"power2.inOut"},25.86);conta("#k1000",800,991,25.86,1.05);
T("#mO",{keyframes:{scale:[1,1.05,1]},duration:.3},26.85);T("#mC",{keyframes:{scale:[1,1.05,1]},duration:.3},26.85);zoom("#c8",1,1.08,25.9,1.5);
on("#s8b",27.36);F("#s8b",{clipPath:"circle(0px at 890px 1462px)"},{clipPath:"circle(2000px at 890px 1462px)",duration:.34,ease:"power2.in"},27.3);off("#s8",27.68);
E("#fs",{x:-700},{x:0,duration:.3,ease:"expo.out"},27.46);
E("#n9",{opacity:0,rotation:200,scale:.2},{opacity:1,rotation:0,scale:1,duration:.32,ease:"back.out(1.4)"},27.76);fl(27.98,.4);treme("#c8b",27.99,1.4);
E("#i8",{x:900},{x:0,duration:.45,ease:"expo.out"},27.8);
for(let i=0;i<9;i++)E("#bo"+i,{scale:0},{scale:1,duration:.18,ease:"back.out(2.5)"},28.02+i*.045);
// 9. idades passam num rolo; fotos em rajada; Cris fica
F("#s8b",{y:0},{y:-1920,duration:.3,ease:"power4.inOut"},28.58);on("#s9",28.58);F("#s9",{y:1920},{y:0,duration:.3,ease:"power4.inOut"},28.58);off("#s8b",28.9);
E("#rlt",{y:0},{y:-1100*7,duration:1.2,ease:"power2.in"},28.75);E("#passa",{opacity:0,letterSpacing:".3em"},{opacity:1,letterSpacing:"0em",duration:.35,ease:"power3.out"},28.85);
F("#c9",{filter:"blur(0px)"},{filter:"blur(16px)",duration:.4,ease:"power2.in"},29.5);T("#passa",{x:-1300,duration:.3,ease:"power3.in"},29.6);
cut("#s9","#st",29.9);off(["#st1","#st2"],0);on("#st1",29.99);on("#st2",30.08);zoom("#st",1.12,1,29.9,.27);
cut("#st","#s10",30.17);F("#cris",{scale:1.9},{scale:1,duration:.16,ease:"expo.in"},30.12);fl(30.24,.8,.28);treme("#c10",30.26,1.7);
F("#i10",{y:260,scale:1.12},{y:0,scale:1,duration:.4,ease:"expo.out"},30.17);
E("#fica",{y:500},{y:0,duration:.2,ease:"back.out(1.3)"},30.5);treme("#c10",30.64,.7);
F("#c10",{scale:1},{scale:1.07,duration:2.9,ease:"none"},30.7);
tl.fromTo("#grain",{x:0,y:0},{keyframes:{x:[0,-90,60,-140,110,-30,80,-120,20,0],y:[0,70,-110,40,-60,130,-20,90,-140,0]},duration:.42,ease:"steps(10)",repeat:79},0);
tl.set({}, {}, 33.6);
// mosca preta sobre fundo claro
for(const [a,b] of [[4.31,5.86],[9.62,14.1],[27.42,28.74]]){tl.set("#logo",{filter:"brightness(0)"},a);tl.set("#logo",{filter:"drop-shadow(0 2px 6px rgba(0,0,0,.75))"},b)}
window.__timelines["main"]=tl;
</script></body></html>
