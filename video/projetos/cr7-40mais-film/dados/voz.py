import json,urllib.request,base64,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
F=["Quarenta anos.","A idade em que quase todo craque já parou.","Cristiano Ronaldo... acelerou!",
"Em dois mil e vinte e cinco, o ano em que fez quarenta: quarenta e um gols!",
"E em dois mil e vinte e seis, aos quarenta e um? Trinta e quatro. E contando!",
"Dois anos seguidos passando dos trinta gols.",
"Setenta e cinco gols em dois anos. Quem disse que era o fim?",
"Na carreira, já são novecentos e noventa e um.",
"Faltam nove. Nove gols para o milésimo!",
"A idade passa. O Cris... fica."]
V=sys.argv[1]
def g(i):
    r=json.load(urllib.request.urlopen(urllib.request.Request("https://llmigqclpddpzcvpeufi.supabase.co/functions/v1/edita-voz",data=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"narrar","arguments":{"texto":F[i],"voz":"pt-BR-Chirp3-HD-"+V,"velocidade":1.08}}}).encode(),headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}),timeout=60))
    p=json.loads(r["result"]["content"][0]["text"]);assert not p.get("teste"),p
    m=f"voz/{V}-{i}.mp3";open(m,"wb").write(base64.b64decode(p["content"]))
    w=m[:-3]+"wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",m,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","48000","-ac","1",w],check=True)
    return i,float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",w]))
with ThreadPoolExecutor(4) as e: r=list(e.map(g,range(len(F))))
print(V,r,sum(x[1] for x in r))
