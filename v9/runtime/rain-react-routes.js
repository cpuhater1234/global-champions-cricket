const {RainResult,RainScorebook}=makeRainViews(React,InningsCard);
const RainBroadcast=makeRainBroadcast(React);
function RainResultScreen({data,continuation,ladder}){
 return React.createElement('div',{className:'gccui gccuiResult'},React.createElement(ScreenHeading,{kicker:'Rain-affected fixture',title:'Match result'}),React.createElement(RainResult,{data}),continuation?React.createElement(NextMatch,continuation):null,ladder?React.createElement('p',{className:'g8fine'},'Ladder position '+ladder):null);
}
function RainScorebookScreen({data}){
 return React.createElement('div',{className:'gccui'},React.createElement(ScreenHeading,{kicker:'Rain-affected fixture',title:'Scorebook'}),React.createElement(RainScorebook,{data}));
}
function RainBroadcastScreen({data}){
 return React.createElement('div',{className:'gccui'},React.createElement(ScreenHeading,{kicker:'Match broadcast',title:'Rain interruption'}),React.createElement(RainBroadcast,{data}));
}
