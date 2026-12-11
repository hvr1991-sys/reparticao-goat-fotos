"""Som da vinheta: efeitos do banco do dono (video/sfx), cada um recortado com fade (assets/sfx-limpo) e mixados em render/audio.wav (-14 LUFS)."""
import subprocess, json, os
B = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sfx'))
S = 'assets/sfx-limpo'
os.makedirs(S, exist_ok=True)
# (arquivo, início na fonte, duração, instante no vídeo, ganho dB, fade in, fade out)
EF = [
    ('SFX Hits PRO/Impacto Distorcido3_byEditorPro.mp3', 0.03, 0.9, 0.00, -3, .005, .5),
    ('SFX Whoosh PRO/Whoosh Swipe12_byEditorPro.mp3', 0.0, 0.3, 0.42 - .08, -4, .005, .1),
    ('SFX Whoosh PRO/Whoosh Swipe9_byEditorPro.mp3', 0.05, 0.35, 0.84 - .12, -4, .01, .1),
    ('SFX Whoosh PRO/Whoosh Swipe13_byEditorPro.mp3', 0.0, 0.4, 1.26 - .10, -4, .005, .12),
    ('SFX Whoosh PRO/Whoosh Swipe7_byEditorPro.mp3', 0.0, 0.45, 1.68 - .14, -4, .005, .12),
    ('SFX Hits PRO/Impacto Curto_byEditorPro.mp3', 0.14, 1.3, 2.10 - .03, -1, .005, .6),
    ('SFX Retro PRO/Tv Falhando_byEditorPro.mp3', 0.0, 0.85, 2.70, -8, .01, .15),
    ('SFX HUDs PRO/HUD Erro Forte_byEditorPro.mp3', 0.0, 0.35, 2.70, -12, .005, .12),
    ('SFX Whoosh PRO/Whoosh Trovao_byEditorPro.mp3', 0.0, 0.6, 3.80 - .41 - .25, -6, .02, .15),
    ('SFX Hits PRO/Explosão_byEditorPro.mp3', 0.50, 2.0, 3.80 - .06 - .25, -2, .005, .9),
    ('SFX Hits PRO/Cinematic Impacto_byEditorPro.mp3', 0.10, 0.9, 5.20 - .03 - .25, -6, .005, .5),
    ('SFX Retro PRO/Tv Falhando_byEditorPro.mp3', 1.2, 1.4, 6.00 - .25, -9, .01, .2),
    ('SFX Efeitos (Fogo, CO2,etc) PRO/Faiscas_byEditorPro.mp3', 0.6, 1.1, 6.30 - .25, -10, .02, .3),
    ('SFX Whoosh PRO/Whoosh Swipe10_byEditorPro.mp3', 0.0, 0.5, 7.40 - .29 - .25, -4, .01, .12),
    ('SFX Risers PRO/Riser_Curto_ByEditorPro.mp3', 1.6, 2.2, 6.50 - .25, -6, .3, .04),
    ('SFX Hits PRO/Impacto Épico_byEditorPro.mp3', 0.0, 3.4, 8.70 - .05 - .25, 0, .005, 2.2),
    ('SFX Whoosh PRO/Whoosh Swipe12_byEditorPro.mp3', 0.0, 0.3, 9.25 - .25, -12, .02, .1),
]
ins, fil = [], []
for i, (f, ss, du, at, g, fi, fo) in enumerate(EF):
    out = f'{S}/{i:02d}.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(ss), '-t', str(du), '-i', f'{B}/{f}', '-ac', '2', '-ar', '48000',
                    '-af', f'afade=t=in:d={fi},afade=t=out:st={du - fo:.3f}:d={fo},volume={g}dB', out], check=True)
    ins += ['-i', out]
    ms = int(round(at * 1000))
    fil.append(f'[{i}]adelay={ms}|{ms}[a{i}]')
mix = ';'.join(fil) + ';' + ''.join(f'[a{i}]' for i in range(len(EF))) + \
      f'amix=inputs={len(EF)}:normalize=0,apad,atrim=0:12,afade=t=out:st=11.5:d=0.5[m]'
subprocess.run(['ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', mix, '-map', '[m]', 'render/mix.wav'], check=True)
# loudnorm em duas passadas
r = subprocess.run(['ffmpeg', '-v', 'info', '-i', 'render/mix.wav', '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'render/mix.wav', '-af', af, '-ar', '48000', 'render/audio.wav'], check=True)
print('medido', j['input_i'])
