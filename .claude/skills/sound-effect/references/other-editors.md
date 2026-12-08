# Handing effects to other editors

When the person finishes the edit in 剪映/CapCut, Premiere, DaVinci Resolve, Final Cut, Remotion or plain FFmpeg, deliver three things from the same cue sheet:

1. **A stem** — `render cues.json --out sfx.wav --duration <video length>`. One WAV the length of the video, effects already timed and levelled. Drop it on an audio track at 0:00.
2. **Markers** — `export cues.json --format srt` (剪映/CapCut import it as captions: each caption shows the cue id, file and gain at the right time) or `--format csv` for Premiere/Resolve marker scripts.
3. **The individual files** — the library folder, so the person can move or swap single sounds.

`mix video.mp4 --stem sfx.wav --out scored.mp4` lays the stem under the video's existing audio without re-encoding the picture, then reports loudness and true peak.

## Remotion

Use the library files with `<Audio src={staticFile('sfx/whoosh-a.wav')} volume={0.25} />` inside a `<Sequence from={Math.round(start * fps)}>`; `resolve cues.json --json` gives `start` and `volume` for every cue.
