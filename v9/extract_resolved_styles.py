"""Extract the six remaining resolved CSS owners from the exact v9 playable."""
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json
import sys

STYLE_ORDER = [
    '003-foundation-style.css', '005-club-catalogue-style.css',
    '007-responsive-foundation.css', '009-save-status-style.css',
    '011-broadcast-surfaces.css', '013-rule-notes-roster.css',
    '015-matchday-composition.css', '017-dressing-room.css',
    '019-charcoal-tokens.css', '021-decision-interface.css',
    '023-campaign-ribbon-responsive.css', '025-draft-filters-responsive.css',
    '027-scorecard-responsive.css', '029-match-preparation.css',
    '069-embedded-font-styles.css', '071-floodlit-visual.css',
    '073-floodlit-v93.css', '075-home-signing-composition.css',
    '077-visual-pass.css', '079-cleanup-style.css',
    '083-perfection-style.css', '087-standard-style.css',
    '089-surface-style.css',
]
MISSING = {
    '003-foundation-style.css': (0, 'ed8e9e4f1bbc6a18757527d5cb9d2c42db4d425dd317bc5f99d3f9bbf55eeeee'),
    '021-decision-interface.css': (9, 'ab864973d7517bd5ab1a7fe175bdc627182c16b1d6b1ec95c5cb445fc4ff1a34'),
    '069-embedded-font-styles.css': (14, '93ec886df88e7b056e71b28482e6f93091136eb01ddd2579f51eb0bd5b5abff1'),
    '071-floodlit-visual.css': (15, '64396eb57efb8a874d3cef14fde3203e986b6f01a973270c037894e3b5277c3a'),
    '083-perfection-style.css': (20, '5aae61c126a1a0ab6599cb996f7e35513c2a981661f57df5a517b9d924f754e3'),
    'draft.css': (20, '5704655fabc9b117e216cd06ce2e77e60d30eed67976b9f7705e0dc12d14661f'),
    '089-surface-style.css': (22, 'd263365aa3cbc06871bded88d325079b13bc84d8065d7548922f5fa6d701e88d'),
}

class StyleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.styles = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'style':
            if self.current is not None:
                raise ValueError('Nested style tag')
            self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == 'style' and self.current is not None:
            self.styles.append(''.join(self.current).encode('utf-8'))
            self.current = None

def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: extract_resolved_styles.py PLAYABLE V9_ROOT')
    html_path, root = Path(sys.argv[1]), Path(sys.argv[2])
    parser = StyleParser()
    parser.feed(html_path.read_text(encoding='utf-8'))
    parser.close()
    assert len(parser.styles) == 23, f'Expected 23 actual CSS style tags, got {len(parser.styles)}'

    style_dir = root / 'styles'
    style_dir.mkdir(parents=True, exist_ok=True)
    for name, (index, expected) in MISSING.items():
        content = parser.styles[index]
        if name == '083-perfection-style.css':
            marker = b'/* Center the career introduction copy within its own panel. */'
            assert content.count(marker) == 1, 'Could not locate the appended draft.css fragment'
            split_at = content.index(marker)
            draft_fragment = content[split_at:]
            draft_expected = MISSING['draft.css'][1]
            draft_actual = hashlib.sha256(draft_fragment).hexdigest()
            assert draft_actual == draft_expected, f'draft.css: expected {draft_expected}, got {draft_actual}'
            (root / 'draft.css').write_bytes(draft_fragment)
            print(f'EXTRACTED draft.css: {len(draft_fragment)} bytes, SHA-256 {draft_actual}', flush=True)
            content = content[:split_at]
        actual = hashlib.sha256(content).hexdigest()
        assert actual == expected, f'{name}: expected {expected}, got {actual}'
        (style_dir / name).write_bytes(content)
        print(f'EXTRACTED {name}: {len(content)} bytes, SHA-256 {actual}', flush=True)

    existing = json.loads((style_dir / 'manifest.json').read_text(encoding='utf-8'))
    merged = sorted(set(existing) | set(MISSING), key=STYLE_ORDER.index)
    assert merged == STYLE_ORDER, 'The source register must contain all 23 owners in original order'
    (style_dir / 'manifest.json').write_text(json.dumps(merged, indent=2) + '\n', encoding='utf-8')
    print('PASS: 23 exact CSS owners. The draft fragment remains separately editable.', flush=True)

if __name__ == '__main__':
    main()
