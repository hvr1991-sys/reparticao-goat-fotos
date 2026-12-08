// Locate and drive FFmpeg. All audio decoding goes through here so the rest of the
// skill can work on plain Float32 PCM in JavaScript.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { homedir } from 'node:os';

let cached;

function works(bin) {
  try {
    const r = spawnSync(bin, ['-version'], { encoding: 'utf8', windowsHide: true });
    return r.status === 0;
  } catch {
    return false;
  }
}

/** Resolve ffmpeg/ffprobe: FFMPEG_PATH, then PATH, then common Windows installs. */
export function tools() {
  if (cached) return cached;
  const exe = process.platform === 'win32' ? '.exe' : '';
  const candidates = [];
  if (process.env.FFMPEG_PATH) candidates.push(process.env.FFMPEG_PATH);
  candidates.push('ffmpeg');
  if (process.platform === 'win32') {
    candidates.push(join(homedir(), 'scoop', 'apps', 'ffmpeg', 'current', 'bin', 'ffmpeg.exe'));
    candidates.push('C:/ProgramData/chocolatey/bin/ffmpeg.exe');
    candidates.push('C:/ffmpeg/bin/ffmpeg.exe');
  }
  for (const c of candidates) {
    if ((c === 'ffmpeg' || existsSync(c)) && works(c)) {
      const probe = c === 'ffmpeg' ? 'ffprobe' : join(dirname(c), 'ffprobe' + exe);
      cached = { ffmpeg: c, ffprobe: probe };
      return cached;
    }
  }
  throw new Error('FFmpeg not found. Install it or set FFMPEG_PATH to the ffmpeg executable.');
}

export function run(args, { binary = false, input } = {}) {
  const r = spawnSync(tools().ffmpeg, ['-hide_banner', '-nostdin', ...args], {
    encoding: binary ? 'buffer' : 'utf8',
    maxBuffer: 1 << 30,
    windowsHide: true,
    input,
  });
  if (r.status !== 0) {
    const err = binary ? r.stderr.toString('utf8') : r.stderr;
    throw new Error(`ffmpeg failed (${args.join(' ')}):\n${String(err).slice(-1500)}`);
  }
  return r;
}

export function probe(file) {
  const r = spawnSync(
    tools().ffprobe,
    ['-v', 'error', '-show_entries', 'format=duration:stream=codec_type,sample_rate,channels', '-of', 'json', file],
    { encoding: 'utf8', windowsHide: true },
  );
  if (r.status !== 0) throw new Error(`ffprobe failed on ${file}: ${r.stderr}`);
  const j = JSON.parse(r.stdout);
  const a = (j.streams || []).find((s) => s.codec_type === 'audio');
  return {
    duration: Number(j.format?.duration || 0),
    hasAudio: Boolean(a),
    hasVideo: (j.streams || []).some((s) => s.codec_type === 'video'),
    sampleRate: a ? Number(a.sample_rate) : 0,
    channels: a ? Number(a.channels) : 0,
  };
}

/**
 * Decode any media file to float PCM.
 * @returns {{sr:number, channels:Float32Array[]}}
 */
export function decode(file, { sr = 48000, channels = 2, start, duration, stream } = {}) {
  const args = [];
  if (start != null) args.push('-ss', String(start));
  if (duration != null) args.push('-t', String(duration));
  args.push('-i', file);
  if (stream != null) args.push('-map', `0:a:${stream}`);
  args.push('-vn', '-ac', String(channels), '-ar', String(sr), '-f', 'f32le', '-acodec', 'pcm_f32le', 'pipe:1');
  const r = run(args, { binary: true });
  const buf = r.stdout;
  const n = Math.floor(buf.length / 4 / channels);
  const view = new Float32Array(buf.buffer, buf.byteOffset, n * channels);
  const out = Array.from({ length: channels }, () => new Float32Array(n));
  for (let i = 0; i < n; i++) for (let c = 0; c < channels; c++) out[c][i] = view[i * channels + c];
  return { sr, channels: out };
}

/** Integrated loudness, true peak and loudness range of a whole file (EBU R128). */
export function loudness(file, { stream } = {}) {
  const args = ['-i', file];
  if (stream != null) args.push('-map', `0:a:${stream}`);
  args.push('-vn', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-');
  const r = run(args);
  const s = r.stderr;
  const summary = s.slice(s.lastIndexOf('Summary:'));
  const num = (re) => {
    const m = summary.match(re);
    return m ? Number(m[1]) : null;
  };
  return {
    lufs: num(/I:\s+(-?[\d.]+|-inf)\s+LUFS/),
    lra: num(/LRA:\s+(-?[\d.]+)\s+LU/),
    truePeak: num(/Peak:\s+(-?[\d.]+|-inf)\s+dBFS/),
  };
}

/** Encode PCM wav → mp3/ogg etc. */
export function encode(input, output, extra = []) {
  run(['-y', '-i', input, ...extra, output]);
}
