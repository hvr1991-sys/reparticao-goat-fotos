# sound-effect

**给视频配音效的 Agent Skill**：找音效、整理、按画面卡点、放进时间线、检查会不会盖住人声，并全程记录每个音效的版权。为 Claude Code / Codex 等编程 agent 设计，适合 AI 教程、讲解视频、产品演示、录屏和 AI 生成的视频。

An agent skill that finds, prepares, spots, places and verifies sound effects for videos — with every licence tracked.

## 它解决什么问题

AI 帮你做视频时，音效通常是最后、也最随意的一步：随手搜一个“whoosh”，每个转场都用同一个，音量压过人声，最后也不知道这些音效能不能商用。这个 skill 把音效当成一道有标准的工序：

| 环节 | 做法 |
| --- | --- |
| 音效身份 | 每个系列一份 `sound-profile.json`：什么画面动作配什么声音、音量多少、哪些动作保持安静。下一期直接沿用。 |
| 卡点 | `cues.json` 只记录画面时间；工具自动测量每个音效文件的“打击点”，让它晚画面一帧落下（风噪类在结尾收在打击点上，打字类从第一个字开始）。 |
| 找音效 | 按顺序找：项目自己的库 → 你的音效包 → Mixkit → Openverse / Freesound（CC0 优先）→ 原创合成（CC0）→ ElevenLabs 生成（要花钱，先出计划、经你同意才执行）。 |
| 整理 | 统一转 48 kHz、裁掉前后静音、按“最响的 100 毫秒”统一电平，写入版权台账。 |
| 放置 | HyperFrames：直接写进合成的 `<audio>`，所有音效走一条 `sfx` 总线；剪映 / PR / 达芬奇：导出音效轨 WAV + SRT/CSV 标记。 |
| 检查 | 密度（2 秒内超过 3 个、每分钟超过 20 个会提示）、连续重复、同一动作用了不同声音、在 1–4 kHz 人声频段测量是否盖住说话、成片响度是否符合 YouTube / B 站 / 抖音。 |
| 试听 | 生成试听页：同一时刻开关音效对比，勾掉不需要的，复制修改意见给 agent。 |
| 署名 | 自动生成 `CREDITS.md` 和可直接粘贴进简介的署名文本；提醒哪些文件不能放进公开仓库。 |

## 安装

需要 Node.js 22+ 和 FFmpeg。

```sh
npx skills add flower0wine/sound-effect -g
```

或者直接克隆到 skill 目录：

```sh
git clone https://github.com/flower0wine/sound-effect ~/.claude/skills/sound-effect
```

然后在 agent 里说“给这个视频加音效”“找一个适合转场的 whoosh”“检查音效有没有盖住配音”即可。

## 快速上手

```sh
S=~/.claude/skills/sound-effect/scripts/sfx.mjs
node $S doctor                                   # 检查 FFmpeg、可选的 API key
node $S init ./my-video                          # 生成 profile + 一套原创 CC0 入门音效
node $S search "soft whoosh transition"          # Mixkit / Openverse / Freesound
node $S get mixkit:1492 --dest ./my-video/assets/sfx --name whoosh-a --overwrite
node $S spot ./my-video --out ./my-video/cues.json   # 从 HyperFrames 时间线列出候选时刻
node $S check ./my-video/cues.json --voice ./my-video/assets/voice.wav
node $S place ./my-video/cues.json --comp ./my-video/index.html
node $S loudness ./my-video/renders/final.mp4
node $S credits ./my-video/cues.json
```

完整命令：`node scripts/sfx.mjs help`。Agent 读的说明在 [SKILL.md](SKILL.md) 和 [references/](references/)。

## 可选环境变量

| 变量 | 用途 |
| --- | --- |
| `FREESOUND_API_KEY` | Freesound 搜索（[免费申请](https://freesound.org/apiv2/apply)） |
| `ELEVENLABS_API_KEY` | 文字生成音效（付费，执行前需确认） |
| `SOUND_EFFECT_LIBRARY` | 你自己的音效包目录，多个用 `;` 分隔（先运行 `index`） |
| `FFMPEG_PATH` | FFmpeg 不在 PATH 时指定 |

## 版权

- 代码与文档：MIT。
- `synth` / `init` 生成的音效：CC0，可以随意使用和分发。
- 下载的音效保留各自的许可，逐个记在项目的 `sfx-ledger.json`。只接受可商用的许可（CC0、公有领域、CC BY 署名、Mixkit、Pixabay、Sonniss、你自己的素材）；NC / ND / SA 一律不收。Mixkit、Pixabay 等许可允许用在视频里，但不允许单独分发文件，所以本仓库不附带任何第三方音效。

## 致谢

思路参考了 [Lumina SFX](https://github.com/LuminaBench/lumina-sfx)（按画面动作卡点、静音也是一种决定、系列内保持同一套声音、为听不见声音的 agent 提供测量）和 HyperFrames 的声音指南。本仓库没有复制它们的代码、配方或音效。
