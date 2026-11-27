/**
 * Non-destructive GCC size inventory and byte-exact source extraction.
 * Run from repository root: node qa/v117_size_audit.mjs
 * Optional: node qa/v117_size_audit.mjs --split qa/results/v117-source
 * No game files, candidate hashes or release branches are modified.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';

const args = process.argv.slice(2);
if (args.length && (args.length !== 2 || args[0] !== '--split')) {
  throw Error('Usage: node qa/v117_size_audit.mjs [--split NEW_DIRECTORY]');
}
const sha = b => crypto.createHash('sha256').update(b).digest('hex').toUpperCase();
const bytes = fs.readFileSync('PLAY_v117.html');
const candidate = fs.readFileSync('qa/candidates/v116-authenticity-candidate.html');
const expected = fs.readFileSync('qa/candidates/CANDIDATE_SHA256.txt', 'utf8').trim().toUpperCase();
assert.match(expected, /^[0-9A-F]{64}$/);
assert.equal(sha(bytes), expected, 'Playable fingerprint mismatch');
assert.equal(sha(candidate), expected, 'Candidate fingerprint mismatch');
assert.ok(bytes.equals(candidate), 'Playable/candidate byte mismatch');

// Latin-1 provides a one-character-to-one-byte index. Never decode/re-encode HTML as UTF-8.
const raw = bytes.toString('latin1');
const pattern = /data:([a-z0-9.+-]+\/[a-z0-9.+-]+)(?:;[a-z0-9_.+-]+=[a-z0-9_.+-]+)*;base64,([a-z0-9+/=]+)/gi;
const objects = new Map();
const ordered = [];
const byMime = {};
let cursor = 0, totalAssetBytes = 0, decodedBytes = 0, duplicateBytes = 0;
for (const m of raw.matchAll(pattern)) {
  const start = m.index;
  const end = start + m[0].length;
  const asset = bytes.subarray(start, end);
  const mime = m[1].toLowerCase();
  const id = sha(asset);
  const payloadBytes = Buffer.from(m[2], 'base64').length;
  const category = byMime[mime] ??= { occurrences: 0, encodedBytes: 0, decodedBytes: 0, exactDuplicateBytes: 0 };
  category.occurrences++;
  category.encodedBytes += asset.length;
  category.decodedBytes += payloadBytes;
  totalAssetBytes += asset.length;
  decodedBytes += payloadBytes;
  if (objects.has(id)) {
    duplicateBytes += asset.length;
    category.exactDuplicateBytes += asset.length;
  } else {
    objects.set(id, asset);
  }
  if (start > cursor) ordered.push({ kind: 'text', data: bytes.subarray(cursor, start) });
  ordered.push({ kind: 'asset', id });
  cursor = end;
}
if (cursor < bytes.length) ordered.push({ kind: 'text', data: bytes.subarray(cursor) });
const reconstruct = segments => Buffer.concat(segments.map(s => s.kind === 'asset' ? objects.get(s.id) : s.data));
assert.ok(reconstruct(ordered).equals(bytes), 'In-memory round trip failed');

// A regex inventory is deliberately advisory, not an HTML/CSS/JS parser.
const withoutAssets = raw.replace(pattern, '');
const blockBytes = tag => [...withoutAssets.matchAll(new RegExp('<' + tag + '\\b[^>]*>[\\s\\S]*?<\\/' + tag + '\\s*>', 'gi'))]
  .reduce((sum, m) => sum + m[0].length, 0);
const report = {
  fingerprint: expected,
  identicalCandidate: true,
  originalBytes: bytes.length,
  assetOccurrences: ordered.filter(s => s.kind === 'asset').length,
  uniqueEncodedAssets: objects.size,
  embeddedAssetBytes: totalAssetBytes,
  decodedAssetPayloadBytes: decodedBytes,
  exactRepeatedDataUrlBytes: duplicateBytes,
  remainingMarkupAndCodeBytes: bytes.length - totalAssetBytes,
  approximateInlineStyleBytesExcludingAssets: blockBytes('style'),
  approximateInlineScriptBytesExcludingAssets: blockBytes('script'),
  gzipTransportBytes: zlib.gzipSync(bytes).length,
  brotliTransportBytes: zlib.brotliCompressSync(bytes, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } }).length,
  mime: byMime,
  roundTripByteExact: true,
  note: 'Extraction does not shrink the standalone HTML. Duplicate byte totals are candidates, not guaranteed standalone savings. Transport sizes do not represent a smaller offline HTML.'
};
if (args.length) {
  const dest = path.resolve(args[1]);
  // Never overwrite an existing directory or any tracked source.
  fs.mkdirSync(dest, { recursive: false });
  fs.mkdirSync(path.join(dest, 'assets'));
  fs.mkdirSync(path.join(dest, 'text'));
  for (const [id, asset] of objects) fs.writeFileSync(path.join(dest, 'assets', id + '.dataurl'), asset, { flag: 'wx' });
  const manifest = ordered.map((s, i) => {
    const file = s.kind === 'asset' ? 'assets/' + s.id + '.dataurl' : 'text/' + String(i).padStart(6, '0') + '.part';
    if (s.kind === 'text') fs.writeFileSync(path.join(dest, file), s.data, { flag: 'wx' });
    return { file, sha256: s.kind === 'asset' ? s.id : sha(s.data) };
  });
  fs.writeFileSync(path.join(dest, 'manifest.json'), JSON.stringify({ fingerprint: expected, segments: manifest }, null, 2) + '\n', { flag: 'wx' });
  const persisted = JSON.parse(fs.readFileSync(path.join(dest, 'manifest.json'), 'utf8'));
  const rebuilt = Buffer.concat(persisted.segments.map(s => {
    const b = fs.readFileSync(path.join(dest, s.file));
    assert.equal(sha(b), s.sha256, 'Segment hash mismatch: ' + s.file);
    return b;
  }));
  assert.equal(sha(rebuilt), persisted.fingerprint);
  assert.ok(rebuilt.equals(bytes), 'Persisted round trip failed');
  report.persistedRoundTripByteExact = true;
  report.splitDirectory = dest;
}
console.log(JSON.stringify(report, null, 2));
