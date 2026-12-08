---
name: sound-effect
description: Find, prepare, spot, place and verify sound effects for videos — tutorials, explainers, product demos, screen recordings, AI-made videos — with every licence tracked. Use when someone asks to add sound effects (音效), pick a whoosh/click/pop/riser for a cut, find free commercial-use SFX, make a video feel less flat, keep one sound identity across a series, put SFX into a HyperFrames composition, hand a SFX stem or markers to 剪映/CapCut, Premiere, Resolve or Remotion, check that effects do not cover the narration, or produce the credits a video description needs.
license: MIT
metadata:
  version: "1.0.0"
---

# Sound effects for video

Run commands from this skill's directory with Node.js 22+ and FFmpeg: `node scripts/sfx.mjs <command>`. `node scripts/sfx.mjs doctor` shows what is available. Pass absolute paths for anything in the person's project.

You cannot hear. Every choice below is backed by a measurement or by the person's ears, and the delivery note says which ("measured, not heard").

## The loop

| Step | Do | Command | Read |
| --- | --- | --- | --- |
| 1 Identity | Load or create the series' `sound-profile.json`: which sound each on-screen action gets, levels, actions that stay quiet. A series keeps one profile across episodes. | — | [cue-sheet.md](references/cue-sheet.md) |
| 2 Spot | Write `cues.json`: one entry per **visible cause**, at the picture time. Start from a draft, then delete most of it. | `spot <project-or-video>` | [spotting.md](references/spotting.md) |
| 3 Source | For each sound the profile still lacks, search in ladder order and pick by title, duration and licence. | `search`, `crawl mixkit` | [sources.md](references/sources.md) |
| 4 Prepare | Download and normalise into the project library. Trims silence, levels the loudest 100 ms to −20 dBFS, measures the hit point, writes the ledger. | `get`, `add`, `synth`, `generate` | — |
| 5 Place | HyperFrames: write `<audio>` clips into the composition. Anything else: render a stem and markers. | `place` · `render`, `mix`, `export` | [hyperframes.md](references/hyperframes.md), [other-editors.md](references/other-editors.md) |
| 6 Verify | Measure density, repetition, masking against the voice, loudness of the final file. Then the person listens on the audition page. | `check`, `loudness`, `audition`, `revise` | [mixing.md](references/mixing.md) |
| 7 Deliver | Credits for the description; keep non-redistributable files out of public repos. | `credits` | [sources.md](references/sources.md) |

Steps 5–6 repeat: edit `cues.json` (never the generated tags), run `place` or `render` again.

## Rules that decide most cues

1. **Every sound has a cause on screen.** A cut, a card landing, a real click, text being typed, the payoff. No cause, no sound. Narration alone is not a cause.
2. **Silence is a decision.** Most candidate moments from `spot` should be deleted. Tutorials sit around 6–15 audible cues per minute; `check` warns above 20 per minute or more than 3 in 2 s.
3. **One action, one sound, the whole series.** Same whoosh family for every cut, same pop for every card. Rotate 2–3 takes of a repeated sound (`files: [...]` in the profile) so it never sounds pasted. Change the profile, not single cues, when the person wants the whole film softer or brighter.
4. **Sync to the hit, one frame late.** The resolver aligns each file's measured hit to `t + 1 frame` (light arrives before sound). A riser ends on the hit (`align: "end"`); a typing run starts with the text (`align: "start"`).
5. **Under the voice.** Effects sit under narration: −6 dB automatically when speech overlaps, and `check --voice` measures the 1–4 kHz band where words live. Move an effect into a pause before making it quieter.
6. **No chimes for "understanding".** Bells, dings and "correct answer" tones only for a notification or result that actually appears on screen. A tutorial's insight is carried by the words.
7. **Licences first.** Only CC0, Public Domain, CC BY (credited), Mixkit, Pixabay, Sonniss, the creator's own, original synthesis, or paid generation the person approved. Never NC, ND, SA, or "free for personal use".

## Sources in ladder order

1. The project library and the creator's own packs (`index`, `SOUND_EFFECT_LIBRARY`).
2. **Mixkit** — the stock sounds editors actually use; free licence, no attribution, files may not be redistributed.
3. **Openverse** (mostly Freesound, no key) and **Freesound** with `FREESOUND_API_KEY` — CC0 first, CC BY credited.
4. **Original synthesis** (`synth list`) — CC0, deterministic, good for UI ticks, pops, risers and glitch; plainer than recordings for whooshes and impacts.
5. **AI generation** (ElevenLabs `generate`) — only for a sound nothing above has. It spends credits: run without `--execute`, show the plan, run with `--execute` only after the person approves.

Write queries in English, concrete and physical: material + action + character ("soft paper slide", "deep cinematic boom", "mechanical keyboard typing"). Chinese requests map through the vocabulary in [spotting.md](references/spotting.md#vocabulary).

## Asking the person

Ask once, with the specific gaps, then proceed: which moments are the payoff, whether the person edits in HyperFrames or another editor, and approval before any paid generation. Show the audition page for the first episode of a series and whenever the profile changes; later episodes reuse approved sounds and only new cues need a listen.
