// Staged broadcast rail, using GCC's established rain scoreboard styles.
function makeRainBroadcast(React){
 const h=React.createElement;
 const metric=(label,value)=>h('div',{key:label},h('dt',null,label),h('dd',null,value));
 return function RainBroadcast({data}){
  return h('section',{className:'gccRainMoment','data-v9-rain-broadcast':'react',role:'status','aria-atomic':true},
   h('header',null,h('div',null,h('span',null,'Weather interruption'),h('h2',null,data.heading))),
   h('p',null,data.score+' · '+data.overs+' overs'),
   h('dl',null,metric('Overs allocated',data.allocation),
    ...(data.target===null?[]:[metric(data.revised?'Revised target':'Target',data.target)]),
    ...(data.remaining===null?[]:[metric('Balls remaining',data.remaining)]),
    ...(data.requiredRate===null?[]:[metric('Required run rate',data.requiredRate)]),
    ...(data.par===null?[]:[metric('Par at stoppage',data.par)])),
   h('p',null,data.context),
   data.outcome?h('p',null,(data.outcome==='noResult'?'No result':data.outcome==='tie'?'Match tied':'Match decided')+(data.method?' · '+data.method:'')):null);
 };
}
if(typeof module!=='undefined')module.exports={makeRainBroadcast};
