// EDITA AÍ: a mesa em 3 passos (Importar, Editar, Exportar) por cima do código do Editor GOAT. Só muda de lugar o que o index.html
// já tem (os ids continuam os mesmos) e explica cada controle na barra de baixo. Carrega antes do app.js; a segunda parte roda no fim.
try { localStorage.setItem("goatTL2", "1"); } catch { /* sem armazenamento: abre a linha do tempo simples */ }
const EA = { passo: 1, aba: "pedido" };
(() => {
  const q = (s) => document.querySelector(s), el = (h) => { const t = document.createElement("template"); t.innerHTML = h.trim(); return t.content.firstChild; };
  const ic = (d) => `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="${d}"/></svg>`;
  document.querySelectorAll("[data-slot]").forEach((s) => delete s.dataset.slot); // as peças ficam na mesa; quem põe no lugar é lugar()

  // cabeçalho: início, os 3 passos, meus vídeos
  const ped = q('.abas [data-vista=pedidos]'), ini = q('.abas [data-vista=inicio]'), nav = q(".abas");
  ped.querySelector(".abT").textContent = "Meus vídeos"; nav.replaceChildren(ini,
    el(`<ol class="passos3" aria-label="Passos do vídeo">${["Importar", "Editar", "Exportar"].map((n, i) => `<li><button type="button" data-passo="${i + 1}"><b>${i + 1}</b>${n}</button></li>`).join("")}</ol>`), ped);

  const mesa = q("#vRapida"); mesa.className = "view mesa"; mesa.removeAttribute("aria-label");
  q("#vMonta").replaceChildren(); // a montagem é a própria mesa
  const palco = q("#palco"), insp = q("#vRapida .insp"), tabs = q("#vRapida .tabs"), tl = q("#tl");
  // 1. Projeto: grande no passo 1, lista ao lado no passo 2
  const proj = el(`<section class="pn proj" aria-label="Projeto"><h2 class="pnT"><span>Projeto</span></h2><div class="pnC">
    <div class="impA"><h1 class="so1">Que vídeo você vai editar?</h1>
      <label class="solta so1" id="solta">${ic("M10 13V3M6 7l4-4 4 4M3 13v4h14v-4")}<b>Arraste os vídeos para cá</b><span>ou clique para escolher do aparelho. Pode ser mais de um.</span><input type="file" id="impFile" multiple accept="video/*"></label>
      <div id="impBruto"></div><p class="nota so1">Arquivo de até 50 MB sobe sozinho. Maior que isso, coloque no Google Drive, deixe como “qualquer pessoa com o link” e cole o link aqui.</p>
      <div class="soC" id="impApoio"><h3>Fotos, logos e outros materiais</h3></div></div>
    <div class="impB so1">
      <h3>Quem edita?</h3><div class="quem" role="group" aria-label="Quem edita">
        <button type="button" data-quem="rapida"><b>Eu mesmo</b><span>Corto, ponho texto e legenda. Fica pronto em minutos.</span></button>
        <button type="button" data-quem="completa"><b>O Claude, para mim</b><span>Eu conto o que quero e ele edita. Leva de 20 a 40 minutos.</span></button></div>
      <h3>Nome do vídeo</h3><div id="impTit"></div><h3>Onde vai postar?</h3><div id="impFmt"></div>
      <button type="button" class="go" data-passo="2">Continuar para a edição</button></div></div></section>`);
  if (matchMedia("(pointer:coarse)").matches) { proj.querySelector(".solta b").textContent = "Escolher vídeos"; proj.querySelector(".solta span").textContent = "Toque para abrir a galeria. Pode ser mais de um."; }
  q("#pCamadas .nota").textContent = "O texto entra no ponto da agulha, a linha branca. Arraste na prévia para mudar de lugar e, na linha do tempo, puxe as pontas para durar mais ou menos.";
  // 2. Programa: a prévia com os botões de tocar embaixo
  const prog = el(`<section class="pn prog" aria-label="Prévia"><h2 class="pnT"><span id="progT">Programa</span></h2></section>`);
  const TR = [["ini", "Ir para o começo", "M5 4v12M16 4l-8 6 8 6z"], ["ant", "Voltar um quadro", "M13 4l-7 6 7 6z"], ["play", "Tocar ou pausar (espaço)", "M6 3l10 7-10 7z"], ["prox", "Avançar um quadro", "M7 4l7 6-7 6z"], ["fim", "Ir para o fim", "M15 4v12M4 4l8 6-8 6z"]];
  const tr = el(`<div class="transp"><div class="tBts">${TR.map(([k, n, d]) => `<button type="button" data-tr="${k}" title="${n}" aria-label="${n}">${ic(d)}</button>`).join("")}</div><span class="tFmt" id="tFmt"></span></div>`);
  tr.prepend(q("#stageTc")); prog.append(palco, tr);
  // 3. Ajustes: abas com nome em linguagem comum
  const ctl = el(`<section class="pn ctl" aria-label="Ajustes"><h2 class="pnT"><span>Ajustes</span></h2></section>`);
  const NOMES = { camadas: "Textos e fotos", legenda: "Legenda", tarja: "Tarja", mosca: "Logo", video: "Tamanho", quadro: "Seguir a cena", ajuste: "Anotar" };
  for (const [k, n] of Object.entries(NOMES)) { const b = tabs.querySelector(`[data-tab=${k}]`); b.querySelector("span").textContent = n; tabs.append(b); }
  tabs.querySelector("[data-tab=textos]").hidden = true; // o texto da tarja fica junto da tarja
  tabs.querySelector("[data-tab=video] svg").innerHTML = '<path d="M3 8V3h5M17 12v5h-5M3 3l6 6M17 17l-6-6"/>';
  insp.querySelector("[data-pan=textos]").querySelectorAll(".lbl").forEach((x, i) => (x.textContent = ["Frase", "Linha de baixo"][i]));
  insp.querySelector("#fotoMsg").after(insp.querySelector("[data-pan=textos]")); // primeiro a frase, depois posição e tempo
  mesa.dataset.tab = "camadas"; tabs.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("on", b.dataset.tab === "camadas"));
  const IC = { pedido: "M4 3h12v14H4zM7 7h6M7 10h6M7 13h3", estilo: "M3 3h6v6H3zM11 3h6v6h-6zM3 11h6v6H3zM11 11h6v6h-6z", som: "M8 15V4l8-1v10M8 15a2 2 0 11-4 0 2 2 0 014 0zM16 13a2 2 0 11-4 0 2 2 0 014 0z", textos: "M4 5h12M10 5v11", logo: "M10 3l2 4.5 5 .5-3.8 3.3 1.2 4.9L10 13.6 5.6 16.2l1.2-4.9L3 8l5-.5z" };
  const abasC = el(`<nav class="tabsC rail soC" aria-label="Partes do pedido">${[["pedido", "O que fazer"], ["estilo", "Estilo"], ["som", "Som e voz"], ["textos", "Textos e fotos"], ["logo", "Logo"]].map(([k, n]) => `<button type="button" data-ctab="${k}">${ic(IC[k])}<span>${n}</span></button>`).join("")}</nav>`);
  const cp = el(`<div class="cpans soC"><div data-cpan="pedido"><h3>Conte como você quer o vídeo</h3><div class="grp"></div></div><div data-cpan="estilo"><h3>Parecido com o quê?</h3><p class="nota">Escolha uma referência e o Claude copia o jeito dela: letras, ritmo e transições.</p></div><div data-cpan="som"><h3>Som e voz</h3><div class="grp"></div></div><div data-cpan="textos"></div><div data-cpan="logo"><h3>Logo no canto do vídeo</h3></div></div>`);
  const dentro = (id) => q(id) || cp.querySelector(id), cel = (id) => dentro(id).closest(".cell"), [g1, g2] = cp.querySelectorAll(".grp"); g1.append(cel("#briefing"), cel("#roteiro")); g2.append(cel("#narra"), q("#narraN"), cel("#trilha"), cel("#trilhaObs"));
  cel("#briefing").querySelector(".k").textContent = "O que o vídeo precisa ter"; dentro("#briefing").placeholder = "Ex.: um vídeo de 30 segundos da viagem, animado, começando pela praia. Mostrar o nome dos lugares."; cel("#roteiro").querySelector(".k").innerHTML = "Texto falado <i>· opcional</i>"; dentro("#roteiro").placeholder = "Se alguém fala no vídeo, cole aqui o texto.";
  q("#refDrop").open = true; cp.querySelector("[data-cpan=estilo]").append(q("#refDrop").closest(".grp"));
  proj.querySelector("#impApoio").append(q("#apoioDrop"));
  ctl.append(tabs, abasC, insp, cp);
  // 4. Exportar
  const exp = el(`<section class="pn exp so3" aria-label="Exportar"><h2 class="pnT"><span>Exportar</span></h2><div class="pnC"><h1>Tudo certo?</h1><p class="sub" id="expSub"></p><h3>Nome do vídeo</h3><div id="expTit"></div><div class="soN" id="expVersB"><h3>Legenda</h3><div class="grp" id="expVers"></div></div><div id="expOrdem"></div></div></section>`);
  const ajuda = el('<footer class="ajuda"><span id="ajudaT" aria-live="off"></span><span class="ajK"><kbd>Espaço</kbd> tocar <kbd>C</kbd> tesoura <kbd>Delete</kbd> apagar <kbd>Ctrl Z</kbd> desfazer</span></footer>');
  mesa.replaceChildren(proj, prog, ctl, exp, tl, ajuda);
  q("#brutoFile").parentNode.firstChild.textContent = "+ Vídeo";
  q("#pFmt").querySelectorAll("label:has([name=fmt])").forEach((l) => { const v = l.querySelector("input").value, n = { "9:16": "Reels, TikTok, Shorts", "4:5": "Feed do Instagram", "1:1": "Quadrado", "16:9": "YouTube e TV" }[v]; l.lastChild.remove(); l.append(el(`<i data-f="${v}"></i>`), el(`<span><b>${n}</b><small>${{ "9:16": "em pé", "4:5": "em pé, mais curto", "1:1": "mesma largura e altura", "16:9": "deitado" }[v]}</small></span>`)); });
  const pv = q("#pVers").querySelectorAll(".cell"); pv[0].firstChild.textContent = "Com legenda automática"; pv[1].firstChild.textContent = "Também quero uma cópia sem legenda";

  // início: quatro caminhos, cada um com um desenho do que acontece
  const V = q("#vInicio"), DES = {
    rapida: ["Editar um vídeo", "Corte, junte, ponha texto e legenda. A ajuda aparece na tela.", '<path class="ch" d="M4 22h34v20H4zM72 22h44v20H72z"/><path d="M42 22h26v20H42z"/><path class="ch" d="M36 8h8v6l-4 4-4-4z"/><path d="M40 16v38"/>'],
    completa: ["Pedir pronto ao Claude", "Conte como quer o vídeo e receba editado. Leva de 20 a 40 minutos.", '<path d="M4 14h40M4 24h32M4 34h38M4 44h20M54 29h14M63 24l5 5-5 5"/><path class="ch" d="M80 8h28v44H80z"/><path class="fu" d="M90 23l10 7-10 7z"/>'],
    lance: ["Explicar um lance", "Marque jogadores e jogadas em um vídeo de futebol.", '<path d="M4 8h112v44H4zM60 8v44M4 20h14v20H4M116 20h-14v20h14"/><path d="M34 40a9 4 0 1018 0 9 4 0 10-18 0M52 36c8-14 20-18 34-16M80 15l7 5-6 6"/>'],
    estilos: ["Começar por um estilo", "Escolha uma referência e o Claude faz parecido.", '<path d="M6 8h22v44H6zM64 8h22v44H64zM93 8h22v44H93z"/><path class="ch" d="M35 8h22v44H35z"/>'],
  };
  for (const [k, [t, d, s]] of Object.entries(DES)) { const b = k === "estilos" ? q("#iniEstilos") : V.querySelector(`.iniVai[data-vista=${k}]`); b.classList.remove("on"); b.innerHTML = `<svg viewBox="0 0 120 60" aria-hidden="true">${s}</svg><span><b>${t}</b><small>${d}</small></span>`; }
  q("#iniOla").after(el('<p class="iniQ">O que você quer fazer?</p>'));

  document.addEventListener("DOMContentLoaded", () => {
    // ---------- passos ----------
    const v0 = vista, etapa = (n) => { EA.passo = n; vista(); };
    const mesaNoAr = () => ["rapida", "completa"].includes(document.body.dataset.v);
    const poe = (id, onde) => { const p = $(id), d = typeof onde === "string" ? $(onde) : onde; if (p.parentNode !== d) d.append(p); };
    function lugar() {
      const B = document.body, eu = rapida(), P = EA.passo, reabriu = !!(S.reedita || S.ajusta); B.dataset.etapa = mesaNoAr() ? P : ""; B.dataset.reabriu = reabriu ? 1 : "";
      document.querySelectorAll(".passos3 [data-passo]").forEach((b) => { const n = +b.dataset.passo; b.toggleAttribute("aria-current", mesaNoAr() && n === P); b.disabled = reabriu && n === 1; });
      if (!mesaNoAr()) return;
      poe("#pBruto", "#impBruto"); poe("#pFmt", "#impFmt"); poe("#pTitulo", P === 3 ? "#expTit" : "#impTit"); poe("#ordem", "#expOrdem");
      poe("#pVers", P === 3 || !eu ? "#expVers" : mesa.querySelector("[data-pan=legenda] .grp")); $("#expVersB").hidden = reabriu;
      poe("#pCamadas", eu ? mesa.querySelector("[data-pan=camadas]") : cp.querySelector("[data-cpan=textos]"));
      poe("#pMosca", eu ? mesa.querySelector("[data-pan=mosca] .grp") : cp.querySelector("[data-cpan=logo]"));
      P === 3 ? $("#ordem").append($("#goMsg")) : (P === 1 ? proj.querySelector(".impB") : ajuda).append($("#goMsg"));
      proj.querySelectorAll("[data-quem]").forEach((b) => b.setAttribute("aria-pressed", (b.dataset.quem === "rapida") === eu));
      abasC.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.ctab === EA.aba)); cp.dataset.aba = EA.aba;
      if (!reabriu) $("#go").textContent = eu ? "Exportar vídeo" : "Enviar para o Claude editar";
      $("#expSub").textContent = reabriu ? "O vídeo é refeito com o que você mudou. A versão nova aparece em Meus vídeos." : eu ? "Fica pronto em alguns minutos. Você acompanha e baixa em Meus vídeos." : "O Claude leva de 20 a 40 minutos. Você acompanha e baixa em Meus vídeos.";
      $("#progT").textContent = $("#titulo").value.trim() || "Prévia"; $("#tFmt").textContent = fmt();
      dica(); TL.G.linha2?.(); if (eu) ED.desenhar(); CM.desenhar();
    }
    vista = (v) => { if (v === "monta") v = "completa"; if ((S.reedita || S.ajusta) && EA.passo === 1) EA.passo = 2; if (!S.reedita && !S.ajusta && !TL.total() && EA.passo === 2 && rapida() && !S.bruto.length && v === "rapida") EA.passo = 1; v0(v); lugar(); };
    nav.addEventListener("click", (e) => { const b = e.target.closest("[data-passo]"); if (b) ir(+b.dataset.passo); });
    mesa.addEventListener("click", (e) => {
      const p = e.target.closest("[data-passo]"), m = e.target.closest("[data-quem]"), c = e.target.closest("[data-ctab]"), t = e.target.closest("[data-tr]");
      if (p) ir(+p.dataset.passo); else if (m) vista(m.dataset.quem);
      else if (c) { EA.aba = c.dataset.ctab; lugar(); } else if (t && !t.closest("#t2")) ({ ini: () => TL.ir(0), ant: () => TL.ir(TL.agora() - 1 / 30), play: () => $("#tlPlay").click(), prox: () => TL.ir(TL.agora() + 1 / 30), fim: () => TL.ir(TL.total() - 0.04) })[t.dataset.tr]();
      if (t) t.blur();
    });
    const fala = (t) => { const m = $("#goMsg"); m.className = "msg err"; m.textContent = t; };
    function ir(n) {
      if (!mesaNoAr()) { v0(); } // volta para o vídeo que estava aberto
      if (n > 1 && rapida() && !S.bruto.length && !S.reedita && !S.ajusta) { etapa(1); return fala("Escolha um vídeo para continuar."); }
      if ($("#goMsg").classList.contains("err")) $("#goMsg").textContent = "";
      etapa(n);
    }
    // o que falta antes de exportar: leva a pessoa até o lugar certo, em vez de só reclamar
    $("#go").addEventListener("click", (e) => {
      if (S.ajusta || S.reedita) return;
      const falta = !$("#titulo").value.trim() ? [3, null, "Dê um nome ao vídeo.", "#titulo"] : rapida() && !S.bruto.length ? [1, null, "Escolha um vídeo para continuar."]
        : rapida() && !ED.semTarja() && !$("#tx0").value.trim() ? [2, "tarja", "Escreva a frase da tarja, ou escolha “Sem tarja”.", "#tx0"] : rapida() && ED.dividida() && !ED.temFoto() ? [2, "tarja", "Envie a foto da parte de baixo da tela dividida."]
        : !rapida() && !$("#briefing").value.trim() && !$("#roteiro").value.trim() ? [2, "pedido", "Conte ao Claude como você quer o vídeo.", "#briefing"] : moscaSel() === "propria" && !S.mosca?.path ? [2, rapida() ? "mosca" : "logo", "Envie o arquivo do logo, ou escolha “Sem logo”."] : null;
      if (!falta) return;
      e.stopImmediatePropagation(); e.preventDefault();
      const [p, aba, texto, foco] = falta; if (aba) rapida() ? tabs.querySelector(`[data-tab=${aba}]`).click() : (EA.aba = aba); etapa(p); fala(texto); if (foco) $(foco).focus();
    }, true);
    // pedido enviado: mostra ele em Meus vídeos
    const a0 = api; api = async (acao, d) => { const r = await a0(acao, d); if (acao === "criarPedido" && r.disparado) { S.aberto.add(r.id); setTimeout(() => { EA.passo = 1; vista("pedidos"); }, 1500); } return r; };

    // ---------- importar ----------
    const solta = $("#solta"), entra = (fs) => { if (fs.length) addBruto(fs); };
    $("#impFile").onchange = (e) => { entra([...e.target.files]); e.target.value = ""; };
    solta.addEventListener("dragover", (e) => { e.preventDefault(); solta.classList.add("on"); }); solta.addEventListener("dragleave", () => solta.classList.remove("on"));
    solta.addEventListener("drop", (e) => { e.preventDefault(); solta.classList.remove("on"); entra([...e.dataTransfer.files]); });
    const ad = TL.adicionar; TL.adicionar = (src, info = {}) => { // nome do vídeo sai do nome do arquivo; nome de câmera vira a data
      const t = $("#titulo"), n = (info.nome || "").replace(/\.\w{2,4}$/, "").replace(/[_-]+/g, " ").trim();
      if (!t.value.trim() && n && !/^https?:/.test(n)) { t.value = /[a-zà-ú]{4}/i.test(n.replace(/^(img|vid|mvi|dsc|pxl|whatsapp video)\b.*/i, "")) ? n.slice(0, 80) : "Vídeo de " + new Date().toLocaleDateString("pt-BR"); renderSum(); }
      return ad(src, info);
    };
    $("#titulo").addEventListener("input", () => ($("#progT").textContent = $("#titulo").value.trim() || "Prévia"));
    document.querySelectorAll("input[name=fmt]").forEach((r) => r.addEventListener("change", () => { $("#tFmt").textContent = fmt(); CM.desenhar(); }));
    for (const s of ["#iniEstilos", "#iniVerEst", "#iniEst"]) $(s).addEventListener("click", (e) => { if (s === "#iniEst" && !e.target.closest("[data-ref]")) return; EA.aba = "estilo"; etapa(2); });

    // ---------- prévia ----------
    const play = tr.querySelector("[data-tr=play] path"), v = $("#pvVid"), pinta = () => play.setAttribute("d", v.paused ? "M6 3l10 7-10 7z" : "M5 3h3.5v14H5zM11.5 3H15v14h-3.5z"); for (const ev of ["play", "pause", "emptied"]) v.addEventListener(ev, pinta);

    // ---------- barra de ajuda: o que faz o controle embaixo do mouse; parado, o que fazer neste passo ----------
    const T2 = { sel: "Selecionar: clique num pedaço para escolher, arraste para mudar de lugar, puxe a ponta para encurtar (V)", trk: "Selecionar tudo daqui para a frente (A)", rol: "Mover o corte entre dois pedaços sem mudar a duração do vídeo (N)", vel: "Câmera lenta ou rápida: puxe a ponta do pedaço (R)", lam: "Tesoura: clique no vídeo onde quer cortar (C)", esc: "Trocar o trecho que aparece no pedaço, sem mudar o tamanho dele (Y)", txt: "Escrever: clique no ponto da linha do tempo onde o texto deve entrar (T)" };
    document.querySelectorAll("#t2 .t2F [data-f]").forEach((b) => (b.title = T2[b.dataset.f]));
    const EXP = { "Dividir no cursor (Ctrl K)": "Dividir: corta o vídeo no ponto da agulha, a linha branca (Ctrl K)", "Tirar antes do cursor (Q)": "Tirar o começo do pedaço, até a agulha (Q)", "Tirar depois do cursor (W)": "Tirar o resto do pedaço, depois da agulha (W)", "Copiar (Ctrl C)": "Copiar o pedaço escolhido (Ctrl C)", "Colar no cursor (Ctrl V)": "Colar no ponto da agulha (Ctrl V)", "Apagar e fechar o espaço (Delete)": "Apagar o pedaço escolhido; o que vem depois encosta (Delete)" };
    document.querySelectorAll("#t2 [data-a]").forEach((b) => (b.title = EXP[b.title] || b.title));
    $("#t2Ima").title = "Ímã: os pedaços grudam nos cortes ao arrastar (S)"; $("#t2Mar").title = "Marcar este ponto para achar depois (M)";
    const ABA = { camadas: "Escreva um texto ou ponha uma foto por cima do vídeo. Arraste na prévia para mudar de lugar.", legenda: "A legenda sai da fala, sozinha. Aqui você escolhe o tamanho, a cor e a altura.", tarja: "Uma faixa com frase na parte de baixo do vídeo.", mosca: "Seu logo no canto, o vídeo inteiro.", video: "Aproxime ou desloque a imagem dentro do quadro.", quadro: "Vídeo deitado indo para a vertical: escolha o que a câmera segue.", ajuste: "Pare no ponto certo, escreva o que mudar e toque em Anotar." };
    tabs.querySelectorAll("[data-tab]").forEach((b) => (b.title = ABA[b.dataset.tab] || "")); const barra = $("#ajudaT");
    function dica(t) { barra.textContent = t || (S.ajusta ? "Pare no ponto certo, escreva a mudança em Anotar e depois vá em Exportar." : { 1: "Passo 1 de 3. Escolha os vídeos e onde vai postar.", 2: rapida() ? "Passo 2 de 3. Clique num pedaço para escolher, arraste para mudar de lugar, puxe a ponta para encurtar." : "Passo 2 de 3. Conte o que você quer. Os cortes na linha do tempo são opcionais: o Claude parte deles.", 3: "Passo 3 de 3. Confira o nome e exporte." }[EA.passo]); }
    mesa.addEventListener("pointerover", (e) => { const c = e.target.closest("[title]"); dica(c && !c.closest(".t2L") ? c.title : ""); }); mesa.addEventListener("pointerleave", () => dica());
    mesa.addEventListener("focusin", (e) => dica(e.target.closest("[title]")?.title));
    mesa.addEventListener("pointerdown", (e) => mesa.querySelectorAll(".pn,.tl").forEach((x) => x.classList.toggle("ativo", x.contains(e.target))));
    if (mesaNoAr()) vista(); else lugar();
  });
})();
