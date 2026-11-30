#!/usr/bin/env python3
"""Monta as artes do Canal GOAT pelo gerador Artes GOAT (skill artes-goat).

O gerador é a página em kit/artes-goat/ (cópia fiel do artefato Artes GOAT). Este script
abre a página no Chrome sem tela, preenche o modelo com os dados do spec, envia as imagens
pelos mesmos campos que uma pessoa usaria e salva o arquivo final que o gerador exporta.
Nenhuma arte é desenhada aqui: quem desenha é o gerador.

    python3 kit/render_goat.py spec.json saida.png
    python3 kit/render_goat.py --modelos          (lista os modelos e os campos de cada um)

Spec:
{
  "gerador": "artes-goat",
  "modelo": "anuncio",              um dos modelos do gerador
  "formato": "feed",                "feed" (1080x1350) ou "story" (1080x1920), nos modelos que têm os dois
  "campos": { ... },                 os campos do modelo, com os mesmos nomes do gerador (--modelos mostra)
  "imagens": { "foto": "fotos/<pasta>/1.jpg", "e1": "fotos/<pasta>/2.png" },
  "foto_pos": {"zoom": 100, "fx": 0.5, "fy": 0.2},   enquadramento da foto geral (opcional)
  "pagina": 0                        carrossel e stories: qual slide/story sai neste arquivo
}

Nomes de imagem aceitos em "imagens":
  foto                       foto ou fundo geral do modelo
  escudo-casa, escudo-fora   placar
  item0, item1…              agenda: foto de cada item
  slide0, slide1…            carrossel: foto de cada slide · tex-amarela, tex-preta
  attr0…, topo, figura       jogador perfeito
  circulo                    citação · f1, f2: citação dupla
  e0, e1…                    próximos jogos: escudo de cada adversário
  pool                       últimos resultados: lista de escudos, na ordem (os jogos apontam pelo índice)
  qualquer outro nome        o "slot" do modelo no gerador (ex.: e1, e2, j1, comp, capa, f0, a0, b0)
Foto da equipe: "equipe:Nome como no rodízio".
"""
import base64, json, os, re, shutil, sys, tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent
GERADOR = KIT / "artes-goat"
GANCHO = ("window.__GOAT={S:S,GEN:GEN,MODELOS:MODELOS,SEM_FORMATO:SEM_FORMATO,padrao:padrao,novoItem:novoItem,novoSlide:novoSlide,"
          "mudou:mudou,slidePng:slidePng,largura:largura,altura:altura,versao:function(){return versao;},"
          "aviso:function(){return $('aviso').textContent;},"
          "telas:function(){opcoesEscudo();renderAgenda();renderCarrossel();renderPerfeito();renderProximos();"
          "Object.keys(GEN).forEach(function(m){GEN[m].render();});refletir();}};\n")
FIM = "})();\n</script>"
PAGINADOS = {"carrossel", "stories"}
APOSTAS = re.compile(r"(?<![a-zà-ú])(odds?|apostas?|bet(s|ano|365|fair|way|nacional)?|casa de apostas?)(?![a-zà-ú])", re.I)

# aplica os campos do spec sobre o estado do gerador. Listas substituem as do modelo, item a item sobre o molde.
JS_APLICAR = """
([modelo, formato, campos, fotoPos]) => {
  const G = window.__GOAT, S = G.S;
  const junta = (base, novo) => {
    for (const k of Object.keys(novo)) {
      const b = base[k], n = novo[k];
      if (Array.isArray(n)) {
        const molde = Array.isArray(b) && b.length ? b[0] : null;
        base[k] = n.map((x, i) => {
          if (x && typeof x === "object" && !Array.isArray(x)) {
            const ini = Array.isArray(b) && b[i] && typeof b[i] === "object" ? b[i] : molde && typeof molde === "object" ? JSON.parse(JSON.stringify(molde)) : {};
            return junta(ini, x);
          }
          return x;
        });
      } else if (n && typeof n === "object") {
        base[k] = junta(b && typeof b === "object" && !Array.isArray(b) ? b : {}, n);
      } else base[k] = n;
    }
    return base;
  };
  S.modelo = modelo;
  if (formato && !G.SEM_FORMATO[modelo]) S.formato = formato;
  S.fmtArq = "png";
  junta(S[modelo], campos || {});
  if (fotoPos) for (const k of ["zoom", "fx", "fy"]) if (typeof fotoPos[k] === "number") S[k] = fotoPos[k];
  G.telas(); G.mudou();
  return G.versao();
}
"""


def _ler_gerador():
    html = (GERADOR / "index.html").read_text(encoding="utf-8")
    i = html.rfind(FIM)
    if i < 0:
        raise SystemExit("kit/artes-goat/index.html mudou de formato: o robô não achou o fim do script do gerador.")
    return html[:i] + GANCHO + html[i:]


def _textos(v, out):
    if isinstance(v, str):
        out.append(v)
    elif isinstance(v, list):
        for x in v:
            _textos(x, out)
    elif isinstance(v, dict):
        for x in v.values():
            _textos(x, out)
    return out


def conferir(spec):
    """Travas fixas: termos proibidos pelo Gestor e nada de aposta na arte."""
    erros = []
    texto = " ".join(_textos(spec.get("campos") or {}, [])).lower()
    f = KIT / "proibidos.txt"
    termos = [l.strip().lower() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if f.exists() else []
    for termo in termos:
        if re.search(r"(?<![a-zà-ú])" + re.escape(termo) + r"(?![a-zà-ú])", texto):
            erros.append(f'termo proibido pelo Gestor: "{termo}"')
    m = APOSTAS.search(texto)
    if m:
        erros.append(f'a arte não leva odds nem casa de apostas: "{m.group(0)}"')
    if re.search(r"(?<![a-zà-ú])o goat(?![a-zà-ú])", texto):
        erros.append('escreva "Canal GOAT", nunca "o GOAT"')
    return erros


def exemplos_mantidos(padrao, campos, pre=""):
    """Textos de exemplo do gerador que o spec não trocou (ex.: 'NOME DO JOGADOR'). Saem como aviso."""
    out = []
    for k, v in (padrao or {}).items():
        if k in ("pos", "atual"):
            continue
        dado = campos.get(k) if isinstance(campos, dict) else None
        if isinstance(v, str):
            ajuste = re.fullmatch(r"#[0-9A-Fa-f]{6}|[a-z0-9-]{0,10}|\d+(-\d+)*", v)
            if dado is None and v.strip() and not ajuste:
                out.append(f"{pre}{k} = {v[:40]!r}")
        elif isinstance(v, dict):
            out += exemplos_mantidos(v, dado or {}, pre + k + ".")
        elif isinstance(v, list) and dado is None and any(isinstance(x, dict) for x in v):
            out.append(f"{pre}{k} = (lista de exemplo inteira)")
    return out


def _arquivo(valor):
    if isinstance(valor, str) and valor.startswith("equipe:"):
        sys.path.insert(0, str(KIT))
        from render import foto_equipe
        return foto_equipe(valor)
    p = Path(valor)
    if not p.exists():
        raise SystemExit(f"imagem não encontrada: {valor}")
    return str(p)


def _entrada(pg, modelo, nome):
    """Acha o campo de arquivo do gerador para um nome de imagem. Devolve o seletor (e posiciona o painel, se preciso)."""
    fixos = {"foto": "#foto", "escudo-casa": "#escudo-casa", "escudo-fora": "#escudo-fora", "tex-amarela": "#tex-amarela",
             "tex-preta": "#tex-preta", "topo": "#pf-topo", "figura": "#pf-fig", "circulo": "#ct-circ", "pool": "#pool"}
    if modelo == "citacao2" and nome in ("f1", "f2"):
        return "#c2-" + nome
    if nome in fixos:
        return fixos[nome]
    m = re.fullmatch(r"(item|slide|attr|e)(\d+)", nome)
    if m and modelo == "agenda" and m.group(1) == "item":
        return f'#itens input[data-foto="{m.group(2)}"]'
    if m and modelo == "proximos" and m.group(1) == "e":
        return f'#px-jogos input[data-px="{m.group(2)}"]'
    if m and modelo == "carrossel" and m.group(1) == "slide":
        pg.evaluate("i => { const G = window.__GOAT; G.S.carrossel.atual = i; G.telas(); }", int(m.group(2)))
        return "#car-foto"
    if m and modelo == "perfeito" and m.group(1) == "attr":
        pg.evaluate("i => { const G = window.__GOAT; G.S.perfeito.atual = i; G.telas(); }", int(m.group(2)))
        return "#pf-foto"
    sel = f"#s-{modelo}-{nome}"
    if pg.locator(sel).count():
        return sel
    # slots que só aparecem no painel do item em edição (ex.: a0, b0 em Jogos da rodada)
    for i in range(12):
        ok = pg.evaluate("([m, i]) => { const G = window.__GOAT; if (typeof G.S[m].atual !== 'number') return false; G.S[m].atual = i; G.telas(); return true; }", [modelo, i])
        if not ok:
            break
        if pg.locator(sel).count():
            return sel
    raise SystemExit(f'o modelo "{modelo}" não tem a imagem "{nome}". Rode --modelos para ver os nomes.')


def _abrir(p):
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    args = ["--no-sandbox", "--allow-file-access-from-files"]
    return p.chromium.launch(executable_path=exe, args=args) if exe else p.chromium.launch(args=args)


def _pagina(b, pasta):
    shutil.copytree(GERADOR, pasta, dirs_exist_ok=True)
    (Path(pasta) / "index.html").write_text(_ler_gerador(), encoding="utf-8")
    pg = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=1)
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.goto(Path(pasta, "index.html").as_uri(), wait_until="load")
    pg.wait_for_function("window.__GOAT && document.fonts.status === 'loaded'", timeout=20000)
    pg.evaluate("document.fonts.ready")
    return pg, erros


def render(spec, out_path):
    from playwright.sync_api import sync_playwright
    modelo = spec.get("modelo")
    campos = spec.get("campos") or {}
    if not os.environ.get("RG_SEM_CONFERENCIA"):
        erros = conferir(spec)
        if erros:
            raise SystemExit("CONFERÊNCIA AUTOMÁTICA REPROVOU A ARTE: " + " | ".join(erros))
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = _abrir(p)
        pg, erros_js = _pagina(b, tmp)
        modelos = pg.evaluate("window.__GOAT.MODELOS")
        if modelo not in modelos:
            raise SystemExit(f"modelo inválido: {modelo}. Use: {', '.join(modelos)}")
        mantidos = exemplos_mantidos(pg.evaluate("m => window.__GOAT.padrao()[m]", modelo), campos)
        if mantidos:
            print("AVISO: campos com o texto de exemplo do gerador (confira se é isso mesmo que vai ao ar): " + "; ".join(mantidos[:25]), file=sys.stderr)
        estado = [modelo, spec.get("formato"), campos, spec.get("foto_pos")]
        pg.evaluate(JS_APLICAR, estado)
        for nome, valor in (spec.get("imagens") or {}).items():
            arquivos = [_arquivo(v) for v in valor] if isinstance(valor, list) else _arquivo(valor)
            sel = _entrada(pg, modelo, nome)
            antes = pg.evaluate("window.__GOAT.versao()")
            pg.set_input_files(sel, arquivos)
            try:
                pg.wait_for_function("v => window.__GOAT.versao() > v", arg=antes, timeout=20000)
            except Exception:
                raise SystemExit(f'o gerador não aceitou a imagem "{nome}": {pg.evaluate("window.__GOAT.aviso()") or "sem resposta"}')
            if isinstance(valor, list):
                pg.wait_for_timeout(400 + 150 * len(valor))
        # os campos entram de novo depois das imagens: enviar uma imagem zera o enquadramento dela
        pg.evaluate(JS_APLICAR, estado)
        pg.wait_for_timeout(120)
        pagina = spec.get("pagina")
        if modelo in PAGINADOS:
            total = pg.evaluate("() => { const S = window.__GOAT.S; return S.modelo === 'stories' ? Number(S.stories.n) + 1 : S.carrossel.slides.length; }")
            pagina = int(pagina or 0)
            if not 0 <= pagina < total:
                raise SystemExit(f"pagina {pagina} não existe: este {modelo} tem {total} (de 0 a {total - 1}).")
        else:
            pagina = None
        dados = pg.evaluate("""async (i) => {
            const u8 = await window.__GOAT.slidePng(i == null ? undefined : i);
            let s = ""; for (let k = 0; k < u8.length; k += 32768) s += String.fromCharCode.apply(null, u8.subarray(k, k + 32768));
            return btoa(s);
        }""", pagina)
        tamanho = pg.evaluate("[window.__GOAT.largura(), window.__GOAT.altura()]")
        b.close()
    if erros_js:
        raise SystemExit("erro dentro do gerador: " + " | ".join(erros_js)[:600])
    Path(out_path).write_bytes(base64.b64decode(dados))
    print(f"{out_path} ({tamanho[0]}x{tamanho[1]})")


def modelos():
    """Lista os modelos do gerador com os campos e os valores de exemplo de cada um."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = _abrir(p)
        pg, _ = _pagina(b, tmp)
        d = pg.evaluate("""() => { const G = window.__GOAT, P = G.padrao(), o = {};
            const nomes = {}; document.querySelectorAll('#modelo option').forEach(x => nomes[x.value] = x.textContent.trim());
            G.MODELOS.forEach(m => { G.S.modelo = m; G.telas();
              const slots = [...document.querySelectorAll('#p-' + m + ' input[type=file], #c-' + m + ' input[type=file]')].map(e => (e.dataset.slot || '').split('|')[1] || e.id);
              o[m] = {nome: nomes[m] || m, formatos: G.SEM_FORMATO[m] ? [G.largura() + 'x' + G.altura()] : ['feed', 'story'], campos: P[m], entradas_de_imagem_no_painel: slots, foto_geral: G.GEN[m] ? !!G.GEN[m].fundo : !['agenda', 'carrossel'].includes(m)}; });
            return o; }""")
        b.close()
    print(json.dumps(d, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--modelos":
        modelos()
    elif len(sys.argv) == 3:
        render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2])
    else:
        raise SystemExit("uso: python3 kit/render_goat.py spec.json saida.png   |   python3 kit/render_goat.py --modelos")
