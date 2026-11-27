"""Lossless font-container optimisation for GCC; never overwrite the source."""
import base64
import hashlib
import io
import json
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import compress

SOURCE = Path('PLAY_v117.html')
PIN = Path('qa/candidates/CANDIDATE_SHA256.txt')
OUT = Path('qa/results/PLAY_GCC_optimized.html')
PATTERN = re.compile(rb'data:font/woff;base64,([A-Za-z0-9+/=]+)\) format\("woff"\)')
FONT_STYLE = re.compile(rb'<style id="gcc-floodlit-fonts">.*?</style>', re.S)
def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def tables(payload):
    with TTFont(io.BytesIO(payload), lazy=True) as font:
        # Compare raw sfnt table bytes, not just glyph counts or names.
        data = {str(tag): font.reader[tag] for tag in font.reader.keys()}
        if 'head' in data:
            head = bytearray(data['head'])
            head[8:12] = bytes(4)  # container checksum adjustment
            head[16:18] = (int.from_bytes(head[16:18], 'big') & ~(1 << 11)).to_bytes(2, 'big')
            data['head'] = bytes(head)  # WOFF2 lossless transform bookkeeping flag
        flavor = font.reader.flavorData
        extra = (flavor.metaData, flavor.privData, flavor.majorVersion, flavor.minorVersion)
        return data, extra

def optimize(source):
    records = []
    matches = list(FONT_STYLE.finditer(source))
    assert len(matches) == 1, 'Unexpected font stylesheet count'
    style = matches[0]
    assert len(list(PATTERN.finditer(style.group()))) == 5, 'Unexpected font inventory'
    def replace(match):
        original = base64.b64decode(match[1], validate=True)
        before, extra = tables(original)
        if extra[0] is not None or extra[1] is not None:
            records.append({'input': len(original), 'status': 'kept metadata/private data'})
            return match[0]
        dest = io.BytesIO()
        compress(io.BytesIO(original), dest, transform_tables=[])
        converted = dest.getvalue()
        after, new_extra = tables(converted)
        if before != after or extra != new_extra:
            records.append({'input': len(original), 'status': 'kept non-identical tables'})
            return match[0]
        new = b'data:font/woff2;base64,' + base64.b64encode(converted) + b') format("woff2")'
        if len(new) >= len(match[0]):
            records.append({'input': len(original), 'status': 'kept no saving'})
            return match[0]
        records.append({'input': len(original), 'output': len(converted),
                        'savedHtmlBytes': len(match[0])-len(new), 'status': 'converted exact tables'})
        return new
    updated = PATTERN.sub(replace, style.group())
    candidate = source[:style.start()] + updated + source[style.end():]
    # No other stylesheet, script, markup, image, license or player data can change.
    mask = lambda b: FONT_STYLE.sub(b'<FONT_STYLE>', b)
    assert mask(candidate) == mask(source)
    assert sum(r.get('savedHtmlBytes',0) for r in records) == len(source)-len(candidate)
    return candidate, records

def main():
    source = SOURCE.read_bytes()
    expected = PIN.read_text().strip().upper()
    assert sha(source) == expected
    assert source == Path('qa/candidates/v116-authenticity-candidate.html').read_bytes()
    candidate, records = optimize(source)
    assert len(candidate) < len(source), 'No validated reduction; do not produce a candidate'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(candidate)
    report = {'sourceSha256': expected, 'candidateSha256': sha(candidate),
              'originalBytes': len(source), 'optimizedBytes': len(candidate),
              'savedBytes': len(source)-len(candidate), 'fonts': records,
              'outsideFontStylesheetByteIdentical': True}
    (OUT.parent/'font-optimization.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
