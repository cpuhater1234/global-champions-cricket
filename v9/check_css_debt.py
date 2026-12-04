"""Track CSS escalation markers by owner; no browser or npm dependencies.

This is a lexical regression gate, not a CSS parser or proof of visual parity.
Existing debt is a ceiling, not an acceptable target. Lower ceilings after
computed-style and browser verification. Do not move debt between owners.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMPORTANT = re.compile(r'!important\b', re.I)
REPEATED_ID = re.compile(r'(#[-\w]+)\1+', re.ASCII)


def markers(source):
    return {'important': len(IMPORTANT.findall(source)),
            'repeated_id': len(REPEATED_ID.findall(source))}


def audit(root):
    names = json.loads((root / 'styles/manifest.json').read_text())
    if len(names) != len(set(names)) or set(names) != {p.name for p in (root / 'styles').glob('*.css')}:
        raise ValueError('CSS manifest does not match stylesheet owners')
    owners = ['styles/' + name for name in names] + ['draft.css']
    ceilings = json.loads((root / 'css-debt-ceilings.json').read_text())
    if set(owners) != set(ceilings):
        raise ValueError('CSS ceiling register does not match stylesheet owners')
    actual = {name: markers((root / name).read_text()) for name in owners}
    errors = [(name, metric, count, ceilings[name][metric])
              for name, values in actual.items() for metric, count in values.items()
              if count > ceilings[name][metric]]
    return actual, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        actual, errors = audit(args.root)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f'CSS debt audit failed: {exc}\n')
    for name, values in actual.items():
        print(f"{name}: {values['important']} important, {values['repeated_id']} repeated-ID markers")
    for name, metric, count, ceiling in errors:
        print(f'FAIL {name}: {metric} {count} exceeds ceiling {ceiling}')
    print(f"{'FAIL' if errors else 'PASS'}: {len(actual)} stylesheet owners; {len(errors)} ceiling violations")
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
