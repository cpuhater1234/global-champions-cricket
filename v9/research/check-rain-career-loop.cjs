'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');

const archive = path.join(__dirname, '../GCC_v117_Draft_Visual_Refinement_Source.zip');
const build = fs.readFileSync(path.join(__dirname, '../build.py'), 'utf8');
const archived = name => execFileSync('python3', [
  '-c',
  'import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); sys.stdout.buffer.write(z.read("GCC_v117_Draft_Visual_Refinement_Source/v117-source/"+sys.argv[2]))',
  archive,
  name,
], {maxBuffer: 8 * 1024 * 1024}).toString('utf8');

const native = archived('047-cricket-engine.js');
const loopAnchor = '  function playNextRound(fromAuto = false, scheduleNext = true, captaincy = null, tossPlan = null) {';
const userAnchor = '    const userRes = simulateMatch(fx.home, fx.away, fx.round, captaincy, tossPlan);';
const cpuAnchor = [
  '    roundFixtures',
  '      .filter(f => f !== fx)',
  '      .forEach(f => simulateMatch(f.home, f.away, f.round));',
].join('\n');

let checks = 0;
function ok(value, message) {
  checks++;
  if (!value) throw new Error(message);
}
function count(source, needle) {
  return source.split(needle).length - 1;
}

ok(count(native, loopAnchor) === 1, 'Native playNextRound anchor is not unique');
ok(count(native, userAnchor) === 1, 'Native user fixture call is not unique');
ok(count(native, cpuAnchor) === 1, 'Native CPU fixture call is not unique');
ok(build.includes("loop = '  function playNextRound(fromAuto = false, scheduleNext = true, captaincy = null, tossPlan = null) {'"), 'Build does not target playNextRound');
ok(build.includes("user_anchor = '    const userRes = simulateMatch(fx.home, fx.away, fx.round, captaincy, tossPlan);"), 'Build does not target the user simulation call');
ok(build.includes("cpu_anchor = '''    roundFixtures"), 'Build does not target the CPU simulation loop');
ok(build.includes("resolved_native.replace(loop,hook+'\\n'+loop)"), 'Rain hook is not installed before the career loop');
ok(!build.includes("seam = '  function playLeagueFixture(fixture, captaincy = null, tossPlan = null) {'"), 'Obsolete playLeagueFixture hook remains');

function patch(source, userPilot, cpuPilot) {
  ok(count(source, userAnchor) === 1, 'User anchor changed before patch');
  ok(count(source, cpuAnchor) === 1, 'CPU anchor changed before patch');
  const userReplacement = userPilot ? [
    "    let userRes=probeMidMatchRain(fx,captaincy,tossPlan,'user');",
    '    if(!userRes){',
    '      let rainPreview=null;',
    '      try{rainPreview=probeMidMatchRain(fx,captaincy,tossPlan);}catch(e){console.warn("Rain shadow:",e);}',
    '      userRes=simulateMatch(fx.home,fx.away,fx.round,captaincy,tossPlan);',
    '      if(rainPreview)window.GCC8_RAIN_SHADOW.rememberUserResult(userRes,rainPreview);',
    '    }',
  ].join('\n') : [
    '    let rainPreview=null;',
    '    try{rainPreview=probeMidMatchRain(fx,captaincy,tossPlan);}catch(e){console.warn("Rain shadow:",e);}',
    '    const userRes=simulateMatch(fx.home,fx.away,fx.round,captaincy,tossPlan);',
    '    if(rainPreview)window.GCC8_RAIN_SHADOW.rememberUserResult(userRes,rainPreview);',
  ].join('\n');
  const cpuReplacement = cpuPilot ? [
    '    roundFixtures',
    '      .filter(f => f !== fx)',
    '      .forEach(f => {',
    '        const committed=probeMidMatchRain(f,null,null,true);',
    '        if(!committed)simulateMatch(f.home,f.away,f.round);',
    '      });',
  ].join('\n') : cpuAnchor;
  return source.replace(userAnchor, userReplacement).replace(cpuAnchor, cpuReplacement);
}

function run(userPilot, cpuPilot, userRain, cpuRain, fail = null) {
  const patched = patch(native, userPilot, cpuPilot);
  const start = patched.indexOf(loopAnchor);
  const end = patched.indexOf('  function simulateSeason()', start);
  ok(start >= 0 && end > start, 'Could not isolate native playNextRound');
  const fn = patched.slice(start, end);
  const clubs = ['LAN', 'HEA', 'SIX', 'YOR'].map(abbr => ({abbr, name: abbr}));
  const fixtures = [
    {home: clubs[0], away: clubs[1], round: 1},
    {home: clubs[2], away: clubs[3], round: 1},
  ];
  const state = {round: 0, seasonRunning: false, userClub: clubs[0], fullSchedule: [fixtures], results: []};
  const calls = {user: 0, cpu: 0, preview: 0, simulated: [], remembered: 0, rendered: null};
  const standings = () => [{club: state.userClub}];
  const probe = (fixture, captaincy, tossPlan, mode) => {
    if (mode === 'user') {
      calls.user++;
      if (fail === 'user') throw new Error('user pilot failure');
      return userRain ? {kind: 'rainMatchV1', source: 'user'} : null;
    }
    if (mode === true) {
      calls.cpu++;
      if (fail === 'cpu') throw new Error('cpu pilot failure');
      return cpuRain ? {kind: 'rainMatchV1', source: 'cpu'} : null;
    }
    calls.preview++;
    return {preview: true};
  };
  const simulate = (home, away, round) => {
    calls.simulated.push(home.abbr + away.abbr);
    return {kind: 'legacy', home, away, round};
  };
  const window = {GCC8_RAIN_SHADOW: {rememberUserResult: () => calls.remembered++}};
  const runner = new Function(
    'state', 'standings', 'toast', 'simulateMatch', 'probeMidMatchRain',
    'renderSeason', 'renderMatchStory', 'updateSeasonTicker',
    'finishRegularSeason', 'scheduleSeasonTick', 'seasonSpeeds', 'window', 'console',
    fn + '\nreturn playNextRound;',
  )(
    state, standings, message => { throw new Error(message); }, simulate, probe,
    () => {}, result => { calls.rendered = result; }, () => {}, () => {}, () => {},
    () => {}, [1, 2, 3], window, {warn: () => {}},
  );
  let error = null;
  try {
    runner(false, false, null, null);
  } catch (e) {
    error = e.message;
  }
  return {
    error, round: state.round, result: state.results[0],
    simulated: calls.simulated, userHookCalls: calls.user, cpuHookCalls: calls.cpu,
    previewCalls: calls.preview, remembered: calls.remembered, rendered: calls.rendered,
  };
}

const userOnly = run(true, false, true, false);
ok(!userOnly.error && userOnly.round === 1, 'User pilot did not advance the real career loop');
ok(userOnly.result?.kind === 'rainMatchV1' && userOnly.result.source === 'user', 'User pilot result was not inserted into career results');
ok(userOnly.simulated.join(',') === 'SIXYOR', 'User pilot re-simulated the user fixture or skipped the CPU fixture');
ok(userOnly.userHookCalls === 1 && userOnly.cpuHookCalls === 0, 'User-only pilot called the wrong fixture hook');
ok(userOnly.rendered === userOnly.result && userOnly.result.ladderBefore === 1 && userOnly.result.ladderAfter === 1, 'Native result presentation hand-off failed');

const cpuOnly = run(false, true, false, true);
ok(!cpuOnly.error && cpuOnly.round === 1 && cpuOnly.result?.kind === 'legacy', 'CPU-only pilot changed the user result');
ok(cpuOnly.simulated.join(',') === 'LANHEA', 'CPU pilot re-simulated a committed CPU fixture');
ok(cpuOnly.userHookCalls === 0 && cpuOnly.cpuHookCalls === 1 && cpuOnly.previewCalls === 1 && cpuOnly.remembered === 1, 'CPU-only pilot did not preserve user preview and CPU routing');

const both = run(true, true, true, true);
ok(!both.error && both.round === 1 && both.result?.source === 'user', 'Combined pilot did not preserve the user rain result');
ok(both.simulated.length === 0 && both.userHookCalls === 1 && both.cpuHookCalls === 1, 'Combined pilot failed to intercept both real fixture boundaries');

const fallback = run(true, true, false, false);
ok(!fallback.error && fallback.round === 1 && fallback.result?.kind === 'legacy', 'Legacy fallback did not complete the round');
ok(fallback.simulated.join(',') === 'LANHEA,SIXYOR', 'Legacy fallback did not simulate both fixtures exactly once');

const shadow = run(false, false, false, false);
ok(!shadow.error && shadow.round === 1 && shadow.simulated.join(',') === 'LANHEA,SIXYOR', 'Shadow-only mode changed ordinary match simulation');
ok(shadow.previewCalls === 1 && shadow.remembered === 1 && shadow.userHookCalls === 0 && shadow.cpuHookCalls === 0, 'Shadow-only preview was not attached to the actual user result');

const userFailure = run(true, false, false, false, 'user');
ok(userFailure.error === 'user pilot failure' && userFailure.round === 0, 'User pilot validation error did not fail closed');
ok(userFailure.simulated.length === 0, 'User pilot error incorrectly fell back to a second simulation');

const cpuFailure = run(false, true, false, false, 'cpu');
ok(cpuFailure.error === 'cpu pilot failure' && cpuFailure.round === 0, 'CPU pilot validation error did not fail closed');
ok(cpuFailure.simulated.join(',') === 'LANHEA', 'CPU pilot error incorrectly simulated the already-staged CPU fixture');

console.log(JSON.stringify({
  checks,
  passed: checks,
  source: '047-cricket-engine.js::playNextRound',
  scenarios: ['user commit', 'CPU commit', 'combined commit', 'legacy fallback', 'shadow-only preview', 'user validation failure', 'CPU validation failure'],
  compiledPlayable: false,
}, null, 2));
