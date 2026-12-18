"""Trilha original do Ep. 02 (mesmo tema da série do Ep. 01: Lá–Ré–Fá–Mi | Ré–Dó#–Lá). 60 bpm: 1 tempo = 1 s.
Retrospectiva (mistério) → acolhimento → emoção/descoberta → suspense crescente → tensão e impacto final.
Gera assets/trilha.mid e assets/trilha.wav (fluidsynth, FluidR3 GM)."""
import mido, subprocess
TPB = 480
mid = mido.MidiFile(ticks_per_beat=TPB)
ev = []
def n(t, ch, nota, dur, vel): ev.append((t, ch, nota, dur, vel))
PIANO, CORDAS, CELLO, BAIXO, TIMP, PAD, CORDAS2 = 0, 1, 2, 3, 4, 5, 6
prog = {PIANO: 0, CORDAS: 49, CELLO: 42, BAIXO: 43, TIMP: 47, PAD: 89, CORDAS2: 48}
D2, A2, F2, C3, D3, A3 = 38, 45, 41, 48, 50, 57
def acorde(t, notas, dur, vel, ch=CORDAS):
    for x in notas: n(t, ch, x, dur, vel)
def tema(t, s=1.0, vel=70, ch=PIANO, oit=0, ate=7):
    seq = [(69, 1), (74, 1), (77, 1.5), (76, .5), (74, 1), (73, 1), (69, 2)][:ate]
    for nota, d in seq:
        n(t, ch, nota + oit, d * s * 1.05, vel); n(t, ch, nota + oit - 12, d * s, int(vel * .55)); t += d * s
    return t
# 0-7.75 RETROSPECTIVA: mistério. Pedal grave, pulsação lenta, tema no piano distante
n(0, BAIXO, D2, 7.0, 52); n(0, PAD, D3, 7.0, 44); n(0, PAD, A3, 7.0, 36)
for t in (0.0, 1.5, 3.0, 4.5): n(t, TIMP, D2, 0.8, 38)                  # pulsação grave
tema(0.4, s=0.75, vel=48, ate=5)
n(3.8, CORDAS2, 81, 3.0, 26)
# 6.9-7.75: suspensão (quase silêncio, só uma nota aguda no ar)
n(6.6, CORDAS2, 86, 1.3, 20)
# 7.75 COR: entra o episódio — acolhedor e curioso (Fá maior, piano em arpejo, cordas suaves)
def arpejo(t0, t1, notas, vel, passo=0.5):
    t = t0; k = 0
    while t < t1 - 0.05:
        n(t, PIANO, notas[k % len(notas)], passo * 1.6, vel); t += passo; k += 1
prog1 = [(7.75, [53, 60, 65, 69], [41, 53]), (11.0, [46, 58, 62, 65], [46, 58]), (14.0, [48, 55, 60, 64], [48, 55]),
         (17.4, [50, 57, 62, 65], [50, 57])]
for i, (t, arp, bx) in enumerate(prog1):
    t1 = prog1[i + 1][0] if i + 1 < len(prog1) else 20.75
    arpejo(t, t1, arp, 40 + i * 2)
    acorde(t, [x + 12 for x in arp[1:]], t1 - t, 30 + i * 2); n(t, CELLO, bx[0], t1 - t, 38)
n(7.75, PIANO, 77, 2.0, 58); n(7.75, PIANO, 65, 2.0, 44)                  # primeira nota "de sol" no corte
# 20.75-34 EMOÇÃO E DESCOBERTA: tema completo no piano com cordas (Sib–Fá–Dó–Rém)
prog2 = [([46, 53, 58, 62], 20.75), ([41, 53, 57, 60], 23.75), ([48, 55, 60, 64], 26.75), ([50, 57, 62, 65], 29.75), ([46, 53, 58, 62], 32.0)]
for ns, t in prog2: acorde(t, ns, 3.1, 40); n(t, CELLO, ns[0], 3.0, 46)
tema(21.2, s=1.0, vel=54)
tema(29.0, s=0.7, vel=50, oit=12, ate=4)
# 34-43.75 SUSPENSE CRESCENTE: ostinato do violoncelo em Ré, tímpanos discretos, cordas agudas
acorde(34.0, [50, 56, 62], 9.75, 34); n(34.0, BAIXO, D2, 9.75, 46)
t = 34.0; v = 40
while t < 43.6:
    n(t, CELLO, D2 + 12, .42, v); n(t + .5, CELLO, 51, .42, v - 5); t += 1.0; v = min(74, v + 3)
for t in (36.0, 39.0, 41.0, 42.5): n(t, TIMP, A2 if t < 41 else D2, 0.9, 50 + int(t - 36) * 3)
n(38.75, CORDAS2, 86, 5.0, 26)
# 43.75-47.25 ANTECIPAÇÃO FINAL: tensão (cluster agudo, pulso grave mais rápido)
acorde(43.75, [50, 57, 62, 63], 3.4, 40); n(43.75, BAIXO, D2, 3.4, 54)
t = 43.75
while t < 47.1:
    n(t, CELLO, D2 + 12, .3, 56); t += 0.5
n(43.75, CORDAS2, 87, 3.4, 30)
# 47.25 IMPACTO no corte para o preto + tema lento ecoando até o fim
n(47.25, TIMP, D2, 2.5, 118); n(47.25, BAIXO, 38, 2.5, 100); n(47.25, PIANO, 26, 3.0, 108); acorde(47.25, [38, 50, 57], 1.4, 88, CORDAS2)
tema(47.9, s=0.3, vel=46, oit=12, ate=4)

trs = {}
for ch, p in prog.items():
    tr = mido.MidiTrack(); mid.tracks.append(tr); trs[ch] = tr
    tr.append(mido.Message('program_change', channel=ch, program=p, time=0))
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
