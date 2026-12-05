"""Build the GCC v9 offline playable from the pinned v117 source and local npm dependencies."""
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parent
# Reject increases in known CSS specificity debt before generating a playable.
from check_css_debt import audit as audit_css_debt
_, css_debt_errors = audit_css_debt(root)
if css_debt_errors:
    raise RuntimeError(f'CSS specificity debt increased: {css_debt_errors}')
archive = root / 'GCC_v117_Draft_Visual_Refinement_Source.zip'
prefix = 'GCC_v117_Draft_Visual_Refinement_Source/v117-source/'
pin = 'c58f506d48e30aca86c41755dee049838fe52b3e0ced5b72437ff79bf64afdb2'
# Canonical compilation uses the same pinned runtime and JSX emitter as the
# checked-in offline bundle. Assemble the ordered component sources first.
if '--compile-react' not in sys.argv:
    raise SystemExit('Tier 2 source candidate requires --compile-react; stale offline bundle must not be used')
if '--compile-react' in sys.argv:
    subprocess.run(['node', 'compile_offline.cjs'], cwd=root, check=True)
bundle = (root / 'offline-react-bundle.js').read_bytes()
if '--rain-shadow' in sys.argv:
    from rain_react_build import install as install_rain_react
    bundle = install_rain_react(root, bundle)
assert b'</script' not in bundle.lower()
with zipfile.ZipFile(archive) as source:
    manifest = json.loads(source.read(prefix + 'manifest.json'))
    ordered = [source.read(prefix + row['file']) for row in manifest['segments']]
    assert hashlib.sha256(b''.join(ordered)).hexdigest() == pin

# Resolved v9 style owners replace the corresponding pinned segments in place.
# The manifest is a source-ownership register, not an additional stylesheet layer.
style_dir = root / 'styles'
style_names = json.loads((style_dir / 'manifest.json').read_text(encoding='utf-8'))
assert len(style_names) == len(set(style_names))
assert set(style_names) == {p.name for p in style_dir.glob('*.css')}
style_indices = {row['file']: i for i, row in enumerate(manifest['segments'])}
assert set(style_names) == {row['file'] for row in manifest['segments'] if row['file'].endswith('.css')}, 'Incomplete resolved CSS owner register'
surface_index = style_indices['089-surface-style.css']
assert surface_index == max(style_indices[name] for name in style_names), 'Surface owner must follow all legacy styles'
for name in style_names:
    assert name.endswith('.css') and Path(name).name == name and name in style_indices, name
    idx = style_indices[name]
    content = (style_dir / name).read_bytes()
    if name == '083-perfection-style.css':
        content += (root / 'draft.css').read_bytes()
    ordered[idx] = content

view = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '065-mounted-controls.js')
script = ordered[view].decode()
# Migrate the inherited HUD observer to a frame-coalesced, change-only update.
old_hud_measure = " const hud=document.getElementById('g8hud');\n if(hud){\n  const measureHeader=()=>document.documentElement.style.setProperty('--gcc-hud-height',Math.ceil(hud.getBoundingClientRect().height)+'px');\n  measureHeader();\n  if(typeof ResizeObserver!=='undefined')new ResizeObserver(measureHeader).observe(hud);\n  else window.addEventListener('resize',measureHeader,{passive:true});\n }"
assert script.count(old_hud_measure) == 1, 'Unexpected inherited HUD observer'
script = script.replace(old_hud_measure, (root / 'runtime' / 'hud-clearance.js').read_text(encoding='utf-8').rstrip('\n'), 1)
script=script.replace(' X.arrivalCard=p=>card(p,true,true);', """ X.arrivalCard=p=>card(p,true,true);
 X.arrivalData=p=>{const attrs=R.isKeeper(p)?[['Batting',p.bat],['Keeping',p.keeping]]:p.role==='BOWL'?[['Bowling',p.bowl],['Accuracy',p.bowlControl],['Fielding',p.fielding]]:p.role==='AR'?[['Batting',p.bat],['Bowling',p.bowl],['Fielding',p.fielding]]:[['Batting',p.bat],['Power',p.power],['Fielding',p.fielding]];return {id:p.id,name:p.name,age:s.year-p.birthYear,role:p.role,roleLabel:roleName(p),roleIcon:icon(roleGlyph(p)),searchIcon:icon('search'),country:p.country,code:countryCodes[p.country]||p.country,monogram:p.name.split(/\\s+/).filter(Boolean).map(w=>w[0]).slice(0,2).join(''),rating:pilotRating(p.overall),skills:attrs.map(([label,value])=>({label,rating:pilotRating(value)}))};};""",1)
anchor = ' X.poolBoard=(annual=false)=>{'
start = script.index('  return `<p id="gccDraftRatingsNote"', script.index(anchor))
end = script.index('\n };', start)
script = script[:start] + '''  return {
   metric, notApplicable, canPick:mine,
   players:list.map(p=>{
    const {label,value}=draftRating(p,false);
    return {id:p.id,name:p.name,age:s.year-p.birthYear,role:p.role,roleLabel:roleName(p),
     roleIcon:icon(roleGlyph(p)),metric:label,rating:pilotRating(value)};
   }),
  };''' + script[end:]
script = script.replace(anchor, ''' const pilotRating=value=>value===null?{value:null}:{
  value:Math.round(value),band:X.ratingBand(Math.round(value)),tone:X.ratingTone(Math.round(value)),
 };
''' + anchor)
script = script.replace(anchor, ' const poolData=(annual=false)=>{',1)
i = script.index(' X.draftCompanion=')
script = script[:i] + ' X.poolBoard=annual=>window.GCCV9.pool(poolData(annual));\n' + script[i:]
# Player dossier view model: engine values and action descriptors, not markup.
a=script.index(' X.playerDossier=');b=script.index(' X.battingOrderNote=',a)
script=script[:a]+""" X.playerDossier=(p,{actions=[],selected=false,position=-1}={})=>{
  const management=X.managementPlayerData(p),tab=['overview',...(management?['management']:[])].includes(ui.playerTab)?ui.playerTab:'overview';
  return {kind:'playerReport',name:p.name,identity:{role:p.role,roleLabel:X.roleLine(p).replaceAll(' · ',', '),
   metadata:[p.country,'Age '+(s.year-(p.birthYear||s.year-28)),X.careerStage(p),X.injury(p)?.status||X.form(p)],rating:pilotRating(p.overall)},
   actions,tab,views:[['overview','Skills'],...(management?[['management','Management']]:[])],
   order:selected&&tab!=='management'?{id:p.id,position,total:s.battingOrder.length,upIcon:X.designIcon('arrow-up'),downIcon:X.designIcon('arrow-down')}:null,
   skills:X.playerSkillsData(p),phases:X.playerPhasesData(p),record:X.playerRecordData(p),management};
 };
"""+script[b:]
a = script.index(' const filters=')
b = script.index(' const pilotRating=', a)
script = script[:a] + script[b:]
a = script.index(' X.decisionDraft=')
b = script.index(' const dynasty=X.views.dynasty;',a)
script = script[:a] + """ const draftData=(annual)=>{
  const current=X.draftCurrent(annual),roster=X.roster();
  return {year:s.year,annual,selected:roster.length,
   keeperWarning:roster.length>=12&&roster.length<15&&!roster.some(R.isKeeper),
   turn:current?{round:current.round,number:current.number,supplementary:current.supplementary,
    club:current.club.name,badge:badge(current.club)}:null,
   club:{name:s.userClub.name,badge:badge(s.userClub)},speed:[1,2,4][s.draftSpeedIndex||0],
   filters:{search:ui.search,selects:[
    {id:'g8sort',label:'Sort by',input:'sort',value:ui.sort,
     options:[['overall','Overall ability'],['keeping','Keeping'],...X.phases.slice(0,6)]},
    {id:'g8filter',label:'Role',input:'filter',value:ui.filter,
     options:[['ALL','All players'],['BAT','Batters'],['WK-BAT','Wicketkeepers'],['AR','All-rounders'],['BOWL','Bowlers']]},
   ]},
   pool:poolData(annual),companion:X.draftCompanion(),scouting:annual?X.scoutingBriefData():null,
   guide:annual?X.pickGuideData():{foundation:true},
   icons:{heading:icon('arrows-sort'),complete:icon('shield-check'),search:icon('search'),speed:icon('player-track-next')},
  };
 };
 X.draftRoomData=draftData;
 X.views.draft=()=>draftData(false);
""" + script[b:]
team = script.index(' X.views.team=')
start = script.index('  const rows=s.battingOrder.map', team)
end = script.index('\n };',start)
script = script[:start] + """  const full=s.xi.length===11;
  const canSwap=bench.some(player=>X.injury(player)?.status!=='OUT');
  const common=p=>({id:p.id,name:p.name,role:p.role,roleLabel:roleName(p),status:X.managementTagData(p,true),
   rating:pilotRating(p.overall),full,swapping:swap});
  const order=s.battingOrder.map((id,position)=>{
   const p=G.byId(id);
   return {...common(p),position,total:s.battingOrder.length,canSwap,
    outOfRole:R.battingPositionFit(p,position+1)<88,upIcon:icon('arrow-up'),downIcon:icon('arrow-down')};
  });
  return {
   desk:{kicker:s.year+' · '+s.userClub.name,count:s.xi.length,rating:full?pilotRating(Math.round(X.profile().overall)):null,
    returnLabel,problem,openQuestion:openQ,swapping:swap,teamAnalysisOpen:ui.modal==='teamAnalysis'},
   venue:X.managementGroundData(),returning:s.xi.length?0:X.previousSelection().length,pane,order,
   bench:bench.map(p=>({...common(p),icon:icon(roleGlyph(p)),unavailable:X.injury(p)?.status==='OUT'})),
   incoming:swap?G.byId(s.pendingSwapIn)?.name:'',pendingSwapIn:swap?s.pendingSwapIn:null,brief:X.managementBriefData(true),
   benchIcon:icon('users-group'),xiIcon:icon('stumps'),
  };""" + script[end:]
dispatch = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '067-career-dispatch.js')
commands = ordered[dispatch].decode()
foundation_index = style_indices['047-cricket-engine.js']
foundation = ordered[foundation_index].decode()
pace_cycle = '  function cycleDraftPace() {\n    state.draftSpeedIndex = (state.draftSpeedIndex + 1) % draftPaceLabels.length;'
assert foundation.count(pace_cycle) == 1 and foundation.count('    cycleDraftPace,') == 1
foundation = foundation.replace(pace_cycle, '''  function cycleDraftPace() {
    setDraftPace((state.draftSpeedIndex + 1) % draftPaceLabels.length);
  }

  function setDraftPace(index) {
    if (state.draftSpeedIndex === index) return;
    state.draftSpeedIndex = index;''')
ordered[foundation_index] = foundation.replace('    cycleDraftPace,', '    cycleDraftPace,\n    setDraftPace,').encode()
pool_controls = commands.index(" bind('more',")
commands = commands[:pool_controls] + """ bind('setDraftRole',['draft','dynasty'],role=>{
  assert(ui.view==='draft'||annual(),'The draft is not open.');
  assert(['ALL','BAT','WK-BAT','AR','BOWL'].includes(role),'Choose a draft role.');
  if(ui.filter===role)return;
  ui.filter=role;
  refreshDraftPool();
 });
 bind('clearDraftSearch',['draft','dynasty'],()=>{
  assert(ui.view==='draft'||annual(),'The draft is not open.');
  const search=stage.querySelector('#g8search');
  if(!search)return;
  search.value='';
  ui.search='';
  refreshDraftPool();
 });
""" + commands[pool_controls:]
speed_binding = commands.index(" bind('draftSpeed',")
commands = commands[:speed_binding] + ''' bind('setDraftSpeed',['draft','dynasty'],index=>{
  assert(ui.view==='draft'||annual(),'The draft is not open.');
  assert(Number.isInteger(index),'Choose a draft speed.');
  const idx=Math.max(0,Math.min(2,index));
  if((s.draftSpeedIndex||0)===idx)return;
  if(annual()){s.draftSpeedIndex=idx;D.runCpuDraftUntilUser(false);}
  else G.setDraftPace(idx);
 });
''' + commands[speed_binding:]
draft_click = "X.dispatch(b.dataset.action,JSON.parse(b.dataset.args||'[]'));"
assert commands.count(draft_click) == 1
draft_scroll = "if(resetPosition&&target?.id==='gccuiDraftTurnTitle')window.scrollTo({left:0,top:0,behavior:'instant'});"
assert commands.count(draft_scroll) == 1
commands = commands.replace(draft_scroll, "if(resetPosition&&target?.id==='gccuiDraftTurnTitle')window.scrollTo({left:x,top:y,behavior:'instant'});")
commands = commands.replace(draft_click, '''const {action,args}=b.dataset;
  const draftControl=b.matches('.gccDraftControl');
  if(!X.dispatch(action,JSON.parse(args||'[]'))||!draftControl)return;
  if(action==='clearDraftSearch')stage.querySelector('#g8search')?.focus({preventScroll:true});
  if(action==='setDraftRole')stage.querySelector('#gccDraftRole-'+JSON.parse(args)[0])?.focus({preventScroll:true});
  const controls=stage.querySelector('[data-v9-draft-controls]');
  if(!controls)return;
  if(action==='setDraftSpeed'){
   const speed=[...controls.querySelectorAll('[data-action="setDraftSpeed"]')].find(button=>button.dataset.args===args);
   speed?.focus({preventScroll:true});
  }else if(action==='skipPick'&&(b.disabled||!b.isConnected)){
   const list=stage.querySelector('.gccDraftScroll');
   const pick=list?.querySelector('[data-action="draftPlayer"]:enabled');
   const bounds=pick?.getBoundingClientRect();
   const viewport=list?.getBoundingClientRect();
   const visible=bounds?.width>0&&bounds.height>0&&bounds.top>=Math.max(0,viewport.top)
     &&bounds.bottom<=Math.min(window.innerHeight,viewport.bottom);
   (visible?pick:controls.querySelector('[aria-pressed="true"]'))?.focus({preventScroll:true});
  }''')

swap_start = commands.index('  modal(`Replace ', commands.index(" bind('swapSelected',"))
swap_end = commands.index("\n });", swap_start)
commands = commands[:swap_start] + """  const content={kind:'swapChoices',
   context:`Ratings compare ${label.toLowerCase()} for this swap. The replacement bats at No. ${slot}.`,
   metric:label,outgoing:id,options:options.map(p=>{
    const status=injury(p)?.status,value=score(p);
    return {id:p.id,name:p.name,detail:X.roleLine(p)+(status?' · '+status:''),
     score:value,tone:value==null?'inherit':X.ratingTone(value),unavailable:status==='OUT'};
   }),
  };
  modal(`Replace ${outgoing.name}`,content,'swapSelected');""" + commands[swap_end:]
commands = commands.replace(',op=fx.home.abbr===own()?fx.away:fx.home;', ';', 1)
start = commands.index('  const previewClub=', commands.index(" bind('prepare',"))
end = commands.index('\n });', start)
commands = commands[:start] + """  const previewClub=(club,site)=>({
   name:club.name,colour:club.c,ink:X.clubInk(club),badge:badge(club),
   label:(club.abbr===own()?'YOUR CLUB':'OPPONENT')+' · '+site,
  });
  modal('Match preview',{kind:'matchPreview',
   year:s.year,round:s.round+1,home:previewClub(fx.home,'HOME'),away:previewClub(fx.away,'AWAY'),
   ground:fx.home.ground,trait:c?.trait||fx.home.trait,weather:weather?.label||weather?.name||'',
   lineup:s.battingOrder.map(id=>{const p=G.byId(id);return {id,name:p?.name,role:X.battingJob(p)};}),
   pitch:X.groundDetailData(c),comparison:X.matchReadData(fx),
   playIcon:X.designIcon('cricket'),editIcon:X.designIcon('shirt-sport'),
  },'prepare');""" + commands[end:]
start = commands.index(' function askToss(')
end = commands.index('\n', start)
commands = commands[:start] + """ function askToss(home,round){
  closeDialog();
  modal('You won the toss',{kind:'tossChoice',pitch:pitchLine(home,round)});
 }""" + commands[end:]
start = commands.index('modal(`Release ${v.p.name}?`',commands.index(" bind('release',"))
end = commands.index('\n',start)
commands = commands[:start] + """modal(`Release ${v.p.name}?`,{kind:'releaseReview',
   id:Number(id),name:v.p.name,before:v.before,after:v.after,vacancies:v.vacancies,
   nextVacancies:v.nextVacancies,warning:v.warning,remaining:v.remaining,
  },'release');});""" + commands[end:]
start = commands.index('  const side=(ids,picks)',commands.index(" bind('propose',"))
end = commands.index('\n });',start)
commands = commands[:start] + """  const side=(ids,picks)=>({
   players:ids.map(id=>tradePlayer(G.byId(id))),
   picks:picks.map(round=>round.slice(1)),
  });
  modal('Review your trade',{kind:'tradeReview',
   give:side(deal.give,deal.givePicks),take:side(deal.take,deal.takePicks),
   impact:tradeImpact(),mid:deal.mid,blocked:!!problem,
  },'tradeReview');""" + commands[end:]
start = commands.index(' function tradeDialog(){')
end = commands.index(' read.checkpointReady',start)
commands = commands[:start] + """ function tradeDialog(){
  const canPicks=!ui.tradeMid&&s.dynasty.offseason?.lottery?.length;
  const field=(input,label,options,card='')=>({input,label,selected:ui[input],options,card});
  const choice=(value,text)=>({value,text});
  const side=(give)=>{
   const club=give?own():ui.tradeClub,whose=give?'Your':'Their';
   const playerKey=give?'tradeOffer':'tradeTarget',pickKey=give?'tradePick':'tradeReceivePick';
   const playerField=(suffix,other,label)=>{
    const key=playerKey+suffix,ids=s.teams[club]||[];
    const options=ids.filter(id=>id!==ui[playerKey+other]).map(G.byId).filter(p=>p&&!p.dynastyReplacement).map(p=>{
     const role=p.role==='AR'?'All-rounder':p.role==='BOWL'?'Bowler':p.role==='WK-BAT'?'Keeper':X.battingJob(p);
     return choice(p.id,`${p.name} · ${role} · ${p.overall}`);
    });
    return field(key,label,[choice('','Choose player'),...options],suffix&&!ui[key]?'':tradePlayer(G.byId(ui[key])));
   };
   const fields=[playerField('','2',whose+' player'),playerField('2','',whose+' second player (optional)')];
   if(canPicks)for(const [suffix,other,label] of [['','2',' draft pick'],['2','',' second pick']]){
    const picks=['R1','R2'].filter(r=>read.clubOwnsPick(r,club)&&r!==ui[pickKey+other]);
    fields.push(field(pickKey+suffix,whose+label+' (optional)',
     [choice('','No pick included'),...picks.map(r=>choice(r,'Round '+r.slice(1)+' pick'))]));
   }
   return {kind:give?'give':'receive',label:give?'You give':'You receive',icon:X.icon(give?'arrow-up':'arrow-down'),
    fields,note:give&&!canPicks&&!ui.tradeMid?'You can include draft picks after the order draw.':''};
  };
  const rules=ui.tradeMid?'Equal numbers of players must move each way, up to two per club. Draft picks cannot be included.':
   'Up to two players and two owned Round 1 / Round 2 picks per club. Picks become available after the draw.';
  const windowLabel=ui.tradeMid?'Trade window · closes after Round 3':'Preseason window · closes at draft entry; reopens until Round 3';
  modal('Build a trade',{kind:'tradeBuilder',
   context:`${windowLabel} · ${read.tradeAllowance()} of 2 trades left · ${read.departureBudget().remaining} voluntary departures left`,
   rules:rules+' Each outgoing player uses one departure; incoming players do not refund it.',
   partner:field('tradeClub','Other club',s.league.filter(c=>c.abbr!==own()).map(c=>choice(c.abbr,c.name))),
   status:tradeStatus(),sides:[side(true),side(false)],impact:tradeImpact(),blocked:!tradeValid()||!tradeFitsBudget(),
  },'trade');
 }
""" + commands[end:]
start = commands.index("  modal(result.accepted?'Trade completed'")
end = commands.index('\n });',start)
commands = commands[:start] + """  const partner=s.league.find(c=>c.abbr===deal.club)?.name||deal.club;
  const message=result.accepted?`${partner} accepted the trade.`:
   result.message.replace(`${deal.club} reject it.`,`${partner} declined this offer.`);
  const outcome={accepted:result.accepted,message};
  if(result.accepted)Object.assign(outcome,{
   incoming:deal.take.map(id=>G.byId(id).name),outgoing:deal.give.map(id=>G.byId(id).name),
   picksGiven:deal.givePicks,picksReceived:deal.takePicks,partner,
   tradesRemaining:read.tradeAllowance(),departuresRemaining:read.departureBudget().remaining,
  });
  modal(result.accepted?'Trade completed':'Offer declined',{kind:'tradeOutcome',...outcome},
   result.accepted?'tradeComplete':'tradeResult');""" + commands[end:]
start = commands.index("modal('Ready for the draft draw?'")
end = commands.index('\n',start)
commands = commands[:start] + """modal('Ready for the draft draw?',{kind:'drawReview',
   staying:m.players.length,retired:m.retired.length,released:m.released.length,vacancies:m.vacancies,
   rule:{title:'Fresh annual draw',copy:'League finish does not affect the draw. Extra replacement selections come after the ordinary rounds, continuing the snake order.'},
  },'listReview');});""" + commands[end:]
start = commands.index('modal(`Release ${G.byId(id).name}?`',commands.index(" bind('finalCut',"))
end = commands.index('\n',start)
commands = commands[:start] + """modal(`Release ${G.byId(id).name}?`,
   {kind:'finalCut',id,count:roster().length},'finalCut');});""" + commands[end:]
# Render the HUD through React; retain the keyed DOM reconciler and leave
# the dispatcher, career state and save codec authoritative.
# React owns the dialog chrome and close control; the established dialog
# controller continues to own focus, keyboard, modal state and action routing.
dialog_start = commands.index('  content.innerHTML=`<header class="g8modalhead">')
dialog_end = commands.index("\n  document.getElementById('g8feedback').hidden=true", dialog_start)
commands=commands.replace(" function modal(title,body,key='info'){", " function modal(title,body,key='info'){\n  assert(window.GCCV9.ownsDialog(body),'Unsupported dialog presentation.');",1)
dialog_start = commands.index('  content.innerHTML=`<header class="g8modalhead">')
dialog_end = commands.index("\n  document.getElementById('g8feedback').hidden=true", dialog_start)
commands = commands[:dialog_start] + """  window.GCCV9.renderDialog(content,{title,body,player:key==='player'});
  const feedback=content.querySelector('#g8dialogFeedback');
  feedback.textContent='';feedback.hidden=true;""" + commands[dialog_end:]
commands = commands.replace("modal('Match scorecard',X.matchScorecard(r),'scorecard')", "modal('Match scorecard',{kind:'scorebook',...X.matchScorecardData(r)},'scorecard')",1)
# Remove obsolete string-based save-status templates now rendered by React.
save_start = commands.index(' const saveStatusInner=')
save_end = commands.index('\n function warnUnsavedExit', save_start)
commands = commands[:save_start] + commands[save_end:]
old_save_patch = "  const box=document.getElementById('g8saveStatus');if(box){box.hidden=!read.savePending?.()&&!saveWarning&&!recoveryNotice();X.patch(box,saveStatusInner());}"
assert old_save_patch in commands
commands = commands.replace(old_save_patch, "  renderHud();", 1)
hud_start = commands.index('  X.patch(hud,`<div class="g8hudclub">')
hud_end = commands.index('`);', hud_start) + 3
commands = commands[:hud_start] + '  renderHud();' + commands[hud_end:]
render_marker = ' function render(changed=false){'
render_hud = """ function renderHud(){
  const presentationClub=ui.view==='story'&&ui.newCareer?null:s.userClub;
  const seasonLabel=s.year+' · '+(['matchReveal','result'].includes(ui.view)?(ui.result?.round?'Round '+ui.result.round:'Finals'):
   s.dynasty?.offseason?'Offseason':s.finals&&s.finals.stage!=='done'?'Finals':
   s.fullSchedule.length?(s.round===14?'Season complete':'Round '+(s.round+1)):s.year===2008?'Foundation':'Preseason');
  const menuItems=[
   ['Profile','careerProfile','users-group'],['How to play','how','stumps'],
   ['How it works','howItWorks','cricket'],['The breakaway story','breakawayStory','trophy'],
   ['Stuff for nerds','nerdGuide','shield-check'],
  ].map(([label,action,glyph])=>({label,action,args:[],icon:X.designIcon(glyph)}));
  const club=presentationClub?{name:presentationClub.name,abbr:presentationClub.abbr,
   colour:presentationClub.c||'#193d31',ink:X.clubInk(presentationClub)}:null;
  const saveStatus={pending:!!read.savePending?.(),slow:!!read.saveSlow?.(),warning:saveWarning,recovery:recoveryNotice()};
  hud.dataset.v9Shell='react-root';
  window.GCCV9.renderHud(hud,{club,seasonLabel,menuItems,careerItems:X.careerNavigation(),saveStatus});
 }
"""
assert render_marker in commands
commands = commands.replace(render_marker, render_hud + render_marker, 1)
stage_patch = '  X.patch(stage,body);X.accessibleTables(stage);'
assert commands.count(stage_patch) == 1
commands = commands.replace(stage_patch, """  assert(window.GCCV9.ownsStage(ui.view,body),'Missing React screen for '+ui.view);
  window.GCCV9.renderStage(stage,ui.view,body);
  stage.dataset.v9Owner='react';
  X.accessibleTables(stage);""")
start = commands.index("  if(ui.view==='recruit'){",commands.index(' X.afterTick='))
end = commands.index('  }else render(false);',start)+len('  }else render(false);')
commands = commands[:start] + '  render(false);' + commands[end:]
commands = commands.replace('  X.patch(board,X.poolBoard(annual()));','  render(false);',1)
profile_start=commands.index('  const summary=clubName?guideIntro')
profile_end=commands.index('\n });',profile_start)
commands=commands[:profile_start] + """  modal('Profile',{kind:'profile',clubName,stats},'careerProfile');""" + commands[profile_end:]
# Carry the existing guide copy across without rewriting it.
for key,title,section,grid in [
 ('how','How to play','g8playguide','g8guidegrid'),
 ('nerdGuide','Stuff for nerds','','g8guidegrid'),
 ('howItWorks','How it works','g8worksguide','g8guidegrid'),
 ('breakawayStory','The breakaway story','g8breakawayguide','g8storychapters'),
]:
 start=commands.index(f" bind('{key}',")
 end=commands.index('\n',commands.index(".join('')",start))
 legacy=commands[start:end]
 intro=legacy[legacy.index('guideIntro(')+len('guideIntro('):legacy.index(')}<div')]
 cards=legacy[legacy.index('${[',legacy.index(')}<div'))+2:legacy.index('].map(')+1]
 icon_cards = ".map(([glyph,heading,copy])=>({heading,copy,icon:X.icon(glyph)}))"
 card_model = icon_cards
 rules = '[]'
 if key == 'how':
  card_model = ".map(([heading,copy],index)=>({heading,copy,number:index+1}))"
  groups = re.findall(r"guideDisclosure\(('.*?'),`<div class=\"g8rulegrid\">(.*?)</div>`\)", legacy)
  assert len(groups) == 3
  rules = '[' + ','.join('{heading:' + heading + ',cards:[' + ','.join(
   '[' + args + ']' for args in re.findall(r'\$\{guideCard\((.*?)\)\}', body)
  ) + ']' + icon_cards + '}'
   for heading, body in groups) + ']'
 replacement=f""" bind('{key}','*',()=>{{
  const [kicker,heading,copy,opening]=[{intro}];
  const icons=Object.fromEntries([['how','stumps'],['howItWorks','cricket'],['breakawayStory','trophy'],['nerdGuide','shield-check']].map(([k,g])=>[k,X.icon(g)]));
  modal('{title}',{{kind:'guide',active:'{key}',sectionClass:'{section}',gridClass:'{grid}',
   intro:{{kicker,heading,copy,opening}},cards:{cards}{card_model},rules:{rules},icons,
  }},'{key}');
 }});"""
 commands=commands[:start]+replacement+commands[end:]
# Preserve the inspect dispatch and eligibility rules, changing only its presentation payload.
a=commands.index('  const actions=`<div class="g8actions g8playerdecision">',commands.index(' function inspect('));b=commands.index('  modal(p.name',a)
commands=commands[:a]+"""  const actions=[];
  if(canDraft)actions.push({label:'Pick '+p.name,action:'draftPlayer',args:[p.id],className:'g8primary'});
  if(canSelect)actions.push({label:s.xi.length===11?'Swap into XI':'Select for XI',action:s.xi.length===11?'swapIn':'select',args:[p.id],className:'g8primary',icon:X.designIcon(s.xi.length===11?'arrows-sort':'shirt-sport'),disabled:injury(p)?.status==='OUT'});
  if(ui.view==='team'&&roster().some(x=>x.id===p.id)&&!p.dynastyReplacement&&read.coverStatus(p.id).canSign)actions.push({label:s.dynasty.replacementFor[p.id]?'Replace cover':'Find cover',action:'cover',args:[p.id],className:'g8ghost'});
"""+commands[b:]
commands=commands.replace('`<div class="gccuiDraftSquadReport">${X.draftCompanion()}</div>`',"{kind:'draftSquad',...X.draftCompanionData()}",1)
a=commands.index("  modal(kind==='analysis'?'Squad analysis':'Recent picks'");b=commands.index('\n',a)
commands=commands[:a]+"""  modal(kind==='analysis'?'Squad analysis':'Recent picks',kind==='analysis'?{kind:'draftAnalysis',...X.draftAnalysisData()}:{kind:'recentPicks',picks:picks.map((p,i)=>({...p,displayPick:p.slot??i+1})).slice(-16).reverse().map(p=>{const abbr=p.team||p.owner,club=s.league.find(c=>c.abbr===abbr);return {number:p.displayPick,name:G.byId(p.player??p.playerId)?.name||'No selection',abbr,colour:club?.c||'#91b9d2',badge:club?X.badge(club):null};})},'draftDetail');"""+commands[b:]
commands=commands.replace("modal('Team analysis',X.teamRead()+X.developmentPanel(),'teamAnalysis')","modal('Team analysis',{kind:'teamAnalysis',analysis:X.teamAnalysisData(),development:X.developmentData()},'teamAnalysis')",1)
a=commands.index(' function tradePlayer(p)')
b=commands.index('\n',a)
commands=commands[:a]+""" function tradePlayer(p){return p?{id:p.id,name:p.name,overall:p.overall,role:p.role==='BOWL'?X.bowlingType(p):p.role==='AR'?'All-rounder':p.role==='WK-BAT'?'Wicketkeeper':X.battingJob(p),age:s.year-(p.birthYear||s.year-28)}:null;}"""+commands[b:]
a=commands.index(' function tradeImpact(){')
b=commands.index('\n }',a)+len('\n }')
old=""" function tradeImpact(){
  if(!tradeValid())return {guide:'Choose assets on both sides to review a trade.'};
  const d=tradeDeal(),afterPlayers=roster().filter(q=>!d.give.includes(q.id)&&!d.give.some(id=>s.dynasty.replacementFor[id]===q.id)).concat(d.take.map(G.byId));
  return {problem:read.packageProblem(d),keeper:roster().some(R.isKeeper)&&!afterPlayers.some(R.isKeeper),after:afterPlayers.length,departures:d.give.length};
 }"""
commands=commands[:a]+old+commands[b:]
commands=commands.replace("modal('Season averages',X.averages())","modal('Season averages',{kind:'seasonAverages',...X.clubStatTableData()})",1)
commands=commands.replace("X.archiveSeasonBody(h),'archiveSeason'","{kind:'archiveSeason',...X.archiveSeasonData(h)},'archiveSeason'",1)
# Remaining supporting dialogs: retain guards, state and existing dispatch actions.
commands=commands.replace("""modal('Start again?','<p>Starting again replaces your saved dynasty.</p><div class="g8actions">'+btn('Keep career','close',[],'g8ghost')+btn('Start again','fresh',[],'g8primary')+'</div>','fresh')""", "modal('Start again?',{kind:'careerChoice',resume:false},'fresh')",1)
commands=commands.replace("""modal('Choose your career','<p>A saved career is available. Open it, or start again with a new club.</p><p>Starting again replaces the saved career.</p><div class="g8actions">'+btn('Open saved career','continueSaved',[],'g8ghost')+btn('Start again','fresh',[],'g8primary')+'</div>','fresh')""", "modal('Choose your career',{kind:'careerChoice',resume:true},'fresh')",1)
a=commands.index('modal(c.name,X.clubBrief(c)');b=commands.index(";});",a)
commands=commands[:a]+"modal(c.name,{kind:'clubConfirm',...X.clubBriefData(c)},'club')"+commands[b:]
a=commands.index('modal(phases.find(([k])=>k===key)[1]');b=commands.index(';});',a)
commands=commands[:a]+"modal(phases.find(([k])=>k===key)[1],{kind:'ratingDetail',value:Math.round(p[key]),explanation:R.explanation(key,p),overall:Math.round(p.overall),roles:Math.round(p.roleFit),keeping:Math.round(p.keeping),options:X.phaseOptionsData(key,squad)})"+commands[b:]
a=commands.index('modal(status.currentCoverId?');b=commands.index(';});',a)
commands=commands[:a]+"""modal(status.currentCoverId?`Replace cover for ${p.name}`:`Cover ${p.name}`,{kind:'injuryCover',name:p.name,current:status.currentCoverId?status.coverName:null,options:options.slice(0,18).map(G.byId).map(q=>({id:q.id,name:q.name,country:q.country,role:q.role,roleLabel:({'BAT':'Batter','WK-BAT':'Wicketkeeper','AR':'All-rounder','BOWL':'Bowler'}[q.role]||q.role),age:s.year-q.birthYear,overall:q.overall,detail:X.roleLine(q),fitness:injury(q)?`${injury(q).status} · ${injury(q).roundsLeft} rounds`:form(q)}))},'cover')"""+commands[b:]
assert "kind:'careerChoice'" in commands and '<p>Starting again replaces your saved dynasty.</p>' not in commands
# Dialog openers are (data-action, data-args), not a live node, so Semi-final 1
# and Semi-final 2 stay distinct after a render. Trade steps keep the outer
# squad-row mark; inspect pushes an inner scout mark and its dialog scroll.
opener_decl = "let busy=false,lastSignature='',archiveReturn='season',dialogOpener=null,pendingFocus=null,pendingScrollTop=false;"
assert commands.count(opener_decl) == 1
commands = commands.replace(opener_decl, opener_decl.replace('dialogOpener=null,', 'dialogOpener=null,openerStack=[],'), 1)
commands = commands.replace(
 " function closeDialog(){if(ui.modal==='club'&&!s.userClub)s.selectedClub=null;if(dialog.open)dialog.close();ui.modal=null;document.getElementById('g8feedback').hidden=false;const opener=dialogOpener;dialogOpener=null;opener?.focus?.({preventScroll:true});if(!document.hidden&&!['home','story'].includes(ui.view))clock.resume();}",
 """ function dialogMark(node){
  const menu=node?.closest?.('.gccUtilityMenu');
  const el=menu?menu.querySelector('summary'):node?.closest?.('button[data-action]');
  return {shellId:el?.matches('.gccShellControl')?el.id:'',action:el?.dataset?.action||'',args:el?.dataset?.args??'',scout:el?.getAttribute?.('data-trade-scout')||'',summary:!!menu,page:window.scrollY,dialog:dialog.open?dialog.scrollTop:0};
 }
 function resolveDialogMark(mark){
  if(!mark)return null;
  if(mark.summary){const summary=document.querySelector('.gccUtilityMenu summary');if(summary)return summary;}
  if(mark.scout){const scout=document.querySelector('[data-trade-scout="'+String(mark.scout).replace(/[^0-9]/g,'')+'"]');if(scout&&!scout.disabled&&scout.getClientRects().length)return scout;}
  if(mark.shellId){const control=document.getElementById(mark.shellId);if(control&&!control.disabled&&control.getClientRects().length)return control;}
  if(!mark.action)return null;
  return [...document.querySelectorAll('button[data-action]')].find(b=>b.dataset.action===mark.action&&(b.dataset.args||'')===(mark.args||'')&&!b.disabled&&b.getClientRects().length)||null;
 }
 function fallbackDialogControl(){
  const root=document.getElementById('g8stage');
  return root?.querySelector('.g8managerow [data-action="trade"]:not(:disabled)')
   ||root?.querySelector('.g8managerow [data-action="release"]:not(:disabled)')
   ||root?.querySelector('[data-v9-final-squad] [data-action="finalCut"]:not(:disabled),[data-v9-final-squad] [data-action="inspect"]:not(:disabled)')
   ||root?.querySelector('[data-action="lodgeList"]:not(:disabled),[data-action="annualTeam"]:not(:disabled)')
   ||root?.querySelector('[data-action="offseasonPane"]:not(:disabled)')
   ||root?.querySelector('[data-action="reviewList"]:not(:disabled),[data-action="keepSquad"]:not(:disabled)')
   ||null;
 }
 function focusDialogMark(mark,fallback){
  const next=resolveDialogMark(mark)||(fallback?fallbackDialogControl():null);
  if(mark&&Number.isFinite(mark.page))window.scrollTo({left:window.scrollX,top:mark.page,behavior:'instant'});
  next?.focus?.({preventScroll:true});
  return next;
 }
 function closeDialog(){if(ui.modal==='club'&&!s.userClub)s.selectedClub=null;if(dialog.open)dialog.close();ui.modal=null;document.getElementById('g8feedback').hidden=false;const mark=openerStack[0]||null;openerStack=[];dialogOpener=null;if(mark)focusDialogMark(mark,!mark.summary&&!!mark.action);if(!document.hidden&&!['home','story'].includes(ui.view))clock.resume();}""",
 1)
commands = commands.replace(
 "if(!replacing)dialogOpener=document.activeElement?.closest?.('.gccUtilityMenu')?.querySelector('summary')||document.activeElement;",
 "if(!replacing){openerStack=[dialogMark(document.activeElement)];dialogOpener=document.activeElement;}else if(key==='player'&&['trade','undrafted','tradeReview','mobileSquad'].includes(previousKey))openerStack.push(dialogMark(document.activeElement));",
 1)
close_bind = " bind('close','*',()=>{const back=ui.modal==='player'?ui.scoutReturn:null,scroll=ui.scoutReturnScroll;ui.scoutReturn=null;ui.scoutReturnScroll=null;if(back==='mobileSquad'){const id=Number(ui.selectedPlayer);draftSquadDialog();if(Number.isFinite(scroll))dialog.scrollTop=scroll;content.querySelector(`.gccuiPickedPlayer[data-args=\"[${id}]\"]`)?.focus({preventScroll:true});return;}closeDialog();if(back==='trade'){tradeDialog();content.querySelector(`[data-trade-scout=\"${Number(ui.selectedPlayer)}\"]`)?.focus({preventScroll:true});}else if(back==='tradeReview'){ui.modal='trade';commands.propose();}if(back&&ui.modal&&Number.isFinite(scroll))dialog.scrollTop=scroll;});"
assert commands.count(close_bind) == 1
commands = commands.replace(close_bind, """ bind('close','*',()=>{const back=ui.modal==='player'?ui.scoutReturn:null;const nested=openerStack.length>1?openerStack.pop():null;const scroll=nested&&Number.isFinite(nested.dialog)?nested.dialog:ui.scoutReturnScroll;ui.scoutReturn=null;ui.scoutReturnScroll=null;if(back==='mobileSquad'){const id=Number(ui.selectedPlayer);draftSquadDialog();if(Number.isFinite(scroll))dialog.scrollTop=scroll;(content.querySelector(`.gccuiPickedPlayer[data-args=\"[${id}]\"]`)||resolveDialogMark(nested))?.focus({preventScroll:true});return;}if(back==='trade'||back==='undrafted'){tradeDialog();if(Number.isFinite(scroll))dialog.scrollTop=scroll;(content.querySelector(`[data-trade-scout=\"${Number(ui.selectedPlayer)}\"]`)||resolveDialogMark(nested))?.focus({preventScroll:true});return;}if(back==='tradeReview'){ui.modal='trade';commands.propose();if(Number.isFinite(scroll))dialog.scrollTop=scroll;resolveDialogMark(nested)?.focus({preventScroll:true});return;}closeDialog();});""", 1)
# Keep the analysis trigger's disclosure state aligned with the existing modal controller.
for old, new in (
    ("ui.modal=null;document.getElementById('g8feedback').hidden=false;", "ui.modal=null;stage.querySelector('.gccuiAnalysis')?.setAttribute('aria-expanded','false');stage.querySelector('.gccMatchControl[data-action=prepare]')?.setAttribute('aria-expanded','false');document.getElementById('g8feedback').hidden=false;"),
    ("if(!dialog.open)dialog.showModal();X.accessibleTables(content);", "if(!dialog.open)dialog.showModal();stage.querySelector('.gccuiAnalysis')?.setAttribute('aria-expanded',String(key==='teamAnalysis'));stage.querySelector('.gccMatchControl[data-action=prepare]')?.setAttribute('aria-expanded',String(key==='prepare'));X.accessibleTables(content);"),
    ("ui.modal=null;if(dialog.open)dialog.close();", "ui.modal=null;stage.querySelector('.gccuiAnalysis')?.setAttribute('aria-expanded','false');stage.querySelector('.gccMatchControl[data-action=prepare]')?.setAttribute('aria-expanded','false');if(dialog.open)dialog.close();openerStack.length=0;"),
):
    assert commands.count(old) == 1, old
    commands = commands.replace(old, new)
# Synchronize shell dialog disclosure through the rollout opener stack.
for old, new in (
    (" function closeDialog(){", """ function setShellDialogExpanded(expanded){
  resolveDialogMark(openerStack[0])?.closest('.gccShellControl[aria-haspopup=dialog]')
   ?.setAttribute('aria-expanded',String(expanded));
 }
 function closeDialog(){setShellDialogExpanded(false);"""),
    ("X.accessibleTables(content);if(replacing)", "setShellDialogExpanded(true);X.accessibleTables(content);if(replacing)"),
    ("  stage.dataset.v9Owner='react';", "  stage.dataset.v9Owner='react';if(dialog.open)setShellDialogExpanded(true);"),
    ("if(b.matches('.g8candidate'))b.focus", "if(b.matches('.g8candidate,.gccShellControl[aria-haspopup=dialog]'))b.focus"),
):
    assert commands.count(old) == 1, old
    commands = commands.replace(old, new)

# Keep a pending club guide separate from the confirmed selection.
for old, new in (
    ("menu.querySelector('summary')?.focus();", "menu.querySelector('summary')?.focus({preventScroll:true});"),
    ("if(ui.modal==='club'&&!s.userClub)s.selectedClub=null;", "if(ui.modal==='club')ui.clubGuideIndex=null;"),
    ("G.selectClub(i);const c=s.league[i];modal", "ui.clubGuideIndex=i;const c=s.league[i];modal"),
    ("assert(s.selectedClub!==null,'Choose a club.');G.confirmClub();",
     "assert(ui.modal==='club'&&Number.isInteger(ui.clubGuideIndex),'Choose a club.');G.selectClub(ui.clubGuideIndex);ui.clubGuideIndex=null;G.confirmClub();"),
):
    assert commands.count(old) == 1, old
    commands = commands.replace(old,new)

# Keep the annual final list in the persisted dynasty view until the player opens the XI.
for before, after in (
    ('function completeDraft(){', 'function completeDraft(skipRecap=false){'),
    ("if(o.phase==='cuts')D.finishOffseason();if(o.phase!=='ready')return false;D.enterTeamRoom();",
     "const lodging=o.phase==='cuts';if(lodging)D.finishOffseason();if(o.phase!=='ready')return false;\n    if(!skipRecap){if(lodging)render(true);return lodging;}D.enterTeamRoom();"),
    ("'The league draft is not complete.');completeDraft();", "'The league draft is not complete.');completeDraft(true);"),
    ("status:tradeStatus(),sides:[side(true),side(false)],impact:tradeImpact(),blocked:!tradeValid()||!tradeFitsBudget(),",
     "status:impact.problem?(tradeFitsBudget()?'Can review, but cannot send: ':'Cannot send: ')+impact.problem:tradeStatus(),sides:[side(true),side(false)],impact,blocked:!tradeValid()||!tradeFitsBudget(),"),
    ("  modal('Build a trade',{kind:'tradeBuilder',", "  const impact=tradeImpact();\n  modal('Build a trade',{kind:'tradeBuilder',"),
):
    assert commands.count(before)==1,before
    commands=commands.replace(before,after)
ordered[dispatch] = commands.encode()

# Season navigation is a typed view model rendered by the React HUD component.
career_nav = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '051-career-ui-core.js')
career_nav_js = ordered[career_nav].decode()
old_nav = """ X.careerNavigation=()=>{
  if(!X.regularWorkspace())return '';const current=ui.view==='team'?'squad':ui.view==='season'?({players:'stats',leaguePlayers:'stats',ladder:'ladder',fixtures:'fixtures'}[ui.seasonTab]||'matchday'):'';
  return `<nav class="g8careernav" aria-label="Season navigation">${[['matchday','Matchday'],['squad','My XI'],['ladder','Ladder'],['fixtures','Fixtures'],['stats','Stats']].map(([key,label])=>btn(label,'careerSection',[key],'g8navitem '+(current===key?'selected':'')).replace('type="button"',`type="button" ${current===key?'aria-current="page"':''}`)).join('')}</nav>`;
 };"""
new_nav = """ X.careerNavigation=()=>{
  if(!X.regularWorkspace())return [];
  const current=ui.view==='team'?'squad':ui.view==='season'?({players:'stats',leaguePlayers:'stats',ladder:'ladder',fixtures:'fixtures'}[ui.seasonTab]||'matchday'):'';
  const glyphs={matchday:'cricket',squad:'shirt-sport',ladder:'trophy',fixtures:'calendar-event',stats:'chart-bar'};
  return [['matchday','Matchday'],['squad','My XI'],['ladder','Ladder'],['fixtures','Fixtures'],['stats','Stats']]
   .map(([key,label])=>({key,label,selected:current===key,icon:X.designIcon(glyphs[key])}));
 };"""
assert old_nav in career_nav_js
career_nav_js = career_nav_js.replace(old_nav, new_nav, 1)
ordered[career_nav] = career_nav_js.encode()
core = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '051-career-ui-core.js')
core_js = ordered[core].decode()
start = core_js.index(' const abilityRead=')
end = core_js.index('\n', start)
core_js = core_js[:start] + """ const abilityData=(label,value)=>{
  const n=Math.max(0,Math.min(99,Math.round(Number(value)||0)));
  return {label,value:n,tone:ratingTone(n)};
 };
 const abilityRead=(label,value)=>window.GCCV9.ability(abilityData(label,value));""" + core_js[end:]
core_js = core_js.replace('ratingTone,abilityRead,compareRead', 'ratingTone,abilityRead,abilityData,compareRead')
ordered[core] = bundle + b'\n;\n' + core_js.encode()
roles = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '055-player-roles.js')
role_js = ordered[roles].decode()
start = role_js.index('  if(!ps.length)return', role_js.index(' X.teamRead='))
end = role_js.index('  const building=', start)
role_js = role_js[:start] + """  if(!ps.length)return window.GCCV9.analysis({
   heading:'Choose your XI',detail:'Select players to see how your batting, bowling and wicketkeeping fit together.',
  });
  if(!squad&&ps.length<11){
   const needed=11-ps.length;
   return window.GCCV9.analysis({
    heading:`${ps.length} of 11 selected`,
    detail:`Select ${needed} more player${needed===1?'':'s'} to see your XI rating and how the full side fits together.`,
   });
  }
""" + role_js[end:]
start = role_js.index('  const show=ranked.slice', start)
end = role_js.index('\n };', start)
role_js = role_js[:start] + """  const ratings=ranked.map(({label,value})=>X.abilityData(label,value));
  return window.GCCV9.analysis({
   eyebrow:squad?(building?'SELECTED PLAYERS':'SQUAD PROJECTION'):'YOUR XI',
   overall:fit.length?Math.round(profile.overall):'—',
   tone:fit.length?X.ratingTone(profile.overall):'#c4d7e5',cover,
   sectionTitle:building?'Skills of players selected so far':'Lowest-rated areas',
   primary:ratings.slice(0,3),additional:ratings.slice(3),
  });""" + role_js[end:]
role_js=role_js.replace(' X.teamRead=(squad=false)=>{',' X.teamAnalysisData=(squad=false)=>{',1)
# Verify the original signature and replace all returns within this function only.
a=role_js.index(' X.teamAnalysisData=');b=role_js.index('\n };',a)+len('\n };')
section=role_js[a:b].replace('return window.GCCV9.analysis({','return {').replace('  });','  };')
role_js=role_js[:a]+section+'\n X.teamRead=squad=>window.GCCV9.analysis(X.teamAnalysisData(squad));'+role_js[b:]
role_js=role_js.replace(' X.draftSquadAnalysis=()=>{', ' X.draftAnalysisData=()=>{',1)
a=role_js.index('  return `<section class="gccSquadAnalysis">');b=role_js.index('\n };',a)
role_js=role_js[:a]+"""  return {club:club.name,figures,analysis:d.n?X.teamAnalysisData(true):null};"""+role_js[b:]
a=role_js.index(' X.draftSquadSummary=');b=role_js.index('\n };',a)+len('\n };')
role_js=role_js[:a]+""" X.draftSquadSummaryData=(d=X.draftRead())=>{
  const available=d.ps.filter(p=>injury(p)?.status!=='OUT').length;
  return {available,rating:available?Math.round(d.profile.overall):'—',tone:available?X.ratingTone(d.profile.overall):'#c5d9e8'};
 };
 X.draftSquadSummary=d=>window.GCCV9.draftSummary(X.draftSquadSummaryData(d));
 X.draftSquadAnalysis=()=>window.GCCV9.draftAnalysis(X.draftAnalysisData());"""+role_js[b:]
ordered[roles] = role_js.encode()
reads = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '053-cricket-reads.js')
reads_js = ordered[reads].decode()
start = reads_js.index('  return `<div class="gccPitchBrief">')
end = reads_js.index('\n };', start)
reads_js = reads_js[:start] + """  return {
   description:window.GCC8_CLUB_EXPANSION?.groundReads[c.abbr]||F.groundStory(c),
   signals:signals.map(([label,key])=>({label,value:F.groundBand(conditions[key]||0,key).label})),
   weather:w,
  };""" + reads_js[end:]
reads_js=reads_js.replace(' X.groundDetail=c=>{',' X.groundDetailData=c=>{',1)
end=reads_js.index('\n };',reads_js.index(' X.groundDetailData='))+len('\n };')
reads_js=reads_js[:end]+'\n X.groundDetail=c=>c?window.GCCV9.pitch(X.groundDetailData(c)):\'\';'+reads_js[end:]
start = reads_js.index('  return `<section class="g8matchread">')
end = reads_js.index('\n };', start)
reads_js = reads_js[:start] + """  const userIsHome=s.userClub.abbr===fx.home.abbr;
  return window.GCCV9.matchup({rows:rows.map(([label,yours,theirs])=>{
   const even=Math.abs(yours-theirs)<4,ahead=yours>theirs;
   const pairs=userIsHome?[[s.userClub,yours],[op,theirs]]:[[op,theirs],[s.userClub,yours]];
   return {label,edge:even?'even':ahead?'you':'them',verdict:even?'Evenly matched':ahead?'Your edge':'Their edge',
    bars:pairs.map(([club,value])=>({
     abbr:club.abbr,colour:club.c,ink:X.clubInk(club),rating:Math.round(value),
     tone:X.ratingTone(Math.round(value)),strength:Math.max(0,Math.min(100,value*100/99)),
    })),
   };
  })});""" + reads_js[end:]
start = reads_js.index('  return `<section class="g8matchsummary">')
end = reads_js.index('\n };',start)
reads_js = reads_js[:start] + """  return window.GCCV9.resultSummary({tied:!!r.superOver,detail:line,
   lost:mine.wickets,taken:theirs.wickets,showNote:!!p&&!r.superOver});""" + reads_js[end:]
start = reads_js.index('   const scale=', reads_js.index(' X.resultRead='))
end = reads_js.index(' X.draftHints=',start)
reads_js = reads_js[:start] + """   return {label:l,yours:mine[k],theirs:theirs[k],balls:a,opponentBalls:b,note};
  };
  const mark=c=>({abbr:c.abbr,colour:c.c,ink:X.clubInk(c)});
  const opponent=r.home.abbr===s.userClub.abbr?r.away:r.home;
  return {
   phases:[[r.homeInnings?.deliveryVersion===1?'Powerplay + surge':'Powerplay','pp'],['Middle overs','mid'],['Death','death']].map(([label,key])=>phase(label,key)),
   own:mark(s.userClub),opponent:mark(opponent),standout:star,weather:r.weather,
  };
 };
 X.resultRead=r=>r?window.GCCV9.resultAnalysis(X.resultReadData(r)):'';
 X.superOverRead=r=>window.GCCV9.superOvers({rounds:r?.superOver?.rounds,legacy:!!r?.tieBreak});
""" + reads_js[end:]
reads_js=reads_js.replace(' X.resultRead=r=>{',' X.resultReadData=r=>{',1)
start = reads_js.index(' X.seasonRead=()=>')
end = reads_js.index(' X.revealControls=', start)
reads_js = reads_js[:start] + """ X.seasonAnalysisData=()=>{
  const a=F.teamAverages();
  if(!a?.matches)return {matches:0,rows:[]};
  // Batting and bowling use actual deliveries; performance uses the league table's
  // competition NRR (all-out innings charged the full allocation, no Super Overs).
  const t=s.table[s.userClub.abbr];
  const nrr=Number.isFinite(t?.nrr)?Number(t.nrr.toFixed(2)):null;
  const metric=(label,value)=>({label,value});
  return {matches:a.matches,rows:[
   {label:'Batting',metrics:[metric('Runs per over',a.runRate.toFixed(2)),metric('Wickets lost / match',a.avgWicketsLost.toFixed(1))]},
   {label:'Bowling',metrics:[metric('Economy rate',a.economy.toFixed(2)),metric('Wickets taken / match',a.avgWicketsTaken.toFixed(1))]},
   {label:'Performance',metrics:[metric('Net run rate',nrr===null?'—':(nrr>0?'+':'')+nrr.toFixed(2)),metric('Win percentage',t?.p?(100*t.w/t.p).toFixed(1)+'%':'—')]}
  ]};
 };
 X.seasonRead=()=>window.GCCV9.seasonAnalysis(X.seasonAnalysisData());
""" + reads_js[end:]
start = reads_js.index(' X.leaders=()=>')
end = reads_js.index('\n})();',start)
reads_js = reads_js[:start] + """ X.leaderTableData=()=>{
  const rows=Object.entries(s.playerSeasonStats).map(([id,t])=>({p:G.byId(Number(id)),t})).filter(x=>x.p&&x.t.matches);
  const runs=rows.slice().sort((a,b)=>b.t.runs-a.t.runs).slice(0,10);
  const wickets=rows.filter(x=>x.t.bowlBalls).sort((a,b)=>b.t.wickets-a.t.wickets||a.t.runsConceded/a.t.bowlBalls-b.t.runsConceded/b.t.bowlBalls).slice(0,10);
  const table=(caption,list,bat)=>({caption,columns:[['Player'],['M'],bat?['Runs','Runs']:['Wkts','Wickets'],bat?['SR','Strike rate']:['Econ','Economy']],
   rows:list.map(({p,t})=>({id:p.id,name:p.name,values:[t.matches,bat?t.runs:t.wickets,
    bat?(t.balls?t.runs*100/t.balls:0).toFixed(1):(t.bowlBalls?t.runsConceded*6/t.bowlBalls:0).toFixed(2)]})),
  });
  return {league:true,tables:[table('Leading runs',runs,true),table('Leading wickets',wickets,false)]};
 };
 X.leaders=()=>window.GCCV9.playerStatTables(X.leaderTableData());
 X.statsPlayer=p=>X.btn(p.name,'inspect',[p.id],'gccuiStatPlayer').replace('type="button"',`type="button" aria-label="View ${X.esc(p.name)} player report"`);
 X.clubStatTableData=()=>{
  const players=X.clubSeasonRecords();
  const rows=values=>players.map(({p,t})=>({id:p.id,name:p.name,values:values(t)}));
  return {league:false,tables:[
   {caption:'For your club this season',columns:['Player','M','Runs','Avg','SR','Wkts','Econ'].map(label=>[label]),
    rows:rows(t=>[t.matches||0,t.runs||0,t.outs?(t.runs/t.outs).toFixed(1):'–',
     t.balls?(t.runs*100/t.balls).toFixed(1):'–',t.wickets||0,t.bowlBalls?(t.runsConceded*6/t.bowlBalls).toFixed(2):'–'])},
   {caption:`${s.year} · ${s.userClub.name} season detail, including finals`,detail:true,
    columns:['Player','High score','4s','6s','Bowling avg','Best bowling'].map(label=>[label]),
    rows:rows(t=>[t.bestRuns||0,t.fours||0,t.sixes||0,t.wickets?(t.runsConceded/t.wickets).toFixed(1):'–',
     t.bowlBalls?`${t.bestWickets||0}/${t.bestBowlingRuns??'–'}`:'–'])},
  ]};
 };
 X.installDetailedAverages=()=>{X.averages=()=>window.GCCV9.playerStatTables(X.clubStatTableData());};
""" + reads_js[end:]
# Keep the exact original rating selection and phase calculations.
a=reads_js.index(' X.playerPhases=p=>');b=reads_js.index(' X.careerStage=',a)
reads_js=reads_js[:a]+""" X.playerPhasesData=p=>{
  const group=(title,glyph,values)=>({title,icon:X.icon(glyph),values:values.map(([label,n])=>({label,value:Math.round(n),tone:X.ratingTone(n)}))});
  const batting=[['Powerplay',R.batPhaseScore(p,'powerplay')],['Middle',R.batPhaseScore(p,'middle')],['Death',R.batPhaseScore(p,'death')]],bowling=[['New ball',R.bowlPhaseScore(p,'newBall')],['Middle',R.bowlPhaseScore(p,'middle')],['Death',R.bowlPhaseScore(p,'death')]];
  return [group('Batting','cricket',batting),...(R.bowlingWorkload(p)>0?[group('Bowling','cricket-ball',bowling)]:[])];
 };
 X.playerPhases=p=>window.GCCV9.playerPhases(X.playerPhasesData(p));
"""+reads_js[b:]
reads_js=reads_js.replace(" X.playerRead=(p,section='all')=>{",' X.playerSkillsData=p=>{',1)
a=reads_js.index('  const skillList=');b=reads_js.index('\n };',a)+len('\n };')
reads_js=reads_js[:a]+"""  return {core:core.map(([label,value])=>X.abilityData(label,value)),details:rows.map(([label,value])=>X.abilityData(label,value))};
 };
 X.playerRead=p=>window.GCCV9.playerSkills(X.playerSkillsData(p));"""+reads_js[b:]
a=reads_js.index(' X.seasonPlan=()=>{')
b=reads_js.index('\n };',a)+len('\n };')
old=reads_js[a:b]
old=old.replace(' X.seasonPlan=',' X.seasonPlanData=',1).replace("if(!reads.length)return '';","if(!reads.length)return null;")
old=old[:old.index('  return `<section class="g8seasonplan">')]+"""  return {final:s.year===2026,note,rows:reads.map(v=>({label:labels[v.k],scored:v.for.toFixed(2),conceded:v.against.toFixed(2)}))};
 };"""
reads_js=reads_js[:a]+old+'\n X.seasonPlan=()=>window.GCCV9.seasonPlan(X.seasonPlanData());'+reads_js[b:]
# Structured archive and season-review presentation models.
a=reads_js.index(' X.historyRead=()=>{'); b=reads_js.index('\n };',a)+len('\n };')
reads_js=reads_js[:a]+""" X.historyData=()=>{
  const r=read.records(),honours=read.honours(),legends=read.legends();
  const record=(label,p,value)=>({label,name:p?.name||'No record yet',value});
  return {records:[record('Career runs',r.careerRuns,r.careerRuns?.runs||0),record('Career wickets',r.careerWickets,r.careerWickets?.wickets||0),record('Career sixes',r.careerSixes,r.careerSixes?.sixes||0),record('Most matches',r.careerMatches,r.careerMatches?.matches||0),record('Highest score',r.highScore,r.highScore?.st?.bestRuns||0),record('Best bowling',r.bestBowling,r.bestBowling?`${r.bestBowling.st.bestWickets}/${r.bestBowling.st.bestBowlingRuns}`:'–'),record('Most runs in a season',r.seasonRuns,r.seasonRuns?.st?.runs||0),record('Most wickets in a season',r.seasonWickets,r.seasonWickets?.st?.wickets||0)],
   legends:legends.slice(0,5).map(p=>({name:p.name,detail:`${p.seasons} ${p.seasons===1?'season':'seasons'} · ${p.runs} runs · ${p.wickets} wickets`})),honours:honours.map(c=>({name:c.name,detail:`${c.titles} ${c.titles===1?'title':'titles'} · ${c.wins} wins`}))};
 };
 X.historyRead=()=>window.GCCV9.historyRecords(X.historyData());"""+reads_js[b:]
a=reads_js.index(' X.seasonProgress=()=>{');b=reads_js.index('\n };',a)+len('\n };')
old=reads_js[a:b].replace('X.seasonProgress=','X.seasonProgressData=',1).replace("return '';","return null;")
old=old[:old.index('  return `<p')]+"""  return {heading:`${phrase} ${delta===0?'as':'than'} ${prior.year}.`,detail:`${prior.wins} then · ${table.w} now. League matches only.`};
 };"""
reads_js=reads_js[:a]+old+'\n X.seasonProgress=()=>window.GCCV9.seasonProgress(X.seasonProgressData());'+reads_js[b:]
a=reads_js.index(' X.seasonContributors=()=>{');b=reads_js.index('\n };',a)+len('\n };')
old=reads_js[a:b].replace('X.seasonContributors=','X.seasonContributorsData=',1)
old=old[:old.index('  return `<div')]+"""  return {bat:bat.map(({p,t})=>({name:p.name,detail:`${t.runs} runs · SR ${(t.runs*100/t.balls).toFixed(1)}`})),bowl:bowl.map(({p,t})=>({name:p.name,detail:`${t.wickets} wickets · Econ ${(t.runsConceded*6/t.bowlBalls).toFixed(2)}`}))};
 };"""
reads_js=reads_js[:a]+old+'\n X.seasonContributors=()=>window.GCCV9.seasonContributors(X.seasonContributorsData());'+reads_js[b:]
# Native match preview, rating options and club confirmation data.
reads_js=reads_js.replace(' X.matchRead=fx=>{',' X.matchReadData=fx=>{',1).replace('return window.GCCV9.matchup({rows:rows.map','return {rows:rows.map',1)
a=reads_js.index(' X.matchReadData=');b=reads_js.index(' X.phaseBalls=',a)
part=reads_js[a:b].replace('  })});','  })};',1)
reads_js=reads_js[:a]+part+' X.matchRead=fx=>fx?window.GCCV9.matchup(X.matchReadData(fx)):\'\';\n'+reads_js[b:]
a=reads_js.index(' X.phaseOptions=');b=reads_js.index('\n };',a)+len('\n };')
part=reads_js[a:b].replace(' X.phaseOptions=',' X.phaseOptionsData=',1).replace("if(!fn)return '';","if(!fn)return null;")
part=part[:part.index('  return `<div class="g8phaseoptions">')]+"""  return {squad,options:options.map(({p,score})=>({id:p.id,name:p.name,ability:X.abilityData('Ability',score)}))};
 };"""
reads_js=reads_js[:a]+part+reads_js[b:]
a=reads_js.index(' X.clubBrief=c=>');b=reads_js.index('\n',a)
reads_js=reads_js[:a]+""" X.clubBriefData=c=>{const p=X.clubStory(c),plan=X.clubPlan(c),groundRead=window.GCC8_CLUB_EXPANSION?.groundReads[c.abbr]||F.groundStory(c);return {name:c.name,colour:c.c,ink:X.clubInk(c),badge:badge(c),meta:[p.city,c.displayRegion||c.region,c.league],identity:String(p.identity||'').trim()!==String(groundRead||'').trim()?p.identity:null,ground:c.ground,trait:c.trait,groundRead,plan,bands:[['Pace & carry','pace'],['Spin & grip','spin'],['Boundaries','boundary']].map(([label,key])=>{const value=c.conditions?.[key]||0;return {label,band:F.groundBand(value,key).label,position:Math.max(5,Math.min(95,50+Number(value)*10)),ends:key==='boundary'?['Large','Balanced','Short']:key==='spin'?['Skids on','Neutral','Grips']:['Less help','Neutral','More help']};})};};"""+reads_js[b:]
ordered[reads] = reads_js.encode()
management = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '061-list-management.js')
management_js = ordered[management].decode()
start = management_js.index(' X.managementGround=')
end = management_js.index('\n', start)
management_js = management_js[:start] + """ X.managementGroundData=()=>{
  const data=X.managementConditions(),club=data?.fx.home||s.userClub;
  return {next:!!data,name:club.ground,
   description:data?.text||club.trait,icon:X.icon('building-stadium')};
 };
 X.managementGround=()=>window.GCCV9.venue(X.managementGroundData());""" + management_js[end:]
start = management_js.index(' X.managementBrief=')
end = management_js.index('\n',start)
management_js = management_js[:start] + """ X.managementBrief=(selection=false)=>{
  const conditions=selection?null:X.managementConditions()?.text;
  const decisions=X.managementDecisions().map(({p,text,detail})=>({id:p.id,name:p.name,text,detail}));
  return window.GCCV9.managementBrief({decisions,conditions});
 };""" + management_js[end:]
management_js=management_js.replace(' X.offseasonSteps=()=>{',' X.offseasonStepsData=()=>{',1)
start = management_js.index('  return `<ol class="g8offseasonsteps"')
end = management_js.index('\n };',start)
management_js = management_js[:start] + """  const steps=[['Squad update','Review your players']];
  if(o.phase!=='market'||roster().length!==15)steps.push(['Draft room','Fill vacant places']);
  steps.push(['Opening XI','Name your side']);
  return {active,steps};""" + management_js[end:]
management_js=management_js.replace(' X.offseasonMarket=', ' X.offseasonSteps=()=>window.GCCV9.offseasonSteps(X.offseasonStepsData());\n X.offseasonMarket=',1)
start = management_js.index('<section class="g8annualhero">',management_js.index(' X.offseasonMarket='))
end = management_js.index('</section>${X.scoutingBrief()}',start)+len('</section>')
management_js = management_js[:start] + """${window.GCCV9.offseasonOverview({
   club:s.userClub.name,year:s.year,vacancies,staying:players.length,retired:retired.map(p=>p.name),
   need:m.need,issues:X.managementSummaryData(),
  })}""" + management_js[end:]
start = management_js.index(' X.managementRows=')
end = management_js.index('\n',start)
management_js = management_js[:start] + """ X.managementRows=()=>{
  const m=X.offseasonState(),tradeIcon=X.designIcon('users-group');
  return X.filterSquad(m.players).map(p=>({
   id:p.id,name:p.name,role:p.role,roleLabel:X.roleLine(p),overall:p.overall,
   status:X.managementTagData(p),releaseDisabled:!m.remaining||!!p.dynastyReplacement,tradeIcon,
  }));
 };""" + management_js[end:]
start=management_js.index(' X.offseasonMarket=')
end=management_js.index('\n };',start)+len('\n };')
management_js=management_js[:start]+""" X.departureData=()=>{const m=X.offseasonState(),b=read.departureBudget();return {retired:b.retired,remaining:b.remaining,releases:m.remaining,trades:read.tradeAllowance(),vacancies:m.vacancies};};
 X.pickGuideData=()=>{const o=s.dynasty?.offseason;if(!o?.lottery?.length)return null;const mine=read.pickSlots().map((p,i)=>({...p,number:i+1})).filter(p=>p.owner===s.userClub.abbr);return {mine:mine.map(p=>({number:p.number,round:p.round,supplementary:p.supplementary,from:p.original!==s.userClub.abbr?p.original:null})),snake:o.supplementSnakePolicy===1};};
 X.scoutingBriefData=()=>{const brief=X.cleanSeasonBrief(X.ui.seasonBrief);if(!brief)return {unavailable:true};const labels={pp:'Field-restriction overs',mid:'Middle overs',death:'Death overs'};return {year:brief.year,market:s.dynasty?.offseason?.phase==='market',phases:brief.phases.filter(p=>p.batBalls>=36&&p.bowlBalls>=36).sort((a,b)=>(a.scored-a.conceded)-(b.scored-b.conceded)).map(p=>({...p,label:labels[p.key]}))};};
 X.offseasonMarket=()=>{
  const m=X.offseasonState(),{players,retired,released,vacancies,remaining}=m,managing=X.ui.offseasonPane==='players';
  const heading={kicker:`${s.year} · SQUAD UPDATE`,title:managing?'Manage squad':'Prepare your squad',
   description:managing?'Review roles, fitness and requests before changing your squad.':'Players stay automatically. Make changes only where you want them.',
   art:X.icon('stumps'),icon:X.icon('cricket')};
  const scouting=X.scoutingBriefData();
  if(managing)return {heading,managing,scouting,players:players.length,remaining,allowance:X.departureData(),
   filters:X.ui.squadFilter||'ALL',managed:X.managementRows(),
   continueAction:vacancies?'reviewList':'keepSquad',continueLabel:vacancies?'Continue to draft draw':'Keep squad · review XI',
   rules:'management',
  };
  const groups=[['Retired',retired,'No retirements this year.'],['Released',released,''],['Traded out',m.tradedOut,''],['Joined the squad',m.incoming,'']].filter(([title,list])=>title==='Retired'||list.length).map(([title,list,empty])=>({title,empty,players:list.map(p=>({id:p.id,name:p.name,role:X.roleLine(p)}))}));
  const newcomers=m.o.arrivals.map(G.byId).filter(Boolean).sort((a,b)=>b.overall-a.overall);
  return {heading,managing,scouting,steps:X.offseasonStepsData(),development:X.developmentData(),
   overview:{club:s.userClub.name,year:s.year,vacancies,staying:players.length,retired:retired.map(p=>p.name),need:m.need,issues:X.managementSummaryData()},
   rules:X.departureData(),movements:groups,analysis:X.teamAnalysisData(true),
   arrivals:{count:m.o.arrivals.length,players:newcomers.map(X.arrivalData)},
  };
 };""" + management_js[end:]
# Management data adapters retain the pinned state machine and original action gates.
a=management_js.index(' X.developmentPanel=')
management_js=management_js[:a]+""" X.developmentData=()=>{
  const retained=new Set(roster().filter(p=>!p.dynastyRetired).map(p=>p.id)),rows=(s.dynasty?.developmentByYear?.[s.year]||[]).filter(r=>r.owner===s.userClub?.abbr&&retained.has(r.playerId)),D=window.GCC8_DEVELOPMENT;
  if(!rows.length)return null;
  const data=r=>({id:r.playerId,name:r.name,delta:r.delta,from:r.fromOverall,to:r.toOverall,recorded:!!r.skills,changes:D.changes(r)});
  return {year:s.year,top:D.summary(rows).map(data),rows:rows.map(data)};
 };
"""+management_js[a:]
a=management_js.index(' X.managementTag=')
management_js=management_js[:a]+""" X.managementTagData=(p,omitSteady=false)=>{const q=X.managementState().players[p.id],injury=X.injury(p),tags=[];if(q){const form=X.form(p);if(!omitSteady||form!=='Steady')tags.push({text:form});}if(injury)tags.push({text:injury.status,tone:'alert'});if(q){const c=concern(q);if(c)tags.push({text:c,tone:'alert'});else if(q.promise?.status==='active')tags.push({text:'Commitment active',tone:'promise'});}return tags;};
"""+management_js[a:]
a=management_js.index(' X.managementPlayer=')
management_js=management_js[:a]+""" X.managementPlayerData=p=>{
  const q=X.managementState().players[p.id];if(!q||!['team','season','dynasty','finals','result'].includes(X.ui.view))return null;
  const r=recent(p),injury=X.injury(p),active=q.promise?.status==='active',closed=!X.managementTradeOpen(),selected=s.xi.includes(p.id),blocked=!!s.pendingSwapIn;
  const lines=[];if(q.omitted>=(q.regular?3:5))lines.push(`${q.omitted} fit omissions adding selection pressure.${q.rotationExplained?' Protected rotation omissions are excluded.':''}`);
  if(q.mismatch>=3)lines.push(`${q.mismatch} selections outside the preferred batting role.`);
  if(q.underused>=3)lines.push(`${q.underused} full innings without meaningful bowling opportunities.`);
  if(q.broken)lines.push(`${q.broken} commitment${q.broken===1?' was':'s were'} not met.`);
  if(q.requested&&!lines.length)lines.push('An unresolved request from earlier in this career. Consistent opportunities can rebuild trust.');
  const actions=[];if(injury&&selected&&['team','season'].includes(X.ui.view))actions.push({label:'Rest and choose replacement',action:'manageRest',args:[p.id],disabled:blocked});
  if(q.requested)actions.push({label:q.seekingMove?'Work to keep player':'Agree to seek a move',action:'managePlayer',args:[p.id,q.seekingMove?'keep':'move'],disabled:blocked});
  if(q.seekingMove)actions.push({label:'Explore a trade',action:'manageTrade',args:[p.id],disabled:closed||blocked,primary:true});
  const choices=[{kind:'run',label:'Commit to a three-match run',terms:'Select for the next three fully fit matches. Leaving him out counts against the promise.'}];
  if(q.batting)choices.push({kind:'batting',label:'Back preferred batting role',terms:`Use the preferred ${X.battingJob(p).toLowerCase()} role in the next two fit selections. This does not promise a place in the XI.`});
  if(q.bowling)choices.push({kind:'bowling',label:'Guarantee a two-over role',terms:'The automatic plan prioritises two legal overs in each of the next two fit selections with at least 90 opposition balls. Shorter innings pause the promise.'});
  const rotation=q.omitted>=(q.regular?3:5)?{explained:!!q.rotationExplained,grace:q.grace,problem:E.rotationProblem(q)}:null;
  return {id:p.id,title:concern(q)||(injury?'Medical attention':active?'Current commitment':'Settled in the squad'),medical:injury?medical(injury)+(selected?' · Currently selected':''):null,reasons:lines.join(' '),commitment:q.promise?{status:q.promise.status,label:promise(q),terms:commitmentTerms(q)}:null,actions,moveNote:q.seekingMove&&closed?(s.year===2008?'Trading opens from 2009.':'The trade window is closed or your trade allowance is used.')+' The request stays on record; a move is not automatic.':null,rotation,blocked,context:{description:(q.regular?'Expects a regular place when fit.':'Competing for opportunities in the squad.')+' '+(q.batting?`Preferred role: ${X.battingJob(p)}. `:'')+(q.bowling?(R.bowlingStyle(p)==='SPIN'?'Spin bowler.':'Seam bowler.') :''),form:X.form(p),fitness:medical(injury),trust:q.trust>=80?'Strong':q.trust>=60?'Stable':q.trust>=40?'Strained':'Low',...r},choices:active?null:choices};
 };
"""+management_js[a:]
a=management_js.index(' X.managementSummary=')
management_js=management_js[:a]+""" X.managementBriefData=(selection=false)=>({conditions:selection?null:X.managementConditions()?.text,decisions:X.managementDecisions().map(({p,text,detail})=>({id:p.id,name:p.name,text,detail}))});
 X.managementSummaryData=()=>{const all=X.managementDecisions();if(!all.length)return null;const state=X.managementState(),medical=all.filter(x=>X.injury(x.p)).length,moves=all.filter(x=>state.players[x.p.id]?.requested).length;return {alert:!!(medical||moves),label:`${all.length} squad decision${all.length===1?'':'s'}${medical?' · '+medical+' medical':''}${moves?' · '+moves+' move request'+(moves===1?'':'s'):''}`,brief:X.managementBriefData(true)};};
"""+management_js[a:]
a=management_js.index(' X.managementResult=')
management_js=management_js[:a]+""" X.managementResultData=r=>{
  if(!r||!results().includes(r))return null;
  const events=X.managementState().events.filter(e=>e.key===keys(r)&&e.year===s.year),urgent=events.filter(e=>['broken','transfer'].includes(e.kind)).length,concerns=events.filter(e=>['selection','batting','bowling'].includes(e.kind)).length,positive=events.filter(e=>['kept','resolved'].includes(e.kind)).length;
  const labels={broken:'Commitment not met',transfer:'Transfer request',selection:'Selection concern',batting:'Batting role concern',bowling:'Bowling role concern',kept:'Commitment kept',resolved:'Request resolved'};
  return {urgent,concerns,positive,events:events.map(e=>{const p=G.byId(e.playerId);return {label:labels[e.kind]||'Management update',text:e.kind==='resolved'&&p&&e.text.startsWith(p.name+': ')?p.name+' '+e.text.slice(p.name.length+2):e.text,player:p&&roster().some(q=>q.id===p.id)?{id:p.id,name:p.name}:null};})};
 };
"""+management_js[a:]
ordered[management] = management_js.encode()
start = script.index('  const side=', script.index(' X.liveScoreboard='))
end = script.index('\n };', start)
script = script[:start] + """  const side=(club,site)=>{
   const active=club.abbr===batClub.abbr,score=scoreFor(club),waiting=score==='Yet to bat';
   const detail=active?`${overText} overs · Run rate ${balls?(total*6/balls).toFixed(2):'0.00'}`:
    waiting?'Innings to come':'Innings complete';
   return {site,name:club.name,active,score,waiting,detail,colour:club.c,ink:X.clubInk(club),badge:badge(club)};
  };
  return {phase,context,sides:[side(r.home,'Home'),side(r.away,'Away')]};""" + script[end:]
start = script.index(' X.preMatchReveal=')
end = script.index('\n', start)
script = script[:start] + """ X.preMatchReveal=()=>{
  const r=ui.result;
  return {preMatch:{round:`${s.year} · ${r.round?'Round '+r.round:'Finals'}`,
   toss:!!r.toss,headline:X.battingOrderNote(r),venue:r.home.ground,selection:X.thisSelection?.()||''}};
 };""" + script[end:]
results = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '059-match-results.js')
results_js = ordered[results].decode()
start = results_js.index('  return `<section class="g8ballarena gcc-broadcast">',results_js.index(' X.ballReveal='))
end = results_js.index('\n };',start)
results_js = results_js[:start] + """  return {
  scoreboard:X.liveScoreboard(r,batClub,fixtureScore,phase,overText,balls,total,scoreContext),
  controls:{running:!!m?.running,speed:[1,2,4,8][m?.speedIndex||0]},
  delivery:{
   announcement:`${batClub.name}: ${total} for ${wickets} after ${overText} overs. ${scoreContext}${last?.freeHit&&f?.kind==='ball'?' Free hit.':''}${last?.extra==='noBalls'&&last.nextStrikerId!=null&&f?.kind==='ball'?' No-ball. Free hit next.':''}`,
   deliveryKey:`delivery-${n}-${count}`,tone,tag,
   ball:f?.kind==='notice'||!last?'':`${last.over-1}.${last.ball}${last.freeHit?' · Free hit':''}`,
   commentary:currentText,over:activeOver?.over,
   events:(activeOver?.events||[]).map(d=>({
    style:d.wicket?'is-wicket':d.batRuns===6?'is-six':d.batRuns===4?'is-four':undefined,
    label:d.wicket?'W':d.extra==='wides'?'WD':d.extra==='noBalls'?'NB':d.runs||'·',
   })),
  },crease:{
   closed:!!inningsComplete,batters:ids.map((id,i)=>({
    id,name:G.byId(id)?.name||'Batter',striker:i===0&&!inningsComplete,...stats(id),
   })),
   bowler:bowler?.name||'Bowler preparing',wickets:credited,runs:conceded,
   overs:`${Math.floor(bowled/6)}.${bowled%6}`,venue:r.home.ground,
  },history:activeOver&&log.some(d=>d.over!==activeOver.over)?X.overFeed(log.filter(d=>d.over!==activeOver.over)):null,
 };""" + results_js[end:]
start = results_js.index(' X.overFeed=')
end = results_js.index(' X.matchMoment=',start)
results_js = results_js[:start] + """ X.overFeed=log=>({rows:X.overRows(log).map(row=>({
  ...row,events:row.events.map(d=>{
   const extra={wides:'WD',noBalls:'NB',byes:'B',legByes:'LB'}[d.extra];
   const label=d.wicket?(d.runs?'W+'+d.runs:'W'):extra?extra+' '+d.runs:d.runs===0?'·':d.runs;
   const description=`${d.over-1}.${d.ball}: ${d.wicket?'wicket, ':''}${d.runs} ${d.runs===1?'run':'runs'}${extra?', '+extra:''}${d.legal===false?', not a legal ball':''}`;
   return {label,description,style:d.wicket?'g8ballwicket':d.batRuns>=4?'g8ballboundary':undefined};
  }),
 }))});
""" + results_js[end:]
start = results_js.index(' X.matchScorecard=')
end = results_js.index('\n };',start) + len('\n };')
results_js = results_js[:start] + """ X.matchScorecardData=r=>{
  const innings=r.scorecard.innings;
  const cards=innings.map(i=>{
   const fall=X.fowData(r,i);
   return {
    club:i.club,ink:X.clubInk(i.club),display:X.inningsDisplay(r,i),extras:i.extras,
    batting:i.batting.filter(b=>!b.dnb),dnb:i.batting.filter(b=>b.dnb).map(b=>b.player.name),
    bowling:i.bowling.map(b=>({...b,overs:overs(b.balls)})),
    opposition:innings.find(j=>j.club.abbr!==i.club.abbr)?.club.name||'Opposition',
    fall:fall?.map(w=>({...w,overs:overs(w.balls)}))??null,
   };
  });
  return {innings:cards,tieBreak:{rounds:r?.superOver?.rounds,legacy:!!r?.tieBreak}};
 };
 X.matchScorecard=r=>window.GCCV9.scorebook(X.matchScorecardData(r))+X.superOverRead(r);""" + results_js[end:]
start = results_js.index(' X.matchAwards=')
end = results_js.index(' X.wormData=',start)
results_js = results_js[:start] + """ X.matchAwardsData=r=>{
  const a=X.awardsData(r),bat=b=>({value:String(b.runs)+(b.dismissal==='not out'?'*':''),detail:`(${b.balls})`}),
   bowl=b=>({value:`${b.wickets}/${b.runs}`,detail:`${overs(b.balls)} overs`});
  const awards=[
   ['Man of the Match','trophy',a.mom?.player,[a.mom?.bat&&bat(a.mom.bat),a.mom?.bowl&&bowl(a.mom.bowl)]],
   ['Best batting','cricket',a.bestBat?.player,[a.bestBat&&bat(a.bestBat)]],
   ['Best bowling','cricket-ball',a.bestBowl?.player,[a.bestBowl&&bowl(a.bestBowl)]],
  ];
  return {awards:awards.map(([label,glyph,p,figures])=>({
   label,icon:X.icon(glyph),name:p?.name,figures:figures.filter(Boolean),
  }))};
 };
 X.matchAwards=r=>window.GCCV9.matchAwards(X.matchAwardsData(r));
""" + results_js[end:]
start = results_js.index(' X.matchWorm=')
end = results_js.index(' X.fowData=',start)
results_js = results_js[:start] + """ X.matchWormData=r=>{
  const data=X.wormData(r);
  if(data.length!==2||data.some(d=>!d.points))return {};
  const maxRun=Math.max(50,Math.ceil(Math.max(...data.flatMap(d=>d.points.map(p=>p.runs)))/50)*50);
  const maxBall=Math.max(30,Math.ceil(Math.max(...data.flatMap(d=>d.points.map(p=>p.balls)))/30)*30);
  return {maxRun,maxBall,series:data.map(d=>({
   name:d.club.name,colour:d.club.c,points:d.points.map(p=>({...p,overs:p.wicket?overs(p.balls):null})),
  }))};
 };
 X.matchWorm=r=>window.GCCV9.matchWorm(X.matchWormData(r));
""" + results_js[end:]
a=results_js.index(' X.inningsSpotlight=i=>{');b=results_js.index('\n };',a)+len('\n };')
old=results_js[a:b].replace('X.inningsSpotlight=','X.inningsSpotlightData=',1)
old=old[:old.index('  return `<div')]+"""  return {bat:bat?{name:bat.player.name,score:`${bat.runs}${bat.dismissal==='not out'?'*':''}`,small:` from ${bat.balls} balls`,detail:`${bat.fours} fours · ${bat.sixes} sixes`}:null,bowl:bow?{name:bow.player.name,label:bow.wickets?'BOWLING IMPACT':'TIGHTEST SPELL',score:`${bow.wickets}/${bow.runs}`,small:` in ${Math.floor(bow.balls/6)}.${bow.balls%6} overs`,detail:[X.bowlingType(bow.player)==='Batter'?'Not a frontline bowler':X.bowlingType(bow.player),X.bowlingJob(bow.player)].filter(Boolean).join(' · ')}:null};
 };"""
results_js=results_js[:a]+old+'\n X.inningsSpotlight=i=>window.GCCV9.inningsSpotlight(X.inningsSpotlightData(i));'+results_js[b:]
ordered[results] = results_js.encode()
start = script.index(' X.knockoutFixture=')
end = script.index('\n',start)
script = script[:start] + """ X.knockoutFixture=(home,away)=>{
  const side=(club,site)=>({name:club.name,colour:club.c,ink:X.clubInk(club),badge:badge(club),
   label:site+(club.abbr===s.userClub.abbr?' · Your club':'')});
  return window.GCCV9.knockout({home:side(home,'Home'),away:side(away,'Away')});
 };""" + script[end:]
start = script.index(' const result=X.views.result;')
end = script.index('\n', start)
script = script[:start] + """ X.views.result=()=>{
  const r=ui.result,regular=s.results.includes(r),next=regular?G.nextUserFixture():null;
  const needsSide=regular&&next&&!!X.nextCommitment(),opponent=next?(next.home.abbr===s.userClub.abbr?next.away:next.home):null;
  const nextAction=needsSide?'nameSide':regular?'matchday':'finalsReturn';
  const nextLabel=needsSide?'Name the side':regular?(next?'Next match':'League wrap-up'):'Back to finals';
  return {top:{year:s.year,nextAction,nextLabel},body:{
   score:{...X.designResultCardData(r),decision:needsSide?null:X.managementResultData(r)},worm:X.matchWormData(r),awards:X.matchAwardsData(r),
   continuation:{kicker:regular?(next?'UP NEXT · ROUND '+(s.round+1):'LEAGUE COMPLETE'):'FINALS',
    headline:next?`${opponent.name} · ${next.home.abbr===s.userClub.abbr?'Home':'Away'}`:regular?'Fourteen matches played':'Return to the knockout bracket',
    deed:X.matchDeed?.(r)||'',advice:next?X.nextCommitment():''},ladder:r?.ladderAfter,
  }};
 };""" + script[end:]
career = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '063-career-views.js')
career_js = ordered[career].decode()
start = career_js.index(' v.result=')
end = career_js.index('\n };', start)
career_js = career_js[:start] + """ v.result=()=>{
  const r=ui.result,regular=s.results.includes(r),next=regular?G.nextUserFixture():null;
  const opponent=next?(next.home.abbr===own()?next.away:next.home):null;
  const continuation=window.GCCV9.nextMatch({
   kicker:regular?(next?'UP NEXT · ROUND '+(s.round+1):'LEAGUE COMPLETE'):'FINALS',
   headline:next?`${opponent.name} · ${next.home.abbr===own()?'Home':'Away'}`:regular?'Fourteen matches played':'Return to the knockout bracket',
   deed:X.matchDeed?.(r)||'',advice:next?X.nextCommitment():'',
  });
  return heading(`${s.year} · ${r.round?'ROUND '+r.round:'FINALS'}`,'Match result','')+
   resultCard(r)+X.matchWorm(r)+X.matchAwards(r)+continuation+
   `<div class="g8resulttools">${r?.ladderAfter?`<span>Ladder position ${r.ladderAfter}</span>`:''}</div>`+X.storyResult(r);
 };""" + career_js[end+len('\n };'):]
start = career_js.index(' v.finals=')
end = career_js.index(' v.review=',start)
career_js = career_js[:start] + """ v.finals=()=>{
  const f=s.finals,ready=f.stage==='ready',semis=f.stage==='semis',grand=f.stage==='gf-ready',done=f.stage==='done';
  const pairs=ready?[[f.top[0],f.top[3]],[f.top[1],f.top[2]]]:grand?[[f.gfPair.home,f.gfPair.away]]:[];
  const pending=pairs.some(pair=>pair.some(club=>club.abbr===own()));
  const action=done?'review':semis?'advanceFinals':'simulateFinals';
  const label=done?'Close the season':semis?'The Grand Final':grand?
   (pending?'Play the Grand Final':'Watch the Grand Final'):(pending?'Play the semi-finals':'Watch the semi-finals');
  const side=(club,site)=>({name:club.name,colour:club.c,ink:X.clubInk(club),badge:badge(club),
   label:site+(club.abbr===own()?' · Your club':'')});
  const completed=done?{score:X.designResultCardData(f.gf),worm:X.matchWormData(f.gf),awards:X.matchAwardsData(f.gf),
   analysis:[f.gf.home.abbr,f.gf.away.abbr].includes(own())?X.resultReadData(f.gf):null}:null;
  const bracket=done?null:{
    stage:f.stage,fixtures:pairs.map(([home,away])=>({home:side(home,'Home'),away:side(away,'Away'),venue:home.ground})),
    scores:semis?f.semis.map(X.designResultCardData):[],stadium:grand?X.stadium(f.gfPair.home):'',ground:grand?{name:f.gfPair.home.ground||'The ground',trait:f.gfPair.home.trait||'Conditions to come',weather:G.matchGroundForFixture({home:f.gfPair.home,round:Math.min(14,s.round+1)})?.weather?.label||f.gfPair.home.region}:null,
  };
  const result=semis?f.semis.find(r=>[r.home.abbr,r.away.abbr].includes(own())):
   done&&[f.gf.home.abbr,f.gf.away.abbr].includes(own())?f.gf:null;
  const consequences=result?X.managementResultData(result):null;
  const header={
   year:s.year,name:done?`${s.champion.name} are champions`:grand?'The Grand Final':semis?'Finalists decided':'The semi-finals',
   consequences:consequences?.events.length?consequences:null,
   actions:[...(done?[{label:'Final scorebook',action:'finalScorecard',args:['gf',0]}]:[]),
    ...(pending?[{label:'Review XI',action:'editXI',args:['finals']}]:[]),{label,action,args:[],primary:true}],
  };
  const footer={played:ready?0:f.semis.length,
   note:done?'The title has been decided.':pending?'Name your strongest eleven before the knockout.':
    semis?'The semi-finals are decided. See who meets in the Grand Final.':'Your club is watching. Follow the remaining contenders to the title.',
  };
  const outcome=done?(s.champion.abbr===own()?' gccuiTitleWon':' gccuiTitleDone'):'';
  return {outcome,header,bracket,completed,brief:pending?X.managementBriefData():null,footer};
 };
""" + career_js[end:]
start = career_js.index(' v.review=')
end = career_js.index(' v.dynasty=',start)
career_js = career_js[:start] + """ v.review=()=>{
  const t=s.table[own()]||{},champ=s.champion,won=champ?.abbr===own(),f=s.finals;
  return {
   year:s.year,title:won?'Champions.':s.regularSeasonPosition<=4?'A finals campaign.':'The season closes.',
   champion:champ?.name||'The league winners',club:{name:s.userClub.name,badge:badge(s.userClub)},won,
   finish:X.ordinal(s.regularSeasonPosition),record:X.leagueRecord(t.w||0,t.l||0,t.t??0,t.nr??0),progress:X.seasonProgressData(),
   finals:(f?.semis||[]).map(r=>({winner:r.winner.name,margin:r.marginText})),
   grandFinal:f?.gf?X.designResultCardData(f.gf):null,contributors:X.seasonContributorsData(),analysis:X.seasonAnalysisData(),planning:X.seasonPlanData(),
  };
 };

""" + career_js[end:]
start = career_js.index(' X.orderReveal=')
end = career_js.index(' X.draftCurrent=',start)
career_js = career_js[:start] + """ const revealData=(kind,count,label,action)=>({
  kind,count,label,action,running:!!ui.reveal?.running,speed:[1,2,4][ui.reveal?.speedIndex||0],
  icons:{speed:X.icon('player-track-next'),reveal:X.icon('player-track-next'),next:X.icon(action==='clubs'?'users-group':'cricket')},
 });
 const draftDrawData=(annual)=>{
  const order=annual?s.dynasty.offseason.lottery.map(club):s.draftOrder,count=ui.reveal?.count??8;
  return {
   heading:{kicker:`${s.year} · ${annual?'ANNUAL':'FOUNDATION'} DRAW`,title:'Draft order',art:X.icon('cricket'),icon:X.icon('arrows-sort')},
   controls:revealData(annual?'annual':'draft',count,'Enter the draft room',annual?'annualDraft':'beginDraft'),
   cards:order.map((c,i)=>i<count?{name:c.name,colour:c.c,ink:X.clubInk(c),badge:badge(c),mine:c.abbr===own()}:null),
   trade:annual&&count===8,
  };
 };
 X.draftDrawData=draftDrawData;
 v.draftDraw=()=>draftDrawData(false);
""" + career_js[end:]
start = career_js.index(' const orderCard=')
end = career_js.index('\n',start)
career_js = career_js[:start] + career_js[end:]
start = career_js.index("  if(o.phase==='cuts'||o.phase==='ready')")
end = career_js.index('\n',start)
career_js = career_js[:start] + """  if(o.phase==='cuts'||o.phase==='ready')return heading(`${s.year} · THE FINAL LIST`,'Confirm your squad','Fifteen players for a new campaign.')+
   window.GCCV9.finalSquad({ready:o.phase==='ready',players:roster().map(p=>({
    id:p.id,name:p.name,overall:p.overall,role:X.roleLine(p),
   }))});""" + career_js[end:]
start = career_js.index(' v.archive=')
end = career_js.index('\n})();',start)
career_js = career_js[:start] + """ v.archive=()=>{
  const {history,manager}=s.dynasty;
  return {
   club:s.userClub.name,metrics:[['Titles',manager.titles],['League wins',manager.wins],['Finals campaigns',manager.finalsApps]],
   seasons:history.slice().reverse().map(h=>{
    const finish=X.ordinal(h.userPosition)+' in the league';
    return {year:h.year,title:h.title?'Champions':h.grandFinal?'Runners-up':h.finals?'Semi-finalists':finish,
     record:X.leagueRecord(h.wins,h.losses,h.ties??0,h.noResults??0)+(h.finals?' · '+finish:''),champion:h.title?null:(club(h.champion)?.name||h.champion)};
   }),records:X.historyData(),
  };
 };
 v.legacy=()=>{
  const m=s.dynasty.manager;
  return {club:s.userClub.name,metrics:[['Titles',m.titles],['League record',`${m.wins}-${m.losses}`],['Finals campaigns',m.finalsApps]],
   losses:m.losses,rating:read.legacyRating(),stadium:X.stadium(s.userClub)};
 };""" + career_js[end:]
start = career_js.index(' v.home=')
end = career_js.index('\n',career_js.index(' v.story=',start))
career_js = career_js[:start] + """ v.home=()=>{
  const saved=X.hasSave(),resume=X.careerProfileState();
  const club=resume.league?.find(c=>c.abbr===resume.userClub?.abbr)||resume.userClub;
  const name=window.GCC8_BLAST_NAMES[resume.userClub?.abbr]||resume.userClub?.name;
  const year=Number(resume.year);
  const resumeNote=name&&Number.isInteger(year)&&year>=2008&&year<=2026?`${name} · ${year} season`:'Saved career';
  return {saved,resumeNote,colour:club?.c||'#ed7547',ink:X.clubInk(club),
   stadium:X.homeStadium(),icon:X.icon('cricket-ball')};
 };
 v.story=()=>({icon:X.icon('stumps')});""" + career_js[end:]
start = career_js.index(' const clubCard=')
end = career_js.index(' const rosterList=',start)
career_js = career_js[:start] + career_js[end:]
start = career_js.index(' v.leagueDraw=')
end = career_js.index(' X.signingLive=',start)
career_js = career_js[:start] + """ const foundation=(choosing)=>{
  const count=ui.reveal?.count??ui.revealed;
  return {choosing,count,controls:choosing?null:revealData('league',count,'Choose your club','clubs'),
   heading:{kicker:choosing?'Club takeover':'The breakaway',title:choosing?'Choose your club.':'The eight clubs.',
    description:choosing?'Open a club to see its ground and take over.':'',art:X.icon('cricket-ball'),icon:X.icon('cricket')},
   clubs:s.league.map((c,i)=>({name:c.name,abbr:c.abbr,league:c.league,colour:c.c,ink:X.clubInk(c),
    secondary:c.a||'#7fe0ee',city:X.clubStory(c).city,region:c.displayRegion||c.region,ground:c.ground,
    shortGround:({SRH:'Rajiv Gandhi Stadium',LSG:'Ekana Stadium',PBKS:'Mullanpur Stadium'})[c.abbr]||c.ground,
    selected:choosing&&ui.modal==='club'&&s.selectedClub===i,
    groundIcon:X.icon('building-stadium'),commitIcon:X.icon('shield-check'),
   })),
  };
 };
 v.leagueDraw=()=>foundation(false);
 v.clubs=()=>foundation(true);
""" + career_js[end:]
start = career_js.index(' X.signingLive=')
end = career_js.index(' X.previousSelection=',start)
career_js = career_js[:start] + r""" v.recruit=()=>{
  const r=s.recruit;
  const joined=s.pool.filter(p=>p.available===true).length;
  const declined=s.pool.filter(p=>p.available===false&&(p.dynastyCareer?.debutYear??2008)<=2008).length;
  const feed=(r.feed||[]).slice(0,80).map(f=>{
   const tone=['signed','declined'].includes(f.tone)?f.tone:'update';
   const detail=r.complete&&f.title==='Signing window closed'?
    `${joined} players entered the GCC draft pool. ${declined} declined.`:
    tone==='update'?f.text:f.text.replace(/^(?:SIGNED WITH GCC|DECLINED GCC)\s*·\s*/,'');
   return {id:f.id,title:f.title,detail,tone};
  });
  return {heading:{kicker:`${s.year} · RECRUITMENT`,title:'League signings',description:'Five days to shape the player pool',
    art:X.icon('cricket-ball'),icon:X.icon('cricket')},
   day:r.day,complete:r.complete,running:r.running,started:r.started,speed:[1,2,4][r.speedIndex||0],joined,declined,feed};
 };
""" + career_js[end:]
start = career_js.index(' v.dynasty=')
end = career_js.index(' v.archive=',start)
career_js = career_js[:start] + """ v.dynasty=()=>{
  const phase=s.dynasty.offseason.phase;
  if(phase==='draft')return {phase,steps:X.offseasonStepsData(),draft:X.draftRoomData(true)};
  if(phase==='lottery')return {phase,steps:X.offseasonStepsData(),draw:X.draftDrawData(true)};
  if(phase==='cuts'||phase==='ready'){
   const offseason=s.dynasty.offseason,current=roster(),ids=new Set(current.map(p=>p.id));
   const returning=offseason.returningIds,previous=returning&&new Set([
    ...returning,...offseason.retirements.filter(p=>p.owner===s.userClub.abbr).map(p=>p.id),
   ]);
   return {phase,
   heading:{kicker:`${s.year} · THE FINAL LIST`,title:'Confirm your squad',description:'Fifteen players for a new campaign.',
    art:X.icon('shirt-sport'),icon:X.icon('shirt-sport')},
   squad:{ready:phase==='ready',year:s.year,players:current.map(p=>({id:p.id,name:p.name,overall:p.overall,role:X.roleLine(p)})),
    additions:previous&&current.filter(p=>!previous.has(p.id)).map(p=>p.name),
    departures:previous&&[...previous].filter(id=>!ids.has(id)).map(id=>G.byId(id)?.name).filter(Boolean)},
  };}

  return {phase,market:X.offseasonMarket()};
 };
""" + career_js[end:]
career_js = career_js.replace('return X.storyLive()+X.ballReveal();','return {...X.ballReveal(),story:X.thisSelection()};',1)
start=career_js.index(' v.matchReveal=')
end=career_js.index(' v.result=',start)
career_js=career_js[:start]+""" v.matchReveal=()=>{
  if(ui.match?.presentationVersion===3&&X.hasBallLog(ui.result))return {...X.ballReveal(),story:X.thisSelection()};
  const r=ui.result,m=ui.match,count=X.matchProgress(m),first=r?.scorecard?.innings[0];
  if(!r?.scorecard)return {classic:{}};
  const keys=['pp','mid','death'],labels=['Powerplay','Middle overs','Death overs'];
  const innings=r.scorecard.innings.map((i,n)=>{
   const shown=Math.max(0,Math.min(3,count-n*4)),complete=shown===3;
   const runs=keys.slice(0,shown).reduce((sum,key)=>sum+i.phases[key],0),chased=n===1&&i.total>first.total;
   const status=complete?(chased?'Target reached.':n===1&&i.total===first.total?'Scores level.':
    i.balls<=90?'The innings ended before the death overs.':'The innings is in the book.'):
    shown===2?'The middle-over score is revealed.':shown===1?'The powerplay score is revealed.':'The first phase is coming up.';
   return {club:i.club.name,badge:badge(i.club),score:complete?`${i.total}/${i.wickets}`:shown?runs:'–',
    detail:complete?`${i.overs} overs · innings complete`:shown?'runs through the revealed phases':'Waiting to bat',
    phases:keys.map((key,j)=>({label:labels[j],value:j<shown?(X.phaseBalls(i,key)?`${i.phases[key]} runs`:'Not played'):'–'})),
    status,spotlight:count>=n*4+4,performances:X.inningsSpotlightData(i),
   };
  });
  return {classic:{
   heading:{kicker:`${s.year} · ${r.round?'ROUND '+r.round:'FINALS'}`,title:'The innings unfold.',
    description:'Watch each phase, then see who led the batting and made an impact with the ball.',art:X.icon('cricket-ball'),icon:X.icon('cricket')},
   context:count<4?'FIRST INNINGS':`TARGET ${first.total+1}`,progress:`${count} of ${X.matchBeatCount(r)} highlights · ${m?.running?'Playing':'Paused'}`,
   beat:X.matchBeat(m,r),running:!!m?.running,speed:[1,2,4][m?.speedIndex||0],innings,
   tie:r.superOver&&count>=9?{rounds:r.superOver.rounds}:null,
  }};
 };
""" + career_js[end:]
ordered[career] = career_js.encode()
start = script.index('   return `<article class="gccuiScoreSide">', script.index(' X.designResultCard='))
end = script.index('\n };',start)
script = script[:start] + """   return {name:club.name,colour:club.c,ink:X.clubInk(club),badge:badge(club),score,overs,note};
  };
  const tieBreak=r.superOver||r.tieBreak?{rounds:r.superOver?.rounds,legacy:!!r.tieBreak}:null;
  return {
   outcome:involved?(won?'gccuiWon':'gccuiLost'):'',status,glyph:icon(involved&&won?'trophy':'cricket-ball'),
   context:`${r.round?'Round '+r.round:'Finals'} · ${r.home.ground}`,winner:r.winner.name,
   margin:r.marginText||'the match',sides:[side(r.home,r.homeInnings),side(r.away,r.awayInnings)],tieBreak,
  };""" + script[end:]
script=script.replace(' X.designResultCard=',' X.designResultCardData=',1)
end=script.index('\n };',script.index(' X.designResultCardData='))+len('\n };')
script=script[:end]+'\n X.designResultCard=r=>window.GCCV9.resultScoreCard(X.designResultCardData(r));'+script[end:]
start = script.index(' const finals=X.views.finals;')
end = script.index('\n',start)
script = script[:start] + script[end:]
start = script.index(' X.matchdayHub=')
end = script.index(' const leaders=',start)
script = script[:start] + """ X.matchdayHub=(fx,c,problem)=>{
  const latest=s.results.at(-1),won=latest?.winner.abbr===s.userClub.abbr;
  const last=latest?{round:latest.round,won,margin:latest.marginText||'',
   scores:[[latest.home,latest.homeInnings],[latest.away,latest.awayInnings]].map(([club,inning])=>({
    name:club.name,score:X.inningsDisplay(latest,{...inning,club}).score,
   }))}:null;
  return {
   overview:X.campaignOverview(),trade:s.year>2008&&s.round<3&&X.read.tradeAllowance()>0,
   fixture:X.storyFixture(fx,c,problem),last,icons:{last:icon('cricket-ball'),info:icon('clipboard-list')},
   information:[{title:'Ground & conditions',markup:X.groundDetail(c)},
    {title:'Season format',markup:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.')}],
   analysis:s.results.length?X.seasonAnalysisData():null,
  };
 };
""" + script[end:]
start = script.index("if(tab==='fixtures'){const cards=")
end = script.index("if(tab!=='matchday')",start)
script = script[:start] + """if(tab==='fixtures'){
  const fixtures=s.schedule.map(f=>{
   const r=s.results.find(r=>r.round===f.round),next=!r&&f.round===s.round+1,won=r?.winner.abbr===s.userClub.abbr;
   const side=(club,inning,site)=>{
    const record=r?.scorecard?.innings?.find(i=>i.club?.abbr===club.abbr);
    const read=inning?X.inningsDisplay(r,{...inning,...record,club}):null;
    return {name:club.name,site,colour:club.c,score:read?.score??'–',overs:read?.overs};
   };
   return {round:f.round,ground:f.home.ground,next,won,result:!!r,
    status:r?(won?'Won':'Lost')+' '+r.marginText:next?'Up next':'Still to play',
    sides:[side(f.home,r?.homeInnings,'Home'),side(f.away,r?.awayInnings,'Away')]};
  });
  return {tab,club:s.userClub.name,year:s.year,round:G.nextUserFixture()?s.round+1:null,fixtures,icon:icon('calendar-event')};
 }""" + script[end:]
start = script.index("if(tab!=='matchday'){const name=")
end = script.index("if(!G.nextUserFixture())",start)
script = script[:start] + """if(['ladder','players','leaguePlayers'].includes(tab)){
  const heading={ladder:'The ladder',players:'Player stats',leaguePlayers:'League leaders'}[tab];
  const rows=tab==='ladder'?X.table().map((entry,i)=>({
   club:entry.club.name,colour:entry.club.c,ink:X.clubInk(entry.club),position:i+1,own:entry.club.abbr===s.userClub.abbr,
   played:entry.p,wins:entry.w,losses:entry.l,points:entry.pts,rate:entry.nrr.toFixed(2),
  })):null;
  return {tab,club:s.userClub.name,year:s.year,title:heading,icon:icon(tab==='ladder'?'trophy':'chart-bar'),rows,
   statistics:tab==='players'?X.clubStatTableData():tab==='leaguePlayers'?X.leaderTableData():null};
 }""" + script[end:]
script = script.replace("const html=season();if(tab==='fixtures')","if(tab==='fixtures')",1)
start = script.index("if(!G.nextUserFixture()){const prefix=",script.index(' const season=X.views.season;'))
end = script.index('\n',start)
script = script[:start] + """const latest=s.results.at(-1);
  return {tab:'complete',year:s.year,club:s.userClub.name,icon:icon('trophy'),
   qualified:s.regularSeasonPosition<=4,overview:X.campaignOverview(),
   latest:latest?{round:latest.round,result:(latest.winner.abbr===s.userClub.abbr?'Won':'Lost')+' '+latest.marginText}:null,
   format:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.'),
   analysis:s.results.length?X.seasonAnalysisData():null,
  };
 };""" + script[end:]
script = script.replace(' const season=X.views.season;X.views.season=', ' X.views.season=',1)
for route in ('archive','review'):
 marker=f' const {route}=X.views.{route};'
 start=script.index(marker)
 end=script.index('\n',start)
 script=script[:start]+script[end:]
start=script.index(' const dynasty=X.views.dynasty;')
end=script.index('\n',start)
script=script[:start]+script[end:]
start=script.index('  const selected=groups.map',script.index(' X.draftCompanion='))
end=script.index('\n };',start)+len('\n };')
script=script[:start]+"""  return {count:d.n,coverage,summary:d.n>=11?X.draftSquadSummary(d):'',
   groups:groups.map(([role,label,glyph])=>({role,label,icon:icon(glyph),
    players:picked.filter(p=>p.role===role).map(p=>({id:p.id,name:p.name,age:s.year-p.birthYear,
     country:p.country,roleLabel:roleName(p),rating:pilotRating(p.overall)})),
   })).filter(group=>group.players.length),
  };
 };
 X.draftCompanion=()=>window.GCCV9.draftCompanion(X.draftCompanionData());""" + script[end:]
script=script.replace(' X.draftCompanion=()=>{',' X.draftCompanionData=()=>{',1)
script=script.replace('companion:X.draftCompanion(),','companion:X.draftCompanionData(),',1)
script=script.replace("summary:d.n>=11?X.draftSquadSummary(d):''","summary:d.n>=11?X.draftSquadSummaryData(d):null",1)
# The later career-record override already calculates deduplicated season totals.
a=script.index(' X.playerRecord=p=>{',script.index(' X.playerCareerRecord='));b=script.index('\n };',a)+len('\n };')
script=script[:a]+""" X.playerRecordData=p=>{
  const {totals:t,years,latest}=X.playerCareerRecord(p);if(!latest)return null;
  const st=latest.stats,span=years.length===1?String(years[0]):`${years[0]}–${years.at(-1)}`;
  return {icon:X.icon('cricket-ball'),latest:latest.year,current:s.year,span,season:[['Matches',st.matches||0],['Runs',st.runs||0],['Wickets',st.wickets||0]],
   career:years.length<2?null:[['Matches',t.matches],['Runs',t.runs],['Wickets',t.wickets]],
   rates:[['Batting average',t.outs?(t.runs/t.outs).toFixed(2):'–'],['Strike rate',t.balls?(100*t.runs/t.balls).toFixed(1):'–'],['Economy',t.bowlBalls?(6*t.runsConceded/t.bowlBalls).toFixed(2):'–']]};
 };
 X.playerRecord=p=>window.GCCV9.playerRecord(X.playerRecordData(p));"""+script[b:]
a=script.index(' X.campaignOverview=()=>{')
b=script.index('\n };',a)+len('\n };')
old=script[a:b]
old=old[:old.index('  const recent=')]+"""  const recent=s.results.slice(-5).map(r=>({round:r.round,won:r.winner.abbr===s.userClub.abbr,margin:r.marginText||''}));
  return {played,position:played?ordinal:'–',race,wins:t.w||0,losses:t.l||0,nrr:played?(Number(t.nrr)||0).toFixed(2):'–',recent};
 };"""
script=script[:a]+old+script[b:]
a=script.index(' X.storyFixture=(fx,c,problem)=>{')
b=script.index('\n };',a)+len('\n };')
script=script[:a]+""" X.storyFixture=(fx,c,problem)=>{
  const side=(club,site)=>({name:club.name,site,own:club.abbr===s.userClub.abbr,colour:club.c,ink:X.clubInk(club),badge:badge(club)}),conditions=X.managementConditions(),emergency=problem?null:X.read.emergencyKeeper();
  return {year:s.year,round:s.round+1,home:side(fx.home,'Home'),away:side(fx.away,'Away'),problem,previewOpen:ui.modal==='prepare',overall:Math.round(X.profile().overall),emergency:emergency?{name:emergency.name,keeping:emergency.keeping}:null,conditions:conditions?.text,trait:X.storyConditions(c)||fx.home.trait,ground:fx.home.ground,stadium:X.stadium(fx.home),brief:X.managementBriefData(true),icons:{selection:icon(problem?'shield-check':'stumps'),conditions:icon('cricket-ball')}};
 };"""+script[b:]
script=script.replace("{title:'Ground & conditions',markup:X.groundDetail(c)}","{title:'Ground & conditions',pitch:X.groundDetailData(c)}",1)
script=script.replace("{title:'Season format',markup:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.')}","{title:'Season format',format:true}",1)
script=script.replace("format:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.'),","format:true,",1)
a=script.index(' X.archiveSeasonBody=h=>{');b=script.index('\n };',a)+len('\n };')
script=script[:a]+""" X.leagueRecord=(wins,losses,ties=0,noResults=0)=>`${wins}-${losses}`+(ties?` · ${ties} T`:'')+(noResults?` · ${noResults} NR`:'');
 X.archiveSeasonData=h=>({year:h.year,summary:`${X.leagueRecord(h.wins,h.losses,h.ties??0,h.noResults??0)} · ${X.ordinal(h.userPosition)} in the league`,stats:Object.entries(h.userPlayerStats||{}).sort((a,b)=>Number(b[1].runs||0)-Number(a[1].runs||0)).map(([id,t])=>({id,name:X.G.byId(Number(id))?.name||id,matches:Number(t.matches||0),runs:Number(t.runs||0),wickets:Number(t.wickets||0)}))});
 X.archiveSeasonBody=h=>window.GCCV9.archiveSeason(X.archiveSeasonData(h));"""+script[b:]
ordered[view] = script.encode()

behavior = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '085-perfection-behaviour.js')
ordered[behavior] = ordered[behavior].replace(b"if(wire.dataset.gccV116==='quiet')", b"if(wire.closest('[data-v9-signing]')||wire.dataset.gccV116==='quiet')", 1)
# Scoped browser compatibility code, not an additional visual override layer.
viewport_compat = (root / 'runtime' / 'webkit-viewport.js').read_bytes()
assert b'</script' not in viewport_compat.lower()
ordered[behavior] += b'\n;\n' + viewport_compat + b'\n'
# Player-facing terminology only; preserve internal codes and numerical behavior.
# Each replacement is verified against the pinned JS owners before applying.
terminology = json.loads((root / 'runtime' / 'terminology.json').read_text(encoding='utf-8'))
js_owners = [i for i,row in enumerate(manifest['segments']) if row['file'].endswith('.js')]
for before, after, expected in terminology:
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Terminology anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# Opt-in shortened-innings research. Normal career calls still allocate 20 overs.
# The baseline flag is for exact A/B replay certification, not a player option.
if '--without-shortened-research' not in sys.argv:
    marker = b'window.GCC8_DELIVERY=(()=>'
    owners = [i for i in js_owners if marker in ordered[i]]
    assert len(owners) == 1
    idx = owners[0]
    assert ordered[idx].count(marker) == 1
    start = ordered[idx].index(marker)
    stop = ordered[idx].index(b' function scorecard(', start)
    delivery = ordered[idx][start:stop]
    for before, after, expected in json.loads((root / 'runtime' / 'shortened-delivery.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert delivery.count(a) == expected, ('Shortened delivery anchor changed',before)
        delivery = delivery.replace(a,b)
    # Research only: scripted rain events are absent from normal career calls.
    if '--without-rain-interruptions' not in sys.argv:
        for before, after, expected in json.loads((root / 'runtime' / 'rain-interruption-patches.json').read_text(encoding='utf-8')):
            a,b = before.encode(),after.encode()
            assert delivery.count(a) == expected, ('Rain interruption anchor changed',before)
            delivery = delivery.replace(a,b)
    if '--without-rain-interruptions' not in sys.argv and '--without-rain-reduction' not in sys.argv:
        for before, after, expected in json.loads((root / 'runtime' / 'rain-reduction-patches.json').read_text(encoding='utf-8')):
            a,b = before.encode(),after.encode()
            assert delivery.count(a) == expected, ('Rain reduction anchor changed',before)
            delivery = delivery.replace(a,b)
    helper = (root / 'runtime' / 'shortened-innings.js').read_bytes()
    assert b'</script' not in helper.lower()
    ordered[idx] = ordered[idx][:start] + helper + delivery + ordered[idx][stop:]

# Opt-in result accounting. Do not change the legacy career caller.
if not any(flag in sys.argv for flag in ('--without-shortened-research','--without-rain-interruptions','--without-rain-reduction','--without-rain-accounting')):
    marker = b'window.GCC8_DELIVERY=(()=>'
    owners = [i for i in js_owners if marker in ordered[i]]
    assert len(owners) == 1 and ordered[owners[0]].count(marker) == 1
    helper = (root / 'runtime' / 'match-outcome.js').read_bytes()
    assert b'</script' not in helper.lower()
    ordered[owners[0]] = ordered[owners[0]].replace(marker, helper + marker)
    before = b'function updateTableNumbers(home,away,hi,ai,winner){'
    after = b'function updateTableNumbers(home,away,hi,ai,winner,outcome=null){\n    if(outcome!==null)return window.GCC8_MATCH_OUTCOME.update(state.table,state.teamGames,home.abbr,away.abbr,outcome);'
    assert sum(ordered[i].count(before) for i in js_owners) == 1
    for i in js_owners:
        if before in ordered[i]:
            ordered[i] = ordered[i].replace(before,after)

# Opt-in player-stat accounting: keep previous research fingerprints reproducible.
if not any(flag in sys.argv for flag in ('--without-shortened-research','--without-rain-interruptions','--without-rain-reduction','--without-rain-accounting','--without-rain-participation')):
    marker = b'window.GCC8_DELIVERY=(()=>'
    owners = [i for i in js_owners if marker in ordered[i]]
    assert len(owners) == 1 and ordered[owners[0]].count(marker) == 1
    helper = (root / 'runtime' / 'participation.js').read_bytes()
    assert b'</script' not in helper.lower()
    ordered[owners[0]] = ordered[owners[0]].replace(marker, helper + marker)
    before = b'function recordMatchStats(club, battingRows, bowlingRows) {\n    const batById'
    after = b'function recordMatchStats(club, battingRows, bowlingRows, participation=null) {\n    const participants=participation===null?clubXI(club):window.GCC8_PARTICIPATION.participants(participation,battingRows,bowlingRows);\n    const batById'
    owners = [i for i in js_owners if before in ordered[i]]
    assert len(owners) == 1 and ordered[owners[0]].count(before) == 1
    idx = owners[0]
    start = ordered[idx].index(before)
    stop = ordered[idx].index(b'function playerImpact',start)
    section = ordered[idx][start:stop].replace(before,after)
    assert section.count(b'clubXI(club).forEach(p => {') == 1
    section = section.replace(b'clubXI(club).forEach(p => {', b'participants.forEach(p => {')
    ordered[idx] = ordered[idx][:start] + section + ordered[idx][stop:]

# Presentation bridge: expose only the rain event known at the current playback frame.
for before, after, expected in json.loads((root / 'runtime' / 'rain-broadcast-patches.json').read_text(encoding='utf-8')):
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Rain broadcast anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# Keep the revised allocation and target visible until the innings finishes.
for before, after, expected in json.loads((root / 'runtime' / 'broadcast-continuity-patches.json').read_text(encoding='utf-8')):
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Broadcast continuity anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# Live short delays, no loss of overs or changed cricket RNG.
if '--without-live-rain' not in sys.argv:
    for before, after, expected in json.loads((root / 'runtime' / 'live-rain-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Live rain anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

# Equal allocation research: prepare the saved result and broadcast consumers.
if '--without-equal-short' not in sys.argv:
    for before, after, expected in json.loads((root / 'runtime' / 'equal-short-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Equal allocation anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

# The preview and toss share the same known allocation as the innings-pair caller.
if '--without-live-rain' not in sys.argv and '--without-equal-short' not in sys.argv:
    for before, after, expected in json.loads((root / 'runtime' / 'short-preview-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Short preview anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

# Activate deterministic, known pre-toss league allocations only.
if '--without-live-rain' not in sys.argv and '--without-equal-short' not in sys.argv and '--without-automatic-short' not in sys.argv:
    for before, after, expected in json.loads((root / 'runtime' / 'automatic-short-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Automatic short anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

# Outcome-aware ladder adapter; retain legacy validator on ablation builds.
for before, after, expected in json.loads((root / 'runtime' / 'outcome-ladder-patches.json').read_text(encoding='utf-8')):
    if '--without-rain-accounting' in sys.argv and 'validLadderRow' in after:
        continue
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Outcome ladder anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# The strict pre-toss record and neutral result presentation are not yet enabled by a normal career caller.
for before, after, expected in json.loads((root / 'runtime' / 'washout-result-patches.json').read_text(encoding='utf-8')):
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Washout result anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# No-result aware React fixture/form adapter and played-innings analytics.
for before, after, expected in json.loads((root / 'runtime' / 'washout-consumer-patches.json').read_text(encoding='utf-8')):
    a,b = before.encode(),after.encode()
    assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Washout consumer anchor changed',before)
    for i in js_owners:
        if a in ordered[i]:
            ordered[i] = ordered[i].replace(a,b)

# Persist exceptional league outcomes in the native season archive.
engine = style_indices['049-dynasty-engine.js']
source = ordered[engine].decode()
history_patches = (
    (
        'losses:userRow.l||0,played:userRow.p||0,finals:finalsApp',
        'losses:userRow.l||0,played:userRow.p||0,'
        '...(userRow.t?{ties:userRow.t}:{}),...(userRow.nr?{noResults:userRow.nr}:{}),finals:finalsApp',
    ),
    (
        ' if(!Array.isArray(s.results)||s.results.some(r=>!match(r)||!club(r.winner)',
        """ const validSavedWashout=r=>{
  if(!match(r)||!Number.isInteger(r.round)||r.round<1||r.round>s.round)return false;
  const own=s.userClub?.abbr;
  const fixture=(s.fullSchedule[r.round-1]||[]).find(f=>f.home.abbr===own||f.away.abbr===own);
  return !!fixture&&window.GCC8_WASHOUT.valid(r,fixture);
 };
 if(!Array.isArray(s.results)||s.results.some(r=>r?.status==='noResult'
  ? !validSavedWashout(r)
  : !match(r)||!club(r.winner)""",
    ),
    (
        ' if(s.finals&&[...(s.finals.semis||[]),s.finals.gf]',
        """ const washouts=s.results.filter(r=>r.status==='noResult');
 if(!unique(washouts.map(r=>r.round))||washouts.some(r=>s.results.some(other=>other!==r&&other.round===r.round)))return false;
 if(washouts.length!==(s.table[s.userClub?.abbr]?.nr??0))return false;
 if(s.finals&&[...(s.finals.semis||[]),s.finals.gf]""",
    ),
    (
        '  if(d.developmentByYear!=null)',
        """  for(const h of d.history){
   if(!record(h))return false;
   if(!Object.hasOwn(h,'ties')&&!Object.hasOwn(h,'noResults'))continue;
   const counts=[h.wins,h.losses,h.played,Object.hasOwn(h,'ties')?h.ties:0,Object.hasOwn(h,'noResults')?h.noResults:0];
   if(counts.some(n=>!Number.isInteger(n)||n<0||n>14)||h.played!==counts[0]+counts[1]+counts[3]+counts[4])return false;
  }
  if(d.developmentByYear!=null)""",
    ),
)
for before, after in history_patches:
    assert source.count(before) == 1, ('Washout history anchor changed', before)
    source = source.replace(before, after)
ordered[engine] = source.encode()

# Normalize only ladder rows whose saved points and appearances already reconcile.
if '--without-rain-accounting' not in sys.argv:
    source = ordered[engine].decode()
    marker = 'save=migrateLoadedSave(save);checkpointRecovery=null;'
    assert source.count(marker)==1
    source=source.replace(marker,"""save=migrateLoadedSave(save);
    for(const row of Object.values(save.state.table||{})){
      const ties=window.GCC8_MATCH_OUTCOME.numTies(row);
      if(row.t===undefined&&ties>0)row.t=ties;
    }
    checkpointRecovery=null;""")
    ordered[engine]=source.encode()

# Explicit pilot modes. The normal build remains unchanged.
if any(flag in sys.argv for flag in ('--rain-cpu-pilot','--rain-user-pilot')) and '--rain-shadow' not in sys.argv:
    raise SystemExit('Rain pilots require --rain-shadow')
if '--rain-shadow' in sys.argv and any(a.startswith('--without-') for a in sys.argv):
    raise SystemExit('Rain pilot/shadow builds require all existing weather modules')
if '--rain-shadow' in sys.argv:
    from rain_shadow_build import install
    native_idx = style_indices['047-cricket-engine.js']
    delivery_idx = style_indices['033-compression-and-player-data.js']
    with zipfile.ZipFile(archive) as src:
        archived_native = src.read(prefix + '047-cricket-engine.js').decode()
    resolved_native = ordered[native_idx].decode()
    hook = (root / 'runtime' / 'rain-shadow-hook.js').read_text(encoding='utf-8')
    # The preceding washout-result patches CREATE playLeagueFixture and route
    # both native round callers through it. The archived engine alone is not
    # the input to this transformation. Preserve the pre-toss washout guard.
    seam = '  function playLeagueFixture(fixture, captaincy = null, tossPlan = null) {'
    round_seam = '  function playNextRound(fromAuto = false, scheduleNext = true, captaincy = null, tossPlan = null) {'
    user_call = 'const userRes = playLeagueFixture(fx, captaincy, tossPlan);'
    cpu_call = '.forEach(f => playLeagueFixture(f));'
    for marker in (seam, round_seam, user_call, cpu_call):
        assert resolved_native.count(marker) == 1, ('Resolved career boundary changed', marker)
    wrapper = resolved_native[resolved_native.index(seam):resolved_native.index(round_seam)]
    anchor = '    return simulateMatch(home,away,round,captaincy,tossPlan);'
    assert wrapper.count(anchor) == 1, 'Resolved fixture fallback changed'
    assert 0 <= wrapper.index('window.GCC8_WASHOUT.scheduled') < wrapper.index(anchor), 'Washout precedence changed'
    assert resolved_native.count(anchor) == 1, 'League fixture boundary changed'
    pilot = 'true' if '--rain-cpu-pilot' in sys.argv else 'false'
    user_pilot = 'true' if '--rain-user-pilot' in sys.argv else 'false'
    resolved_native = resolved_native.replace(anchor, '''    if('''+user_pilot+'''&&[home.abbr,away.abbr].includes(state.userClub?.abbr)){
      const committed=probeMidMatchRain(fixture,captaincy,tossPlan,'user');
      if(committed)return committed;
      return simulateMatch(home,away,round,captaincy,tossPlan);
    }
    if('''+pilot+'''&&![home.abbr,away.abbr].includes(state.userClub?.abbr)){
      const committed=probeMidMatchRain(fixture,captaincy,tossPlan,true);
      if(committed)return committed;
      return simulateMatch(home,away,round,captaincy,tossPlan);
    }
    let rainPreview=null;
    try{rainPreview=probeMidMatchRain(fixture,captaincy,tossPlan);}catch(e){console.warn("Rain shadow:",e);}
    const result=simulateMatch(home,away,round,captaincy,tossPlan);
    if(rainPreview&&[home.abbr,away.abbr].includes(state.userClub?.abbr))window.GCC8_RAIN_SHADOW.rememberUserResult(result,rainPreview);
    return result;''')
    # A round contains multiple fixtures. Roll back earlier match commits if
    # a later fixture fails before the round itself is committed.
    if '--rain-user-pilot' in sys.argv or '--rain-cpu-pilot' in sys.argv:
        transaction = (root / 'runtime' / 'rain-round-transaction.js').read_text(encoding='utf-8')
        start = resolved_native.index(round_seam)
        stop = resolved_native.index('  function simulateSeason()', start)
        round_source = resolved_native[start:stop]
        round_begin = '    const userRes = playLeagueFixture(fx, captaincy, tossPlan);'
        round_end = '    state.round = r;'
        assert round_source.count(round_begin) == 1 and round_source.count(round_end) == 1
        round_source = round_source.replace(round_begin, '''    const checkpoint=captureRainRound(state);
    let userRes;
    try {
      userRes = playLeagueFixture(fx, captaincy, tossPlan);''')
        round_source = round_source.replace(round_end, '''    state.round = r;
    } catch(error) {
      restoreRainRound(state,checkpoint);
      throw error;
    }''')
        resolved_native = resolved_native[:start] + transaction + '\n' + round_source + resolved_native[stop:]
    ordered[native_idx] = resolved_native.replace(seam,hook+'\n'+seam).encode()
    # Install the registry after patching owners so embedded source strings cannot
    # accidentally satisfy or duplicate exact replacement anchors.
    dispatch_idx = style_indices['067-career-dispatch.js']
    dispatch = ordered[dispatch_idx].decode()
    anchor = 'const body=views[ui.view]();'
    assert dispatch.count(anchor) == 1
    dispatch = dispatch.replace(anchor, anchor + "\n  if(ui.view==='result'&&body?.top&&window.GCC8_RAIN_SHADOW.hasPreview(ui.result))body.top={...body.top,rainPreview:true};")
    anchor = " bind('resultScorecard',['result'],()=>scorecard(ui.result));"
    assert dispatch.count(anchor) == 1
    dispatch = dispatch.replace(anchor, anchor + "\n bind('rainPreview',['result'],()=>{const preview=window.GCC8_RAIN_SHADOW.previewFor(ui.result);assert(preview,'No rain preview for this match.');modal('Experimental rain preview',{kind:'rainPreview',preview},'rainPreview');});")
    # Committed-record routes are installed before enabling user fixture commits.
    dispatch_hook = (root / 'runtime' / 'rain-committed-dispatch.js').read_text(encoding='utf-8')
    marker = ' function beginMatch('
    assert dispatch.count(marker) == 1
    dispatch = dispatch.replace(marker, dispatch_hook+'\n'+marker)
    for before, after in json.loads((root / 'runtime' / 'rain-committed-dispatch-patches.json').read_text(encoding='utf-8')):
        assert dispatch.count(before) == 1, ('Rain committed dispatch anchor changed',before)
        dispatch = dispatch.replace(before,after)
    ordered[dispatch_idx] = dispatch.encode()
    # Rain-aware management and comparative analysis are experimental only.
    ordered[delivery_idx] += (root / 'runtime' / 'rain-evidence.js').read_bytes()
    for before, after, expected in json.loads((root / 'runtime' / 'rain-evidence-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Rain evidence anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

    # Explicit shadow builds validate and archive exceptional records.
    # User fixture activation remains gated pending browser certification.
    dynasty_source = ordered[engine].decode()
    for before, after in json.loads((root / 'runtime' / 'rain-save-patches.json').read_text(encoding='utf-8')):
        assert dynasty_source.count(before) == 1, ('Rain save anchor changed',before)
        dynasty_source = dynasty_source.replace(before,after)
    ordered[engine] = dynasty_source.encode()

    # Read-only season display migration. No consequential user matches yet.
    ordered[delivery_idx] += (root / 'runtime' / 'rain-season.js').read_bytes()
    for before, after, expected in json.loads((root / 'runtime' / 'rain-season-patches.json').read_text(encoding='utf-8')):
        a,b = before.encode(),after.encode()
        assert sum(ordered[i].count(a) for i in js_owners) == expected, ('Rain season anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i] = ordered[i].replace(a,b)

    # Legacy fixture markup is still generated by the native engine beneath React.
    native = ordered[native_idx].decode()
    marker = '    const won = res ? res.winner.abbr === state.userClub.abbr : null;'
    assert native.count(marker) == 1
    native = native.replace(marker, '''    if(res?.kind==='rainMatchV1'){
      const d=window.GCC8_RAIN_SEASON.describe(res,state.userClub.abbr);
      const label='R'+f.round+' · '+opp.name;
      const score=d.sides.map(x=>x.score).join(' v ');
      return '<div class="fixture"><div><b>'+matchdayEsc(label)+'</b><small>'+matchdayEsc(score)+'</small></div><div class="fixture-result">'+matchdayEsc(d.status)+'</div></div>';
    }
'''+marker)
    marker = "      if(res.status==='noResult')return false;"
    assert native.count(marker) == 1
    native = native.replace(marker, "      if(res.status==='noResult'||res.kind==='rainMatchV1')return false;")
    ordered[native_idx] = native.encode()
    # Isolate experimental career storage and recovery from the normal game.
    if '--rain-user-pilot' in sys.argv or '--rain-cpu-pilot' in sys.argv:
        for i in js_owners:
            for key in ('gcc_dynasty_v8','gcc_dynasty_v7_2','gcc_dynasty_meta_v8','gcc-career-recovery-v1'):
                ordered[i] = ordered[i].replace(key.encode(),(key+'-rain-pilot').encode())
    ordered[delivery_idx] += install(root, resolved_native, archived_native).encode()
    assert ordered[delivery_idx].count(b'window.GCC8_RAIN_SHADOW=Object.freeze(') == 1, 'Rain registry must be installed exactly once'

# The shipping career uses the same outcome reader as the experimental views.
if '--rain-shadow' not in sys.argv:
    ordered[engine] += (root / 'runtime' / 'rain-season.js').read_bytes()
    for before, after in (
        ("const recent=s.results.slice(-5).map(r=>({round:r.round,noResult:r.status==='noResult',won:r.winner?.abbr===s.userClub.abbr,margin:r.marginText||''}));",
         "const recent=s.results.slice(-5).map(r=>window.GCC8_RAIN_SEASON.describe(r,s.userClub.abbr));"),
        ("race,wins:t.w||0,losses:t.l||0,noResults:t.nr||0,nrr:played?",
         "race,wins:t.w||0,losses:t.l||0,ties:t.t??window.GCC8_MATCH_OUTCOME?.numTies(t)??0,noResults:t.nr||0,nrr:played?"),
        ("const latest=s.results.at(-1),won=latest?.winner?.abbr===s.userClub.abbr;",
         "const latest=s.results.at(-1);"),
        ("const last=latest?{round:latest.round,noResult:latest.status==='noResult',won,margin:latest.marginText||'',",
         "const last=latest?{...window.GCC8_RAIN_SEASON.describe(latest,s.userClub.abbr),"),
        ("next=!r&&f.round===s.round+1,won=r?.winner?.abbr===s.userClub.abbr,noResult=r?.status==='noResult';",
         "next=!r&&f.round===s.round+1,read=window.GCC8_RAIN_SEASON.describe(r,s.userClub.abbr);"),
        ("return {round:f.round,ground:f.home.ground,next,won,noResult,result:!!r,\n    status:noResult?'No result · Rain':r?(won?'Won':'Lost')+' '+r.marginText:next?'Up next':'Still to play',",
         "return {round:f.round,ground:f.home.ground,next,...read,result:!!r,\n    status:read?.status??(next?'Up next':'Still to play'),"),
        ("latest:latest?{round:latest.round,result:latest.status==='noResult'?'No result · Rain':(latest.winner.abbr===s.userClub.abbr?'Won':'Lost')+' '+latest.marginText}:null,",
         "latest:latest?{round:latest.round,result:window.GCC8_RAIN_SEASON.describe(latest,s.userClub.abbr).status}:null,"),
        ("return res.map(r=>r.status==='noResult'?'NR':r.winner.abbr===abbr?'W':'L')",
         "return res.map(r=>{const result=window.GCC8_RAIN_SEASON.describe(r,abbr);return result.noResult?'NR':result.tied?'T':result.won?'W':'L';})"),
        (" : !match(r)||!club(r.winner)||!record(r.homeInnings)",
         " : !match(r)||(!club(r.winner)&&!window.GCC8_RAIN_SEASON.isTie(r))||!record(r.homeInnings)"),
        ("const won = res ? res.winner.abbr === state.userClub.abbr : null;",
         "const won = res ? res.winner?.abbr === state.userClub.abbr : null;"),
        ("const won = res.winner.abbr === state.userClub.abbr;",
         "const won = res.winner?.abbr === state.userClub.abbr;"),
        ("const won=res.winner.abbr===state.userClub.abbr;",
         "const won=res.winner?.abbr===state.userClub.abbr;"),
        ("if(!involved)return `${r.winner.name} take the honours.`;",
         "if(window.GCC8_RAIN_SEASON.isTie(r))return 'The scores finish level.';\n  if(!involved)return `${r.winner.name} take the honours.`;"),
        ("won=r.winner.abbr===s.userClub?.abbr,status=involved?(won?'Match won':'Match lost'):'Final score';",
         "won=r.winner?.abbr===s.userClub?.abbr,tied=window.GCC8_RAIN_SEASON.isTie(r),status=tied?'Tied':involved?(won?'Match won':'Match lost'):'Final score';"),
        ("outcome:involved?(won?'gccuiWon':'gccuiLost'):'',status,glyph:",
         "tied,outcome:involved&&!tied?(won?'gccuiWon':'gccuiLost'):'',status,glyph:"),
        ("winner:r.winner.name,\n   margin:r.marginText",
         "winner:r.winner?.name,\n   margin:r.marginText"),
    ):
        a,b=before.encode(),after.encode()
        assert any(a in ordered[i] for i in js_owners), ('Career outcome anchor changed',before)
        for i in js_owners:
            if a in ordered[i]:
                ordered[i]=ordered[i].replace(a,b)

output = Path(sys.argv[1])
data = b''.join(ordered)
output.write_bytes(data)
print(hashlib.sha256(data).hexdigest())
