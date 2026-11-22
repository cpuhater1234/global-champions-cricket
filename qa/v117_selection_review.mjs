import fs from 'node:fs';
import assert from 'node:assert/strict';
import {loadGame} from './offline_game_host.mjs';

const raw = fs.readFileSync('qa/results/continuation/checkpoint-2010.json','utf8');
const {G,context} = loadGame(process.env.GCC8_TEST_BUILD,101,new Map([['gcc_dynasty_v8',raw]]),{strictIds:true});
const X = context.GCC8;
assert(X.dispatch('continue'));
const state = G.state;
const event = state.dynasty.v8Stories.events.find(event => event.year === state.year);
X.ui.result = state.results.find(result => result.round === event.round);
const sentence = X.thisSelection();
assert(sentence);
assert(X.preMatchReveal().includes(sentence));
assert(X.storyLive().includes(sentence));
assert(X.matchDeed(X.ui.result));
console.log('PASS saved selection sentence on toss and live playback, with result deed');
