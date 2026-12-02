// Small DSP helpers. The agent cannot listen, so every decision about level,
// timing and masking is backed by one of these measurements.

export const db = (x) => (x > 0 ? 20 * Math.log10(x) : -Infinity);
export const fromDb = (d) => Math.pow(10, d / 20);
export const round = (x, n = 2) => (Number.isFinite(x) ? Math.round(x * 10 ** n) / 10 ** n : x);

/** Mono fold of a multichannel buffer. */
export function mono(channels) {
  if (channels.length === 1) return channels[0];
  const n = channels[0].length;
  const out = new Float32Array(n);
  for (let c = 0; c < channels.length; c++) for (let i = 0; i < n; i++) out[i] += channels[c][i] / channels.length;
  return out;
}

export function peak(channels) {
  let p = 0;
  for (const ch of channels) for (let i = 0; i < ch.length; i++) p = Math.max(p, Math.abs(ch[i]));
  return p;
}

/** RMS per hop-sized window. Returns Float32Array of linear RMS values. */
export function rmsEnvelope(x, sr, winSec = 0.05, hopSec = 0.01) {
  const win = Math.max(1, Math.round(winSec * sr));
  const hop = Math.max(1, Math.round(hopSec * sr));
  const frames = Math.max(1, Math.floor((x.length - win) / hop) + 1);
  const out = new Float32Array(frames);
  // prefix sums of squares for O(n)
  const ps = new Float64Array(x.length + 1);
  for (let i = 0; i < x.length; i++) ps[i + 1] = ps[i] + x[i] * x[i];
  for (let f = 0; f < frames; f++) {
    const a = f * hop;
    const b = Math.min(x.length, a + win);
    out[f] = Math.sqrt((ps[b] - ps[a]) / Math.max(1, b - a));
  }
  return { env: out, hopSec: hop / sr, winSec: win / sr };
}

/**
 * "Active level": RMS of the loudest window (default 100 ms) in dBFS, and when it happens.
 * Used to normalize short effects so a click and a whoosh sit at comparable loudness,
 * and to find the hit point (the moment the picture should line up with).
 */
export function activeLevel(channels, sr, winSec = 0.1) {
  const m = mono(channels);
  const { env, hopSec, winSec: w } = rmsEnvelope(m, sr, winSec, 0.005);
  let best = 0;
  let at = 0;
  for (let i = 0; i < env.length; i++) if (env[i] > best) ((best = env[i]), (at = i));
  // Hit = first sample inside the loudest window that reaches 50% of the window's peak amplitude:
  const a = Math.round(at * hopSec * sr);
  const b = Math.min(m.length, a + Math.round(w * sr));
  let pk = 0;
  for (let i = a; i < b; i++) pk = Math.max(pk, Math.abs(m[i]));
  let hit = a;
  for (let i = a; i < b; i++) if (Math.abs(m[i]) >= pk * 0.5) {
    hit = i;
    break;
  }
  return { activeDb: db(best), hitSec: hit / sr };
}

/** Time of first sample above threshold (dBFS) — the audible start. */
export function onset(channels, sr, thresholdDb = -45) {
  const t = fromDb(thresholdDb);
  const n = channels[0].length;
  for (let i = 0; i < n; i++) for (const ch of channels) if (Math.abs(ch[i]) >= t) return i / sr;
  return 0;
}

/** Time of the last sample above threshold. */
export function offset(channels, sr, thresholdDb = -60) {
  const t = fromDb(thresholdDb);
  for (let i = channels[0].length - 1; i >= 0; i--) for (const ch of channels) if (Math.abs(ch[i]) >= t) return (i + 1) / sr;
  return 0;
}

/** RBJ biquad band-pass (constant 0 dB peak gain). */
export function bandpass(x, sr, lo, hi) {
  const f0 = Math.sqrt(lo * hi);
  const bw = Math.log2(hi / lo);
  const w0 = (2 * Math.PI * f0) / sr;
  const alpha = Math.sin(w0) * Math.sinh(((Math.LN2 / 2) * bw * w0) / Math.sin(w0));
  const b0 = alpha, b1 = 0, b2 = -alpha;
  const a0 = 1 + alpha, a1 = -2 * Math.cos(w0), a2 = 1 - alpha;
  const out = new Float32Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) {
    const y = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = y;
    out[i] = y;
  }
  return out;
}

/** RMS (dBFS) of x between t0 and t1 seconds. */
export function windowDb(x, sr, t0, t1) {
  const a = Math.max(0, Math.floor(t0 * sr));
  const b = Math.min(x.length, Math.ceil(t1 * sr));
  if (b <= a) return -Infinity;
  let s = 0;
  for (let i = a; i < b; i++) s += x[i] * x[i];
  return db(Math.sqrt(s / (b - a)));
}

/**
 * Speech activity from a voice-only track: returns [start,end] spans where the
 * 50 ms RMS stays above (loudest level − 30 dB), merged across gaps < 0.25 s.
 */
export function speechSpans(x, sr) {
  const { env, hopSec } = rmsEnvelope(x, sr, 0.05, 0.01);
  let mx = 0;
  for (const v of env) mx = Math.max(mx, v);
  const thr = mx * fromDb(-30);
  const spans = [];
  let s = -1;
  for (let i = 0; i < env.length; i++) {
    const on = env[i] > thr;
    if (on && s < 0) s = i;
    if (!on && s >= 0) {
      spans.push([s * hopSec, i * hopSec]);
      s = -1;
    }
  }
  if (s >= 0) spans.push([s * hopSec, env.length * hopSec]);
  const merged = [];
  for (const sp of spans) {
    const last = merged[merged.length - 1];
    if (last && sp[0] - last[1] < 0.25) last[1] = sp[1];
    else merged.push([...sp]);
  }
  return merged.filter(([a, b]) => b - a > 0.08);
}
