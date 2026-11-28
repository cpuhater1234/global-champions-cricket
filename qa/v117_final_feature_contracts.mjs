import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import {loadGame} from './offline_game_host.mjs';

const path=process.env.GCC8_TEST_BUILD;
assert.ok(path,'Use the exact generated candidate');
assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),'ff9546933a5d2151da2cb999d7d0f17c537a3eb2c1df69fe13396e4457e2a82e');
const host=loadGame(path,101,new Map(),{strictIds:true,deterministicUI:true});
const X=host.context.GCC8;
const a={abbr:'A'},b={abbr:'B'};
const first={club:a,total:160,wickets:5,balls:120};
const regular={scorecard:{innings:[first]},scheduledOvers:20};
const cases=[
 ['completed allocation',regular,first,true,'160/5 cc','20.0 overs',false,false,true],
 ['all out early',regular,{club:a,total:127,wickets:10,balls:105},true,'127','17.3 overs',true,false,false],
 ['all out last ball',regular,{club:a,total:160,wickets:10,balls:120},true,'160','20.0 overs',true,false,false],
 ['successful chase',regular,{club:b,total:161,wickets:4,balls:113},true,'161/4','18.5 overs',false,true,false],
 ['successful last-ball chase',regular,{club:b,total:161,wickets:4,balls:120},true,'161/4','20.0 overs',false,true,false],
 ['failed chase',regular,{club:b,total:156,wickets:6,balls:120},true,'156/6 cc','20.0 overs',false,false,true],
 ['rain-reduced first innings',{...regular,scheduledOvers:15},{club:a,total:112,wickets:4,balls:90},true,'112/4 cc','15.0 of 15 overs',false,false,true],
 ['revised chase target',{...regular,chaseOvers:12,revisedTarget:98},{club:b,total:98,wickets:3,balls:69},true,'98/3','11.3 of 12 overs',false,true,false],
 ['rain-reduced all out',{...regular,chaseOvers:12,revisedTarget:98},{club:b,total:65,wickets:10,balls:58},true,'65','9.4 of 12 overs',true,false,false],
 ['live innings',regular,{club:a,total:67,wickets:2,balls:53},false,'67/2','8.5 overs',false,false,false]
];
for(const [label,match,innings,complete,score,overs,allOut,reached,closed] of cases){
 const got=X.inningsDisplay(match,innings,complete);
 assert.deepEqual(JSON.parse(JSON.stringify(got)),{score,overs,allOut,reached,closed},label);
 console.log('PASS '+label+': '+score+' ('+overs+')');
}
assert.equal(host.errors.length,0);
console.log(JSON.stringify({status:'PASS',cases:cases.length,scope:'shared innings presentation function on exact candidate; does not certify visual layout or every match engine branch'}));
