"""Autoteste do lance_painel.py com o lance de exemplo da skill e um painel de mentira (não toca no Supabase). Uso: python3 teste_lance_painel.py"""
import json, os, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lance_painel as lp

ex = os.path.join(AQUI, "../../.claude/skills/analise-tatica/exemplo/lance-exemplo.mp4"); feito = []
ped = {"titulo": "Teste", "ajustes": [], "bruto": [{"path": "x", "url": "file://" + os.path.abspath(ex)}],
       "lance": {"destacar": "x", "titulo": "Como nasceu", "nomes": "", "formato": "9:16", "rodada": 1, "mudancas": [], "aprovado": None,
                 "momentos": [{"t": 1.7, "texto": "Espaço livre", "pontos": [{"x": .5286, "y": .4417, "lado": "rival"}]}]}}
def post(api, d):
    feito.append(d["acao"])
    if d["acao"] == "w_lance": ped["lance"]["roteiro"] = d["roteiro"]; feito.append(d["resumo"])
    return {"pedido": ped}
lp.post = post; lp.Pedido.sobe = lambda s, arq, nome, tipo: nome if os.path.getsize(arq) > 5000 else sys.exit("vazio")
with tempfile.TemporaryDirectory() as d:
    sys.argv = ["x", "baixar", "--pasta", d, "--pedido", "1", "--token", "t", "--api", "a"]; lp.baixar(); P = lp.Pedido(d)
    lp.previa(P); lp.enviar(P, "")
    assert feito[-2] == "w_lance" and [r["texto"] for r in feito[-1] if "congela" in r.get("detalhe", "")] == ["Espaço livre"], feito
    circ = [e for x in ped["lance"]["roteiro"]["trechos"] for e in x.get("desenhos", []) if e["tipo"] == "circulo"]
    assert circ == [{"tipo": "circulo", "em": [1015, 477], "raio": 46, "lado": "rival"}], circ
    try: lp.montar(P, ""); raise AssertionError("montou sem o ok do dono")
    except SystemExit as e: assert "aprovou" in str(e)
    ped["lance"]["roteiro"]["titulo"] = "Aprovado"; lp.baixar(); assert json.load(open(os.path.join(d, "roteiro.json")))["titulo"] == "Aprovado"  # o aprovado volta igual
print("ok")
