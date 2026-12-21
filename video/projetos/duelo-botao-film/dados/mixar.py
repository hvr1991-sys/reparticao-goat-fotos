"""Mixa voz (base.wav) + efeitos (dados/sfx.json) + trilha (Funkorama, bem baixa) -> mix.wav, -14 LUFS em duas passadas.
Uso: python3 dados/mixar.py saida.wav"""
import json, subprocess, sys, re
O = 7.6      # abertura (nome do quadro + regras) antes da fala
FIM = 140.8
S = json.load(open("dados/sfx.json"))
ins = ["-i", "assets/video/base.wav", "-stream_loop", "-1", "-i", "assets/music/trilha.mp3"]
fc = [f"[0:a]adelay={int(O*1000)}|{int(O*1000)},apad=whole_dur={FIM}[v]",
      # trilha: mais alta na abertura sem fala, ~-30 dB sob a voz; sobe no ranking final e sai com fade
      f"[1:a]atrim=0:{FIM},asetpts=PTS-STARTPTS,volume='if(lt(t,{O}-0.4),0.22,if(lt(t,{O}+0.2),0.22-(t-{O}+0.4)/0.6*0.175,if(lt(t,{O}+128.8),0.045,0.045+min((t-{O}-128.8)/0.6,1)*0.2)))':eval=frame,"
      f"afade=t=in:d=0.4,afade=t=out:st={FIM-1.6}:d=1.6[m]"]
lab = ["[v]", "[m]"]
for k, (nome, t, g) in enumerate(S):
    ins += ["-i", f"assets/sfx-limpo/{nome}.wav"]
    ms = int(max(0, t) * 1000)
    fc.append(f"[{k+2}:a]volume={g}dB,adelay={ms}|{ms}[s{k}]")
    lab.append(f"[s{k}]")
fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,atrim=0:{FIM}[mx]")
open("dados/fc_mix.txt", "w").write(";\n".join(fc))
tmp = "dados/_mix_bruto.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", "dados/fc_mix.txt", "-map", "[mx]", "-ar", "48000", tmp], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af + ",volume=0.8dB,alimiter=limit=0.84:level=false", "-ar", "48000", sys.argv[1]], check=True)
