/* ---------- textos v6. a/ate em batidas; dt em segundos por letra; m = entrada; s = saída; cx = centro; y = topo da linha ---------- */
const bola='<svg id="bola" viewBox="-50 -50 100 100"><circle r="47" fill="#fff"/><g fill="#0b0b0b"><path d="M0-19L18-6L11 15L-11 15L-18-6Z"/>'+[0,1,2,3,4].map(i=>`<g transform="rotate(${i*72})"><rect x="-2" y="-36" width="4" height="20"/><path d="M-15-44.5Q0-50 15-44.5L10-32L-10-32Z"/></g>`).join('')+'</g></svg>';
const LN=[
 // 1. a grande final: letras atravessam a câmera
 {t:'A GRANDE',z:200,y:652,a:5.02,ate:8,m:'trilho',dt:.012,s:'fura',c:'br'},
 {t:'FINAL',z:412,y:800,a:5.3,ate:8,m:'camera',dt:.035,s:'fura',c:'ou',lu:6.4},
 {t:'SUPERCOPA SAUDITA',z:48,y:1212,a:6.0,ate:8,m:'foco',dt:.012,s:'fura',c:'br',w:'m',ls:.18},
 // 2. três linhas, três direções
 {t:'UMA NOITE',z:226,y:620,a:16.03,ate:19.05,m:'esq',dt:.008,s:'dir',c:'br'},
 {t:'DOIS GIGANTES',z:162,y:828,a:16.7,ate:19.05,m:'dir',dt:.008,s:'esq',c:'br'},
 {t:'UMA TAÇA',z:236,y:975,a:17.4,ate:19.05,m:'carimbo',dt:0,s:'fura',c:'ou',lu:18},
 // 3. nome do Toney cortado ao meio e encaixado
 {t:'IVAN',z:300,y:610,a:19.08,ate:21,m:'foco',dt:.03,s:'corta',c:'br'},
 {t:'TONEY',z:368,y:855,a:19.2,ate:21,m:'fatia',dt:0,s:'corta',c:'ve',lu:20},
 // 4. contador
 {t:'20',num:20,z:380,y:1180,cx:260,a:21.1,ate:25.2,m:'sobe',dt:0,s:'baixo',c:'ou',lu:23.6},
 {t:'GOLS',z:262,y:1196,cx:738,a:22.1,ate:25.2,m:'porta',dt:.045,s:'baixo',c:'br'},
 {t:'NA LIGA SAUDITA',z:78,y:1440,cx:738,a:22.6,ate:25.2,m:'dir',dt:.006,s:'baixo',c:'br'},
 // 5. Cristiano na virada da trilha: letras caem e assentam
 {t:'CRISTIANO',z:226,y:1100,a:28.0,ate:30.55,m:'queda',dt:.028,s:'dir',c:'br'},
 {t:'RONALDO',z:262,y:1290,a:28.45,ate:30.55,m:'queda',dt:.032,s:'esq',c:'ou',lu:29.5},
 // 6. 991: rolos girando
 {t:'991',rolo:1,z:650,y:640,a:33.02,ate:36,m:'rolo',dt:.13,s:'fura',c:'ou',lu:34.6},
 {t:'GOLS NA CARREIRA',z:128,y:1235,a:34.0,ate:36,m:'trilho',dt:.01,s:'fura',c:'br'},
 // 7. revanche
 {t:'REVANCHE',z:230,y:1230,a:44.02,ate:46.5,m:'choque',dt:.02,s:'fura',c:'ou',lu:45.2},
 // 8. os dois times batem de frente
 {t:'AL AHLI',z:210,y:1175,cx:380,a:49.62,ate:52,m:'esq',dt:0,s:'esq',c:'ve'},
 {t:'×',z:260,y:1150,cx:850,a:50.0,ate:52,m:'giro',dt:0,s:'fura',c:'br'},
 {t:'AL NASSR',z:210,y:1365,cx:610,a:49.62,ate:52,m:'dir',dt:0,s:'dir',c:'ou'},
 // 9. título sobre a taça
 {t:'SUPERC@PA',z:200,y:880,a:57.75,ate:65.2,m:'porta',dt:.05,s:'some',c:'br',lu:61},
 {t:'SAUDITA',z:276,y:1045,a:58.75,ate:65.2,m:'camera',dt:.04,s:'some',c:'ou',lu:61.4},
 // 10. serviço
 {t:'AL AHLI × AL NASSR',z:118,y:950,a:69.7,ate:99,m:'foco',dt:.015,c:'br'},
 {t:'23/12',z:250,y:1090,cx:540,a:70.1,ate:99,m:'carimbo',dt:0,c:'br',mv:[71.65,360]},
 {t:'13H',z:250,y:1090,cx:838,a:71.9,ate:99,m:'camera',dt:.05,c:'ou',lu:74},
 {t:'HORÁRIO DE BRASÍLIA',z:34,y:1350,a:72.8,ate:99,m:'foco',dt:.012,c:'br',w:'m',ls:.24},
 {t:'AO VIVO NO CANAL GOAT',z:78,y:1450,cx:585,a:74.15,ate:99,m:'sobe',dt:.012,c:'pt'}];
/* impactos: [batida, força, x, y, cor] -> luz, anel, faíscas e tremor */
const HT=[[5.55,1,540,1010,OU],[16.2,.5,540,720,AZ],[16.85,.5,540,920,AZ],[17.5,.95,540,1140,OU],[19.4,.9,540,1030,VE],[22.2,.55,285,1370,OU],[28.12,1,540,1290,OU],[28.6,.6,540,1450,OU],[33.8,1,540,900,OU],[44.38,1,540,1330,OU],[49.98,1,540,1380,BR],[58.7,.6,540,980,OU],[59.3,1,540,1240,OU],[70.22,.8,540,1215,BR],[72.1,.8,838,1215,OU]];
const eo=p=>p>=1?1:1-Math.pow(2,-10*Math.max(0,p)),mola=(e,w=17,d=8)=>e<=0?0:1-Math.exp(-d*e)*Math.cos(w*e);
LN.forEach((L,n)=>{L.cx??=540;L.k=[0,1,2,3].map(g=>{const d=document.createElement('div');d.className=`l ${L.c} ${L.w||''}`;d.style.cssText=`left:${L.cx-1000}px;width:2000px;text-align:center;top:${L.y}px;font-size:${L.z}px;letter-spacing:${L.ls||0}em;text-indent:${L.ls||0}em`;
  d.innerHTML=L.rolo?[...L.t].map(q=>`<i class="cx" style="background:none"><span class="rolo"><b>${q}</b></span></i>`).join(''):[...L.t].map(q=>q=='@'?`<i style="background:none;width:.6em;height:.6em;margin:0 .02em;vertical-align:-.0em">${bola}</i>`:`<i>${q}</i>`).join('');
  if(L.rolo){d.innerHTML=[...L.t].map(()=>`<span class="rolo" style="height:1em"><i style="display:block;height:2em;white-space:pre;background-repeat:repeat-y">0</i></span>`).join('')}
  $('txt').appendChild(d);return{d,i:[...d.querySelectorAll('i')]}});L.n=L.k[0].i.length});
const medir=()=>LN.forEach(L=>{L.px=L.k[0].i.map(e=>(L.rolo?e.parentNode:e).offsetLeft)});medir();document.fonts.ready.then(()=>{medir();draw(rel.t)});
/* entrada de cada letra: e = segundos desde que ela começou, j = índice, c = -1..1 (posição na palavra) */
const ENT={
 camera:e=>{const p=eo(e/.42);return{s:mix(7,1,p),o:cl(e/.07),bl:18*(1-p)}},
 carimbo:e=>{const p=cl(e/.16);return{s:mix(3.4,1,p*p)+(p>=1?-.05*Math.exp(-14*(e-.16))*Math.cos(40*(e-.16)):0),o:cl(e/.1),bl:10*(1-p)}},
 trilho:(e,j,c)=>{const p=eo(e/.6);return{x:c*mix(520,0,p),o:cl(e/.15),bl:7*(1-p)}},
 foco:(e,j,c)=>{const p=eo(e/.55);return{x:c*mix(60,0,p),y:mix(26,0,p),o:cl(e/.22),bl:14*(1-p)}},
 esq:e=>{const p=eo(e/.5);return{x:mix(-1300,0,p),k:mix(-28,0,mola(e,13,8)),o:1}},
 dir:e=>{const p=eo(e/.5);return{x:mix(1300,0,p),k:mix(28,0,mola(e,13,8)),o:1}},
 porta:e=>({ry:mix(-115,0,mola(e,12,7)),z:mix(300,0,eo(e/.5)),o:cl(e/.1)}),
 queda:(e,j)=>{const p=mola(e,15,9);return{y:mix(-900,0,eo(e/.34))+(p-1)*50,rz:mix(j%2?24:-24,0,p),o:cl(e/.06)}},
 giro:e=>({rz:mix(-540,0,eo(e/.6)),s:mix(4,1,eo(e/.4)),o:cl(e/.08)}),
 sobe:e=>({y:mix(190,0,mola(e,12,9)),rx:mix(-80,0,eo(e/.45)),o:cl(e/.14)}),
 choque:(e,j,c)=>{const p=cl(e/.2),q=p*p;return{x:c*mix(900,0,q)+(p>=1?c*46*Math.exp(-9*(e-.2))*Math.sin(26*(e-.2)):0),o:cl(e/.05),bl:8*(1-q)}},
 fatia:e=>({o:1}),rolo:e=>({o:1})};
const SAI={ // u = 0..1 no último quinto de segundo
 fura:(u,j,c)=>({s:1+2.6*u*u,x:c*500*u*u,o:1-u,bl:14*u}),dir:u=>({x:1400*u*u,k:-22*u,o:1}),esq:u=>({x:-1400*u*u,k:22*u,o:1}),
 baixo:u=>({y:420*u*u,o:1-u*u}),corta:(u,j)=>({y:(j%2?1:-1)*700*u*u,o:1-u*u}),some:u=>({s:1+.12*u,o:1-u,bl:10*u})};
const DS=.2;
//@@DRAW
 // textos: cada frase com um movimento; 3 rastros atrasados fazem o borrão de movimento
 let esc=0;LN.forEach(L=>{const alvo=L.s=='some'?.75:DS;
  if(L.y>1000&&L.a>20&&L.a<50&&L.a!=33.02&&L.a!=34)esc=Math.max(esc,io(lin(b,L.a-.3,L.a+.4))*(1-lin(b,L.ate-.3,L.ate)));
  L.k.forEach((K,g)=>{const tt=t-g*.014,e0=tt-L.a*BT,ult=L.a*BT+(L.n-1)*L.dt+.6,saindo=tt>L.ate*BT-alvo;
   if(e0<0||t>=L.ate*BT||(g&&tt>ult&&!saindo)||(g&&(L.m=='foco'||L.m=='rolo'||L.m=='sobe')&&!saindo)||(L.m=='fatia'&&g>1)){K.d.style.visibility='hidden';return}
   K.d.style.visibility='visible';const u=saindo&&L.s?cl((tt-(L.ate*BT-alvo))/alvo):0,gho=L.m=='fatia'?1:g?.3/g:1,vida=e0*.011;
   let dx=0;if(L.mv){const q=eo((tt-L.mv[0]*BT)/.5);dx=(L.mv[1]-L.cx)*(tt<L.mv[0]*BT?0:q)}
   let tr=`translateX(${dx}px) scale(${1+Math.min(.045,vida)})`;
   if(L.m=='fatia'){const p=eo(e0/.4),x=(g?1:-1)*1250*(1-p)+(g?1:-1)*40*u;tr+=` translateX(${x}px)`;K.d.style.clipPath=g?'inset(50% -100% -20% -100%)':'inset(-20% -100% 49.8% -100%)'}
   K.d.style.transform=tr;
   if(L.num!=null){const v=String(Math.round(L.num*out(cl(e0/.95))));if(K.v!=v){K.v=v;K.i[0].textContent=v.length>1?v[0]:'';K.i[1].textContent=v.length>1?v[1]:v}}
   K.i.forEach((el,j)=>{const c=L.n>1?j/(L.n-1)*2-1:0,e=e0-j*L.dt,a=L.dt==0||e>0?ENT[L.m](Math.max(0,e),j,c):{o:0},s=u?SAI[L.s](u,j,c):{},bl=(a.bl||0)+(s.bl||0);
    if(L.rolo)a.o=cl(e0/.12);else if(e<0&&L.dt)a.o=0;
    if(L.rolo){const alv=+L.t[j],fim=.42+j*L.dt,p=out(cl(e0/fim)),v=mix(alv-14-j*5,alv,p),dg=((Math.floor(v)%10)+10)%10,f=v-Math.floor(v),pou=e0>fim?Math.exp(-13*(e0-fim))*Math.sin(34*(e0-fim))*.07:0;
     el.textContent=dg+'\n'+(dg+1)%10;a.y=-f*L.z;a.y+=pou*L.z;a.bl=0;const vel=(1-cl(e0/fim));el.style.filter=vel>.05||u?`blur(${vel*14+(s.bl||0)}px)`:'none'}
    else el.style.filter=bl>.3?`blur(${bl.toFixed(1)}px)`:'none';
    el.style.opacity=(a.o??1)*(s.o??1)*gho;
    el.style.transform=`translate3d(${(a.x||0)+(s.x||0)}px,${(a.y||0)+(s.y||0)}px,${a.z||0}px) rotateX(${a.rx||0}deg) rotateY(${a.ry||0}deg) rotate(${a.rz||0}deg) skewX(${(a.k||0)+(s.k||0)}deg) scale(${(a.s||1)*(s.s||1)})`;
    const larg=L.z*1.5,q=L.lu?lin(b,L.lu,L.lu+1.5):0,sx=mix(-larg*2,2000,q)-(L.px[j]-(L.cx*0));
    el.style.backgroundSize=L.rolo?`${larg}px 100%,100% 50%`:`${larg}px 100%,100% 100%`;el.style.backgroundPosition=`${L.lu&&q>0&&q<1?mix(L.px[0]-larg,L.px[L.n-1]+larg,q)-L.px[j]:-9999}px 0,0 0`})})});
 $('esc').style.opacity=esc;
 // impactos de luz e tremor
 let tx=0,ty=0,ts=0;HT.forEach(([a,f,x,y,cor],n)=>{const u=(b-a)*BT;if(u<0||u>1.3)return;const k=Math.exp(-6*u)*f;
  gl(X,x,y,900,cor,.62*k);gl(X,x,y,380,BR,.35*Math.exp(-14*u)*f);feixe(X,x,y,1100,26,cor,.9*k);feixe(X,x,y,700,8,BR,.9*k);
  const r=1100*out(cl(u/.75));X.lineWidth=16*(1-cl(u/.75))+.01;X.strokeStyle=`rgba(${cor},${.5*f*(1-cl(u/.75))})`;X.beginPath();X.ellipse(x,y,r,r*.42,0,0,7);X.stroke();
  for(let i=0;i<46*f;i++){const an=H(n*91+i)*6.283,v=(500+1500*H(n*7+i+.3))*(1-Math.exp(-3.2*u))/3.2,q=1-lin(u,.25+H(i+.6)*.3,.6+H(i+.2)*.7);if(q<=0)continue;const px=x+Math.cos(an)*v*1.5,py=y+Math.sin(an)*v*.75+420*u*u,L=26*Math.exp(-3*u)+3;X.strokeStyle=`rgba(${i%3?cor:BR},${q*.9})`;X.lineWidth=2+3*H(i+.8);X.beginPath();X.moveTo(px,py);X.lineTo(px-Math.cos(an)*L*1.5,py-Math.sin(an)*L);X.stroke()}
  const w=Math.exp(-9*u)*f;tx+=w*13*Math.sin(u*75+n);ty+=w*17*Math.cos(u*88+n*2);ts+=w});
 $('cena').style.transform=ts>.01?`translate(${tx}px,${ty}px) scale(${1+.028*ts})`:'none';
 // faixa "ao vivo"
 {const p=eo((t-74.05*BT)/.45),v=b>=74.05;const F=$('faixa').style,O=$('vivo').style;F.visibility=O.visibility=v?'visible':'hidden';F.left='70px';F.width='940px';F.top='1430px';F.height='118px';F.clipPath=`polygon(${26*1}px 0,${mix(0,100,p)}% 0,calc(${mix(0,100,p)}% - 26px) 100%,0 100%)`;O.left='122px';O.top='1471px';O.width=O.height='36px';O.opacity=lin(b,74.5,74.9)*(.55+.45*Math.cos((t-39.2)*6.283));O.transform=`scale(${mix(.2,1,mola((t-74.5*BT),14,8))})`}
