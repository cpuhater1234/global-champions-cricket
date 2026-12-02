"""Reproduce GCC washout certification locally, retaining candidate evidence even if the pin differs.
Requires Python Playwright browsers, Node and TypeScript 5.8.3 (available to Node).
Run from a clean Git checkout; use an output directory outside the repository.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
import subprocess
import sys

V9 = Path(__file__).resolve().parent
MATRIX = [('chromium', 101), ('firefox', 101), ('webkit', 101), ('webkit', 202)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New directory for the playable, reports and logs')
    parser.add_argument('--chromium-executable', type=Path)
    parser.add_argument('--jobs', type=int, default=2, choices=range(1, 5))
    parser.add_argument('--remaining-only', action='store_true', help='Run only the six ladder/result checks missing from the committed 16-check report; validate that report against the rebuilt playable first.')
    args = parser.parse_args()
    root = V9.parent
    def git(*argv):
        return subprocess.check_output(['git', '-C', str(root), *argv], text=True).strip()
    commit = git('rev-parse', 'HEAD')
    if git('status', '--porcelain', '--untracked-files=no'):
        raise SystemExit('Certification requires clean tracked source files.')
    output = args.output.resolve()
    if output.is_relative_to(root):
        raise SystemExit('Choose an output directory outside the repository.')
    output.mkdir(parents=True, exist_ok=False)
    report = {'source_commit': commit, 'expected_sha256': (V9 / 'playable.sha256').read_text().split()[0], 'exit_codes': {}}
    report_path = output / 'certification.json'
    def save_report():
        report_path.write_text(json.dumps(report, indent=2) + '\n')
    # Compile independently in an isolated directory, leaving tracked source untouched.
    with tempfile.TemporaryDirectory() as scratch:
        compile_dir = Path(scratch)
        for name in ('compile_offline.cjs', 'react-runtime.js.part', 'react-runtime.sha256'):
            shutil.copy2(V9 / name, compile_dir / name)
        shutil.copytree(V9 / 'components', compile_dir / 'components')
        if (V9 / 'node_modules').is_dir():
            (compile_dir / 'node_modules').symlink_to(V9 / 'node_modules', target_is_directory=True)
        with (output / 'compiler.log').open('w') as stream:
            compiled = subprocess.run(['node', 'compile_offline.cjs'], cwd=compile_dir, stdout=stream, stderr=subprocess.STDOUT)
        report['compiler_exit_code'] = compiled.returncode
        report['bundle_matches_source'] = compiled.returncode == 0 and (compile_dir / 'offline-react-bundle.js').read_bytes() == (V9 / 'offline-react-bundle.js').read_bytes()
    save_report()
    if not report['bundle_matches_source']:
        raise SystemExit('Independent compilation failed or differs from the committed bundle; see compiler.log.')
    playable = output / 'GCC_v9.html'
    repeat = output / 'repeat.html'
    for path in (playable, repeat):
        with (output / f'{path.stem}-build.log').open('w') as stream:
            result = subprocess.run([sys.executable, str(V9 / 'build.py'), str(path)], stdout=stream, stderr=subprocess.STDOUT)
        report[f'{path.stem}_build_exit_code'] = result.returncode
        save_report()
        if result.returncode:
            raise SystemExit(f'Build failed: {path.name}; see build log.')
    sha = digest(playable)
    report.update(playable_sha256=sha, repeat_sha256=digest(repeat), reproducible=sha == digest(repeat), committed_pin_matches=sha == report['expected_sha256'])
    save_report()
    if not report['reproducible']:
        raise SystemExit('The two local builds differ.')
    repeat.unlink()
    if not report['committed_pin_matches']:
        print('Candidate fingerprint differs from committed pin. Running tests for reconciliation; release certification will fail.', flush=True)

    def run(browser, name, script, flags):
        log = output / f'{name}.log'
        command = [sys.executable, '-u', str(V9 / script), str(playable),
                   '--sha256', sha, '--browser', browser, *flags]
        if browser == 'chromium' and args.chromium_executable:
            command.extend(['--executable', str(args.chromium_executable.resolve())])
        with log.open('w') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(f'{name} {"PASS" if result.returncode == 0 else "FAIL"}', flush=True)
        return name, result.returncode

    checks = []
    for browser, seed in MATRIX:
        name = f'career-{browser}-{seed}'
        checks.append((browser, name, 'check_v117_browser_cert.py',
                       ['--seed', str(seed), '--full-career', '--require-annual-draft',
                        '--native-storage', '--layout-report', str(output / f'{name}.json')]))
    for browser in ('chromium', 'firefox', 'webkit'):
        checks.append((browser, f'saves-{browser}', 'check_native_save.py', []))
        for name, script in (
            ('outcome-ladder', 'check_outcome_ladder.py'),
            ('washout-result', 'check_washout_result.py'),
            ('automatic-washout', 'check_auto_washout.py'),
            ('washout-screens', 'check_washout_consumers.py'),
            ('shortened-match', 'check_auto_short.py'),
        ):
            label = f'{name}-{browser}'
            checks.append((browser, label, script, ['--evidence', str(output / label)]))

    inherited = {}
    if args.remaining_only:
        previous = json.loads((V9 / 'certification.json').read_text())
        expected = {name for _, name, _, _ in checks
                    if not name.startswith(('outcome-ladder-', 'washout-result-'))}
        if (previous.get('playable_sha256') != sha
                or previous.get('repeat_sha256') != sha
                or previous.get('reproducible') is not True
                or not report['committed_pin_matches']
                or set(previous.get('exit_codes', {})) != expected
                or any(previous['exit_codes'].values())):
            raise SystemExit('Prior 16-check evidence does not match this exact playable.')
        inherited = previous['exit_codes']
        report['inherited_evidence_sha256'] = digest(V9 / 'certification.json')
        report['inherited_source_commit'] = previous['source_commit']
        report['inherited_exit_codes'] = inherited
        checks = [check for check in checks
                  if check[1].startswith(('outcome-ladder-', 'washout-result-'))]
        assert len(checks) == 6
        save_report()

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = dict(pool.map(lambda check: run(*check), checks))
    report['executed_exit_codes'] = results
    report['exit_codes'] = {**inherited, **results}
    report['source_unchanged'] = git('rev-parse', 'HEAD') == commit and not git('status', '--porcelain', '--untracked-files=no')
    report['local_certification_passed'] = report['committed_pin_matches'] and report['source_unchanged'] and len(report['exit_codes']) == 22 and not any(report['exit_codes'].values())
    save_report()
    print(f'{sum(code == 0 for code in results.values())}/{len(results)} newly executed checks passed; {len(inherited)} inherited. Reports in {output}')
    return int(not report['local_certification_passed'])


if __name__ == '__main__':
    sys.exit(main())
