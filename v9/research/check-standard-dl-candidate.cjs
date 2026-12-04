'use strict';
// Research-only candidate validation, not proof of independent source transcription.
const assert=require('node:assert/strict');
const {rows,status}=require('./standard-dl-resource-candidate.json');
const {provider,digest,target}=require('./standard-dl-provider.cjs');
const {beginInnings,interrupt}=require('./rain-rules.cjs');
const p=provider(rows,digest(rows)); // candidate structural validation only
assert.match(status,/research only/);
const initial=beginInnings(p.lookup,120);
assert.equal(initial.resource,566);
const cases=[
  {
    "label": "Equal resources",
    "score": 180,
    "first": 566,
    "second": 566,
    "expected": 181
  },
  {
    "label": "Chase reduced to ten overs before first ball",
    "score": 180,
    "first": 566,
    "second": 321,
    "expected": 103
  },
  {
    "label": "Five overs lost at 10 overs, two wickets down",
    "score": 180,
    "first": 566,
    "second": 426,
    "expected": 136
  },
  {
    "label": "Five overs lost at 10 overs, five wickets down",
    "score": 180,
    "first": 566,
    "second": 459,
    "expected": 146
  },
  {
    "label": "Abandonment after ten overs, two wickets down",
    "score": 180,
    "first": 566,
    "second": 258,
    "expected": 83
  },
  {
    "label": "Abandonment after ten overs, five wickets down",
    "score": 180,
    "first": 566,
    "second": 305,
    "expected": 97
  },
  {
    "label": "Second innings has more resources than first",
    "score": 180,
    "first": 321,
    "second": 566,
    "expected": 241
  }
];
for(const c of cases)assert.equal(target(c.score,c.first,c.second),c.expected,c.label);
assert.equal(interrupt(p.lookup,initial,60,2,90).resource,426);
assert.equal(interrupt(p.lookup,initial,60,5,90).resource,459);
assert.equal(interrupt(p.lookup,initial,60,2,60).resource,258);
assert.equal(interrupt(p.lookup,initial,60,5,60).resource,305);
let combinations=0;
for(let old=30;old<=120;old++){
  const ledger=beginInnings(p.lookup,old);
  for(let balls=0;balls<=old;balls++)for(let w=0;w<10;w++)for(let revised=balls;revised<=old;revised++){
    const result=interrupt(p.lookup,ledger,balls,w,revised);
    const expected=ledger.resource-(rows[old-balls][w]-rows[revised-balls][w]);
    assert.equal(result.resource,expected);
    assert.ok(result.resource>=0&&result.resource<=ledger.resource);
    combinations++;
  }
}
console.log(JSON.stringify({sourceStatus:status,targetCases:cases.length,interruptionCombinations:combinations,candidateSha256:p.sha256}));
