/**
 * Inspect secondary screens and dialogs on the consolidated candidate at 390px and 1440px:
 * Menu dropdown, Player Inspect, Team Analysis, Ladder/Fixtures/Stats tabs, and Scorebook.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('./node_modules/playwright');

const BUILD = path.resolve('qa/candidates/v116-authenticity-candidate.html');

const auditPage = async (page, width, shotsDir, name) => {
  await page.screenshot({ path: path.join(shotsDir, `${name}-${width}.png`) });
  return page.evaluate(() => ({
    overflow: document.documentElement.scrollWidth - window.innerWidth,
  }));
};

const runWidth = async (width) => {
  const shotsDir = path.resolve(`qa/results/extra-${width}`);
  fs.mkdirSync(shotsDir, { recursive: true });
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width, height: 900 } });
  const page = await context.newPage();
  page.setDefaultTimeout(10000);
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(e.message));

  await page.goto('file:///' + BUILD.replace(/\\/g, '/'));
  await page.waitForFunction(() => !!window.GCC8 && !!window.GCC, null, { timeout: 30000 });

  const clickAction = async (action) => {
    const loc = page.locator(`button[data-action="${action}"]`).first();
    await loc.waitFor({ state: 'visible', timeout: 10000 });
    await loc.click();
    await page.waitForTimeout(120);
  };

  await clickAction('play');
  for (let i = 0; i < 6; i++) {
    const go = await page.evaluate(() => {
      if (window.GCC8.ui.view === 'clubs') return null;
      const b = [...document.querySelectorAll('#g8stage button')]
        .find(x => !x.disabled && x.offsetParent !== null && /^(world|revealAll|revealClub|clubs)$/.test(x.dataset.action || ''));
      return b ? b.dataset.action : null;
    });
    if (!go) break;
    await clickAction(go);
    await page.waitForTimeout(250);
  }
  await page.locator('#g8stage .g8club button[data-action="club"]').first().click();
  await page.waitForTimeout(200);
  await clickAction('confirmClub');
  await page.waitForTimeout(300);
  await clickAction('signingSkip');
  await page.waitForTimeout(400);
  await clickAction('draftDraw');
  await page.waitForTimeout(300);
  await clickAction('revealAll');
  await page.waitForTimeout(200);
  await clickAction('beginDraft');
  await page.waitForTimeout(200);

  for (let i = 0; i < 200; i++) {
    const v = await page.evaluate(() => window.GCC8.ui.view);
    if (v !== 'draft') break;
    const skip = page.locator('#g8stage button[data-action="skipPick"]:not([disabled])').first();
    if (await skip.count()) { await skip.click(); await page.waitForTimeout(60); continue; }
    const took = await page.evaluate(() => {
      const G = window.GCC, s = G.state;
      const isKeeper = p => !!p && (p.role === 'WK-BAT' || Number(p.keeping || 0) >= 65);
      const own = new Set(s.teams[s.userClub.abbr] || []);
      if (s.pool.some(p => own.has(p.id) && isKeeper(p))) return false;
      const byId = new Map(s.pool.map(p => [String(p.id), p]));
      for (const b of document.querySelectorAll('#g8stage button[data-action="draftPlayer"]:not([disabled])')) {
        try {
          const id = String(JSON.parse(b.dataset.args || '[]')[0]);
          if (isKeeper(byId.get(id))) { b.click(); return true; }
        } catch (e) {}
      }
      return false;
    });
    if (took) { await page.waitForTimeout(80); continue; }
    const pick = page.locator('#g8stage button[data-action="draftPlayer"]:not([disabled])').first();
    if (await pick.count()) { await pick.click(); await page.waitForTimeout(60); continue; }
    await page.waitForTimeout(100);
  }

  for (let i = 0; i < 11; i++) {
    const sel = page.locator('#g8stage button[data-action="select"]:not([disabled])').first();
    if (!(await sel.count())) break;
    await sel.click();
    await page.waitForTimeout(60);
  }
  await page.waitForTimeout(200);

  const report = {};
  // 1. Menu dropdown
  const menuSummary = page.locator('#g8hud .g8utilitymenu summary').first();
  if (await menuSummary.count()) {
    await menuSummary.click();
    await page.waitForTimeout(200);
    report.menu = await auditPage(page, width, shotsDir, '01-menu');
    await menuSummary.click();
    await page.waitForTimeout(150);
  }

  // 2. Player inspect (Overview + Attributes)
  const inspectBtn = page.locator('#g8stage button[data-action="inspect"]:visible').first();
  if (await inspectBtn.count()) {
    await inspectBtn.click();
    await page.waitForTimeout(250);
    report.inspect = await auditPage(page, width, shotsDir, '02-player-inspect');
    const closeBtn = page.locator('#g8dialog button[data-action="close"]').first();
    if (await closeBtn.count()) await closeBtn.click();
    await page.waitForTimeout(150);
  }

  // 3. Team Analysis
  const analysisBtn = page.locator('#g8stage button[data-action="teamAnalysis"]').first();
  if (await analysisBtn.count()) {
    await analysisBtn.click();
    await page.waitForTimeout(250);
    report.analysis = await auditPage(page, width, shotsDir, '03-team-analysis');
    const closeBtn = page.locator('#g8dialog button[data-action="close"]').first();
    if (await closeBtn.count()) await closeBtn.click();
    await page.waitForTimeout(150);
  }

  // 4. Lodge XI -> Season tabs (Ladder, Fixtures, Stats)
  await clickAction('lodge');
  await page.waitForTimeout(300);
  for (const tab of ['ladder', 'fixtures', 'stats']) {
    await page.evaluate(t => window.GCC8.dispatch('tab', [t]), tab);
    await page.waitForTimeout(250);
    report[tab] = await auditPage(page, width, shotsDir, `04-${tab}`);
  }

  // 5. Play 1 match and open Scorebook
  await page.evaluate(() => window.GCC8.dispatch('tab', ['matchday']));
  await page.waitForTimeout(200);
  await clickAction('prepare');
  await page.waitForTimeout(200);
  await clickAction('playMatch');
  await page.waitForTimeout(250);
  const tossField = page.locator('button[data-action="tossField"]').first();
  if (await tossField.count()) { await tossField.click(); await page.waitForTimeout(250); }
  const skipMatch = page.locator('button[data-action="matchSkip"]').first();
  if (await skipMatch.count()) { await skipMatch.click(); await page.waitForTimeout(300); }

  const sbBtn = page.locator('#g8stage button[data-action="resultScorecard"]').first();
  if (await sbBtn.count()) {
    await sbBtn.click();
    await page.waitForTimeout(250);
    report.scorebook = await auditPage(page, width, shotsDir, '05-scorebook');
  }

  await browser.close();
  console.log(`EXTRA@${width}:`, JSON.stringify({ report, errors }));
  if (errors.length) process.exitCode = 1;
};

await runWidth(390);
await runWidth(1440);
