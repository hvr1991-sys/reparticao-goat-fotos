# Spotting: which moments get a sound

Spotting is deciding, frame by frame, where an effect belongs. It matters more than which file you pick.

## Start from the picture

- **HyperFrames:** `node scripts/sfx.mjs spot <project-dir> --out cues.json` lists every visual clip's entrance from `npx hyperframes timeline --json`. Read the composition too: GSAP tweens inside a clip (a card flying in at 2.4 s, a number counting up) are not separate clips, so add them by hand.
- **A rendered video or screen recording:** `spot video.mp4 --threshold 0.3` lists picture cuts. It cannot see a cursor click or typing; scrub the video (contact sheet: `ffmpeg -i v.mp4 -vf fps=2,scale=480:-1,tile=6x6 sheet.png`) and add those moments yourself.
- Use the edit's frame rate (`fps` in the cue sheet) and the picture time of the visible event, not the time you want the sound file to start. The resolver works out the file start from the measured hit point.

Then delete. A 90-second tutorial usually keeps 10–20 cues out of 40–60 candidates.

## What gets a sound in a tutorial or explainer

| On screen | Action name | Sound | Keep quiet when |
| --- | --- | --- | --- |
| A new section or scene starts | `scene-cut` | whoosh (2–3 takes rotating) | Consecutive cuts under 2 s apart: sound the first. Soft cross-fades. |
| A card, chip, badge, icon or number lands | `card-in` | pop or soft tick | Several land together: one sound for the group. A list of 6 items: sound the first and last, or none. |
| A title settles | `title-land` | thud or soft impact | The title fades in slowly. |
| A real cursor clicks (screen recording) | `click` | the click that matches the device | The recording already has its own click. Cursor travel. |
| Text is typed on screen | `type` | typing run, `align: "start"` | Text streams from an AI or autocompletes: streaming output is silent (or one soft tick when it starts). Pasted text: one click. |
| A screenshot or capture | `capture` | shutter | — |
| The AI produces a result (image appears, answer completes) | `reveal` | sparkle or soft riser into a pop | It is the third reveal in a minute. Use it for the result that matters. |
| An error, a broken output, "this is wrong" | `error` | glitch or short buzz | The narration is mid-sentence. |
| Before/after or A/B swipe | `swipe` | swish in the swipe direction | — |
| The payoff (the one moment the video builds to) | `lead-in` + `payoff` | riser ending on the hit + impact | Once per video. Twice reads as a template. |
| The end card | `end` | soft whoosh or nothing | The music already resolves. |
| Narration alone, a slow zoom, a hold to read | — | nothing | always |

Profiles can add actions; keep the names stable so a series profile carries over.

## Timing

- **Hit one frame after the picture.** Default alignment. A sound early feels wrong sooner than one late.
- **Risers end on the hit** (`align: "end"`, cue `t` = the hit). Cut the riser exactly at the impact; no tail into the payoff line.
- **Typing starts with the first character** (`align: "start"`) and its run length (`dur`) should match the typing animation.
- **Leave the payoff line alone.** If the narration speaks the key sentence, place the impact just before the line or in the breath after it, not on its words.
- **Shift by frames**, not seconds, when the person says "a bit earlier": `{"id":"c07","shiftFrames":-2}`.

## Under speech

When a voice track is known (`voice` in the cue sheet or `--voice`), cues that overlap speech drop by `underSpeechDb` (default −6 dB). `check` then compares each cue with the voice in the 1–4 kHz band:

- `masks speech` — the effect is within 6 dB of the words at that moment. Move the cue into the nearest pause (±0.3 s is usually invisible) or lower it by the suggested amount.
- `louder than the voice` — an effect in a pause that jumps out. Effects sit under the narration even in gaps.
- `probably inaudible` — more than 30 dB under speech; raise it or delete the cue.

## Series identity

A channel sounds like itself when the same action always gets the same sound. Keep that in the profile:

- one whoosh family for cuts, one pop for cards, one click for the mouse;
- 2–3 takes per repeated sound, rotating automatically;
- `quiet: [...]` for actions the series never scores (cursor travel, scrolling);
- level changes as profile edits (`gainDb`), so the next episode inherits them.

When the person approves an episode, keep the profile as is; reopen it only when they ask for a different feel.

## Vocabulary

Search in English. Common Chinese editing terms and the queries that find them:

| 中文 | Query |
| --- | --- |
| 转场 / 嗖 / 唰 | whoosh transition, swoosh, fast whoosh |
| 弹出 / 啵 | pop, bubble pop, ui pop |
| 点击 | mouse click, ui click, soft click |
| 打字 / 键盘 | keyboard typing, mechanical keyboard, typewriter |
| 叮 / 提示音 | notification, bell ding, message received |
| 重音 / 砸字 / 咚 | impact, cinematic boom, deep hit, thud |
| 升调 / 蓄力 / 铺垫 | riser, tension build, cinematic riser |
| 故障 / 电流 | glitch, digital error, static |
| 魔法 / 闪光 / 生成 | magic sparkle, shimmer, twinkle |
| 拍照 / 截图 | camera shutter |
| 翻页 / 纸 | page turn, paper slide |
| 唱片急停 / 等一下 | record scratch |
| 答对 / 成功 | success, correct answer |
| 失败 / 尴尬 | fail trombone, wrong answer buzzer |
| 欢呼 / 鼓掌 | crowd cheer, applause |
