"""Explicit shadow-only browser bundle. Normal build bytes remain unchanged."""
import json
from pathlib import Path

MODULES = (
    'reserve-day-checkpoint.cjs', 'innings-preparation.cjs', 'standard-dl-adjudication.cjs',
    'standard-dl-chase.cjs', 'rain-match-transaction.cjs', 'rain-save-record.cjs',
    'native-rain-save-bridge.cjs', 'rain-presentation.cjs', 'rain-broadcast.cjs',
    'midmatch-weather.cjs', 'rain-match-orchestration.cjs', 'native-innings-preparation.cjs',
    'native-rain-form.cjs', 'league-rain-career.cjs',
)
def install(root, resolved_native, archived_native):
    factories = []
    for name in MODULES:
        source = (root / 'research' / name).read_text()
        factories.append(json.dumps('./' + name) + ':function(module,exports,require){\n' + source + '\n}')
    rows = json.loads((root / 'research' / 'standard-dl-resource-candidate.json').read_text())['rows']
    # Source extraction uses the actual resolved estimator, including the
    # shortened-innings required-rate adjustment, and original form/stat owners.
    runtime = (root / 'runtime' / 'rain-shadow.js').read_text()
    bundle = ';(()=>{const factories={' + ','.join(factories) + '};const rows=' + json.dumps(rows,separators=(',',':')) + ';const resolvedNative=' + json.dumps(resolved_native) + ';const archivedNative=' + json.dumps(archived_native) + ';\n' + runtime + '\n})();\n'
    if '</script' in bundle.lower():
        # Native sources may contain HTML strings. Escape only script-end tokens.
        bundle = bundle.replace('</script','<\\/script').replace('</SCRIPT','<\\/SCRIPT')
    assert '</script' not in bundle.lower()
    return bundle
