<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/gsap.min.js"></script>
<style>
@font-face{font-family:"Six Caps";src:url("assets/fonts/SixCaps.woff2") format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:700;src:url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2")}
@font-face{font-family:"Barlow Semi Condensed";font-weight:800;src:url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2")}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;font-family:"Barlow Condensed",sans-serif;font-weight:700;color:#fff;text-transform:uppercase}
.sc{position:absolute;inset:0;overflow:hidden;background:#0b0b0b;opacity:0}
.sc>.cam{position:absolute;inset:0;transform-origin:50% 40%}
.hal{position:absolute;left:-100px;top:0;width:1280px;height:1700px;background:radial-gradient(ellipse 50% 45% at 50% 48%,#2a2a2a 0%,rgba(11,11,11,0) 100%)}
.cx{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}
.num{font-family:"Six Caps",sans-serif;font-weight:400;color:#ffd318;line-height:1;letter-spacing:.02em}
.b8{font-family:"Barlow Semi Condensed",sans-serif;font-weight:800;line-height:1}
.pil{position:absolute;display:inline-block;background:#ffd318;color:#0b0b0b;border-radius:80px;padding:6px 44px 12px;font-size:84px;line-height:1.05;white-space:nowrap}
.pilp{background:#fff}
img.pp{position:absolute;filter:drop-shadow(0 30px 50px rgba(0,0,0,.55))}
.som{position:absolute;left:0;bottom:0;width:1080px;height:820px;background:linear-gradient(180deg,rgba(11,11,11,0) 0%,rgba(11,11,11,.93) 52%,#0b0b0b 100%)}
.lg{position:absolute;left:60px;width:960px;top:1556px;text-align:center;font-size:66px;line-height:1.1;opacity:0;white-space:nowrap;text-shadow:0 0 10px #000,0 4px 14px #000}
#s1 b{position:absolute;top:0;width:180px;text-align:center;font-size:120px;color:#fff;line-height:1}
.vl{position:absolute;background:#ffd318;transform:skewX(-20deg)}
.fx{position:absolute;left:-500px;width:2200px;height:340px;background:#ffd318;transform-origin:50% 50%}
.fx:nth-child(even){background:#fff}
#grade{position:absolute;left:76px;top:1050px;width:930px;height:310px}
#grade i{position:absolute;width:50px;height:50px;border-radius:50%;background:#ffd318}
#slots{position:absolute;left:73px;top:1130px;width:935px;height:180px}
#slots i{position:absolute;top:0;width:88px;height:180px;border:6px solid #ffd318;border-radius:14px}
.bar{position:absolute;bottom:640px;width:350px;overflow:hidden;border-radius:18px 18px 0 0;background:#ffd318}
.bar img{position:absolute}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#stripes{position:absolute;inset:0}.fx{transform:translateX(2600px)}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="34" data-width="1080" data-height="1920">

<div class="sc" id="s1" style="opacity:1"><div class="cam" id="c1"><div class="hal"></div>
  <div class="cx num" id="n40" style="top:240px;font-size:1150px" data-layout-allow-occlusion>40</div>
  <img class="pp" id="chao" src="assets/img/chao.png" alt="" style="left:60px;top:680px;width:960px"/>
  </div>
  <div class="som"></div>
  <div class="cx b8" id="anos" style="top:1240px;font-size:230px">anos</div>
  <div id="idades" style="position:absolute;left:70px;top:1330px;width:940px;height:130px">{{IDADES}}</div>
</div>

<div class="sc" id="s2"><div class="cam" id="c2"><div class="hal"></div>
  <div id="vels" style="position:absolute;inset:0">{{VEL}}</div>
  <div class="cx num" id="cr1" style="top:270px;font-size:560px;color:transparent;-webkit-text-stroke:5px #ffd318;width:auto;left:0" data-layout-allow-occlusion data-layout-allow-overflow>Cristiano Ronaldo Cristiano Ronaldo</div>
  <img class="pp" id="corre" src="assets/img/corre.png" alt="" style="left:80px;top:360px;width:920px"/></div>
  <div class="som"></div>
  <div class="cx b8" id="acel" style="top:1285px;font-size:196px;color:#ffd318;transform:skewX(-12deg)">acelerou!</div>
</div>

<div class="sc" id="s3"><div class="cam" id="c3"><div class="hal"></div>
  <div class="cx num" id="n41" style="top:330px;font-size:1130px;letter-spacing:.14em;padding-left:.14em" data-layout-allow-occlusion>41</div>
  <img class="pp" id="p25" src="assets/img/p25.png" alt="" style="left:110px;top:560px;width:900px"/></div>
  <div class="som"></div>
  <div class="pil" id="pl25" style="left:64px;top:170px">2025</div>
  <div class="b8" id="fez" style="position:absolute;left:64px;top:300px;font-size:60px;line-height:1.05">o ano em que<br/>fez 40</div>
  <div class="cx b8" id="g41" style="top:1255px;font-size:210px"><span id="k41" style="color:#ffd318">41</span> gols</div>
</div>

<div class="sc" id="s4"><div class="cam" id="c4"><div class="hal"></div>
  <div class="cx num" id="n34" style="top:300px;font-size:1130px;letter-spacing:.24em;padding-left:.24em" data-layout-allow-occlusion>34</div>
  <img class="pp" id="p26" src="assets/img/p26.png" alt="" style="left:110px;top:600px;width:860px"/></div>
  <div class="som"></div>
  <div class="pil pilp" id="pl26" style="left:64px;top:170px">2026</div>
  <div class="b8" id="aos" style="position:absolute;left:64px;top:300px;font-size:60px">aos 41</div>
  <div class="cx b8" id="g34" style="top:1255px;font-size:210px"><span id="k34" style="color:#ffd318">34</span> gols</div>
  <div class="pil" id="cont" style="left:655px;top:1130px;font-size:62px;transform:rotate(-4deg)">e contando</div>
</div>

<div class="sc" id="s5"><div class="cam" id="c5"><div class="hal"></div>
  <div class="b8" id="t5" style="position:absolute;left:64px;top:170px;font-size:128px;line-height:.98">2 anos<br/><span style="color:#ffd318">seguidos</span></div>
  <div class="bar" id="b25" style="left:150px;height:697px"><img src="assets/img/p25.png" alt="" style="left:-190px;top:70px;width:700px"/></div>
  <div class="bar" id="b26" style="left:580px;height:578px;background:#fff"><img src="assets/img/p26.png" alt="" style="left:-60px;top:110px;width:470px"/></div>
  <div class="b8" id="v25" style="position:absolute;left:150px;width:350px;text-align:center;top:438px;font-size:140px;color:#ffd318">41</div>
  <div class="b8" id="v26" style="position:absolute;left:580px;width:350px;text-align:center;top:556px;font-size:140px;color:#fff">34</div>
  <div class="b8" id="a25" style="position:absolute;left:150px;width:350px;text-align:center;top:1300px;font-size:84px;color:#ffd318">2025</div>
  <div class="b8" id="a26" style="position:absolute;left:580px;width:350px;text-align:center;top:1300px;font-size:84px">2026</div>
  <div id="ln" style="position:absolute;left:60px;top:765px;width:850px;height:0;border-top:10px dashed #ff3b30;transform-origin:0 50%"></div>
  <div class="pil" id="l30" style="left:905px;top:722px;font-size:62px;background:#ff3b30;color:#fff;padding:2px 26px 8px">30</div>
</div></div>

<div class="sc" id="s6"><div class="cam" id="c6"><div class="hal"></div>
  <div class="cx num" id="n75" style="top:215px;font-size:760px">75</div>
  <div class="b8" id="em2" style="position:absolute;left:0;width:1080px;text-align:center;top:1385px;font-size:78px"><span style="color:#ffd318">gols</span> em 2 anos</div>
  <div id="grade">{{BOLAS}}</div></div>
  <div id="fimbox" style="position:absolute;inset:0;background:#0b0b0b;opacity:0">
   <div class="cx b8" id="fimq" style="top:330px;font-size:92px">quem disse que era</div>
   <div class="cx num" id="fim" style="top:445px;font-size:560px;color:#fff">o fim?</div>
   <div id="risco" style="position:absolute;left:170px;top:800px;width:740px;height:56px;background:#ffd318;transform:rotate(-9deg);transform-origin:0 50%"></div>
   <img class="pp" id="chao2" src="assets/img/chao.png" alt="" style="left:190px;top:1000px;width:700px"/></div>
</div>

<div class="sc" id="s7"><div class="cam" id="c7"><div class="hal"></div>
  <div class="cx num" id="n991" style="top:300px;font-size:1080px" data-layout-allow-occlusion>991</div>
  <img class="pp" id="nas" src="assets/img/cr7-c.png" alt="" style="left:350px;top:640px;height:1600px"/></div>
  <div class="som"></div>
  <div class="pil pilp" id="car" style="left:64px;top:170px">na carreira</div>
  <div class="cx b8" id="g991" style="top:1255px;font-size:210px"><span id="k991" style="color:#ffd318">991</span> gols</div>
</div>

<div class="sc" id="s8"><div class="cam" id="c8"><div class="hal"></div>
  <div class="b8" id="falt" style="position:absolute;left:73px;top:190px;font-size:170px">faltam</div>
  <div class="cx num" id="n9" style="top:330px;font-size:760px">9</div>
  <div id="slots">{{SLOTS}}</div>
  <div class="b8" id="r991" style="position:absolute;left:73px;top:1335px;font-size:84px">991</div>
  <div class="b8" id="r1000" style="position:absolute;right:73px;top:1318px;font-size:112px;color:#ffd318">1.000</div></div>
</div>

<div class="sc" id="s9"><div class="cam" id="c9"><div class="hal"></div>
  <div class="cx num" id="idn" style="top:330px;font-size:1150px;color:#2e2e2e" data-layout-allow-occlusion>41</div>
  <div class="cx b8" id="passa" style="top:640px;font-size:176px;line-height:.98" data-layout-allow-occlusion>a idade<br/>passa.</div>
  <div class="cx num" id="cris" style="top:250px;font-size:1010px" data-layout-allow-occlusion>Cris</div>
  <img class="pp" id="p9" src="assets/img/p26.png" alt="" style="left:0;top:640px;width:1080px"/></div>
  <div class="som" id="som9"></div>
  <div class="cx b8" id="fica" style="top:1220px;font-size:270px">fica.</div>
</div>

<div id="stripes">{{FAIXAS}}</div>
<div id="flash"></div>
<div id="cap" data-layout-allow-overlap>{{LEG}}</div>
<img src="assets/img/poeira.png" id="dust" alt="" style="position:absolute;left:0;top:0;width:1080px;opacity:.35"/>
<div style="position:absolute;inset:0;overflow:hidden"><img id="grain" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.1;mix-blend-mode:overlay"/></div>
<img id="logo" data-layout-ignore src="assets/img/mosca-goat.png" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;filter:drop-shadow(0 2px 8px rgba(0,0,0,.5))"/>
<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="34" data-track-index="10" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
const F=(s,a,b,t)=>tl.fromTo(s,a,{...b,immediateRender:false},t);
const E=(s,a,b,t)=>tl.fromTo(s,a,b,t); // entrada: estado inicial vale desde o começo
const cut=(a,b,t)=>{tl.set(a,{opacity:0},t);tl.set(b,{opacity:1},t)};
const bate=(c,t,f=.5,k=1)=>{F("#flash",{opacity:f},{opacity:0,duration:.2,ease:"power2.out"},t);
 tl.to(c,{keyframes:{x:[0,-20*k,14*k,-8*k,4*k,0],rotation:[0,-.7*k,.5*k,-.2*k,0,0]},duration:.34,ease:"none"},t+.01)};
const conta=(id,de,ate,t,d)=>{const o={v:de};document.querySelector(id).textContent=ate;tl.fromTo(o,{v:de},{v:ate,duration:d,ease:"power3.out",immediateRender:false,onUpdate(){document.querySelector(id).textContent=Math.round(o.v)}},t)};
const deriva=(c,a,b,t,d)=>F(c,{scale:a},{scale:b,duration:d,ease:"none"},t);
// 1 — 40 anos
E("#n40",{scale:1.7,opacity:.5},{scale:1,opacity:1,duration:.28,ease:"expo.in"},0);bate("#c1",.28,.6,1.3);
E("#chao",{y:1300},{y:0,duration:.55,ease:"expo.out"},.3);
E("#anos",{opacity:0,x:-120},{opacity:1,x:0,duration:.3,ease:"back.out(1.8)"},.68);
tl.to("#anos",{opacity:0,x:260,duration:.18,ease:"power3.in"},1.32);deriva("#c1",1,1.07,.65,3.2);
for(let i=0;i<5;i++)E("#d"+i,{opacity:0,y:70},{opacity:1,y:0,duration:.25,ease:"back.out(2)"},1.5+i*.17);
tl.to("#n40",{color:"#8a8a8a",duration:.5},2.6);tl.to("#chao",{filter:"grayscale(1) brightness(.75) drop-shadow(0 30px 50px rgba(0,0,0,.55))",duration:.5},2.6);
for(let i=0;i<4;i++)tl.to("#d"+i,{opacity:.22,duration:.12},2.95+i*.12);
tl.to("#d4",{color:"#ffd318",scale:1.35,duration:.25,ease:"back.out(3)"},3.45);
// 2 — acelerou
cut("#s1","#s2",3.86);F("#flash",{opacity:.5},{opacity:0,duration:.18},3.86);
F("#cr1",{x:900},{x:-2300,duration:2.45,ease:"none"},3.86);
E("#corre",{x:-820,scale:.9},{x:0,scale:1,duration:.5,ease:"expo.out"},3.9);
F("#c2",{scale:1.0},{scale:1.06,duration:1,ease:"none"},3.9);
E("#acel",{opacity:0,x:-1100},{opacity:1,x:0,duration:.28,ease:"expo.out"},4.92);bate("#c2",5.05,.55,1.5);
F("#c2",{scale:1.06},{scale:1.2,duration:1.2,ease:"power2.out"},4.95);
for(let i=0;i<14;i++)F("#vl"+i,{x:1500},{x:-1700,duration:.5+.06*(i%5),ease:"none",repeat:4},3.9+(i%7)*.07);
// faixas diagonais (transição)
const faixas=(a,b,t)=>{tl.set("#stripes",{rotation:-14},t-.4);for(let i=0;i<9;i++){const s=i%2?-1:1;F("#fx"+i,{x:2400*s},{x:0,duration:.3,ease:"power3.in"},t-.36+i*.006);tl.to("#fx"+i,{x:-2400*s,duration:.34,ease:"power3.out"},t+.05+i*.006)}cut(a,b,t+.02)};

// 3 — 2025
faixas("#s2","#s3",6.2);
E("#pl25",{scale:0,rotation:-12},{scale:1,rotation:-2,duration:.35,ease:"back.out(2.2)"},6.52);
E("#p25",{x:1150},{x:0,duration:.6,ease:"expo.out"},6.34);
E("#fez",{opacity:0,y:40},{opacity:1,y:0,duration:.3,ease:"power3.out"},8.0);
E("#n41",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.24,ease:"expo.in"},9.14);bate("#c3",9.38,.55,1.3);
E("#g41",{opacity:0,y:140},{opacity:1,y:0,duration:.35,ease:"back.out(1.6)"},9.3);conta("#k41",0,41,9.3,.75);
deriva("#c3",1,1.09,6.3,4.3);
// 4 — 2026: chicote
F("#s3",{x:0,filter:"blur(0px)"},{x:-1080,filter:"blur(18px)",duration:.2,ease:"power2.in"},10.48);cut("#s3","#s4",10.68);
F("#s4",{x:900,filter:"blur(18px)"},{x:0,filter:"blur(0px)",duration:.32,ease:"expo.out"},10.68);
F("#p26",{y:260,scale:.94},{y:0,scale:1,duration:.6,ease:"expo.out"},10.7);
E("#pl26",{opacity:0,y:-160},{opacity:1,y:0,rotation:-2,duration:.35,ease:"bounce.out"},11.15);
E("#aos",{opacity:0,x:-200},{opacity:1,x:0,duration:.3,ease:"power3.out"},12.2);
E("#n34",{opacity:0,y:700},{opacity:1,y:0,duration:.34,ease:"expo.out"},12.92);bate("#c4",13.0,.5,1.2);
E("#g34",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.26,ease:"power4.in"},12.86);conta("#k34",0,34,12.95,.7);
E("#cont",{opacity:0,scale:0},{opacity:1,scale:1,duration:.35,ease:"back.out(2.4)"},14.3);
tl.to("#cont",{scale:1.09,duration:.16,repeat:3,yoyo:true,ease:"sine.inOut"},14.68);
deriva("#c4",1.08,1,10.75,4.3);
// 5 — barras: íris
tl.set("#s5",{opacity:1},15.12);F("#s5",{clipPath:"circle(0px at 540px 900px)"},{clipPath:"circle(1250px at 540px 900px)",duration:.42,ease:"power3.inOut"},15.12);tl.set("#s4",{opacity:0},15.6);
E("#t5",{opacity:0,y:-80},{opacity:1,y:0,duration:.35,ease:"power4.out"},15.45);
E("#b25",{scaleY:0,transformOrigin:"50% 100%"},{scaleY:1,duration:.55,ease:"back.out(1.3)"},15.42);
E("#b26",{scaleY:0,transformOrigin:"50% 100%"},{scaleY:1,duration:.55,ease:"back.out(1.3)"},15.72);
E(["#a25","#v25"],{opacity:0},{opacity:1,duration:.15},15.75);E(["#a26","#v26"],{opacity:0},{opacity:1,duration:.15},16.05);
E("#ln",{scaleX:0},{scaleX:1,duration:.4,ease:"power3.inOut"},16.75);E("#l30",{opacity:0,scale:0},{opacity:1,scale:1,duration:.3,ease:"back.out(2.5)"},17.1);
bate("#c5",17.12,.25,.7);deriva("#c5",1,1.04,15.2,2.9);
// 6 — 75
F("#s5",{y:0},{y:-1920,duration:.34,ease:"power4.inOut"},17.96);tl.set("#s6",{opacity:1},17.96);F("#s6",{y:1920},{y:0,duration:.34,ease:"power4.inOut"},17.96);tl.set("#s5",{opacity:0},18.32);
E("#n75",{opacity:0,scale:.3},{opacity:1,scale:1,duration:.4,ease:"back.out(1.7)"},18.3);conta("#n75",1,75,18.3,.85);
for(let i=0;i<75;i++)E("#bo"+i,{scale:0},{scale:1,duration:.16,ease:"back.out(2)"},18.34+i*.0115);
E("#em2",{opacity:0,y:50},{opacity:1,y:0,duration:.3,ease:"power3.out"},18.95);deriva("#c6",1,1.05,18.3,2.2);
tl.set("#fimbox",{opacity:1},20.44);F("#flash",{opacity:.35},{opacity:0,duration:.18},20.44);
E("#fimq",{opacity:0,y:60},{opacity:1,y:0,duration:.28,ease:"power3.out"},20.46);
E("#fim",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.22,ease:"expo.in"},21.02);
E("#chao2",{y:700},{y:0,duration:.4,ease:"expo.out"},20.5);E("#risco",{scaleX:0},{scaleX:1,duration:.16,ease:"power4.in"},21.4);tl.to("#fim",{color:"#6b6b6b",duration:.1},21.5);bate("#fimbox",21.54,.3,1);
// 7 — 991: mergulho
F("#fimbox",{scale:1,filter:"blur(0px)"},{scale:2.4,filter:"blur(16px)",duration:.2,ease:"power3.in"},21.72);cut("#s6","#s7",21.92);
F("#c7",{scale:.7,filter:"blur(12px)"},{scale:1,filter:"blur(0px)",duration:.4,ease:"expo.out"},21.92);
E("#car",{scale:0},{scale:1,rotation:-2,duration:.35,ease:"back.out(2.2)"},22.1);
E("#n991",{opacity:0,y:-500},{opacity:1,y:0,duration:.3,ease:"power4.in"},23.0);bate("#c7",23.3,.6,1.5);
E("#g991",{opacity:0,x:700},{opacity:1,x:0,duration:.35,ease:"expo.out"},23.2);conta("#k991",900,991,23.2,1.0);
F("#nas",{x:-60},{x:20,duration:2.8,ease:"none"},21.92);
// 8 — faltam 9
faixas("#s7","#s8",24.75);
E("#falt",{opacity:0,x:-260},{opacity:1,x:0,duration:.3,ease:"expo.out"},25.0);
E("#n9",{opacity:0,rotationY:90},{opacity:1,rotationY:0,duration:.35,ease:"back.out(1.6)"},25.36);bate("#c8",25.42,.35,1);
for(let i=0;i<9;i++)E("#sl"+i,{opacity:0,y:60},{opacity:1,y:0,duration:.22,ease:"back.out(2)"},26.1+i*.055);
E("#r991",{opacity:0},{opacity:1,duration:.2},26.1);
for(let i=0;i<9;i++)tl.fromTo("#sl"+i,{backgroundColor:"rgba(255,211,24,0)"},{backgroundColor:"rgba(255,211,24,1)",duration:.1,immediateRender:false},26.72+i*.055);
E("#r1000",{opacity:0,scale:2},{opacity:1,scale:1,duration:.25,ease:"power4.in"},27.1);bate("#c8",27.35,.45,1.2);
deriva("#c8",1,1.05,24.8,3.3);
// 9 — a idade passa, o Cris fica
tl.set("#s8",{opacity:0},28.05);tl.set("#s9",{opacity:1},28.05);
E("#passa",{opacity:0,y:90},{opacity:1,y:0,duration:.3,ease:"power3.out"},28.15);
conta("#idn",18,41,28.08,.95);tl.set("#idn",{opacity:0},29.42);F("#idn",{x:0},{x:-1300,duration:.4,ease:"power3.in"},29.0);F("#passa",{x:0,filter:"blur(0px)"},{x:-1200,filter:"blur(14px)",duration:.4,ease:"power3.in"},29.0);
E("#p9",{opacity:0,scale:1.3,transformOrigin:"50% 30%"},{opacity:1,scale:1,duration:.4,ease:"expo.out"},29.46);E("#som9",{opacity:0},{opacity:1,duration:.3},29.5);
E("#cris",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.24,ease:"expo.in"},29.7);bate("#c9",29.94,.7,1.6);
E("#fica",{opacity:0,y:200},{opacity:1,y:0,duration:.24,ease:"back.out(1.5)"},30.44);bate("#c9",30.5,.3,1);
F("#c9",{scale:1},{scale:1.05,duration:4,ease:"none"},30);
{{JSLEG}}
F("#dust",{y:0},{y:-160,duration:34,ease:"none"},0);
tl.fromTo("#grain",{x:0,y:0},{keyframes:{x:[0,-90,60,-140,110,-30,80,-120,20,0],y:[0,70,-110,40,-60,130,-20,90,-140,0]},duration:.42,ease:"steps(10)",repeat:79},0);
window.__timelines["main"]=tl;
</script></body></html>
