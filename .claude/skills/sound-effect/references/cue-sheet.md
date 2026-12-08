# Cue sheet, profile and changes

## `sound-profile.json` — a series' sound identity

```json
{
  "name": "my-channel",
  "library": "assets/sfx",
  "defaults": { "gainDb": -12, "underSpeechDb": -6 },
  "sounds": {
    "whoosh": { "files": ["whoosh-a.wav", "whoosh-b.wav", "whoosh-c.wav"], "gainDb": -12 },
    "pop":    { "files": ["pop-a.wav", "pop-b.wav"], "gainDb": -15 },
    "typing": { "file": "typing.wav", "align": "start", "gainDb": -18 },
    "riser":  { "file": "riser.wav", "align": "end", "gainDb": -14 },
    "impact": { "file": "impact.wav", "gainDb": -8 }
  },
  "actions": {
    "scene-cut": "whoosh", "card-in": "pop", "type": "typing",
    "lead-in": "riser", "payoff": "impact"
  },
  "quiet": ["cursor-move", "scroll"]
}
```

- `library` is relative to the profile file; it holds the WAVs and `sfx-ledger.json`.
- `sounds.<name>.files` rotate in order across the film (1st use → a, 2nd → b …).
- `align`: `hit` (default; measured hit lands one frame after the cue time), `start`, or `end`.
- `fadeOut` (seconds) shortens long tails; `dur` on a cue crops the clip.

## `cues.json` — one episode

```json
{
  "version": 1,
  "fps": 30,
  "duration": 92.4,
  "profile": "sound-profile.json",
  "voice": "assets/voice.wav",
  "cues": [
    { "id": "c01", "t": 0.0,  "action": "title-land", "note": "标题落定" },
    { "id": "c02", "t": 4.2,  "action": "scene-cut" },
    { "id": "c03", "t": 6.9,  "action": "type", "dur": 1.4 },
    { "id": "c04", "t": 31.5, "action": "lead-in", "align": "end" },
    { "id": "c05", "t": 31.5, "action": "payoff", "lock": true },
    { "id": "c06", "t": 40.0, "action": "card-in", "sound": "pop", "gainDb": -18 }
  ]
}
```

Cue fields: `id` (stable across edits), `t` (picture time, seconds), `action`, optional `sound` (override the profile), `file` (force one take), `gainDb` (absolute), `trimDb` (relative), `shiftFrames`, `align`, `dur`, `fadeOut`, `underSpeech: false`, `mute`, `lock`, `note`.

Each cue resolves to `play`, `silence` (muted, or the action is in `quiet`) or `review` (no sound for that action yet — fix before placing).

## `changes.json` — revisions

The audition page writes this; you can also write it from the person's words.

```json
[
  { "id": "c06", "mute": true },
  { "action": "card-in", "trimDb": -3 },
  { "id": "c02", "shiftFrames": -2 },
  { "id": "c05", "lock": true },
  { "all": true, "trimDb": -2 }
]
```

`revise cues.json --changes changes.json` applies them in order and skips locked cues (pass `"unlock": true` to change one). "All the pops softer" is an `action` change; "softer everywhere, for every episode" is a profile `gainDb` change.
