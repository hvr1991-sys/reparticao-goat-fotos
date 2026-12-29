// Vinheta CENTRAL DO ROBOZÃO: colagem cinética "Protocolo CR7". Tudo é função do tempo t (0 a 8 s).
const W=1920,H=1080,P="#0b0b0b",Y="#FFD400",B="#fff",PI=Math.PI,TAU=PI*2;
const cv=document.getElementById("c"),tela=(w=W,h=H)=>{const c=document.createElement("canvas");c.width=w;c.height=h;return c};
let g; const A={}, cA=tela(), cS=tela(), cR=tela(), saida=cv.getContext("2d",{willReadFrequently:true});
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), ln=(t,a,b)=>cl((t-a)/(b-a)), eo=(t,a,b)=>{const x=ln(t,a,b);return x>=1?1:1-2**(-10*x)}, ei=(t,a,b)=>ln(t,a,b)**3, io=(t,a,b)=>{const x=ln(t,a,b);return x<.5?8*x**4:1-8*(1-x)**4};
const bk=(t,a,b,s=2.2)=>{const x=ln(t,a,b)-1;return t<=a?0:x*x*((s+1)*x+s)+1}, mix=(a,b,k)=>a+(b-a)*k, rnd=(n)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const pulso=(t,h,k=9)=>t<h?0:Math.exp(-(t-h)*k);
const cam=(f,{x=0,y=0,z=1,r=0}={})=>{g.save();g.translate(W/2,H/2);g.scale(z,z);g.rotate(r);g.translate(-W/2-x,-H/2-y);f();g.restore()};
const em=(x,y,r,sx,sy,f)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(sx,sy);f();g.restore()};
const fundo=(c)=>{g.fillStyle=c;g.fillRect(-W*2,-H*2,W*5,H*5)};
const img=(n,x,y,h,{r=0,ax=.5,ay=.5,sx=1}={})=>{const i=A[n],w=h*i.width/i.height;em(x,y,r,sx,1,()=>g.drawImage(i,-w*ax,-h*ay,w,h))};
/** recorte com contorno branco de adesivo (o "-s" tem 24 px de margem) */
const adesivo=(n,v,x,y,h,o={},cor)=>{const i=A[n],k=h/i.height,{r=0,ax=.5,ay=.5}=o;em(x,y,r,1,1,()=>{const w=i.width*k;if(cor!==0)g.drawImage(A[n+"-s"],-w*ax-24*k,-h*ay-24*k,A[n+"-s"].width*k,A[n+"-s"].height*k);g.drawImage(A[n+v],-w*ax,-h*ay,w,h)})};
const letra=(s,x,y,h,{f="L",c=B,r=0,sx=1,sy=1,al="center",w=0,traco=0}={})=>{g.font=`${h/.7}px ${f}`;g.textAlign=al;g.textBaseline="alphabetic";const m=g.measureText(s).width,k=w?w/m:1;em(x,y,r,sx*k,sy,()=>{if(traco){g.lineWidth=traco;g.strokeStyle=c;g.strokeText(s,0,h/2)}else{g.fillStyle=c;g.fillText(s,0,h/2)}})};
/** frase correndo em volta de um círculo, repetida até fechar */
const anel=(s,x,y,R,h,rot,c,f="L")=>{if(R<h)return;g.font=`${h/.7}px ${f}`;g.textAlign="center";g.fillStyle=c;const L=[...s],l=L.map(q=>g.measureText(q).width),tot=l.reduce((a,b)=>a+b),n=Math.max(1,Math.round(TAU*R/tot)),k=TAU/(tot*n);let a=rot;for(let j=0;j<n;j++)L.forEach((q,i)=>{a+=l[i]*k/2;g.save();g.translate(x+Math.cos(a)*R,y+Math.sin(a)*R);g.rotate(a+PI/2);g.fillText(q,0,h/2);g.restore();a+=l[i]*k/2})};
const circ=(x,y,R,c,w=0)=>{if(R<=0)return;g.beginPath();g.arc(x,y,R,0,TAU);if(w){g.lineWidth=w;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}};
const arco=(x,y,R,a,b,c,w)=>{if(R<=0)return;g.beginPath();g.arc(x,y,R,a,b);g.lineWidth=w;g.strokeStyle=c;g.stroke()};
const ticos=(x,y,R,n,l,w,c,rot,cheio=1)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();for(let i=0;i<n*cheio;i++){const a=rot+i*TAU/n,m=i%5?l*.5:l;g.moveTo(x+Math.cos(a)*R,y+Math.sin(a)*R);g.lineTo(x+Math.cos(a)*(R+m),y+Math.sin(a)*(R+m))}g.stroke()};
const cruzes=(c,t,d=160)=>{g.strokeStyle=c;g.lineWidth=2.5;g.beginPath();for(let x=-d;x<=W+d;x+=d)for(let y=-d+20;y<=H+d;y+=d){const s=9;g.moveTo(x-s,y);g.lineTo(x+s,y);g.moveTo(x,y-s);g.lineTo(x,y+s)}g.stroke()};
const losangos=(t,t0,n,c,x=W/2,y=H/2,v=1500)=>{const u=t-t0;if(u<0)return;for(let i=0;i<n;i++){const a=rnd(i+t0*9)*TAU,d=(200+v*rnd(i*3.3+1))*(1-Math.exp(-u*3.2)),s=(8+30*rnd(i*7.7))*cl(1-u/1.8);em(x+Math.cos(a)*d,y+Math.sin(a)*d*.75,PI/4+u*3*(rnd(i)-.5),1,1,()=>{g.fillStyle=Array.isArray(c)?c[i%c.length]:c;g.fillRect(-s/2,-s/2,s,s)})}};
const FR="PROTOCOLO CR7 • CENTRAL DO ROBOZÃO • ";
/** transição da referência: anel grosso com frase em volta abre a próxima cena */
const abre=(t,t0,d,prox,{x=W/2,y=H/2,c=Y,ct=P,gr=190}={})=>{const p=ln(t,t0,t0+d);if(p<=0)return;if(p>=1)return prox(t);const R=1500*(p*p*.65+.35*p),w=gr*Math.sin(PI*Math.min(1,p*1.25+.12))+30;circ(x,y,R+w,c);g.save();g.beginPath();g.arc(x,y,R,0,TAU);g.clip();prox(t);g.restore();anel(FR,x,y,R+w/2,Math.min(46,w*.34),t*5,ct)};
const parede=(s,t,h,c1,c2,v,r=-.14,alt)=>{g.save();g.translate(W/2,H/2);g.rotate(r);const p=h*1.22;g.font=`${h/.7}px L`;const w=g.measureText(s+" ").width;for(let i=-7;i<=7;i++){const d=i%2?1:-1,o=((t*v*d+i*170)%w+w)%w;g.fillStyle=(alt?alt(i):i%2)?c1:c2;g.textAlign="left";for(let x=-W*.95-w+o;x<W*.95;x+=w)g.fillText(s,x,i*p+h/2)}g.restore()};

// ---------- cenas
function olho(t){ // 0–1: escuridão, pulso, a mira fecha no olho real e a câmera mergulha
  fundo(P);const R=mix(0,330,bk(t,.12,.42,2.4))*(1+.05*pulso(t,.62)),x=W/2,y=H/2,gi=[.24,.30,.36,.42,.62,.68,.74,.80].reduce((s,h)=>s+eo(t,h,h+.09),0),z=1+.10*t+1.5*ei(t,.72,1.12);
  cam(()=>{ if(t>.24)cruzes(`rgba(255,255,255,${.28*eo(t,.24,.5)})`);
    const lin=eo(t,.02,.2);g.fillStyle=Y;g.fillRect(x-W*.6*lin,y-2.5,W*1.2*lin*(t<.3?1:1),t<.34?5*(1-ln(t,.14,.34)):0);
    circ(x,y,R*1.02,Y);g.save();g.beginPath();g.arc(x,y,R,0,TAU);g.clip();const pis=1-.94*Math.max(1-eo(t,.14,.34),Math.exp(-(((t-.53)/.035)**2)));
    fundo(Y);em(x,y,.06-.1*t,1,pis,()=>{const h=760+240*t,i=A["olho-y"],w=h*i.width/i.height;g.drawImage(i,-w*.42,-h*.52,w,h)});g.restore();
    circ(x,y,R,B,10);const k=eo(t,.24,.55);
    ticos(x,y,R+34,120,34,4,B,gi*.105,k);arco(x,y,R+100,gi*.4,gi*.4+4.2*k,Y,34);arco(x,y,R+100,gi*.4+4.5,gi*.4+4.5+1.3*k,B,34);
    if(k>.05)anel(FR,x,y,R+178,44,-gi*.16,B);arco(x,y,R+250,-gi*.3,-gi*.3+2.2*k,Y,8);arco(x,y,R+250,PI-gi*.3,PI-gi*.3+2.2*k,Y,8);ticos(x,y,R+300,60,70,9,Y,-gi*.21,k);
    for(const s of[-1,1]){const d=mix(900,390,eo(t,.3,.6))+gi*4;letra(s<0?"CR":"7",x+s*(d+290),y,330,{f:"L",c:s<0?B:Y,sx:eo(t,.3,.6)})}
  },{z,r:-.05+gi*.012});
}
function sete(t){ // 1–1,5: amarelo, 7 gigante, recorte entrando de lado
  const u=t-1;cam(()=>{fundo(Y);parede("ROBOZÃO",t,150,"rgba(11,11,11,.10)","rgba(11,11,11,.10)",700,-.14);
    letra("7",mix(1500,1190,eo(t,1,1.4)),540,mix(1500,1010,eo(t,.98,1.35)),{c:P,r:.10-.12*eo(t,1,1.4)});
    circ(700,560,430*bk(t,1.06,1.36),B);ticos(700,560,452,90,46,7,P,u*2,eo(t,1.1,1.4));
    adesivo("cr7c","",mix(-500,690,eo(t,1.02,1.32))+u*60,90,2150,{ay:0,ax:.5,r:-.04+.05*u});
    letra("PROTOCOLO",mix(2600,1370,eo(t,1.12,1.42)),930,80,{c:B,w:860});
  },{z:1.12-.1*eo(t,1,1.4)+.35*ei(t,1.36,1.52),r:-.05+u*.08,x:u*40});
}
function grito(t){ // 1,5–1,75: preto, CR7 em pilha
  const u=t-1.5;cam(()=>{fundo(P);for(let i=-1;i<=1;i++)letra("CR7",W/2+i*(1-eo(t,1.5,1.7))*500,540+i*390,330,{c:i?Y:B,traco:i?6:0,w:1800});
    adesivo("lingua","-y",960,1130,1120*(1.15-.15*eo(t,1.5,1.7)),{ay:1,r:.05-.08*eo(t,1.5,1.72)});
  },{z:1.05+u*.5,r:.04-u*.2});
}
function alvo(t){ // 1,75–2: rosto escaneado
  const u=t-1.75;cam(()=>{fundo(B);const i=A["rosto-p"],w=1700,h=w*i.height/i.width,oy=-330-u*260;g.drawImage(i,110,oy,w,h);
    g.save();g.beginPath();g.rect(0,0,W,mix(-60,H,ln(t,1.75,1.96)));g.clip();g.drawImage(A["rosto-y"],110,oy,w,h);g.restore();const yl=mix(-60,H,ln(t,1.75,1.96));g.fillStyle=P;g.fillRect(0,yl-9,W,18);
    for(const[ex,ey]of[[.17,.31],[.62,.31]]){const x=110+w*ex,y=oy+h*ey,s=mix(420,150,eo(t,1.76,1.92));g.strokeStyle=P;g.lineWidth=16;for(const a of[-1,1])for(const b of[-1,1]){g.beginPath();g.moveTo(x+a*s,y+b*(s-70));g.lineTo(x+a*s,y+b*s);g.lineTo(x+a*(s-70),y+b*s);g.stroke()}}
    g.fillStyle=P;g.fillRect(980,800,820,170);letra("ACESSO: CR7",1390,885,76,{c:Y,w:730});
  },{z:1.04+u*.6,r:-.03+u*.1});
}
function muro(t){ // 2–2,5: muro de letras correndo, corpo inteiro na frente
  const u=t-2;cam(()=>{fundo(P);parede("ROBOZÃO",t+u*1.2,190,Y,B,1500,-.16);
    circ(960,560,470*bk(t,2.05,2.35),Y);circ(960,560,500*bk(t,2.05,2.35),P,34);anel(FR,960,560,560*bk(t,2.05,2.4),0.1+44,t*2,B);
    adesivo("cr7a","",960,mix(1900,1150,bk(t,2.02,2.34,1.5)),1200,{ay:.86,r:.03-.06*u});
  },{z:1.16-.12*eo(t,2,2.4)+.5*ei(t,2.38,2.52),r:.07-u*.2,y:mix(60,-30,u*2)});
}
function rajada(t){ // 2,5–2,76: quatro imagens com o 7 fixo por cima (só amarelo e preto: não pisca claro/escuro)
  const k=cl(Math.floor((t-2.5)/.065),0,3),n=["f1-y","rosto-y","f2-y","olho-y"][k],i=A[n];
  cam(()=>{const w=2150,h=w*i.height/i.width;g.drawImage(i,960-w/2,540-h*(k==1?.3:.5),w,h);letra("7",960,540,800,{c:B,sx:1.25});letra("7",960,540,800,{c:P,sx:1.25,traco:14})},{z:1.05+(t-2.5)*1.2,r:(k%2?1:-1)*.04});
}
const ponto=(t,a,b)=>{fundo(P);circ(W/2,H/2,mix(900,16,eo(t,a,b)),Y);circ(W/2,H/2,mix(1100,60,eo(t,a,b)),B,5)};
function silhueta(t){ // 2,91–3,36: sol amarelo cresce atrás da silhueta
  const u=t-2.91,k=bk(t,2.9,3.2,1.4);cam(()=>{fundo(P);circ(960,520,520*k,Y);for(let i=1;i<7;i++)circ(960,520,(520+i*95)*eo(t,2.92+i*.03,3.25+i*.03),`rgba(255,212,0,${.55-i*.075})`,5);anel(FR,960,520,600*k,40,-t*1.5,B);
    g.save();g.filter="brightness(0)";img("heroi",1010,mix(1500,1130,eo(t,2.92,3.2)),1010,{ay:1});g.restore();
  },{z:1+u*.28+.9*ei(t,3.2,3.38),r:-u*.05});
}
const POSE=t=>t<4?0:t<4.25?1:t<4.5?2:3;
function heroi(t){ // 3,5–4,84: pancada, comemoração, poses trocando no ritmo
  const u=t-3.5,p=POSE(t),fp=[3.5,4,4.25,4.5][p],e=eo(t,fp,fp+.22),cor=[Y,P,B,Y][p],tc=[P,Y,P,B][p];
  cam(()=>{fundo(cor);parede("CR7",t,230,p==1?"rgba(255,212,0,.16)":"rgba(11,11,11,.10)","rgba(0,0,0,0)",600,-.14);
    if(p==0||p==3){letra("ROBO",960,300,430,{c:tc,w:1840,sy:mix(2.2,1,e)});letra("ZÃO",960,820,430,{c:p?P:B,w:1840,sy:mix(2.2,1,e)})}
    if(p==1)letra("7",960,540,1000,{c:Y,w:0,sx:mix(2,1.35,e)}); if(p==2){letra("CR7",960,540,620,{c:Y,w:1900,sy:mix(1.7,1,e)})}
    circ(960,560,470*bk(t,fp-.03,fp+.2,1.6),[P,B,P,P][p]);circ(960,560,505*e,[B,Y,Y,B][p],14);ticos(960,560,530,100,44,7,[P,B,P,P][p],u*1.6);anel(FR,960,560,640+20*Math.sin(u*3),46,-u*1.1,[P,B,P,P][p]);
    for(let i=0;i<3;i++)arco(960,560,730+i*46,u*(1.8-i*.9)+i*2,u*(1.8-i*.9)+i*2+1.5+i*.5,[P,Y,P,B][p],[30,10,18][i]);
    const s=1.12-.12*e;
    if(p==0||p==3)adesivo("heroi","",1000,1150,1080*s,{ay:1,r:(p?-1:1)*(.03-.05*u*.4)});
    if(p==1)adesivo("lingua","",970,1130,1080*s,{ay:1,r:-.05+.06*e});
    if(p==2)adesivo("cr7b","",960,60,2300*s,{ay:0,r:.05-.07*e});
    losangos(t,3.5,46,[Y,B,P]);
    if(t<3.88)circ(960,540,1500*eo(t,3.5,3.95),B,120*(1-ln(t,3.5,3.9)));
  },{z:mix(1.5,1,eo(t,3.5,3.85))+u*.05+.05*pulso(t,fp,10),r:(-.09+.1*eo(t,3.5,4))+[0,.05,-.05,.02][p],y:mix(60,0,eo(t,3.5,4))});
}
function palavras(t){ // 5–6: CENTRAL / DO / ROBO / ZÃO, uma pancada por palavra
  const p=t<5.25?0:t<5.5?1:t<5.75?2:3,fp=5+p*.25,e=eo(t,fp,fp+.18),bg=[Y,B,P,Y][p],c=[P,P,Y,P][p],s=["CENTRAL","DO","ROBO","ZÃO"][p];
  cam(()=>{fundo(bg);if(p==1){circ(960,540,600*bk(t,5.25,5.42),Y);ticos(960,540,630,90,60,10,P,t*2)}
    g.save();for(let i=3;i>0;i--)letra(s,960+(p%2?1:-1)*0,540+i*(p==1?0:300)*eo(t,fp+.04,fp+.22),[330,640,480,520][p],{c,traco:5,w:[1840,0,1860,1500][p]}),letra(s,960,540-i*(p==1?0:300)*eo(t,fp+.04,fp+.22),[330,640,480,520][p],{c,traco:5,w:[1840,0,1860,1500][p]});g.restore();
    letra(s,960,540,[330,640,480,520][p],{c,w:[1840,0,1860,1500][p],sy:mix(p%2?.2:2.6,1,e),sx:mix(p%2?1.8:1,1,e)});
  },{z:1.0+.12*(t-fp)*4*.5+(1-e)*.25,r:[-.06,.05,-.04,.06][p]*(1-.5*e)});
}
function final(t){ // 6–8: assinatura viva
  const u=t-6,e=eo(t,6,6.3),x=960;
  cam(()=>{fundo(P);parede("ROBOZÃO",t,120,"rgba(255,255,255,.055)","rgba(255,212,0,.075)",260,-.14);cruzes("rgba(255,255,255,.16)");
    const R=440*bk(t,6,6.35,1.5);circ(x,430,R,Y);circ(x,430,R+30,B,6);ticos(x,430,R+52,120,34,5,B,u*.35);anel(FR,x,430,R+140,42,-u*.45,B);
    arco(x,430,R+225,u*.8,u*.8+1.9,Y,26);arco(x,430,R+225,u*.8+PI,u*.8+PI+1.2,B,26);arco(x,430,R+275,-u*.6,-u*.6+2.6,Y,7);arco(x,430,R+275,PI-u*.6,PI-u*.6+2.2,Y,7);
    losangos(t,6,40,[Y,B,Y],x,480,1400);
    adesivo("heroi","",x+45,mix(1150,905,bk(t,6.02,6.32,1.3))-u*6,900,{ay:1,r:.015-.012*u});
    // faixa do título cobre a cintura do recorte
    const L="ROBOZÃO",yb=835;g.font=`${300/.7}px L`;const k=1760/g.measureText(L).width;let px=x-880;g.textAlign="left";
    if(t>6.42){g.fillStyle=P;g.fillRect(130,765,1660,165)} // tapa a camisa que aparecia no miolo das letras
    [...L].forEach((q,i)=>{const w=g.measureText(q).width*k,a=6+i*.022,m=bk(t,a,a+.24,1.6),br=Math.exp(-(((t-6.95-i*.05)/.07)**2)),cx=px+w/2;g.save();g.translate(cx,yb+mix(520,0,m)-14*br);g.scale(k,1+.05*br);g.translate(-w/k/2,150);
      g.lineJoin="round";g.strokeStyle=P;g.lineWidth=104;g.strokeText(q,0,0);g.restore();px+=w});
    px=x-880;[...L].forEach((q,i)=>{const w=g.measureText(q).width*k,a=6+i*.022,m=bk(t,a,a+.24,1.6),br=Math.exp(-(((t-6.95-i*.05)/.07)**2)),cx=px+w/2;g.save();g.translate(cx,yb+mix(520,0,m)-14*br);g.scale(k,1+.05*br);g.translate(-w/k/2,150);g.fillStyle=br>.35?B:Y;g.fillText(q,0,0);g.restore();px+=w});
    const c=eo(t,6.12,6.36);em(mix(-900,470,c),608,-.035,1,1,()=>{g.fillStyle=B;g.fillRect(-405,-58,810,116);letra("CENTRAL DO",0,0,66,{c:P,w:740})});
    const l=bk(t,6.3,6.55,1.6),i=A.goat,lw=290;if(l>0)em(205,150,-.035,l,l,()=>g.drawImage(i,-lw/2,-lw*i.height/i.width/2,lw,lw*i.height/i.width));
  },{z:mix(1.35,.985,eo(t,6,6.4))+u*.018,r:mix(.07,0,eo(t,6,6.45))});
}
// ---------- montagem
function cena(t){
  if(t<.92)return olho(t);
  if(t<1.5)return t<1.2?(olho(t),abre(t,.94,.26,sete,{c:B,ct:P})):sete(t);
  if(t<1.75)return grito(t);
  if(t<2)return t<1.9?alvo(t):(alvo(t),abre(t,1.9,.24,muro,{c:Y}));
  if(t<2.5)return t<2.14?(alvo(t),abre(t,1.9,.24,muro,{c:Y})):muro(t);
  if(t<2.76)return rajada(t);
  if(t<2.91)return ponto(t,2.74,2.84);
  if(t<3.36)return silhueta(t);
  if(t<3.5)return fundo(P);
  if(t<4.84)return heroi(t);
  if(t<5)return ponto(t,4.82,4.93);
  if(t<6)return palavras(t);
  final(t);
}
// pancadas: tremor, separação de cor e fatias
const HITS=[[1,.7],[1.5,.6],[1.75,.6],[2,.7],[2.5,.6],[2.93,.4],[3.5,1.5],[4,.8],[4.25,.7],[4.5,.8],[5,1],[5.25,.7],[5.5,1],[5.75,.7],[6,1.5],[6.95,.25]];
function quadro(t,q){
  g=cA.getContext("2d");g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation="source-over";g.filter="none";g.fillStyle=P;g.fillRect(0,0,W,H);
  let tr=0;for(const[h,f]of HITS)tr+=f*pulso(t,h,13);
  const sx=tr*20*Math.sin(t*97),sy=tr*16*Math.sin(t*83+1);g.save();g.translate(W/2+sx,H/2+sy);g.scale(1+tr*.012,1+tr*.012);g.translate(-W/2,-H/2);cena(t);g.restore();return tr;
}
const canal=(cor,dx)=>{const r=cR.getContext("2d");r.globalCompositeOperation="source-over";r.drawImage(cA,0,0);r.globalCompositeOperation="multiply";r.fillStyle=cor;r.fillRect(0,0,W,H);const s=cS.getContext("2d");s.globalCompositeOperation="lighter";s.drawImage(cR,dx,0)};
window.desenha=(f,fps,sub)=>{const N=sub||6,q=saida;
  for(let k=0;k<N;k++){const t=(f+.62*k/N)/fps,tr=quadro(t);let src=cA;const e=tr*15;
    if(e>1){const s=cS.getContext("2d");s.globalCompositeOperation="source-over";s.fillStyle="#000";s.fillRect(0,0,W,H);canal("#f00",-e);canal("#0f0",0);canal("#00f",e);src=cS}
    q.globalAlpha=1/(k+1);q.drawImage(src,0,0)}
  q.globalAlpha=1;const tr=HITS.reduce((s,[h,p])=>s+(f/fps>=h&&f/fps<h+.085?p:0),0);
  if(tr>.5){const c=cR.getContext("2d");c.globalCompositeOperation="source-over";c.drawImage(cv,0,0);let y=0,i=0;while(y<H){const h=20+rnd(f*3+i)*130,d=rnd(f*5+i*2)<.5?(rnd(f*7+i)-.5)*260*tr:0;q.drawImage(cR,0,y,W,h,d,y,W,h);y+=h;i++}}
  };
window.pronto=(async()=>{const L=["olho-y.jpg","rosto-y.jpg","rosto-p.jpg","f1-y.jpg","f2-y.jpg"];for(const n of["heroi","lingua","cr7a","cr7b","cr7c"])L.push(n+".webp",n+"-s.webp",n+"-y.webp");const car=async(k,u)=>{const i=new Image();i.src=u;await i.decode();const c=tela(i.width,i.height);c.getContext("2d").drawImage(i,0,0);A[k]=c};
  await Promise.all([...L.map(n=>car(n.split(".")[0],"a/"+n)),car("goat","img/goat.png"),document.fonts.load("40px L"),document.fonts.load("40px B")])})();
