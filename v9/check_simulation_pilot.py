"""Read-only opening-season telemetry on an exact playable; deterministic engine seed."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument('playable',type=Path)
p.add_argument('--sha256',required=True)
p.add_argument('--seed',type=int,required=True)
p.add_argument('--club-index',type=int,default=0)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--executable')
p.add_argument('--recommended',action='store_true')
a=p.parse_args()
assert 0<a.seed<=0xffffffff and 0<=a.club_index<8
assert hashlib.sha256(a.playable.read_bytes()).hexdigest()==a.sha256
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=a.executable)
    page=b.new_page(viewport={'width':1280,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.evaluate('(value)=>{let seed=value>>>0;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)}',a.seed)
    page.set_content(a.playable.read_text(),wait_until='domcontentloaded')
    page.wait_for_function('GCC8.read.storageReady()===true')
    def go(action,*v):
        assert page.evaluate('([a,args])=>GCC8.dispatch(a,args)',[action,list(v)]),action
    go('play')
    # The engine's resetState uses Date.now, not Math.random.
    # Supply only the initial clock-derived seed, then immediately restore the clock.
    assert page.evaluate('(seed)=>{const clock=Date.now;try{Date.now=()=>seed;return GCC8.dispatch("world",[])}finally{Date.now=clock}}',a.seed)
    assert page.evaluate('GCC8.G.state.weatherSeed')==a.seed
    go('revealAll');go('clubs')
    page.locator('#g8stage [data-action=club]').nth(a.club_index).click()
    go('confirmClub');go('signingSkip');go('draftDraw');go('revealAll');go('beginDraft')
    for i in range(15):
        go('skipPick')
        available=page.locator('#g8stage [data-action=draftPlayer]:enabled')
        idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
        assert idx>=0
        go('draftPlayer',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
        if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
    go('team')
    for i in range(11):
        available=page.locator('#g8stage [data-action=select]:enabled')
        idx=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if i==0 else 0
        assert idx>=0
        go('select',available.nth(idx).evaluate('b=>JSON.parse(b.dataset.args)[0]'))
    starting=page.evaluate("""()=>{const X=GCC8,s=X.G.state;return {seed:s.seed,weatherSeed:s.weatherSeed,club:s.userClub.abbr,teams:Object.fromEntries(Object.entries(s.teams).map(([k,ids])=>[k,ids.slice()])),preInterventionXI:s.xi.slice()}}""")
    if a.recommended:
        page.evaluate('GCC8.G.selectRecommendedXI()')
    assert not page.evaluate('GCC8.read.xiProblem()')
    go('lodge')
    result=page.evaluate('''()=>{
        const X=GCC8,G=X.G,s=G.state,initialSeed=s.seed,club=s.userClub.abbr,initialXI=s.xi.slice(),games=[];
        for(let round=1;round<=14;round++){
            if(X.read.xiProblem()){
                const fit=p=>s.dynasty.injuries[p.id]?.status!=='OUT';
                let eligible=X.roster().filter(fit);
                if(!eligible.some(X.R.isKeeper)||eligible.length<11){
                    for(const player of X.roster().filter(p=>!fit(p))){
                        const replacement=X.read.replacements(player.id).map(G.byId).find(p=>p&&(!X.R.isKeeper(player)||X.R.isKeeper(p)));
                        if(replacement)X.D.signReplacement(player.id,replacement.id);
                    }
                    eligible=X.roster().filter(fit);
                }
                const keeper=eligible.find(X.R.isKeeper);
                if(eligible.length<11||!keeper)throw Error('No fit XI');
                const ids=[keeper,...eligible.filter(p=>p.id!==keeper.id).slice(0,10)].map(p=>p.id);
                for(const id of s.xi.slice())if(!ids.includes(id))G.toggleXI(id);
                for(const id of ids)if(!s.xi.includes(id))G.toggleXI(id);
            }
            if(X.read.xiProblem())throw Error(X.read.xiProblem());
            G.playNextRound(false,false);
            if(s.round!==round||s.results.length!==round)throw Error('Round mismatch');
            const m=s.results.at(-1),innings=(club,inn)=>({club,runs:inn.total,wickets:inn.wickets,balls:inn.balls});
            games.push({round,home:m.home.abbr,away:m.away.abbr,first:m.battingFirst.abbr,second:m.battingSecond.abbr,winner:m.winner.abbr,tieBreak:!!m.tieBreak,innings:[innings(m.home.abbr,m.homeInnings),innings(m.away.abbr,m.awayInnings)]});
        }
        const table=Object.values(s.table).map(t=>({club:t.club.abbr,played:t.p,wins:t.w,losses:t.l,points:t.pts,runsFor:t.runsFor,runsAgainst:t.runsAgainst,nrrBallsFor:t.ballsFor,nrrBallsAgainst:t.ballsAgainst,nrr:t.nrr}));
        const playerStats=Object.entries(s.playerSeasonStats).map(([id,stat])=>{const p=G.byId(Number(id));return {id:Number(id),role:p?.role,overall:p?.overall,...stat}});
        return {year:s.year,club,initialSeed,initialXI,finalSeed:s.seed,games,table,playerStats};
    }''')
    assert not errors,errors
    assert len(result['games'])==14 and len(result['table'])==8
    assert all(t['played']==14 and t['wins']+t['losses']==14 for t in result['table'])
    assert sum(t['wins'] for t in result['table'])==56
    assert sum(t['runsFor'] for t in result['table'])==sum(t['runsAgainst'] for t in result['table'])
    for m in result['games']:
        assert m['winner'] in (m['home'],m['away'])
        assert all(0<=i['wickets']<=10 and 0<i['balls']<=120 and i['runs']>=0 for i in m['innings']),m
    result.update(seed=a.seed,sha256=a.sha256,club_index=a.club_index,starting=starting,recommended=a.recommended,policy=('recommended initial XI; same first-fit injury repair' if a.recommended else 'first available draft after one specialist keeper; first available XI; first fit replacement as required'),errors=errors)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2))
    print('PASS',a.seed,result['club'],len(result['games']),sum(t['played'] for t in result['table'])//2,flush=True)
    b.close()
