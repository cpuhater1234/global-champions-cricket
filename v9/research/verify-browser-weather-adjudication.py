"""Audit browser rain records and their ladder changes independently."""
import argparse
import json
from collections import Counter
from math import isclose
from pathlib import Path

def audit(records, table):
    def resource(balls, wickets):
        return 0 if wickets == 10 else table[balls][wickets]

    def innings(score, limit, terminal_reduction=None):
        available = resource(limit, 0)
        events = [(e['atBall'], e['wickets'], 6 * e['newOvers'])
                  for e in (score.get('rain') or {}).get('events', [])
                  if e['action'] == 'reduce']
        if terminal_reduction:
            e = terminal_reduction
            events.append((e['balls'], e['wickets'], e['newLimit']))
        for balls, wickets, revised_limit in events:
            available -= resource(limit - balls, wickets) - resource(revised_limit - balls, wickets)
            limit = revised_limit
        stopped = bool((score.get('rain') or {}).get('stopped')) and terminal_reduction is None
        used = available - resource(limit - score['balls'], score['wickets']) if stopped else available
        return limit, used, stopped

    cases = Counter()
    for item in records:
        r = item['record']
        fixture = r['fixture']
        first_club = fixture['firstClub']
        second_club = next(c for c in (fixture['home'], fixture['away']) if c != first_club)
        a, b = r['first'], r['second']
        limit_a, r1, stop_a = innings(a, r['firstLimit'])
        winner, status, method, nrr, margin = None, 'noResult', None, {}, None
        if b is not None and (not stop_a or a['balls'] >= 30):
            limit_b, r2, stop_b = innings(b, r['secondLimit'], r['finalReduction'])
            if not stop_b or b['balls'] >= 30:
                par = a['total'] * r2 // r1 if r2 <= r1 else a['total'] + (r2 - r1) * 245 // 1000
                report = r['adjudication']
                assert (report['target'], report['par'], report['firstResources'], report['secondResources']) == (par + 1, par, r1, r2)
                delta = b['total'] - par
                winner = second_club if delta > 0 else first_club if delta < 0 else None
                status = 'win' if winner else 'tie'
                revised = stop_a or stop_b or limit_a != r['firstLimit'] or limit_b != r['secondLimit'] or r['firstLimit'] != r['secondLimit']
                method = 'standardDL' if revised else None
                first = {'runs': par, 'balls': b['balls'] if stop_b else limit_b} if revised else {'runs': a['total'], 'balls': limit_a if a['wickets'] == 10 else a['balls']}
                second = {'runs': b['total'], 'balls': limit_b if b['wickets'] == 10 else b['balls']}
                nrr = {first_club: first, second_club: second}
                if winner:
                    margin = {'value': abs(delta), 'unit': 'runs'} if stop_b or winner == first_club else {'value': 10 - b['wickets'], 'unit': 'wickets'}
                cases['stoppedChase' if stop_b else 'completedChase'] += 1
        assert r['outcome'] == dict(status=status, winner=winner, margin=margin, method=method, nrr=nrr or None)
        cases[status] += 1
        for club, opponent in [(first_club, second_club), (second_club, first_club)]:
            before, after = item['before'][club], item['after'][club]
            expected = {
                'p': 1, 'w': int(winner == club), 'l': int(winner == opponent),
                't': int(status == 'tie'), 'nr': int(status == 'noResult'),
                'pts': 2 if winner == club else 1 if winner is None else 0,
            }
            for suffix, c in [('For', club), ('Against', opponent)]:
                for stat in ['runs', 'balls']:
                    expected[stat + suffix] = nrr.get(c, {}).get(stat, 0)
            for key, delta in expected.items():
                assert after.get(key, 0) - before.get(key, 0) == delta, (fixture, club, key)
            rate = 6 * (after['runsFor'] / after['ballsFor'] - after['runsAgainst'] / after['ballsAgainst']) if after['ballsFor'] and after['ballsAgainst'] else 0
            assert isclose(after['nrr'], rate, abs_tol=1e-12)
        cases['ladderRows'] += 2
    return dict(cases)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('resource_table', type=Path)
    parser.add_argument('reports', type=Path, nargs='+')
    args = parser.parse_args()
    table = json.loads(args.resource_table.read_text())['rows']
    print(json.dumps({report.stem: audit(json.loads(report.read_text()), table) for report in args.reports}, indent=2))
