"""Analyze the preregistered fresh cohort, preserving career-level pairing."""
import argparse, json, random, statistics
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('root',type=Path)
p.add_argument('--output',required=True,type=Path)
a=p.parse_args()
expected={2001+101*i:i%8 for i in range(16)}
datasets={}
for path in a.root.rglob('*.json'):
    if not path.name.startswith('pair-'):continue
    row=json.loads(path.read_text())
    key=(row['seed'],row['recommended'])
    assert key not in datasets,key
    datasets[key]=row
assert set(datasets)=={(seed,policy) for seed in expected for policy in (False,True)}
assert len({r['sha256'] for r in datasets.values()})==1
assert len({r['starting']['weatherSeed'] for r in datasets.values()})==16

def metrics(row):
    games=row['games'];table=row['table']
    assert len(games)==14 and len(table)==8
    assert sum(t['played'] for t in table)==112
    assert sum(t['runsFor'] for t in table)==sum(t['runsAgainst'] for t in table)
    innings=[inn for game in games for inn in game['innings']]
    assert len(innings)==28
    runs=sum(inn['runs'] for inn in innings)
    cpu_runs=sum(t['runsFor'] for t in table)-runs
    own=[inn for inn in innings if inn['club']==row['club']]
    opponent=[inn for inn in innings if inn['club']!=row['club']]
    assert len(own)==len(opponent)==14 and cpu_runs>=0
    return dict(wins=sum(g['winner']==row['club'] for g in games),
        gap=runs/28-cpu_runs/84,own_runs=sum(i['runs'] for i in own)/14,
        opponent_runs=sum(i['runs'] for i in opponent)/14,
        own_wickets=sum(i['wickets'] for i in own)/14,
        opponent_wickets=sum(i['wickets'] for i in opponent)/14)

pairs=[]
for seed,index in expected.items():
    basic,rec=(datasets[(seed,k)] for k in (False,True))
    assert basic['club_index']==rec['club_index']==index
    assert basic['starting']==rec['starting'],('unmatched starting state',seed)
    assert basic['club']==rec['club']==basic['starting']['club']
    assert basic['starting']['weatherSeed']==seed
    b,r=metrics(basic),metrics(rec)
    pairs.append(dict(seed=seed,index=index,club=basic['club'],
        changed_xi=basic['initialXI']!=rec['initialXI'],
        basic=b,recommended=r,delta={key:r[key]-b[key] for key in b}))

def interval(values):
    # Descriptive paired bootstrap, stratified by assigned club-selection index.
    rng=random.Random(98231)
    blocks=[[v for v,pair in zip(values,pairs) if pair['index']==idx] for idx in range(8)]
    assert all(len(block)==2 for block in blocks)
    draws=sorted(statistics.mean(rng.choice(block) for block in blocks for _ in block) for _ in range(20000))
    return [draws[500],draws[19499]]

summary={}
for key in pairs[0]['delta']:
    differences=[pair['delta'][key] for pair in pairs]
    summary[key]=dict(basic=statistics.mean(pair['basic'][key] for pair in pairs),
        recommended=statistics.mean(pair['recommended'][key] for pair in pairs),
        delta=statistics.mean(differences),descriptive_bootstrap_95=interval(differences),
        increased=sum(d>0 for d in differences),unchanged=sum(d==0 for d in differences),
        decreased=sum(d<0 for d in differences))
out=dict(pairs=len(pairs),seasons=2*len(pairs),league_matches=112*len(pairs),
    detailed_matches=28*len(pairs),changed_xi=sum(p['changed_xi'] for p in pairs),
    sha256=next(iter(datasets.values()))['sha256'],summary=summary,observations=pairs,
    limitations=['Fixed seed/club-index cohort; bootstrap intervals descriptive, not population guarantees.',
    'Common initial state does not ensure common random numbers after intervention.',
    'Recommended XI is applied once; subsequent injury repairs follow the same first-fit rule.',
    'Gap is an average innings-score difference, not a direct measure of simulation fairness or realism.'])
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!='observations'},indent=2))
