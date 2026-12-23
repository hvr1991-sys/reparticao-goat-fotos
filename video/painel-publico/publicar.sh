#!/bin/bash
# Publica a página (html, js, fontes e tarjas) na Vercel e aponta producao-goat.vercel.app para a versão nova.
# O token da Vercel é injetado pelo proxy do ambiente (segredo de rede de api.vercel.com).
set -e
cd "$(dirname "$0")"
T=team_nyqSFo42Go3Eu3QrYnVAhgCC; H="Authorization: Bearer proxy-injected"; API=https://api.vercel.com
id=$(python3 -c '
import json,base64,glob
f=[{"file":n,"data":base64.b64encode(open(n,"rb").read()).decode(),"encoding":"base64"} for n in ["index.html","app.js","linha.js","camadas.js","quadro.js","editor.js","lance.js","linha2.js","sw.js","manifest.webmanifest","icone-192.png","icone-512.png","fundo.jpg","logo-goat.png","favicon.ico","favicon.png"]+sorted(glob.glob("fonts/*")+glob.glob("tarjas/*")+glob.glob("refs/*"))]
print(json.dumps({"name":"producao-goat","project":"producao-goat","target":"production","files":f,"projectSettings":{"framework":None}}))' \
  | curl -sf -X POST "$API/v13/deployments?teamId=$T" -H "$H" -H "Content-Type: application/json" -d @- \
  | python3 -c 'import json,sys;print(json.load(sys.stdin)["id"])')
until st=$(curl -sf "$API/v13/deployments/$id?teamId=$T" -H "$H" | python3 -c 'import json,sys;print(json.load(sys.stdin)["readyState"])'); [ "$st" = READY ] || [ "$st" = ERROR ]; do sleep 3; done
[ "$st" = READY ] || { echo "deploy $id falhou"; exit 1; }
curl -sf -X POST "$API/v2/deployments/$id/aliases?teamId=$T" -H "$H" -H "Content-Type: application/json" -d '{"alias":"producao-goat.vercel.app"}' >/dev/null
echo "publicado: $id → https://producao-goat.vercel.app"
