'use strict';
// Research-only adapter for an independently reviewed ICC Standard Edition table.
// Integer tenths of a percent of 50-over resources; no interpolation in live use.
const crypto = require('node:crypto');
const SOURCE = 'ICC Playing Handbook 2013-2014, Standard Edition, ball-by-ball tables, 20 to 0 overs';
const G50 = 245;
const anchor20 = [566,548,524,491,446,386,308,212,119,47];
const anchor10 = [321,316,308,298,283,261,228,179,114,47];
const fail = message => { throw Error(message); };
const integer = (x,min,max) => Number.isSafeInteger(x)&&x>=min&&x<=max;
const digest = rows => crypto.createHash('sha256').update(JSON.stringify(rows)).digest('hex');
function provider(rows, reviewedSha256) {
  if (!Array.isArray(rows)||rows.length!==121) fail('Expected rows for 0 through 120 legal balls remaining');
  for (let b=0;b<=120;b++) {
    const row=rows[b];
    if (!Array.isArray(row)||row.length!==10||!row.every(x=>integer(x,0,1000))) fail('Invalid resource row '+b);
    if (row.some((x,w)=>w>0&&x>row[w-1])) fail('Resources increased after wicket loss at '+b);
    if (b>0&&row.some((x,w)=>x<rows[b-1][w])) fail('Resources decreased with extra balls at '+b);
  }
  if (rows[0].some(Boolean)||JSON.stringify(rows[120])!==JSON.stringify(anchor20)||JSON.stringify(rows[60])!==JSON.stringify(anchor10)) fail('Published table anchors do not match');
  const fingerprint=digest(rows);
  if (!/^[a-f0-9]{64}$/.test(reviewedSha256)||fingerprint!==reviewedSha256) fail('Independently reviewed table fingerprint required');
  const table=rows.map(row=>Object.freeze([...row]));
  function lookup(balls,wickets) {
    if (!integer(balls,0,120)||!integer(wickets,0,10)) fail('Invalid resource state');
    return wickets===10?0:table[balls][wickets];
  }
  return Object.freeze({method:'standardDL',source:SOURCE,sha256:fingerprint,g50:G50,lookup});
}
// Use validated resources, not overs-ratio shortcuts. The returned value is a
// winning target, not the par score. No professional DLS claim is made.
function target(score,r1,r2,g50=G50) {
  if (!integer(score,0,10000)||!integer(r1,1,1000)||!integer(r2,0,1000)||!integer(g50,1,10000)) fail('Invalid target inputs');
  return 1+(r2<=r1?Math.floor(score*r2/r1):score+Math.floor((r2-r1)*g50/1000));
}
module.exports={provider,target,digest,SOURCE,G50};
if (require.main===module) {
  const assert=require('node:assert/strict');
  // Synthetic interpolation ONLY to exercise validation. Never ship as ICC data.
  const rows=Array.from({length:121},(_,b)=>anchor10.map((x,w)=>Math.floor(b<=60?x*b/60:x+(anchor20[w]-x)*(b-60)/60)));
  const hash=digest(rows),p=provider(rows,hash);
  let checks=0;
  for(let b=0;b<=120;b++)for(let w=0;w<=10;w++){
    assert.equal(p.lookup(b,w),w===10?0:rows[b][w]);checks++;
  }
  assert.equal(target(180,p.lookup(120,0),p.lookup(60,0)),103);
  assert.equal(target(180,p.lookup(120,0),p.lookup(120,0)),181);
  assert.equal(target(180,p.lookup(60,0),p.lookup(120,0)),241);
  assert.equal(target(250,1000,832),209); // Published ICC worked example.
  assert.equal(target(226,931,647),158); // Published ICC worked example.
  const bad=mutate=>{const copy=rows.map(r=>[...r]);mutate(copy);assert.throws(()=>provider(copy,digest(copy)));};
  bad(r=>r.pop());bad(r=>r[60].pop());bad(r=>r[1][0]=-1);bad(r=>r[0][0]=1);bad(r=>r[120][0]=567);bad(r=>r[40][1]=999);bad(r=>r[59][0]=999);
  assert.throws(()=>provider(rows,'0'.repeat(64)));
  assert.throws(()=>p.lookup(121,0));assert.throws(()=>p.lookup(30,11));assert.throws(()=>target(180,0,321));
  const before=p.lookup(60,0);rows[60][0]=999;assert.equal(p.lookup(60,0),before);
  console.log(JSON.stringify({syntheticLookupChecks:checks,targetChecks:5,invalidCasesRejected:11,immutableSnapshot:true,officialFullTableVerified:false}));
}
