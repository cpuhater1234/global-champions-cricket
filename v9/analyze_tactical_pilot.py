"""Prespecified paired match research; retain every scenario and expose uncertainty."""
import argparse,json,statistics,random
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
expected={7101+101*i:(i%8,'bat' if i<8 else 'bowl') for i in range(16)}
datasets={}
for f in a.root.rglob('tactics-*.json'):
 r=json.loads(f.read_text());assert r['seed'] not in datasets;datasets[r['seed']]=r
assert set(datasets)==set(expected) and len({r['sha256'] for r in datasets.values()})==1
plans=('matchup','control','attack','powerplay_attack')
def metrics(record):
 own=record['starting']['own'];b=next(i for i in record['innings'] if i['club']==own);o=next(i for i in record['innings'] if i['club']!=own)
 return dict(win=int(record['winner']==own),runs=b['runs'],opponent_runs=o['runs'],run_rate=b['runs']*6/b['balls'],opponent_run_rate=o['runs']*6/o['balls'],wickets_lost=b['wickets'],wickets_taken=o['wickets'])
pairs=[]
for seed,(index,decision) in expected.items():
 r=datasets[seed];assert (r['club_index'],r['decision'])==(index,decision)
 rows={x['name']:x for x in r['results']};assert set(rows)==set(plans) and len(r['results'])==4
 assert all(x['starting']==rows['matchup']['starting'] for x in rows.values())
 assert rows['matchup']['starting']['weatherSeed']==seed
 m={k:metrics(x) for k,x in rows.items()}
 # For the first innings only, the fixed toss, pre-match state and initial RNG match.
 # Inspect estimates separately from actual delivery outcomes and shortened chases.
 est={k:x['estimates'][0]['estimate'] for k,x in rows.items()}
 pairs.append(dict(seed=seed,decision=decision,index=index,club=rows['matchup']['starting']['own'],metrics=m,first_innings_estimates={k:{v:est[k][v] for v in ('pp','mid','death','wickets','total')} for k in plans}))
def ci(values):
 rng=random.Random(76521)
 groups=[[v for v,pair in zip(values,pairs) if pair['decision']==d] for d in ('bat','bowl')]
 draws=sorted(statistics.mean(rng.choice(g) for g in groups for _ in g) for _ in range(10000))
 return [draws[250],draws[9749]]
summary={}
for plan in plans:
 summary[plan]={}
 for key in pairs[0]['metrics'][plan]:
  values=[p['metrics'][plan][key] for p in pairs];diff=[p['metrics'][plan][key]-p['metrics']['matchup'][key] for p in pairs]
  summary[plan][key]=dict(mean=statistics.mean(values),delta_vs_matchup=statistics.mean(diff),descriptive_bootstrap_95=ci(diff),increased=sum(x>0 for x in diff),decreased=sum(x<0 for x in diff))
out=dict(fixtures=len(pairs),user_matches=len(pairs)*4,sha256=next(iter(datasets.values()))['sha256'],summary=summary,observations=pairs,limitations=['First-match, fixed-toss, recommended-XI experiment; not population-wide balance certification.','Common initial RNG does not ensure matched random draws after tactics change the delivery sequence.','Chase totals and rates depend on targets and termination; interpret with wickets and match outcomes.','Phase-only intervention can alter innings-wide wicket estimates and later bowling selection.'])
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='observations'},indent=2))
