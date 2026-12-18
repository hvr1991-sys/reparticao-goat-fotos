"""Trilha original do CR7 - O Último Capítulo (tema reutilizável). 60 bpm: 1 tempo = 1 s.
Gera assets/trilha.mid e assets/trilha.wav (fluidsynth, GM)."""
import mido, subprocess
TPB = 480
mid = mido.MidiFile(ticks_per_beat=TPB)
ev = []  # (t_seg, canal, nota, dur, vel)
def n(t, ch, nota, dur, vel): ev.append((t, ch, nota, dur, vel))
PIANO, CORDAS, CELLO, BAIXO, TIMP, PAD, CORDAS2 = 0, 1, 2, 3, 4, 5, 6
prog = {PIANO: 0, CORDAS: 49, CELLO: 42, BAIXO: 43, TIMP: 47, PAD: 89, CORDAS2: 48}
D2, A2, F2, C3, D3, A3 = 38, 45, 41, 48, 50, 57
def acorde(t, notas, dur, vel, ch=CORDAS):
    for x in notas: n(t, ch, x, dur, vel)
# TEMA (assinatura): A4 D5 F5 E5 | D5 C#5 A4
def tema(t, s=1.0, vel=70, ch=PIANO, oit=0):
    seq = [(69, 1), (74, 1), (77, 1.5), (76, .5), (74, 1), (73, 1), (69, 2)]
    for nota, d in seq:
        n(t, ch, nota + oit, d * s * 1.05, vel); n(t, ch, nota + oit - 12, d * s, int(vel * .55)); t += d * s
    return t
# 0-8 abertura: pedal grave + notas espaçadas de piano
n(0, BAIXO, D2, 8.8, 50); n(0, PAD, D3, 8.8, 40); n(0, PAD, A3, 8.8, 34)
for t, x in [(0.6, 74), (2.6, 77), (4.6, 76), (6.4, 69)]: n(t, PIANO, x, 2.2, 46)
# 8.1 título: assinatura curta (tema rápido) + tímpano
n(8.7, TIMP, D2, 2.0, 95); n(8.7, BAIXO, D2, 2.2, 80); n(8.7, CELLO, D2 + 12, 2.2, 70)
tema(8.7, s=0.3, vel=82)
acorde(10.35, [62, 65, 69], 0.8, 50)
# 10.75-18.8 take 01: piano espaçado + cordas suaves Dm
acorde(10.75, [50, 57, 62, 65], 8.0, 34)
for t, x in [(11.2, 74), (13.2, 72), (15.2, 69), (17.2, 70)]: n(t, PIANO, x, 1.9, 44)
# 18.8-28.4 take 02: tensão crescendo (ostinato do violoncelo)
acorde(18.8, [50, 57, 62], 4.8, 36); acorde(23.6, [46, 53, 62], 4.8, 44)
t = 18.8; v = 40
while t < 28.2:
    n(t, CELLO, D2 + 12, .45, v); n(t + .5, CELLO, D2 + 12, .45, v - 6); t += 1.0; v = min(72, v + 3)
n(22.2, TIMP, A2, 1.0, 55)
n(26.4, CORDAS2, 81, 2.0, 30)
# 28.4-38 take 03: trilha bem baixa, nota aguda sustentada
n(28.4, CORDAS, 74, 9.0, 26); n(28.4, PAD, D3, 9.0, 22)
# "milésimo" 37.35: nota grave e elegante
n(37.35, PIANO, 26, 3.0, 96); n(37.35, PIANO, 38, 3.0, 80); n(37.35, BAIXO, D2, 3.0, 70); n(37.35, TIMP, D2, 1.5, 60)
# 38-47.5 take 04: emocional, tema completo no piano + cordas
prog_ac = [([46, 53, 58, 62], 38.0), ([41, 53, 57, 60], 40.4), ([48, 55, 60, 64], 42.8), ([50, 57, 62, 65], 45.2)]
for ns, t in prog_ac: acorde(t, ns, 2.5, 42); n(t, CELLO, ns[0] - 12 + 12, 2.4, 50)
tema(38.6, s=1.0, vel=58)
# 47.5-57 take 05: transição e volta ao suspense
n(47.0, CORDAS2, 86, 3.0, 28); acorde(47.5, [50, 56, 62], 9.4, 34)
t = 50.0; v = 38
while t < 56.8:
    n(t, CELLO, D2 + 12, .4, v); n(t + .5, CELLO, 51, .4, v - 4); t += 1.0; v = min(64, v + 3)
n(47.5, BAIXO, D2, 9.4, 46)
# 57-64.3 take 06: suspense, cai antes da vibração
acorde(57.0, [50, 57, 62, 63], 7.2, 40); n(57.0, BAIXO, D2, 7.2, 52)
t = 57.0
while t < 64.0:
    n(t, CELLO, D2 + 12, .4, 50); t += 0.75
n(60.0, CORDAS2, 87, 4.2, 26)
# 66.3 impacto final + cartela: tema lento no piano sozinho
n(66.3, TIMP, D2, 2.5, 120); n(66.3, BAIXO, 26 + 12, 3.0, 100); n(66.3, PIANO, 26, 3.5, 110); acorde(66.3, [38, 50, 57], 1.4, 90, CORDAS2)
tema(67.3, s=0.36, vel=52, oit=12)

trs = {}
for ch, p in prog.items():
    tr = mido.MidiTrack(); mid.tracks.append(tr); trs[ch] = tr
    tr.append(mido.Message('program_change', channel=ch if ch != 4 else 4, program=p, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=91, value=90, time=0))
mid.tracks[0].insert(0, mido.MetaMessage('set_tempo', tempo=1000000, time=0))
for ch in prog:
    msgs = []
    for t, c, nota, d, vel in ev:
        if c != ch: continue
        msgs.append((round(t * TPB), 1, nota, vel)); msgs.append((round((t + d) * TPB), 0, nota, 0))
    msgs.sort(key=lambda m: (m[0], m[1]))
    last = 0
    for tk, on, nota, vel in msgs:
        trs[ch].append(mido.Message('note_on' if on else 'note_off', channel=ch, note=nota, velocity=vel, time=tk - last)); last = tk
mid.save('assets/trilha.mid')
subprocess.run(['fluidsynth', '-ni', '-g', '0.9', '-r', '48000', '-F', 'assets/trilha.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', 'assets/trilha.mid'], check=True, capture_output=True)
print('ok')
