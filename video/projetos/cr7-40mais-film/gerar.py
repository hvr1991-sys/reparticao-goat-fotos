"""Gera index.html a partir de modelo.tpl (rodar dentro da pasta do projeto)."""
regua="".join(f'<i class="a" style="left:{i*30-3}px;top:0;width:6px;height:{70 if i%10==0 else 34}px;background:#fff"></i>'+(f'<b class="a num" style="left:{i*30-150}px;width:300px;text-align:center;top:112px;font:700 116px/1 \'Barlow Condensed\';color:#fff">{29+i//10}</b>' if i%10==0 else "") for i in range(0,150))
vel="".join(f'<i class="vl" id="vl{i}" style="top:{180+i*97}px;left:{(i*367)%900}px;width:{260+(i*131)%460}px;height:{8+(i*5)%20}px;background:{"#fff" if i%3 else "#0b0b0b"}"></i>' for i in range(14))
def odo(num,h,fs,w,cls=""):  # cada dígito rola 9 casas até o valor
    o=""
    for i,c in enumerate(num):
        seq=[(int(c)-9+k)%10 for k in range(10)]
        o+=f'<span class="dg {cls}" style="width:{w}px;height:{h}px"><span class="r{i}" style="display:block">'+"".join(f'<span style="display:block;height:{h}px;line-height:{h}px;text-align:center;font-size:{fs}px">{d}</span>' for d in seq)+'</span></span>'
    return o
cacos="".join(f'<i class="a" id="cc{i}" style="left:{500+(i*37)%80}px;top:{860+(i*53)%120}px;width:{40+(i*29)%90}px;height:{40+(i*41)%110}px;background:{"#ffd318" if i%2 else "#fff"};clip-path:polygon(0 {i*13%50}%,100% 0,{40+i*17%50}% 100%);opacity:0"></i>' for i in range(22))
fotos=["corre","cabeca","costas","est-a","comemora","capitao","chute","est-b","aquece"]
muro="".join(f'<div class="wall" id="mu{c}" style="left:{c*352}px">'+"".join(f'<img src="assets/img/m-{fotos[(r*2+c*3)%9]}.jpg" alt=""/>' for r in range(7))+'</div>' for c in range(4))
bola='<svg viewBox="0 0 100 100" width="100%" height="100%"><circle cx="50" cy="50" r="47" fill="#fff" stroke="#0b0b0b" stroke-width="6"/><path d="M50 32l17 12-6 20H39l-6-20z" fill="#0b0b0b"/><path d="M50 32V8M67 44l23-8M61 64l14 20M39 64L25 84M33 44L10 36" stroke="#0b0b0b" stroke-width="6"/></svg>'
bolas="".join(f'<div class="bola" id="bo{i}" style="left:{60+(i%3)*106}px;top:{1300+(i//3)*106}px;width:94px;height:94px">{bola}</div>' for i in range(9))
idades="".join(f'<span style="display:block;height:1100px">{i}</span>' for i in range(34,42))
blinds="".join(f'<i class="bl" id="bl{i}" style="left:{i*180}px"></i>' for i in range(6))
grid="".join(f'<i class="tl" id="tl{i}" style="left:{i%4*270}px;top:{i//4*274.5}px"></i>' for i in range(28))
h=open("modelo.tpl").read()
for k,v in dict(REGUA=regua,VEL=vel,D2025=odo("2025",250,250,128),D2026=odo("2026",250,250,128),D991=odo("991",1010,1010,300,"num"),CACOS=cacos,MURO=muro,BOLAS=bolas,IDADES=idades,BLINDS=blinds,GRID=grid).items(): h=h.replace("{{"+k+"}}",v)
assert "{{" not in h
open("index.html","w").write(h)
