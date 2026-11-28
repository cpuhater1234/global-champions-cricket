/**
 * Build the authenticity candidate from the frozen v116 release.
 * Gameplay: baseline 6.10, gate 0.13, variance 0.38, dampen -0.55,
 * chase-hazard pressure multiplier 0.00.
 * The post-match thin-margin chase rewrite is not applied. A chase result
 * is the ball-by-ball innings, so the scorecard and the save still add up.
 * Cards: one club card for club reveal and club selection - colour cover,
 * centred name, ground chip, full-width action; height follows content.
 * Full ground name and trait stay in the club guide.
 * Run: node qa/scratch_build_final.mjs
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BASE_HTML = path.join(__dirname, '..', 'GCC_v116_release (1).html');
const OUT_HTML = path.join(__dirname, 'results', 'v116-authenticity-candidate.html');

const BASELINE = 6.10, GATE = 0.13, VARIANCE = 0.38, DAMPEN = 0.55, MULT = 0.00;

// Frozen release uses CRLF line endings; builder string literals use \n.

let content = fs.readFileSync(BASE_HTML, 'utf8');

content = content.replace('let expectedWickets = 6.35', `let expectedWickets = ${BASELINE.toFixed(2)}`);
content = content.replace(
  'const chasePp=context.chasing ? chasePressure*.38 : 0;',
  `const chasePp=context.chasing ? chasePressure*.38-${DAMPEN.toFixed(2)} : 0;`
);
content = content.replace(
  'const chaseMid=context.chasing ? chasePressure*.68 : 0;',
  `const chaseMid=context.chasing ? chasePressure*.68-${DAMPEN.toFixed(2)} : 0;`
);
content = content.replace(
  'const chaseDeath=context.chasing ? chasePressure*1.00 : 0;',
  `const chaseDeath=context.chasing ? chasePressure*1.00-${DAMPEN.toFixed(2)} : 0;`
);

const wicketBlockRe = /const wicketProbability = Math\.max\(0\.04, Math\.min\(0\.96, expectedWickets \/ 10 \+ \(rng\(\) - 0\.5\) \* 0\.90\)\);\r?\n\s*let wickets = 0;\r?\n\s*for \(let i = 0; i < 10; i\+\+\) if \(rng\(\) < wicketProbability\) wickets \+= 1;/;
const wicketReplacement = `const wicketProbability = Math.max(0.05, Math.min(0.75, expectedWickets / 10 + (rng() - 0.5) * ${VARIANCE}));
    let wickets = 0;
    for (let i = 0; i < 9; i++) if (rng() < wicketProbability) wickets += 1;
    if (wickets === 9 && rng() < wicketProbability * ${GATE}) wickets = 10;`;
const before = content.length;
content = content.replace(wicketBlockRe, wicketReplacement);
if (content.length === before) { console.error('PATCH FAILED - wicket block'); process.exit(1); }

// The thin-margin chase rewrite used to live here. It changed the innings total
// after the balls had been played, so the scorecard and the save no longer added up.
// Chases now return the delivery innings unchanged.

const PRESSURE_ANCHOR = '(1+Math.max(0,pressure)*.65)';
if (!content.includes(PRESSURE_ANCHOR)) { console.error('PATCH FAILED - pressure anchor'); process.exit(1); }
content = content.replace(PRESSURE_ANCHOR, `(1+Math.max(0,pressure)*${MULT.toFixed(2)})`);

content = content.replace(
  '<div class="g8clubground"><div>${X.icon(\'building-stadium\')}<strong>${esc(c.ground)}</strong></div><p>${esc(c.trait)}</p></div>',
  '<div class="g8clubground" title="${esc(c.ground)}"><div>${X.icon(\'building-stadium\')}<strong>${esc(cardGround(c))}</strong></div></div>'
);
content = content.replace(
  'return `<article data-key="club-${i}"',
  ' const cardGround=c=>({SRH:\'Rajiv Gandhi Stadium\',LSG:\'Ekana Stadium\',PBKS:\'Mullanpur Stadium\'})[c.abbr]||c.ground;\n return `<article data-key="club-${i}"'
);
const oldGroundCss = `#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground{background:var(--gcc-raised)!important;border-color:var(--gcc-line)!important;border-left-color:var(--accent)!important}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground .g8icon{color:var(--gcc-muted)!important}`;
const newGroundCss = `#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground{display:flex;align-items:center;justify-content:flex-start;min-height:0;margin-top:2px;padding:0;background:transparent!important;border:0!important;box-shadow:none;text-align:left}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground>div{display:flex;align-items:center;justify-content:flex-start;gap:8px;width:auto;min-width:0}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground strong{font-size:13px;line-height:1.4;font-weight:600;overflow-wrap:normal;word-break:normal}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubground .g8icon{display:block!important;color:var(--gcc-muted)!important}`;
if (!content.includes(oldGroundCss)) { console.error('PATCH FAILED - club ground css'); process.exit(1); }
content = content.replace(oldGroundCss, newGroundCss);

const oldPlan = '/* The three cricket decisions absorb their share of the height, instead of leaving an empty lower half. */\n#g8dialog#g8dialog#g8dialog .g8clubplan .g8briefbody{height:100%!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities{display:flex!important;flex-direction:column!important;justify-content:space-between!important;flex:1!important;list-style:none!important;gap:0!important;margin:0!important;padding:0!important;min-height:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li{display:grid!important;grid-template-columns:1.4rem minmax(0,1fr)!important;gap:.55rem!important;align-items:start!important;flex:1 0 auto!important;margin:0!important;padding:.55rem 0!important;border:0!important;border-top:1px solid var(--gcc-line,#5f635d)!important;background:none!important;box-shadow:none!important;min-width:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li:first-child{border-top:0!important;padding-top:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li:last-child{padding-bottom:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities .g8prioritynumber{display:block!important;min-width:0!important;width:auto!important;height:auto!important;padding:0!important;margin:0!important;border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;color:#f2f7fc!important;font:900 1.15rem/1.2 Arial,Helvetica,sans-serif!important;text-align:left!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities strong{display:block!important;margin:0 0 .16rem!important;font-size:.91rem!important;line-height:1.3!important;color:var(--gcc-text,#eef5fa)!important;font-weight:800!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities p{margin:0!important;font-size:.89rem!important;line-height:1.39!important;color:var(--gcc-muted,#a5b7c3)!important}\n';
const newPlan = '/* Build your side is a tight plan. Do not stretch the three notes to the ground column. */\n#g8dialog#g8dialog#g8dialog .g8clubbrief{align-items:start!important}\n#g8dialog#g8dialog#g8dialog .g8clubplan{height:auto!important}\n#g8dialog#g8dialog#g8dialog .g8clubplan .g8briefbody{height:auto!important}\n#g8dialog#g8dialog#g8dialog .g8clubplan{margin-top:-8px!important}\n#g8dialog#g8dialog#g8dialog .g8clubplan .g8briefhead{margin-bottom:6px!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities{display:grid!important;gap:8px!important;margin:0!important;padding:0!important;list-style:none!important;flex:none!important;justify-content:start!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li{display:grid!important;grid-template-columns:28px minmax(0,1fr)!important;gap:10px!important;align-items:center!important;flex:none!important;margin:0!important;padding:10px 12px!important;border:1px solid var(--gcc-line,#5f635d)!important;border-radius:8px!important;background:rgba(255,255,255,.035)!important;box-shadow:none!important;min-width:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li:first-child{border-top:1px solid var(--gcc-line,#5f635d)!important;padding-top:10px!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities>li:last-child{padding-bottom:10px!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities .g8prioritynumber{display:grid!important;place-items:center!important;align-self:center!important;width:28px!important;height:28px!important;min-width:28px!important;padding:0!important;margin:0!important;border-radius:6px!important;background:rgba(127,224,238,.16)!important;box-shadow:none!important;color:#d7f6fb!important;font:800 14px/1 Arial,Helvetica,sans-serif!important;text-align:center!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities li>div{min-width:0!important;display:flex!important;flex-direction:column!important;justify-content:center!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities strong{display:block!important;margin:0 0 2px!important;font-size:16px!important;line-height:1.25!important;color:var(--gcc-text,#eef5fa)!important;font-weight:800!important}\n#g8dialog#g8dialog#g8dialog .g8clubpriorities p{margin:0!important;font-size:15px!important;line-height:1.35!important;color:var(--gcc-muted,#a5b7c3)!important}\n';
if (!content.includes(oldPlan)) { console.error('PATCH FAILED - build your side'); process.exit(1); }
content = content.replace(oldPlan, newPlan);
content = content.replace(
  '#g8app .g8heroart .g8homestadium .g8stadiumphoto{object-fit:contain!important;background:#17191a!important}',
  '#g8app .g8heroart .g8homestadium .g8stadiumphoto{object-fit:cover!important;object-position:center center!important;background:#17191a!important}'
);
content = content.replace(
  '#g8app .g8heroart .g8homestadium .g8stadiumphoto{object-fit:cover!important;object-position:50% 65%!important}',
  '#g8app .g8heroart .g8homestadium .g8stadiumphoto{object-fit:cover!important;object-position:center center!important}'
);
content = content.replace(
  '#g8stage#g8stage#g8stage .g8homestadium .g8stadiumphoto{animation:vx-ken 24s ease-in-out infinite alternate!important}',
  '#g8stage#g8stage#g8stage .g8homestadium .g8stadiumphoto{animation:vx-ken 24s ease-in-out infinite alternate!important;object-fit:cover!important;object-position:center center!important;transform-origin:center center!important}'
);

content = content.replace("return{fx,c,text:`${fav?`${fav==='SPIN'?'Spin':'Pace'} has the stronger conditions rating.`:'No clear pace or spin advantage in the conditions ratings.'} ${options.length} regular ${fav?fav.toLowerCase()+' ':''}bowling option${options.length===1?'':'s'} in your XI.${bench?' '+bench.name+' is fit on the bench.':''}`};};", "const count=options.length,kind=fav==='SPIN'?'spinner':fav==='PACE'?'seamer':'bowler',pitch=fav==='SPIN'?'The pitch should help the spinners.':fav==='PACE'?'The pitch should help the seamers.':'Nothing in the pitch particularly suits seam or spin.',named=count===0?`No ${kind} is named.`:`${count===1?'One':count} ${kind}${count===1?' is':'s are'} named.`;return{fx,c,text:`${pitch} ${named}${bench?` ${bench.name} is available.`:''}`};};");
if (content.split("const count=options.length,kind=fav==='SPIN'?'spinner':fav==='PACE'?'seamer':'bowler',pitch=fav==='SPIN'?'The pitch should help the spinners.':fav==='PACE'?'The pitch should help the seamers.':'Nothing in the pitch particularly suits seam or spin.',named=count===0?`No ${kind} is named.`:`${count===1?'One':count} ${kind}${count===1?' is':'s are'} named.`;return{fx,c,text:`${pitch} ${named}${bench?` ${bench.name} is available.`:''}`};};").length !== 2) { console.error('PATCH FAILED - conditions wording'); process.exit(1); }
content = content.replace(
  'function draftNeeds(root){\n   const companion',
  'function draftNeeds(){}\nfunction unusedDraftNeeds(root){\n   const companion'
);
const listCss = '/* Player lists stay on one line. The XI picker is left as it is. */\n#g8app#g8app#g8app .gccui .gccuiPlayers{grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr))!important;gap:6px!important;padding:8px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer{display:grid!important;align-items:center!important;border-width:1px!important;border-left:3px solid var(--role-edge,#e2b368)!important;border-radius:6px!important;min-height:0!important;transform:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer::before,#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer::after{display:none!important;content:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer:hover{transform:none!important;box-shadow:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerScout{grid-template-columns:44px minmax(0,1fr)!important;gap:10px!important;align-items:center!important;padding:7px 10px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerMonogram{display:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerOverall{width:44px!important;padding:0!important;border:0!important;background:transparent!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerOverall .gccuiRating,#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerOverall strong{font-size:22px!important;line-height:1!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerOverall small{display:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerIdentity{gap:2px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerIdentity>b{font-size:15px!important;line-height:1.2!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills{display:flex!important;align-items:center!important;justify-content:flex-end!important;gap:12px!important;padding:0 8px!important;border:0!important;background:transparent!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills>div{display:flex!important;align-items:baseline!important;gap:5px!important;padding:0!important;border:0!important;text-align:left!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills dt{margin:0!important;font-size:11px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills dd{margin:0}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills .gccuiRating{font-size:16px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiSortRead{padding:0 8px!important;border:0!important;background:transparent!important;white-space:nowrap}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer>footer{grid-column:2;grid-row:1;padding:4px 8px!important;border:0!important;background:transparent!important;gap:6px!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer>footer [data-action="draftPlayer"]{background:transparent!important;color:var(--gcc-text)!important;border:1px solid var(--gcc-line)!important;box-shadow:none!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer>footer [data-action="draftPlayer"]:enabled:hover{background:var(--gcc-inset)!important}\n#g8app#g8app#g8app .gccuiPlayers .gccuiScoutAction{display:none!important}\n#g8app#g8app#g8app .gccuiRoleCoverage>header>span{display:none!important}\n#g8app#g8app#g8app .gccuiRoleCoverage>div{display:flex!important;flex-wrap:wrap!important;gap:6px!important}\n#g8app#g8app#g8app .gccuiCoverageItem{display:inline-flex!important;align-items:baseline!important;gap:5px!important;width:auto!important;padding:4px 8px!important;border:1px solid var(--gcc-line)!important;border-radius:999px!important}\n#g8app#g8app#g8app .gccuiCoverageTrack{display:none!important}\n#g8app#g8app#g8app .gccuiPickedPlayer{padding:6px 8px!important;gap:8px!important}\n#g8app#g8app#g8app .gccuiPickedPlayer>span{gap:1px!important}\n#g8app#g8app#g8app .gccuiPickedPlayer small:first-of-type{display:none!important}\n#g8app#g8app#g8app .gccuiPickedPlayer>.gccuiRating{font-size:18px!important}\n#g8app#g8app#g8app .g8managerow{padding:8px 0!important;align-items:center!important}\n#g8app#g8app#g8app .g8manageidentity p{margin:2px 0!important}\n#g8app .gccuiDraft .gccuiPlayers{width:min(100%,46rem);margin-inline:auto;box-sizing:border-box}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayer{grid-template-columns:minmax(0,1fr) auto!important;align-items:center!important;min-height:46px;background:var(--gcc-panel)!important}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerScout{display:grid!important;grid-template-columns:minmax(0,1fr) auto!important;align-items:center!important;gap:8px!important;min-height:44px;background:transparent!important}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerIdentity{display:flex!important;flex-direction:row!important;align-items:baseline!important;gap:8px!important;grid-column:1;grid-row:1;min-width:0}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerIdentity>b{flex:1 1 auto;min-width:4.5rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerRole{display:flex!important;flex:0 1 auto;align-items:center;gap:6px;min-width:0;overflow:hidden;font-size:12px!important;line-height:1.2!important;color:var(--gcc-muted,#a5b7c3)!important;white-space:nowrap}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerRole .g8icon{width:14px;height:14px;flex:none}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerOverall{grid-column:2;grid-row:1;display:flex!important;align-items:center;justify-content:flex-end;width:auto!important;min-width:2.5rem;padding:0!important;border:0!important;background:transparent!important}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers :is(.gccuiPlayerBio,.gccuiPlayerSkills,.gccuiSortRead){display:none!important}\n#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayer>footer{grid-column:2;grid-row:1;justify-content:flex-end;padding-block:0!important;background:transparent!important}\n@media(max-width:760px){\n #g8app#g8app#g8app .gccuiPlayers .gccuiPlayer{grid-template-columns:minmax(0,1fr) auto!important}\n #g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills{grid-column:1/-1;justify-content:flex-start!important;padding:0 10px 8px!important}\n #g8app#g8app#g8app .gccuiPlayers .gccuiPlayer>footer{display:flex!important}\n #g8app#g8app#g8app .gccuiPlayers .gccuiPlayer>footer button{width:auto!important}\n #g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerIdentity{flex-direction:column!important;align-items:flex-start!important;gap:1px!important}\n #g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerIdentity>b,#g8app#g8app#g8app .gccuiDraft .gccuiPlayers .gccuiPlayerRole{flex:none!important;max-width:100%;overflow:hidden;text-overflow:ellipsis}\n}\n';
const styleAnchor = '</style>\n<script id="gcc-v116-perfection-behaviour">';
if (!content.includes(styleAnchor)) { console.error('PATCH FAILED - list density'); process.exit(1); }
content = content.replace(styleAnchor, listCss + '\n' + styleAnchor);


const oldIdentity = `/* Club identity: one concise crest-and-metadata band with its actual scouting voice directly below. */
#g8dialog#g8dialog#g8dialog .g8clubidentitypanel{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;grid-template-rows:auto auto!important;align-items:center!important;gap:0!important;margin:0!important;padding:0!important;min-height:0!important;border:1px solid var(--gcc-line,#5f635d)!important;border-left:3px solid var(--club-accent,#ed7547)!important;border-radius:9px!important;background:color-mix(in srgb,var(--club-accent,#ed7547) 8%,#171d26)!important;box-shadow:none!important;overflow:hidden!important}
#g8dialog#g8dialog#g8dialog .g8clubidentitypanel .g8clubmark{grid-column:1!important;grid-row:1!important;padding:.6rem .5rem .6rem .75rem!important;margin:0!important;min-width:0!important;border:0!important;background:transparent!important;align-self:center!important}`;
const newIdentity = `/* Club identity: crest, one meta line, one sentence. No second band. */
#g8dialog#g8dialog#g8dialog .g8clubidentitypanel{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;grid-template-rows:auto auto!important;align-items:center!important;column-gap:12px!important;row-gap:2px!important;margin:0 0 10px!important;padding:8px 12px!important;min-height:0!important;border:1px solid var(--gcc-line,#5f635d)!important;border-left:3px solid var(--club-accent,#ed7547)!important;border-radius:9px!important;background:color-mix(in srgb,var(--club-accent,#ed7547) 7%,#171d26)!important;box-shadow:none!important;overflow:hidden!important}
#g8dialog#g8dialog#g8dialog .g8clubidentitypanel .g8clubmark{grid-column:1!important;grid-row:1 / span 2!important;padding:0!important;margin:0!important;min-width:0!important;border:0!important;background:transparent!important;align-self:center!important}`;
if (!content.includes(oldIdentity)) { console.error('PATCH FAILED - club identity'); process.exit(1); }
content = content.replace(oldIdentity, newIdentity);
content = content.replace(
  '#g8dialog#g8dialog#g8dialog .g8clubmetastrip{grid-column:2!important;grid-row:1!important;display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:.25rem .75rem!important;margin:0!important;padding:.65rem .75rem .65rem .3rem!important;background:transparent!important;border:0!important;min-width:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span{display:inline-block!important;padding:0!important;border:0!important;min-width:0!important;background:none!important;color:var(--gcc-text,#eef5fa)!important;font-size:.86rem!important;font-weight:700!important;line-height:1.35!important;letter-spacing:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span+span{border-left:1px solid var(--gcc-line,#5f635d)!important;padding-left:.75rem!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span+span::before{content:none!important}\n#g8dialog#g8dialog#g8dialog .g8clubidentitytext{grid-column:1/-1!important;grid-row:2!important;margin:0!important;padding:.62rem .82rem!important;border-top:1px solid var(--gcc-line,#5f635d)!important;background:transparent!important;color:var(--gcc-muted,#a5b7c3)!important;font-size:.9rem!important;line-height:1.4!important;max-width:none!important}',
  '#g8dialog#g8dialog#g8dialog .g8clubmetastrip{grid-column:2!important;grid-row:1!important;display:flex!important;align-items:center!important;flex-wrap:wrap!important;gap:0 .35rem!important;margin:0!important;padding:0!important;background:transparent!important;border:0!important;min-width:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span{display:inline!important;padding:0!important;border:0!important;min-width:0!important;background:none!important;color:var(--gcc-muted,#a5b7c3)!important;font-size:12px!important;font-weight:700!important;line-height:1.3!important;letter-spacing:.04em!important;text-transform:uppercase!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span+span{border:0!important;padding:0!important}\n#g8dialog#g8dialog#g8dialog .g8clubmetastrip>span+span::before{content:"·"!important;margin:0 .35rem 0 0!important;color:var(--gcc-muted,#a5b7c3)!important}\n#g8dialog#g8dialog#g8dialog .g8clubidentitytext{grid-column:2!important;grid-row:2!important;margin:0!important;padding:0!important;border:0!important;background:transparent!important;color:var(--gcc-text,#eef5fa)!important;font-size:15px!important;line-height:1.35!important;max-width:none!important}'
);
content = content.replace(
  "return `<section class=\"g8gccrecord\"><h3>${X.icon('cricket-ball')}GCC record</h3>${record?`<span class=\"g8recordyear\">${record.year} season</span><div class=\"g8recordstats\">${[['Matches',record.stats.matches],['Runs',record.stats.runs],['Wickets',record.stats.wickets]].map(([label,n])=>`<div><strong>${Number(n||0)}</strong><span>${label}</span></div>`).join('')}</div>`:'<p class=\"g8recordempty\">No GCC appearances recorded.</p>'}</section>`;",
  "return record?`<section class=\"g8gccrecord\"><h3>${X.icon('cricket-ball')}GCC record</h3><span class=\"g8recordyear\">${record.year} season</span><div class=\"g8recordstats\">${[['Matches',record.stats.matches],['Runs',record.stats.runs],['Wickets',record.stats.wickets]].map(([label,n])=>`<div><strong>${Number(n||0)}</strong><span>${label}</span></div>`).join('')}</div></section>`:'';"
);
content = content.replace(
  "if(!latest)return `<section class=\"g8gccrecord\"><h3>${X.icon('cricket-ball')}GCC record</h3><p class=\"g8recordempty\">No GCC appearances recorded.</p></section>`;",
  "if(!latest)return '';"
);
content = content.replace(
  '.g8gccrecord{background:#f1f5ff;color:#1e2742;border:1px solid #f1f5ff;border-radius:8px;padding:.9rem;margin:.8rem 0}',
  '.g8gccrecord{background:transparent;color:inherit;border:0;border-top:1px solid var(--gcc-line,#5f635d);border-radius:0;padding:.75rem 0 0;margin:.8rem 0 0}'
);
patchOnce('one season one record',
  '<span class="g8recordyear">${latest.year} season${latest.year!==s.year?\' · most recent\':\'\'}</span>${tiles([[\'Matches\',st.matches||0],[\'Runs\',st.runs||0],[\'Wickets\',st.wickets||0]])}<span class="g8recordyear gccuiCareerLabel">GCC career · ${span}</span>${tiles([[\'Matches\',t.matches],[\'Runs\',t.runs],[\'Wickets\',t.wickets]])}',
  '<span class="g8recordyear">${latest.year} season${latest.year!==s.year?\' · most recent\':\'\'}</span>${tiles([[\'Matches\',st.matches||0],[\'Runs\',st.runs||0],[\'Wickets\',st.wickets||0]])}${years.length<2?\'\':`<span class="g8recordyear gccuiCareerLabel">GCC career · ${span}</span>${tiles([[\'Matches\',t.matches],[\'Runs\',t.runs],[\'Wickets\',t.wickets]])}`}'
);
const oldOutlook = `#g8dialog[data-prompt="player"] .gccuiProfileOverview .g8scoutoutlook{
  align-self:stretch;
  background:linear-gradient(145deg,rgba(20,48,63,.72),rgba(10,27,40,.72))!important;
  border:1px solid var(--gcc-line)!important;
  border-top:2px solid var(--gcc-accent,#67d9e6)!important;
  border-radius:8px!important;
  padding:14px 16px!important;
  min-height:100%;
  box-sizing:border-box;
}`;
const newOutlook = `#g8dialog[data-prompt="player"] .gccuiProfileOverview .g8scoutoutlook{
  align-self:start;
  background:transparent!important;
  border:0!important;
  border-radius:0!important;
  padding:0!important;
  min-height:0!important;
  box-sizing:border-box;
}`;
if (!content.includes(oldOutlook)) { console.error('PATCH FAILED - outlook'); process.exit(1); }
content = content.replace(oldOutlook, newOutlook);
content = content.replace(
`#g8dialog[data-prompt="player"] .gccuiProfileOverview .g8scoutoutlook>h3{
  margin:0 0 10px!important;
  color:var(--gcc-accent,#67d9e6)!important;
  font-size:12px!important;
  letter-spacing:.12em!important;
  text-transform:uppercase!important;
}`,
`#g8dialog[data-prompt="player"] .gccuiProfileOverview .g8scoutoutlook>h3{
  margin:2px 0 0!important;
  color:var(--gcc-text,#eef5fa)!important;
  font-size:16px!important;
  letter-spacing:0!important;
  text-transform:none!important;
  line-height:1.3!important;
}`
);



const copyFixes = [
  ["`A regular ${R.bowlingStyle(p)==='SPIN'?'spin':'pace'} bowling option.`", "`${R.bowlingStyle(p)==='SPIN'?'Spin bowler.':'Seam bowler.'}`"],
  ["type==='Batting specialist'?null:type.replace(' bowler','')+' option'", "type==='Batting specialist'?null:'Bowls '+type.replace(' bowler','').toLowerCase()"],
  ["'Emergency bowling option'", "'Not a frontline bowler'"],
  ["Counts show options, not targets. Players can cover several roles.", "A player can count in more than one role."],
  ["Best available XI from your squad", "Best XI from this squad"],
  ["`Projection from ${available} player${available===1?'':'s'}`", "`From ${available} player${available===1?'':'s'} so far`"],
  ["Use the grip with a specialist spinner and accurate middle-overs bowling.", "Use the grip with your spinner, and bowl accurately through the middle overs."],
  ["Scout the batting and bowling options before making changes.", "Scout batters and bowlers before you change the squad."],
  ["Your squad needs a recognised keeper and enough bowling options.", "Your squad needs a keeper and enough bowlers."],
  ["Keep batting and bowling options across the phases, with variation and flexibility rather than one narrow plan.", "Keep batters and bowlers for every phase, with variation rather than one narrow plan."],
];
for (const [from, to] of copyFixes) {
  if (!content.includes(from)) { console.error('PATCH FAILED - copy: ' + from.slice(0, 60)); process.exit(1); }
  content = content.replace(from, to);
}
function patchOnce(label, from, to) {
  if (!content.includes(from)) { console.error('PATCH FAILED - ' + label); process.exit(1); }
  content = content.replace(from, to);
}
patchOnce('commitment',
  'const X=window.GCC8,{G,ui,esc,btn,badge,R}=X,s=G.state;',
  "const X=window.GCC8,{G,ui,esc,btn,badge,R}=X,s=G.state;\n X.nextCommitment=()=>{try{const fx=G.nextUserFixture();if(!fx||!s.userClub)return '';const problem=X.read?.xiProblem?.()||'';if(problem){const out=/^(.*) is out\\./.exec(problem);if(out)return out[1]+' is out.';if(/wicketkeeper/i.test(problem))return 'No keeper is named.';if(/duplicate/i.test(problem))return 'The XI lists the same player twice.';if(/no longer on the list/i.test(problem))return 'A selected player has left the squad.';return 'The XI is short.';}const person=X.selectionLine?.()||'';if(person)return person;const opp=fx.home.abbr===s.userClub.abbr?fx.away:fx.home;const ground=G.matchGroundForFixture(fx);const place=ground?.ground||fx.home.ground||'the next ground';const spin=Number(ground?.conditions?.spin)||0,pace=Number(ground?.conditions?.pace)||0;if(spin>=3&&spin>pace)return 'The pitch at '+place+' should help the spinners.';if(pace>=3&&pace>spin)return 'The pitch at '+place+' should help the seamers.';return opp.name+' are next, at '+place+'.';}catch(e){return ''}};"
);
patchOnce('result path',
  "X.views.result=()=>{const html=result(),r=ui.result,regular=s.results.includes(r),next=regular?G.nextUserFixture():null,back=btn(regular?(next?'Next match':'League wrap-up'):'Back to finals',regular?'matchday':'finalsReturn',[],'g8primary')",
  "X.views.result=()=>{const html=result(),r=ui.result,regular=s.results.includes(r),next=regular?G.nextUserFixture():null,openQ=regular&&next?(X.nextCommitment()||''):'',back=openQ?btn('Name the side','nameSide',[],'g8primary'):btn(regular?(next?'Next match':'League wrap-up'):'Back to finals',regular?'matchday':'finalsReturn',[],'g8primary')"
);
patchOnce('strip old result button',
  "body=body.replace(book,'').replace(back,'');",
  "const legacyBack=btn(regular?(next?'Next match':'League wrap-up'):'Back to finals',regular?'matchday':'finalsReturn',[],'g8primary');body=body.replace(book,'').replace(legacyBack,'').replace(back,'');"
);
patchOnce('xi question',
  "X.views.team=()=>{\n  const roster=X.roster()",
  "X.views.team=()=>{\n  const openQ=ui.teamReturn==='finals'?'':(X.nextCommitment()||''),roster=X.roster()"
);
patchOnce('xi header',
  "<div class=\"gccuiSelectionHeader\">${title(`${s.year} · ${s.userClub.name}`,'Name your XI','','stumps')}<section class=\"gccuiSelectionStatus\"",
  "<div class=\"gccuiSelectionHeader\">${title(`${s.year} · ${s.userClub.name}`,'Name your XI','','stumps')}${openQ?`<p class=\"gccuiOpenQuestion\" role=\"status\">${esc(openQ)}</p>`:''}<section class=\"gccuiSelectionStatus\""
);
patchOnce('selection line',
  "journal=()=>E.clean(s.dynasty?.v8Stories,identify());",
  "journal=()=>E.clean(s.dynasty?.v8Stories,identify());\n X.selectionLine=()=>{try{const events=journal().events.filter(x=>x.year===s.year&&x.club===own()),e=events.at(-1);if(!e?.arc?.incumbent?.name||!e?.arc?.challenger?.name||events.filter(x=>x.arcId===e.arcId).length>=3)return '';return e.arc.incumbent.name+' or '+e.arc.challenger.name+'.';}catch(err){return ''}};\n X.matchDeed=r=>{try{if(!r)return '';const e=journal().events.find(x=>x.year===s.year&&x.round===r.round&&x.club===own());if(!e?.arc)return '';const who=e.selection==='challenger'?e.arc.challenger:e.arc.incumbent;if(!who?.name)return '';const b=rows(r).find(x=>x.id===who.id);if(!b||b.dnb)return who.name+' did not bat.';const notOut=!b.dismissal||b.dismissal==='not out';return who.name+' made '+b.runs+(notOut?' not out':'')+' off '+b.balls+'.';}catch(err){return ''}};"
);
patchOnce('one result question',
  "const decision=consequences;",
  "const decision=openQ?'':consequences;"
);
patchOnce('match hold',
  "X.matchDelay=(m,r)=>{if(m?.presentationVersion!==3)return [1500,750,375][m?.speedIndex||0];const next=X.deliveryFrames(r)[X.matchProgress(m)];return [700,350,175,88][m.speedIndex||0]*(next?.kind==='notice'?1.8:1);};",
  "X.matchDelay=(m,r)=>{if(m?.presentationVersion!==3)return [1500,750,375][m?.speedIndex||0];const next=X.deliveryFrames(r)[X.matchProgress(m)],base=[700,350,175,88][m.speedIndex||0];let weight=1;if(next?.kind==='notice')weight=1.8;else if(next?.event){const e=next.event,ballsLeft=next.target==null?null:Math.max(0,120-(Number(e.balls)||0)),runsLeft=next.target==null?null:Math.max(0,next.target-(Number(e.total)||0)),close=ballsLeft!=null&&runsLeft!=null&&ballsLeft<=12&&runsLeft<=18,death=e.phase==='death'||Number(e.over)>=16,boundary=Number(e.runs)>=4;if(e.wicket&&(close||death))weight=2.6;else if(e.wicket)weight=2.1;else if(close&&boundary)weight=2.4;else if(close)weight=1.7;else if(death&&boundary)weight=1.6;}return Math.round(base*weight);};"
);
patchOnce('name the side',
  "bind('matchday',['result'],()=>{ui.seasonTab='matchday';G.go('season');setView('season');});",
  "bind('matchday',['result'],()=>{ui.seasonTab='matchday';G.go('season');setView('season');});\n bind('nameSide',['result'],()=>{ui.teamPane='xi';ui.teamReturn='season';setView('team');});"
);
patchOnce('final list row',
  "const rosterList=()=>`<ol class=\"g8roster\">${roster().map(p=>`<li><div><b>${esc(p.name)} <span class=\"g8rowrating\" aria-label=\"Current player rating ${p.overall}\">${p.overall}</span></b><small>${esc(X.roleLine(p))} · ${esc(p.country)}</small></div>${btn('Scout','inspect',[p.id],'g8small')}</li>`).join('')}</ol>`;",
  "const rosterList=()=>{const cutting=s.dynasty?.offseason?.phase==='cuts'&&roster().length>15;return `<ol class=\"g8roster\">${roster().map(p=>`<li><div><b>${esc(p.name)} <span class=\"g8rowrating\" aria-label=\"Current player rating ${p.overall}\">${p.overall}</span></b><small>${esc(X.roleLine(p))}</small></div>${cutting?btn('Release','finalCut',[p.id],'g8small').replace('type=\"button\"',`type=\"button\" aria-label=\"Release ${esc(p.name)}\"`):btn('Scout','inspect',[p.id],'g8small')}</li>`).join('')}</ol>`};"
);
patchOnce('release on the row',
  "${roster().length>15?roster().map(p=>btn(`Release ${p.name}`,'finalCut',[p.id],'g8danger')).join(''):''}",
  ""
);
patchOnce('squad row role',
  "<small>${p.birthYear?'Age '+(s.year-p.birthYear)+' · ':''}${esc(X.roleLine(p))}</small>${X.managementTag(p)}",
  "<small>${esc(X.roleLine(p))}</small>${X.managementTag(p)}"
);
{
  const start = content.indexOf('X.storyLive=()=>');
  const end = content.indexOf('};', start);
  if (start < 0 || end < 0 || end - start > 1200) { console.error('PATCH FAILED - story live'); process.exit(1); }
  const repl = [
    "X.thisSelection=()=>{try{const r=X.ui?.result;if(!r||!s.results.includes(r))return '';const e=journal().events.find(e=>e.year===s.year&&e.round===r.round&&e.club===own());if(!e?.arc)return '';if(e.selection==='backed'&&e.arc.incumbent?.name)return 'You kept '+e.arc.incumbent.name+'.';if(e.selection==='challenger'&&e.arc.challenger?.name)return e.arc.challenger.name+' has the chance.';if(e.arc.incumbent?.name&&e.arc.challenger?.name)return e.arc.incumbent.name+' or '+e.arc.challenger.name+'.';return '';}catch(err){return ''}};",
    " X.storyLive=()=>{const line=X.thisSelection();return line?'<p class=\"gccuiOpenQuestion\" role=\"status\">'+esc(line)+'</p>':'';};",
  ].join('\n');
  content = content.slice(0, start) + repl + content.slice(end + 2);
}
patchOnce('record selection',
  'const managementContext=X.managementBefore();closeDialog();',
  'const managementContext=X.managementBefore(),storyContext=X.storyBefore?.()||null;closeDialog();'
);
patchOnce('save selection',
  'X.managementAfter(managementContext,ui.result);beginMatch(ui.result);',
  'X.managementAfter(managementContext,ui.result);try{X.storyAfter?.(storyContext,ui.result);}catch(err){}beginMatch(ui.result);'
);
patchOnce('toss sentence',
  'const r=ui.result;return `<div class="gccui gccuiPreMatch">',
  'const r=ui.result,call=X.thisSelection?.()||\'\';return `<div class="gccui gccuiPreMatch">'
);
patchOnce('toss line',
  '<h2>${esc(X.battingOrderNote(r))}</h2><footer',
  '<h2>${esc(X.battingOrderNote(r))}</h2>${call?`<p class="gccuiOpenQuestion" role="status">${esc(call)}</p>`:\'\'}<footer'
);
patchOnce('live toss once',
  '<p class="gccuiLiveOrder">${esc(X.battingOrderNote(r))}</p>',
  ''
);
for (const [label, from, to] of [["draw export", "    playNextRound,\n    openMatchdayPreview,", "    playNextRound,\n    drawToss,\n    openMatchdayPreview,"], ["note field", "chose to ${r.toss.decision}.", "chose to ${r.toss.decision==='bat'?'bat':'field'}."], ["play next toss", "function playNextRound(fromAuto = false, scheduleNext = true, captaincy = null) {", "function playNextRound(fromAuto = false, scheduleNext = true, captaincy = null, tossPlan = null) {"], ["user sim toss", "const userRes = simulateMatch(fx.home, fx.away, fx.round, captaincy);", "const userRes = simulateMatch(fx.home, fx.away, fx.round, captaincy, tossPlan);"], ["finals fn", "function simulateFinals() {", "function simulateFinals(tossPlan) {"], ["semis plan", "f.semis=simulateFinalsRound([[top[0],top[3]],[top[1],top[2]]],15);", "f.semis=simulateFinalsRound([[top[0],top[3]],[top[1],top[2]]],15,tossPlan);"], ["gf plan", "[f.gf]=simulateFinalsRound([[f.gfPair.home,f.gfPair.away]],16);", "[f.gf]=simulateFinalsRound([[f.gfPair.home,f.gfPair.away]],16,tossPlan);"], ["innings order", "  function simulateInningsPair(home, away, round=Math.max(1,(state.round||0)+1), captaincy=null) {\n    // Home/away is a venue concept, not a batting-order rule. Randomising who bats\n    // first retains a real chase/defence split. The same draw records the toss.\n    const matchGround=effectiveMatchGround(home,round,state.year||2008);\n    const tossDraw = rng();\n    const awayFirst = tossDraw < .5;\n    const firstClub = awayFirst ? away : home;\n    const secondClub = awayFirst ? home : away;\n    const tossWinner = Math.floor(tossDraw * 4) % 2 === 0 ? home : away;\n    const toss = {winner:tossWinner.abbr,decision:tossWinner.abbr===firstClub.abbr?'bat':'bowl'};\n", "  function drawToss(home, away){\n    const tossDraw=rng();\n    return (Math.floor(tossDraw*4)%2===0?home:away).abbr;\n  }\n  function simulateInningsPair(home, away, round=Math.max(1,(state.round||0)+1), captaincy=null, tossPlan=null) {\n    // The innings order follows the toss. A passed plan is a choice already made.\n    const matchGround=effectiveMatchGround(home,round,state.year||2008);\n    let firstClub,secondClub,toss;\n    if(tossPlan&&(tossPlan.winner===home.abbr||tossPlan.winner===away.abbr)&&['bat','bowl'].includes(tossPlan.decision)){\n      const tossWinner=tossPlan.winner===home.abbr?home:away,other=tossWinner===home?away:home;\n      firstClub=tossPlan.decision==='bat'?tossWinner:other;\n      secondClub=firstClub===home?away:home;\n      toss={winner:tossWinner.abbr,decision:tossPlan.decision};\n    }else{\n      const tossDraw=rng();\n      const awayFirst=tossDraw<.5;\n      firstClub=awayFirst?away:home;\n      secondClub=awayFirst?home:away;\n      const tossWinner=Math.floor(tossDraw*4)%2===0?home:away;\n      toss={winner:tossWinner.abbr,decision:tossWinner.abbr===firstClub.abbr?'bat':'bowl'};\n    }\n"], ["sim match", "function simulateMatch(home, away, round=Math.max(1,(state.round||0)+1), captaincy=null) {\n    const pair=simulateInningsPair(home,away,round,captaincy);", "function simulateMatch(home, away, round=Math.max(1,(state.round||0)+1), captaincy=null, tossPlan=null) {\n    const pair=simulateInningsPair(home,away,round,captaincy,tossPlan);"], ["knockout", "function simulateKnockout(home, away, weatherRound=15) {\n    const pair=simulateInningsPair(home,away,weatherRound);", "function simulateKnockout(home, away, weatherRound=15, tossPlan=null) {\n    const pair=simulateInningsPair(home,away,weatherRound,null,tossPlan);"], ["finals round", "function simulateFinalsRound(pairs,round){return window.GCC8_ENGINE_READ.finalsRound(()=>pairs.map(([home,away])=>simulateKnockout(home,away,round)),round)}", "function simulateFinalsRound(pairs,round,tossPlan){return window.GCC8_ENGINE_READ.finalsRound(()=>pairs.map(([home,away])=>simulateKnockout(home,away,round,tossPlan&&(home.abbr===tossPlan.winner||away.abbr===tossPlan.winner)?tossPlan:null)),round)}"], ["play with toss", "function playRound(round,captaincy=null){assert(!read.xiProblem(),read.xiProblem());const managementContext=X.managementBefore(),storyContext=X.storyBefore?.()||null;closeDialog();G.playNextRound(false,true,Object.fromEntries(['powerplay','middle','death'].map(k=>[k,['attack','control','matchup'].includes(captaincy?.[k])?captaincy[k]:'matchup'])));assert(s.round===round,'The match could not be played.');ui.result=s.results.at(-1);X.managementAfter(managementContext,ui.result);try{X.storyAfter?.(storyContext,ui.result);}catch(err){}beginMatch(ui.result);}", "function opponentInnings(home,round){const ground=G.matchGroundForFixture({home,away:home,round}),c=ground?.conditions||{};return Number(c.boundary)>=2&&Number(c.boundary)>=Number(c.spin||0)?'bat':'bowl';}\n function pitchLine(home,round){const ground=G.matchGroundForFixture({home,away:home,round}),place=ground?.ground||home?.ground||'This ground',spin=Number(ground?.conditions?.spin)||0,pace=Number(ground?.conditions?.pace)||0;if(spin>=3&&spin>pace)return 'The pitch at '+place+' should help the spinners.';if(pace>=3&&pace>spin)return 'The pitch at '+place+' should help the seamers.';return place+'.';}\n function askToss(home,round){closeDialog();modal('You won the toss',`<p class=\"gccuiOpenQuestion\">${esc(pitchLine(home,round))}</p><div class=\"g8actions\">${btn('Bat','tossBat',[],'g8primary')}${btn('Field','tossField',[],'g8ghost')}</div>`);}\n function playRound(round,captaincy=null,tossDecision=null){assert(!read.xiProblem(),read.xiProblem());const fx=G.nextUserFixture();assert(fx&&round===s.round+1,'The regular season is finished.');const id='league-'+round;let pending=s.pendingToss;if(!pending||pending.id!==id){pending={id,round,kind:'league',winner:G.drawToss(fx.home,fx.away),captaincy};s.pendingToss=pending;save();}else if(captaincy)pending.captaincy=captaincy;if(pending.winner===s.userClub.abbr&&tossDecision!=='bat'&&tossDecision!=='bowl'){askToss(fx.home,round);return;}const decision=pending.winner===s.userClub.abbr?tossDecision:opponentInnings(fx.home,round);const plan=Object.fromEntries(['powerplay','middle','death'].map(k=>[k,['attack','control','matchup'].includes(pending.captaincy?.[k])?pending.captaincy[k]:'matchup']));const managementContext=X.managementBefore(),storyContext=X.storyBefore?.()||null;closeDialog();G.playNextRound(false,true,plan,{winner:pending.winner,decision});assert(s.round===round,'The match could not be played.');s.pendingToss=null;ui.result=s.results.at(-1);X.managementAfter(managementContext,ui.result);try{X.storyAfter?.(storyContext,ui.result);}catch(err){}beginMatch(ui.result);}\n"], ["finals choice", "bind('simulateFinals',['finals'],()=>{assert(['ready','gf-ready'].includes(s.finals?.stage),'The next finals match is not ready.');const stageBefore=s.finals.stage,managementContext=X.managementBefore();G.simulateFinals();assert(s.finals.stage!==stageBefore,'Review your XI before the finals match.');const r=s.finals.stage==='semis'?s.finals.semis.find(r=>[r.home.abbr,r.away.abbr].includes(own()))||s.finals.semis[0]:s.finals.gf;X.managementAfter(managementContext,r);beginMatch(r,'finals');});", "function playFinal(){assert(['ready','gf-ready'].includes(s.finals?.stage),'The next finals match is not ready.');const f=s.finals,pairs=f.stage==='ready'?[[f.top[0],f.top[3]],[f.top[1],f.top[2]]]:[[f.gfPair.home,f.gfPair.away]],pair=pairs.find(p=>p.some(c=>c.abbr===s.userClub.abbr));const id=f.stage==='ready'?'semi':'final';let pending=s.pendingToss;if(pair&&(!pending||pending.id!==id)){pending={id,kind:'final',winner:G.drawToss(pair[0],pair[1])};s.pendingToss=pending;save();}if(pair&&pending.winner===s.userClub.abbr&&!ui.tossDecision){askToss(pair[0],f.stage==='ready'?15:16);return;}const decision=pair&&pending.winner===s.userClub.abbr?ui.tossDecision:pair?opponentInnings(pair[0],f.stage==='ready'?15:16):null;ui.tossDecision=null;const stageBefore=f.stage,managementContext=X.managementBefore();G.simulateFinals(decision?{winner:pending.winner,decision}:null);assert(s.finals.stage!==stageBefore,'Review your XI before the finals match.');s.pendingToss=null;const r=s.finals.stage==='semis'?s.finals.semis.find(r=>[r.home.abbr,r.away.abbr].includes(own()))||s.finals.semis[0]:s.finals.gf;X.managementAfter(managementContext,r);beginMatch(r,'finals');}\n bind('simulateFinals',['finals'],()=>playFinal());\n"], ["toss buttons", " bind('playMatch'", " bind('tossBat',['season','finals'],()=>finishToss('bat'));\n bind('tossField',['season','finals'],()=>finishToss('bowl'));\n function finishToss(decision){const pending=s.pendingToss;assert(pending&&pending.winner===s.userClub.abbr,'The toss is not yours.');if(pending.kind==='final'){ui.tossDecision=decision;playFinal();}else playRound(pending.round,pending.captaincy,decision);}\n bind('playMatch'"], ["captaincy header", "<header><span class=\"g8eyebrow\">CAPTAINCY BOARD</span><h3 id=\"gccCaptaincyHeading\">Set the three-phase plan</h3><p>Each call is used when your XI bats and bowls. The plan changes the phase ledger, wicket pressure and bowling choices.</p></header>", "<header><span class=\"g8eyebrow\">CAPTAINCY</span><h3 id=\"gccCaptaincyHeading\">Set the three phases</h3></header>"], ["captaincy hint", "<p class=\"gccuiCaptaincyHint\">Matchups is the balanced default. Attack raises wicket pressure but can leak runs; Control protects the rate but may let partnerships grow.</p>", ""]]) {
  if (!content.includes(from)) { console.error('PATCH FAILED - ' + label); process.exit(1); }
  content = content.replace(from, to);
}
if (!content.includes('id="gcc-standard"')) {
  content = content.replace('</body></html>', `<style id="gcc-standard">
#g8app .g8board .g8player,#g8app .g8contract .g8player,#g8app .g8recruitcard,#g8app .g8draftplayer{min-height:0!important;height:auto!important}
#g8app .g8playerhead{min-height:0!important}
#g8app :is(.gccuiRating,.g8rowrating,.g8table td,.g8table th,.g8analysisrow>strong,.g8teamrating strong),
#g8dialog :is(.gccuiRating,.g8rowrating,.g8table td,.g8table th,.g8analysisrow>strong,.g8teamrating strong){font-variant-numeric:tabular-nums}
#g8app .g8conditionbrief,#g8app .g8selectionground p{margin:2px 0 0!important;max-width:68ch;font-size:14px!important;line-height:1.45!important;color:var(--gcc-muted,#a9b7c0)!important}
#g8app .gccuiCompanionBody>*{margin:10px!important;max-width:calc(100% - 20px)!important}
#g8app .gccui .gccuiClubHead{padding:12px 14px!important;gap:10px!important}
#g8app .gccui .gccuiClubHead h2{font-size:18px!important}
#g8app .gccui .gccuiClubHead p{margin-top:2px!important}
#g8app .gccuiRoleCoverage>header{margin:0 0 8px!important;padding:0!important;border:0!important}
#g8app .gccuiRoleCoverage h3{font-size:12px!important;letter-spacing:.08em!important;text-transform:uppercase!important;font-weight:800!important;color:var(--gcc-muted)!important}
#g8app .gccuiPlayers .gccuiPlayer:hover,#g8app .gccuiPickedPlayer:hover,#g8app .g8squadmember:hover{transform:none!important;box-shadow:none!important}
#g8app .g8managerow,#g8app .gccuiPickedPlayer,#g8app .gccuiBenchRow{min-height:0!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground{display:flex!important;align-items:center!important;justify-content:flex-start!important;min-height:0!important;height:auto!important;margin:2px 0 0!important;padding:0!important;background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;text-align:left!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground>div{display:flex!important;align-items:center!important;justify-content:flex-start!important;width:auto!important;gap:8px!important;margin:0!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground .g8icon{display:block!important;width:16px!important;height:16px!important;flex:0 0 16px!important;margin:0!important;color:var(--gcc-muted)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground strong{text-align:left!important;font-size:14px!important;font-weight:600!important;line-height:1.2!important}
#g8stage#g8stage#g8stage .g8invitationgrid .gccuiClubMeta{display:none!important}
#g8stage#g8stage#g8stage .g8invitationgrid .g8clubbody h3{min-height:0!important}
#g8app#g8app#g8app .gccuiPlayers .gccuiPlayer{grid-template-columns:minmax(0,1fr) auto!important;min-height:0!important}
#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerSkills,#g8app#g8app#g8app .gccuiPlayers .gccuiPlayerBio{display:none!important}
#g8dialog#g8dialog#g8dialog .g8clubidentitypanel{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:8px 10px!important;margin:0 0 8px!important;padding:0!important;min-height:0!important;border:0!important;background:transparent!important;box-shadow:none!important}
#g8dialog#g8dialog#g8dialog .g8clubidentitytext{flex:1 0 100%!important;margin:0!important;font-size:14px!important;line-height:1.4!important}
#g8app .gccuiResultTop{flex-wrap:wrap}
#g8app .gccuiOpenQuestion{flex:1 0 100%;margin:8px 0 0;font-size:16px;line-height:24px;font-weight:600;color:var(--gcc-text,#eef5fa)}
#g8app .gccuiDeed{margin:0 0 4px;font-size:16px;line-height:1.4;font-weight:600}
#g8app .gccuiSelectionHeader>.gccuiOpenQuestion{display:block;grid-column:1/-1;margin:0}
#g8app .g8managescoutcue{display:none!important}
#g8app .g8roster li{align-items:center;padding:8px 0}
#g8app .gccuiCoinStage{display:none!important}
#g8stage[data-view="matchReveal"]>.gccuiOpenQuestion{margin:16px 16px 0}

#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubbody{display:flex!important;flex-direction:column!important;align-items:center!important;text-align:center!important;min-height:0!important}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubbody h3{min-height:0!important;font-size:15px!important;line-height:1.3!important;margin:0!important}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clublocation{min-height:0!important;font-size:12px!important;line-height:1.3!important;color:var(--gcc-muted)!important;margin:2px 0 0!important}
#g8app :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction{margin-top:.65rem!important}

#g8app .gccuiPlayers .gccuiPlayer::before{display:none!important}
#g8app .gccuiPlayers .gccuiPlayer{border-top-color:var(--role-edge)!important}

#g8dialog .g8analysissection{background:rgba(255,255,255,.035)!important;border:1px solid var(--gcc-line)!important;border-radius:10px!important}
#g8dialog .g8scoutability{background:rgba(255,255,255,.035)!important;border:1px solid var(--gcc-line)!important;border-radius:10px!important}
#g8dialog .g8scoutability>*{border-radius:8px!important}

#g8dialog[data-prompt="player"] .gccuiProfileOverview .g8scoutoutlook{font-size:15px!important;line-height:1.5!important;padding:8px 0 0!important;max-width:60ch!important}
#g8dialog[data-prompt="player"] .g8skillgrid{display:grid!important;grid-template-columns:repeat(3,1fr)!important;gap:8px!important}

.g8analysistiles{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))!important;gap:12px!important}
.g8analysissection{padding:12px!important}
.g8analysisrow{display:flex!important;justify-content:space-between!important;align-items:center!important;padding:6px 0!important;border-bottom:1px solid var(--gcc-line)!important}
.g8analysisrow:last-child{border-bottom:0!important}
.g8analysisrow>strong{font-size:13px!important}
.g8roleboardhead{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;margin:8px 0 12px!important;padding:0!important;border:0!important}
.g8roleboardhead>div{display:flex!important;align-items:center!important;gap:8px!important}

.xi-essentials{margin-top:0!important;padding-top:0!important}
.xi-essentials>*:first-child{margin-top:0!important}

.gccuiSelectionHeader{display:grid!important;grid-template-columns:1fr auto!important;align-items:end!important;gap:12px!important}
.gccuiSelectionHeader>h2{margin:0!important}
.team-command-bar{display:flex!important;align-items:center!important;gap:8px!important;flex-wrap:wrap!important}

.gccuiLiveOrder{margin-top:12px!important}
.gccuiLiveBalls{margin-top:8px!important}

/* Size each row to its own cards. The sealed reserve uses the same card
   geometry, so revealing a club does not resize the row. */
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser){grid-auto-rows:auto!important}
#g8stage#g8stage#g8stage .g8invitationgrid .g8revealreserve{height:100%}
#g8stage#g8stage#g8stage .g8invitationgrid .g8revealreserve>.g8franchise{height:100%!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) :is(.g8club,.g8sealed){min-height:0!important;height:auto!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8franchise{display:flex!important;flex-direction:column!important;align-items:stretch!important;min-height:0!important;padding:0!important;gap:0!important;border:1px solid color-mix(in srgb,var(--accent) 32%,var(--gcc-line))!important;border-radius:14px!important;overflow:hidden!important;background:linear-gradient(180deg,var(--gcc-raised),var(--gcc-panel))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 18px 36px -22px rgba(0,0,0,.9)!important;transform:none!important;transition:border-color .2s var(--vx-ease),box-shadow .2s var(--vx-ease)!important}
#g8stage#g8stage#g8stage .g8clubchooser .g8franchise:hover{border-color:color-mix(in srgb,var(--accent) 65%,var(--gcc-line))!important}
#g8stage#g8stage#g8stage .g8clubchooser .g8franchise.selected{border-color:var(--accent)!important;box-shadow:0 0 0 1px var(--accent),0 18px 36px -22px rgba(0,0,0,.9)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcover{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;min-height:96px!important;height:auto!important;padding:14px 16px!important;margin:0!important;border:0!important;border-bottom:2px solid color-mix(in srgb,var(--club-secondary) 70%,var(--accent))!important;overflow:hidden!important;position:relative!important;color:var(--club-ink)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8badge{width:60px!important;height:68px!important;min-width:0!important;min-height:0!important;padding:0!important;box-sizing:border-box!important;font-size:1.05rem!important;border-radius:8px 8px 20px 20px!important;box-shadow:0 8px 16px -8px rgba(0,0,0,.7)!important;flex:0 0 auto!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubbody{flex:1 1 auto!important;display:flex!important;flex-direction:column!important;align-items:center!important;text-align:center!important;gap:6px!important;width:auto!important;min-height:0!important;padding:16px 16px 16px!important;background:linear-gradient(180deg,color-mix(in srgb,var(--accent) 13%,transparent),transparent 62%)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clublocation{margin:0!important;min-height:0!important;font-family:var(--vx-body)!important;font-size:10.5px!important;font-weight:700!important;line-height:1.2!important;letter-spacing:.18em!important;text-transform:uppercase!important;color:var(--gcc-muted)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubbody h3{margin:0!important;min-height:0!important;font-family:var(--vx-display)!important;font-size:22px!important;font-weight:800!important;line-height:1.08!important;letter-spacing:.03em!important;text-transform:uppercase!important;text-wrap:balance;color:var(--gcc-text)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .gccuiClubMeta{display:none!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground{display:inline-flex!important;align-self:center!important;align-items:center!important;justify-content:center!important;width:auto!important;max-width:100%!important;min-height:0!important;height:auto!important;margin:4px 0 0!important;padding:5px 12px!important;border:1px solid rgba(255,255,255,.08)!important;border-radius:999px!important;background:rgba(255,255,255,.04)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground>div{display:flex!important;align-items:center!important;justify-content:center!important;gap:7px!important;width:auto!important;min-width:0!important;margin:0!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground .g8icon{width:14px!important;height:14px!important;flex:0 0 14px!important;color:color-mix(in srgb,var(--accent) 55%,var(--gcc-text))!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubground strong{font-size:13px!important;font-weight:600!important;line-height:1.25!important;text-align:center!important;color:var(--gcc-text)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction{display:flex!important;justify-content:center!important;width:100%!important;margin:auto 0 0!important;padding:12px 0 0!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) :is(.g8clubcardaction .g8button,.g8clubcommit){display:flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;width:100%!important;min-height:44px!important;margin:0!important;padding:0 12px!important;border-radius:10px!important;font-family:var(--vx-display)!important;font-size:15px!important;font-weight:700!important;letter-spacing:.1em!important;text-transform:uppercase!important;color:var(--gcc-text)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button{border:1px solid color-mix(in srgb,var(--accent) 45%,var(--gcc-line))!important;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.02))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.08)!important;transform:none!important;transition:background .18s var(--vx-ease),border-color .18s var(--vx-ease)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button:hover{border-color:color-mix(in srgb,var(--accent) 80%,transparent)!important;background:color-mix(in srgb,var(--accent) 24%,transparent)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button:focus-visible{outline:2px solid var(--vx-signal)!important;outline-offset:-4px!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcommit{border:1px solid rgba(255,255,255,.08)!important;background:rgba(255,255,255,.03)!important;font-size:14px!important;letter-spacing:.14em!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) :is(.g8clubcardaction .g8button,.g8clubcommit) .g8icon{width:16px!important;height:16px!important;flex:0 0 16px!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcommit .g8icon{color:var(--gcc-accent)!important}
#g8stage#g8stage#g8stage .g8invitationgrid .g8sealedlabel{border:1px dashed var(--gcc-line)!important;border-radius:14px!important;background:linear-gradient(180deg,var(--gcc-raised),var(--gcc-panel))!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction{position:static!important;inset:auto!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button{min-width:0!important;height:auto!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button>span{display:inline!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button>.g8icon{display:block!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubticket{display:flex!important;min-width:0!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubentry{white-space:nowrap!important;font-size:clamp(.65rem,1.2vw,.8rem)!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clublocation,#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubwatermark{display:block!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcardaction .g8button::after{content:none!important;display:none!important}
@media (max-width:760px){
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubcover{min-height:84px!important;padding:12px 14px!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8badge{width:52px!important;height:60px!important;font-size:.95rem!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubbody{padding:14px 14px 14px!important}
#g8stage#g8stage#g8stage :is(.g8invitationgrid,.g8clubchooser) .g8clubbody h3{font-size:20px!important}
}
</style>
</body></html>`);
}

// Use the engine's eligibility check both in trade review and on submission.
const tradeReviewChanges = [
  ['const deal=tradeDeal();ui.tradeReview=JSON.parse(JSON.stringify(deal));',
   'const deal=tradeDeal(),problem=read.packageProblem(deal);ui.tradeReview=JSON.parse(JSON.stringify(deal));'],
  ["btn('Confirm and send offer','confirmTrade',[],'g8primary')",
   "btn('Confirm and send offer','confirmTrade',[],'g8primary',Boolean(problem))"],
  ["'The package changed. Review the trade again.');ui.tradeReview=null;",
   "'The package changed. Review the trade again.');const problem=read.packageProblem(deal);assert(!problem,problem);ui.tradeReview=null;"],
];
for (const [before, after] of tradeReviewChanges) {
  if (content.split(before).length !== 2) throw new Error('Trade review build anchor changed: ' + before);
  content = content.replace(before, after);
}

// Give the tail a small survival adjustment from over 16 onward.
const lateWicketHazard = '*(1+Math.max(0,pressure)*0.00),.014,.15)';
if (content.split(lateWicketHazard).length !== 2) throw new Error('Late wicket hazard anchor changed');
content = content.replace(lateWicketHazard, '*(wickets>=8&&over>=16?0.90:1)' + lateWicketHazard);

// Keep the announcement mounted when the delivery card changes.
const liveDeliveryStart = '<div class="gcc-moment gcc-${tone}" data-key="delivery-${n}-${count}" role="status" aria-atomic="true"><span class="g8liveread gcc-sr">';
const liveDeliveryEnd = '</span><strong class="gcc-event';
const liveStart = content.indexOf(liveDeliveryStart);
const liveEnd = content.indexOf(liveDeliveryEnd, liveStart);
if (liveStart < 0 || liveEnd < 0 || content.split(liveDeliveryStart).length !== 2) {
  throw new Error('Live delivery announcement anchor changed');
}
const liveText = content.slice(liveStart + liveDeliveryStart.length, liveEnd);
content = content.slice(0, liveStart)
  + '<div class="gcc-sr" data-key="live-score-status" role="status" aria-atomic="true"><span class="g8liveread">'
  + liveText
  + '</span></div><div class="gcc-moment gcc-${tone}" data-key="delivery-${n}-${count}"><strong class="gcc-event'
  + content.slice(liveEnd + liveDeliveryEnd.length);

// Retain keyboard focus in the Season Book and let its content receive focus for scrolling.
const seasonBookKeyAnchor = " document.addEventListener('keydown',event=>{if(event.key==='Escape'&&hud.querySelector";
if (content.split(seasonBookKeyAnchor).length !== 2) throw new Error('Season Book key anchor changed');
content = content.replace(seasonBookKeyAnchor, ` dialog.addEventListener('keydown', event => {
  if (event.key !== 'Tab' || !dialog.open || ui.modal !== 'archiveSeason') return;
  const body = dialog.querySelector('.g8modalbody');
  const close = dialog.querySelector('.g8dialogclose');
  if (!body || !close) return;
  body.tabIndex = 0;
  event.preventDefault();
  (document.activeElement === body ? close : body).focus();
 });
` + seasonBookKeyAnchor);

const narrowCareerStyles = "<style>\n@media (max-width:390px){\n  #g8app#g8app #g8stage .gccuiCampaignRibbon>div{grid-template-rows:auto minmax(44px,auto) auto;padding:10px 12px}\n  #g8app#g8app #g8stage .gccuiCampaignRibbon>div>span{letter-spacing:.08em}\n  #g8app#g8app#g8app #g8hud .g8careernav .g8navitem{padding-inline:.3rem!important;font-size:.8rem!important;letter-spacing:.03em}\n  #g8app#g8app#g8app .g8careernav .g8navitem:focus-visible{outline-offset:-4px!important}\n}\n</style>";
content = content.replace('</head>', narrowCareerStyles + "<style>\n@media (max-width:360px){\n  #g8app .gccui .gccuiFilters:has(#g8sort){grid-template-columns:minmax(0,1fr)}\n}\n</style>" + '</head>');

patchOnce('result review order',
  "+resultCard(r)+continuation+`<div class=\"g8resulttools\">${btn('Scorebook','resultScorecard',[],'g8ghost')}${r?.ladderAfter?`<span>Ladder position ${r.ladderAfter}</span>`:''}</div>`+X.storyResult(r)+X.matchAwards(r)+X.matchWorm(r)",
  "+resultCard(r)+X.matchWorm(r)+X.matchAwards(r)+continuation+`<div class=\"g8resulttools\">${btn('Scorebook','resultScorecard',[],'g8ghost')}${r?.ladderAfter?`<span>Ladder position ${r.ladderAfter}</span>`:''}</div>`+X.storyResult(r)"
);

content = content.replace('</head>', `<style>
@media(max-width:360px){
  #g8dialog .gcc-batting{table-layout:fixed;width:100%}
  #g8dialog#g8dialog#g8dialog .gcc-scoreinnings .gcc-batting :is(th,td):not(:first-child){width:27px;padding-inline:2px!important}
  #g8dialog#g8dialog#g8dialog .gcc-scoreinnings .gcc-batting :is(th,td):last-child{width:42px}
  #g8dialog .gcc-batting tbody th{overflow-wrap:anywhere}
}
</style></head>`);

patchOnce('XI swap role rating',
  "  const options=roster().filter(p=>!s.xi.includes(p.id));ui.swapSelectedId=id;\n  modal(`Replace ${G.byId(id).name}`,",
  "  const outgoing=G.byId(id),slot=s.battingOrder.indexOf(id)+1,ratings=window.GCC_RATINGS;\n  const keeping=ratings.isKeeper(outgoing),role=keeping?'WK-BAT':outgoing.role;\n  const label=keeping?'Wicketkeeping':role==='BOWL'?'Bowling':role==='AR'?'All-round ability':'Batting';\n  const score=p=>keeping?Math.round(p.keeping):role==='BOWL'&&!ratings.bowlingWorkload(p)?null:Math.round(ratings.roleFit({...p,role}));\n  const options=roster().filter(p=>!s.xi.includes(p.id));ui.swapSelectedId=id;\n  modal(`Replace ${G.byId(id).name}`,"
);
patchOnce('XI swap rating explanation', "Choose an available player from your bench. The replacement takes this batting position.", "Ratings compare ${label.toLowerCase()} for this swap. The replacement bats at No. ${slot}.");
patchOnce('XI swap contextual badge',
  "<strong style=\"--rating-color:${X.ratingTone(p.overall)}\">${p.overall}</strong></button>`).join('')}</div><div class=\"g8actions\">${btn('Keep my XI'",
  "<strong aria-label=\"${label}: ${score(p)??'not a bowling option'}\" style=\"--rating-color:${score(p)==null?'inherit':X.ratingTone(score(p))}\">${score(p)??'—'}</strong></button>`).join('')}</div><div class=\"g8actions\">${btn('Keep my XI'"
);

patchOnce('next fixture advice',
  "  const continuation=`<section class=\"g8nextstep\"",
  "  const nextAdvice=next?X.nextCommitment():'',deed=X.matchDeed?.(r)||'';\n  const continuation=`<section class=\"g8nextstep\""
);
patchOnce('next fixture advice placement',
  "</h2></div>${back}</section>`;\n  return heading(`${s.year}",
  "</h2>${deed?`<p class=\"gccuiDeed\">${esc(deed)}</p>`:''}${nextAdvice?`<p class=\"gccuiOpenQuestion\">${esc(nextAdvice)}</p>`:''}</div>${back}</section>`;\n  return heading(`${s.year}"
);
patchOnce('grand final result review order',
  'resultCard(f.gf)+X.matchAwards(f.gf)+X.matchWorm(f.gf)',
  'resultCard(f.gf)+X.matchWorm(f.gf)+X.matchAwards(f.gf)'
);


if (!content.includes('id="gcc-surface"')) {
  content = content.replace('</body></html>', `<style id="gcc-surface">
/* One surface on the verified career. No glow, no glass, no gradient type.
   Paper keeps ink. Small controls stay small. The XI and the ball ledger are untouched. */
#g8app,#g8dialog{
  --felt:#8c4528;--felt-hi:#74351e;--felt-dk:#4c271c;
  --clay:#c66a2e;--cream:#fff2eb;--paper:#eee9ef;--ink:#312739;--hairline:#75647c;
}
#g8app#g8app#g8app,#g8dialog#g8dialog#g8dialog{text-shadow:none}
#g8hud,#g8dialog,#g8dialog::backdrop{backdrop-filter:none!important}
#g8app#g8app#g8app{
  background:
    repeating-linear-gradient(90deg,rgba(255,255,255,.016) 0 112px,transparent 112px 224px),
    #17141a!important;
}
#g8hud{background:#261f2a!important;border-bottom:1px solid #75647c!important}
#g8app#g8app#g8app :is(.g8sheet,.g8club,.g8result):not(.g8wirepanel):not(.g8seasonstars):not(.g8seasonread),
#g8dialog#g8dialog#g8dialog .g8sheet{
  background:var(--gcc-panel)!important;
  color:var(--gcc-text)!important;
  border:1px solid var(--gcc-line)!important;
  border-top:4px solid var(--accent,var(--clay))!important;
  border-radius:4px!important;
  box-shadow:0 2px 0 rgba(9,20,16,.55)!important;
}
#g8app#g8app#g8app .g8sheet :is(h1,h2,h3),
#g8dialog#g8dialog#g8dialog .g8sheet :is(h1,h2,h3){
  background:none!important;
}
#g8app#g8app#g8app :is(.g8hero h1,.g8welcomepanel h1,.g8heading h1){
  background:none!important;
  -webkit-background-clip:initial!important;
  background-clip:initial!important;
  -webkit-text-fill-color:var(--cream)!important;
  color:var(--cream)!important;
  font-style:normal!important;
  font-weight:600!important;
  letter-spacing:.03em!important;
  font-size:clamp(2.2rem,4.2vw,3.9rem)!important;
  line-height:1.05!important;
  text-shadow:none!important;
}
#g8app#g8app#g8app .g8welcomepanel{
  background:#27202a!important;
  border:1px solid var(--hairline)!important;
  border-top:4px solid var(--clay)!important;
  border-radius:4px!important;
  box-shadow:0 3px 0 rgba(0,0,0,.5)!important;
}
#g8app#g8app#g8app .g8primary,
#g8dialog#g8dialog#g8dialog .g8primary,
#g8app#g8app#g8app .g8continueclub,
#g8app#g8app#g8app .g8hero .g8welcomeactions>.g8button.g8primary,
#g8app#g8app#g8app .gccuiPreMatchActions .g8button.g8primary{
  background:#8c4528!important;
  background-image:none!important;
  color:#fff2eb!important;
  border-color:#4c271c!important;
  border-radius:4px!important;
  box-shadow:0 3px 0 #4c271c!important;
  text-shadow:none!important;
}
#g8app#g8app#g8app .g8primary:hover:enabled,
#g8app#g8app#g8app .g8hero .g8welcomeactions>.g8button.g8primary:hover:enabled,
#g8app#g8app#g8app .gccuiPreMatchActions .g8button.g8primary:hover:enabled{
  background:var(--felt-hi)!important;
  border-color:#4c271c!important;
  color:#fff2eb!important;
}
#g8app#g8app#g8app .g8primary :is(.g8continuelabel,.g8resumemeta),
#g8app#g8app#g8app .g8continueclub :is(.g8continuelabel,.g8resumemeta),
#g8app#g8app#g8app .g8welcomepanel .g8primary *{color:#fff2eb!important}
#g8app#g8app#g8app .g8continueclub .g8resumemeta{opacity:1!important}
#g8app#g8app#g8app .g8club.selected{outline:3px solid #8c4528!important;outline-offset:1px}
#g8app#g8app#g8app :is(button,summary,a):focus-visible{outline:3px solid var(--clay);outline-offset:2px}
#g8app#g8app#g8app .g8button.g8small{min-height:40px!important}
#g8app#g8app#g8app#g8app :is(h1,h2,h3),#g8dialog#g8dialog#g8dialog#g8dialog :is(h1,h2,h3){font-style:normal!important;background-image:none!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;animation:none!important;filter:none!important;text-shadow:none!important}
#g8app#g8app#g8app :is(.g8hero h1,.g8welcomepanel h1,.g8heading h1,.gccuiHeading h1){color:#fff2eb!important;-webkit-text-fill-color:#fff2eb!important}
#g8app#g8app#g8app#g8app :is(.gcc-event,.gccuiOverall,.gccuiRating,.gccuiPlayerOverall,.gccuiPlayerOverall strong){text-shadow:none!important;animation:none!important;filter:none!important}
#g8app#g8app#g8app#g8app :is(.gcc-moment,.gcc-six,.gcc-wicket){box-shadow:none!important}
#g8app#g8app#g8app .g8clubwatermark{display:none!important}
#g8app#g8app#g8app :is(.g8disclosure,.g8moredata)>summary{font-style:normal!important}
#g8app#g8app#g8app .g8player,#g8dialog#g8dialog#g8dialog .g8player{min-height:0!important}
#g8app#g8app#g8app .g8playerhead,#g8dialog#g8dialog#g8dialog .g8playerhead{min-height:0!important}
#g8app#g8app#g8app .g8player h3{min-height:0!important}
#g8app .g8sheet:not(.g8seasonstars):not(.g8seasonread) :is(.g8statrow,.g8statrow span,.g8statrow b){color:var(--gcc-text)}

</style>
</body></html>`);
}

const cricketCopy = [
["['finishing','Death batting']","['finishing','Batting at the death']"],
["['roleFit','Role fit']","['roleFit','Roles']"],
["['chemistry','Cohesion']","['chemistry','As a side']"],
["chemistry: 'Chemistry'","chemistry: 'As a side'"],
["${data?'NEXT MATCH VENUE':'HOME GROUND'}","${data?'NEXT GROUND':'HOME GROUND'}"],
["MATCH VENUE","GROUND"],
["Matchups · play the read","Match-ups"],
["Control · squeeze the rate","Hold the rate"],
["Attack · hunt wickets","Hunt wickets"],
["The Grand Final matchup","The Grand Final"],
["Higher ratings are stronger; conditions still matter.","Fitness included. The pitch still has a say."],
["<div class=\"g8abilitybars\">${bars}</div>",""],
["aria-label=\"Projected XI rating\"", "aria-label=\"Best XI\""],
["<h3>Projected XI</h3>", "<h3>Best XI</h3>"],
["Role fit ${Math.round(p.roleFit)}", "Roles ${Math.round(p.roleFit)}"],
["<p>The selected eleven and their batting order determine this read. The scorebooks show what happens in matches.</p>", ""],
["<aside class=\"g8annualdevelopment\" aria-label=\"Returning player development\">${X.developmentPanel()||'<p>No development changes recorded.</p>'}</aside>", "${X.developmentPanel()?`<aside class=\"g8annualdevelopment\" aria-label=\"Returning player development\">${X.developmentPanel()}</aside>`:''}"],
["'Build a balanced XI. Warnings will flag a missing keeper or insufficient bowling.'", "'Name a keeper and enough bowlers.'"],
["'Proven quality \u00b7 shorter runway'", "'Proven \u00b7 late in his career'"],
["'High upside \u00b7 still developing'", "'High ceiling \u00b7 still learning'"],
["'Established \u00b7 prime years'", "'Established \u00b7 best years'"],
["'An estimate from current ability, age and expected development. Future performance remains uncertain.'", "'From age and current ability. It still has to be played.'"],
["' The XI was balanced. From there, it came down to execution, matchups and form.'", "' The XI was balanced. After that, it was how they played.'"],
["GCC record</h3>", "Record</h3>"],
["Titles, Finals runs and the seasons between them now sit in the GCC record book.", "Titles, finals and the seasons between them are the record."],
["Legacy rating<br>out of 1000", "Career<br>out of 1000"],
["GCC run record", "Most runs"],
["GCC wicket record", "Most wickets"],
["f?.tie?'SUPER OVER':f?.type==='inningsEnd'?'INNINGS COMPLETE':f?.type==='surgeEnd'?'SURGE COMPLETE':f?.type==='surgeStart'?'POWER SURGE':last?.surge?'POWER SURGE':balls<24?'OPENING POWERPLAY':balls<90?'MIDDLE OVERS':'DEATH OVERS'", "f?.tie?'Super over':f?.type==='inningsEnd'?'Innings':f?.type==='surgeEnd'?'Power surge':f?.type==='surgeStart'?'Power surge':last?.surge?'Power surge':balls<24?'Powerplay':balls<90?'Middle overs':'The death'"],
["inningsComplete?(required===1?'Scores level.':'The chase is over. Target not reached.')", "inningsComplete?(required===1?'Scores level.':'Short of the target.')"],
["inningsComplete?'The innings is complete.':'Setting the target.'", "inningsComplete?'Innings closed.':'Batting first.'"],
["f?.kind==='notice'?'MATCH UPDATE':last?`${last.over-1}.${last.ball} \u00b7 LATEST DELIVERY`:'AT THE CREASE'", "f?.kind==='notice'?'':last?`${last.over-1}.${last.ball}`:'At the crease'"],
["${m?.running?'\u25cf Playing':'\u2161 Paused'}", "${m?.running?'Playing':'Paused'}"],
["`${required} needed from ${remaining} balls${remaining?' \u00b7 Required rate '+(required*6/remaining).toFixed(2):''}`", "`${required} needed from ${remaining} balls${remaining?' \u00b7 '+(required*6/remaining).toFixed(2)+' an over':''}`"],
["return 'Batting specialist'","return 'Batter'"],
["||'Batting specialist'","||'Batter'"],
["type==='Batting specialist'","type==='Batter'"],
["==='Batting specialist'","==='Batter'"],
];
for (const [from, to] of cricketCopy) {
  if (!content.includes(from)) { console.error('PATCH FAILED - cricket copy ' + from.slice(0, 60)); process.exit(1); }
  content = content.split(from).join(to);
}
for (const [from, to] of [["The starts are already strong. The next gain is turning more good powerplays into dominant ones.", "The openers are putting the bowlers under pressure."], ["Too many innings begin without enough pressure on the bowling side. The middle order is being asked to repair the start.", "Too many innings start slowly. The middle order is walking in to rebuild."], ["The middle overs are stable. The next gain is finding a little more strike rotation without losing control.", "The middle overs are ticking over."], ["Overs 7\u201315 are stalling too often. The side needs a batter who can keep the innings moving against spin and change-ups.", "From over 7 the innings is stalling. You need a batter who can work the ball against spin."], ["The back end is productive. The next gain is one more reliable closer for nights when the first option misses.", "The side is finishing innings."], ["The final five overs are not producing enough clean acceleration. The side needs more power and composure at the finish.", "The last five overs are short of boundaries. You need a batter who can clear the rope."], ["The batting has depth. The next gain is making the seventh and eighth options more matchup-proof.", "The batting goes deep. Seven and eight can hold a bat."], ["The batting runs out of trusted options too quickly. One early collapse leaves too much for the lower order.", "One early wicket leaves too much for the tail."], ["The new-ball pair is working. The next gain is a third option who can protect the matchup.", "The new ball is in good hands."], ["The first six overs are not creating enough control or wickets. The attack needs a more reliable new-ball option.", "The new ball is not threatening. The attack needs a bowler who can use it."], ["The middle overs are sound. The next gain is another wicket-taking option when the main matchup is wrong.", "The middle overs are hard to get away."], ["Overs 7\u201315 are too easy to line up. The attack needs more control, variation or spin through the middle.", "From over 7 the bowling is too easy to score off. You need control, or a spinner."], ["The death plan is holding. The next gain is a second closer so one bad matchup does not decide the last five.", "The death bowling is holding its length."], ["The last five overs are costing too much. The side needs another bowler with control and variation under pressure.", "The last five overs are leaking. You need a bowler who can land it under pressure."], ["The attack has enough overs. The next gain is making the sixth option genuinely trustworthy.", "There are enough overs in the XI."], ["There are not enough dependable overs in the XI. Too much workload is falling on the same few bowlers.", "Too many overs are sitting with the same bowlers."], ["The fielding is already a strength. The next gain is turning more half-chances into wickets.", "The fielding is saving runs."], ["Too many small runs and chances are being given back in the field.", "Chances are going down and runs are coming back."], ["The XI is settled. The next gain is continuity through selection rather than another reshuffle.", "This XI knows its jobs. Leave it together."], ["The side is still learning its jobs. Role fit and continuity are costing small moments across matches.", "A few players are still batting or bowling out of place."], ["This is the clearest area where a small structural change can improve the side.", "This is the part of the side that most needs a change."]]) {
  if (!content.includes(from)) { console.error('PATCH FAILED - cricket line ' + from.slice(0, 60)); process.exit(1); }
  content = content.split(from).join(to);
}
for (const [from, to] of [["<b>Cohesion</b>", "<b>As a side</b>"], ["<b>Role fit \u00b7 ${p.roleFit}</b>", "<b>Roles \u00b7 ${p.roleFit}</b>"], ["CAREER OUTLOOK", "AHEAD"], ["Elite quality \u00b7 shorter runway", "Still worth his place. The years are against him"], ["Elite quality \u00b7 developing further", "A rare player, and still getting better"], ["Elite quality \u00b7 prime years", "A rare player, in his best years"], ["Established quality \u00b7 developing further", "Ready for a full season"], ["Still being assessed", "Not enough to judge yet"], ["Overall since last season", "Since last season"], ["'<strong>Not applicable</strong>'", "'<strong>\u2014</strong>'"], ["squad?'Projected XI ready':'XI selected'", "squad?'From the squad':'Your XI'"], ["squad?'Projection incomplete':'XI incomplete'", "squad?'Not enough fit players':'The XI is short'"], ["${squad?'PROJECTED XI \u00b7 FROM YOUR SQUAD':'YOUR XI'}", "${squad?'FROM THE SQUAD':'YOUR XI'}"], ["const row=(key,label)=>{const value=Math.round(profile[key]||0);return `<div class=\"g8analysisrow\" data-matchup=\"${key}\"><span>${esc(label)}</span><strong style=\"--rating-color:${X.ratingTone(value)}\">${value}</strong></div>`;};\n  const section=(label,keys)=>`<section class=\"g8analysissection\"><h3>${X.icon(label==='Batting'?'cricket':label==='Bowling'?'cricket-ball':'stumps')}${label}</h3><div class=\"g8analysistiles\">${X.phases.filter(([key])=>keys.includes(key)).map(([k,l])=>row(k,l)).join('')}</div></section>`;\n  return `<section class=\"g8teamread g8roleboard g8simpleanalysis\"><div class=\"g8roleboardhead\"><span class=\"g8eyebrow\">${squad?'FROM THE SQUAD':'YOUR XI'}</span><div class=\"g8teamrating\" style=\"--rating-color:${fit.length?X.ratingTone(profile.overall):'#c4d7e5'}\"><strong>${fit.length?Math.round(profile.overall):'\u2014'}</strong><span>Overall</span></div><b class=\"g8coverread\">${cover}</b></div><div class=\"g8analysisgrid\">${section('Batting',['powerplayBat','middleBat','finishing','battingResources'])}${section('Bowling',['newBall','middleBowl','death','bowlingResources'])}${section('Team balance',['keeping','fielding','roleFit','chemistry'])}</div></section>`;\n };\n ", "const row=(key,label)=>{const value=Math.round(profile[key]||0);return `<div class=\"g8analysisrow\" data-matchup=\"${key}\"><span>${esc(label)}</span><strong style=\"--rating-color:${X.ratingTone(value)}\">${value}</strong></div>`;};\n  const ranked=X.phases.map(([k,l])=>({k,l,v:Math.round(profile[k]||0)})).sort((a,b)=>a.v-b.v||a.l.localeCompare(b.l)),show=ranked.slice(0,3),rest=ranked.slice(3),lines=list=>list.map(x=>row(x.k,x.l)).join('');\n  return `<section class=\"g8teamread g8roleboard g8simpleanalysis\"><div class=\"g8roleboardhead\"><span class=\"g8eyebrow\">${squad?'FROM THE SQUAD':'YOUR XI'}</span><div class=\"g8teamrating\" style=\"--rating-color:${fit.length?X.ratingTone(profile.overall):'#c4d7e5'}\"><strong>${fit.length?Math.round(profile.overall):'\u2014'}</strong><span>Overall</span></div><b class=\"g8coverread\">${cover}</b></div><div class=\"g8analysisgrid\"><section class=\"g8analysissection\"><h3>Where the side is short</h3><div class=\"g8analysistiles\">${lines(show)}</div></section></div>${rest.length?X.disclosure('The rest of the reading',`<div class=\"g8analysistiles\">${lines(rest)}</div>`):''}</section>`;\n };\n "]]) {
  if (!content.includes(from)) { console.error('PATCH FAILED - side reading ' + from.slice(0, 70)); process.exit(1); }
  content = content.replace(from, to);
}
patchOnce('keep the live selection sentence when management owns the other views',
  "X.storyPanel=X.managementBrief;X.storyResult=X.managementResult;X.storyLive=()=>'';",
  'X.storyPanel=X.managementBrief;X.storyResult=X.managementResult;'
);

patchOnce("retire unused ability bar calculation", "  const bars=[['Batting',p.bat],['Bowling',p.bowl]].map(([label,n])=>abilityRead(label,n)).join('');\n", "");
patchOnce("keep the short draft guide", "X.ruleNote('Build a balanced fifteen','Open a player for their detailed skills. Your squad needs a keeper and enough bowlers. You choose your XI manually after the draft. No trades in the first season.')", "X.ruleNote('The fifteen','A keeper, and enough bowlers. You name the XI after the draft. No trades in the first season.')");
patchOnce('opening powerplay label', 'Powerplay · overs 1–6', 'Opening powerplay · overs 1–4');
patchOnce('middle overs label', 'Middle · overs 7–15', 'Middle · overs 5–15');
patchOnce('pre-match instruction', `    const pre=root.querySelector('.gccuiPreMatchPanel');
    if(pre && !pre.querySelector('.gccuiPreMatchNote')){
      const note=document.createElement('p'); note.className='gccuiPreMatchNote'; note.textContent='The toss is set. Start the match when you are ready to watch the innings unfold.';
      const actions=pre.querySelector('.gccuiPreMatchActions'); if(actions) pre.insertBefore(note,actions); else pre.appendChild(note);
    }
`, '');

patchOnce('live delivery notice badge', "tag=f?.kind==='notice'?'LIVE':", "tag=f?.kind==='notice'?'':");
patchOnce('live delivery badge markup',
  '<strong class="gcc-event ${tag.length>2?\'gcc-word\':\'\'}" aria-hidden="true">${tag}</strong>',
  '${tag?`<strong class="gcc-event ${tag.length>2?\'gcc-word\':\'\'}" aria-hidden="true">${tag}</strong>`:\'\'}'
);
patchOnce('live delivery context',
  "f?.kind==='notice'?'':last?`${last.over-1}.${last.ball}`:'At the crease'",
  "f?.kind==='notice'||!last?'':`${last.over-1}.${last.ball}${last.freeHit?' · Free hit':''}`"
);
patchOnce('live no-ball result',
  "last.extra?last.runs+' extras':",
  "last.extra==='noBalls'?`no-ball${last.batRuns?' + '+last.batRuns+' off the bat':''}${last.nextStrikerId!=null?' · free hit next':''}`:last.extra?last.runs+' extras':"
);
patchOnce('live free-hit announcement',
  '${esc(scoreContext)}</span></div><div class="gcc-moment',
  '${esc(scoreContext)}${last?.freeHit&&f?.kind===\'ball\'?\' Free hit.\':\'\'}${last?.extra===\'noBalls\'&&last.nextStrikerId!=null&&f?.kind===\'ball\'?\' No-ball. Free hit next.\':\'\'}</span></div><div class="gcc-moment'
);

// The toss card has one layout owner. Strip the frozen layout rules and their
// breakpoint variants together with the unused coin markup.
patchOnce('retired toss coin',
  '<div class="gccuiCoinStage" aria-hidden="true"><div class="gccuiCoin">GCC</div></div>',
  ''
);
const retiredTossStyles = content.match(/^[ \t]*(?:#g8app(?:#g8app){0,2} .(?:gccui\.gccuiPreMatch \.)?(?:gccuiPreMatchPanel|gccuiPreMatchNote|gccuiPreMatchActions|gccuiCoinStage|gccuiCoin)(?![\w-])|@keyframes gccCoinReveal|@media[^\n]*?\{#g8app (?:#g8stage:has\(>\.gccuiPreMatch\)|\.gccui(?:Coin|PreMatchPanel)))[^\n]*\n/gm) || [];
if (retiredTossStyles.length !== 41) throw new Error('Unexpected toss CSS inventory: ' + retiredTossStyles.length);
for (const rule of retiredTossStyles) {
  if (rule.includes('.g8button.g8primary')) continue; // Keep the shared action colour rule.
  patchOnce('retired toss CSS rule', rule, '');
}
content = content.replace('</head>', `<style>
#g8app#g8app#g8app .gccuiPreMatch {
  width:min(100%,620px); max-width:none; margin-inline:auto; padding-bottom:0;
}
#g8app .gccuiPreMatch .gccuiPreMatchPanel {
  padding:clamp(14px,3vw,22px); text-align:left;
  background:linear-gradient(135deg,#102b3b,#0b1a2a);
  border:1px solid #426877; border-top:4px solid var(--gcc-action);
}
#g8app#g8app#g8app .gccuiPreMatch .gccuiPreMatchPanel>h1 {
  margin:4px 0!important; font-size:clamp(1.25rem,2.5vw,1.75rem)!important; line-height:1.2!important;
  text-transform:none; letter-spacing:normal;
}
#g8app .gccuiTossRound,#g8app .gccuiTossVenue {
  margin:0; color:var(--gcc-muted); font-size:.875rem; line-height:1.35;
}
#g8app .gccuiPreMatch .gccuiPreMatchActions {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); width:100%;
  gap:8px; margin-top:12px;
}
#g8app .gccuiPreMatch .gccuiPreMatchActions button { min-width:0; min-height:44px; }
#g8dialog:has([data-action="tossBat"]) .g8actions {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; margin-top:12px;
}
#g8dialog:has([data-action="tossBat"]) .g8actions button { min-width:0; min-height:44px; }
#g8app .gccuiPreMatch .gccuiPreMatchActions .g8button,
#g8dialog:has([data-action="tossBat"]) .g8actions .g8button { transform:none!important; }
#g8app#g8app#g8app .gcc-moment { min-height:0!important; padding:clamp(10px,2vw,16px)!important; gap:10px; }
#g8app#g8app#g8app .gcc-moment .gcc-event { font-size:clamp(1.8rem,4vw,3rem)!important; flex-basis:clamp(34px,6vw,60px); }
#g8app .gcc-moment .g8eyebrow:empty { display:none; }
</style></head>`);

patchOnce("Matchday and preview 1",
  "grid-template-columns:minmax(0,1.7fr) minmax(280px,1fr);gap:20px;align-items:stretch",
  "grid-template-columns:minmax(0,1.7fr) minmax(280px,1fr);gap:16px;align-items:start"
);
patchOnce("Matchday and preview 2",
  "<div class=\"gccuiMatchGrid\"><section class=\"gccuiPanel gccuiFixture\"",
  "<div class=\"gccuiMatchGrid${decisions?'':' gccuiMatchGridSingle'}\"><section class=\"gccuiPanel gccuiFixture\""
);
patchOnce("Matchday and preview 3",
  "<aside class=\"gccuiMatchDecisions\" aria-label=\"Your match preparation\">${decisions||`<section class=\"g8dressingroom gccuiQuietRoom\"><header><span class=\"g8eyebrow\">IN THE DRESSING ROOM</span><h2>Squad settled</h2></header><p>No current injuries, role concerns or commitments to review.</p></section>`}</aside>",
  "${decisions?`<aside class=\"gccuiMatchDecisions\" aria-label=\"Your match preparation\">${decisions}</aside>`:''}"
);
patchOnce("Matchday and preview 4",
  "#g8app .gccuiMatchDecisions{display:flex;flex-direction:column;min-width:0}",
  "#g8app .gccui .gccuiMatchGridSingle{grid-template-columns:minmax(0,1fr)}\n#g8app .gccuiMatchDecisions{min-width:0}"
);
patchOnce("Matchday and preview 5",
  "#g8app .gccuiMatchDecisions>.g8dressingroom{flex:1 1 auto}",
  ""
);
patchOnce("Matchday and preview 6",
  "${problem?'Selection needed':'Ready to play'}",
  "${problem?'Selection needed':'XI named'}"
);
patchOnce("Matchday and preview 7",
  "${problem?'Selection needed':'XI named'}</b><small class=\"gccuiXIReady\">${problem?esc(problem):`XI named · ${Math.round(X.profile().overall)} overall`}</small>",
  "${problem?'Selection needed':`XI named · ${Math.round(X.profile().overall)} overall`}</b>${problem?`<small class=\"gccuiXIReady\">${esc(problem)}</small>`:''}"
);
patchOnce("Matchday and preview 8",
  "<span class=\"g8eyebrow\">${X.icon('building-stadium')} GROUND</span>",
  ""
);
patchOnce("Matchday and preview 9",
  "<span class=\"g8eyebrow\">CAPTAINCY</span><h3 id=\"gccCaptaincyHeading\">Set the three phases</h3>",
  "<h3 id=\"gccCaptaincyHeading\">Captaincy</h3>"
);
patchOnce("Matchday and preview 10",
  "gap:6px 12px!important;align-items:center;text-align:left!important;padding:16px!important;min-height:104px!important",
  "gap:4px 10px!important;align-items:center;text-align:left!important;padding:10px 12px!important"
);
patchOnce("Matchday and preview 11",
  "text-align:left!important;gap:8px 16px;padding:16px!important",
  "text-align:left!important;gap:4px 12px;padding:10px 12px!important"
);
patchOnce("Matchday and preview 12",
  "#g8dialog[data-prompt=prepare] .g8previewvenue>.g8eyebrow{grid-column:1/-1!important;display:flex;align-items:center;gap:8px;font-size:12px!important}",
  ""
);
patchOnce("Matchday and preview 13",
  "grid-column:2;grid-row:2/4;align-self:center;border:1px solid #7c888d!important;background:#3b454b;padding:10px 14px!important",
  "grid-column:2;grid-row:1/3;align-self:center;border:1px solid #7c888d!important;background:#3b454b;padding:6px 10px!important"
);
patchOnce("Matchday and preview 14",
  ".g8preflightactions{grid-template-columns:minmax(0,1fr)!important}",
  ""
);
patchOnce("Matchday and preview 15",
  ".g8preflightactions>.g8button{width:100%;min-height:48px;justify-content:center;margin:0}",
  ".g8preflightactions>.g8button{width:100%;min-width:0;min-height:44px;justify-content:center;margin:0;transform:none!important}"
);
patchOnce("Matchday and preview 16",
  "`<section class=\"gccuiPanel gccuiLatestMatch\" aria-label=\"Latest match\"><header class=\"gccuiPanelHead\"><h2>${icon('cricket-ball')}Opening match</h2></header><div><strong>A new campaign</strong><p>Your first result and recent form will appear here.</p></div></section>`",
  "''"
);
patchOnce("Matchday and preview 17",
  "grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:20px;margin-top:20px;align-items:stretch",
  "grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:16px;margin-top:16px;align-items:start"
);
patchOnce("Matchday and preview 18",
  "#g8app .gccuiMatchdayLower:has(.gccuiMatchdayInfo details[open])",
  "#g8app .gccuiMatchdayLower:not(:has(.gccuiLatestMatch)),#g8app .gccuiMatchdayLower:has(.gccuiMatchdayInfo details[open])"
);

patchOnce('preview action grid owner',
  '#g8dialog .g8preflightactions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;margin:1rem 0 0;padding:0}',
  '#g8dialog[data-prompt=prepare] .g8preflightactions{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;align-items:stretch;gap:8px;margin:12px 0 0;padding:0}'
);
patchOnce('preview action sizing owner',
  '.g8preflightactions>.g8button{width:100%;min-width:0;min-height:44px;justify-content:center;margin:0;transform:none!important}',
  '#g8dialog[data-prompt=prepare] .g8preflightactions>.g8button{width:100%;min-width:0;min-height:44px!important;justify-content:center;margin:0;transform:none!important}'
);

patchOnce("combine toss heading and outcome",
  "${title(`${s.year} \u00b7 ${r.round?'Round '+r.round:'Finals'}`,r.toss?'The toss':'Batting order',r.home.ground,'cricket')}<section class=\"gccuiPanel gccuiPreMatchPanel\" aria-label=\"${r.toss?'Toss result':'Batting order'}\"><h2>${esc(X.battingOrderNote(r))}</h2>",
  "<section class=\"gccuiPanel gccuiPreMatchPanel\" aria-label=\"${r.toss?'Toss result':'Batting order'}\"><p class=\"gccuiTossRound\">${s.year} \u00b7 ${r.round?'Round '+r.round:'Finals'}</p><h1>${esc(X.battingOrderNote(r))}</h1><p class=\"gccuiTossVenue\">${esc(r.home.ground)}</p>"
);

patchOnce('retired toss page heading typography', '#g8app#g8app#g8app .gccuiPreMatch .gccuiHeading h1{font-size:clamp(2.5rem,5vw,4.4rem)!important}', '');
patchOnce('retired toss page heading spacing', '#g8app#g8app#g8app .gccuiPreMatch .gccuiHeading{margin-bottom:1rem;padding-bottom:1rem;border-bottom:1px solid var(--gcc-rule)}', '');
patchOnce('playback state duplication',
  "<div class=\"g8playbackcontrols\"><span>${m?.running?'Playing':'Paused'}</span>",
  '<div class="g8playbackcontrols" role="group" aria-label="Playback">'
);
patchOnce('quiet routine delivery marker',
  "last.extra==='noBalls'?'NB':'EX':last?String(last.runs):'READY'",
  "last.extra==='noBalls'?'NB':'EX':''"
);
patchOnce('quiet routine four', "last?.batRuns===6?'six':last?.batRuns===4?'four':'normal'", "last?.batRuns===6?'six':'normal'");

const oldLiveScoreboard = content.match(/^#g8app \.gccuiLiveScoreboard\{[\s\S]*?(?=\/\* One pre-match beat)/m)?.[0];
const oldLiveTheme = content.match(/^#g8app#g8app#g8app \.gccuiLiveScoreboard\{[\s\S]*?(?=#g8app#g8app#g8app \.gcc-livegrid)/m)?.[0];
if (!oldLiveScoreboard || !oldLiveTheme) throw new Error('Live scoreboard styles moved');
patchOnce('retire layered live scoreboard styles', oldLiveScoreboard, '');
patchOnce('consolidate live scoreboard styles', oldLiveTheme, `
#g8app .gccuiLiveScoreboard { padding:12px; background:var(--gcc-panel); border-radius:8px; }
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLivePhase {
  margin:0 0 8px!important; font:700 .75rem/1.25 var(--vx-body,Arial,sans-serif)!important;
  color:var(--gcc-muted); letter-spacing:.07em!important;
}
#g8app .gccuiLiveSides {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px;
}
#g8app .gccuiLiveSide {
  display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:center; gap:10px;
  min-width:0; padding:10px; background:var(--gcc-inset); border-left:3px solid transparent;
}
#g8app .gccuiLiveSide.is-batting { background:var(--gcc-raised); border-left-color:var(--side); }
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header {
  display:flex; align-items:center; gap:8px; min-width:0; min-height:0; padding:0; margin:0;
  background:none!important; color:var(--gcc-text)!important;
}
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>header>.g8badge {
  display:grid; place-items:center; flex:0 0 38px; width:38px!important; min-width:38px!important;
  height:38px!important; min-height:0!important; padding:0!important; line-height:1!important;
  background:var(--club); color:var(--clubtext);
}
#g8app .gccuiLiveSide>header>div { min-width:0; }
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide h2 {
  margin:2px 0 0!important; padding:0!important; font-size:clamp(.9rem,1.65vw,1.2rem)!important;
  line-height:1.2!important; color:inherit!important; text-transform:none;
}
#g8app .gccuiLiveSide span { display:block; font-size:.75rem; line-height:1.35; color:var(--gcc-muted); }
#g8app .gccuiLiveSide>div {
  display:grid; grid-template-rows:clamp(1.6rem,4vw,2.7rem) auto; align-items:end;
  text-align:right; font-variant-numeric:tabular-nums;
}
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>div>strong {
  display:block; font:800 clamp(1.6rem,4vw,2.7rem)/1 var(--vx-display,Arial,sans-serif)!important;
  font-variant-numeric:tabular-nums; color:var(--gcc-text);
}
#g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>div>strong.gccuiWaitingScore {
  font-size:.88rem!important; color:var(--gcc-muted);
}
#g8app .gccuiLiveEquation {
  margin:8px 0 0!important; padding:8px 0 0!important;
  border-top:1px solid var(--gcc-line); font-size:.9rem; font-weight:700;
}
#g8app#g8app#g8app .gcc-broadcast .g8playbackcontrols {
  background:transparent!important; border:0!important; padding:0 12px!important; margin:8px 0;
}
#g8app .gcc-broadcast .g8playbackcontrols>.g8actions { margin:0; }
#g8app#g8app#g8app .gcc-broadcast .g8playbackcontrols button {
  min-height:44px; transform:none!important; justify-content:center;
}
#g8app#g8app#g8app .gcc-broadcast :is(.gcc-delivery,.gcc-crease) { padding:12px; }
#g8app#g8app#g8app .gcc-broadcast .gcc-currentover { margin-top:12px; }
#g8app#g8app#g8app .gcc-broadcast .gcc-moment h2 { margin-top:0; }
#g8app#g8app#g8app .gcc-broadcast .gcc-crease>h2 { margin-block:0 8px!important; }
#g8app#g8app#g8app .gcc-broadcast .gcc-crease table { margin:0!important; }
#g8app#g8app#g8app .gcc-broadcast .gcc-crease table :is(th,td) { padding-block:7px!important; }
#g8app#g8app#g8app .gcc-broadcast .gcc-bowler { margin-top:12px; padding:10px 12px; }
#g8app#g8app#g8app .gcc-broadcast .gcc-moment.gcc-normal {
  background:var(--gcc-inset)!important; border:0!important;
}
@media(max-width:700px) {
  #g8app .gccuiLiveSides { grid-template-columns:minmax(0,1fr); gap:4px; }
  #g8app .gccuiLiveSide { gap:8px; padding:6px 8px; }
  #g8app .gccuiLiveSide>header>.g8badge { display:none!important; }
  #g8app .gccuiLiveSide>div { grid-template-rows:1.6rem auto; }
  #g8app#g8app#g8app .gcc-broadcast .g8playbackcontrols { padding-inline:8px!important; }
  #g8app .gccuiLiveSide>div { text-align:right; }
  #g8app .gccuiLiveScoreboard { padding:8px; }
  #g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLivePhase { margin-bottom:4px!important; }
  #g8app .gccuiLiveEquation { margin-top:4px!important; padding-top:4px!important; }
  #g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>div>strong { font-size:1.6rem!important; }
  #g8app#g8app#g8app .gccuiLiveScoreboard .gccuiLiveSide>div>strong.gccuiWaitingScore { font-size:.8rem!important; }
}
`);

patchOnce("draft turn leaves the generic banner rule", "#g8stage#g8stage#g8stage .g8heading,#g8stage#g8stage#g8stage .gccuiTurn{", "#g8stage#g8stage#g8stage .g8heading{");
patchOnce("flat draft turn surface", "#g8stage#g8stage#g8stage .gccuiTurn{border-left-color:var(--vx-glow)!important}", "#g8stage#g8stage#g8stage .gccuiTurn{background:var(--gcc-panel);border:1px solid var(--gcc-line);border-radius:6px;box-shadow:none}");
patchOnce("remove redundant draft turn pulse", "#g8stage#g8stage#g8stage .gccuiTurn::after{content:\"\";width:10px;height:10px;border-radius:50%;background:var(--vx-glow);\n  position:absolute;right:10px;top:10px;animation:vx-pulse 1.6s ease-in-out infinite}", "");
patchOnce("remove unused draft pulse keyframes", "@keyframes vx-pulse{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--vx-glow) 70%,transparent)}\n                    50%{box-shadow:0 0 0 10px transparent}}", "");

// Paper sheets inherited the dark-ui muted paragraph and the glass button.
// Edit those rules. A later override cannot beat them without a new specificity war.
patchOnce('paper sheet paragraphs',
  '#g8app :is(.g8sheet,.g8draftaside,.g8relationship,.g8dressingroom) :is(p,small,dt,.g8fine,.g8eyebrow),#g8dialog :is(p,small,dt,.g8fine,.g8eyebrow){color:var(--gcc-muted)!important}',
  '#g8app :is(.g8sheet,.g8draftaside,.g8relationship,.g8dressingroom) :is(small,dt,.g8fine,.g8eyebrow),#g8dialog :is(small,dt,.g8fine,.g8eyebrow){color:var(--gcc-muted)!important}\n#g8app :is(.g8draftaside,.g8relationship,.g8dressingroom) p,#g8app .g8sheet p:not(.g8sheet>p),#g8dialog p:not(.g8sheet>p){color:var(--gcc-muted)!important}\n#g8app .g8sheet>p,#g8dialog .g8sheet:not(.g8clubbrief>.g8sheet)>p{color:var(--gcc-text)!important}'
);
patchOnce('paper sheet secondary buttons',
  `#g8app#g8app#g8app .g8button:not(.g8primary){
  background:rgba(255,255,255,.045)!important;color:var(--gcc-text)!important}
#g8app#g8app#g8app .g8button:not(.g8primary):hover:enabled{
  background:rgba(255,255,255,.09)!important;border-color:var(--vx-glow)!important;transform:translateY(-2px)}`,
  `#g8app#g8app#g8app .g8button:not(.g8primary){
  background:rgba(255,255,255,.045)!important;color:var(--gcc-text)!important}
#g8app#g8app#g8app .g8sheet .g8button:not(.g8primary),
#g8dialog#g8dialog#g8dialog .g8sheet .g8button:not(.g8primary){
  background:#1d2a22!important;color:#f2efe4!important}
#g8app#g8app#g8app .g8button:not(.g8primary):hover:enabled{
  background:rgba(255,255,255,.09)!important;border-color:var(--vx-glow)!important;transform:translateY(-2px)}
#g8app#g8app#g8app .g8sheet .g8button:not(.g8primary):hover:enabled,
#g8dialog#g8dialog#g8dialog .g8sheet .g8button:not(.g8primary):hover:enabled{
  background:#24382c!important;color:#f2efe4!important}`
);

// Signing wire readability and clearance, and neutral sealed draft slots.
patchOnce("signing scrollbar clearance", ".g8wirepanel .g8wire{box-sizing:border-box;width:100%;margin:0;padding:0;flex:1;min-height:12rem}", ".g8wirepanel .g8wire{box-sizing:border-box;width:100%;margin:0;padding:0 1rem 0 0;flex:1;min-height:12rem}");
patchOnce("draft scrollbar clearance", "#g8app .gccuiDraftGrid>.gccuiCompanion{position:sticky;top:calc(var(--gcc-hud-height,170px) + 16px);align-self:start;max-height:calc(100dvh - var(--gcc-hud-height,170px) - 32px);overflow-y:auto;scrollbar-gutter:stable;overscroll-behavior:contain}", "#g8app .gccuiDraftGrid>.gccuiCompanion{position:sticky;top:calc(var(--gcc-hud-height,170px) + 16px);align-self:start;max-height:calc(100dvh - var(--gcc-hud-height,170px) - 32px);display:flex;flex-direction:column;overflow:hidden} #g8app .gccuiDraftGrid>.gccuiCompanion>.gccuiClubHead{flex:none} #g8app .gccuiDraftGrid .gccuiCompanionBody{min-height:0;overflow-y:auto;scrollbar-gutter:stable;overscroll-behavior:contain}");
patchOnce("sealed draft cards", "const orderCard=(c,i,annual,revealed=true)=>`<article data-key=\"order-${i}\" class=\"g8club g8ordercard ${c.abbr===own()?'g8ordermine':''} ${revealed?'':'g8orderhidden'}\" style=\"--accent:${esc(c.c)};--order-ink:${esc(X.clubInk(c))}\"><div class=\"g8orderrank\" ${revealed?'':'aria-hidden=\"true\"'}><span>Pick</span><b>${i+1}</b></div>${badge(c).replace('class=\"g8badge',`${revealed?'':'aria-hidden=\"true\" '}class=\"g8badge`)}<div class=\"g8orderidentity\" ${revealed?'':'aria-hidden=\"true\"'}><h3>${esc(c.name)}</h3>${c.abbr===own()?'<b class=\"g8orderstatus\">YOUR CLUB</b>':''}</div>${revealed?'':`<div class=\"g8ordercover\"><span>Drawing</span><b>${i+1}</b><small>Awaiting draw</small></div>`}</article>`;", "const orderCard=(c,i,annual,revealed=true)=>!revealed?`<article data-key=\"order-${i}\" class=\"g8club g8ordercard g8orderhidden\"><div class=\"g8ordercover\"><span>Drawing</span><b>${i+1}</b><small>Awaiting draw</small></div></article>`:`<article data-key=\"order-${i}\" class=\"g8club g8ordercard ${c.abbr===own()?'g8ordermine':''}\" style=\"--accent:${esc(c.c)};--order-ink:${esc(X.clubInk(c))}\"><div class=\"g8orderrank\"><span>Pick</span><b>${i+1}</b></div>${badge(c)}<div class=\"g8orderidentity\"><h3>${esc(c.name)}</h3>${c.abbr===own()?'<b class=\"g8orderstatus\">YOUR CLUB</b>':''}</div></article>`;");
patchOnce("empty signing wire styling", "#g8app#g8app#g8app .gccQuietWire{display:grid;place-items:center;min-height:210px!important;padding:1.4rem!important;text-align:center;border:1px solid var(--gcc-line)!important;border-radius:8px;background:linear-gradient(135deg,rgba(126,224,238,.06),rgba(255,255,255,.015))!important}", "#g8app#g8app#g8app .gccQuietWire{display:grid;place-items:center;min-height:210px!important;padding:1.4rem!important;text-align:center;border:1px solid var(--gcc-line)!important;border-radius:8px;background:var(--gcc-inset)!important}");
patchOnce("empty signing wire styling", "#g8app#g8app#g8app .gccQuietWire strong{display:block;font-family:var(--vx-display)!important;font-size:1.25rem;letter-spacing:.04em;text-transform:uppercase;color:#eaf1ff}", "#g8app#g8app#g8app .gccQuietWire strong{display:block;font-family:var(--vx-display)!important;font-size:1.25rem;letter-spacing:.04em;text-transform:uppercase;color:var(--gcc-text)}");
patchOnce("empty signing wire styling", "#g8app#g8app#g8app .gccQuietWire span{display:block;margin-top:.45rem;color:#9ab8c1;font-size:.9rem;line-height:1.5}", "#g8app#g8app#g8app .gccQuietWire span{display:block;margin-top:.45rem;color:var(--gcc-muted);font-size:.9rem;line-height:1.5}");
patchOnce("empty signing wire styling", "#g8app#g8app#g8app .gccQuietWire em{display:inline-block;margin-top:.9rem;padding:.35rem .6rem;border:1px solid #426877;border-radius:999px;color:#7fe0ee;font-size:.72rem;font-style:normal;font-weight:800;letter-spacing:.12em;text-transform:uppercase}", "#g8app#g8app#g8app .gccQuietWire em{display:inline-block;margin-top:.9rem;padding:.35rem .6rem;border:1px solid var(--gcc-line);border-radius:999px;color:var(--gcc-text);font-size:.72rem;font-style:normal;font-weight:800;letter-spacing:.12em;text-transform:uppercase}");

patchOnce('draft squad header and scroll body', "#g8app .gccui .gccuiCompanion>.g8sectionhead", "#g8app .gccui .gccuiCompanionBody>.g8sectionhead");
patchOnce('draft squad header and scroll body', "#g8app .gccui .gccuiCompanion>:not(.gccuiClubHead)", "#g8app .gccui .gccuiCompanionBody>*");
patchOnce('draft squad header and scroll body', "</header>${roster.length<11?X.draftCompanion()", "</header><div class=\"gccuiCompanionBody\">${roster.length<11?X.draftCompanion()");
patchOnce('draft squad header and scroll body', ":X.draftCompanion()}</aside>", ":X.draftCompanion()}</div></aside>");
patchOnce('squad analysis layout', "  const cover=fit.length<11?", "  {\n   const groups=[\n    ['Batting',['powerplayBat','middleBat','finishing','battingResources']],\n    ['Bowling',['newBall','middleBowl','death','bowlingResources']],\n    ['Balance',['keeping','fielding','roleFit','chemistry']]\n   ];\n   const rows=X.phases.map(([key,label])=>({key,label,value:Math.max(0,Math.min(100,Math.round(profile[key]||0)))}));\n   const priorities=fit.length?[...rows].sort((a,b)=>a.value-b.value||a.label.localeCompare(b.label)).slice(0,3):[];\n   const lines=keys=>keys.map(key=>{\n    const {label,value}=rows.find(row=>row.key===key);\n    return '<div><dt>'+esc(label)+'</dt><dd><meter min=\"0\" max=\"100\" value=\"'+value+'\" aria-label=\"'+esc(label)+'\"></meter><b>'+value+'</b></dd></div>';\n   }).join('');\n   return '<section class=\"gccSquadAnalysis\"><div class=\"gccSquadOverview\"><div><strong>'+(fit.length?Math.round(profile.overall):'—')+'</strong><span>Overall</span></div><p><b>'+fit.length+' fit '+(fit.length===1?'player':'players')+'</b>'+(fit.length<11?'<span>'+ (11-fit.length)+' short of a full XI</span>':'')+'</p></div>'+\n    (priorities.length?'<section class=\"gccSquadPriorities\"><h3>Lowest ratings</h3><ul>'+priorities.map(({label,value})=>'<li><span>'+esc(label)+'</span><b>'+value+'</b></li>').join('')+'</ul></section><div class=\"gccSquadRatings\">'+groups.map(([heading,keys])=>'<section><h3>'+heading+'</h3><dl>'+lines(keys)+'</dl></section>').join('')+'</div>':'<p class=\"gccSquadEmpty\">'+(squad?'Pick a player to start evaluating your squad.':'Select a player to start evaluating your XI.')+'</p>')+'</section>';\n  }\n  const cover=fit.length<11?");
content = content.replace('</body></html>', "<style id=\"gcc-squad-analysis\">\n#g8app .gccSquadAnalysis,#g8dialog .gccSquadAnalysis{\n background:var(--gcc-panel);color:var(--gcc-text);border-radius:8px;padding:16px;font-variant-numeric:tabular-nums;\n}\n.gccSquadOverview{display:flex;align-items:center;gap:16px;padding-bottom:12px;border-bottom:1px solid var(--gcc-line)}\n.gccSquadOverview>div{display:grid;line-height:1.15;min-width:64px}\n.gccSquadOverview strong{font-size:2rem}\n.gccSquadOverview span{display:block;font-size:.85rem}\n.gccSquadOverview p,.gccSquadEmpty{margin:0;color:inherit}\n.gccSquadAnalysis .gccSquadPriorities{margin:14px 0}\n#g8dialog .gccSquadAnalysis h3,#g8app .gccSquadAnalysis h3{color:var(--gcc-text)!important;font-size:1rem!important;margin:0 0 6px!important}\n.gccSquadPriorities ul{list-style:none;margin:0;padding:8px 10px;background:var(--gcc-raised);border-radius:4px}\n.gccSquadPriorities li{display:flex;justify-content:space-between;gap:8px;padding:3px 0}\n.gccSquadRatings{display:grid;gap:12px}\n.gccSquadRatings dl{margin:0}\n.gccSquadRatings dl>div{display:grid;grid-template-columns:minmax(0,1fr) minmax(65px,40%);align-items:center;gap:8px;padding:5px 0;border-top:1px solid var(--gcc-line)}\n.gccSquadRatings dt{overflow-wrap:anywhere}\n.gccSquadRatings dd{display:grid;grid-template-columns:minmax(0,1fr) 3ch;gap:8px;align-items:center;margin:0;text-align:right}\n.gccSquadRatings meter{width:100%;height:10px}\n.gccSquadRatings meter::-webkit-meter-bar{background:var(--gcc-inset);border:0;border-radius:2px}\n.gccSquadRatings meter::-webkit-meter-optimum-value{background:#89503a}\n.gccSquadEmpty{margin-top:12px}\n</style></body></html>");
patchOnce("remove superseded XI analysis markup", "  const cover=fit.length<11?(squad?'Not enough fit players':'The XI is short'):(squad?'From the squad':'Your XI');\n  const row=(key,label)=>{const value=Math.round(profile[key]||0);return `<div class=\"g8analysisrow\" data-matchup=\"${key}\"><span>${esc(label)}</span><strong style=\"--rating-color:${X.ratingTone(value)}\">${value}</strong></div>`;};\n  const ranked=X.phases.map(([k,l])=>({k,l,v:Math.round(profile[k]||0)})).sort((a,b)=>a.v-b.v||a.l.localeCompare(b.l)),show=ranked.slice(0,3),rest=ranked.slice(3),lines=list=>list.map(x=>row(x.k,x.l)).join('');\n  return `<section class=\"g8teamread g8roleboard g8simpleanalysis\"><div class=\"g8roleboardhead\"><span class=\"g8eyebrow\">${squad?'FROM THE SQUAD':'YOUR XI'}</span><div class=\"g8teamrating\" style=\"--rating-color:${fit.length?X.ratingTone(profile.overall):'#c4d7e5'}\"><strong>${fit.length?Math.round(profile.overall):'—'}</strong><span>Overall</span></div><b class=\"g8coverread\">${cover}</b></div><div class=\"g8analysisgrid\"><section class=\"g8analysissection\"><h3>Where the side is short</h3><div class=\"g8analysistiles\">${lines(show)}</div></section></div>${rest.length?X.disclosure('The rest of the reading',`<div class=\"g8analysistiles\">${lines(rest)}</div>`):''}</section>`;\n", "");
patchOnce("expose XI actions below the batting order", "<div class=\"gccuiOrderTools\">${X.disclosure('Order & selection tools',btn('Natural order','naturalOrder',[],'g8ghost',swap)+btn('Clear XI','clearXI',[],'g8danger',swap))}</div>", "<footer class=\"gccuiOrderTools\" aria-label=\"Batting order and selection\">${btn('Natural order','naturalOrder',[],'g8ghost',swap||s.xi.length<2)}${btn('Clear XI','clearXI',[],'g8danger',swap||!s.xi.length)}</footer>");
content = content.replace('</body></html>', "<style id=\"gcc-xi-compact\">\n#g8app#g8app .gccuiSelection :is(.gccuiOrderRow,.gccuiBenchRow){\n  gap:4px 8px;padding:4px 8px;min-height:54px;\n}\n#g8app#g8app .gccuiSelection .gccuiRosterName{gap:2px;justify-content:center;min-height:44px}\n#g8app#g8app .gccuiSelection .gccuiRosterName b{line-height:1.15}\n#g8app#g8app .gccuiSelection :is(.gccuiOrderRow,.gccuiBenchRow)>.gccuiRating{align-self:center}\n#g8app#g8app .gccuiSelection .gccuiRosterActions{gap:4px;padding:0}\n#g8app#g8app .gccuiSelection .gccuiArrows{gap:2px}\n#g8app#g8app .gccuiSelection :is(.gccuiBenchRow>.g8button,.gccuiRosterActions .g8button){\n  min-height:44px;padding:0 7px!important;box-shadow:none!important;\n}\n#g8app#g8app .gccuiSelection .gccuiOrderTools{\n  display:flex;flex-wrap:wrap;gap:8px;padding:8px;border-top:1px solid var(--ui-rule);\n}\n#g8app#g8app .gccuiSelection .gccuiOrderTools .g8button{margin:0;min-height:44px}\n@media(min-width:390px){\n  #g8app#g8app#g8app .gccuiSelection .gccuiOrderRow{grid-template-columns:20px minmax(0,1fr) 30px auto!important}\n  #g8app#g8app#g8app .gccuiSelection .gccuiRosterActions{grid-column:4!important}\n  #g8app#g8app#g8app .gccuiSelection.gccuiSwapping .gccuiOrderRow{grid-template-columns:20px minmax(0,1fr) 30px!important}\n}</style></body></html>");
content = content.replace('</body></html>', "<style id=\"gcc-matchday-guide\">\n/* Matchday guide and Match Preview share the same surface and disclosure. */\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]){--guide-paper:var(--gcc-panel);--guide-ink:var(--gcc-text);--guide-rule:var(--gcc-line);--guide-turf:var(--gcc-raised);--guide-weather:var(--gcc-inset);}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8disclosure{\n  margin:0!important;padding:0!important;background:transparent!important;border:0!important;border-top:var(--guide-divider-top,0)!important;border-bottom:var(--guide-divider-bottom,0)!important;border-radius:0!important;\n}\n#g8app#g8app#g8app .gccuiMatchdayInfo .g8disclosure:not(:last-child){--guide-divider-bottom:1px solid var(--guide-rule)}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8disclosure{--guide-divider-top:1px solid var(--guide-rule)}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8disclosure>summary{\n  margin:0!important;padding:6px 0!important;min-height:44px;color:var(--guide-ink)!important;background:transparent!important;\n}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8disclosure>summary>span{color:inherit!important}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8disclosurebody{padding:0 0 8px!important}\n#g8app#g8app#g8app .gccuiMatchdayInfo{\n  \n  background:var(--guide-paper)!important;color:var(--guide-ink);border-color:var(--guide-rule)!important;\n}\n#g8app#g8app#g8app .gccuiMatchdayInfo>.gccuiPanelHead{\n  min-height:0;padding:8px 12px;gap:8px;background:var(--guide-turf)!important;border:0;color:var(--guide-ink);\n}\n#g8app#g8app#g8app .gccuiMatchdayInfo>.gccuiPanelHead :is(h2,.g8button){color:var(--guide-ink)!important}\n#g8app#g8app#g8app .gccuiMatchdayInfo>.gccuiPanelHead .g8button{background:transparent!important;min-height:44px;box-shadow:none!important}\n#g8app#g8app#g8app .gccuiMatchdayInfo>div{padding:0 12px}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8conditioncards{grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:6px}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8conditionread{\n  margin:0!important;padding:8px;gap:5px;border-color:var(--guide-rule)!important;background:var(--guide-turf)!important;color:var(--guide-ink);\n}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8conditionread>div:first-child{flex-direction:row;justify-content:space-between;flex-wrap:wrap;gap:4px;text-align:left}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8conditionread :is(b,strong,.g8conditionends,.g8conditionends span){color:var(--guide-ink)!important}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8conditionread strong{padding:0;border:0;background:transparent;font-size:.8rem}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) :is(.g8groundinterpretation,.g8weatherread,.g8rulenote){\n  margin:6px 0 0!important;padding:8px!important;background:transparent!important;border:0!important;\n}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8rulenote{margin-top:0!important;padding-left:0!important}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) .g8weatherread{background:var(--guide-weather)!important}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) :is(.g8groundinterpretation,.g8weatherread,.g8rulenote) :is(h3,strong,p){color:var(--guide-ink)!important}\n:is(#g8app#g8app#g8app .gccuiMatchdayInfo,#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]) :is(.g8groundinterpretation,.g8weatherread,.g8rulenote) p{margin:3px 0 0!important}\n</style></body></html>");
patchOnce("repeated match preview copy","XI ability, including fitness. Fitness included. The pitch still has a say.","XI ratings include player fitness.");
patchOnce("duplicate match preview eyebrow","<section class=\"g8matchread\"><span class=\"g8eyebrow\">THE CRICKET MATCHUP</span>","<section class=\"g8matchread\">");
content = content.replace('</body></html>', "<style id=\"gcc-match-preview\">\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"]{--gcc-dialog-body-bg:var(--guide-paper);--gcc-dialog-body-fg:var(--guide-ink);color:var(--guide-ink);background:var(--guide-paper)!important;border-color:var(--guide-rule)!important;padding:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8modalhead{padding:8px 12px!important;background:var(--guide-turf)!important;color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8modalhead :is(h2,.g8eyebrow,.g8dialogclose){color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8modalbody{padding:10px 12px!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8preflight{margin:0 0 6px!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewround{color:var(--guide-ink)!important;margin:0 0 6px!important;padding:0!important;border:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewteams{gap:6px!important;margin:0 0 6px!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewside{grid-template-columns:36px minmax(0,1fr)!important;gap:2px 8px!important;padding:6px 8px!important;background:var(--preview-club)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewside>.g8badge{width:34px!important;min-width:34px!important;height:38px!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewside :is(h3,span:last-child){color:var(--preview-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewside h3{font-size:1rem!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewversus{color:var(--guide-ink)!important;font-size:.85rem}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewvenue{margin:0!important;padding:8px!important;background:var(--guide-weather)!important;border:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewvenue :is(h3,p,span){color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewvenue h3{font-size:1rem!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewvenue>span:last-child{background:transparent!important;border:0!important;padding:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyLayer{margin:8px 0 0!important;padding:8px!important;border:1px solid var(--guide-rule)!important;background:var(--guide-turf)!important;color:var(--guide-ink)}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyLayer header{margin:0 0 6px}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyLayer h3{color:var(--guide-ink)!important;font-size:1rem!important;margin:0}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyGrid{gap:6px}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyGrid label{min-width:0;padding:0!important;background:transparent!important;border:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyGrid :is(span,select){color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyGrid select{min-height:44px;width:100%;min-width:0;background:var(--guide-paper)!important;border-color:var(--guide-rule)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8preflightactions{margin-top:8px}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8preflightactions>.g8ghost{background:transparent!important;color:var(--guide-ink)!important;box-shadow:none!important;border-color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewxi{gap:0 12px}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewxi li{gap:6px;padding:5px 2px!important;background:transparent!important;border:0!important;border-bottom:1px solid var(--guide-rule)!important;border-radius:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewxi :is(span,b,small){color:var(--guide-ink)!important;margin:0}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8matchread{margin:0!important;padding:0!important;background:transparent!important;border:0!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8duel{padding:6px 0!important;color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8duelbars{gap:3px;margin-top:4px}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8previewrating>b{color:var(--guide-ink)!important}\n#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .g8matchread .g8fine{color:var(--guide-ink)!important;margin:6px 0 0!important}\n@media(max-width:500px){#g8dialog#g8dialog#g8dialog[data-prompt=\"prepare\"] .gccuiCaptaincyGrid{grid-template-columns:1fr}}\n</style></body></html>");
patchOnce("night palette variables", "  --gcc-ground:#050d16;\n  --gcc-panel:#0c1a28;\n  --gcc-raised:#132840;\n  --gcc-inset:#07131e;\n  --gcc-line:#27445f;\n  --gcc-muted:#a3b8c8;\n  --gcc-text:#eef5fa;", "  --gcc-ground:#17141a;\n  --gcc-panel:#252129;\n  --gcc-raised:#342d39;\n  --gcc-inset:#1c1820;\n  --gcc-line:#796b82;\n  --gcc-muted:#d0c4d2;\n  --gcc-text:#f5eef6;");
patchOnce("late action palette", ":root{--gcc-action:#7fe0ee;--gcc-action-ink:#071827;--gcc-brand:#ed7547;--gcc-panel:#10263a;--gcc-rule:#365667}", ":root{--gcc-action:#f2b777;--gcc-action-ink:#382219;--gcc-brand:#ed7547;--gcc-rule:#796b82}");
patchOnce("theme scrollbar", "scrollbar-color:#2b4a66 #07131e", "scrollbar-color:var(--gcc-line) var(--gcc-inset)");
patchOnce("signing day palette", "background:#10263a!important;border-color:#365667!important;color:#a9cfd7!important", "background:var(--gcc-raised)!important;border-color:var(--gcc-line)!important;color:var(--gcc-muted)!important");
patchOnce("signing focus palette", "background:#122b3c!important;border-color:#365667!important", "background:var(--gcc-raised)!important;border-color:var(--gcc-line)!important");
patchOnce("signing day depth", "box-shadow:0 3px 0 #347887!important", "box-shadow:0 3px 0 #704123!important");
patchOnce("form control surface", "input,#g8stage#g8stage#g8stage select{background:#07131e!important", "input,#g8stage#g8stage#g8stage select{background:var(--gcc-inset)!important");
patchOnce("header navy gradient","background:linear-gradient(180deg,rgba(9,22,35,.94),rgba(7,17,28,.82))!important","background:var(--gcc-panel)!important");
patchOnce("flat header edge","border-bottom:2px solid var(--vx-glow)!important;\n  box-shadow:0 10px 30px -14px color-mix(in srgb,var(--vx-glow) 70%,transparent)","border-bottom:1px solid var(--gcc-line)!important;\n  box-shadow:none");
patchOnce("career ribbon surface","background:linear-gradient(180deg,rgba(19,40,64,.8),rgba(9,20,32,.95))!important","background:var(--gcc-panel)!important");
patchOnce("XI status surface","background:linear-gradient(180deg,rgba(19,40,64,.85),rgba(9,20,32,.95))!important","background:var(--gcc-panel)!important");
patchOnce("primary button surface","background:var(--gcc-action)!important;border-color:var(--gcc-action)!important;color:var(--gcc-action-ink)!important;\n  box-shadow:0 3px 0 #704123!important","background:var(--felt)!important;border-color:var(--felt-dk)!important;color:var(--cream)!important;\n  box-shadow:0 3px 0 var(--felt-dk)!important");
patchOnce("primary hover surface","background:#b4f3f7!important;border-color:#b4f3f7!important;color:#071827!important","background:var(--felt-hi)!important;border-color:var(--felt-dk)!important;color:var(--cream)!important");
patchOnce("live match surface","background:linear-gradient(180deg,rgba(19,40,64,.75),rgba(7,19,30,.97))!important","background:var(--gcc-panel)!important");
patchOnce("single waiting label","waiting?'Innings to come':'Innings complete'","waiting?'':'Innings complete'");
patchOnce("omit empty innings detail","<span>${active?`${overText} overs","${waiting?'':`<span>${active?`${overText} overs");
patchOnce("close innings detail","waiting?'':'Innings complete'}</span>","'Innings complete'}</span>`}");
patchOnce("optional chase equation","<p class=\"gccuiLiveEquation\">${esc(context)}</p>","${context?`<p class=\"gccuiLiveEquation\">${esc(context)}</p>`:''}");
patchOnce("skip repeated first innings copy","inningsComplete?'Innings closed.':'Batting first.'","inningsComplete?'Innings closed.':''");
patchOnce("condense end of over","const currentText=f?.kind==='notice'?f.text:","const currentText=f?.type==='overEnd'&&last?`End of over ${last.over}`:f?.kind==='notice'?f.text:");
patchOnce("remove repeated feed copy","<h2>Over by over <small>Latest first</small></h2>","<h2>Over by over</h2>");
patchOnce("remove full over footer","<footer>${row.legal===6?'Over complete':`${row.legal} of 6 legal balls`}</footer>","${row.legal===6?'':`<footer>${row.legal} of 6 legal balls</footer>`}");
patchOnce("remove repeated live venue","</div><p class=\"g8fine\">${esc(r.home.ground)}</p></section></div>","</div></section></div>");
content = content.replace('</body></html>', "<style id=\"gcc-live-compact\">\n#g8app#g8app#g8app .gcc-broadcast{background:var(--gcc-panel)!important;border:1px solid var(--gcc-line)!important;border-radius:8px;box-shadow:none!important;color:var(--gcc-text)}\n#g8app .gcc-broadcast .gccuiLiveScoreboard{padding:8px 10px;border-radius:0}\n#g8app .gcc-broadcast .gccuiLiveSide{gap:8px;padding:6px 8px}\n#g8app .gcc-broadcast .gccuiLiveSide>div{grid-template-rows:auto auto;row-gap:2px}\n#g8app#g8app#g8app .gcc-broadcast .gccuiLiveSide>div>strong{font-size:clamp(1.4rem,3vw,2rem)!important}\n#g8app#g8app#g8app .gcc-broadcast .gccuiLiveSide>div>strong.gccuiWaitingScore{font:.8rem/1.3 var(--vx-body)!important}\n#g8app#g8app#g8app .gcc-broadcast .g8playbackcontrols{margin:0;padding:4px 10px!important;border-block:1px solid var(--gcc-line)!important}\n#g8app .gcc-broadcast .g8playbackcontrols>.g8actions{display:flex;gap:4px 6px;width:100%}\n#g8app#g8app#g8app .gcc-broadcast .g8playbackcontrols .g8button{min-width:0;min-height:44px;padding-inline:8px!important;box-shadow:none!important}\n#g8app#g8app#g8app .gcc-broadcast .gcc-livegrid{border:0;border-radius:0;background:var(--gcc-panel)!important}\n#g8app#g8app#g8app .gcc-broadcast :is(.gcc-delivery,.gcc-crease){padding:10px;border-width:1px}\n#g8app#g8app#g8app .gcc-broadcast .gcc-moment{min-height:0;padding:8px;gap:8px;border-radius:4px!important;animation:none!important;box-shadow:none!important}\n#g8app#g8app#g8app .gcc-broadcast .gcc-moment .gcc-event{flex:0 0 auto;min-width:24px;font-size:1.15rem!important;text-shadow:none!important}\n#g8app#g8app#g8app .gcc-broadcast .gcc-moment h2{font-size:1rem!important;text-wrap:pretty;overflow-wrap:anywhere}\n#g8app#g8app#g8app .gcc-broadcast .gcc-currentover{margin-top:6px}\n#g8app .gcc-broadcast .gcc-currentover>div{gap:4px;margin-top:4px}\n#g8app .gcc-broadcast :is(.gcc-currentover,.g8overdeliveries) span{display:inline-grid;place-items:center;min-width:24px;height:24px;min-height:24px;padding:0 4px;border:1px solid transparent;border-radius:4px;background:var(--gcc-raised);font-size:.8rem;font-weight:800;line-height:1}\n#g8app#g8app#g8app .gcc-broadcast .gcc-crease table :is(th,td){padding:4px!important}\n#g8app#g8app#g8app .gcc-broadcast .gcc-bowler{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;align-items:center;margin-top:6px;padding:6px 0 0;background:transparent;border:0;border-top:1px solid var(--gcc-line)}\n#g8app .gcc-broadcast .gcc-bowler>.g8eyebrow{grid-column:1/-1}\n#g8app .gcc-broadcast .gcc-bowler h3{margin:0;font-size:.9rem;overflow-wrap:anywhere}\n#g8app .gcc-broadcast .gcc-bowler strong{font-size:1rem;white-space:nowrap}\n#g8app .gcc-broadcast .gcc-history{padding:8px 10px;background:transparent;border:0;border-radius:0;border-top:1px solid var(--gcc-line);box-shadow:none}\n#g8app .gcc-broadcast .g8overfeed{border:0}\n#g8app .gcc-broadcast .g8overfeed>h2{margin-bottom:4px;font-size:1rem}\n#g8app .gcc-broadcast .g8overrow{padding:6px 0!important;margin:0!important;border:0!important;border-top:1px solid var(--gcc-line)!important;border-radius:0;background:transparent!important}\n#g8app .gcc-broadcast .g8overrow header{padding:0;gap:4px 8px}\n#g8app .gcc-broadcast .g8overdeliveries{margin:4px 0 0;gap:4px}\n</style></body></html>");
content = content.replace('</body></html>', '<style id="gcc-review-contrast">#g8app#g8app#g8app .gccuiReview .g8sheet:not(.g8seasonstars):not(.g8seasonread)>.g8eyebrow,#g8app#g8app#g8app .gccuiReview .g8sheet:not(.g8seasonstars) .g8contributors .g8eyebrow{color:#74351e!important}#g8app#g8app#g8app .g8seasonstars .g8eyebrow,#g8app#g8app#g8app .g8seasonread .g8eyebrow{color:var(--gcc-muted)!important}</style></body></html>');
patchOnce("shared dialog body",".g8modalbody{background:#292b28}","");
patchOnce("shared dialog body",".g8modalbody{background:#2b302c}","");
patchOnce("shared dialog body",".g8modalbody{background:#1c243e;padding:1.2rem}",".g8modalbody{padding:1.2rem}");
patchOnce("shared dialog body","#g8dialog,#g8dialog .g8modalbody{background:#182036;border-color:#758778}","#g8dialog{background:#182036;border-color:#758778}#g8dialog .g8modalbody{border-color:#758778}");
patchOnce("shared dialog body","#g8dialog .g8modalbody:has(>.g8guide){background:#182037}","");
patchOnce("shared dialog body","#g8dialog .g8modalbody{background:var(--gcc-inset)!important;color:var(--gcc-text)!important}","#g8dialog .g8modalbody{background:var(--gcc-dialog-body-bg,var(--gcc-inset))!important;color:var(--gcc-dialog-body-fg,var(--gcc-text))!important}");
patchOnce("retire legacy preview disclosure","#g8dialog#g8dialog#g8dialog summary{background:linear-gradient(180deg,#143048,#0e2236)","#g8dialog#g8dialog#g8dialog summary:not(:where([data-prompt=\"prepare\"] .g8disclosure>summary)){background:linear-gradient(180deg,#143048,#0e2236)");
patchOnce("retire legacy preview disclosure","#g8dialog#g8dialog#g8dialog details[open]>summary{border-bottom-left-radius:0","#g8dialog#g8dialog#g8dialog details[open]>summary:not(:where([data-prompt=\"prepare\"] .g8disclosure>summary)){border-bottom-left-radius:0");
patchOnce("retire legacy preview disclosure","#g8dialog#g8dialog#g8dialog details{background:rgba(0,0,0,.18)","#g8dialog#g8dialog#g8dialog details:not(:where([data-prompt=\"prepare\"] .g8disclosure)){background:rgba(0,0,0,.18)");
patchOnce("remove superseded row and table declarations","#g8app .gccui .gccuiOrderRow{display:grid;grid-template-columns:28px minmax(0,1fr) 36px auto;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid var(--ui-rule);background:var(--gcc-panel);min-height:90px}","#g8app .gccui .gccuiOrderRow{display:grid;grid-template-columns:28px minmax(0,1fr) 36px auto;align-items:center;border-bottom:1px solid var(--ui-rule);background:var(--gcc-panel)}");
patchOnce("remove superseded row and table declarations","#g8app .gccui .gccuiBenchRow{display:grid;grid-template-columns:24px minmax(0,1fr) 36px auto;gap:12px;align-items:center;min-height:90px;padding:14px 16px;border-bottom:1px solid var(--ui-rule);background:var(--gcc-panel)}","#g8app .gccui .gccuiBenchRow{display:grid;grid-template-columns:24px minmax(0,1fr) 36px auto;align-items:center;border-bottom:1px solid var(--ui-rule);background:var(--gcc-panel)}");
patchOnce("remove superseded row and table declarations","#g8app .gccuiSelection .gccuiOrderRow,#g8app .gccuiSelection .gccuiBenchRow{min-height:88px;padding:10px 12px}","");
patchOnce("remove superseded row and table declarations","#g8app .gccui .gccuiOrderRow{padding:14px;gap:10px}","");
patchOnce("remove superseded row and table declarations","#g8app .gccui .gccuiBenchRow{grid-template-columns:minmax(0,1fr) 30px auto;gap:10px;padding:14px}","#g8app .gccui .gccuiBenchRow{grid-template-columns:minmax(0,1fr) 30px auto}");
patchOnce("remove superseded row and table declarations","grid-template-columns:20px minmax(0,1fr) 36px;gap:6px 8px;padding:10px;min-height:0","grid-template-columns:20px minmax(0,1fr) 36px");
patchOnce("remove superseded row and table declarations","#g8app .g8managerow,#g8app .gccuiPickedPlayer,#g8app .gccuiBenchRow{min-height:0!important}","#g8app .g8managerow,#g8app .gccuiPickedPlayer{min-height:0!important}");
patchOnce("remove superseded row and table declarations","#g8app#g8app#g8app .gcc-broadcast .gcc-crease table :is(th,td) { padding-block:7px!important; }","");
patchOnce("remove superseded row and table declarations","#g8app#g8app#g8app .gcc-crease table th{letter-spacing:.1em;text-transform:uppercase;font-size:.72rem;color:var(--gcc-muted)}","#g8app#g8app#g8app .gcc-crease table thead th{letter-spacing:.1em;text-transform:uppercase;font-size:.72rem;color:var(--gcc-muted)}");
patchOnce("remove superseded row and table declarations","#g8dialog .gcc-scoreinnings .g8table thead th{background:#3b3b3b!important}","");
patchOnce("remove superseded row and table declarations","#g8dialog .gcc-scoreinnings .g8table thead th{background:#3c3c3c!important;color:#f1f4f5!important;font-size:12px!important;padding:11px 10px!important}","");
patchOnce("remove superseded row and table declarations","background:linear-gradient(180deg,#17344f,#0f2438)!important;color:#bcd0de!important;","background:var(--gcc-raised)!important;color:var(--gcc-text)!important;");
patchOnce("retire ordinary delivery chip", "#g8app#g8app#g8app .gcc-currentover>div span,#g8app#g8app#g8app .gcc-history .g8overdeliveries span{\n  display:inline-grid;place-items:center;min-width:2.3rem;height:2.3rem;border-radius:50%!important;\n  background:#1b3249!important;border:1px solid #365675!important;font-weight:800;margin-right:.3rem}", "");
patchOnce("retire bowler gradient card", "#g8app#g8app#g8app .gcc-bowler{background:linear-gradient(180deg,var(--gcc-raised),var(--gcc-panel))!important;\n  border:1px solid var(--gcc-line)!important;border-top:3px solid #f0c15a!important;border-radius:8px}\n#g8app#g8app#g8app .gcc-bowler strong{font-family:var(--vx-display);font-size:2rem}", "");
patchOnce("retire history frame", "#g8app#g8app#g8app .gcc-history{background:rgba(7,19,30,.7)!important;border:1px solid var(--gcc-line)!important;border-radius:12px;overflow:hidden}\n#g8app#g8app#g8app .gcc-history>*{background-color:transparent!important}\n#g8app#g8app#g8app .gcc-history .g8overrow,#g8app#g8app#g8app .gcc-history article,#g8app#g8app#g8app .gcc-history li{background:rgba(255,255,255,.04)!important;\n  border:1px solid var(--gcc-line)!important;border-radius:8px}", "");
patchOnce("retire charcoal bowler card", "#g8app .gcc-bowler{background:var(--gcc-raised)!important;color:var(--gcc-text)!important;border:2px solid var(--gcc-line)!important;border-top:4px solid #e0b568!important}", "#g8app .gcc-bowler{color:var(--gcc-text)!important}");
patchOnce("draft card palette", "background:linear-gradient(180deg,#14304a 0%,#0a1826 62%)!important;", "background:var(--gcc-panel)!important;");
patchOnce("elite draft card palette", "background:linear-gradient(180deg,#4d3a12 0%,#1a2638 38%,#0a1826 100%)!important;", "background:var(--gcc-panel)!important;");
patchOnce("worm surface palette", "#g8app#g8app#g8app .gcc-worm{background:rgba(7,19,30,.75)!important;border:1px solid var(--gcc-line)!important;border-radius:12px!important}", "#g8app#g8app#g8app .gcc-worm{border:1px solid var(--gcc-line)!important;border-radius:12px!important}");
patchOnce("retire dead manage squad navy", "#g8app#g8app#g8app .g8manageworkspace{\n  background:linear-gradient(180deg,rgba(19,40,64,.55),rgba(9,20,32,.92))!important;\n  border:1px solid var(--gcc-line)!important;border-radius:14px;box-shadow:0 24px 50px -34px #000}", "#g8app#g8app#g8app .g8manageworkspace{border:1px solid var(--gcc-line)!important;border-radius:14px;box-shadow:0 24px 50px -34px #000}");
patchOnce("manage row palette", "background:linear-gradient(90deg,color-mix(in srgb,var(--rc,#8ab4d8) 13%,#0d1c2c),#0b1826 58%)!important;", "background:var(--gcc-panel)!important;");
patchOnce("manage rating plate palette", "background:linear-gradient(180deg,color-mix(in srgb,var(--rc,#8ab4d8) 24%,#0d1c2c),#0a1522)!important;", "background:var(--gcc-inset)!important;");

patchOnce("disclosure marker", ".g8disclosure>summary>span{font-size:1.4rem;color:#a4a8a1}", ".g8disclosure>summary>span{font-size:0;color:currentColor}");
patchOnce("disclosure marker open", ".g8disclosure[open]>summary>span{transform:rotate(45deg)}", ".g8disclosure[open]>summary>span{transform:rotate(225deg)}");
patchOnce("disclosure marker box", ".g8disclosure>summary>span{display:grid;place-items:center;flex:0 0 1.4rem;width:1.4rem;height:1.4rem;line-height:1}", ".g8disclosure>summary>span{display:block;flex:0 0 .45rem;width:.45rem;height:.45rem;margin-top:.15rem;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg);line-height:0}");
patchOnce("disclosure plus text", '<span aria-hidden="true">+</span>', '<span aria-hidden="true"></span>');
patchOnce("pick guide plus", ".g8pickguide summary::before{content:'+';margin-right:.65rem}.g8pickguide[open] summary::before{content:'−'}", ".g8pickguide summary::before{content:'';width:.45rem;height:.45rem;margin-right:.65rem;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg)}.g8pickguide[open] summary::before{transform:rotate(225deg)}");
patchOnce("disclosure frame", ".g8disclosure{margin:1rem 0 0;border:1px solid #5068b0;border-radius:8px;background:#1c243e;padding:0 .9rem;overflow-wrap:anywhere}", ".g8disclosure{margin:.5rem 0 0;border:1px solid var(--gcc-line);border-radius:8px;padding:0 12px;overflow-wrap:anywhere}");
patchOnce("disclosure body padding", ".g8disclosure>summary>span{color:#f1f5ff}.g8disclosurebody{padding:.1rem 0 1rem}", ".g8disclosure>summary>span{color:currentColor}.g8disclosurebody{padding:0 0 .35rem}");
patchOnce("dialog disclosure gradient", '#g8dialog#g8dialog#g8dialog summary:not(:where([data-prompt="prepare"] .g8disclosure>summary)){background:linear-gradient(180deg,#143048,#0e2236)', '#g8dialog#g8dialog#g8dialog summary:not(.g8disclosure>summary){background:linear-gradient(180deg,#143048,#0e2236)');
patchOnce("dialog disclosure open edge", '#g8dialog#g8dialog#g8dialog details[open]>summary:not(:where([data-prompt="prepare"] .g8disclosure>summary)){border-bottom-left-radius:0', '#g8dialog#g8dialog#g8dialog details[open]>summary:not(.g8disclosure>summary){border-bottom-left-radius:0');
patchOnce("dialog disclosure fill", '#g8dialog#g8dialog#g8dialog details:not(:where([data-prompt="prepare"] .g8disclosure)){background:rgba(0,0,0,.18)', '#g8dialog#g8dialog#g8dialog details:not(.g8disclosure){background:rgba(0,0,0,.18)');
patchOnce("phase tiles", ".g8phasetile{display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:.35rem;padding:.6rem .25rem;background:#232d4d;border:1px solid #5b72b6;border-radius:5px;text-align:center;min-width:0}", ".g8phasetile{display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:.35rem;padding:.6rem .25rem;background:var(--gcc-inset);border:1px solid var(--gcc-line);border-radius:5px;text-align:center;min-width:0}");
patchOnce("skill card fill", ".g8skillcategory{min-width:0;background:#282a27;border:1px solid #4c504b;border-radius:8px;padding:1rem}", ".g8skillcategory{min-width:0;padding:0 0 12px}");
patchOnce("skill card accent", ".g8skillcategory{--skillaccent:#cbcfc7;border-top:3px solid var(--skillaccent)}", ".g8skillcategory{--skillaccent:#cbcfc7}");
patchOnce("skill card charcoal", ".g8skillcategory,.g8compareidentities>section,.g8comparemetrics,.g8groundbands>div,.g8clubpriorities li,.g8developmentrow .g8skillchanges li{background:#333532;border-color:#767a73}", ".g8compareidentities>section,.g8comparemetrics,.g8groundbands>div,.g8clubpriorities li,.g8developmentrow .g8skillchanges li{background:#333532;border-color:#767a73}");
patchOnce("skill card navy", ".g8skillcategory{background:#1f2946;border-color:#5970b5}", "");
patchOnce("skill groups one column", "#g8dialog[data-prompt=player] .gccuiFullSkills .g8scoutcategories{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}", "#g8dialog[data-prompt=player] .gccuiFullSkills .g8scoutcategories{display:grid!important;grid-template-columns:1fr;gap:0}");
patchOnce("skill groups no squares", "#g8dialog[data-prompt=player] .gccuiFullSkills .g8skillcategory{background:var(--gcc-panel)!important;border:1px solid var(--gcc-line)!important;border-top:3px solid var(--gcc-accent)!important;box-shadow:none!important}", "#g8dialog[data-prompt=player] .gccuiFullSkills .g8skillcategory{background:transparent!important;border:0!important;border-bottom:1px solid var(--gcc-line)!important;border-radius:0!important;box-shadow:none!important}");
patchOnce("note inside disclosure", "#g8stage .g8fixturecard,#g8stage .g8rulenote,#g8stage .g8decisionbar", "#g8stage .g8fixturecard,#g8stage .g8decisionbar");
patchOnce("note inside disclosure panel", "#g8app :is(.g8disclosure,.g8rulenote,.g8conditionread,.g8groundinterpretation,.g8weatherread,.g8scoutsummary,.g8scoutability,.g8scoutoutlook,.g8analysissection),#g8dialog :is(.g8disclosure,.g8rulenote,.g8conditionread,.g8groundinterpretation,.g8weatherread,.g8scoutsummary,.g8scoutability,.g8scoutoutlook,.g8analysissection){background:var(--gcc-panel)!important;color:var(--gcc-text)!important;border-color:var(--gcc-line)!important}", "#g8app :is(.g8disclosure,.g8rulenote:not(.g8disclosure .g8rulenote),.g8conditionread,.g8groundinterpretation,.g8weatherread,.g8scoutsummary,.g8scoutability,.g8scoutoutlook,.g8analysissection),#g8dialog :is(.g8disclosure,.g8rulenote:not(.g8disclosure .g8rulenote),.g8conditionread,.g8groundinterpretation,.g8weatherread,.g8scoutsummary,.g8scoutability,.g8scoutoutlook,.g8analysissection){background:var(--gcc-panel)!important;color:var(--gcc-text)!important;border-color:var(--gcc-line)!important}#g8app .g8disclosure .g8rulenote,#g8dialog .g8disclosure .g8rulenote{background:transparent!important;border:0!important;box-shadow:none!important;margin:0!important;padding:8px 0!important;border-radius:0!important;color:var(--gcc-text)!important}#g8app .g8disclosure .g8rulenote :is(strong,p),#g8dialog .g8disclosure .g8rulenote :is(strong,p){color:var(--gcc-text)!important}");
patchOnce("menu panel", ".g8utilitymenu>div{position:absolute;right:0;top:calc(100% + .5rem);z-index:10;display:grid;min-width:190px;padding:.5rem;background:#272926;border:1px solid #535752;border-radius:9px;box-shadow:0 12px 32px #0008}", ".g8utilitymenu>div{position:absolute;right:0;top:calc(100% + .35rem);z-index:10;display:grid;gap:0;min-width:190px;padding:4px;background:var(--gcc-panel);border:1px solid var(--gcc-line);border-radius:8px;box-shadow:0 12px 32px #0008}");
patchOnce("menu rows", ".g8utilitymenu .g8button{justify-content:flex-start;width:100%}", ".g8utilitymenu .g8button{justify-content:flex-start;width:100%;margin:0;background:transparent;border:0;border-radius:4px;box-shadow:none;min-height:40px}");
patchOnce("menu row surface", "#g8hud .g8utilitymenu>div>.g8button{width:100%;margin:0;min-height:44px;box-shadow:none;white-space:normal;overflow-wrap:anywhere}", "#g8hud .g8utilitymenu>div>.g8button{width:100%;margin:0;min-height:40px;padding:8px 10px;background:transparent!important;border:0!important;border-radius:4px;box-shadow:none!important;white-space:normal;overflow-wrap:break-word;color:var(--gcc-text)}");
patchOnce("menu row gap", "#g8hud .g8utilitymenu>div{display:grid;grid-template-columns:minmax(0,1fr);grid-auto-rows:max-content;gap:.6rem;padding:.65rem;", "#g8hud .g8utilitymenu>div{display:grid;grid-template-columns:minmax(0,1fr);grid-auto-rows:max-content;gap:0;padding:4px;");
patchOnce("menu item not a card", "#g8app .g8button,#g8dialog .g8button,#g8app .g8utilitymenu summary{background:var(--gcc-raised)!important;color:var(--gcc-text)!important;border:2px solid var(--gcc-line)!important;border-radius:4px;box-shadow:none!important;font-weight:700}", "#g8app .g8button:not(#g8hud .g8utilitymenu .g8button),#g8dialog .g8button,#g8app .g8utilitymenu summary{background:var(--gcc-raised)!important;color:var(--gcc-text)!important;border:2px solid var(--gcc-line)!important;border-radius:4px;box-shadow:none!important;font-weight:700}");
patchOnce("menu item hover", '#g8hud>nav[aria-label="Game menu"] .g8utilitymenu .g8button:not(:disabled):hover{background:#283763;border-color:#eaf1ff;color:#eaf1ff}', '#g8hud>nav[aria-label="Game menu"] .g8utilitymenu .g8button:not(:disabled):hover{background:var(--gcc-inset)!important;border-color:transparent!important;color:var(--gcc-text)!important}');
patchOnce("menu item hover again", '#g8hud>nav[aria-label="Game menu"] .g8utilitymenu .g8button:not(:disabled):hover{background:#283763;color:#f1f5ff;border-color:#eaf1ff}', '#g8hud>nav[aria-label="Game menu"] .g8utilitymenu .g8button:not(:disabled):hover{background:var(--gcc-inset)!important;color:var(--gcc-text)!important;border-color:transparent!important}');
patchOnce("menu gradient", "#g8app#g8app#g8app .g8utilitymenu>div{background:linear-gradient(180deg,#143048,#0b1b2b)!important;border:1px solid var(--gcc-line)!important;\n  border-radius:12px!important;box-shadow:0 24px 50px -16px #000}", "#g8app .g8utilitymenu>div{border:1px solid var(--gcc-line);border-radius:8px;box-shadow:0 12px 32px #0008}");
patchOnce("menu panel token", "#g8app .g8utilitymenu>div{background:var(--gcc-panel)!important;border-color:var(--gcc-line)!important}", "");
patchOnce("draft filter alignment", "#g8app .gccuiDraft .gccuiFilters{padding:10px 14px;gap:10px}", "#g8app .gccuiDraft .gccuiFilters{padding:8px 16px 10px;gap:10px}");
patchOnce("heading gap", "#g8app .gccui .gccuiHeading{display:flex;align-items:center;gap:16px;padding:0 0 20px;margin:0 0 20px;border-bottom:2px solid var(--ui-rule)}", "#g8app .gccui .gccuiHeading{display:flex;align-items:center;gap:12px;padding:0 0 8px;margin:0 0 12px;border-bottom:1px solid var(--ui-rule)}");
patchOnce("heading gap narrow", "#g8app .gccui .gccuiHeading{gap:12px;padding-bottom:16px;margin-bottom:16px}", "#g8app .gccui .gccuiHeading{gap:12px;padding-bottom:8px;margin-bottom:8px}");
patchOnce("xi name wrap", "#g8app .gccui .gccuiRosterName b{font-size:15px;line-height:1.25;overflow-wrap:anywhere;", "#g8app .gccui .gccuiRosterName b{font-size:15px;line-height:1.25;overflow-wrap:break-word;");
patchOnce("heading wrap", ".g8heading h1{overflow-wrap:anywhere}", ".g8heading h1{overflow-wrap:break-word}");
patchOnce("menu not a glass button", "#g8app#g8app#g8app .g8button{\n  font-family:var(--vx-display)!important;", "#g8app#g8app#g8app .g8button:not(#g8hud .g8utilitymenu .g8button){\n  font-family:var(--vx-display)!important;");
patchOnce("menu not a glass fill", "#g8app#g8app#g8app .g8button:not(.g8primary){\n  background:rgba(255,255,255,.045)!important;color:var(--gcc-text)!important}", "#g8app#g8app#g8app .g8button:not(.g8primary):not(#g8hud .g8utilitymenu .g8button){\n  background:rgba(255,255,255,.045)!important;color:var(--gcc-text)!important}");
patchOnce("menu not a glass hover", "#g8app#g8app#g8app .g8button:not(.g8primary):hover:enabled{\n  background:rgba(255,255,255,.09)!important;border-color:var(--vx-glow)!important;transform:translateY(-2px)}", "#g8app#g8app#g8app .g8button:not(.g8primary):not(#g8hud .g8utilitymenu .g8button):hover:enabled{\n  background:rgba(255,255,255,.09)!important;border-color:var(--vx-glow)!important;transform:translateY(-2px)}");

// Reproduce the reviewed download before applying any new layout work.
const finalReviewBase = '243c05da2dc34ef41c35c7d9a0a8ca213177d348de6fad4155051f6ecfbe5e53';
const finalReviewHash = 'c10b201eebc7765a4852ff62f98f6d70c061c63b2d4ea2734a1cd4242f79441c';
const contentHash = value => crypto.createHash('sha256').update(value).digest('hex');
if (contentHash(content) !== finalReviewBase) {
  throw new Error('Final Review reconciliation base changed. Reconcile the reviewed download again.');
}
const finalReviewEdits = JSON.parse(fs.readFileSync(path.join(__dirname, 'final-review-edits.json'), 'utf8'));
const reviewedParts = [];
let sourceOffset = 0;
for (const [offset, length, replacement] of finalReviewEdits) {
  if (offset < sourceOffset || offset + length > content.length) {
    throw new Error('Invalid Final Review reconciliation offsets.');
  }
  reviewedParts.push(content.slice(sourceOffset, offset), replacement);
  sourceOffset = offset + length;
}
reviewedParts.push(content.slice(sourceOffset));
content = reviewedParts.join('');
if (contentHash(content) !== finalReviewHash) {
  throw new Error('Rebuilt Final Review does not match the reviewed download.');
}
console.log('Reproduced Final Review SHA-256 ' + finalReviewHash);

patchOnce('align club guide headers',
  '#g8dialog#g8dialog#g8dialog .g8clubplan{margin-top:-8px!important}\n',
  '');

patchOnce('player inspect ability text contrast',
  '#g8dialog .g8scoutability{background:#f4f1e3!important;color:#1d2a22!important;border:1px solid #b9b4a0!important;border-radius:4px!important}\n',
  '');

// Scoped layout ideas from the v115 review, adapted to the v117 surfaces.
patchOnce('signing day width', '#g8app#g8app#g8app .g8days{gap:.4rem;margin:0 0 1rem}',
  '#g8app#g8app#g8app .g8days{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:.4rem;margin:0 0 1rem}\n' +
  '#g8app#g8app#g8app .g8days>span{min-width:0;padding-inline:.2rem}');
patchOnce('offseason grid columns',
  '.gccuiOffseasonActions .g8actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important}',
  '.gccuiOffseasonActions .g8actions{display:grid!important;grid-template-columns:var(--offseason-action-columns,1fr 1fr)!important;gap:8px!important}');
patchOnce('tablet title columns', 'width:min(100%,27rem); grid-template-columns:96px minmax(0,1fr)!important;',
  'width:min(100%,27rem); grid-template-columns:var(--home-title-columns,96px minmax(0,1fr))!important;justify-items:var(--home-title-justify,normal);');
patchOnce('tablet title badge', '.g8hero .gccBrandTitle>.gccBrandStart { width:96px!important; }',
  '.g8hero .gccBrandTitle>.gccBrandStart { width:var(--home-title-badge,96px)!important; }');
patchOnce('tablet title wrap', 'font-size:clamp(2rem,3.5vw,2.6rem)!important; white-space:nowrap!important;\n  text-align:left!important;',
  'font-size:clamp(2rem,3.5vw,2.6rem)!important; white-space:var(--home-title-wrap,nowrap)!important;\n  text-align:var(--home-title-align,left)!important;');
const reviewedBreakpoints = `
@media(max-width:520px){
  .gccuiOffseasonActions{--offseason-action-columns:minmax(0,1fr)}
}
@media(min-width:561px) and (max-width:1099px){
  .g8hero .gccBrandTitle{
    --home-title-columns:minmax(0,1fr);
    --home-title-justify:center;
    --home-title-badge:84px;
    --home-title-wrap:normal;
    --home-title-align:center;
  }
}
`;
patchOnce('extend the existing surface breakpoints', '</style>\n</body></html>\n',
  reviewedBreakpoints + '</style>\n</body></html>\n');
// Surgical home and signing-wire fixes; edit the existing declarations after reconciliation.
patchOnce("home rolling format markup", "<p class=\"g8leagueformat\" aria-label=\"League format\">8 clubs · 15-player draft · 19 seasons</p>", "<p class=\"g8leagueformat\"><span class=\"gccFormatRead\">8 clubs, 15-player draft, 19 seasons</span><span class=\"g8formatviewport\" aria-hidden=\"true\"><span class=\"g8formattrack\"><span class=\"gccFormatRun\"><span>8 CLUBS</span><span class=\"gccFormatDot\"></span><span>15-PLAYER DRAFT</span><span class=\"gccFormatDot\"></span><span>19 SEASONS</span><span class=\"gccFormatDot\"></span></span><span class=\"gccFormatRun\"><span>8 CLUBS</span><span class=\"gccFormatDot\"></span><span>15-PLAYER DRAFT</span><span class=\"gccFormatDot\"></span><span>19 SEASONS</span><span class=\"gccFormatDot\"></span></span></span></span></p>");
patchOnce("home rolling format CSS", "  border-radius:0!important; background:none!important; box-shadow:none!important;\n}", "  border-radius:0!important; background:none!important; box-shadow:none!important;\n}\n.gccFormatRead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}\n.g8formatviewport{display:block;min-width:0;overflow:hidden;container-type:inline-size;min-height:1.65em}\n.g8formattrack{display:flex;width:max-content;min-height:1.65em;align-items:center;animation:gccFormatMarquee 20s linear infinite}\n#g8app .g8formattrack>.gccFormatRun{display:flex;flex:0 0 auto;align-items:center;gap:.9em;width:max-content;padding-right:.9em;box-sizing:content-box;white-space:nowrap;letter-spacing:0}\n#g8app .g8formattrack>.gccFormatRun>span:not(.gccFormatDot){flex:none;letter-spacing:.10em}\n.gccFormatDot{flex:none;width:.34em;height:.34em;background:#d6943e;transform:rotate(45deg)}\n@keyframes gccFormatMarquee{from{transform:translateX(-50%)}to{transform:translateX(0)}}\n@media(prefers-reduced-motion:reduce){.g8formatviewport{display:none}.gccFormatRead{position:static;width:auto;height:auto;overflow:visible;clip-path:none;white-space:normal}}");
patchOnce("detach signing wire from paper sheet", "<section class=\"g8sheet g8wirepanel\">", "<section class=\"g8wirepanel\">");
patchOnce("signing wire panel tokens", "#g8app .g8wirepanel{background:var(--gcc-panel)!important;border-color:var(--gcc-line)!important}", "#g8app .g8wirepanel{background:var(--gcc-panel);border:1px solid var(--gcc-line);border-top:4px solid var(--gcc-accent);color:var(--gcc-text)}");
patchOnce("signing wire scrollbar clearance", ".g8wirepanel .g8wire{box-sizing:border-box;width:100%;margin:0;padding:0;flex:1;min-height:12rem}", ".g8wirepanel .g8wire{box-sizing:border-box;width:100%;margin:0;padding:0 .5rem 0 0;flex:1;min-height:12rem;scrollbar-gutter:stable}");
patchOnce("quiet wire surface", "text-align:center;border:1px solid #b9b4a0!important;border-radius:4px;background:#f4f1e3!important;color:#1d2a22}", "text-align:center;border:1px solid var(--gcc-line);border-radius:4px;background:var(--gcc-inset);color:var(--gcc-text)}");
patchOnce("quiet wire heading", "letter-spacing:.04em;text-transform:uppercase;color:#1d2a22}", "letter-spacing:.04em;text-transform:uppercase;color:var(--gcc-text)}");
patchOnce("quiet wire text", "margin-top:.45rem;color:#3a463c;font-size:.9rem;line-height:1.5}", "margin-top:.45rem;color:var(--gcc-text);font-size:.9rem;line-height:1.5}");
patchOnce("quiet wire instruction", "border:1px solid #b9b4a0;border-radius:4px;color:#1d2a22;font-size:.72rem;font-style:normal;font-weight:800;letter-spacing:.12em;text-transform:uppercase}", "border:1px solid var(--gcc-line);border-radius:4px;color:var(--gcc-text);font-size:.72rem;font-style:normal;font-weight:800;letter-spacing:.12em;text-transform:uppercase}");

// Restore reviewed draft fixes after Final Review reconciliation, not before it.
patchOnce("draft fixed header and scroll body", "#g8app .gccuiDraftGrid>.gccuiCompanion{position:sticky;top:calc(var(--gcc-hud-height,170px) + 16px);align-self:start;max-height:calc(100dvh - var(--gcc-hud-height,170px) - 32px);overflow-y:auto;scrollbar-gutter:stable;overscroll-behavior:contain}", "#g8app .gccuiDraftGrid>.gccuiCompanion{position:sticky;top:calc(var(--gcc-hud-height,170px) + 16px);align-self:start;max-height:calc(100dvh - var(--gcc-hud-height,170px) - 32px);display:flex;flex-direction:column;overflow:hidden} #g8app .gccuiDraftGrid .gccuiCompanionBody{min-height:0;overflow-y:auto;scrollbar-gutter:stable;overscroll-behavior:contain}");
patchOnce("draft header full width", "#g8app .gccui .gccuiClubHead{display:flex;align-items:center;gap:14px;padding:20px;background:var(--ui-team);color:var(--club-ink,#fff);border-bottom:2px solid #121719}", "#g8app .gccui .gccuiClubHead{display:flex;flex:none;align-items:center;gap:14px;padding:20px;background:var(--ui-team);color:var(--club-ink,#fff);border-bottom:2px solid #121719;min-width:0;box-sizing:border-box}");
patchOnce("draft body section heading", "#g8app .gccui .gccuiCompanion>.g8sectionhead{display:none!important}", "#g8app .gccui .gccuiCompanionBody>.g8sectionhead{display:none!important}");
patchOnce("draft eliminate competing outer margins", "#g8app .gccui .gccuiCompanion>:not(.gccuiClubHead){margin:16px!important;max-width:calc(100% - 32px)}", "#g8app .gccui .gccuiCompanionBody{display:flex;flex-direction:column;gap:10px;padding:10px;box-sizing:border-box;min-width:0}");
patchOnce("draft consistent body padding", "#g8app .gccuiCompanion>:not(.gccuiClubHead){margin:10px!important;max-width:calc(100% - 20px)!important}", "#g8app .gccuiCompanionBody>*{margin:0!important;min-width:0;max-width:100%!important;flex:none}");
patchOnce("draft body opening", "</header>${roster.length<11?X.draftCompanion()", "</header><div class=\"gccuiCompanionBody\">${roster.length<11?X.draftCompanion()");
patchOnce("draft body closing", ":X.draftCompanion()}</aside>", ":X.draftCompanion()}</div></aside>");
patchOnce("draft sealed order neutral markup", "const orderCard=(c,i,annual,revealed=true)=>`<article data-key=\"order-${i}\" class=\"g8club g8ordercard ${c.abbr===own()?'g8ordermine':''} ${revealed?'':'g8orderhidden'}\" style=\"--accent:${esc(c.c)};--order-ink:${esc(X.clubInk(c))}\"><div class=\"g8orderrank\" ${revealed?'':'aria-hidden=\"true\"'}><span>Pick</span><b>${i+1}</b></div>${badge(c).replace('class=\"g8badge',`${revealed?'':'aria-hidden=\"true\" '}class=\"g8badge`)}<div class=\"g8orderidentity\" ${revealed?'':'aria-hidden=\"true\"'}><h3>${esc(c.name)}</h3>${c.abbr===own()?'<b class=\"g8orderstatus\">YOUR CLUB</b>':''}</div>${revealed?'':`<div class=\"g8ordercover\"><span>Drawing</span><b>${i+1}</b><small>Awaiting draw</small></div>`}</article>`;", "const orderCard=(c,i,annual,revealed=true)=>!revealed?`<article data-key=\"order-${i}\" class=\"g8club g8ordercard g8orderhidden\"><div class=\"g8ordercover\"><span>Drawing</span><b>${i+1}</b><small>Awaiting draw</small></div></article>`:`<article data-key=\"order-${i}\" class=\"g8club g8ordercard ${c.abbr===own()?'g8ordermine':''}\" style=\"--accent:${esc(c.c)};--order-ink:${esc(X.clubInk(c))}\"><div class=\"g8orderrank\"><span>Pick</span><b>${i+1}</b></div>${badge(c)}<div class=\"g8orderidentity\"><h3>${esc(c.name)}</h3>${c.abbr===own()?'<b class=\"g8orderstatus\">YOUR CLUB</b>':''}</div></article>`;");
// The report is one sentence, then the abilities, then one attribute list.
patchOnce('report sentence first',
  "const abilities=`<section class=\"g8scoutability\"><h3>${icon('cricket')}Core abilities</h3><div class=\"g8skillgrid\">${[['Batting',p.bat],['Bowling',p.bowl],['Fielding',p.fielding],...(R.isKeeper(p)?[['Wicketkeeping',p.keeping]]:[])].map(([label,n])=>X.abilityRead(label,n)).join('')}</div></section>`;\n  const content=tab==='management'?management:tab==='skills'?X.playerRead(p,'skills')+X.playerPhases(p):`<div class=\"gccuiProfileOverview\">${abilities}${X.playerRead(p,'overview')}</div>`;",
  "const content=tab==='management'?management:`<div class=\"gccuiProfileOverview\">${X.playerRead(p,'skills')}${X.playerPhases(p)}${X.playerRecord(p)}</div>`;"
);
patchOnce('report attribute list',
  "const groups=[['Batting technique',[['Against pace',p.pacePlay],['Against spin',p.spinPlay],['Shot control',p.control]]],['Strokeplay & running',[['Power hitting',p.power],['Running between wickets',p.running],['Finishing',p.finishing]]],...(R.bowlingWorkload(p)>0?[['Bowling skills',[['Bowling accuracy',p.bowlControl],['Variations',p.variation]]]]:[]),['Mental attributes',[['Temperament',p.temperament],['Leadership',p.leadership]]]];\n  if(p.role==='BOWL'){const i=groups.findIndex(([title])=>title==='Bowling skills');if(i>=0)groups.unshift(groups.splice(i,1)[0]);}\n  const skills=groups.map(([title,rows])=>`<section class=\"g8skillcategory g8skill-${title.startsWith('Bowling')?'bowling':title.startsWith('Mental')?'mental':'batting'}\"><h3>${esc(title)}</h3>${rows.map(([label,value])=>X.abilityRead(label,value)).join('')}</section>`).join('');",
  "const bowls=R.bowlingWorkload(p)>0,batting=[['Against pace',p.pacePlay],['Against spin',p.spinPlay],['Shot control',p.control],['Power hitting',p.power],['Running between wickets',p.running],['Finishing',p.finishing]],bowling=bowls?[['Bowling accuracy',p.bowlControl],['Variations',p.variation]]:[],rows=[...(p.role==='BOWL'?bowling:batting),...(p.role==='BOWL'?batting:bowling),['Temperament',p.temperament],['Leadership',p.leadership]];\n  const skills=rows.map(([label,value])=>X.abilityRead(label,value)).join('');"
);
patchOnce('report drop skill cards',
  "const skillContent=`<div class=\"g8scoutcategories\">${skills}</div><p>Scouting confidence · ${esc(conf)}</p>`;\n  return `<div class=\"g8playerdetail\">${section==='skills'?`<section class=\"gccuiFullSkills\"><h3>Detailed skills</h3>${skillContent}</section>`:outlook+X.playerRecord(p)+(section==='overview'?'':`<details class=\"g8moredata\"><summary>Detailed skills</summary>${skillContent}</details>`)}</div>`;",
  "const skillContent=`<div class=\"gccuiSkillList\">${skills}</div>`;\n  return `<div class=\"g8playerdetail\">${skillContent}</div>`;"
);
patchOnce('report drop confidence value',
  ",conf=window.GCC8_SCOUTING.publicView(p,s.year).confidence.toLowerCase()",
  ""
);
patchOnce('report drop ahead label',
  "<section class=\"g8scoutoutlook\"><span class=\"g8eyebrow\">AHEAD</span><h3>",
  "<section class=\"g8scoutoutlook\"><h3>"
);
patchOnce('report one column',
  "#g8dialog[data-prompt=player] .gccuiProfileOverview{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:20px 24px;align-items:start}",
  "#g8dialog[data-prompt=player] .gccuiProfileOverview{display:grid;grid-template-columns:minmax(0,1fr);gap:12px 0;align-items:start}"
);
patchOnce('report list rule',
  "    --home-title-wrap:normal;\n    --home-title-align:center;\n  }\n}\n</style>\n</body></html>\n",
  "    --home-title-wrap:normal;\n    --home-title-align:center;\n  }\n}\n#g8dialog .gccuiSkillList{display:grid;grid-template-columns:minmax(0,1fr);gap:0;margin:0}\n#g8dialog .gccuiSkillList .gccAbilityMeter{padding:7px 0;border-top:1px solid var(--gcc-line)}\n#g8dialog .gccuiSkillList .gccAbilityMeter:first-child{border-top:0}\n#g8dialog .gccuiProfileViews:not(:has(.g8button + .g8button)){display:none}\n</style>\n</body></html>\n"
);

patchOnce('player facts not a sentence',
  "const management=X.managementPlayer(p),tab=['overview','skills',...(management?['management']:[])].includes(ui.playerTab)?ui.playerTab:'overview';\n  const views=[['overview','Overview'],['skills','Attributes'],...(management?[['management','Management']]:[])];",
  "const management=X.managementPlayer(p),tab=['overview',...(management?['management']:[])].includes(ui.playerTab)?ui.playerTab:'overview';\n  const views=[['overview','Skills'],...(management?[['management','Management']]:[])];"
);
patchOnce('career stage word',
  "X.playerRead=(p,section='all')=>{",
  "X.careerStage=p=>{const age=s.year-(p.birthYear||s.year-28),v=window.GCC8_SCOUTING.publicView(p,s.year),up=window.GCC8_SCOUTING.value(v)-v.currentOverall;return age>=34?'On the way out':age<=25&&up>=4?'High upside':age<=28?'Still learning':'Best years';};\n X.playerRead=(p,section='all')=>{"
);
patchOnce('age and stage on the report',
  '<p class="g8scoutmeta"><span>${esc(p.country)}</span><span>Age ${s.year-(p.birthYear||s.year-28)}</span><span>${esc(X.injury(p)?.status||X.form(p))}</span></p>',
  '<p class="g8scoutmeta"><span>${esc(p.country)}</span><span>Age ${s.year-(p.birthYear||s.year-28)}</span><span>${esc(X.careerStage(p))}</span><span>${esc(X.injury(p)?.status||X.form(p))}</span></p>'
);
{
  const outlookFrom = '  const outlook=`<section class="g8scoutoutlook"><h3>${esc(p.overall>=90?(s.year-p.birthYear>=34?\'Still worth his place. The years are against him\':s.year-p.birthYear<=25?\'A rare player, and still getting better\':\'A rare player, in his best years\'):p.overall>=82&&s.year-p.birthYear<=28?\'Ready for a full season\':scout?.outlook||\'Not enough to judge yet\')}</h3>${d?`<div class="g8developmentbadge"><b>${d.fromOverall} → ${d.toOverall}</b><span>Since last season</span></div>${window.GCC8_DEVELOPMENT.changes(d).length?`<details class="g8moredata"><summary>Skill changes this year</summary><ul class="g8skillchanges">${window.GCC8_DEVELOPMENT.changes(d).map(c=>`<li class="${c.delta>0?\'up\':\'down\'}"><span>${esc(c.label)}</span><b>${c.delta>0?\'+\':\'\'}${c.delta}</b><small>${c.from} → ${c.to}</small></li>`).join(\'\')}</ul></details>`:d.skills?\'\':\'<p class="g8fine">Skill changes were not recorded in this older season.</p>\'}`:\'\'}${R.bowlingWorkload(p)>0?`<span class="g8scoutjob">${esc(X.bowlingRole(p))}</span>`:\'\'}${p.dynastyReplacement?`<span class="g8scoutjob">${esc(X.contractStatus(p))}</span>`:\'\'}</section>`;\n  const skillContent=';
  if (!content.includes(outlookFrom)) { console.error('PATCH FAILED - drop the scouting sentence'); process.exit(1); }
  content = content.replace(outlookFrom, '  const skillContent=');
}


function splitCssSelectors(selector){
  const parts=[]; let current='', depth=0;
  for(const ch of selector){
    if(ch==='(') depth++;
    else if(ch===')') depth=Math.max(0, depth-1);
    if(ch===',' && depth===0){ parts.push(current); current=''; }
    else current+=ch;
  }
  parts.push(current);
  return parts;
}
function cleanOutlookSelector(part){
  if(!part.includes('g8scoutoutlook')) return part.trim();
  let stripped=part.replace(/:(is|where|not)\(([^()]*)\)/g,(full,name,args)=>{
    if(!args.includes('g8scoutoutlook')) return full;
    const kept=args.split(',').map(a=>a.trim()).filter(a=>a && !a.includes('g8scoutoutlook'));
    return kept.length?':' + name + '(' + kept.join(',') + ')':'';
  });
  if(stripped.includes('g8scoutoutlook')) return '';
  if(!stripped.trim() || /:(?:is|where|not)\(\s*\)/.test(stripped)) return '';
  return stripped.trim();
}
function stripDeadOutlookCss(html){
  return html.replace(/<style\b[^>]*>[\s\S]*?<\/style>/g, style=>style.replace(/([^{}]+)\{([^{}]*)\}/g,(rule,selector,body)=>{
    if(!selector.includes('g8scoutoutlook')) return rule;
    const parts=splitCssSelectors(selector).map(cleanOutlookSelector).filter(Boolean);
    if(!parts.length) return '';
    return (selector.match(/^\s*/)||[''])[0] + parts.join(',') + '{' + body + '}';
  }));
}

content = stripDeadOutlookCss(content);
fs.writeFileSync(OUT_HTML, content);
const candidateHtml = path.join(__dirname, 'candidates', 'v116-authenticity-candidate.html');
fs.writeFileSync(candidateHtml, content);
const sha = crypto.createHash('sha256').update(content).digest('hex').toUpperCase();
fs.writeFileSync(path.join(__dirname, 'candidates', 'CANDIDATE_SHA256.txt'), sha + '\n');
console.log('Final candidate written: ' + OUT_HTML);
console.log('Published candidate: ' + candidateHtml);
console.log('SHA-256 ' + sha);
console.log('Params: baseline=' + BASELINE + ' gate=' + GATE + ' variance=' + VARIANCE + ' dampen=-' + DAMPEN + ' pressureMult=' + MULT + ' chaseRewrite=removed');
