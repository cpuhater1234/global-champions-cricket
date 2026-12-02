// Staged React views; use established GCC result and scorebook classes.
function makeRainViews(React){
 const h=React.createElement;
 const text=(tag,value,props={})=>h(tag,props,value);
 function RainResult({data}){
  return h('section',{className:'gccui gccuiScorecard gccAbandonedCard','data-v9-rain-result':'react'},
   h('div',{className:'gccuiScoreContext'},text('strong',data.status==='noResult'?'No result':data.method||'Rain-affected result'),text('span',data.context)),
   text('h2',data.headline,{className:'gccuiResultHeadline'}),text('p',data.reason,{className:'gccAbandonedReason'}),
   h('div',{className:'gccuiScoreTeams'},data.sides.map((s,index)=>h(React.Fragment,{key:s.club},
    index===1?h('span',{className:'gccuiVersus','aria-hidden':true},'v'):null,
    h('article',{className:'gccuiScoreSide'},
     h('header',{style:{'--side':s.colour,'--side-ink':s.ink}},text('h3',s.name)),
     h('div',{className:'gccInningsRead'},text('strong',s.played?s.score:'Did not bat'),text('span',s.played?s.overs+' overs · '+s.note:'Innings not started')),
     h('div',{className:'g8statrow'},text('span','League points'),text('b',s.points)))))),
   data.target==null?null:h('div',{className:'g8statrow','data-v9-rain-target':'react'},text('b',data.rainStop?'Par score at stoppage':'Revised target'),text('strong',data.rainStop?data.par:data.target)),
   text('p',data.nrrNote,{className:'gccAbandonedFoot'}));
 }
 function table(label,columns,rows){
  return h('div',{className:'g8tablewrap'},h('table',{className:'g8table','aria-label':label},
   h('caption',null,label),h('thead',null,h('tr',null,columns.map(c=>text('th',c,{key:c,scope:'col'})))),
   h('tbody',null,rows.map(row=>h('tr',{key:row.id},text('th',row.name,{scope:'row'}),...row.cells.map((v,i)=>text('td',v,{key:i})))))));
 }
 function RainScorebook({data}){
  return h('div',{'data-v9-rain-scorebook':'react'},
   text('p',data.headline+(data.method?' · '+data.method:''),{className:'g8fine'}),
   ...data.sides.map((s,index)=>h('section',{className:'gcc-scoreinnings',key:s.club,style:{'--innings-club':s.colour,'--innings-ink':s.ink}},
    h('header',null,text('h2',s.name),text('strong',s.played?s.score+' ('+s.overs+')':'Did not bat')),
    !s.played?text('p','Innings not started.',{className:'g8fine'}):h(React.Fragment,null,
     text('p',s.note+' · '+s.allocation+' overs allocated',{className:'g8fine'}),
     table(s.name+' batting',['Batter','Dismissal','R','B','4','6','SR'],s.batting.map(b=>({...b,cells:[b.dismissal,b.runs,b.balls,b.fours,b.sixes,b.strike]}))),
     h('p',{className:'gcc-extras'},text('span','Extras '+s.extras,{className:'gcc-extras-total'}),s.dnb.length?text('span','Did not bat: '+s.dnb.join(', '),{className:'gcc-extras-dnb'}):null),
     h('div',{className:'gcc-fow'},text('h3','Fall of wickets'),text('p',s.fall.length?s.fall.map(f=>f.wicket+'–'+f.runs+' ('+f.overs+')').join(' · '):'No wickets fell.')),
     table(data.sides[1-index].name+' bowling',['Bowler','O','R','W','Econ'],s.bowling.map(b=>({...b,cells:[b.overs,b.runs,b.wickets,b.economy]}))),
     s.interruptions.length?h('div',{className:'gcc-fow'},text('h3','Rain interruptions'),h('ul',null,s.interruptions.map((e,i)=>text('li',e.at+' overs · '+e.text,{key:i})))):null
    ))),text('p',data.nrrNote,{className:'g8fine'}));
 }
 return {RainResult,RainScorebook};
}
if(typeof module!=='undefined')module.exports={makeRainViews};
