# Placing effects in a HyperFrames composition

`place` writes one `<audio>` clip per playing cue between two markers inside the root composition element:

```html
<!-- sound-effect:begin (written by the sound-effect skill from the cue sheet; edit the cues and run place again) -->
  <hf-audio-group id="sfx"></hf-audio-group>
  <audio id="sfx-c01" class="clip" src="assets/sfx/whoosh-a.wav" data-start="4.267" data-track-index="40"
         data-volume="0.2512" data-audio-group="sfx" data-sfx-action="scene-cut"></audio>
<!-- sound-effect:end -->
```

- Each clip has an `id`, `class="clip"`, `data-start` (the file start, already shifted for the hit point), an explicit `data-duration` (without one HyperFrames runs the clip to the end of the composition and every effect stacks on one Studio lane), a `data-track-index` from 40 up (overlapping effects get separate tracks), `data-volume` and the shared `data-audio-group="sfx"`.
- The `<hf-audio-group id="sfx">` makes every effect one submix bus, so Studio shows one fader and the person can turn all effects down together. A `data-fx-chain` or volume added to that element (for example a limiter) survives later `place` runs; the clips around it are rewritten.
- `src` is relative to the composition file. Keep the library inside the project (`assets/sfx/`) so renders never fetch.
- Run `place` again after any change to `cues.json` or the profile; it replaces the block. Never hand-edit the generated tags: the next `place` overwrites them.
- After placing: `npx hyperframes lint` and `npx hyperframes check`, then preview or render.

## Sub-compositions

Media `data-start` is local to its composition. Place effects in the root `index.html` with absolute times (what `spot` reports as `absStart`). If an effect must live inside a scene file, run `place` on that file with a cue sheet whose times are local to the scene.

## Checking the render

- `npx hyperframes audio <render.mp4> --json` reports where hits land and the loudness.
- `node scripts/sfx.mjs loudness <render.mp4>` checks the delivery targets.
- For an audition, render once before placing (or with every cue muted) as `base.mp4`, then `audition cues.json --video base.mp4 --out audition/` plays that render with the effects stem switchable on and off.

## Voice for the masking check

Point `voice` in `cues.json` at the voice-only track the composition uses (the same file as the narration `<audio>`). If the narration is split into lines, mix them to one file first (`ffmpeg -i a.wav -i b.wav -filter_complex "[0][1]concat=n=2:v=0:a=1" voice.wav`, or with `adelay` at their `data-start` times).
