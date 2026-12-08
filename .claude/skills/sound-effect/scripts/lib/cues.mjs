// Cue sheet → concrete placements; placements → HyperFrames <audio> tags, a rendered
// stem, a QA report and an audition page.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join, resolve, relative, isAbsolute } from 'node:path';
import { decode, probe } from './ffmpeg.mjs';
import { writeWav } from './wav.mjs';
import { loadLedger } from './library.mjs';
import { mono, bandpass, windowDb, speechSpans, fromDb, db, round, peak } from './dsp.mjs';

const SR = 48000;

export function loadJson(p) {
  return JSON.parse(readFileSync(p, 'utf8'));
}

export function loadSheet(cuesPath) {
  const sheet = loadJson(cuesPath);
  const base = dirname(resolve(cuesPath));
  const profilePath = sheet.profile ? resolve(base, sheet.profile) : null;
  const profile = profilePath ? loadJson(profilePath) : { sounds: {}, actions: {}, defaults: {} };
  const libDir = sheet.library
    ? resolve(base, sheet.library)
    : profile.library
      ? resolve(dirname(profilePath), profile.library)
      : join(base, 'assets', 'sfx');
  return { sheet, base, profile, profilePath, libDir, ledger: loadLedger(libDir) };
}

function overlaps(spans, a, b) {
  return spans.some(([s, e]) => s < b && e > a);
}

/**
 * Resolve every cue to {file, start, gainDb, hitSec, ...} or a silence/review decision.
 * @param {object} ctx from loadSheet
 * @param {{spans?: number[][]}} opts speech spans (seconds) when a voice track is known
 */
export function resolveCues(ctx, { spans = [] } = {}) {
  const { sheet, profile, libDir, ledger } = ctx;
  const fps = Number(sheet.fps || 30);
  const frame = 1 / fps;
  const defaults = { gainDb: -10, underSpeechDb: -6, ...(profile.defaults || {}) };
  const quiet = new Set(profile.quiet || []);
  const uses = {};
  const out = [];
  const cues = [...(sheet.cues || [])].sort((a, b) => a.t - b.t);
  for (const c of cues) {
    const base = { id: c.id, t: c.t, action: c.action, note: c.note || '' };
    if (c.mute) {
      out.push({ ...base, decision: 'silence', reason: 'muted in cue sheet' });
      continue;
    }
    if (!c.sound && quiet.has(c.action)) {
      out.push({ ...base, decision: 'silence', reason: `profile keeps "${c.action}" quiet` });
      continue;
    }
    const soundName = c.sound || profile.actions?.[c.action];
    if (!soundName) {
      out.push({ ...base, decision: 'review', reason: `no sound for action "${c.action}" in profile; set cue.sound or profile.actions` });
      continue;
    }
    const def = profile.sounds?.[soundName];
    let files;
    if (def) files = def.files || [def.file];
    else if (ledger.sounds[soundName] || ledger.sounds[`${soundName}.wav`]) files = [ledger.sounds[soundName] ? soundName : `${soundName}.wav`];
    else {
      out.push({ ...base, decision: 'review', reason: `sound "${soundName}" is neither in profile.sounds nor in the library ledger` });
      continue;
    }
    const k = (uses[soundName] = (uses[soundName] ?? -1) + 1);
    const file = c.file || files[k % files.length];
    const entry = ledger.sounds[file];
    const abs = join(libDir, file);
    if (!existsSync(abs)) {
      out.push({ ...base, decision: 'review', reason: `file ${file} missing from ${libDir}` });
      continue;
    }
    const hitSec = c.hitSec ?? entry?.hitSec ?? 0;
    const durationSec = entry?.durationSec ?? probe(abs).duration;
    let gainDb = (c.gainDb ?? def?.gainDb ?? defaults.gainDb) + (c.trimDb || 0);
    // c.align: 'hit' (default: audible hit lands one frame after t), 'start' (file starts at t), 'end' (file ends at t)
    const align = c.align || def?.align || 'hit';
    let start = align === 'start' ? c.t : align === 'end' ? c.t - durationSec : c.t - hitSec + frame;
    start += (c.shiftFrames || 0) * frame;
    const end = start + (c.dur ?? durationSec);
    const speech = spans.length ? overlaps(spans, Math.max(start, c.t - 0.05), Math.min(end, c.t + 0.4)) : null;
    if (speech && c.underSpeech !== false && c.gainDb == null) gainDb += defaults.underSpeechDb;
    const warn = [];
    if (start < 0) {
      warn.push(`starts ${round(-start, 3)} s before 0; clamped`);
      start = 0;
    }
    out.push({
      ...base,
      decision: 'play',
      sound: soundName,
      file,
      abs,
      start: round(start, 3),
      end: round(end, 3),
      dur: c.dur ?? null,
      hitSec,
      gainDb: round(gainDb, 1),
      volume: round(fromDb(gainDb), 4),
      fadeOut: c.fadeOut ?? def?.fadeOut ?? null,
      underSpeech: speech,
      license: entry?.license ?? null,
      warn,
    });
  }
  return out;
}

/* ---------------- HyperFrames placement ---------------- */

const BEGIN = '<!-- sound-effect:begin';
const END = '<!-- sound-effect:end -->';

export function placeInComposition(compPath, placements, { group = 'sfx', trackBase = 40 } = {}) {
  let html = readFileSync(compPath, 'utf8');
  const compDir = dirname(resolve(compPath));
  // greedy lanes so clips on one track never overlap
  const lanes = [];
  const tags = [];
  for (const p of placements.filter((x) => x.decision === 'play')) {
    let lane = lanes.findIndex((endT) => endT <= p.start - 0.001);
    if (lane < 0) lane = lanes.push(0) - 1;
    lanes[lane] = p.end;
    const src = relative(compDir, p.abs).replace(/\\/g, '/');
    const attrs = [
      `id="sfx-${p.id}"`,
      `class="clip"`,
      `src="${src}"`,
      `data-start="${p.start}"`,
      // always explicit: HyperFrames treats an <audio> without data-duration as running to the end
      // of the composition, which stacks every effect on one Studio lane
      `data-duration="${round(p.end - p.start, 3)}"`,
      `data-track-index="${trackBase + lane}"`,
      `data-volume="${p.volume}"`,
      p.fadeOut ? `data-fade-out="${p.fadeOut}"` : null,
      `data-audio-group="${group}"`,
      `data-sfx-action="${p.action}"`,
    ].filter(Boolean);
    tags.push(`  <audio ${attrs.join(' ')}></audio>`);
  }
  const a = html.indexOf(BEGIN);
  // keep a bus element the person edited (e.g. a limiter in data-fx-chain)
  let bus = `<hf-audio-group id="${group}"></hf-audio-group>`;
  if (a >= 0) {
    const old = html.slice(a, html.indexOf(END, a));
    const m = old.match(new RegExp(`<hf-audio-group[^>]*\\bid="${group}"[^>]*>\\s*</hf-audio-group>`));
    if (m) bus = m[0];
  }
  const block = [
    `${BEGIN} (written by the sound-effect skill from the cue sheet; edit the cues and run place again) -->`,
    `  ${bus}`,
    ...tags,
    END,
  ].join('\n');
  if (a >= 0) {
    const b = html.indexOf(END, a);
    if (b < 0) throw new Error(`${compPath}: found "${BEGIN}" without "${END}"`);
    html = html.slice(0, a) + block + html.slice(b + END.length);
  } else {
    const m = html.match(/<[a-z][^>]*\bdata-composition-id\s*=\s*"[^"]*"[^>]*>/i);
    if (!m) throw new Error(`${compPath}: no element with data-composition-id to place sounds into`);
    const at = m.index + m[0].length;
    html = html.slice(0, at) + '\n' + block + '\n' + html.slice(at);
  }
  writeFileSync(compPath, html);
  return { tracks: lanes.length, clips: tags.length };
}

/* ---------------- stem render ---------------- */

export function renderStem(placements, outPath, { duration } = {}) {
  const play = placements.filter((p) => p.decision === 'play');
  const total = duration ?? Math.max(1, ...play.map((p) => p.end + 0.25));
  const n = Math.round(total * SR);
  const L = new Float32Array(n);
  const R = new Float32Array(n);
  const cache = new Map();
  for (const p of play) {
    if (!cache.has(p.abs)) cache.set(p.abs, decode(p.abs, { sr: SR, channels: 2 }).channels);
    const [l, r] = cache.get(p.abs);
    const g = p.volume;
    const o = Math.round(p.start * SR);
    const len = p.dur ? Math.min(l.length, Math.round(p.dur * SR)) : l.length;
    const fo = p.fadeOut ? Math.round(p.fadeOut * SR) : 0;
    for (let i = 0; i < len && o + i < n; i++) {
      const f = fo && i > len - fo ? (len - i) / fo : 1;
      L[o + i] += l[i] * g * f;
      R[o + i] += r[i] * g * f;
    }
  }
  writeWav(outPath, [L, R], SR, 24);
  return { duration: total, peakDb: round(db(peak([L, R])), 1) };
}

/* ---------------- QA ---------------- */

/**
 * Measure what the agent cannot hear.
 * voice: a voice-only track (wav/mp3/mp4) aligned to the video clock.
 */
export function check(ctx, placements, { voice, stem } = {}) {
  const issues = [];
  const add = (level, cue, msg) => issues.push({ level, cue, msg });
  const play = placements.filter((p) => p.decision === 'play');
  for (const p of placements) {
    if (p.decision === 'review') add('error', p.id, p.reason);
    for (const w of p.warn || []) add('warn', p.id, w);
    if (p.decision === 'play' && p.license === 'by') add('info', p.id, `${p.file} is CC BY: credit it (run credits)`);
    if (p.decision === 'play' && !p.license) add('warn', p.id, `${p.file} has no licence in the ledger`);
  }
  // density: more than 3 audible hits inside any 2 s window reads as a template
  for (let i = 0; i < play.length; i++) {
    const win = play.filter((q) => q.t >= play[i].t && q.t < play[i].t + 2);
    if (win.length > 3) {
      add('warn', play[i].id, `${win.length} cues within 2 s from ${play[i].t}s (${win.map((q) => q.id).join(', ')}); keep the one that matters`);
      i += win.length - 1;
    }
  }
  // repetition: the same file back to back on 3+ consecutive cues
  let run = 1;
  for (let i = 1; i < play.length; i++) {
    run = play[i].file === play[i - 1].file ? run + 1 : 1;
    if (run === 3) add('warn', play[i].id, `${play[i].file} plays on 3 consecutive cues; add a variant to profile.sounds["${play[i].sound}"].files`);
  }
  // one action → one sound across the film (series identity)
  const byAction = {};
  for (const p of play) (byAction[p.action] ||= new Set()).add(p.sound);
  for (const [a, s] of Object.entries(byAction)) if (s.size > 1) add('info', null, `action "${a}" uses ${s.size} different sounds (${[...s].join(', ')}); intended?`);
  // per-minute rate
  const span = play.length ? play[play.length - 1].t - play[0].t : 0;
  const perMin = span > 20 ? (play.length / span) * 60 : null;
  if (perMin && perMin > 20) add('warn', null, `${round(perMin, 1)} cues per minute; tutorials usually sit between 6 and 15`);

  const stats = { cues: placements.length, play: play.length, silence: placements.filter((p) => p.decision === 'silence').length, review: placements.filter((p) => p.decision === 'review').length, perMinute: perMin && round(perMin, 1) };

  // masking against the voice, measured in the 1–4 kHz intelligibility band
  if (voice) {
    const v = mono(decode(voice, { sr: 16000, channels: 1 }).channels);
    const spans = speechSpans(v, 16000);
    const vb = bandpass(v, 16000, 1000, 4000);
    // the voice's typical level while speaking
    const lv = spans.map(([a, b]) => windowDb(vb, 16000, a, b)).filter(Number.isFinite).sort((a, b) => a - b);
    const voiceDb = lv.length ? lv[Math.floor(lv.length / 2)] : null;
    stats.voiceBandDb = voiceDb && round(voiceDb, 1);
    stats.speechSpans = spans.length;
    const cache = new Map();
    for (const p of play) {
      if (!cache.has(p.abs)) cache.set(p.abs, bandpass(mono(decode(p.abs, { sr: 16000, channels: 1 }).channels), 16000, 1000, 4000));
      const sb = cache.get(p.abs);
      const h = p.hitSec;
      const sfxDb = windowDb(sb, 16000, Math.max(0, h - 0.02), h + 0.2) + p.gainDb;
      const t0 = p.start + h - 0.02;
      const t1 = p.start + h + 0.2;
      const voiceHere = windowDb(vb, 16000, t0, t1);
      // inside a speech span but far below the typical voice level = a breath or the tail of a word
      const talking = overlaps(spans, t0, t1) && !(voiceDb != null && voiceHere < voiceDb - 20);
      p.measure = { sfxBandDb: round(sfxDb, 1), voiceBandDb: round(voiceHere, 1), talking };
      if (talking && sfxDb > voiceHere - 6) add('warn', p.id, `masks speech: SFX ${round(sfxDb, 1)} dB vs voice ${round(voiceHere, 1)} dB in 1–4 kHz at ${p.t}s; lower ~${round(sfxDb - voiceHere + 8, 0)} dB or move it into a pause`);
      if (!talking && voiceDb != null && sfxDb > voiceDb + 3) add('warn', p.id, `louder than the voice (${round(sfxDb - voiceDb, 1)} dB over typical speech); effects sit under the narration`);
      if (voiceDb != null && sfxDb < voiceDb - 30) add('info', p.id, `probably inaudible (${round(voiceDb - sfxDb, 0)} dB under speech); raise it or drop the cue`);
    }
  }
  if (stem) stats.stem = stem;
  return { issues, stats };
}

/* ---------------- delivery loudness ---------------- */

export const TARGETS = {
  youtube: { lufs: -14, tp: -1, note: 'YouTube turns louder uploads down to about −14 LUFS' },
  bilibili: { lufs: -14, tp: -1, note: 'no published target; −14 to −16 LUFS plays consistently' },
  douyin: { lufs: -14, tp: -1, note: 'no published target; phone speakers favour −14 LUFS' },
};

export function deliveryReport(l) {
  const rows = Object.entries(TARGETS).map(([k, t]) => {
    const ok = l.lufs != null && Math.abs(l.lufs - t.lufs) <= 2 && (l.truePeak ?? 0) <= t.tp + 0.05;
    return { platform: k, targetLufs: t.lufs, ok, note: t.note };
  });
  return { measured: l, platforms: rows };
}

/* ---------------- audition page ---------------- */

export function auditionPage(outDir, { video, stem, placements, title = 'SFX audition' }) {
  mkdirSync(outDir, { recursive: true });
  const rel = (p) => (isAbsolute(p) ? relative(outDir, p) : p).replace(/\\/g, '/');
  const cues = placements.map((p) => ({ id: p.id, t: p.t, action: p.action, sound: p.sound || '', decision: p.decision, gainDb: p.gainDb ?? null, note: p.note || '' }));
  const html = `<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title>
<style>
:root{--bg:#101114;--fg:#e8e8ea;--mute:#8a8d96;--acc:#ffcc4d;--card:#1b1d22}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:16px}
video{width:100%;background:#000;border-radius:8px}
.bar{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:12px 0}
button{background:var(--card);color:var(--fg);border:1px solid #333;border-radius:6px;padding:6px 12px;cursor:pointer}
button.on{border-color:var(--acc);color:var(--acc)}
table{width:100%;border-collapse:collapse}td,th{padding:6px;border-bottom:1px solid #26282e;text-align:left}
tr.silence td,tr.review td{color:var(--mute)}tr.now td{background:#2a2410}
input[type=checkbox]{transform:scale(1.2)}code{color:var(--acc)}
textarea{width:100%;height:90px;background:var(--card);color:var(--fg);border:1px solid #333;border-radius:6px}
</style>
<main>
<h1>${title}</h1>
<video id="v" src="${rel(video)}" controls preload="auto"></video>
<audio id="s" src="${rel(stem)}" preload="auto"></audio>
<div class="bar">
 <button id="ab" class="on">SFX：开</button>
 <label>SFX 电平 <input id="g" type="range" min="-12" max="6" step="1" value="0"> <span id="gv">0 dB</span></label>
 <span style="color:var(--mute)">A/B 时同一时刻切换；只听这一处时点表格里的时间。</span>
</div>
<table><thead><tr><th>保留</th><th>时间</th><th>ID</th><th>动作</th><th>音效</th><th>增益</th><th>说明</th></tr></thead><tbody id="tb"></tbody></table>
<h3>修改意见（复制给 agent：<code>revise</code>）</h3>
<textarea id="out" readonly></textarea>
</main>
<script>
const cues=${JSON.stringify(cues)};
const v=document.getElementById('v'),s=document.getElementById('s'),tb=document.getElementById('tb');
let on=true,trim=0;const kept={};
for(const c of cues){kept[c.id]=c.decision==='play';const tr=document.createElement('tr');tr.className=c.decision;tr.id='r-'+c.id;
tr.innerHTML='<td>'+(c.decision==='play'?'<input type=checkbox checked data-id="'+c.id+'">':c.decision)+'</td><td><a href="#" data-t="'+c.t+'">'+c.t.toFixed(2)+'s</a></td><td>'+c.id+'</td><td>'+c.action+'</td><td>'+c.sound+'</td><td>'+(c.gainDb??'')+'</td><td>'+c.note+'</td>';tb.appendChild(tr);}
tb.addEventListener('click',e=>{const t=e.target.dataset.t;if(t!=null){e.preventDefault();v.currentTime=Math.max(0,+t-1.5);v.play();}});
tb.addEventListener('change',e=>{const id=e.target.dataset.id;if(id){kept[id]=e.target.checked;dump();}});
function dump(){const ch=cues.filter(c=>c.decision==='play'&&!kept[c.id]).map(c=>({id:c.id,mute:true}));if(trim)ch.push({all:true,trimDb:trim});document.getElementById('out').value=JSON.stringify(ch,null,1);}
document.getElementById('ab').onclick=e=>{on=!on;e.target.classList.toggle('on',on);e.target.textContent='SFX：'+(on?'开':'关');s.muted=!on;};
document.getElementById('g').oninput=e=>{trim=+e.target.value;document.getElementById('gv').textContent=trim+' dB';s.volume=Math.min(1,Math.pow(10,Math.min(0,trim)/20));dump();};
function sync(){if(Math.abs(s.currentTime-v.currentTime)>0.06)s.currentTime=v.currentTime;}
v.addEventListener('play',()=>{sync();s.play();});v.addEventListener('pause',()=>s.pause());v.addEventListener('seeked',sync);
v.addEventListener('timeupdate',()=>{sync();const t=v.currentTime;for(const c of cues){const r=document.getElementById('r-'+c.id);r.classList.toggle('now',Math.abs(c.t-t)<0.4);}});
dump();
</script></html>`;
  const p = join(outDir, 'index.html');
  writeFileSync(p, html);
  return p;
}

/** Apply audition/revision changes: [{id, mute|gainDb|trimDb|sound|shiftFrames|lock}, {all:true, trimDb}] */
export function revise(sheet, changes) {
  const byId = new Map(sheet.cues.map((c) => [c.id, c]));
  const log = [];
  for (const ch of changes) {
    const targets = ch.all ? sheet.cues : ch.action ? sheet.cues.filter((c) => c.action === ch.action) : [byId.get(ch.id)].filter(Boolean);
    if (!targets.length) {
      log.push(`no cue matches ${JSON.stringify(ch)}`);
      continue;
    }
    for (const c of targets) {
      if (c.lock && !ch.unlock) {
        log.push(`${c.id} is locked; skipped`);
        continue;
      }
      if (ch.mute != null) c.mute = ch.mute;
      if (ch.sound) c.sound = ch.sound;
      if (ch.gainDb != null) c.gainDb = ch.gainDb;
      if (ch.trimDb) c.trimDb = (c.trimDb || 0) + ch.trimDb;
      if (ch.shiftFrames) c.shiftFrames = (c.shiftFrames || 0) + ch.shiftFrames;
      if (ch.lock != null) c.lock = ch.lock;
      if (ch.unlock) c.lock = false;
      log.push(`${c.id}: ${JSON.stringify(ch)}`);
    }
  }
  return log;
}
