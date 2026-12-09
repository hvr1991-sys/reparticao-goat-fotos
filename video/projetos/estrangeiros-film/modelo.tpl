<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <!-- Gerado por gerar.py a partir de modelo.tpl: edite o modelo e rode python3 gerar.py -->
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }
      @font-face { font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }
      @font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }
      @font-face { font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }
      :root { --goat: #ffd318; --night: #0b0b0b; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--night); }
      #root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Barlow Condensed", sans-serif; }

      /* Câmera: zoom (Z) e tremor (S) em camadas separadas; o recorte usa as mesmas transformações */
      .camZ { position: absolute; inset: 0; transform-origin: 50% 40%; }
      .camS { position: absolute; inset: 0; }
      #camZ-cut { z-index: 20; }
      #presenter, .cutv { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }

      /* Zona dos ganchos: entre a mosca e o alto da cabeça; a base passa por trás do recorte */
      #wz { position: absolute; left: 30px; top: 250px; width: 1020px; height: 362px; z-index: 10; }
      .hw { position: absolute; left: 0; bottom: 0; width: 100%; text-align: center; white-space: nowrap; opacity: 0;
            font-weight: 700; line-height: .8; color: var(--goat); text-transform: uppercase; letter-spacing: .01em; }
      .hw .l { display: inline-block; }
      .shadow { filter: drop-shadow(0 10px 24px rgba(0, 0, 0, .45)); }
      .outline { color: transparent; -webkit-text-stroke: 10px #fff; filter: drop-shadow(0 6px 18px rgba(0,0,0,.5)); }
      .white { color: #fff; }
      .mask { overflow: hidden; padding-top: 30px; }
      .bar { position: absolute; height: 16px; background: var(--goat); left: 50%; transform-origin: 0 50%; }
      .pill { display: inline-block; padding: 18px 40px 14px; border-radius: 24px; background: var(--goat); color: var(--night); line-height: .9; }
      .pill.o { background: rgba(11, 11, 11, .55); color: var(--goat); border: 6px solid var(--goat); }
      .stamp { display: inline-block; padding: 22px 46px 14px; border: 12px solid var(--goat); border-radius: 18px; color: var(--goat); background: rgba(11,11,11,.35); }
      #rslcard { position: absolute; left: 190px; bottom: 40px; width: 640px; height: 360px; border-radius: 28px; overflow: hidden; opacity: 0;
                 border: 5px solid var(--goat); box-shadow: 0 24px 60px rgba(0,0,0,.5); }
      #rslcard img { position: absolute; left: 0; top: 0; width: 640px; height: 360px; object-fit: cover; }

      /* Cartões flutuantes no peito (nunca no rosto) */
      .card { position: absolute; z-index: 30; opacity: 0; border-radius: 30px; background: rgba(14, 14, 14, .82);
              border: 2px solid rgba(255, 255, 255, .12); box-shadow: 0 24px 60px rgba(0, 0, 0, .45); color: #fff; }
      .lbl { font-weight: 600; font-size: 34px; letter-spacing: .12em; text-transform: uppercase; color: rgba(255,255,255,.75); }
      #nome { position: absolute; left: 56px; top: 1400px; z-index: 30; }
      #nome .tag { display: inline-block; background: var(--goat); color: var(--night); font-weight: 700; font-size: 38px; letter-spacing: .08em; padding: 10px 20px 6px; opacity: 0; }
      #nome .nm { display: block; overflow: hidden; }
      #nome .nm span { display: inline-block; font-weight: 700; font-size: 112px; line-height: 1; color: #fff; text-transform: uppercase; padding: 4px 22px 0; background: rgba(11,11,11,.78); }
      #stat { left: 60px; top: 1330px; width: 520px; height: 300px; padding: 30px 36px; }
      #stat .num { position: absolute; left: 36px; bottom: 18px; font-weight: 700; font-size: 190px; line-height: 1; color: var(--goat); }
      #stat .delta { position: absolute; right: 36px; bottom: 50px; font-weight: 700; font-size: 64px; color: var(--night); background: var(--goat); border-radius: 18px; padding: 8px 22px 2px; opacity: 0; }
      #regra { left: 520px; top: 1360px; width: 500px; padding: 30px 34px 34px; }
      #regra .tt { font-weight: 700; font-size: 70px; line-height: .95; color: #fff; margin-top: 12px; }
      #regra .tt b { color: var(--goat); }
      #regra .dot { display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: var(--goat); margin-right: 12px; vertical-align: 4px; }
      #motivos { position: absolute; left: 56px; top: 1250px; z-index: 30; }
      #motivos .hd { display: inline-block; font-weight: 700; font-size: 60px; color: var(--night); background: var(--goat); padding: 10px 24px 4px; border-radius: 14px; opacity: 0; margin-bottom: 14px; }
      .chip { display: flex; align-items: center; gap: 22px; margin-top: 14px; padding: 14px 30px 10px 16px; border-radius: 22px; background: rgba(14,14,14,.84);
              border: 2px solid rgba(255,255,255,.12); width: max-content; opacity: 0; box-shadow: 0 16px 40px rgba(0,0,0,.4); }
      .chip i { display: grid; place-items: center; width: 62px; height: 62px; border-radius: 16px; background: var(--goat); color: var(--night); font-style: normal; font-weight: 700; font-size: 46px; line-height: 1; padding-top: 4px; }
      .chip span { font-weight: 700; font-size: 64px; color: #fff; line-height: 1; padding-top: 4px; }

      /* Cortinas de foto (tela cheia, com moldura e fundo da própria foto desfocado) */
      .cw { position: absolute; inset: 0; z-index: 50; overflow: hidden; visibility: hidden; background: var(--night); }
      .cw .bg { position: absolute; left: -80px; top: -80px; width: 1240px; height: 2080px; object-fit: cover; filter: blur(38px) brightness(.42) saturate(1.2); }
      .cw .vig { position: absolute; inset: 0; background: radial-gradient(ellipse 80% 60% at 50% 48%, rgba(11,11,11,0) 40%, rgba(11,11,11,.75) 100%); }
      .stage { position: absolute; inset: 0; perspective: 1600px; }
      .ph { position: absolute; border-radius: 30px; overflow: hidden; border: 6px solid var(--goat); box-shadow: 0 40px 90px rgba(0, 0, 0, .6); background: #111; }
      .ph img { display: block; width: 100%; height: 100%; object-fit: cover; }
      .ph.w { border-color: #fff; }
      .cap { position: absolute; left: 0; width: 100%; text-align: center; }
      .cap span { display: inline-block; font-weight: 700; font-size: 66px; line-height: 1; color: var(--night); background: var(--goat); padding: 16px 34px 10px; border-radius: 16px; text-transform: uppercase; opacity: 0; }
      .cap span.k { background: rgba(11,11,11,.85); color: #fff; border: 2px solid rgba(255,255,255,.2); }
      .edge { position: absolute; background: var(--goat); z-index: 2; }
      .ring { position: absolute; left: 540px; top: 960px; width: 2300px; height: 2300px; margin: -1150px 0 0 -1150px; border-radius: 50%; border: 6px solid var(--goat); z-index: 2; opacity: 0; }
      .slice { position: absolute; left: 0; width: 1080px; overflow: hidden; }

<<<<<<< Updated upstream
=======
      /* Selo de temporada (ajuste 1: datas claras) */
      .sea { position: absolute; left: 0; top: -78px; display: inline-block; white-space: nowrap; font-weight: 700; font-size: 46px; line-height: 1;
             color: var(--night); background: var(--goat); padding: 12px 22px 7px; border-radius: 14px; opacity: 0; box-shadow: 0 12px 30px rgba(0,0,0,.4); }
      .sea em { font-style: normal; font-size: 30px; letter-spacing: .1em; margin-right: 10px; vertical-align: 6px; }
      #tetoc { left: 470px; top: 1360px; width: 550px; padding: 30px 34px 34px; }
      #tetoc .tt { font-weight: 700; font-size: 70px; line-height: .95; color: #fff; margin-top: 12px; }
      #tetoc .tt b { color: var(--goat); }
      .tlrow { position: absolute; left: 60px; width: 960px; display: flex; align-items: stretch; opacity: 0; border-radius: 22px; overflow: hidden;
               box-shadow: 0 24px 60px rgba(0,0,0,.5); }
      .tlrow .yr { flex: 0 0 290px; display: grid; place-items: center; background: var(--goat); color: var(--night); font-weight: 700; font-size: 104px; line-height: 1; padding-top: 10px; }
      .tlrow .yr small { display: block; font-size: 26px; letter-spacing: .14em; text-align: center; margin-bottom: -6px; }
      .tlrow .tx { flex: 1; background: rgba(11,11,11,.9); border: 2px solid rgba(255,255,255,.14); border-left: 0; color: #fff; font-weight: 700; font-size: 58px;
               line-height: 1; padding: 26px 30px 20px; text-transform: uppercase; display: flex; flex-direction: column; justify-content: center; }
      .tlrow .tx b { color: var(--goat); font-weight: 700; }
>>>>>>> Stashed changes
      #flash { position: absolute; inset: 0; z-index: 90; background: #fff; opacity: 0; pointer-events: none; }
      #mosca { position: absolute; top: 150px; right: 56px; width: 150px; z-index: 100; filter: drop-shadow(0 2px 8px rgba(0, 0, 0, .35)); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{{DUR}}" data-width="1080" data-height="1920">
      <div id="camZ" class="camZ"><div id="camS" class="camS">
        <video id="presenter" class="clip" src="assets/presenter.mp4" data-start="0" data-duration="{{DUR}}" data-track-index="0" data-has-audio="true" playsinline></video>
      </div></div>

      <!-- Ganchos: uma palavra por momento, atrás do recorte -->
      <div id="wz" data-layout-allow-occlusion data-layout-allow-overlap>
        <div class="hw shadow" id="w-aprovado" style="font-size:250px">APROVADO</div>
        <div class="hw shadow" id="w-16" style="font-size:470px;line-height:.78">16</div>
        <div class="hw white shadow mask" id="w-estr" style="font-size:165px"><span class="l" id="w-estr-in">ESTRANGEIROS</span></div>
        <div class="bar" id="bar-estr" style="bottom:-6px;width:640px;margin-left:-320px;transform:scaleX(0)"></div>
        <div id="rslcard"><img src="assets/img/rsl.jpg" alt="Logo da Roshn Saudi League" /></div>
        <div class="hw outline" id="w-10" style="font-size:440px;line-height:.78">10</div>
        <div class="bar" id="bar-10" style="bottom:150px;width:520px;margin-left:-260px;height:34px;transform:scaleX(0) rotate(-8deg)"></div>
        <div class="hw" id="w-sub21" style="font-size:190px"><span class="pill">SUB-21</span></div>
        <div class="hw white shadow" id="w-bast" style="font-size:200px"></div>
        <div class="hw shadow" id="w-minut" style="font-size:200px">MINUTAGEM</div>
        <div class="hw" id="w-aprovou" style="font-size:200px"><span class="stamp">APROVOU</span></div>
        <div class="hw shadow" id="w-3000" style="font-size:300px"><span id="n3000">0</span></div>
        <div class="hw white" id="w-min" style="font-size:84px;letter-spacing:.32em;line-height:1;bottom:250px">MINUTOS</div>
        <div class="hw" id="w-sub23" style="font-size:190px"><span class="pill o">SUB-23</span></div>
        <div class="bar" id="bar-teto" style="top:30px;width:640px;margin-left:-320px;height:18px;transform:scaleX(0)"></div>
        <div class="hw shadow" id="w-teto" style="font-size:210px;bottom:135px">TETO</div>
        <div class="hw white shadow" id="w-sal" style="font-size:150px;letter-spacing:.1em">SALARIAL</div>
        <div class="hw" id="w-subs" style="font-size:96px">
          <span class="pill" id="s23">SUB-23</span> <span class="pill" id="s21">SUB-21</span> <span class="pill" id="s18">SUB-18</span>
        </div>
        <div class="hw shadow" id="w-fort" style="font-size:220px"></div>
        <div class="hw white shadow" id="w-muda" style="font-size:340px">MUDA</div>
        <div class="hw shadow" id="w-compl" style="font-size:140px">COMPLETAMENTE</div>
        <div class="hw outline" id="w-sel" style="font-size:240px">SELEÇÃO</div>
        <div class="hw shadow" id="w-sel-fill" style="font-size:240px;clip-path:inset(0 100% 0 0)">SELEÇÃO</div>
        <div class="hw white shadow" id="w-copa" style="font-size:130px;bottom:230px;letter-spacing:.2em">COPA</div>
        <div class="hw shadow" id="w-2034" style="font-size:280px">2034</div>
      </div>

      <!-- Recorte do apresentador só nas janelas dos ganchos -->
      <div id="camZ-cut" class="camZ"><div id="camS-cut" class="camS">
          {{CUTS_TAGS}}
      </div></div>

      <!-- Nome do correspondente -->
      <div id="nome">
        <div class="tag" id="nome-tag">DIRETO DA ARÁBIA SAUDITA</div>
        <div class="nm"><span id="nome-nm">Vini Pereira</span></div>
      </div>

      <!-- Cartão: limite de estrangeiros 10 → 16 -->
      <div class="card" id="stat">
<<<<<<< Updated upstream
=======
        <div class="sea" id="stat-sea"><em>A PARTIR DA TEMPORADA</em>28/29</div>
>>>>>>> Stashed changes
        <div class="lbl">Estrangeiros por clube</div>
        <div class="num" id="statn">10</div>
        <div class="delta" id="statd">+6</div>
      </div>

      <!-- Cartão: nova regra paralela -->
      <div class="card" id="regra">
<<<<<<< Updated upstream
        <div class="lbl"><span class="dot"></span>Nova regra</div>
        <div class="tt">Minutagem mínima para o <b>sub-23</b></div>
      </div>
=======
        <div class="sea" id="regra-sea"><em>A PARTIR DA TEMPORADA</em>27/28</div>
        <div class="lbl"><span class="dot"></span>Nova regra</div>
        <div class="tt">Minutagem mínima para o <b>sub-23</b></div>
      </div>
      <!-- Cartão: teto salarial (ajuste 1) -->
      <div class="card" id="tetoc">
        <div class="lbl"><span class="dot" style="display:inline-block;width:16px;height:16px;border-radius:50%;background:var(--goat);margin-right:12px;vertical-align:4px"></span>Teto salarial jovem</div>
        <div class="tt">A partir da temporada <b>27/28</b></div>
      </div>
>>>>>>> Stashed changes

      <!-- Motivos para ficar -->
      <div id="motivos">
        <div class="hd" id="mot-hd">MOTIVOS PARA FICAR</div>
        <div class="chip" id="c1"><i>✓</i><span>FAMÍLIA</span></div>
        <div class="chip" id="c2"><i>✓</i><span>RELIGIÃO</span></div>
        <div class="chip" id="c3"><i>✓</i><span>CLUBE DO CORAÇÃO</span></div>
        <div class="chip" id="c4"><i>✓</i><span>SALÁRIO ALTO</span></div>
      </div>

      <!-- C1: anúncio (evento + diretor) -->
      <div class="cw" id="cw1">
        <img class="bg" src="assets/img/evento.jpg" alt="" />
        <div class="vig"></div>
        <div class="stage">
          <div class="ph" id="c1a" style="left:50px;top:470px;width:980px;height:653px"><img src="assets/img/evento.jpg" alt="Anúncio no palco" /></div>
          <div class="ph w" id="c1b" style="left:600px;top:1010px;width:400px;height:533px"><img src="assets/img/crocker.jpg" alt="Matt Crocker" style="object-position:50% 20%" /></div>
        </div>
        <div class="cap" style="top:1250px;text-align:left;padding-left:70px"><span id="cap1">ANÚNCIO OFICIAL</span></div>
        <div class="edge" id="edge1" style="top:0;height:1920px;width:26px;left:1080px"></div>
      </div>

      <!-- C2: craques estrangeiros -->
      <div class="cw" id="cw2">
        <img class="bg" src="assets/img/craques.jpg" alt="" />
        <div class="vig"></div>
        <div class="stage"><div class="ph" id="c2a" style="left:50px;top:600px;width:980px;height:552px"><img src="assets/img/craques.jpg" alt="Craques estrangeiros da liga" /></div></div>
        <div class="cap" style="top:1230px"><span id="cap2">16 ESTRANGEIROS POR CLUBE</span></div>
<<<<<<< Updated upstream
=======
        <div class="cap" style="top:1330px"><span class="k" id="cap2b">A PARTIR DA TEMPORADA 28/29</span></div>
>>>>>>> Stashed changes
        <div class="ring" id="ring2"></div>
      </div>

      <!-- C3: seleção saudita -->
      <div class="cw" id="cw3">
        <img class="bg" src="assets/img/selecao.jpg" alt="" />
        <div class="vig"></div>
        <div class="stage"><div class="ph" id="c3a" style="left:50px;top:620px;width:980px;height:551px"><img src="assets/img/selecao.jpg" alt="Jogadores da seleção saudita" /></div></div>
        <div class="cap" style="top:1240px"><span id="cap3">SELEÇÃO SAUDITA</span></div>
        <div class="edge" id="edge3" style="left:0;width:1080px;height:26px;top:1920px"></div>
      </div>

      <!-- C4: rumo à Europa? (fatias) -->
      <div class="cw" id="cw4">
        <div class="slice" id="sl0" style="top:0;height:480px"><div style="position:absolute;left:0;top:0;width:1080px;height:1920px"><img class="bg" src="assets/img/bandeira.jpg" alt="" /><div class="vig"></div></div></div>
        <div class="slice" id="sl1" style="top:480px;height:480px"><div style="position:absolute;left:0;top:-480px;width:1080px;height:1920px"><img class="bg" src="assets/img/bandeira.jpg" alt="" /><div class="vig"></div></div></div>
        <div class="slice" id="sl2" style="top:960px;height:480px"><div style="position:absolute;left:0;top:-960px;width:1080px;height:1920px"><img class="bg" src="assets/img/bandeira.jpg" alt="" /><div class="vig"></div></div></div>
        <div class="slice" id="sl3" style="top:1440px;height:480px"><div style="position:absolute;left:0;top:-1440px;width:1080px;height:1920px"><img class="bg" src="assets/img/bandeira.jpg" alt="" /><div class="vig"></div></div></div>
        <div class="stage"><div class="ph" id="c4a" style="left:90px;top:430px;width:900px;height:815px"><img src="assets/img/bandeira.jpg" alt="Bandeira da Arábia Saudita e bola" /></div></div>
        <div class="cap" style="top:1300px"><span class="k" id="cap4a">JOGADORES SAUDITAS</span></div>
        <div class="cap" style="top:1400px"><span id="cap4b">RUMO À EUROPA?</span></div>
      </div>

      <!-- C5: Saudi Pro League, próxima temporada -->
      <div class="cw" id="cw5">
        <img class="bg" src="assets/img/rsl.jpg" alt="" />
        <div class="vig"></div>
<<<<<<< Updated upstream
        <div class="stage"><div class="ph" id="c5a" style="left:50px;top:640px;width:980px;height:551px"><img src="assets/img/rsl.jpg" alt="Logo da Roshn Saudi League" /></div></div>
        <div class="cap" style="top:1270px"><span id="cap5">A PARTIR DA PRÓXIMA TEMPORADA</span></div>
=======
        <div class="stage"><div class="ph" id="c5a" style="left:190px;top:400px;width:700px;height:394px"><img src="assets/img/rsl.jpg" alt="Logo da Roshn Saudi League" /></div></div>
        <div class="cap" style="top:860px"><span class="k" id="cap5">O QUE MUDA E QUANDO</span></div>
        <div class="tlrow" id="tl1" style="top:990px"><div class="yr"><div><small>TEMPORADA</small>27/28</div></div><div class="tx"><span>Minutagem mínima</span><span><b>e teto salarial</b> dos sauditas</span></div></div>
        <div class="tlrow" id="tl2" style="top:1240px"><div class="yr"><div><small>TEMPORADA</small>28/29</div></div><div class="tx"><span>Limite sobe para</span><span><b>16 estrangeiros</b></span></div></div>
>>>>>>> Stashed changes
        <div class="edge" id="edge5" style="top:0;height:1920px;width:26px;left:-26px"></div>
      </div>

      <div id="flash"></div>
      <img id="mosca" class="clip" data-layout-ignore src="assets/img/mosca-goat.png" data-start="0" data-duration="{{DUR}}" data-track-index="3" alt="Canal GOAT" />

      <!-- Trilha: "Wallpaper" — Kevin MacLeod (incompetech.com), CC BY 4.0. Bem baixa, sob a voz -->
      <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{{DUR}}" data-media-start="0" data-track-index="10" data-volume="0.09" data-fade-in="0.6" data-fade-out="1.2"></audio>

      <!-- Efeitos sonoros (banco do dono, pré-cortados com fade em assets/sfx-limpo) -->
      {{SONS}}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      const CUTS = {{CUTS}};
      const CUT_WINS = {{CUT_WINS}};
      const Z = ["#camZ", "#camZ-cut"], S = ["#camS", "#camS-cut"];

      // ---------- Câmera: aproxima e afasta a cada emenda (suave, ~0,5 s), alternando ----------
      let sc = 1.0;
      tl.set(Z, { scale: sc }, 0);
      CUTS.forEach((t, i) => {
        const nxt = i % 2 === 0 ? 1.1 : 1.0;
        tl.fromTo(Z, { scale: sc }, { scale: nxt, duration: 0.5, ease: "power3.out", immediateRender: false }, t);
        sc = nxt;
      });
      const shake = (t, k = 1) => tl.fromTo(S, { x: 0, rotation: 0 }, { keyframes: { x: [0, -16 * k, 12 * k, -7 * k, 3 * k, 0], rotation: [0, -0.4 * k, 0.3 * k, -0.15 * k, 0, 0] }, duration: 0.32, ease: "none", immediateRender: false }, t);
      const flash = (t, o = 0.5) => tl.fromTo("#flash", { opacity: o }, { opacity: 0, duration: 0.2, ease: "power2.out", immediateRender: false }, t);
      const hide = (sel, t) => tl.set(sel, { opacity: 0 }, t);
      const out = (sel, t, v = {}) => tl.to(sel, { opacity: 0, duration: 0.18, ease: "power2.in", ...v }, t);

      // ---------- Abertura ----------
      tl.fromTo("#w-aprovado", { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.out" }, 0.1);
      shake(0.14); flash(0.12, 0.45);
      hide("#w-aprovado", 1.66);
      tl.fromTo("#w-16", { opacity: 0, scale: 0.4, y: 80 }, { opacity: 1, scale: 1, y: 0, duration: 0.3, ease: "back.out(2.2)" }, 1.66);
      shake(1.72, 1.2); flash(1.68, 0.4);
      tl.to("#w-16", { scale: 1.06, duration: 1.3, ease: "none" }, 1.96);
      hide("#w-16", 3.08);
      tl.set("#w-estr", { opacity: 1 }, 3.08);
      tl.fromTo("#w-estr-in", { yPercent: 110 }, { yPercent: 0, duration: 0.35, ease: "expo.out" }, 3.08);
      tl.fromTo("#bar-estr", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "expo.out" }, 3.2);
      hide(["#w-estr", "#bar-estr"], 4.1);
      tl.fromTo("#rslcard", { opacity: 0, y: 60, rotationX: 40, transformPerspective: 900 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.4, ease: "back.out(1.6)" }, 4.1);
      tl.to("#rslcard", { y: -10, duration: 0.6, ease: "sine.inOut" }, 4.5);
      hide("#rslcard", 5.12);
      // nome do correspondente
      tl.fromTo("#nome-tag", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }, 0.95);
      tl.fromTo("#nome-nm", { yPercent: 105 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, 1.0);
      tl.to("#nome", { x: -700, duration: 0.3, ease: "power3.in" }, 4.75);

      // ---------- Cortinas de foto ----------
      // C1: entra varrendo da direita com a borda amarela; dois cartões flutuando
      const C1a = 5.1, C1b = 8.665;
      tl.set("#cw1", { visibility: "visible", clipPath: "inset(0 0 0 100%)" }, C1a);
      tl.to("#cw1", { clipPath: "inset(0 0 0 0%)", duration: 0.4, ease: "power3.inOut" }, C1a);
      tl.fromTo("#edge1", { x: 0 }, { x: -1106, duration: 0.4, ease: "power3.inOut" }, C1a);
      tl.fromTo("#c1a", { rotationY: -18, rotationX: 6, y: 40, scale: 0.92 }, { rotationY: 6, rotationX: -2, y: -20, scale: 1, duration: C1b - C1a, ease: "sine.out" }, C1a);
      tl.fromTo("#c1b", { opacity: 0, y: 260, rotation: 8 }, { opacity: 1, y: 0, rotation: -4, duration: 0.5, ease: "back.out(1.5)" }, 5.5);
      tl.to("#c1b", { y: -30, rotation: -2, duration: 2.5, ease: "sine.inOut" }, 6.0);
      tl.fromTo("#cap1", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }, 5.95);
      tl.to("#cw1", { clipPath: "inset(0 100% 0 0)", duration: 0.3, ease: "power3.in" }, C1b - 0.25);
      tl.set("#cw1", { visibility: "hidden" }, C1b + 0.05);

      // Cartão 10 → 16 (referência "floating cards")
      tl.fromTo("#stat", { opacity: 0, y: 80, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)" }, 9.25);
      const cnt = { v: 10 };
      tl.to(cnt, { v: 16, duration: 0.55, ease: "none", onUpdate: () => { document.getElementById("statn").textContent = Math.round(cnt.v); } }, 9.45);
      tl.fromTo("#statd", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(3)" }, 10.05);
      tl.to("#stat", { y: -14, duration: 1.4, ease: "sine.inOut", yoyo: true, repeat: 0 }, 10.1);
<<<<<<< Updated upstream
=======
      tl.fromTo("#stat-sea", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2.5)" }, 10.35);
>>>>>>> Stashed changes
      tl.to("#stat", { opacity: 0, x: -120, duration: 0.25, ease: "power3.in" }, 11.55);

      // C2: abre em íris com anel amarelo
      const C2a = 11.78, C2b = 13.67;
      tl.set("#cw2", { visibility: "visible", clipPath: "circle(0% at 50% 50%)" }, C2a);
      tl.to("#cw2", { clipPath: "circle(75% at 50% 50%)", duration: 0.45, ease: "power3.out" }, C2a);
      tl.fromTo("#ring2", { opacity: 1, scale: 0.005 }, { scale: 1, duration: 0.45, ease: "power3.out" }, C2a);
      tl.set("#ring2", { opacity: 0 }, C2a + 0.46);
      tl.fromTo("#c2a", { scale: 1.12, rotationX: 10 }, { scale: 1, rotationX: -3, duration: C2b - C2a, ease: "sine.out" }, C2a);
      tl.fromTo("#cap2", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 12.15);
<<<<<<< Updated upstream
=======
      tl.fromTo("#cap2b", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 12.45);
>>>>>>> Stashed changes
      tl.to("#cw2", { clipPath: "inset(0 0 100% 0)", duration: 0.28, ease: "power3.in" }, C2b - 0.25);
      tl.set("#cw2", { visibility: "hidden" }, C2b + 0.05);

      // 10 riscado → SUB-21
      tl.fromTo("#w-10", { opacity: 0, scale: 1.3 }, { opacity: 1, scale: 1, duration: 0.25, ease: "power4.out" }, 15.02);
      shake(15.05, 0.7);
      tl.fromTo("#bar-10", { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "power3.out" }, 15.38);
      tl.to("#w-10", { opacity: 0.75, duration: 0.2 }, 15.45);
      hide(["#w-10", "#bar-10"], 16.9);
      tl.fromTo("#w-sub21", { opacity: 0, scale: 0.2, rotation: -10 }, { opacity: 1, scale: 1, rotation: -4, duration: 0.35, ease: "back.out(2.5)" }, 16.9);
      out("#w-sub21", 17.55);

      // BASTIDORES em máquina de escrever
      const bast = "BASTIDORES";
      document.getElementById("w-bast").innerHTML = bast.split("").map((c, i) => `<span class="l" id="ba${i}" style="opacity:0">${c}</span>`).join("") + '<span class="l" id="bacur" style="color:#ffd318">_</span>';
      tl.set("#w-bast", { opacity: 1 }, 18.33);
      bast.split("").forEach((c, i) => tl.set(`#ba${i}`, { opacity: 1 }, 18.33 + i * 0.05));
      [0, 1, 2, 3].forEach((k) => tl.set("#bacur", { opacity: k % 2 ? 1 : 0 }, 18.9 + k * 0.25));
      out("#w-bast", 19.75);

      // MINUTAGEM: letras se juntam
      tl.fromTo("#w-minut", { opacity: 0, scaleX: 1.6, filter: "blur(14px)" }, { opacity: 1, scaleX: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, 22.6);
      tl.to("#w-minut", { scale: 1.05, duration: 2.0, ease: "none" }, 23.05);
      out("#w-minut", 25.0);

      // C3: sobe de baixo com faixa amarela
      const C3a = 25.13, C3b = 26.45;
      tl.set("#cw3", { visibility: "visible", yPercent: 100 }, C3a - 0.02);
      tl.to("#cw3", { yPercent: 0, duration: 0.35, ease: "power3.out" }, C3a - 0.02);
      tl.fromTo("#edge3", { y: 0 }, { y: -1946, duration: 0.35, ease: "power3.out" }, C3a - 0.02);
      tl.fromTo("#c3a", { rotation: -3, scale: 0.94 }, { rotation: 1.5, scale: 1.02, duration: C3b - C3a, ease: "sine.out" }, C3a);
      tl.fromTo("#cap3", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2.5)" }, 25.42);
      tl.to("#cw3", { yPercent: -100, duration: 0.28, ease: "power3.in" }, C3b - 0.2);
      tl.set("#cw3", { visibility: "hidden" }, C3b + 0.1);

      // APROVOU: carimbo
      tl.fromTo("#w-aprovou", { opacity: 0, scale: 2.2, rotation: -16 }, { opacity: 1, scale: 1, rotation: -6, duration: 0.2, ease: "power4.in" }, 27.85);
      shake(28.05, 1.1); flash(28.03, 0.3);
      out("#w-aprovou", 29.6);

      // Cartão: nova regra
      tl.fromTo("#regra", { opacity: 0, x: 160 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 31.45);
      tl.to("#regra", { y: -16, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: 1 }, 31.9);
<<<<<<< Updated upstream
=======
      tl.fromTo("#regra-sea", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2.5)" }, 32.0);
>>>>>>> Stashed changes
      tl.to("#regra", { opacity: 0, x: 160, duration: 0.25, ease: "power3.in" }, 34.7);

      // 3.000 MINUTOS (contador) → SUB-23
      const m3 = { v: 0 };
      tl.fromTo("#w-3000", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, 35.85);
      tl.to(m3, { v: 3000, duration: 0.5, ease: "power2.out", onUpdate: () => { document.getElementById("n3000").textContent = Math.round(m3.v / 10) * 10 >= 1000 ? (Math.round(m3.v / 10) * 10).toLocaleString("pt-BR") : Math.round(m3.v / 10) * 10; } }, 35.89);
      shake(35.9, 0.6);
      tl.fromTo("#w-min", { opacity: 0, scaleX: 1.5 }, { opacity: 1, scaleX: 1, duration: 0.4, ease: "expo.out" }, 36.36);
      hide(["#w-3000", "#w-min"], 38.05);
      tl.fromTo("#w-sub23", { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }, 38.05);
      out("#w-sub23", 39.9);

      // C4: fatias alternadas + cartão
      const C4a = 42.6, C4b = 45.55;
      tl.set("#cw4", { visibility: "visible", background: "transparent" }, C4a);
      ["#sl0", "#sl1", "#sl2", "#sl3"].forEach((s, i) => tl.fromTo(s, { xPercent: i % 2 ? 100 : -100 }, { xPercent: 0, duration: 0.32, ease: "power3.out" }, C4a + i * 0.04));
      tl.fromTo("#c4a", { opacity: 0, scale: 0.85, rotationY: 25 }, { opacity: 1, scale: 1, rotationY: -4, duration: 0.5, ease: "power3.out" }, C4a + 0.12);
      tl.to("#c4a", { rotationY: 4, y: -20, duration: C4b - C4a - 0.6, ease: "sine.inOut" }, C4a + 0.62);
      tl.fromTo("#cap4a", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, 42.85);
      tl.fromTo("#cap4b", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)" }, 44.98);
      tl.to("#cw4", { clipPath: "inset(0 0 0 100%)", duration: 0.28, ease: "power3.in" }, C4b - 0.15);
      tl.set("#cw4", { visibility: "hidden" }, C4b + 0.15);

      // Motivos para ficar
      tl.fromTo("#mot-hd", { opacity: 0, x: -80 }, { opacity: 1, x: 0, duration: 0.35, ease: "expo.out" }, 47.68);
      [["#c1", 50.42], ["#c2", 51.56], ["#c3", 53.1], ["#c4", 54.81]].forEach(([s, t]) =>
        tl.fromTo(s, { opacity: 0, x: -90, scale: 0.9 }, { opacity: 1, x: 0, scale: 1, duration: 0.32, ease: "back.out(1.8)" }, t));
      tl.to("#motivos", { opacity: 0, x: -200, duration: 0.3, ease: "power3.in" }, 55.3);

      // TETO cai do alto (linha do teto) + SALARIAL
      tl.fromTo("#bar-teto", { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "expo.out" }, 57.68);
      tl.fromTo("#w-teto", { opacity: 0, y: -200 }, { opacity: 1, y: 0, duration: 0.25, ease: "bounce.out" }, 57.72);
      shake(57.85, 0.9);
      tl.fromTo("#w-sal", { opacity: 0, x: 120 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }, 58.08);
      hide(["#w-teto", "#w-sal", "#bar-teto"], 59.42);
      tl.set("#w-subs", { opacity: 1 }, 59.42);
      [["#s23", 59.42], ["#s21", 60.2], ["#s18", 60.8]].forEach(([s, t]) =>
        tl.fromTo(s, { opacity: 0, scale: 0.2, rotation: -12 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "back.out(2.5)" }, t));
      out("#w-subs", 61.3);
<<<<<<< Updated upstream
=======
      tl.fromTo("#tetoc", { opacity: 0, x: 160 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 58.3);
      tl.to("#tetoc", { y: -14, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 1 }, 58.75);
      tl.to("#tetoc", { opacity: 0, x: 160, duration: 0.25, ease: "power3.in" }, 61.15);
>>>>>>> Stashed changes

      // FORTUNAS: letras caem uma a uma
      const fort = "FORTUNAS";
      document.getElementById("w-fort").innerHTML = fort.split("").map((c, i) => `<span class="l" id="fo${i}">${c}</span>`).join("");
      tl.set("#w-fort", { opacity: 1 }, 63.6);
      fort.split("").forEach((c, i) => tl.fromTo(`#fo${i}`, { opacity: 0, y: -300, rotation: i % 2 ? 14 : -14 }, { opacity: 1, y: 0, rotation: 0, duration: 0.35, ease: "bounce.out" }, 63.6 + i * 0.04));
      out("#w-fort", 64.8);

      // MUDA → COMPLETAMENTE (glitch)
      const glitch = (sel, t) => {
        tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.01 }, t);
        tl.fromTo(sel, { x: -30, skewX: -12, textShadow: "-14px 0 #ff2a2a, 14px 0 #00e5ff" },
          { keyframes: { x: [-30, 22, -10, 6, 0], skewX: [-12, 8, -4, 0, 0] }, textShadow: "0px 0 rgba(0,0,0,0), 0px 0 rgba(0,0,0,0)", duration: 0.25, ease: "none", immediateRender: false }, t);
      };
      glitch("#w-muda", 70.68); hide("#w-muda", 70.95);
      glitch("#w-compl", 70.95);
      tl.to("#w-compl", { scale: 1.06, duration: 2.0, ease: "none" }, 71.2);
      out("#w-compl", 73.0);

      // C5: cartão vira (3D) sobre o fundo da liga
<<<<<<< Updated upstream
      const C5a = 73.2, C5b = 75.7;
=======
      const C5a = 73.2, C5b = 77.9;
>>>>>>> Stashed changes
      tl.set("#cw5", { visibility: "visible", clipPath: "inset(0 100% 0 0)" }, C5a - 0.05);
      tl.to("#cw5", { clipPath: "inset(0 0% 0 0)", duration: 0.35, ease: "power3.inOut" }, C5a - 0.05);
      tl.fromTo("#edge5", { x: 0 }, { x: 1106, duration: 0.35, ease: "power3.inOut" }, C5a - 0.05);
      tl.fromTo("#c5a", { rotationY: -90, scale: 0.8 }, { rotationY: 0, scale: 1, duration: 0.6, ease: "back.out(1.4)" }, C5a + 0.05);
      tl.to("#c5a", { rotationY: 6, rotationX: 4, y: -18, duration: C5b - C5a - 0.7, ease: "sine.inOut" }, C5a + 0.65);
<<<<<<< Updated upstream
      tl.fromTo("#cap5", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 74.55);
=======
      tl.fromTo("#cap5", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 73.6);
      tl.fromTo("#tl1", { opacity: 0, x: -200 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 74.0);
      tl.fromTo("#tl2", { opacity: 0, x: 200 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 74.75);
>>>>>>> Stashed changes
      tl.to("#cw5", { clipPath: "inset(0 0 0 100%)", duration: 0.28, ease: "power3.in" }, C5b - 0.2);
      tl.set("#cw5", { visibility: "hidden" }, C5b + 0.1);

      // SELEÇÃO: contorno que se preenche
      tl.fromTo("#w-sel", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.25, ease: "power3.out" }, 80.84);
      tl.set("#w-sel-fill", { opacity: 1 }, 80.84);
      tl.fromTo("#w-sel-fill", { clipPath: "inset(0 100% 0 0)", scale: 0.9 }, { clipPath: "inset(0 0% 0 0)", scale: 1, duration: 0.7, ease: "power2.inOut" }, 80.9);
      hide(["#w-sel", "#w-sel-fill"], 82.6);

      // Final: COPA → 2034 (fica até o fim)
      tl.fromTo("#w-copa", { opacity: 0, y: 60, scaleX: 1.6 }, { opacity: 1, y: 0, scaleX: 1, duration: 0.4, ease: "expo.out" }, 83.42);
      shake(83.5, 0.6);
      tl.fromTo("#w-2034", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.out" }, 85.84);
      shake(85.9, 1.2); flash(85.88, 0.5);
      tl.to("#w-2034", { scale: 1.04, duration: 0.5, ease: "none" }, 86.06);

      // Recorte só nas janelas dos ganchos (fora delas, nada na frente)
      tl.set(".cutv", { opacity: 1 }, 0);
      tl.set("#root", {}, {{DUR}});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
