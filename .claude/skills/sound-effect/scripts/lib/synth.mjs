// Original procedural sound effects. Everything here is written from scratch for this
// skill and its output is released CC0, so a cue always has a licence-free fallback.
// Each kind is deterministic for a given seed; pass a different seed for a variant.

const SR = 48000;

function rng(seed = 1) {
  let s = (seed >>> 0) || 1;
  return () => {
    s ^= s << 13; s >>>= 0;
    s ^= s >> 17;
    s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}

/** Chamberlin state-variable filter, per-sample cutoff. mode: lp|bp|hp */
function svf(x, cutoff, q = 0.7, mode = 'bp') {
  const out = new Float32Array(x.length);
  let low = 0, band = 0;
  const damp = 1 / Math.max(0.5, q);
  for (let i = 0; i < x.length; i++) {
    const fc = typeof cutoff === 'function' ? cutoff(i / SR) : cutoff;
    // run at 2× oversampling (two iterations per sample) for stability at high cutoffs,
    // so the coefficient is computed for 2·SR
    const f = 2 * Math.sin((Math.PI * Math.min(fc, SR / 3)) / (2 * SR));
    for (let k = 0; k < 2; k++) {
      low += f * band;
      const high = x[i] - low - damp * band;
      band += f * high;
      if (k === 1) out[i] = mode === 'lp' ? low : mode === 'hp' ? high : band;
    }
  }
  return out;
}

const env = {
  // attack/decay exponential envelope
  ad: (t, a, d) => (t < a ? t / a : Math.exp(-(t - a) / d)),
  // smooth hump peaking at p (0..1 of length)
  hump: (t, len, p = 0.5, sharp = 2) => {
    const u = t / len;
    if (u <= 0 || u >= 1) return 0;
    return u < p ? Math.pow(u / p, sharp) : Math.pow((1 - u) / (1 - p), sharp);
  },
};

function buf(sec) {
  return new Float32Array(Math.max(1, Math.round(sec * SR)));
}

function noise(n, r) {
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) x[i] = r() * 2 - 1;
  return x;
}

function stereo(l, r = l) {
  return [l, r];
}

function normalize(chs, peakDb = -1) {
  let p = 0;
  for (const c of chs) for (const v of c) p = Math.max(p, Math.abs(v));
  const g = p > 0 ? Math.pow(10, peakDb / 20) / p : 1;
  for (const c of chs) for (let i = 0; i < c.length; i++) c[i] *= g;
  return chs;
}

function fadeOut(chs, sec = 0.01) {
  const n = Math.round(sec * SR);
  for (const c of chs) for (let i = 0; i < n && i < c.length; i++) c[c.length - 1 - i] *= i / n;
  return chs;
}

/* ---------- kinds ---------- */

function whoosh({ seed, dur = 0.6, pitch = 1, dir = 'down' }) {
  const r = rng(seed);
  const n = Math.round(dur * SR);
  const mk = (rr) => {
    const src = noise(n, rr);
    const lo = 350 * pitch, hi = 3200 * pitch;
    const cutoff = (t) => {
      const u = t / dur;
      const v = dir === 'up' ? u : 1 - Math.abs(u - 0.45) * 1.6;
      return lo + (hi - lo) * Math.max(0, Math.min(1, v));
    };
    // two band-pass stages (4-pole) plus a gentle top cut: air, not hiss
    const y = svf(svf(svf(src, cutoff, 1.3, 'bp'), cutoff, 1.3, 'bp'), 7000, 0.7, 'lp');
    for (let i = 0; i < n; i++) y[i] *= env.hump(i / SR, dur, dir === 'up' ? 0.8 : 0.42, 1.8);
    return y;
  };
  const l = mk(r), rr = mk(rng(seed * 7 + 3));
  // pan sweep left → right for motion
  for (let i = 0; i < n; i++) {
    const p = i / n;
    l[i] *= 1.15 - p * 0.5;
    rr[i] *= 0.65 + p * 0.5;
  }
  return normalize(fadeOut([l, rr]), -1);
}

function swish({ seed, dur = 0.25, pitch = 1 }) {
  return whoosh({ seed, dur, pitch: pitch * 1.6 });
}

function pop({ seed, pitch = 1 }) {
  const r = rng(seed);
  const dur = 0.12;
  const x = buf(dur);
  let ph = 0;
  const f0 = (900 + r() * 120) * pitch;
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    const f = f0 * Math.exp(-t * 28) + 180 * pitch;
    ph += (2 * Math.PI * f) / SR;
    x[i] = Math.sin(ph) * env.ad(t, 0.0015, 0.028);
  }
  // tiny click on the front
  const c = svf(noise(Math.round(0.004 * SR), r), 4000, 0.8, 'hp');
  for (let i = 0; i < c.length; i++) x[i] += c[i] * 0.25 * (1 - i / c.length);
  return normalize(fadeOut(stereo(x, Float32Array.from(x))), -1);
}

function click({ seed, pitch = 1, soft = false }) {
  const r = rng(seed);
  const dur = 0.06;
  const n = Math.round(dur * SR);
  const ex = noise(n, r);
  for (let i = 0; i < n; i++) ex[i] *= env.ad(i / SR, 0.0004, soft ? 0.004 : 0.0022);
  const body = svf(ex, (soft ? 1800 : 3200) * pitch, 6, 'bp');
  const air = svf(ex, 7000, 0.7, 'hp');
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) x[i] = body[i] * 0.9 + air[i] * (soft ? 0.08 : 0.3);
  return normalize(fadeOut(stereo(x, Float32Array.from(x)), 0.005), -1);
}

function tick(o) {
  return click({ ...o, pitch: (o.pitch || 1) * 1.5, soft: true });
}

function key({ seed, pitch = 1 }) {
  // a keyboard keystroke: bottom-out thock + light rattle
  const r = rng(seed);
  const n = Math.round(0.09 * SR);
  const ex = noise(n, r);
  for (let i = 0; i < n; i++) ex[i] *= env.ad(i / SR, 0.0005, 0.006);
  const thock = svf(ex, (420 + r() * 60) * pitch, 4, 'bp');
  const clack = svf(ex, (2600 + r() * 600) * pitch, 3, 'bp');
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) x[i] = thock[i] * 1.2 + clack[i] * 0.55;
  return normalize(fadeOut(stereo(x, Float32Array.from(x)), 0.01), -1);
}

function typing({ seed, dur = 1.6, rate = 11 }) {
  const r = rng(seed);
  const n = Math.round(dur * SR);
  const l = new Float32Array(n), rr = new Float32Array(n);
  let t = 0.01;
  let k = 0;
  while (t < dur - 0.1) {
    const [a] = key({ seed: seed * 31 + k++, pitch: 0.9 + r() * 0.25 });
    const g = 0.55 + r() * 0.45;
    const pan = 0.35 + r() * 0.3;
    const o = Math.round(t * SR);
    for (let i = 0; i < a.length && o + i < n; i++) {
      l[o + i] += a[i] * g * (1 - pan);
      rr[o + i] += a[i] * g * pan;
    }
    t += (1 / rate) * (0.55 + r() * 0.9) + (r() < 0.08 ? 0.18 : 0);
  }
  return normalize(fadeOut([l, rr], 0.03), -1);
}

function riser({ seed, dur = 2, pitch = 1 }) {
  const r = rng(seed);
  const n = Math.round(dur * SR);
  const sweep = (t) => 400 + 5200 * Math.pow(t / dur, 2) * pitch;
  const nz = svf(svf(noise(n, r), sweep, 2.2, 'bp'), sweep, 2.2, 'bp');
  const x = new Float32Array(n);
  let ph1 = 0, ph2 = 0;
  for (let i = 0; i < n; i++) {
    const u = i / n;
    const f = (110 + 660 * u * u) * pitch;
    ph1 += (2 * Math.PI * f) / SR;
    ph2 += (2 * Math.PI * f * 1.007) / SR;
    const tone = (Math.sin(ph1) + Math.sin(ph2)) * 0.25;
    x[i] = (nz[i] * 0.8 + tone) * Math.pow(u, 1.6);
  }
  // hard stop at the top, like a trailer riser cut on the hit
  return normalize(fadeOut(stereo(x, Float32Array.from(x)), 0.006), -1);
}

function impact({ seed, pitch = 1, size = 1 }) {
  const r = rng(seed);
  const dur = 1.4 * size;
  const n = Math.round(dur * SR);
  const x = new Float32Array(n);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    const f = (55 + 90 * Math.exp(-t * 18)) * pitch;
    ph += (2 * Math.PI * f) / SR;
    x[i] = Math.tanh(Math.sin(ph) * 1.8) * env.ad(t, 0.002, 0.32 * size);
  }
  const crack = svf(noise(Math.round(0.08 * SR), r), 2200, 0.9, 'bp');
  for (let i = 0; i < crack.length; i++) x[i] += crack[i] * 0.6 * Math.exp(-(i / SR) / 0.015);
  const tail = svf(noise(n, r), 900, 0.6, 'lp');
  for (let i = 0; i < n; i++) x[i] += tail[i] * 0.12 * Math.exp(-(i / SR) / (0.25 * size));
  return normalize(fadeOut(stereo(x, Float32Array.from(x)), 0.05), -1);
}

function thud({ seed, pitch = 1 }) {
  return impact({ seed, pitch: pitch * 1.6, size: 0.35 });
}

function ding({ seed, pitch = 1 }) {
  // soft FM bell — use sparingly (see references/spotting.md)
  const dur = 1.2;
  const n = Math.round(dur * SR);
  const x = new Float32Array(n);
  const fc = 1320 * pitch, fm = fc * 1.4;
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    const idx = 2.2 * Math.exp(-t * 6);
    x[i] = Math.sin(2 * Math.PI * fc * t + idx * Math.sin(2 * Math.PI * fm * t)) * env.ad(t, 0.002, 0.35);
  }
  return normalize(fadeOut(stereo(x, Float32Array.from(x)), 0.05), -3);
}

function glitch({ seed, dur = 0.35 }) {
  const r = rng(seed);
  const n = Math.round(dur * SR);
  const l = new Float32Array(n), rr = new Float32Array(n);
  let i = 0;
  while (i < n) {
    const len = Math.round((0.008 + r() * 0.04) * SR);
    const kind = r();
    const f = 200 + r() * 3000;
    const crush = 2 + Math.floor(r() * 10);
    let hold = 0;
    for (let k = 0; k < len && i < n; k++, i++) {
      let v;
      if (kind < 0.4) v = Math.sign(Math.sin((2 * Math.PI * f * k) / SR)) * 0.6;
      else if (kind < 0.8) v = (k % crush === 0 ? (hold = r() * 2 - 1) : hold) * 0.7;
      else v = 0;
      l[i] = v * (r() < 0.5 ? 1 : 0.4);
      rr[i] = v * (r() < 0.5 ? 1 : 0.4);
    }
  }
  return normalize(fadeOut([l, rr], 0.01), -2);
}

function shutter({ seed }) {
  const [a] = click({ seed, pitch: 0.8 });
  const [b] = click({ seed: seed + 1, pitch: 1.1 });
  const n = Math.round(0.16 * SR);
  const x = new Float32Array(n);
  for (let i = 0; i < a.length; i++) x[i] += a[i];
  const o = Math.round(0.07 * SR);
  for (let i = 0; i < b.length && o + i < n; i++) x[o + i] += b[i] * 0.8;
  return normalize(stereo(x, Float32Array.from(x)), -1);
}

function sparkle({ seed, dur = 0.8 }) {
  const r = rng(seed);
  const n = Math.round(dur * SR);
  const l = new Float32Array(n), rr = new Float32Array(n);
  for (let k = 0; k < 14; k++) {
    const t0 = r() * (dur - 0.2);
    const f = 2600 + r() * 3400;
    const pan = r();
    const o = Math.round(t0 * SR);
    for (let i = 0; i < 0.18 * SR && o + i < n; i++) {
      const t = i / SR;
      const v = Math.sin(2 * Math.PI * f * t) * env.ad(t, 0.001, 0.04) * (1 - t0 / dur) * 0.5;
      l[o + i] += v * (1 - pan);
      rr[o + i] += v * pan;
    }
  }
  return normalize(fadeOut([l, rr]), -2);
}

export const KINDS = {
  whoosh: { fn: whoosh, desc: 'band-passed air sweep with a left→right pan; scene cuts, a large card moving fast' },
  'whoosh-up': { fn: (o) => whoosh({ ...o, dir: 'up' }), desc: 'rising sweep peaking late; something lifts or flies up' },
  swish: { fn: swish, desc: 'short bright whoosh; a small element sliding in' },
  pop: { fn: pop, desc: 'pitched bubble pop; a badge, chip, icon or number landing' },
  click: { fn: click, desc: 'crisp mouse-style click; a real cursor click on screen' },
  'click-soft': { fn: (o) => click({ ...o, soft: true }), desc: 'damped click; repeated or quiet UI presses' },
  tick: { fn: tick, desc: 'very light tick; text arriving line by line, a list item' },
  key: { fn: key, desc: 'single keyboard keystroke' },
  typing: { fn: typing, desc: 'a run of keystrokes (dur, rate); text being typed on screen' },
  riser: { fn: riser, desc: 'noise+tone build ending on a hard stop (dur); lead into the payoff, once per film' },
  impact: { fn: impact, desc: 'deep cinematic hit with a tail; the payoff or the mark' },
  thud: { fn: thud, desc: 'short low thump; a title or stamp settling' },
  ding: { fn: ding, desc: 'soft FM bell; a notification arriving (use sparingly)' },
  glitch: { fn: glitch, desc: 'digital stutter; an error, a tech/AI transition' },
  shutter: { fn: shutter, desc: 'camera shutter double click; a screenshot being taken' },
  sparkle: { fn: sparkle, desc: 'scattered high pings; a magic/AI "generated" reveal' },
};

/** @returns {{sr:number, channels:Float32Array[]}} */
export function synth(kind, opts = {}) {
  const k = KINDS[kind];
  if (!k) throw new Error(`Unknown synth kind "${kind}". Known: ${Object.keys(KINDS).join(', ')}`);
  const o = { seed: 1, ...opts };
  for (const key of ['dur', 'pitch', 'rate', 'seed', 'size']) if (o[key] != null) o[key] = Number(o[key]);
  return { sr: SR, channels: k.fn(o) };
}
