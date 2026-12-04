// Staged React views; use established GCC result and scorebook classes.
function makeRainViews(React, InningsCard){
 const h=React.createElement;
 const text=(tag,value,props={})=>h(tag,props,value);
 function RainResult({data}){
  return h('section',{className:'gccui gccuiScorecard gccAbandonedCard','data-v9-rain-result':'react'},
   h('div',{className:'gccuiScoreContext'},text('strong',data.status==='noResult'?'No result':data.method||'Rain-affected result'),text('span',data.context)),
   text('h2',data.headline,{className:'gccuiResultHeadline'}),text('p',data.reason,{className:'gccAbandonedReason'}),
   (data.rainStop?data.par:data.target)==null?null:h('div',{className:'g8statrow','data-v9-rain-target':'react'},text('b',data.rainStop?'Par score at stoppage':'Revised target'),text('strong',data.rainStop?data.par:data.target)),
   h('div',{className:'gccuiScoreTeams'},data.sides.map((s,index)=>h(React.Fragment,{key:s.club},
    index===1?h('span',{className:'gccuiVersus','aria-hidden':true},'v'):null,
    h('article',{className:'gccuiScoreSide'},
     h('header',{style:{'--side':s.colour,'--side-ink':s.ink}},text('h3',s.name)),
     h('div',{className:'gccInningsRead'},text('strong',s.played?s.score:'Did not bat'),text('span',s.played?s.overs+' / '+s.allocation+' overs · '+s.note:'Innings not started'),
      h('div',{className:'g8statrow'},text('span','League points'),text('b',s.points))))))),
   text('p',data.nrrNote,{className:'gccAbandonedFoot'}));
 }
 function RainScorebook({data}){
  return h('div',{'data-v9-rain-scorebook':'react'},
   text('p',data.headline+(data.method?' · '+data.method:''),{className:'g8fine'}),
   ...data.sides.map((s,index)=>{
    if(!s.played)return h('section',{className:'gcc-scoreinnings',key:s.club,style:{'--innings-club':s.colour,'--innings-ink':s.ink}},
     h('header',null,text('h2',s.name),text('strong','Did not bat')),text('p','Innings not started.',{className:'g8fine'}));
    const innings={club:{abbr:s.club,name:s.name,c:s.colour},ink:s.ink,display:{score:s.score,overs:s.overs+' overs'},
     batting:s.batting.map(b=>({...b,player:{id:b.id,name:b.name}})),bowling:s.bowling.map(b=>({...b,player:{id:b.id,name:b.name},balls:Math.floor(Number(b.overs))*6+Number(String(b.overs).split('.')[1]||0)})),
     opposition:data.sides[1-index].name,extras:s.extras,dnb:s.dnb,fall:s.fall};
    return h('div',{key:s.club,className:'gccRainBookInnings'},
     text('p',s.note+' · '+s.allocation+' overs allocated',{className:'g8fine'}),
     h(InningsCard,{innings,index}),
     s.interruptions.length?h('div',{className:'gcc-fow'},text('h3','Rain interruptions'),h('ul',null,s.interruptions.map((e,i)=>text('li',e.at+' overs · '+e.text,{key:i})))):null);
   }),text('p',data.nrrNote,{className:'g8fine'}));
 }
 return {RainResult,RainScorebook};
}
if(typeof module!=='undefined')module.exports={makeRainViews};
