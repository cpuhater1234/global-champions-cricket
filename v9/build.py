"""Build the GCC v9 offline playable from the pinned v117 source and local npm dependencies."""
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parent
archive = root / 'GCC_v117_Draft_Visual_Refinement_Source.zip'
prefix = 'GCC_v117_Draft_Visual_Refinement_Source/v117-source/'
pin = 'c58f506d48e30aca86c41755dee049838fe52b3e0ced5b72437ff79bf64afdb2'
# Canonical compilation uses the same pinned runtime and JSX emitter as the
# checked-in offline bundle. Assemble the ordered component sources first.
if '--compile-react' in sys.argv:
    subprocess.run(['node', 'compile_offline.cjs'], cwd=root, check=True)
bundle = (root / 'offline-react-bundle.js').read_bytes()
assert b'</script' not in bundle.lower()
with zipfile.ZipFile(archive) as source:
    manifest = json.loads(source.read(prefix + 'manifest.json'))
    ordered = [source.read(prefix + row['file']) for row in manifest['segments']]
    assert hashlib.sha256(b''.join(ordered)).hexdigest() == pin

# Resolved v9 style owners replace the corresponding pinned segments in place.
# The manifest is a source-ownership register, not an additional stylesheet layer.
style_dir = root / 'styles'
style_names = json.loads((style_dir / 'manifest.json').read_text())
assert len(style_names) == len(set(style_names))
assert set(style_names) == {p.name for p in style_dir.glob('*.css')}
style_indices = {row['file']: i for i, row in enumerate(manifest['segments'])}
direct_styles = {}
css_segment_names = {row['file'] for row in manifest['segments'] if row['file'].endswith('.css')}
full_css_ownership = set(style_names) == css_segment_names
for name in style_names:
    assert name.endswith('.css') and Path(name).name == name and name in style_indices, name
    idx = style_indices[name]
    direct_styles[idx] = (style_dir / name).read_bytes()
    # Before the last six owners are extracted, keep the historical transform
    # path available to generate the exact resolved baseline once.
    if not full_css_ownership:
        ordered[idx] = direct_styles[idx]

view = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '065-mounted-controls.js')
script = ordered[view].decode()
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
    {id:'g8filter',label:'Role',input:'filter',value:ui.filter,
     options:[['ALL','All players'],['BAT','Batters'],['WK-BAT','Wicketkeepers'],['AR','All-rounders'],['BOWL','Bowlers']]},
    {id:'g8sort',label:'Sort by',input:'sort',value:ui.sort,
     options:[['overall','Overall ability'],['keeping','Keeping'],...X.phases.slice(0,6)]},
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
    returnLabel,problem,openQuestion:openQ,swapping:swap},
   venue:X.managementGroundData(),returning:s.xi.length?0:X.previousSelection().length,pane,order,
   bench:bench.map(p=>({...common(p),icon:icon(roleGlyph(p)),unavailable:X.injury(p)?.status==='OUT'})),
   incoming:swap?G.byId(s.pendingSwapIn)?.name:'',brief:X.managementBriefData(true),
   benchIcon:icon('users-group'),xiIcon:icon('stumps'),
  };""" + script[end:]
dispatch = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '067-career-dispatch.js')
commands = ordered[dispatch].decode()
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
   finish:X.ordinal(s.regularSeasonPosition),record:`${t.w||0}-${t.l||0}`,progress:X.seasonProgressData(),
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
     record:`${h.wins}-${h.losses}`+(h.finals?' · '+finish:''),champion:h.title?null:(club(h.champion)?.name||h.champion)};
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
  if(phase==='cuts'||phase==='ready')return {phase,
   heading:{kicker:`${s.year} · THE FINAL LIST`,title:'Confirm your squad',description:'Fifteen players for a new campaign.',
    art:X.icon('shirt-sport'),icon:X.icon('shirt-sport')},
   squad:{ready:phase==='ready',players:roster().map(p=>({id:p.id,name:p.name,overall:p.overall,role:X.roleLine(p)}))},
  };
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
  return {year:s.year,round:s.round+1,home:side(fx.home,'Home'),away:side(fx.away,'Away'),problem,overall:Math.round(X.profile().overall),emergency:emergency?{name:emergency.name,keeping:emergency.keeping}:null,conditions:conditions?.text,trait:X.storyConditions(c)||fx.home.trait,ground:fx.home.ground,stadium:X.stadium(fx.home),brief:X.managementBriefData(true),icons:{selection:icon(problem?'shield-check':'stumps'),conditions:icon('cricket-ball')}};
 };"""+script[b:]
script=script.replace("{title:'Ground & conditions',markup:X.groundDetail(c)}","{title:'Ground & conditions',pitch:X.groundDetailData(c)}",1)
script=script.replace("{title:'Season format',markup:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.')}","{title:'Season format',format:true}",1)
script=script.replace("format:X.ruleNote('Fourteen matches, then finals','Each club plays every opponent home and away. The top four reach two semi-finals and a Grand Final. Ladder position does not determine next year’s draft draw.'),","format:true,",1)
a=script.index(' X.archiveSeasonBody=h=>{');b=script.index('\n };',a)+len('\n };')
script=script[:a]+""" X.archiveSeasonData=h=>({year:h.year,summary:`${h.wins}-${h.losses} · ${X.ordinal(h.userPosition)} in the league`,stats:Object.entries(h.userPlayerStats||{}).sort((a,b)=>Number(b[1].runs||0)-Number(a[1].runs||0)).map(([id,t])=>({id,name:X.G.byId(Number(id))?.name||id,matches:Number(t.matches||0),runs:Number(t.runs||0),wickets:Number(t.wickets||0)}))});
 X.archiveSeasonBody=h=>window.GCCV9.archiveSeason(X.archiveSeasonData(h));"""+script[b:]
ordered[view] = script.encode()

if not full_css_ownership:
    # Tune the owning broadcast rule so the campaign panel shares the draft surface.
    broadcast = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '071-floodlit-visual.css')
    ribbon_start = b'#g8app#g8app #g8stage .gccuiCampaignRibbon{display:grid;'
    ribbon_end = b'#g8app#g8app #g8stage .gccuiCampaignRibbon>div:last-child'
    sheet = ordered[broadcast]
    start = sheet.index(ribbon_start)
    end = sheet.index(ribbon_end, start)
    ribbon = sheet[start:end].replace(
        b'linear-gradient(180deg,rgba(19,40,64,.8),rgba(9,20,32,.95))',
        b'linear-gradient(180deg,#25382e,#192920)',
    ).replace(b'padding:.9rem 1.1rem;', b'padding:var(--gcc-v9-panel-inset);gap:var(--gcc-v9-label-gap);')
    ordered[broadcast] = sheet[:start] + ribbon + sheet[end:]

    css = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '083-perfection-style.css')
    # The draft grid aligns the columns. Alternating row surfaces separate players.
    draft_rules = ordered[css]
    draft_start = draft_rules.index(b'#g8app .gccuiDraft #g8pool{container-type:')
    draft_end = draft_rules.index(b'@media', draft_start)
    draft_block = draft_rules[draft_start:draft_end]
    divider_selectors = (b'.gccDraftColumns::after{', b'.gccDraftColumnLabels>span+span{', b'.gccuiPlayer+.gccuiPlayer{')
    draft_block = b''.join(line for line in draft_block.splitlines(keepends=True)
                           if not any(selector in line for selector in divider_selectors))
    draft_block = re.sub(rb'border-left:1px solid var\(--draft-(?:rule|detail)\)(?:!important)?;', b'', draft_block)
    draft_block = draft_block.replace(b'--draft-rule:#435247;--draft-detail:#35463b;', b'').replace(
        b'background:var(--gcc-panel)!important;box-shadow:none!important;align-self:stretch',
        b'background:#1a2820!important;box-shadow:none!important;align-self:stretch',
    ).replace(b'background:#25392c!important', b'background:#2c4034!important')
    ordered[css] = draft_rules[:draft_start] + draft_block + draft_rules[draft_end:] + b'\n' + (root / 'draft.css').read_bytes() + b'\n'
    # Preserve the shared select indicator; the draft previously reset the full background.
    old=b'.gccuiDraft .gccuiFilters :is(#g8search,select){background:#243128!important;'
    new=b'.gccuiDraft .gccuiFilters :is(#g8search,select){background-color:#243128!important;'
    assert ordered[css].count(old)==1
    ordered[css]=ordered[css].replace(old,new,1)


    # Shared meter geometry: modify the original surface rules, not a new override layer.
    surface = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '089-surface-style.css')
    def replace_owned(sheet, old, new):
        assert sheet.count(old)==1, old[:100]
        return sheet.replace(old,new,1)
    sheet=ordered[surface]
    sheet=replace_owned(sheet, b'display:grid; grid-template-columns:minmax(0,1fr) 3ch; gap:6px 10px;\n  align-items:center; min-width:0; padding:8px 0;', b'display:grid; grid-template-columns:minmax(0,1fr) 3ch; gap:4px 10px;\n  align-items:center; min-width:0; padding:4px 0;')
    sheet=replace_owned(sheet, b'.gccAbilityMeter>span { overflow-wrap:anywhere; }', b'.gccAbilityMeter>span { min-width:0; overflow-wrap:break-word; }')
    sheet=replace_owned(sheet, b'.gccAbilityMeter>b { grid-area:1 / 2;', b'.gccAbilityMeter>b { grid-area:1 / -2;')
    sheet=replace_owned(sheet, b'.gccAbilityTrack { grid-column:1/-1; height:6px; border-radius:3px;', b'.gccAbilityTrack { grid-column:1/-1; height:7px; border-radius:4px;')
    sheet=replace_owned(sheet, b'.gccSkillMeters{display:grid;grid-template-columns:minmax(0,1fr);gap:0;margin:0}', b""".gccSkillMeters{display:grid;grid-template-columns:minmax(0,1fr);gap:4px;margin:0;container-type:inline-size}
    @container (min-width: 340px) {
      :is(#g8app,#g8dialog) .gccSkillMeters .gccAbilityMeter {
        grid-template-columns:minmax(0, 1.2fr) minmax(72px, 1fr) 3ch;
        gap:12px; min-height:32px;
      }
      .gccSkillMeters .gccAbilityTrack {grid-area:1 / 2;}
    }""")
    sheet=replace_owned(sheet, b'.gccSkillMeters .gccAbilityMeter{border-top:1px solid var(--gcc-line)}\n.gccSkillMeters .gccAbilityMeter:first-child{border-top:0}', b'')
    sheet=replace_owned(sheet, b'--gcc-analysis-inset:14px; padding:var(--gcc-analysis-inset);', b'--gcc-analysis-inset:var(--gcc-v9-panel-inset,14px); display:grid; gap:12px; padding:var(--gcc-analysis-inset);')
    sheet=replace_owned(sheet, b'gap:8px 14px; padding-bottom:10px;', b'gap:8px 14px; padding-bottom:0;')
    sheet=replace_owned(sheet, b'.gccAnalysisSection>h3 { margin:8px 0;', b'.gccAnalysisSection>h3 { margin:0 0 8px;')
    sheet=replace_owned(sheet, b"""  --gcc-disclosure-local-gutter:var(--gcc-analysis-inset);
      margin:12px calc(-1 * var(--gcc-analysis-inset)) 0;
      border-inline:0; border-radius:0;""", b"""  margin:0; border:0; border-radius:5px; background:transparent;""")
    # Season analysis is a comparison dashboard, not a nested paper scorebook.
    # Semantic metric cards: each statistic owns its label and value.
    start=sheet.index(b'/* League match averages, shared by Matchday and Season Review. */')
    end=sheet.index(b'/* Age is draft-specific:',start)
    old=sheet[start:end]
    assert b'.gccSeasonMetric dd strong' in old and b'@container (max-width:25rem)' in old
    sheet=sheet[:start]+b'''/* League match averages, shared by Matchday and Season Review. */
    .gccSeasonAnalysis{container-type:inline-size;color:#edf3ed;background:transparent;border:0;padding:0;margin-block:12px;min-width:0}
    #g8app .gccSeasonAnalysis>.gccSeasonSample{color:#b9cbbd!important;margin:0 0 10px;font-size:.875rem;font-weight:650}
    .gccSeasonMetrics{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:0}
    .gccSeasonMetric{display:grid;grid-template-columns:minmax(0,1fr) repeat(2,minmax(0,.7fr));align-items:center;gap:8px 12px;padding:12px 14px;background:#263a2e;border:0;border-radius:6px;min-width:0}
    .gccSeasonMetric h3{font-size:1rem;font-weight:750;color:#edf3ed;line-height:1.3;margin:0;min-width:0;overflow-wrap:break-word}
    .gccSeasonMetric dl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:0;min-width:0;grid-column:2/-1}
    .gccSeasonMetric dl>div{display:grid;grid-template-rows:subgrid;grid-row:span 2;gap:4px;min-width:0}
    .gccSeasonMetric dt{color:#c0d1c2;font-size:.8rem;line-height:1.3;overflow-wrap:break-word}
    .gccSeasonMetric dd{color:#fff;font-size:1.375rem;font-weight:750;font-variant-numeric:tabular-nums;line-height:1.1;white-space:nowrap;margin:0}
    @container (max-width:25rem){
     .gccSeasonMetric{grid-template-columns:repeat(2,minmax(0,1fr))}
     .gccSeasonMetric h3,.gccSeasonMetric dl{grid-column:1/-1}
    }
    @container (min-width:42rem){
     .gccSeasonMetrics{grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
     .gccSeasonMetric{grid-template-columns:repeat(2,minmax(0,1fr));align-content:start;align-items:start;gap:12px 10px;padding:14px}
     .gccSeasonMetric h3,.gccSeasonMetric dl{grid-column:1/-1}
    }


    '''+sheet[end:]
    # React development owns its own geometry in the existing shared surface stylesheet.
    # Legacy g8development rules remain available to the pinned legacy renderer only.
    anchor=b'/* Age is draft-specific:'
    assert sheet.count(anchor)==1
    sheet=sheet.replace(anchor,b"""/* Returning-player development: single presentation, shared by offseason and team analysis. */
    .gccDevPanel{container-type:inline-size;display:grid;gap:14px;min-width:0;color:#edf3ed;background:#1d2b23;border:0;border-radius:8px;padding:var(--gcc-v9-panel-inset,14px);margin:12px 0}
    .g8annualdevelopment .gccDevPanel{margin:0;background:transparent}
    .gccDevHeading{display:grid;gap:6px;min-width:0}
    :is(#g8app,#g8dialog) .gccDevHeading>span{font-size:.75rem;font-weight:750;letter-spacing:.07em;color:#b9cbbd}
    :is(#g8app#g8app#g8app,#g8dialog#g8dialog#g8dialog) .gccDevHeading h3{font:750 1.25rem/1.25 var(--vx-body,Arial,sans-serif)!important;color:#edf3ed!important;margin:0;text-transform:none!important;letter-spacing:normal!important;overflow-wrap:break-word}
    :is(#g8app,#g8dialog) .gccDevHeading p,:is(#g8app,#g8dialog) .gccDevNote{font-size:.85rem;line-height:1.45;color:#b9cbbd!important;margin:0}
    .gccDevSummary{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0}
    .gccDevSummary>div{min-width:0;background:#263a2e;border-radius:6px;padding:10px 6px;text-align:center;display:grid;gap:4px}
    .gccDevSummary dt{font-size:.8rem;line-height:1.3;overflow-wrap:break-word;color:#c0d1c2}
    .gccDevSummary dd{font-size:1.5rem;line-height:1.15;font-weight:800;font-variant-numeric:tabular-nums;margin:0}
    :is(#g8app,#g8dialog) .gccDevPanel .gccDevUp{color:#a8dfa9!important}:is(#g8app,#g8dialog) .gccDevPanel .gccDevDown{color:#ffb5a5!important}:is(#g8app,#g8dialog) .gccDevPanel .gccDevSteady{color:#e4eae4!important}
    .gccDevGroup{display:grid;gap:8px;min-width:0}
    :is(#g8app,#g8dialog) .gccDevGroup h4{font-size:.95rem;color:#edf3ed!important;line-height:1.3;margin:0}
    .gccDevGrid{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;min-width:0;align-items:start}
    .gccDevRow{display:grid;gap:4px;min-width:0;background:#263a2e;border-radius:6px;padding:10px 12px}
    .gccDevRow>header{display:grid;grid-template-columns:minmax(0,1fr) max-content 3ch;align-items:center;gap:8px;min-width:0}
    .gccDevName{font-size:.95rem;line-height:1.3;overflow-wrap:break-word;min-width:0;color:#edf3ed}
    .gccDevOverall{white-space:nowrap;font-size:.95rem;color:#edf3ed;font-variant-numeric:tabular-nums}
    .gccDevOverall strong{font-size:1.125rem;color:#fff}
    .gccDevTransition{color:#b9cbbd;font-variant-numeric:tabular-nums;white-space:nowrap}
    .gccDevDelta{text-align:right;font-size:1rem;white-space:nowrap;font-variant-numeric:tabular-nums}
    :is(#g8app,#g8dialog) :is(.gccDevDetail,.gccDevAll){--gcc-disclosure-min-height:44px;--gcc-disclosure-summary-padding:10px 8px;--gcc-disclosure-body-padding:0;background:transparent!important;border:0!important;padding:0!important;margin:0!important;min-width:0;box-shadow:none!important}
    :is(#g8app,#g8dialog) :is(.gccDevDetail,.gccDevAll)>summary{cursor:pointer;color:#dbe8d9!important;min-height:44px;padding:10px 0!important;line-height:1.4;font-size:.85rem;font-weight:650;box-sizing:border-box}
    .gccDevAll>.gccDevGrid{margin-top:8px}.gccDevSkills{list-style:none;display:grid;gap:6px;margin:0;padding:4px 0;min-width:0}
    .gccDevSkills li{display:grid;grid-template-columns:minmax(0,1fr) max-content 3ch;gap:8px;align-items:center;font-size:.85rem;min-width:0}
    .gccDevSkills li>span:first-child{overflow-wrap:break-word;color:#edf3ed}.gccDevSkills li>b{text-align:right;font-variant-numeric:tabular-nums}
    @container (min-width:42rem){.gccDevGrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @container (max-width:15rem){.gccDevRow{padding:8px}.gccDevRow>header{grid-template-columns:minmax(0,1fr) 3ch}.gccDevName{grid-column:1/-1}.gccDevSummary dt{font-size:.7rem}.gccDevSummary>div{padding-inline:3px}}

    """+anchor,1)
    # Replace the legacy hero's own stale palette at its original foundation rule.
    foundation=next(i for i,row in enumerate(manifest['segments']) if row['file']=='003-foundation-style.css')
    ordered[foundation]=replace_owned(ordered[foundation],b'#g8stage[data-view="legacy"] .g8hero>div:first-child{background:#212b49;border-color:#556cb2}',b'#g8stage[data-view="legacy"] .g8hero>div:first-child{background:#1d2b23;border-color:#617767}')
    # Archive and Legacy use their own semantic layout rather than the old card selectors.
    sheet += b'''
    /* Career archive: achievement-first, factual history, no predictive metrics. */
    .gccHistory{display:grid;gap:16px;min-width:0}
    .gccHistoryHeader{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:var(--gcc-v9-panel-inset,14px);background:#151e19;border:1px solid var(--gcc-line);border-left:3px solid var(--accent,#ed7547);border-radius:6px;min-width:0}
    .gccHistoryHeader>div{min-width:0}
    #g8app .gccHistoryHeader h1{font-size:clamp(1.65rem,4vw,3.25rem)!important;line-height:1.1!important;margin:4px 0 0!important;overflow-wrap:break-word}
    .gccHistoryHeader .g8actions{margin:0!important}
    #g8app .gccHistoryHeader .g8button{min-height:44px!important}
    .gccHistorySummary{background:#1d2b23;border:1px solid var(--gcc-line);border-radius:8px;padding:var(--gcc-v9-panel-inset,14px);display:grid;gap:10px;min-width:0}
    #g8app .gccHistorySummary h2,#g8app .gccHistorySeasons>h2,#g8app .gccHistoryRecords h2{font-size:1.25rem!important;line-height:1.25!important;margin:0!important;color:#edf3ed!important;letter-spacing:normal!important;text-transform:none!important;overflow-wrap:break-word}
    #g8app .gccHistorySummary>p{color:#c0d1c2!important;font-size:.875rem!important;line-height:1.35;margin:0!important}
    .gccHistoryMetrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0;min-width:0}
    .gccHistoryMetrics>div{display:grid;grid-template-rows:subgrid;grid-row:span 2;justify-items:center;align-items:start;gap:6px;min-width:0;background:#263a2e;border-radius:6px;padding:12px 6px;text-align:center}
    .gccHistoryMetrics dt{color:#c0d1c2;font-size:.8125rem;line-height:1.25;overflow-wrap:break-word}
    .gccHistoryMetrics dd{color:#fff;font-variant-numeric:tabular-nums;font-weight:800;font-size:clamp(1.15rem,2.2vw,1.75rem);line-height:1.15;margin:0;overflow-wrap:break-word;max-width:100%}
    .gccHistorySeasons{display:grid;gap:10px;min-width:0}
    .gccHistorySeasonGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,19rem),1fr));gap:10px;min-width:0}
    .gccHistorySeason{display:grid;grid-template-rows:auto auto 1fr auto;gap:6px;min-width:0;padding:14px;background:#1d2b23;border:1px solid var(--gcc-line);border-radius:8px}
    .gccHistorySeason.is-champion{background:#293b2b;border-color:#a08c54}
    .gccHistorySeason>header{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;min-width:0}
    .gccHistorySeason>header>strong{color:#e0c58a;font-size:1.35rem;line-height:1.2;font-variant-numeric:tabular-nums}
    #g8app .gccHistorySeason h3{font-size:1rem!important;line-height:1.3!important;margin:0!important;color:#edf3ed!important;overflow-wrap:break-word;letter-spacing:normal!important;text-transform:none!important}
    #g8app .gccHistorySeason>p{font-size:.875rem!important;line-height:1.4!important;color:#edf3ed!important;margin:0!important;overflow-wrap:break-word}
    #g8app .gccHistorySeason>p.gccHistoryChampion{color:#c0d1c2!important;font-size:.8125rem!important}
    #g8app .gccHistorySeason>.g8button{grid-row:4;justify-self:start;min-height:44px!important;margin:4px 0 0!important}
    .gccHistoryRecords,.gccHistoryRecords>section{display:grid;gap:12px;min-width:0}
    .gccHistoryRecordGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,9rem),1fr));gap:8px;min-width:0}
    .gccHistoryRecord{background:#263a2e;border-radius:6px;padding:12px;display:grid;gap:5px;align-content:start;min-width:0}
    .gccHistoryRecord>span,.gccHistoryList li>span{font-size:.8125rem;color:#c0d1c2;line-height:1.35;overflow-wrap:break-word}
    .gccHistoryRecord>strong{color:#fff;font-weight:800;font-size:1.5rem;line-height:1.15;font-variant-numeric:tabular-nums;overflow-wrap:break-word}
    .gccHistoryRecord>b,.gccHistoryList li>b{color:#edf3ed;font-size:.9rem;line-height:1.35;overflow-wrap:break-word}
    .gccHistoryDisclosure{margin:0!important;min-width:0}
    .gccHistoryList{list-style:none;display:grid;gap:8px;padding:0;margin:0;min-width:0}
    .gccHistoryList li{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center;gap:8px;background:#263a2e;border-radius:6px;padding:10px;min-width:0}
    .gccHistoryList li>span{text-align:right}
    #g8app .gccHistoryEmpty{margin:0!important;color:#c0d1c2!important;font-size:.875rem!important;line-height:1.4}
    .gccHistoryLegacyBody{display:grid;gap:16px;min-width:0}
    .gccHistoryLegacyBody>.gccHistorySummary{padding:0;border:0;background:transparent}
    #g8app .gccHistoryLegacyBody>h1,#g8app .gccHistoryLegacyBody>p{margin:0!important}
    .gccLegacyRating{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;color:#c0d1c2;padding:4px 0 0}
    .gccLegacyRating>strong{color:#e0c58a;font-size:1.375rem;font-variant-numeric:tabular-nums}
    .gccLegacyRating small{font-size:.875rem;font-weight:500;color:#c0d1c2}
    @media(max-width:420px){.gccHistoryMetrics{gap:5px}.gccHistoryMetrics>div{padding-inline:4px}.gccHistoryMetrics dt{font-size:.75rem}.gccHistorySeason{padding:12px}.gccHistoryList li{grid-template-columns:1fr;gap:3px}.gccHistoryList li>span{text-align:left}}
    '''
    ordered[surface]=sheet
    # Both rating disclosures inherit the same native details control, without double insets.
    disclosure = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '021-decision-interface.css')
    sheet=ordered[disclosure]
    # Native trade geometry: replace the previous legacy-specific package owner.
    trade_start=sheet.index(b'/* Trading: the shared club choice')
    trade_end=sheet.index(b'/* Keep the trade decision available',trade_start)
    sheet=sheet[:trade_start]+b"""/* React trade package: one surface per side and essential player information. */
    .gccTradePackage{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:start;margin:12px 0}
    .gccTradeSide{min-width:0;background:#1d2b23;border:1px solid var(--gcc-line);border-radius:8px;padding:12px;display:grid;gap:10px}
    #g8dialog .gccTradeSide>h3{font:750 1.125rem/1.3 var(--vx-body,Arial,sans-serif)!important;margin:0!important;text-transform:none!important;letter-spacing:normal!important;display:flex;align-items:center;gap:8px}
    .gccTradeSide-give>h3{color:#ffd0aa!important}.gccTradeSide-receive>h3{color:#a8dfa9!important}
    .gccTradeField{min-width:0;display:grid;gap:8px}
    #g8dialog .gccTradeField label{display:grid;gap:5px;min-width:0;font-size:.875rem!important;line-height:1.35!important;margin:0!important}
    #g8dialog .gccTradeField select{width:100%;min-width:0;min-height:44px;margin:0!important;font-size:.875rem!important}
    .gccTradePartner{margin:12px 0}.gccTradePartner .gccTradeField>label{grid-template-columns:minmax(80px,110px) minmax(0,1fr);align-items:center}
    .gccTradePlayer{display:grid;gap:6px;min-width:0;padding:10px;background:#263a2e;border-radius:6px}
    .gccTradePlayer>header{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center}
    #g8dialog .gccTradePlayer h3{font:750 1rem/1.3 var(--vx-body,Arial,sans-serif)!important;letter-spacing:normal!important;text-transform:none!important;margin:0!important;overflow-wrap:break-word}
    #g8dialog .gccTradePlayer p{font-size:.8125rem!important;color:#c0d1c2!important;line-height:1.35!important;margin:0!important;overflow-wrap:break-word}
    #g8dialog#g8dialog#g8dialog .gccTradePlayer .g8button{min-height:44px!important;width:100%}
     .gccTradeRestrictions{display:grid;gap:6px;margin:12px 0;min-width:0}
    #g8dialog .gccTradeRestrictions>p{font-size:.875rem!important;line-height:1.45!important;margin:0!important;overflow-wrap:break-word}
    .gccTradeAssetList{display:grid;gap:8px}.gccTradeAssetList article{display:grid;gap:3px;min-width:0}
    .gccTradeAssetList article>header{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:8px}
    @media(max-width:620px){.gccTradePackage{grid-template-columns:minmax(0,1fr)}.gccTradePartner .gccTradeField>label{grid-template-columns:1fr}}
    """+sheet[trade_end:]
    sheet=replace_owned(sheet,b'padding:14px var(--gcc-disclosure-gutter) 16px!important;min-width:0',b'padding:var(--gcc-disclosure-body-padding,14px var(--gcc-disclosure-gutter) 16px)!important;min-width:0')
    sheet=replace_owned(sheet,b'min-height:50px!important;padding:11px var(--gcc-disclosure-gutter)!important;',b'min-height:var(--gcc-disclosure-min-height,50px)!important;padding:var(--gcc-disclosure-summary-padding,11px var(--gcc-disclosure-gutter))!important;')
    sheet += b"""
    :is(#g8stage,#g8dialog) :is(.gccTeamAnalysis,.g8playerdetail) > .gccGuideDisclosure {
      --gcc-disclosure-body-padding:8px 0 0;
      --gcc-disclosure-min-height:44px;
      --gcc-disclosure-summary-padding:8px 10px;
      border:0; background:transparent;
    }
    """
    # Shared panel hierarchy: one frame, one inset, no redundant heading rule.
    # The draft retains its own compact raised header; table headers remain unchanged.
    for old,new in (
     (b'gap:16px;padding:0 0 20px;margin:0 0 20px;border-bottom:2px solid var(--ui-rule)',b'gap:12px;padding:0;margin:0 0 16px;border-bottom:0'),
     (b'gap:16px;min-height:64px;padding:16px 20px;background:var(--gcc-raised);border-bottom:1px solid var(--ui-line)',b'gap:8px 12px;min-height:52px;padding:12px var(--gcc-v9-panel-inset);background:transparent;border-bottom:0;flex-wrap:wrap'),
     (b'.gccuiPanelHead h2{display:flex;align-items:center;gap:10px;font-size:18px}',b'.gccuiPanelHead h2{display:flex;align-items:center;gap:8px;font-size:18px;line-height:1.2;min-width:0;margin:0;overflow-wrap:break-word}'),
     (b'.gccuiPanelHead>span{font-size:12px;color:var(--ui-muted);font-weight:700}',b'.gccuiPanelHead>span{font-size:12px;color:var(--ui-muted);font-weight:700;font-variant-numeric:tabular-nums;flex-shrink:0}'),
     (b'.gccuiPanelHead{padding:14px 16px;min-height:56px}',b'.gccuiPanelHead{padding:12px var(--gcc-v9-panel-inset);min-height:52px}'),
     (b'.gccuiSelection .gccuiPanelHead{min-height:48px;padding:10px 14px}',b'.gccuiSelection .gccuiPanelHead{min-height:52px;padding:12px var(--gcc-v9-panel-inset)}'),
     (b'.gccuiSelection .gccuiPanelHead{min-height:40px;padding:8px 10px}',b'.gccuiSelection .gccuiPanelHead{min-height:48px;padding:10px var(--gcc-v9-panel-inset)}'),
     (b'.gccuiLatestMatch>div{display:grid;gap:12px;padding:16px}',b'.gccuiLatestMatch>div{display:grid;gap:12px;padding:0 var(--gcc-v9-panel-inset) var(--gcc-v9-panel-inset)}'),
     (b'gap:12px;border-top:1px solid var(--ui-line);padding:8px 0',b'gap:12px;border-top:0;padding:5px 0'),
     (b'.gccuiMatchdayInfo>.gccuiPanelHead{flex-wrap:wrap;gap:10px;padding:14px 16px}',b'.gccuiMatchdayInfo>.gccuiPanelHead{flex-wrap:wrap;gap:8px 12px;padding:12px var(--gcc-v9-panel-inset)}'),
     (b'.gccuiMatchdayInfo>.gccuiPanelHead h2{font-size:16px}',b'.gccuiMatchdayInfo>.gccuiPanelHead h2{font-size:18px}'),
     (b'.gccuiMatchdayInfo>div{padding:0 16px 14px}',b'.gccuiMatchdayInfo>div{display:grid;gap:8px;padding:0 var(--gcc-v9-panel-inset) var(--gcc-v9-panel-inset)}'),
     (b'.gccuiMatchdayInfo details{margin:12px 0 0!important}',b'.gccuiMatchdayInfo details{margin:0!important}'),
    ):
        sheet=replace_owned(sheet,old,new)
    # The two XI lists use alternating surfaces, not extra horizontal rules.
    for selector in (b'.gccuiOrderRow{display:grid;',b'.gccuiBenchRow{display:grid;',b'.gccuiOrderHint{padding:14px 20px;'):
        start=sheet.index(selector);end=sheet.index(b'}',start)+1
        rule=sheet[start:end]
        assert b'border-bottom:1px solid var(--ui-rule);' in rule
        sheet=sheet[:start]+rule.replace(b'border-bottom:1px solid var(--ui-rule);',b'border-bottom:0;')+sheet[end:]
    sheet=replace_owned(sheet,b'.gccuiSelection .gccuiOrderHint{padding:10px 14px}',b'.gccuiSelection .gccuiOrderHint{padding:0 var(--gcc-v9-panel-inset) 10px}')
    sheet=replace_owned(sheet,b'.gccuiSelection .gccuiOrderHint{padding:6px 10px;',b'.gccuiSelection .gccuiOrderHint{padding:0 var(--gcc-v9-panel-inset) 8px;')
    # Compact desktop XI rows without reducing the existing button targets or mobile layout.
    sheet=replace_owned(sheet,b'.gccuiSelection .gccuiOrderRow,#g8app .gccuiSelection .gccuiBenchRow{min-height:88px;padding:10px 12px}',b'.gccuiSelection .gccuiOrderRow,#g8app .gccuiSelection .gccuiBenchRow{min-height:64px;padding:8px 12px}')
    sheet=replace_owned(sheet,b'.gccuiSelection .gccuiSelectionActions .g8button span{font-size:12px}',b'.gccuiSelection .gccuiSelectionActions .g8button span{font-size:14px;line-height:1.2}')
    ordered[disclosure]=sheet
    sheet=ordered[broadcast]
    # Separate generic legacy cards from the React panel palette so other surfaces stay intact.
    old=b'#g8stage#g8stage#g8stage .gccuiPanel,#g8stage#g8stage#g8stage .gccuiSquad,'
    assert sheet.count(old)==1
    sheet=sheet.replace(old,b'#g8stage#g8stage#g8stage .gccuiSquad,',1)
    anchor=b'#g8stage#g8stage#g8stage .gccuiPanelHead h2{'
    assert sheet.count(anchor)==1
    sheet=sheet.replace(anchor,b'#g8stage#g8stage#g8stage .gccuiPanel{background:#1d2b23!important;border:1px solid var(--gcc-line)!important;border-radius:12px!important;box-shadow:none}\n'+anchor,1)
    sheet=replace_owned(sheet,b'.gccuiSelectionStatus{background:linear-gradient(180deg,rgba(19,40,64,.85),rgba(9,20,32,.95))!important;',b'.gccuiSelectionStatus{background:#294438!important;')
    sheet=replace_owned(sheet,b'.gccuiPanelHead h2{font-size:1.5rem}',b'.gccuiPanelHead h2{font-size:clamp(1.125rem,1.45vw,1.375rem);line-height:1.2}')
    ordered[broadcast]=sheet

behavior = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '085-perfection-behaviour.js')
ordered[behavior] = ordered[behavior].replace(b"if(wire.dataset.gccV116==='quiet')", b"if(wire.closest('[data-v9-signing]')||wire.dataset.gccV116==='quiet')", 1)
if not full_css_ownership:
    # Guide and profile components share the turf palette, with cream reserved for scorebooks.
    # Edit the original decision-interface owner rather than layering new global selectors.
    guide_owner = next(i for i, row in enumerate(manifest['segments']) if row['file'] == '021-decision-interface.css')
    sheet = ordered[guide_owner]
    changes = [
        (b'padding:18px 20px;background:#243229;border:1px solid #647568;border-top:4px solid #c66a2e;border-radius:5px;min-width:0', b'padding:var(--gcc-v9-panel-inset,16px);background:#24362b;border:0;border-radius:6px;min-width:0'),
        (b'margin-top:12px;padding-top:12px;border-top:1px solid #647568', b'margin-top:12px'),
        (b'gap:9px;min-width:0;margin:0;padding:15px;background:#f4f1e3;border:1px solid #b9b4a0;border-top:3px solid #c66a2e;border-radius:4px;box-shadow:none;color:#1d2a22', b'gap:8px;min-width:0;margin:0;padding:var(--gcc-v9-panel-inset,16px);background:#263a2e;border:0;border-radius:6px;box-shadow:none;color:#edf3ed'),
        (b'overflow-wrap:anywhere;color:#1d2a22!important;font:800 19px/1.25', b'overflow-wrap:break-word;color:#edf3ed!important;font:800 19px/1.25'),
        (b'height:24px;color:#99481f;opacity:1', b'height:24px;color:#e6c17b;opacity:1'),
        (b'background:#1d2a22;color:#f2efe4;border:1px solid #3a463c;border-radius:4px;font:800 17px', b'background:#18271e;color:#e6c17b;border:0;border-radius:5px;font:800 17px'),
        (b'margin:0;color:#1d2a22!important;font:400 14px/1.55', b'margin:0;color:#dce8dc!important;font:400 14px/1.55'),
        (b'.gccProfileStat>h3{margin:0;color:#1d2a22!important;font-size:15px}', b'.gccProfileStat>h3{margin:0;color:#edf3ed!important;font-size:15px}'),
        (b'margin:14px 0 0;padding:14px 0 0;border-top:1px solid #647568', b'margin:16px 0 0;padding:0;border:0'),
        (b'background:#f4f1e3;color:#1d2a22;border-color:#b9b4a0;opacity:1;cursor:default', b'background:#b6d89d;color:#172619;border-color:#b6d89d;opacity:1;cursor:default'),
    ]
    for old,new in changes:
        sheet=replace_owned(sheet,old,new)
    ordered[guide_owner]=sheet

    # Replace the shared interaction rules in their existing owning stylesheets.
    from control_design import refine_controls
    ordered[surface], ordered[disclosure] = refine_controls(ordered[surface], ordered[disclosure])
    from player_design import refine_player_design
    ordered[surface], ordered[disclosure] = refine_player_design(ordered[surface], ordered[disclosure])
    from selection_design import refine_selection_design
    ordered[surface], ordered[css] = refine_selection_design(ordered[surface], ordered[css])
    from match_design import refine_match_design
    refine_match_design(ordered)
    from career_design import refine_career_design
    refine_career_design(ordered)

# Resolved CSS is authoritative after legacy transformations have run.
# The draft fragment remains a separate source file appended to the perfection owner.
draft_css = (root / 'draft.css').read_bytes()
for idx, contents in direct_styles.items():
    if manifest['segments'][idx]['file'] == '083-perfection-style.css':
        contents = contents + draft_css
    ordered[idx] = contents
    assert ordered[idx] == contents, ('Direct CSS owner mismatch', manifest['segments'][idx]['file'])

output = Path(sys.argv[1])
data = b''.join(ordered)
output.write_bytes(data)
print(hashlib.sha256(data).hexdigest())
