# Sources and licences

Every file in a project library has a ledger entry (`sfx-ledger.json`) with its source, creator, licence, landing page and whether it needs credit. `credits` turns that into `CREDITS.md` and the text for the video description.

## Allowed licences

| Licence key | Where from | Credit | Redistribute the file | Notes |
| --- | --- | --- | --- | --- |
| `cc0`, `pdm` | Freesound, Openverse, Wikimedia | no | yes | Preferred. |
| `by` | Freesound, Openverse | **yes** | yes, with credit | Put the attribution in the description on every platform. |
| `mixkit` | mixkit.co | no | **no** | Free for commercial video; the files themselves stay out of public repos. |
| `pixabay` | pixabay.com/sound-effects | no | **no** | The site refuses scripts; the person downloads in a browser and you run `add --license pixabay`. |
| `sonniss` | Sonniss GDC bundles | no | **no** | Royalty-free; index the downloaded folder with `index`. |
| `lumina` | Lumina SFX renders | no | **no** | Use in videos; never redistribute the recipes or renders as a pack or skill. |
| `elevenlabs` | `generate` | no | — | Commercial use needs a paid ElevenLabs plan; say so when you propose it. |
| `original` | `synth` | no | yes | CC0, made by this skill's synthesizer. |
| `own` | the creator's recordings or purchased packs | per pack | per pack | Check the pack's own terms. |

Never: CC BY-NC (non-commercial; videos on monetised channels are commercial), CC BY-ND (no trimming), CC BY-SA (share-alike would bind the video), "free for personal use", Zapsplat free tier without its attribution, BBC Sound Effects (non-commercial), anything ripped from another video or game.

## The ladder

1. **Project library** — sounds this series already approved. Reuse first; it keeps the identity.
2. **The creator's packs** — `node scripts/sfx.mjs index D:/sfx/my-pack --license own` writes an index; set `SOUND_EFFECT_LIBRARY=D:/sfx/my-pack;D:/sfx/sonniss` and `search` includes them.
3. **Mixkit** — `search` hits the live site and a cached catalog of the most popular sounds per category (`crawl mixkit` refreshes it). These are the sounds people hear in edited videos every day, which is usually what a tutorial wants.
4. **Openverse / Freesound** — wider range, real recordings. Openverse needs no key (anonymous use is rate-limited); Freesound needs a free `FREESOUND_API_KEY` and downloads the HQ preview MP3, which is plenty for an effect under narration. Prefer CC0 when two candidates are close.
5. **Synthesis** — `synth list`. Clean, licence-free, deterministic: `--seed` picks a take, `--variants 3` makes a rotating set, `--dur`/`--pitch` shape it. Strong for ticks, pops, UI clicks, risers and glitches; recordings sound richer for whooshes and impacts.
6. **Generation** — `generate "<prompt>" --dur 1.5` prints a plan; `--execute` spends credits after approval. Good for a specific object or texture no library has ("a robotic arm placing a glass cube on a desk"). Generated audio often clips or carries a noise floor; ingestion re-levels it, then listen.

## Picking from results

- Read the title and duration first; a 6 s file for a 0.3 s pop is mostly tail.
- One candidate per need is enough to try; get two only when the person will compare.
- After `get`, read the measured line: duration, hit point, active level. A hit near the end on a "whoosh" means it swells late (it suits a transition into the cut). A hit at 0 on an "impact" is a dry hit.
- Trim with `--start/--end` when the useful part is inside a longer recording.
- The ledger keeps the query and the source id, so a later episode can fetch the same file again.

## Other tools worth knowing (for the person, not run by this skill)

- **HyperFrames `media-use`** resolves `--type sfx` from Openverse plus 21 bundled Pixabay sounds; this skill is the deeper version of that step.
- **Lumina SFX** designs layered procedural game audio and scores picture for product films; great for spatial or very specific Foley, licence restricts redistribution.
- **Video-to-audio models** (MMAudio, Mirelo, Sonilo, Kling/Veo native audio) generate Foley from the picture; useful for AI-generated footage, unpredictable for UI motion graphics.
- **Stable Audio Open** runs locally for text-to-audio; check its licence for commercial use before relying on it.
