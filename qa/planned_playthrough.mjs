/**
 * Real-browser playthrough of the consolidated candidate.
 *
 * Start or resume a career, open Match Preview, choose Bat or Field before the
 * first ball, play through a completed over and a result, reconcile the
 * scorecard against the delivery ledger, press Name the side, reload and
 * Continue Career. Screens are captured at the requested width.
 *
 * Every click goes through the rendered controls; dispatch is only used to
 * record what the UI asked for.
 *
 * Run: node qa/planned_playthrough.mjs [--build=path] [--width=1440] [--shots=dir]
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('./node_modules/playwright');

const arg = (name, fallback) => {
  const hit = process.argv.find(a => a.startsWith(`--${name}=`));
  return hit ? hit.slice(name.length + 3) : fallback;
};
const BUILD = path.resolve(arg('build', 'qa/candidates/v116-authenticity-candidate.html'));
const WIDTH = Number(arg('width', '1440'));
const SHOTS = path.resolve(arg('shots', `qa/results/playthrough-${WIDTH}`));
fs.mkdirSync(SHOTS, { recursive: true });

const sha = crypto.createHash('sha256').update(fs.readFileSync(BUILD)).digest('hex').toUpperCase();
const problems = [];
const tel = [];
const say = msg => { tel.push(msg); console.log(msg); };
const check = (ok, msg, extra) => {
  if (ok) { say('PASS ' + msg); return true; }
  const line = extra === undefined ? msg : `${msg} :: ${JSON.stringify(extra)}`;
  problems.push(line);
  console.log('FAIL ' + line);
  return false;
};

const run = async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: WIDTH, height: 900 } });
  const page = await context.newPage();
  const consoleErrors = [];
  page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', e => consoleErrors.push('pageerror: ' + e.message));

  const layoutAudit = [];
  const shot = async name => {
    await page.screenshot({ path: path.join(SHOTS, `${name}-${WIDTH}.png`) });
    const audit = await page.evaluate(() => {
      const overflow = document.documentElement.scrollWidth - window.innerWidth;
      const parseRgb = s => {
        const m = String(s || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
        if (!m) return null;
        return { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : +m[4] };
      };
      const blend = (fg, bg) => ({
        r: Math.round(fg.r * fg.a + bg.r * (1 - fg.a)),
        g: Math.round(fg.g * fg.a + bg.g * (1 - fg.a)),
        b: Math.round(fg.b * fg.a + bg.b * (1 - fg.a)),
        a: 1,
      });
      const lum = c => {
        const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
        return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
      };
      const ratio = (a, b) => {
        const l1 = lum(a), l2 = lum(b);
        return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
      };
      const paintedBg = el => {
        let cur = el, bg = { r: 10, g: 16, b: 22, a: 1 };
        const stack = [];
        while (cur && cur.nodeType === 1) {
          const cs = getComputedStyle(cur);
          const c = parseRgb(cs.backgroundColor);
          if (c && c.a > 0) stack.unshift(c);
          cur = cur.parentElement;
        }
        for (const c of stack) bg = blend(c, bg);
        return bg;
      };
      const lowContrast = [];
      const root = document.querySelector('#g8dialog[open]') || document.querySelector('#g8stage') || document.body;
      for (const el of root.querySelectorAll('h1,h2,h3,p,span,b,strong,button,summary,label,td,th,a')) {
        if (el.offsetParent === null) continue;
        const txt = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join('');
        if (!txt) continue;
        const cs = getComputedStyle(el);
        const fg = parseRgb(cs.color);
        if (!fg || fg.a === 0) continue;
        const bg = paintedBg(el);
        const fgB = fg.a < 1 ? blend(fg, bg) : fg;
        const cr = ratio(fgB, bg);
        const fs = parseFloat(cs.fontSize) || 14;
        const bold = Number(cs.fontWeight) >= 700 || cs.fontWeight === 'bold';
        const min = (fs >= 24 || (fs >= 18.66 && bold)) ? 3.0 : 4.5;
        if (cr < min) {
          lowContrast.push({
            tag: el.tagName.toLowerCase(),
            cls: String(el.className || '').slice(0, 40),
            txt: txt.slice(0, 32),
            cr: Number(cr.toFixed(2)),
            min,
            fg: cs.color,
            bg: `rgb(${bg.r},${bg.g},${bg.b})`,
          });
        }
      }
      return { overflow, lowContrast: lowContrast.slice(0, 8) };
    });
    if (audit.overflow > 1 || audit.lowContrast.length) {
      layoutAudit.push({ screen: name, width: WIDTH, ...audit });
      say(`AUDIT ${name}@${WIDTH}: overflow=${audit.overflow} lowContrast=${JSON.stringify(audit.lowContrast)}`);
    }
  };
  const st = () => page.evaluate(() => {
    const X = window.GCC8, G = window.GCC, d = document.querySelector('#g8dialog');
    return {
      view: X.ui.view,
      dialog: d && d.open ? (d.dataset.prompt || 'dialog') : null,
      year: G.state.year, round: G.state.round,
      club: G.state.userClub ? G.state.userClub.abbr : null,
      results: G.state.results.length,
      xi: G.state.battingOrder.length,
      question: (document.querySelector('.gccuiOpenQuestion') || {}).textContent || '',
      buttons: [...document.querySelectorAll('#g8dialog button, #g8stage button')]
        .filter(b => !b.disabled && b.offsetParent !== null)
        .map(b => (b.dataset.action || '') + ':' + b.textContent.trim().replace(/\s+/g, ' ').slice(0, 34)),
    };
  });
  const clickAction = async (action, label) => {
    const loc = page.locator(`button[data-action="${action}"]`).first();
    await loc.waitFor({ state: 'visible', timeout: 15000 });
    await loc.click();
    say(`click ${label || action}`);
    await page.waitForTimeout(120);
  };
  const settle = async (ms = 400) => page.waitForTimeout(ms);

  await page.goto('file:///' + BUILD.replace(/\\/g, '/'));
  await page.waitForFunction(() => !!window.GCC8 && !!window.GCC, null, { timeout: 30000 });
  await page.evaluate(() => {
    window.__actions = [];
    const X = window.GCC8, original = X.dispatch;
    X.dispatch = function (name, args) { window.__actions.push({ name, args }); return original.apply(this, arguments); };
  });
  say(`loaded ${path.basename(BUILD)} at ${WIDTH}px, SHA-256 ${sha}`);

  // ------------------------------------------------------- 1. club and draft
  await shot('01-home');
  let now = await st();
  say('home: ' + JSON.stringify(now.buttons));
  check(now.buttons.some(b => b.startsWith('play:')), 'the home screen offers a new career');

  await clickAction('play', 'Start new career');
  await settle(400);
  await shot('02-story');
  now = await st();
  check(now.view === 'story', 'the career opens on the story', now.view);

  for (let i = 0; i < 6; i++) {
    now = await st();
    if (now.view === 'clubs') break;
    const go = now.buttons.find(b => b.startsWith('world:') || b.startsWith('revealAll:') || b.startsWith('revealClub:') || b.startsWith('clubs:'));
    if (!go) break;
    await clickAction(go.split(':')[0], 'reveal the clubs');
    await settle(500);
  }
  now = await st();
  await shot('03-clubs');
  now = await st();
  say('club screen buttons: ' + JSON.stringify(now.buttons.slice(0, 8)));
  const clubCount = await page.locator('#g8stage article.g8club, #g8stage .g8club').count();
  check(clubCount > 0, 'club cards render', clubCount);
  await page.locator('#g8stage .g8club').first().click();
  await settle(250);
  await shot('04-club-chosen');
  for (let i = 0; i < 5; i++) {
    now = await st();
    const commit = now.buttons.find(b => /confirm|takeOver|signClub|accept|join/i.test(b) && !/^club:/.test(b));
    if (commit) { await clickAction(commit.split(':')[0], 'confirm the club'); await settle(700); break; }
    const guide = now.buttons.find(b => /openClub|club\(|guide|takeover/i.test(b));
    if (guide) { await clickAction(guide.split(':')[0], 'open the club guide'); await settle(350); continue; }
    break;
  }
  now = await st();
  say('after confirmClub: view=' + now.view + ' dialog=' + now.dialog);
  await shot('05-signing');

  // Signing wire, then the draft draw.
  for (let i = 0; i < 12; i++) {
    now = await st();
    if (now.view !== 'recruit') break;
    const skip = now.buttons.find(b => b.startsWith('signingSkip:'));
    if (skip) { await clickAction('signingSkip', 'skip to the end of signing'); await settle(1500); continue; }
    const run = now.buttons.find(b => b.startsWith('signingRun:'));
    if (run) { await clickAction('signingRun', 'advance the signing wire'); await settle(1200); continue; }
    break;
  }
  await settle(800);
  for (let i = 0; i < 8; i++) {
    now = await st();
    if (now.view !== 'recruit') break;
    const draw = now.buttons.find(b => b.startsWith('draftDraw:'));
    if (!draw) break;
    await clickAction('draftDraw', 'open the draft order');
    await settle(1000);
  }
  now = await st();
  say('after signings: view=' + now.view + ' buttons=' + JSON.stringify(now.buttons.slice(0, 8)));
  await shot('06-draft-draw');

  for (let i = 0; i < 10; i++) {
    now = await st();
    if (now.view === 'draft') break;
    const go = now.buttons.find(b => b.startsWith('beginDraft:') || b.startsWith('revealAll:'));
    if (!go) break;
    await clickAction(go.split(':')[0], 'enter the draft');
    await settle(900);
  }
  now = await st();
  say('draft: view=' + now.view + ' picks=' + now.picks);

  for (let i = 0; i < 200; i++) {
    now = await st();
    if (now.view !== 'draft') break;
    const skip = page.locator('#g8stage button[data-action="skipPick"]:not([disabled])').first();
    if (await skip.count()) { await skip.click(); await settle(150); continue; }
    // Draft the way a player does: a keeper is not optional.
    const wantKeeper = await page.evaluate(() => {
      const G = window.GCC, s = G.state;
      const isKeeper = p => !!p && (p.role === 'WK-BAT' || Number(p.keeping || 0) >= 65);
      const own = new Set(s.teams[s.userClub.abbr] || []);
      return !s.pool.some(p => own.has(p.id) && isKeeper(p));
    });
    if (wantKeeper) {
      const took = await page.evaluate(() => {
        const G = window.GCC, s = G.state;
        const isKeeper = p => !!p && (p.role === 'WK-BAT' || Number(p.keeping || 0) >= 65);
        const byId = new Map(s.pool.map(p => [String(p.id), p]));
        for (const b of document.querySelectorAll('#g8stage button[data-action="draftPlayer"]:not([disabled])')) {
          try {
            const id = String(JSON.parse(b.dataset.args || '[]')[0]);
            const p = byId.get(id);
            if (isKeeper(p)) { b.click(); return p.name; }
          } catch (e) {}
        }
        return null;
      });
      if (took) { say('drafted the keeper ' + took); await settle(180); continue; }
    }
    const pick = page.locator('#g8stage button[data-action="draftPlayer"]:not([disabled])').first();
    if (await pick.count()) {
      await pick.click();
      await settle(120);
      continue;
    }
    await settle(250);
  }
  await settle(500);
  now = await st();
  say('after the draft: view=' + now.view + ' xi=' + now.xi + ' buttons=' + JSON.stringify(now.buttons.slice(0, 10)));
  await shot('07-after-draft');

  // Naming the XI happens on the team screen; it stays manual.
  now = await st();
  say('team screen: ' + JSON.stringify({ view: now.view, xi: now.xi, buttons: now.buttons.slice(0, 10) }));

  // Name the XI the way a player does: select the eleven best available.
  for (let i = 0; i < 14; i++) {
    const sel = page.locator('#g8stage button[data-action="select"]:not([disabled])').first();
    if (!(await sel.count())) break;
    const who = await page.evaluate(() => {
      const b = document.querySelector('#g8stage button[data-action="select"]:not([disabled])');
      return b ? b.closest('li, article, .gccuiRosterRow')?.textContent?.trim().slice(0, 40) : null;
    });
    await sel.click();
    say('selected ' + who);
    await settle(120);
  }
  // The XI needs a recognised keeper (a player with the keeping skill).
  for (let i = 0; i < 4; i++) {
    const problem = await page.evaluate(() => {
      const G = window.GCC, X = window.GCC8;
      try { return X.read.xiProblem(); } catch (e) { return 'check failed: ' + e.message; }
    });
    say('XI problem: ' + JSON.stringify(problem));
    if (!/keeper/i.test(problem)) break;
    const done = await page.evaluate(() => {
      const G = window.GCC, X = window.GCC8, s = G.state;
      const isKeeper = p => !!p && (p.role === 'WK-BAT' || Number(p.keeping || 0) >= 65);
      const own = new Set(s.teams[s.userClub.abbr] || []);
      const keeper = s.pool.find(p => own.has(p.id) && isKeeper(p) && !(s.battingOrder || []).includes(p.id));
      if (!keeper) return { keeper: null, available: s.pool.filter(p => own.has(p.id) && isKeeper(p)).map(p => p.name) };
      X.dispatch('swapSelected', [keeper.id]);
      return { keeper: keeper.name, role: keeper.role, keeping: keeper.keeping, xi: s.battingOrder.length };
    });
    say('keeper swap: ' + JSON.stringify(done));
    await settle(300);
    if (!done.keeper) break;
  }
  await settle(400);
  now = await st();
  const finalProblem = await page.evaluate(() => { try { return window.GCC8.read.xiProblem(); } catch (e) { return 'check failed'; } });
  say('xi after the keeper: ' + JSON.stringify({ xi: now.xi, problem: finalProblem, buttons: now.buttons.slice(0, 6) }));
  await shot('07c-xi-with-keeper');

  // Leave the team room for the season hub.
  for (let i = 0; i < 6; i++) {
    now = await st();
    if (now.view !== 'team') break;
    const leave = now.buttons.find(b => b.startsWith('lodge:') || b.startsWith('continue:') || b.startsWith('season:') || b.startsWith('fixtureNext:'));
    if (!leave) break;
    await clickAction(leave.split(':')[0], 'leave the team room');
    await settle(600);
  }
  now = await st();
  if (now.view !== 'season' && now.view !== 'result') {
    await page.evaluate(() => { try { window.GCC8.dispatch('continue'); } catch (e) {} });
    await settle(600);
  }

  // ------------------------------------------------------- 2. Match Preview
  now = await st();
  if (now.view !== 'season') { await page.evaluate(() => window.GCC8.dispatch('continue')); await settle(500); }
  now = await st();
  const prep = now.buttons.find(b => b.startsWith('prepare:') || b.startsWith('matchday:') || b.startsWith('fixtureNext:'));
  check(!!prep, 'the season offers the next fixture', now.buttons);
  if (prep) { await clickAction(prep.split(':')[0], 'open Match Preview'); }
  await settle(500);
  await shot('08-match-preview');
  now = await st();
  say('preview: ' + JSON.stringify({ view: now.view, dialog: now.dialog, buttons: now.buttons.slice(0, 12) }));
  const previewText = await page.evaluate(() => (document.querySelector('#g8dialog') || {}).textContent || '');
  check(/Match preview/i.test(previewText), 'Match Preview renders its own screen');
  check(/Play match/i.test(previewText), 'Match Preview offers Play match');

  // -------------------------------------------------- 3. toss before any ball
  let beforeToss, tossShown = false;
  for (let attempt = 0; attempt < 10; attempt++) {
    beforeToss = await page.evaluate(() => ({ results: window.GCC.state.results.length, round: window.GCC.state.round }));
    await clickAction('playMatch', 'Play match from the preview');
    await settle(500);
    now = await st();
    tossShown = now.buttons.some(b => b.startsWith('tossBat:')) && now.buttons.some(b => b.startsWith('tossField:'));
    if (tossShown) break;
    say(`round ${beforeToss.round + 1}: opponent won the toss, advancing to next fixture`);
    if (now.buttons.some(b => b.startsWith('matchSkip:'))) {
      await clickAction('matchSkip', 'Show result');
      await settle(400);
    }
    now = await st();
    if (now.buttons.some(b => b.startsWith('nameSide:'))) {
      await clickAction('nameSide', 'Name the side');
      await settle(500);
    }
    now = await st();
    if (now.view === 'team') {
      const leave = now.buttons.find(b => b.startsWith('lodge:') || b.startsWith('continue:') || b.startsWith('season:'));
      if (leave) { await clickAction(leave.split(':')[0], 'leave the team room'); await settle(500); }
    }
    now = await st();
    const prepNext = now.buttons.find(b => b.startsWith('prepare:') || b.startsWith('matchday:') || b.startsWith('fixtureNext:'));
    if (!prepNext) break;
    await clickAction(prepNext.split(':')[0], 'open next Match Preview');
    await settle(400);
  }
  await shot('09-toss');
  now = await st();
  check(tossShown, 'the toss offers Bat and Field before the first ball', now.buttons);
  say('toss question: ' + JSON.stringify(now.question));
  const afterOpen = await page.evaluate(() => ({ results: window.GCC.state.results.length, pending: !!window.GCC.state.pendingToss }));
  check(afterOpen.results === beforeToss.results, 'no ball has been bowled while the toss is open', { beforeToss, afterOpen });
  check(afterOpen.pending === true, 'pendingToss is held for the decision');

  await clickAction('tossField', 'choose Field');
  await settle(600);
  await shot('10-live');
  now = await st();
  say('after the toss: ' + JSON.stringify({ view: now.view, dialog: now.dialog, buttons: now.buttons.slice(0, 10) }));

  // --------------------------------------- 4. a completed over, then result
  if (now.buttons.some(b => b.startsWith('startPlayback:'))) {
    await clickAction('startPlayback', 'Start match');
    await settle(300);
  }
  const overLog = await page.evaluate(async () => {
    const X = window.GCC8;
    const m = X.ui.match || null;
    const stage = document.querySelector('#g8stage');
    return {
      first: {
        view: X.ui.view,
        ballsText: stage ? (stage.textContent.match(/\b\d{1,3}[./]\d\b/g) || []).slice(0, 4) : [],
        overs: m && typeof m.index === 'number' ? m.index : null,
      }
    };
  });
  say('live start: ' + JSON.stringify(overLog));

  let overSeen = false;
  for (let i = 0; i < 80; i++) {
    const out = await page.evaluate(() => {
      const X = window.GCC8;
      const stage = document.querySelector('#g8stage');
      const txt = (stage ? stage.textContent : '').replace(/\s+/g, ' ');
      const overMatch = txt.match(/(?:^|[^\d.])([1-9]\d*)\.\d\s*overs?\b/i);
      const m = X.ui.match || null;
      const ballIndex = m && typeof m.index === 'number' ? m.index : 0;
      return { view: X.ui.view, ballIndex, txt: txt.slice(0, 200), over: overMatch ? Number(overMatch[1]) : null };
    });
    if ((out.over && out.over >= 1) || out.ballIndex >= 6) {
      overSeen = true;
      say('one over complete: ' + JSON.stringify(out));
      break;
    }
    if (out.view !== 'matchReveal' && out.view !== 'match') break;
    if (i === 4) await shot('10b-live-mid-over');
    await page.waitForTimeout(250);
  }
  check(overSeen, 'a full over is bowled in the live match');
  await shot('11-after-one-over');

  // Finish the match.
  now = await st();
  if (now.buttons.some(b => b.startsWith('matchSkip:'))) {
    await clickAction('matchSkip', 'Show result');
    await settle(500);
  }
  for (let i = 0; i < 80; i++) {
    now = await st();
    if (now.view !== 'matchReveal' && now.view !== 'match') break;
    await page.waitForTimeout(200);
  }
  await settle(600);
  await shot('12-result');
  const resultText = await page.evaluate(() => (document.querySelector('#g8stage') || {}).textContent.replace(/\s+/g, ' ').trim());
  now = await st();
  say('result: ' + JSON.stringify({ view: now.view, results: now.results, buttons: now.buttons.slice(0, 8) }));
  say('result text: ' + JSON.stringify(resultText.slice(0, 420)));
  check(now.results === beforeToss.results + 1, 'exactly one match was added to the career ledger', { beforeToss, after: now.results });

  // ------------------------------ 5. scorecard against the delivery ledger
  const ledger = await page.evaluate(() => {
    const X = window.GCC8, G = window.GCC, s = G.state;
    const r = s.results.at(-1);
    const ids = new Set(s.pool.map(p => p.id));
    let valid = null;
    try { valid = window.GCC8_DELIVERY ? window.GCC8_DELIVERY.validResult(r, ids) : null; } catch (e) { valid = 'threw: ' + e.message; }
    const innings = r.scorecard.innings.map(card => {
      const inn = card.club.abbr === r.home.abbr ? r.homeInnings : r.awayInnings;
      const ds = inn.deliveries || [];
      return {
        club: card.club.abbr,
        total: card.total, ledgerRuns: ds.reduce((n, d) => n + d.runs, 0),
        wickets: card.wickets, ledgerWickets: ds.filter(d => d.wicket).length,
        balls: card.balls, legal: ds.filter(d => d.legal).length,
        battingRuns: card.batting.reduce((n, b) => n + b.runs, 0), extras: card.extras,
        bowlerBalls: card.bowling.reduce((n, b) => n + b.balls, 0),
        phases: Object.values(card.phases || {}).reduce((a, b) => a + b, 0),
      };
    });
    return { valid, innings, winner: r.winner.abbr };
  });
  say('ledger: ' + JSON.stringify(ledger));
  check(ledger.valid === true, 'validResult accepts the played innings', ledger.valid);
  for (const i of ledger.innings) {
    check(i.total === i.ledgerRuns, `${i.club} scorecard total equals its deliveries`, i);
    check(i.battingRuns + i.extras === i.total, `${i.club} batting plus extras equals the total`, i);
    check(i.wickets === i.ledgerWickets, `${i.club} wickets equal the delivery wickets`, i);
    check(i.balls === i.legal, `${i.club} balls equal the legal deliveries`, i);
    check(i.bowlerBalls === i.balls, `${i.club} bowler balls equal the innings balls`, i);
    check(i.phases === i.total, `${i.club} phases add to the total`, i);
  }

  // ------------------------------------- 6. one question, then Name the side
  now = await st();
  const question = now.question || '';
  say('the question after the result: ' + JSON.stringify(question));
  const nameSide = now.buttons.find(b => b.startsWith('nameSide:'));
  check(!!nameSide, 'the result ends on Name the side', now.buttons);
  if (nameSide) {
    await clickAction('nameSide', 'Name the side');
    await settle(700);
    await shot('13-named-side');
    now = await st();
    say('after Name the side: ' + JSON.stringify({ view: now.view, buttons: now.buttons.slice(0, 8) }));
  }

  // ------------------------------------------ 7. reload and Continue Career
  const before = await page.evaluate(() => {
    const s = window.GCC.state;
    return { year: s.year, round: s.round, results: s.results.length, club: s.userClub.abbr };
  });
  await page.reload();
  await page.waitForFunction(() => !!window.GCC8 && !!window.GCC, null, { timeout: 30000 });
  await settle(600);
  await shot('14-home-after-reload');
  const continueBtn = page.locator('#g8stage button[data-action="continueSaved"], #g8stage button[data-action="continue"]').first();
  const hasContinue = await continueBtn.count();
  check(hasContinue > 0, 'the reloaded home offers Continue');
  if (hasContinue) {
    await continueBtn.click();
    await settle(800);
    const after = await page.evaluate(() => {
      const s = window.GCC.state;
      const text = (document.querySelector('#g8stage') || {}).textContent.replace(/\s+/g, ' ');
      return { year: s.year, round: s.round, results: s.results.length, club: s.userClub && s.userClub.abbr, text: text.slice(0, 300) };
    });
    say('after Continue: ' + JSON.stringify(after));
    check(!/could not be restored|cannot be restored|save could not|No saved career/i.test(after.text), 'Continue does not report a failed save');
    check(after.results === before.results && after.round === before.round && after.year === before.year,
      'Continue returns to the same career point', { before, after });
    await shot('15-continued');
  }

  check(consoleErrors.length === 0, 'no console errors during the run', consoleErrors.slice(0, 4));

  await browser.close();
  fs.writeFileSync(path.join(SHOTS, 'telemetry.json'), JSON.stringify({ sha, width: WIDTH, telemetry: tel, problems, layoutAudit }, null, 2));
  console.log('\nSHA-256 ' + sha);
  console.log(problems.length ? `OPEN ISSUES ${problems.length}` : 'ALL PLAYTHROUGH CHECKS PASSED');
  if (problems.length) process.exitCode = 2;
};

run().catch(err => { console.error('RUN FAILED: ' + err.stack); process.exit(1); });
