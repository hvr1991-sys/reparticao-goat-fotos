#!/usr/bin/env node
// sound-effect — find, prepare, spot, place and verify sound effects for videos.
// Run `node scripts/sfx.mjs help` for the command list.
import { writeFileSync, readFileSync, existsSync, mkdirSync, rmSync, copyFileSync } from 'node:fs';
import { join, resolve, dirname, extname, basename } from 'node:path';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { tools, probe, loudness, decode, run } from './lib/ffmpeg.mjs';
import { search, resolveRef, download, mixkitCrawl, indexLibrary, elevenPlan, elevenGenerate, LICENSES, CACHE } from './lib/sources.mjs';
import { ingest, ingestPcm, credits, loadLedger, slug } from './lib/library.mjs';
import { synth, KINDS } from './lib/synth.mjs';
import { loadSheet, resolveCues, placeInComposition, renderStem, check, deliveryReport, auditionPage, revise, loadJson } from './lib/cues.mjs';
import { mono, speechSpans, round } from './lib/dsp.mjs';

/* ---------------- args ---------------- */

function parse(argv) {
  const pos = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const [k, v] = a.slice(2).split('=');
      if (v != null) flags[k] = v;
      else if (i + 1 < argv.length && !argv[i + 1].startsWith('--')) flags[k] = argv[++i];
      else flags[k] = true;
    } else pos.push(a);
  }
  return { pos, flags };
}

const num = (v, d) => (v == null || v === true ? d : Number(v));
const out = (obj, flags) => {
  if (flags.json) console.log(JSON.stringify(obj, null, 2));
  return obj;
};
const die = (msg) => {
  console.error(`error: ${msg}`);
  process.exit(1);
};

/* ---------------- commands ---------------- */

const HELP = `sound-effect — sound effects for videos, with licences tracked

Start
  init <project-dir> [--library assets/sfx] [--name channel]          (profile + original CC0 starter kit)

Find & prepare
  search "<english query>" [--source mixkit,openverse,freesound,local] [--max-dur 4] [--limit 8] [--json]
  get <source:id> --dest <lib-dir> [--name whoosh-a] [--start s --end s] [--max 4] [--keep-length]
  add <file> --dest <lib-dir> --license cc0|by|mixkit|pixabay|own [--title ..] [--creator ..] [--url ..]
  synth <kind> --dest <lib-dir> [--name ..] [--seed 1] [--dur ..] [--pitch 1] [--variants 2]
  synth list
  generate "<prompt>" --dest <lib-dir> [--dur 1.5] [--loop]          (plan only)
  generate "<prompt>" --dest <lib-dir> [--dur 1.5] --execute          (spends ElevenLabs credits)
  crawl mixkit [categories…]                                          (refresh the Mixkit catalog cache)
  index <folder> [--license own] [--creator ..]                       (your own packs; set SOUND_EFFECT_LIBRARY)
  ledger <lib-dir>                                                    (what is in the library)

Spot, place, verify
  spot <project-dir|video.mp4> [--out cues.draft.json] [--threshold 0.3]
  resolve <cues.json> [--json]
  place <cues.json> --comp <index.html>
  render <cues.json> --out sfx.wav [--duration s]
  check <cues.json> [--voice voice.wav] [--json]
  loudness <final.mp4|wav>                                            (LUFS / true peak vs YouTube, Bilibili, Douyin)
  audition <cues.json> --video base.mp4 --out <dir>
  revise <cues.json> --changes changes.json
  credits <cues.json|lib-dir> [--out CREDITS.md]

Other editors (剪映/CapCut, Premiere, Resolve, Remotion, plain FFmpeg)
  mix <video> --stem sfx.wav --out out.mp4                            (stem under the video's own audio)
  export <cues.json> [--format srt|csv]                               (markers to line clips up by hand)
  doctor
`;

async function cmdSearch({ pos, flags }) {
  const q = pos.join(' ');
  if (!q) die('search needs a query (English works best: "soft whoosh transition")');
  const sources = flags.source ? String(flags.source).split(',') : undefined;
  const { results, errors } = await search(q, { sources, limit: num(flags.limit, 8), maxDur: num(flags['max-dur'], 6) });
  if (flags.json) return out({ query: q, results, errors }, flags);
  for (const r of results) {
    const d = r.duration != null ? `${round(r.duration, 1)}s`.padStart(6) : '     ?';
    console.log(`${r.ref.padEnd(52)} ${d}  ${(LICENSES[r.license]?.name || r.license).padEnd(12).slice(0, 12)} ${r.title}${r.creator && r.source !== 'mixkit' ? ` — ${r.creator}` : ''}`);
    if (r.previewUrl || r.downloadUrl) console.log(`${''.padEnd(52)}        preview: ${r.previewUrl || r.downloadUrl}`);
  }
  for (const [k, v] of Object.entries(errors)) console.log(`(${k}: ${v})`);
  if (!results.length) console.log('No results. Rephrase with concrete English words for the sound itself (material + action), e.g. "paper slide", "soft ui click".');
}

async function cmdGet({ pos, flags }) {
  const ref = pos[0];
  if (!ref || !flags.dest) die('get <source:id> --dest <lib-dir>');
  const c = await resolveRef(ref);
  const tmp = join(tmpdir(), `sfx-dl-${Date.now()}${extname(new URL(c.downloadUrl || 'file:///x.wav').pathname) || '.bin'}`);
  let src = c.path;
  if (!src) {
    try {
      src = await download(c.downloadUrl, tmp);
    } catch (e) {
      if (c.previewUrl) src = await download(c.previewUrl, tmp.replace(/\.\w+$/, '.mp3'));
      else throw e;
    }
  }
  try {
    const e = ingest(src, resolve(flags.dest), { ...c, query: flags.query || null }, {
      name: flags.name || c.title,
      start: flags.start != null ? Number(flags.start) : undefined,
      end: flags.end != null ? Number(flags.end) : undefined,
      max: flags['keep-length'] ? 0 : num(flags.max, 4),
      overwrite: Boolean(flags.overwrite),
    });
    report(e, flags);
  } finally {
    if (src === tmp || src?.startsWith(tmpdir())) rmSync(src, { force: true });
  }
}

function report(e, flags) {
  if (flags.json) return out(e, flags);
  console.log(`added ${e.file}  ${e.durationSec}s  hit@${e.hitSec}s  active ${e.activeDb} dBFS  ${e.licenseName}${e.needsCredit ? '  (credit required)' : ''}`);
}

function cmdAdd({ pos, flags }) {
  const f = pos[0];
  if (!f || !flags.dest || !flags.license) die('add <file> --dest <lib-dir> --license cc0|by|mixkit|pixabay|own');
  if (!LICENSES[flags.license]) die(`unknown licence ${flags.license}; one of ${Object.keys(LICENSES).join(', ')}`);
  const e = ingest(resolve(f), resolve(flags.dest), {
    source: 'file',
    ref: `file:${f}`,
    title: flags.title || basename(f, extname(f)),
    creator: flags.creator || null,
    license: flags.license,
    landingUrl: flags.url || null,
    attribution: flags.attribution || (flags.license === 'by' ? `"${flags.title || basename(f)}" by ${flags.creator} (${flags.url || ''}) is licensed under CC BY` : null),
  }, { name: flags.name, start: flags.start != null ? Number(flags.start) : undefined, end: flags.end != null ? Number(flags.end) : undefined, max: flags['keep-length'] ? 0 : num(flags.max, 4) });
  report(e, flags);
}

function cmdSynth({ pos, flags }) {
  const kind = pos[0];
  if (!kind || kind === 'list') {
    for (const [k, v] of Object.entries(KINDS)) console.log(`${k.padEnd(11)} ${v.desc}`);
    return;
  }
  if (!flags.dest) die('synth <kind> --dest <lib-dir>');
  const n = num(flags.variants, 1);
  const seed0 = num(flags.seed, 1);
  for (let i = 0; i < n; i++) {
    const opts = { seed: seed0 + i * 101, dur: flags.dur, pitch: flags.pitch, rate: flags.rate, size: flags.size };
    const pcm = synth(kind, opts);
    const name = (flags.name || kind) + (n > 1 ? `-${String.fromCharCode(97 + i)}` : '');
    const e = ingestPcm(pcm, resolve(flags.dest), {
      source: 'synth', ref: `synth:${kind}`, title: `${kind} (seed ${opts.seed})`, creator: 'sound-effect skill', license: 'original',
      synth: { kind, ...Object.fromEntries(Object.entries(opts).filter(([, v]) => v != null)) },
    }, { name, max: 12, overwrite: Boolean(flags.overwrite) });
    report(e, flags);
  }
}

async function cmdGenerate({ pos, flags }) {
  const prompt = pos.join(' ');
  if (!prompt || !flags.dest) die('generate "<prompt>" --dest <lib-dir> [--dur 1.5] [--execute]');
  const plan = elevenPlan({ prompt, duration: flags.dur != null ? Number(flags.dur) : undefined, loop: Boolean(flags.loop), influence: num(flags.influence, 0.3) });
  if (!flags.execute) {
    console.log(JSON.stringify({ plan, next: 'Show this plan to the person. Run again with --execute only after they approve the spend.' }, null, 2));
    return;
  }
  const tmp = join(tmpdir(), `sfx-gen-${Date.now()}.mp3`);
  await elevenGenerate(plan, tmp);
  try {
    const e = ingest(tmp, resolve(flags.dest), {
      source: 'elevenlabs', ref: `elevenlabs:${plan.model}`, title: prompt.slice(0, 60), creator: 'ElevenLabs (generated)', license: 'elevenlabs', prompt,
    }, { name: flags.name || prompt, max: flags['keep-length'] ? 0 : num(flags.max, 6) });
    report(e, flags);
  } finally {
    rmSync(tmp, { force: true });
  }
}

async function cmdCrawl({ pos }) {
  if (pos[0] !== 'mixkit') die('crawl mixkit [categories…]');
  const cats = pos.slice(1).length
    ? pos.slice(1)
    : ['whoosh', 'swoosh', 'transition', 'click', 'interface', 'pop', 'notification', 'typewriter', 'keyboard', 'impact', 'hit', 'glitch', 'technology', 'magic', 'cartoon', 'camera', 'paper', 'success', 'game', 'applause'];
  const rep = await mixkitCrawl(cats);
  console.log(JSON.stringify({ cache: join(CACHE, 'mixkit-catalog.json'), perCategory: rep }, null, 2));
}

function cmdIndex({ pos, flags }) {
  if (!pos[0]) die('index <folder>');
  const idx = indexLibrary(resolve(pos[0]), { license: flags.license || 'own', creator: flags.creator || '' });
  console.log(`indexed ${idx.items.length} files → ${join(idx.dir, 'sound-effect-index.json')}. Add the folder to SOUND_EFFECT_LIBRARY (separate several with ;) to search it.`);
}

function cmdLedger({ pos, flags }) {
  const l = loadLedger(resolve(pos[0] || '.'));
  if (flags.json) return out(l, flags);
  for (const e of Object.values(l.sounds)) console.log(`${e.file.padEnd(28)} ${String(e.durationSec).padStart(6)}s hit@${String(e.hitSec).padEnd(6)} ${e.source.padEnd(10)} ${e.licenseName}${e.needsCredit ? ' (credit)' : ''}`);
}

/* spot: candidate moments from a HyperFrames timeline or from picture cuts */
function cmdSpot({ pos, flags }) {
  const target = resolve(pos[0] || '.');
  const cues = [];
  let fps = 30;
  let duration = null;
  if (existsSync(join(target, 'index.html')) || target.endsWith('.html')) {
    const dir = target.endsWith('.html') ? dirname(target) : target;
    const r = spawnSync(process.platform === 'win32' ? 'npx.cmd' : 'npx', ['hyperframes', 'timeline', '--json'], { cwd: dir, encoding: 'utf8', shell: process.platform === 'win32', maxBuffer: 1 << 26 });
    let j = null;
    try {
      j = JSON.parse(r.stdout.slice(r.stdout.indexOf('{')));
    } catch {}
    if (!j) die(`could not read "npx hyperframes timeline --json" in ${dir}:\n${(r.stderr || r.stdout || '').slice(-800)}`);
    const clips = j.clips || j.timeline?.clips || [];
    fps = j.fps || fps;
    duration = j.duration || null;
    let k = 0;
    for (const c of clips) {
      if (['audio'].includes(c.kind) || String(c.id || '').startsWith('sfx-')) continue;
      if (c.absStart == null) continue;
      cues.push({ id: `c${String(++k).padStart(2, '0')}`, t: round(c.absStart, 3), action: '?', note: `${c.kind || 'clip'} ${c.id || ''} enters${c.label ? ` (${c.label})` : ''}`.trim() });
    }
  } else {
    const p = probe(target);
    duration = p.duration;
    const thr = num(flags.threshold, 0.3);
    const r = run(['-i', target, '-an', '-vf', `select='gt(scene,${thr})',showinfo`, '-f', 'null', '-']);
    const times = [...r.stderr.matchAll(/pts_time:([\d.]+)/g)].map((m) => Number(m[1]));
    times.forEach((t, i) => cues.push({ id: `c${String(i + 1).padStart(2, '0')}`, t: round(t, 3), action: '?', note: 'picture cut' }));
  }
  const draft = {
    version: 1,
    fps,
    duration,
    profile: flags.profile || 'sound-profile.json',
    voice: flags.voice || null,
    cues,
    _howto: 'Every entry is only a candidate. Replace "?" with an action from the profile, delete moments that should stay quiet, add moments the timeline cannot see (a click inside a screen recording, the payoff line). See references/spotting.md.',
  };
  const o = flags.out || 'cues.draft.json';
  writeFileSync(o, JSON.stringify(draft, null, 2) + '\n');
  console.log(`${cues.length} candidate moments → ${o}`);
}

function voiceSpans(ctx, flags) {
  const v = flags.voice || (ctx.sheet.voice ? resolve(ctx.base, ctx.sheet.voice) : null);
  if (!v || !existsSync(v)) return { voice: null, spans: [] };
  const x = mono(decode(v, { sr: 16000, channels: 1 }).channels);
  return { voice: v, spans: speechSpans(x, 16000) };
}

function cmdResolve({ pos, flags }) {
  const ctx = loadSheet(pos[0]);
  const { spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans });
  if (flags.json) return out(pl, flags);
  for (const p of pl) {
    if (p.decision === 'play') console.log(`${p.id.padEnd(6)} ${String(p.t).padStart(7)}s  ${p.action.padEnd(14)} → ${p.file.padEnd(26)} start ${String(p.start).padStart(7)}  ${String(p.gainDb).padStart(5)} dB${p.underSpeech ? '  (under speech)' : ''}${p.warn.length ? '  ! ' + p.warn.join('; ') : ''}`);
    else console.log(`${p.id.padEnd(6)} ${String(p.t).padStart(7)}s  ${p.action.padEnd(14)} ${p.decision.toUpperCase()}: ${p.reason}`);
  }
}

function cmdPlace({ pos, flags }) {
  if (!pos[0] || !flags.comp) die('place <cues.json> --comp <index.html>');
  const ctx = loadSheet(pos[0]);
  const { spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans });
  const rev = pl.filter((p) => p.decision === 'review');
  if (rev.length && !flags.force) die(`${rev.length} cue(s) need review first:\n${rev.map((p) => `  ${p.id}: ${p.reason}`).join('\n')}\n(--force places the rest)`);
  const r = placeInComposition(resolve(flags.comp), pl, { group: flags.group || 'sfx', trackBase: num(flags['track-base'], 40) });
  console.log(`placed ${r.clips} sound effects on ${r.tracks} track(s) in ${flags.comp}. Run "npx hyperframes lint" next.`);
}

function cmdRender({ pos, flags }) {
  if (!pos[0] || !flags.out) die('render <cues.json> --out sfx.wav');
  const ctx = loadSheet(pos[0]);
  const { spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans });
  const r = renderStem(pl, resolve(flags.out), { duration: flags.duration != null ? Number(flags.duration) : ctx.sheet.duration || undefined });
  console.log(`stem ${flags.out}: ${round(r.duration, 2)} s, peak ${r.peakDb} dBFS`);
}

function cmdCheck({ pos, flags }) {
  const ctx = loadSheet(pos[0]);
  const { voice, spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans });
  const res = check(ctx, pl, { voice });
  if (flags.json) return out({ ...res, placements: pl }, flags);
  console.log(JSON.stringify(res.stats));
  if (!voice) console.log('(no voice track: masking not measured; pass --voice or set "voice" in the cue sheet)');
  const order = { error: 0, warn: 1, info: 2 };
  for (const i of res.issues.sort((a, b) => order[a.level] - order[b.level])) console.log(`${i.level.toUpperCase().padEnd(5)} ${i.cue ? i.cue.padEnd(6) : ''.padEnd(6)} ${i.msg}`);
  if (!res.issues.length) console.log('no issues found by measurement — still listen to the marked moments');
  if (res.issues.some((i) => i.level === 'error')) process.exitCode = 2;
}

function cmdLoudness({ pos, flags }) {
  if (!pos[0]) die('loudness <file>');
  const l = loudness(resolve(pos[0]));
  const rep = deliveryReport(l);
  if (flags.json) return out(rep, flags);
  console.log(`integrated ${l.lufs} LUFS, true peak ${l.truePeak} dBTP, LRA ${l.lra} LU`);
  for (const p of rep.platforms) console.log(`${p.ok ? 'ok ' : 'FIX'} ${p.platform.padEnd(9)} target ${p.targetLufs} LUFS / −1 dBTP — ${p.note}`);
}

function cmdAudition({ pos, flags }) {
  if (!pos[0] || !flags.video || !flags.out) die('audition <cues.json> --video base.mp4 --out <dir>');
  const ctx = loadSheet(pos[0]);
  const { spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans });
  const dir = resolve(flags.out);
  mkdirSync(dir, { recursive: true });
  const stem = join(dir, 'sfx-stem.wav');
  renderStem(pl, stem, { duration: probe(resolve(flags.video)).duration });
  const page = auditionPage(dir, { video: resolve(flags.video), stem, placements: pl, title: flags.title || `SFX audition — ${basename(pos[0])}` });
  console.log(`audition page: ${page}\nOpen it (serve the folder if the browser blocks local files), toggle SFX on/off at the same moment, untick cues that do not earn their place, copy the JSON box into changes.json, then: revise ${pos[0]} --changes changes.json`);
}

function cmdRevise({ pos, flags }) {
  if (!pos[0] || !flags.changes) die('revise <cues.json> --changes changes.json');
  const sheet = loadJson(pos[0]);
  const log = revise(sheet, loadJson(flags.changes));
  writeFileSync(pos[0], JSON.stringify(sheet, null, 2) + '\n');
  console.log(log.join('\n'));
}

function cmdCredits({ pos, flags }) {
  const p = resolve(pos[0] || '.');
  let dir = p;
  let used = null;
  if (p.endsWith('.json') && existsSync(p)) {
    const ctx = loadSheet(p);
    dir = ctx.libDir;
    used = new Set(resolveCues(ctx).filter((x) => x.decision === 'play').map((x) => x.file));
  }
  const c = credits(dir, used);
  const o = flags.out || join(dir, 'CREDITS.md');
  writeFileSync(o, c.markdown);
  console.log(`${o}: ${c.total} sound(s), ${c.needsCredit} need attribution`);
  if (c.description) console.log(`\n--- paste into the video description ---\n${c.description}\n---`);
  if (c.notRedistributable.length) console.log(`\nKeep out of public repos: ${c.notRedistributable.join(', ')}`);
}

function cmdDoctor() {
  const rep = {};
  try {
    const t = tools();
    rep.ffmpeg = t.ffmpeg;
  } catch (e) {
    rep.ffmpeg = `MISSING — ${e.message}`;
  }
  rep.node = process.version;
  rep.FREESOUND_API_KEY = process.env.FREESOUND_API_KEY ? 'set' : 'not set (optional; free key at https://freesound.org/apiv2/apply)';
  rep.ELEVENLABS_API_KEY = process.env.ELEVENLABS_API_KEY ? 'set (generation costs credits; plan first)' : 'not set (optional)';
  rep.SOUND_EFFECT_LIBRARY = process.env.SOUND_EFFECT_LIBRARY || 'not set (optional; your own indexed packs)';
  rep.cache = CACHE;
  console.log(JSON.stringify(rep, null, 2));
}

/* mix: lay the stem under an existing video's soundtrack (for edits made outside HyperFrames) */
function cmdMix({ pos, flags }) {
  if (!pos[0] || !flags.stem || !flags.out) die('mix <video> --stem sfx.wav --out out.mp4');
  if (existsSync(flags.out) && !flags.overwrite) die(`${flags.out} exists; pass --overwrite or choose a new name`);
  const p = probe(resolve(pos[0]));
  const args = ['-y', '-i', pos[0], '-i', flags.stem];
  if (p.hasAudio) args.push('-filter_complex', '[0:a][1:a]amix=inputs=2:normalize=0:duration=first[a]', '-map', '0:v', '-map', '[a]');
  else args.push('-map', '0:v', '-map', '1:a', '-shortest');
  args.push('-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', flags.out);
  run(args);
  const l = loudness(resolve(flags.out));
  console.log(`${flags.out}: ${l.lufs} LUFS, true peak ${l.truePeak} dBTP${l.truePeak > -1 ? ' — over −1 dBTP, lower the stem or limit the mix' : ''}`);
}

/* export: cue markers for editors (剪映/CapCut imports SRT as captions; Premiere/Resolve read the CSV) */
function cmdExport({ pos, flags }) {
  if (!pos[0]) die('export <cues.json> [--format srt|csv] [--out file]');
  const ctx = loadSheet(pos[0]);
  const { spans } = voiceSpans(ctx, flags);
  const pl = resolveCues(ctx, { spans }).filter((p) => p.decision === 'play');
  const fmt = flags.format || 'srt';
  const ts = (t, sep) => {
    const ms = Math.max(0, Math.round(t * 1000));
    const h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, s = Math.floor(ms / 1000) % 60;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}${sep}${String(ms % 1000).padStart(3, '0')}`;
  };
  let text;
  if (fmt === 'csv') {
    text = 'id,picture_time,clip_start,file,gain_db,action,note\n' + pl.map((p) => [p.id, p.t, p.start, p.file, p.gainDb, p.action, JSON.stringify(p.note || '')].join(',')).join('\n') + '\n';
  } else {
    text = pl.map((p, i) => `${i + 1}\n${ts(p.start, ',')} --> ${ts(Math.max(p.end, p.start + 0.5), ',')}\n[${p.id}] ${p.file} ${p.gainDb} dB${p.note ? ` · ${p.note}` : ''}\n`).join('\n');
  }
  const o = flags.out || pos[0].replace(/\.json$/, `.${fmt}`);
  writeFileSync(o, text);
  console.log(`${pl.length} markers → ${o}`);
}

/* init: a profile plus an original CC0 starter kit, so a project sounds right before any search */
const STARTER = [
  ['whoosh', 'whoosh', 3, {}], ['swish', 'swish', 2, {}], ['pop', 'pop', 2, {}], ['tick', 'tick', 2, {}],
  ['click', 'click', 2, {}], ['typing', 'typing', 1, { dur: 1.6 }], ['thud', 'thud', 1, {}], ['riser', 'riser', 1, { dur: 2 }],
  ['impact', 'impact', 1, {}], ['glitch', 'glitch', 1, {}], ['sparkle', 'sparkle', 1, {}], ['shutter', 'shutter', 1, {}],
];

function cmdInit({ pos, flags }) {
  const dir = resolve(pos[0] || '.');
  const lib = join(dir, flags.library || 'assets/sfx');
  const profilePath = join(dir, 'sound-profile.json');
  if (existsSync(profilePath) && !flags.overwrite) die(`${profilePath} exists; edit it, or pass --overwrite`);
  const sounds = {};
  for (const [name, kind, n, opts] of STARTER) {
    const files = [];
    for (let i = 0; i < n; i++) {
      const pcm = synth(kind, { seed: 7 + i * 101, ...opts });
      const e = ingestPcm(pcm, lib, { source: 'synth', ref: `synth:${kind}`, title: `${kind} (starter ${i + 1})`, creator: 'sound-effect skill', license: 'original', synth: { kind, seed: 7 + i * 101, ...opts } },
        { name: n > 1 ? `${name}-${String.fromCharCode(97 + i)}` : name, max: 12, overwrite: true });
      files.push(e.file);
    }
    sounds[name] = { files };
  }
  Object.assign(sounds.whoosh, { gainDb: -12 });
  Object.assign(sounds.swish, { gainDb: -14 });
  Object.assign(sounds.pop, { gainDb: -15 });
  Object.assign(sounds.tick, { gainDb: -16 });
  Object.assign(sounds.click, { gainDb: -10 });
  Object.assign(sounds.typing, { gainDb: -18, align: 'start' });
  Object.assign(sounds.thud, { gainDb: -10 });
  Object.assign(sounds.riser, { gainDb: -14, align: 'end' });
  Object.assign(sounds.impact, { gainDb: -8 });
  Object.assign(sounds.glitch, { gainDb: -14 });
  Object.assign(sounds.sparkle, { gainDb: -16 });
  Object.assign(sounds.shutter, { gainDb: -12 });
  const profile = {
    name: flags.name || basename(dir),
    library: (flags.library || 'assets/sfx').replace(/\\/g, '/'),
    defaults: { gainDb: -12, underSpeechDb: -6 },
    sounds,
    actions: {
      'scene-cut': 'whoosh', swipe: 'swish', 'card-in': 'pop', 'list-item': 'tick', 'title-land': 'thud', click: 'click',
      type: 'typing', capture: 'shutter', reveal: 'sparkle', error: 'glitch', 'lead-in': 'riser', payoff: 'impact', end: 'whoosh',
    },
    quiet: ['cursor-move', 'scroll', 'stream'],
  };
  writeFileSync(profilePath, JSON.stringify(profile, null, 2) + '\n');
  console.log(`${profilePath}: ${Object.keys(sounds).length} sounds (original CC0 starter kit in ${lib}), ${Object.keys(profile.actions).length} actions.\nReplace any starter with a recording: get <ref> --dest ${lib} --name whoosh-a --overwrite (keeps the profile entry).`);
}

const COMMANDS = {
  init: cmdInit, mix: cmdMix, export: cmdExport,
  search: cmdSearch, get: cmdGet, add: cmdAdd, synth: cmdSynth, generate: cmdGenerate, crawl: cmdCrawl, index: cmdIndex, ledger: cmdLedger,
  spot: cmdSpot, resolve: cmdResolve, place: cmdPlace, render: cmdRender, check: cmdCheck, loudness: cmdLoudness, audition: cmdAudition,
  revise: cmdRevise, credits: cmdCredits, doctor: cmdDoctor,
};

const [cmd, ...rest] = process.argv.slice(2);
if (!cmd || cmd === 'help' || cmd === '--help' || !COMMANDS[cmd]) {
  console.log(HELP);
  process.exit(cmd && cmd !== 'help' && cmd !== '--help' ? 1 : 0);
}
try {
  await COMMANDS[cmd](parse(rest));
} catch (e) {
  die(e.message);
}
