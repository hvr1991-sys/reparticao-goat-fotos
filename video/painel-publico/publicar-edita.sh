#!/bin/bash
# Publica o site do EDITA AÍ (só páginas; a API é a mesma do Editor GOAT, em api/edita.ts, publicada por publicar.sh).
# Endereço: o mesmo de EDITA.site em api/_sb.ts.
set -e
cd "$(dirname "$0")"
T=team_nyqSFo42Go3Eu3QrYnVAhgCC; H="Authorization: Bearer proxy-injected"; API=https://api.vercel.com; NOME=edita-ai-editor
END=$(python3 -c 'import re;print(re.search(r"id: \"edita\".*?site: \"https://([^/\"]+)", open("api/_sb.ts").read(), re.S)[1])')
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; python3 edita/montar.py "$D/site"
curl -s -o /dev/null -X POST "$API/v10/projects?teamId=$T" -H "$H" -H "Content-Type: application/json" -d "{\"name\":\"$NOME\",\"framework\":null}" # já existe: segue
# arquivo a arquivo: o pedido inteiro passaria do limite de tamanho da Vercel
python3 - "$D/site" "$NOME" > "$D/pedido.json" <<'P'
import sys, os, json, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor as TP
raiz, nome = sys.argv[1:]
def sobe(a):
    b = open(a, "rb").read(); h = hashlib.sha1(b).hexdigest()
    subprocess.run(["curl", "-sSf", "--retry", "3", "-o", os.devnull, "-X", "POST", "https://api.vercel.com/v2/files?teamId=team_nyqSFo42Go3Eu3QrYnVAhgCC", "-H", "Authorization: Bearer proxy-injected", "-H", "x-vercel-digest: " + h, "-H", "Content-Type: application/octet-stream", "--data-binary", "@" + a], check=True)
    return {"file": os.path.relpath(a, raiz), "sha": h, "size": len(b)}
arqs = [os.path.join(d, f) for d, _, fs in os.walk(raiz) for f in fs]
json.dump({"name": nome, "project": nome, "target": "production", "files": list(TP(8).map(sobe, arqs)), "projectSettings": {"framework": None}}, sys.stdout)
P
id=$(curl -sSf -X POST "$API/v13/deployments?teamId=$T" -H "$H" -H "Content-Type: application/json" -d @"$D/pedido.json" | python3 -c 'import json,sys;print(json.load(sys.stdin)["id"])')
until st=$(curl -sf "$API/v13/deployments/$id?teamId=$T" -H "$H" | python3 -c 'import json,sys;print(json.load(sys.stdin)["readyState"])'); [ "$st" = READY ] || [ "$st" = ERROR ]; do sleep 3; done
[ "$st" = READY ] || { echo "deploy $id falhou"; exit 1; }
curl -s -X POST "$API/v2/deployments/$id/aliases?teamId=$T" -H "$H" -H "Content-Type: application/json" -d "{\"alias\":\"$END\"}" | grep -q '"uid"' || { echo "endereço $END não ficou disponível ($id)"; exit 1; }
echo "publicado: $id → https://$END"
