const {RainResult,RainScorebook}=makeRainViews(React,InningsCard);
const RainBroadcast=makeRainBroadcast(React);
function RainResultScreen({data,continuation,ladder,top}){
 return React.createElement('div',{className:'gccui gccuiResult'},top?React.createElement(ResultTop,top):React.createElement(ScreenHeading,{kicker:'Rain-affected fixture',title:'Match result'}),React.createElement(RainResult,{data}),continuation?React.createElement(NextMatch,continuation):null,ladder?React.createElement('p',{className:'g8fine'},'Ladder position '+ladder):null);
}
function RainScorebookScreen({data}){
 return React.createElement('div',{className:'gccui'},React.createElement(ScreenHeading,{kicker:'Rain-affected fixture',title:'Scorebook'}),React.createElement(RainScorebook,{data}));
}
function RainBroadcastScreen({data,playback}){
 const h=React.createElement;
 return h('div',{className:'gccui'},
  h(ScreenHeading,{kicker:'Match broadcast',title:'Rain-affected fixture'}),
  playback?h('div',{className:'g8decisionbar g8revealbar g8matchcontrols'},
   h('div',null,h('span',{className:'g8eyebrow'},'Delivery and weather events'),h('p',{role:'status'},'Frame '+(playback.index+1)+' of '+playback.length)),
   h('div',{className:'g8actions'},
    h(MatchAction,{action:'matchRun',label:playback.running?'Pause playback':'Resume playback',primary:true}),
    h(MatchAction,{action:'matchSpeed',label:'Speed '+playback.speed+'×'}),
    h(MatchAction,{action:'matchSkip',label:'Show result now'}))):null,
  h(RainBroadcast,{data}));
}

function rainPreviewTransition(state,action,length){
 if(!Number.isInteger(length)||length<1)throw Error('Empty rain playback');
 if(action==='restart')return {tab:'broadcast',index:0};
 if(action==='skip')return {tab:'result',index:length-1};
 if(action==='previous')return {...state,index:Math.max(0,state.index-1)};
 if(action==='next')return {...state,index:Math.min(length-1,state.index+1)};
 if(action==='result'||action==='scorebook')return state.index===length-1?{...state,tab:action}:state;
 if(action==='broadcast')return {...state,tab:'broadcast'};
 throw Error('Unknown rain preview action');
}
function RainPreviewDialog({preview}){
 const h=React.createElement, length=preview.frames.length;
 const [state,setState]=React.useState({tab:'broadcast',index:0});
 const move=action=>setState(s=>rainPreviewTransition(s,action,length));
 const button=(label,action,disabled=false)=>h('button',{key:action,type:'button',className:'g8button g8ghost g8small',disabled,onClick:()=>move(action)},label);
 const done=state.index===length-1;
 return h('section',{'data-v9-rain-preview':'react'},
  h('p',{className:'g8notice'},'Experimental replay only. This hypothetical outcome does not affect your career, player statistics or save.'),
  h('nav',{className:'g8actions','aria-label':'Rain preview views'},button('Broadcast','broadcast'),button('Result','result',!done),button('Scorebook','scorebook',!done)),
  state.tab==='broadcast'?h(React.Fragment,null,
   h('p',{className:'g8fine','aria-live':'polite'},'Frame '+(state.index+1)+' of '+length),
   h(RainBroadcast,{data:preview.frames[state.index]}),
   h('div',{className:'g8actions'},button('Previous','previous',state.index===0),button('Next delivery or event','next',done),button('Show result now','skip',done),button('Restart','restart'))):
  state.tab==='result'?h(RainResult,{data:preview.result}):h(RainScorebook,{data:preview.result})
 );
}
