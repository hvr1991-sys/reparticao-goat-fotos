import json,urllib.request,base64,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
F=["Quarenta anos.","A idade em que quase todo craque já parou.","Cristiano Ronaldo... acelerou!",
"Em dois mil e vinte e cinco, ele marcou... quarenta e um gols.",
"Em dois mil e vinte e seis, já são... trinta e cinco gols. E contando!",
"Dois anos seguidos com mais de trinta gols, depois dos quarenta.",
"Somando os dois anos: setenta e seis gols! Quem disse que era o fim?",
"Na carreira, novecentos e noventa e dois gols.",
"Para chegar ao gol mil... faltam só oito!",
"A idade passa. O Cris... fica."]
json.dump(F,open("voz/textos.json","w"),ensure_ascii=False)
def g(a):
    i,V,s=a
    r=json.load(urllib.request.urlopen(urllib.request.Request("https://llmigqclpddpzcvpeufi.supabase.co/functions/v1/edita-voz",data=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"narrar","arguments":{"texto":F[i],"voz":"pt-BR-Chirp3-HD-"+V,"velocidade":s}}}).encode(),headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}),timeout=60))
    p=json.loads(r["result"]["content"][0]["text"]);assert not p.get("teste"),p
    m=f"voz/{i}.mp3";open(m,"wb").write(base64.b64decode(p["content"]));w=m[:-3]+"wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",m,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","48000","-ac","1",w],check=True)
    return i,float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",w]))
I=[int(x) for x in sys.argv[1:]] or range(len(F))
with ThreadPoolExecutor(4) as e: r=list(e.map(g,[(i,"Fenrir",1.1) for i in I]))
print(r,sum(x[1] for x in r))
