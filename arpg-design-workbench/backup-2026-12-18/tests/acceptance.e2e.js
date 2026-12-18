// Browser acceptance checks for ARPG Design Workbench, opened from a local file (file://, offline).
// Run: node tests/acceptance.e2e.js   (needs Playwright with Chromium; set NODE_PATH if Playwright is installed globally)
'use strict';
const path = require('node:path');
const fs = require('node:fs');
const os = require('node:os');
const { chromium } = require('playwright');

const FILE = 'file://' + path.resolve(__dirname, '..', 'index.html');
let failures = 0;
function check(name, ok, extra) {
  console.log((ok ? 'PASS ' : 'FAIL ') + name + (extra ? '  (' + extra + ')' : ''));
  if (!ok) failures++;
}

async function setRange(page, sel, value) {
  await page.$eval(sel, (el, v) => { el.value = String(v); el.dispatchEvent(new Event('input', { bubbles: true })); }, value);
}
async function tab(page, name) { await page.click('#tabs button[data-tab="' + name + '"]'); }

(async () => {
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const ctx = await browser.newContext({ offline: true });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(FILE);

  // Initial render
  check('loads offline with 6 sample + 2 researched references', (await page.$$('#refList .refcard')).length === 8);
  check('sample label shown', (await page.textContent('body')).includes('subjective sample, not verified'));
  const realCards = await page.$$eval('#refList .refcard', (cs) => cs.filter((c) => c.querySelector('.badge.real')).map((c) => c.getAttribute('data-ref-id')));
  check('Real data badge only on researched entries', realCards.join(',') === 'diablo-ii-resurrected,path-of-exile', realCards.join(','));
  const sampleCards = await page.$$eval('#refList .refcard .badge.sample', (bs) => bs.length);
  check('other entries keep the sample label', sampleCards === 6, String(sampleCards));
  const closest0 = await page.textContent('#ro-closest');
  check('live readout shows closest reference', closest0 && closest0 !== 'none scored', closest0);

  // Malformed import -> error, app stays usable
  await tab(page, 'data');
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'wb-'));
  const bad = path.join(tmp, 'bad.json'); fs.writeFileSync(bad, '{ "schema": "arpg-design-workbench", "version": 1, "references": [ { "name": 5 } ] }');
  await page.setInputFiles('#importFile', bad);
  await page.waitForSelector('#importMsg .err');
  const errText = await page.textContent('#importMsg');
  check('malformed import shows error', /Import failed/.test(errText) && /references\[0\]/.test(errText));
  const garbage = path.join(tmp, 'garbage.json'); fs.writeFileSync(garbage, 'this is not json');
  await page.setInputFiles('#importFile', garbage);
  await page.waitForFunction(() => /Not valid JSON/.test(document.querySelector('#importMsg').textContent));
  check('non-JSON import shows error', true);
  await tab(page, 'references');
  check('app still usable after bad import (8 refs)', (await page.$$('#refList .refcard')).length === 8);

  // Add a game -> separate entry
  await page.fill('#addName', 'Test Game');
  await page.fill('#addLink', 'https://example.com/test');
  await page.click('#addGameBtn');
  const cards = await page.$$('#refList .refcard');
  const newCard = await page.$('#refList .refcard[data-ref-id="test-game"]');
  check('adding a game creates a separate entry', cards.length === 9 && !!newCard);
  check('new entry is not researched', (await newCard.textContent()).includes('not researched'));
  const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('arpgwb.state.v1')).references.length);
  check('new entry saved to localStorage', stored === 9);

  // Edit a reference -> status user-edited, persisted after reload
  await page.click('#refList .refcard[data-ref-id="test-game"] button:has-text("Edit")');
  await page.fill('#refEditor input[data-dim-score="progression"]', '42');
  await page.fill('#refEditor input[data-dim-score="monetization"]', '150');
  await page.click('#ed-save');
  check('invalid score blocks save with error', (await page.textContent('#refEditor')).includes('score must be empty or 0-100'));
  await page.fill('#refEditor input[data-dim-score="monetization"]', '10');
  await page.click('#ed-save');
  await page.reload();
  const edited = await page.evaluate(() => JSON.parse(localStorage.getItem('arpgwb.state.v1')).references.find((r) => r.id === 'test-game'));
  check('edit persists and marks user-edited', edited.status === 'user-edited' && edited.dimensions.progression.score === 42);

  // Weight change changes top-2 ranking
  await tab(page, 'scoring');
  // Configure my game so two references compete on different dimensions.
  for (const [k, v] of Object.entries({ upgradeRisk: 50, tradeFreedom: 50, autoPlay: 30, monetization: 30, campaignSpeed: 50 })) await setRange(page, '#p-' + k, v);
  const rankOrder = () => page.$$eval('#rankTable tbody tr', (rows) => rows.slice(0, 2).map((r) => r.getAttribute('data-rank-id')));
  const before = await rankOrder();
  for (const k of ['progression', 'quest', 'itemization', 'community', 'platform']) await setRange(page, '#w-' + k, 0);
  await setRange(page, '#w-monetization', 3);
  const monoOnly = await rankOrder();
  for (const k of ['quest', 'itemization', 'community', 'platform', 'monetization']) await setRange(page, '#w-' + k, 0);
  await setRange(page, '#w-progression', 3);
  const progOnly = await rankOrder();
  check('changing weights changes top-2 ranking', JSON.stringify(monoOnly) !== JSON.stringify(progOnly), before + ' | mon:' + monoOnly + ' | prog:' + progOnly);
  // Expected: with only monetization weighted (mine = 30), top is a reference with monetization score nearest 30.
  check('monetization-only ranking picks nearest monetization score', monoOnly[0] === 'mu-online-classic' || monoOnly[0] === 'diablo-iv', monoOnly[0]);
  await page.click('#resetWeights');

  // Each conflict rule fires and clears
  await tab(page, 'conflicts');
  const ruleState = (id) => page.textContent('tr[data-rule="' + id + '"] td:last-child');
  const cases = [
    ['free-trade-full-auto', { tradeFreedom: 85, autoPlay: 85 }, { autoPlay: 20 }],
    ['destruction-aggressive-monetization', { upgradeRisk: 85, monetization: 85 }, { monetization: 20 }],
    ['fast-progression-thin-endgame', { campaignSpeed: 85, endgameDepth: 20 }, { endgameDepth: 70 }]
  ];
  for (const [id, fire, clear] of cases) {
    for (const [k, v] of Object.entries(fire)) await setRange(page, '#p-' + k, v);
    const fired = (await ruleState(id)) === 'FIRED' && !!(await page.$('#conflictsCard [data-issue="' + id + '"]'));
    for (const [k, v] of Object.entries(clear)) await setRange(page, '#p-' + k, v);
    const cleared = (await ruleState(id)) === 'clear' && !(await page.$('#conflictsCard [data-issue="' + id + '"]'));
    check('rule ' + id + ' fires and clears', fired && cleared);
  }
  // Recommendations are labeled separately from conflicts
  await page.selectOption('#p-platform', 'Mobile');
  await setRange(page, '#p-autoPlay', 5);
  check('recommendation shown in its own section', !!(await page.$('#recsCard [data-issue="rec-mobile-manual"]')) && !(await page.$('#conflictsCard [data-issue="rec-mobile-manual"]')));
  // Readout lists a fired conflict as a top risk
  await setRange(page, '#p-campaignSpeed', 90); await setRange(page, '#p-endgameDepth', 10);
  check('readout top risks include fired conflict', (await page.textContent('#ro-risks')).includes('Fast progression with limited endgame content'));

  // Prompt JSON parses and validates
  await tab(page, 'prompt');
  await page.selectOption('#promptCategory', 'Economy');
  const json = await page.textContent('#promptJson');
  let parsed = null; try { parsed = JSON.parse(json); } catch (e) { /* stays null */ }
  check('generated JSON parses', !!parsed && parsed.category === 'Economy' && parsed.schema === 'arpg-workbench.prompt/v1');
  check('JSON validation status shown', (await page.textContent('#promptStatus')).includes('JSON valid'));
  check('JSON contains conflicts and selected references', parsed && parsed.conflicts.length >= 1 && parsed.selectedReferences.length === 2);
  await page.fill('#savedIdeas', 'my saved idea');
  await page.dispatchEvent('#savedIdeas', 'input');

  // My game: add item
  await tab(page, 'mygame');
  await page.fill('#item-name', 'Rusty Sword'); await page.selectOption('#item-type', 'Weapon'); await page.click('#item-save');
  check('item added', (await page.textContent('#itemsTable')).includes('Rusty Sword'));

  // Valid import replaces DB
  const exported = await page.evaluate(() => localStorage.getItem('arpgwb.state.v1'));
  const good = JSON.parse(exported); good.references = good.references.slice(0, 2);
  const goodPath = path.join(tmp, 'good.json'); fs.writeFileSync(goodPath, JSON.stringify(good));
  await tab(page, 'data');
  await page.setInputFiles('#importFile', goodPath);
  await page.waitForSelector('#importMsg .ok');
  check('valid import replaces the database', (await page.$$('#refList .refcard')).length === 2);

  // Reset: cancel keeps data, confirm restores samples
  await page.click('#resetBtn');
  check('reset asks for confirmation and states what it clears', (await page.textContent('.modal')).includes('saved ideas'));
  await page.click('#modalCancel');
  check('cancel keeps data', (await page.$$('#refList .refcard')).length === 2);
  await page.click('#resetBtn'); await page.click('#modalOk');
  const after = await page.evaluate(() => JSON.parse(localStorage.getItem('arpgwb.state.v1')));
  check('reset restores samples, sliders, clears ideas and my game',
    (await page.$$('#refList .refcard')).length === 8 && after.ideas === '' && after.myGame.items.length === 0 &&
    after.myGame.config.autoPlay === 30 && (await page.inputValue('#p-autoPlay')) === '30');

  // Mobile layout
  await page.setViewportSize({ width: 390, height: 844 });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  check('no horizontal overflow at 390px wide', overflow <= 1, 'overflow ' + overflow);
  await page.screenshot({ path: path.join(tmp, 'mobile.png'), fullPage: false });
  await page.setViewportSize({ width: 1366, height: 900 });
  await tab(page, 'summary');
  await page.screenshot({ path: path.join(tmp, 'desktop.png'), fullPage: true });
  console.log('screenshots in ' + tmp);

  check('no page errors', errors.length === 0, errors.join(' | '));
  await browser.close();
  console.log(failures ? failures + ' check(s) failed' : 'All acceptance checks passed');
  process.exit(failures ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
