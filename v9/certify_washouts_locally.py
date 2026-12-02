"""Run GCC washout certification with local Playwright browsers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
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
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    playable = output / 'GCC_v9.html'
    repeat = output / 'repeat.html'
    for path in (playable, repeat):
        subprocess.run([sys.executable, str(V9 / 'build.py'), str(path)], check=True)
    sha = digest(playable)
    if sha != digest(repeat):
        raise SystemExit('The two local builds differ.')
    repeat.unlink()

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
            ('automatic-washout', 'check_auto_washout.py'),
            ('washout-screens', 'check_washout_consumers.py'),
            ('shortened-match', 'check_auto_short.py'),
        ):
            label = f'{name}-{browser}'
            checks.append((browser, label, script, ['--evidence', str(output / label)]))

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = dict(pool.map(lambda check: run(*check), checks))
    report = {'playable_sha256': sha, 'exit_codes': results}
    (output / 'certification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'{sum(code == 0 for code in results.values())}/{len(results)} checks passed. Reports in {output}')
    return int(any(results.values()))


if __name__ == '__main__':
    sys.exit(main())
