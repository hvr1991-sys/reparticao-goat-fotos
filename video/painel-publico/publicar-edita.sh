#!/bin/bash
# Publica o site do EDITA AÍ (só páginas; a API é a mesma do Editor GOAT, em api/edita.ts, publicada por publicar.sh).
# Endereço: o mesmo de EDITA.site em api/_sb.ts.
set -e
cd "$(dirname "$0")"
T=team_nyqSFo42Go3Eu3QrYnVAhgCC; H="Authorization: Bearer proxy-injected"; API=https://api.vercel.com; NOME=edita-ai-editor
END=$(python3 -c 'import re;print(re.search(r"id: \"edita\".*?site: \"https://([^/\"]+)", open("api/_sb.ts").read(), re.S)[1])')
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; python3 edita/montar.py "$D/site"
curl -s -o /dev/null -X POST "$API/v10/projects?teamId=$T" -H "$H" -H "Content-Type: application/json" -d "{\"name\":\"$NOME\",\"framework\":null}" # já existe: segue
# a Vercel responde quais arquivos ainda não tem: sobem só esses, dois por vez (mandar todos a cada publicação aciona a proteção contra robôs)
id=$(python3 - "$D/site" "$NOME" <<'P'
import sys, os, json, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor as TP
raiz, nome = sys.argv[1:]
api, chave = "https://api.vercel.com", ["-H", "Authorization: Bearer proxy-injected"]; time = "?teamId=team_nyqSFo42Go3Eu3QrYnVAhgCC"
arqs = {}
for d, _, fs in os.walk(raiz):
    for f in fs:
        a = os.path.join(d, f); b = open(a, "rb").read(); arqs[a] = {"file": os.path.relpath(a, raiz), "sha": hashlib.sha1(b).hexdigest(), "size": len(b)}
def sobe(sha):
    a = next(k for k, v in arqs.items() if v["sha"] == sha)
    subprocess.run(["curl", "-sSf", "-o", os.devnull, "-X", "POST", api + "/v2/files" + time, *chave, "-H", "x-vercel-digest: " + sha, "-H", "Content-Type: application/octet-stream", "--data-binary", "@" + a], check=True)
pedido = json.dumps({"name": nome, "project": nome, "target": "production", "files": list(arqs.values()), "projectSettings": {"framework": None}})
for _ in range(2):
    t = subprocess.run(["curl", "-sS", "-X", "POST", api + "/v13/deployments" + time, *chave, "-H", "Content-Type: application/json", "-d", "@-"], input=pedido, capture_output=True, text=True).stdout
    try: r = json.loads(t)
    except ValueError: sys.exit("a Vercel recusou o pedido (proteção contra robôs?): espere uns minutos e publique de novo")
    if "id" in r: print(r["id"]); break
    falta = r.get("error", {}).get("missing") or sys.exit(json.dumps(r)[:400])
    print("faltavam", len(falta), "arquivos", file=sys.stderr); list(TP(2).map(sobe, falta))
else: sys.exit("ainda faltam arquivos na Vercel")
P
)
until st=$(curl -sf "$API/v13/deployments/$id?teamId=$T" -H "$H" | python3 -c 'import json,sys;print(json.load(sys.stdin)["readyState"])'); [ "$st" = READY ] || [ "$st" = ERROR ]; do sleep 3; done
[ "$st" = READY ] || { echo "deploy $id falhou"; exit 1; }
curl -s -X POST "$API/v2/deployments/$id/aliases?teamId=$T" -H "$H" -H "Content-Type: application/json" -d "{\"alias\":\"$END\"}" | grep -q '"uid"' || { echo "endereço $END não ficou disponível ($id)"; exit 1; }
echo "publicado: $id → https://$END"
