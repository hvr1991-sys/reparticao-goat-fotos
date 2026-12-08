# Levels, masking and delivery

## Gain staging

- Every ingested file is levelled so its loudest 100 ms sits at **−20 dBFS RMS** (peak ceiling −1 dBFS). A click and a whoosh therefore start comparable, and `gainDb` in the profile is the real mix decision.
- Typical profile gains against a narration at about −16 LUFS:

| Sound | gainDb | Why |
| --- | --- | --- |
| whoosh on a cut | −10 to −14 | carries motion, not attention |
| pop / tick on a card | −12 to −18 | many of them; small |
| click in a screen recording | −8 to −12 | it is the action |
| typing run | −14 to −20 | long and busy; easy to make annoying |
| riser | −12 to −16 | it grows; the end is loud |
| impact on the payoff | −6 to −10 | once per film |

- Speech overlap subtracts `underSpeechDb` (−6 dB by default) unless the cue sets its own `gainDb` or `underSpeech: false`.
- HyperFrames `data-volume` is linear: `10^(gainDb/20)`. The placement writes it for you.

## Masking check

`check cues.json --voice voice.wav` decodes the voice-only track, finds speech spans and the voice's typical level in the 1–4 kHz band (where consonants decide intelligibility), then compares every cue's hit window with the voice at that moment. Follow its suggestion, then re-run. It measures energy; it cannot judge whether a sound is pleasant or fits. Say so.

## Music bed

Effects sit 3–6 dB over the bed and under the voice. If the bed has most of its energy under 150 Hz it vanishes on phone speakers, and the effects then sound too loud by comparison: fix the bed, not the effects.

## Delivery loudness

`loudness final.mp4` reports integrated LUFS, true peak and LRA against the three platforms:

| Platform | Target | Notes |
| --- | --- | --- |
| YouTube | −14 LUFS, ≤ −1 dBTP | Louder uploads are turned down; quieter ones are not turned up. |
| Bilibili | −14 to −16 LUFS, ≤ −1 dBTP | No published target; this plays level with other uploads. |
| Douyin | −14 LUFS, ≤ −1 dBTP | No published target; phone speakers favour a dense, even mix. |

A landscape tutorial for all three can ship one master at −14 LUFS / −1 dBTP. Normalise the full mix (HyperFrames: `npx hyperframes normalize-audio`; FFmpeg: `loudnorm=I=-14:TP=-1.5:LRA=11` two-pass), never the effects alone.

## Phone check

Most viewers hear the effects on a phone. Before delivery, listen (or have the person listen) to the marked moments folded to mono at low volume: `ffmpeg -i final.mp4 -af "pan=mono|c0=.5*c0+.5*c1,highpass=f=200" phone.wav`. A whoosh that only exists in the stereo field disappears there.
