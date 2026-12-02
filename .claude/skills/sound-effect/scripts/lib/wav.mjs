// Minimal WAV writer (PCM 16/24-bit) for rendered stems and synthesized sounds.
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

/**
 * @param {string} path
 * @param {Float32Array[]} channels
 * @param {number} sr
 * @param {16|24} bits
 */
export function writeWav(path, channels, sr, bits = 24) {
  const nch = channels.length;
  const n = channels[0].length;
  const bps = bits / 8;
  const dataLen = n * nch * bps;
  const buf = Buffer.alloc(44 + dataLen);
  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + dataLen, 4);
  buf.write('WAVE', 8);
  buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(nch, 22);
  buf.writeUInt32LE(sr, 24);
  buf.writeUInt32LE(sr * nch * bps, 28);
  buf.writeUInt16LE(nch * bps, 32);
  buf.writeUInt16LE(bits, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(dataLen, 40);
  let o = 44;
  const max = bits === 16 ? 32767 : 8388607;
  for (let i = 0; i < n; i++) {
    for (let c = 0; c < nch; c++) {
      let v = channels[c][i];
      if (!Number.isFinite(v)) v = 0;
      v = Math.max(-1, Math.min(1, v));
      const q = Math.round(v * max);
      if (bits === 16) buf.writeInt16LE(q, o);
      else buf.writeIntLE(q, o, 3);
      o += bps;
    }
  }
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, buf);
}
