// Experimental read-only shadow path; never replace a live result.
  function probeMidMatchRain(fixture,captaincy,tossPlan,cpuPilot=false){
    const api=window.GCC8_RAIN_SHADOW;
    if(!api)return;
    const {home,away,round}=fixture,ground=effectiveMatchGround(home,round,state.year);
    const weather=ground.weather,weatherSeed=Number.isFinite(state.weatherSeed)?state.weatherSeed:((Number(state.seed)>>>0)||1);
    const weatherRequest={seed:weatherSeed,year:state.year,round,home,away,weather,stage:'league',
      initialOvers:window.GCC8_LIVE_RAIN.allocationFor(state.weatherSeed,state.year,round,home,away,weather),
      legacyDelay:window.GCC8_LIVE_RAIN.plan(weatherSeed,state.year,round,home,away,weather)};
    if(!api.planMidMatch(weatherRequest))return;
    const native=api.bind({state,R,window,byId,bestXI,userProfileXI,selectedBattingOrder,WEATHER_TYPES});
    const context={inningsOvers:20,weather,captaincy:normalizeCaptaincyPlan(captaincy)};
    const makeInputs=(batClub,bowlClub)=>({batClub,bowlClub,ground,context,order:native.matchBattingOrder(batClub),bowlers:native.clubXI(bowlClub)});
    const args={state,fixture,weatherRequest,tossPlan,makeInputs,prepareInnings:native.prepareInnings,
      deps:api.dependencies(window,R),recordStats:api.recordStats,stageForm:api.createFormStager({state,clubXI:native.clubXI})};
    return cpuPilot==='user'?api.playUser(args,byId):cpuPilot?api.playCPU(args,byId):api.probe(args);
  }
