const fs = require('fs');
const zlib = require('zlib');

const src = process.argv[2];
const dst = process.argv[3];
const buf = fs.readFileSync(src);

// zstd 帧魔数 28 B5 2F FD（小端）
const magic = Buffer.from([0x28, 0xb5, 0x2f, 0xfd]);
let offsets = [];
let i = 0;
while (true) {
  const k = buf.indexOf(magic, i);
  if (k < 0) break;
  offsets.push(k);
  i = k + 4;
}
console.log('magic hits', offsets.length);

let parts = [];
let ok = 0, fail = 0;
for (const off of offsets) {
  try {
    const out = zlib.zstdDecompressSync(buf.subarray(off));
    if (out && out.length) { parts.push({ off, out }); ok++; }
  } catch (e) { fail++; }
}
parts.sort((a, b) => a.off - b.off);
const total = Buffer.concat(parts.map(p => p.out));
fs.writeFileSync(dst, total);
console.log('frames ok', ok, 'fail', fail, 'bytes', total.length);
const text = total.toString('utf8');
const lines = text.split('\n').filter(Boolean);
console.log('lines', lines.length);
for (let j = 0; j < Math.min(3, lines.length); j++) {
  console.log(j, lines[j].slice(0, 300));
}