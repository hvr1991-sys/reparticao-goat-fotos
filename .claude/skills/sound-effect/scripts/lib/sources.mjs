// Where sounds come from. Every adapter returns candidates in one shape so the agent
// can compare them, and every candidate carries its licence so nothing unlicensed
// ever reaches a project.
//
// Candidate: { ref, source, id, title, creator, duration, license, licenseUrl,
//              landingUrl, downloadUrl, attribution, needsCredit, tags[] }
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join, extname, basename, relative } from 'node:path';
import { homedir } from 'node:os';
import { probe } from './ffmpeg.mjs';

const UA = 'sound-effect-skill/1.0 (+https://github.com/flower0wine/sound-effect)';
export const CACHE = process.env.SOUND_EFFECT_CACHE || join(homedir(), '.cache', 'sound-effect');

async function getJson(url, headers = {}) {
  const r = await fetch(url, { headers: { 'User-Agent': UA, ...headers } });
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} for ${url.replace(/token=[^&]+/, 'token=***')}`);
  return r.json();
}

async function getText(url) {
  const r = await fetch(url, { headers: { 'User-Agent': UA } });
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} for ${url}`);
  return r.text();
}

export async function download(url, dest, headers = {}) {
  const r = await fetch(url, { headers: { 'User-Agent': UA, ...headers }, redirect: 'follow' });
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} downloading ${url}`);
  const b = Buffer.from(await r.arrayBuffer());
  if (b.length < 100) throw new Error(`Download from ${url} was only ${b.length} bytes`);
  writeFileSync(dest, b);
  return dest;
}

/* ---------------- licences ---------------- */

// Only licences that allow commercial video use. NC, ND and SA never enter a project
// (SA would bind the whole video; ND forbids trimming).
export const LICENSES = {
  cc0: { name: 'CC0 1.0', credit: false, url: 'https://creativecommons.org/publicdomain/zero/1.0/' },
  pdm: { name: 'Public Domain Mark', credit: false, url: 'https://creativecommons.org/publicdomain/mark/1.0/' },
  by: { name: 'CC BY', credit: true, url: 'https://creativecommons.org/licenses/by/4.0/' },
  mixkit: { name: 'Mixkit Sound Effects Free License', credit: false, url: 'https://mixkit.co/license/#sfxFree' },
  pixabay: { name: 'Pixabay Content License', credit: false, url: 'https://pixabay.com/service/license-summary/' },
  elevenlabs: { name: 'ElevenLabs generated (commercial use requires a paid plan)', credit: false, url: 'https://elevenlabs.io/terms-of-use' },
  sonniss: { name: 'Sonniss GDC bundle licence (royalty-free, no attribution)', credit: false, url: 'https://sonniss.com/gameaudiogdc' },
  lumina: { name: 'Lumina Open Game Audio License 1.0 (use in videos; no redistribution as a pack)', credit: false, url: 'https://github.com/LuminaBench/lumina-sfx/blob/main/LICENSE' },
  original: { name: 'CC0 1.0 (original synthesis, sound-effect skill)', credit: false, url: 'https://creativecommons.org/publicdomain/zero/1.0/' },
  own: { name: 'Owned by the creator', credit: false, url: '' },
};

/* ---------------- Openverse (no key; mostly Freesound + Wikimedia) ---------------- */

async function openverse(query, { limit = 12, maxDur = 8 } = {}) {
  const u = new URL('https://api.openverse.org/v1/audio/');
  u.searchParams.set('q', query);
  u.searchParams.set('license', 'cc0,pdm,by');
  u.searchParams.set('page_size', String(Math.min(50, limit * 3)));
  const j = await getJson(u.toString());
  return (j.results || [])
    .map((x) => {
      const lic = String(x.license || '').toLowerCase();
      if (!['cc0', 'pdm', 'by'].includes(lic)) return null;
      return {
        ref: `openverse:${x.id}`,
        source: 'openverse',
        id: x.id,
        title: x.title,
        creator: x.creator,
        duration: x.duration ? x.duration / 1000 : null,
        license: lic,
        licenseUrl: x.license_url,
        landingUrl: x.foreign_landing_url,
        downloadUrl: x.url,
        attribution: x.attribution,
        needsCredit: lic === 'by',
        provider: x.provider,
        tags: (x.tags || []).map((t) => t.name),
      };
    })
    .filter(Boolean)
    .filter((c) => c.duration == null || c.duration <= maxDur)
    .slice(0, limit);
}

async function openverseGet(id) {
  const c = await getJson(`https://api.openverse.org/v1/audio/${encodeURIComponent(id)}/`);
  const lic = String(c.license || '').toLowerCase();
  if (!['cc0', 'pdm', 'by'].includes(lic)) throw new Error(`Openverse ${id} is ${lic}; only CC0/PDM/BY are allowed`);
  return {
    ref: `openverse:${c.id}`, source: 'openverse', id: c.id, title: c.title, creator: c.creator,
    duration: c.duration ? c.duration / 1000 : null, license: lic, licenseUrl: c.license_url,
    landingUrl: c.foreign_landing_url, downloadUrl: c.url, attribution: c.attribution, needsCredit: lic === 'by',
  };
}

/* ---------------- Freesound (FREESOUND_API_KEY; HQ previews) ---------------- */

function fsLicense(url = '') {
  if (/publicdomain\/zero/.test(url)) return 'cc0';
  if (/licenses\/by\/\d/.test(url)) return 'by';
  return null; // by-nc, sampling+ … rejected
}

async function freesound(query, { limit = 12, maxDur = 8 } = {}) {
  const key = process.env.FREESOUND_API_KEY;
  if (!key) throw new Error('FREESOUND_API_KEY is not set (free key: https://freesound.org/apiv2/apply)');
  const fields = 'id,name,username,license,duration,previews,url,num_downloads,avg_rating,tags';
  const filter = `duration:[0 TO ${maxDur}] license:("Creative Commons 0" OR "Attribution")`;
  const qs = `query=${encodeURIComponent(query)}&filter=${encodeURIComponent(filter)}&fields=${fields}&page_size=${Math.min(50, limit * 2)}&sort=score&token=${key}`;
  let j;
  try {
    j = await getJson(`https://freesound.org/apiv2/search/text/?${qs}`);
  } catch (e) {
    j = await getJson(`https://freesound.org/apiv2/search/?${qs}`);
  }
  return (j.results || [])
    .map((x) => {
      const lic = fsLicense(x.license);
      if (!lic) return null;
      return {
        ref: `freesound:${x.id}`,
        source: 'freesound',
        id: String(x.id),
        title: x.name,
        creator: x.username,
        duration: x.duration,
        license: lic,
        licenseUrl: x.license,
        landingUrl: x.url,
        downloadUrl: x.previews?.['preview-hq-mp3'],
        attribution: `"${x.name}" by ${x.username} (${x.url}) is licensed under ${lic === 'cc0' ? 'CC0 1.0' : 'CC BY 4.0'}`,
        needsCredit: lic === 'by',
        downloads: x.num_downloads,
        rating: x.avg_rating,
        tags: x.tags || [],
      };
    })
    .filter(Boolean)
    .slice(0, limit);
}

async function freesoundGet(id) {
  const key = process.env.FREESOUND_API_KEY;
  if (!key) throw new Error('FREESOUND_API_KEY is not set');
  const x = await getJson(`https://freesound.org/apiv2/sounds/${id}/?fields=id,name,username,license,duration,previews,url&token=${key}`);
  const lic = fsLicense(x.license);
  if (!lic) throw new Error(`Freesound ${id} licence ${x.license} is not allowed (CC0 or CC BY only)`);
  return {
    ref: `freesound:${x.id}`, source: 'freesound', id: String(x.id), title: x.name, creator: x.username,
    duration: x.duration, license: lic, licenseUrl: x.license, landingUrl: x.url,
    downloadUrl: x.previews?.['preview-hq-mp3'],
    attribution: `"${x.name}" by ${x.username} (${x.url}) is licensed under ${lic === 'cc0' ? 'CC0 1.0' : 'CC BY 4.0'}`,
    needsCredit: lic === 'by',
  };
}

/* ---------------- Mixkit (no key; free licence, no attribution, no redistribution) ---------------- */

const MIXKIT_CAT = join(CACHE, 'mixkit-catalog.json');

function parseMixkit(html) {
  const out = [];
  const re = /data-audio-player-item-id-value="(\d+)"[\s\S]*?item-grid-card__title">\s*([^<]+?)\s*<\/h2>([\s\S]*?)data-test-id="duration">\s*([\d:]+)/g;
  let m;
  while ((m = re.exec(html))) {
    const tags = [...m[3].matchAll(/href="\/free-sound-effects\/([a-z0-9-]+)\/"/g)].map((t) => t[1]);
    const [mm, ss] = m[4].split(':').map(Number);
    out.push({ id: m[1], title: m[2].replace(/&amp;/g, '&').replace(/&#39;/g, "'"), tags, duration: mm * 60 + ss });
  }
  return out;
}

function mixkitCandidate(x) {
  return {
    ref: `mixkit:${x.id}`,
    source: 'mixkit',
    id: x.id,
    title: x.title,
    creator: 'Mixkit',
    duration: x.duration,
    license: 'mixkit',
    licenseUrl: LICENSES.mixkit.url,
    landingUrl: `https://mixkit.co/free-sound-effects/${x.tags?.[0] || ''}`,
    downloadUrl: `https://assets.mixkit.co/active_storage/sfx/${x.id}/${x.id}.wav`,
    previewUrl: `https://assets.mixkit.co/active_storage/sfx/${x.id}/${x.id}-preview.mp3`,
    attribution: `"${x.title}" from Mixkit (Sound Effects Free License)`,
    needsCredit: false,
    tags: x.tags || [],
  };
}

function loadMixkitCatalog() {
  try {
    return JSON.parse(readFileSync(MIXKIT_CAT, 'utf8'));
  } catch {
    return {};
  }
}

/** Crawl Mixkit category pages (most popular first) into the local catalog cache. */
export async function mixkitCrawl(categories, pages = 2) {
  const cat = loadMixkitCatalog();
  const report = {};
  for (const c of categories) {
    let n = 0;
    for (let p = 1; p <= pages; p++) {
      const url = `https://mixkit.co/free-sound-effects/${c}/` + (p > 1 ? `?page=${p}` : '');
      let html;
      try {
        html = await getText(url);
      } catch {
        break;
      }
      const items = parseMixkit(html);
      if (!items.length) break;
      for (const it of items) {
        const e = (cat[it.id] ||= { ...it, cats: {} });
        e.title = it.title;
        e.tags = [...new Set([...(e.tags || []), ...it.tags])];
        e.cats[c] = n++;
      }
      await new Promise((r) => setTimeout(r, 1200));
    }
    report[c] = n;
  }
  mkdirSync(CACHE, { recursive: true });
  writeFileSync(MIXKIT_CAT, JSON.stringify(cat));
  return report;
}

// Whole-word match (a long query word may also match as a prefix: "whoosh" ↔ "whooshes").
// Title words count double; a result must match every query word to rank first.
function score(title, words, extra = '') {
  const tw = title.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  const ew = extra.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  const hit = (list, w) => list.some((x) => x === w || (w.length >= 4 && (x.startsWith(w) || w.startsWith(x)) && x.length >= 4));
  let s = 0;
  let all = true;
  for (const w of words) {
    if (hit(tw, w)) s += 2;
    else if (hit(ew, w)) s += 1;
    else all = false;
  }
  return s && all ? s + 10 : s;
}

async function mixkit(query, { limit = 12, maxDur = 8 } = {}) {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  // live site search first; it ranks by popularity which is what editors actually use
  let live = [];
  try {
    live = parseMixkit(await getText(`https://mixkit.co/free-sound-effects/?q=${encodeURIComponent(query)}`));
  } catch {}
  const cat = loadMixkitCatalog();
  for (const it of live) cat[it.id] ||= { ...it, cats: {} };
  const pool = new Map();
  // popularity: position on Mixkit's own search page, else best rank inside a crawled category
  const liveRank = new Map(live.map((it, i) => [it.id, i]));
  const pop = (it) => Math.min(liveRank.get(it.id) ?? 999, ...Object.values(cat[it.id]?.cats || {}).map((r) => r + 5));
  for (const it of [...live, ...Object.values(cat)]) {
    const s = score(it.title, words, (it.tags || []).join(' '));
    if (s > 0 && !pool.has(it.id)) pool.set(it.id, { it, s, p: pop(it) });
  }
  return [...pool.values()]
    .sort((a, b) => b.s - a.s || a.p - b.p)
    .map((x) => x.it)
    .filter((x) => !x.duration || x.duration <= maxDur + 1)
    .slice(0, limit)
    .map(mixkitCandidate);
}

async function mixkitGet(id) {
  const cat = loadMixkitCatalog();
  const it = cat[id] || { id, title: `Mixkit ${id}`, tags: [] };
  return mixkitCandidate(it);
}

/* ---------------- local library (the creator's own folders) ---------------- */

const AUDIO = new Set(['.wav', '.mp3', '.ogg', '.flac', '.m4a', '.aif', '.aiff', '.opus']);

function walk(dir, out = []) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) walk(p, out);
    else if (AUDIO.has(extname(name).toLowerCase())) out.push(p);
  }
  return out;
}

/** Index a folder of sounds the creator owns or licensed (e.g. a bought pack, Sonniss GDC bundle). */
export function indexLibrary(dir, { license = 'own', creator = '' } = {}) {
  const files = walk(dir);
  const items = files.map((f) => {
    let duration = null;
    try {
      duration = probe(f).duration;
    } catch {}
    const rel = relative(dir, f).replace(/\\/g, '/');
    return { id: rel, title: basename(f, extname(f)), path: f, words: rel.toLowerCase().replace(/[_\-/.]+/g, ' '), duration };
  });
  const idx = { dir, license, creator, items };
  writeFileSync(join(dir, 'sound-effect-index.json'), JSON.stringify(idx, null, 1));
  return idx;
}

function libraries() {
  const dirs = (process.env.SOUND_EFFECT_LIBRARY || '').split(/[;,]/).filter(Boolean);
  return dirs
    .map((d) => {
      const p = join(d, 'sound-effect-index.json');
      return existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : null;
    })
    .filter(Boolean);
}

async function local(query, { limit = 12 } = {}) {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  const out = [];
  for (const lib of libraries()) {
    for (const it of lib.items) {
      const s = score(it.title, words, it.words);
      if (s > 0) out.push({ s, c: localCandidate(lib, it) });
    }
  }
  return out.sort((a, b) => b.s - a.s).slice(0, limit).map((x) => x.c);
}

function localCandidate(lib, it) {
  return {
    ref: `local:${it.path}`, source: 'local', id: it.path, title: it.title, creator: lib.creator,
    duration: it.duration, license: lib.license, licenseUrl: LICENSES[lib.license]?.url || '',
    landingUrl: '', downloadUrl: null, path: it.path, attribution: lib.creator ? `"${it.title}" by ${lib.creator}` : '',
    needsCredit: lib.license === 'by',
  };
}

/* ---------------- registry ---------------- */

export const SEARCHERS = { mixkit, openverse, freesound, local };

export async function search(query, { sources = ['local', 'mixkit', 'openverse', 'freesound'], ...opts } = {}) {
  const results = [];
  const errors = {};
  for (const s of sources) {
    if (s === 'freesound' && !process.env.FREESOUND_API_KEY) {
      errors.freesound = 'skipped: FREESOUND_API_KEY not set';
      continue;
    }
    try {
      results.push(...(await SEARCHERS[s](query, opts)));
    } catch (e) {
      errors[s] = e.message;
    }
  }
  return { results, errors };
}

/** Resolve "source:id" to a full candidate (with licence re-checked at the source). */
export async function resolveRef(ref) {
  const i = ref.indexOf(':');
  const source = ref.slice(0, i);
  const id = ref.slice(i + 1);
  if (source === 'openverse') return openverseGet(id);
  if (source === 'freesound') return freesoundGet(id);
  if (source === 'mixkit') return mixkitGet(id);
  if (source === 'local') {
    for (const lib of libraries()) {
      const it = lib.items.find((x) => x.path === id);
      if (it) return localCandidate(lib, it);
    }
    if (existsSync(id)) return { ref, source: 'local', id, title: basename(id, extname(id)), path: id, license: 'own', needsCredit: false };
    throw new Error(`Local file not found: ${id}`);
  }
  if (source === 'file') {
    // an arbitrary file the creator supplies; licence must be passed with --license
    return { ref, source: 'file', id, title: basename(id, extname(id)), path: id, license: null, needsCredit: false };
  }
  throw new Error(`Unknown source "${source}" in ${ref}`);
}

/* ---------------- ElevenLabs text-to-SFX (paid; plan first, execute on approval) ---------------- */

export function elevenPlan({ prompt, duration, loop = false, influence = 0.3 }) {
  return {
    provider: 'elevenlabs',
    model: 'eleven_text_to_sound_v2',
    prompt,
    duration_seconds: duration ?? null,
    loop,
    prompt_influence: influence,
    note: 'Uses ElevenLabs credits. Commercial use of the output requires a paid ElevenLabs plan.',
  };
}

export async function elevenGenerate(plan, dest) {
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) throw new Error('ELEVENLABS_API_KEY is not set');
  const body = { text: plan.prompt, model_id: plan.model, prompt_influence: plan.prompt_influence, loop: plan.loop };
  if (plan.duration_seconds) body.duration_seconds = plan.duration_seconds;
  const r = await fetch('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192', {
    method: 'POST',
    headers: { 'xi-api-key': key, 'Content-Type': 'application/json', 'User-Agent': UA },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`ElevenLabs ${r.status}: ${(await r.text()).slice(0, 400)}`);
  writeFileSync(dest, Buffer.from(await r.arrayBuffer()));
  return dest;
}
