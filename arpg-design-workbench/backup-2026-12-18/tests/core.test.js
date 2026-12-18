// Unit tests for the pure core of ARPG Design Workbench (scoring, conflicts, validation, prompt schema).
// Run: node --test tests/core.test.js   (Node 18+, no dependencies)
// The pure core is extracted from ../index.html between the PURE-CORE markers, so the app stays one file.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const m = html.match(/\/\/ ==== PURE-CORE-START ====([\s\S]*?)\/\/ ==== PURE-CORE-END ====/);
if (!m) throw new Error('PURE-CORE markers not found in index.html');
// Runs with only a local `module`: Node has no document, window or localStorage, so any DOM access would throw.
const mod = { exports: {} };
new Function('module', 'var ARPGWB; ' + m[1])(mod);
const W = mod.exports;
const { Model, Scoring, Conflicts, Prompt } = W;
const NOW = '2026-12-18T12:00:00.000Z';
const clone = (x) => JSON.parse(JSON.stringify(x));
const params = (over) => Object.assign({}, Model.DEFAULT_PARAMS, over || {});

function ref(id, scores, platforms) {
  const r = Model.makeReference(id, '', [], NOW);
  r.id = id; r.platforms = platforms || [];
  Model.DIM_KEYS.forEach((k, i) => { r.dimensions[k].score = scores[i]; });
  return r;
}

test('profile maps sliders to 0-100 with the documented formulas', () => {
  const p = Scoring.profileFromParams(params({ upgradeRisk: 100, tradeFreedom: 0, autoPlay: 50, monetization: 80, campaignSpeed: 20 }));
  assert.equal(p.progression, 0.7 * 20 + 0.3 * 50);           // 29
  assert.equal(p.quest, 0.8 * 50 + 0.2 * 20);                 // 44
  assert.equal(p.itemization, 60);                            // 0.6*100 + 0.4*0
  assert.equal(p.monetization, 80);
  assert.equal(p.community, 0.5 * 80 + 0.3 * 100 + 0.2 * 50); // 80
  const lo = Scoring.profileFromParams(params({ upgradeRisk: 0, tradeFreedom: 0, autoPlay: 0, monetization: 0, campaignSpeed: 0 }));
  const hi = Scoring.profileFromParams(params({ upgradeRisk: 100, tradeFreedom: 100, autoPlay: 100, monetization: 100, campaignSpeed: 100 }));
  Model.DIM_KEYS.forEach((k) => { assert.equal(lo[k], 0); assert.equal(hi[k], 100); });
});

test('identical profile scores 100, opposite scores 0', () => {
  const p = params({ upgradeRisk: 0, tradeFreedom: 0, autoPlay: 0, monetization: 0, campaignSpeed: 0, platform: 'PC' });
  const w = Model.defaultWeights();
  assert.equal(Scoring.similarity(p, ref('same', [0, 0, 0, 0, 0], ['PC']), w).score, 100);
  assert.equal(Scoring.similarity(p, ref('opp', [100, 100, 100, 100, 100], ['Mobile']), w).score, 0);
});

test('unscored reference gets null score and ranks last', () => {
  const refs = [Model.makeReference('Empty', '', [], NOW), ref('a', [50, 50, 50, 50, 50])];
  const r = Scoring.rank(params(), refs, Model.defaultWeights());
  assert.equal(r[0].refId, 'a');
  assert.equal(r[1].score, null);
  assert.equal(r[1].coverage, '0/5');
  assert.equal(Scoring.topMatches(params(), refs, Model.defaultWeights(), 2).length, 1);
});

test('platform fit rules', () => {
  assert.equal(Scoring.platformFit('PC', ['PC', 'Console']), 100);
  assert.equal(Scoring.platformFit('Mobile', ['PC']), 0);
  assert.equal(Scoring.platformFit('Cross-Play', ['PC', 'Mobile']), 100);
  assert.equal(Scoring.platformFit('Cross-Play', ['mobile']), 50);
  assert.equal(Scoring.platformFit('Cross-Play', []), 0);
});

test('changing a weight changes the top-2 ranking as expected', () => {
  // My profile: every dimension 50 except monetization 0.
  const p = params({ upgradeRisk: 50, tradeFreedom: 50, autoPlay: 50, monetization: 0, campaignSpeed: 50 });
  const prof = Scoring.profileFromParams(p);
  // A matches monetization exactly but differs on progression; B matches progression but not monetization.
  const A = ref('A', [prof.progression + 40, prof.quest, prof.itemization, 0, prof.community]);
  const B = ref('B', [prof.progression, prof.quest, prof.itemization, 30, prof.community]);
  const C = ref('C', [100, 100, 100, 100, 100]);
  const w = Model.defaultWeights(); w.platform = 0;
  const base = Scoring.topMatches(p, [A, B, C], w, 2).map((x) => x.refId);
  assert.deepEqual(base, ['A', 'B']); // monetization weight 1.5 favours A
  const w2 = Object.assign({}, w, { monetization: 0, progression: 3 });
  const after = Scoring.topMatches(p, [A, B, C], w2, 2).map((x) => x.refId);
  assert.deepEqual(after, ['B', 'A']); // progression now dominates
  // Zero weight excludes a dimension entirely
  const only = Object.assign({}, Model.defaultWeights(), { progression: 0, quest: 0, itemization: 0, community: 0, platform: 0, monetization: 1 });
  assert.equal(Scoring.similarity(p, A, only).score, 100);
});

test('per-dimension explanations are present for top matches', () => {
  const s = Model.defaultState(NOW);
  const top = Scoring.topMatches(s.myGame.config, s.references, s.weights, 2);
  assert.equal(top.length, 2);
  top.forEach((m) => {
    assert.equal(m.parts.length, 6);
    m.parts.forEach((p) => assert.ok(p.explanation.length > 0));
  });
});

const ruleFires = (id, p) => Conflicts.evaluate(p).some((c) => c.id === id);

test('rule free-trade-full-auto fires and clears', () => {
  assert.ok(ruleFires('free-trade-full-auto', params({ tradeFreedom: 80, autoPlay: 90 })));
  assert.ok(ruleFires('free-trade-full-auto', params({ tradeFreedom: 70, autoPlay: 70 }))); // boundary
  assert.ok(!ruleFires('free-trade-full-auto', params({ tradeFreedom: 80, autoPlay: 69 })));
  assert.ok(!ruleFires('free-trade-full-auto', params({ tradeFreedom: 20, autoPlay: 100 })));
});

test('rule destruction-aggressive-monetization fires and clears', () => {
  assert.ok(ruleFires('destruction-aggressive-monetization', params({ upgradeRisk: 85, monetization: 90 })));
  assert.ok(!ruleFires('destruction-aggressive-monetization', params({ upgradeRisk: 85, monetization: 40 })));
  assert.ok(!ruleFires('destruction-aggressive-monetization', params({ upgradeRisk: 10, monetization: 90 })));
});

test('rule fast-progression-thin-endgame fires and clears', () => {
  assert.ok(ruleFires('fast-progression-thin-endgame', params({ campaignSpeed: 90, endgameDepth: 20 })));
  assert.ok(!ruleFires('fast-progression-thin-endgame', params({ campaignSpeed: 90, endgameDepth: 60 })));
  assert.ok(!ruleFires('fast-progression-thin-endgame', params({ campaignSpeed: 40, endgameDepth: 20 })));
});

test('rules have the required shape; conflicts sort by severity and differ from recommendations', () => {
  Conflicts.RULES.forEach((r) => {
    assert.ok(r.id && Array.isArray(r.inputs) && typeof r.condition === 'function' && r.explanation && r.solutions.length);
    assert.ok(['Low', 'Medium', 'High'].includes(r.severity));
  });
  const all = Conflicts.evaluate(params({ tradeFreedom: 90, autoPlay: 90, upgradeRisk: 90, monetization: 90, campaignSpeed: 90, endgameDepth: 10 }));
  assert.deepEqual(all.map((c) => c.severity), ['High', 'High', 'Medium']);
  all.forEach((c) => assert.equal(c.kind, 'conflict'));
  assert.equal(Conflicts.evaluate(Model.DEFAULT_PARAMS).length, 0); // defaults are clean
  const recs = Conflicts.recommend(params({ platform: 'Mobile', autoPlay: 5 }), { ranking: [] });
  assert.ok(recs.length > 0);
  recs.forEach((r) => assert.equal(r.kind, 'recommendation'));
  // top risks put conflicts before recommendations
  const top = Conflicts.topRisks(params({ platform: 'Mobile', autoPlay: 5, campaignSpeed: 90, endgameDepth: 10 }), { ranking: [] }, 2);
  assert.equal(top[0].kind, 'conflict');
});

test('default state and samples validate; sample entries are not researched and subjective', () => {
  const s = Model.defaultState(NOW);
  assert.deepEqual(Model.validateState(clone(s)).errors, []);
  assert.equal(s.references.length, 8);
  const samples = s.references.filter((r) => r.sample);
  assert.equal(samples.length, 6);
  samples.forEach((r) => {
    assert.equal(r.status, 'not researched');
    assert.equal(r.sample, true);
    Model.DIM_KEYS.forEach((k) => { assert.equal(r.dimensions[k].flag, 'subjective'); assert.equal(r.dimensions[k].note, ''); });
  });
});

test('researched entries are complete, sourced and marked researched', () => {
  const refs = Model.defaultState(NOW).references.filter((r) => r.status === 'researched');
  assert.deepEqual(refs.map((r) => r.id), ['diablo-ii-resurrected', 'path-of-exile']);
  refs.forEach((r) => {
    assert.equal(r.sample, false);
    assert.ok(r.link.startsWith('https://'));
    assert.ok(r.platforms.length > 0 && Number.isInteger(r.releaseYear));
    assert.equal(typeof r.notes, 'string');
    Model.DIM_KEYS.forEach((k) => {
      const d = r.dimensions[k];
      assert.ok(d.note.length > 0, r.id + '.' + k + ' note');
      assert.ok(/^https:\/\//.test(d.sourceUrl), r.id + '.' + k + ' source');
      assert.ok(Model.FLAGS.includes(d.flag));
      if (d.score !== null) assert.match(d.note, /Score \d+/);
    });
  });
  assert.match(refs[0].notes, /no official Diablo II mobile version/);
  const bad = clone(Model.defaultState(NOW)); bad.references[6].notes = 5;
  assert.ok(Model.validateState(bad).errors.some((e) => /notes/.test(e)));
});

test('import validation rejects malformed input with clear errors', () => {
  assert.equal(Model.parseImport('{not json').ok, false);
  assert.match(Model.parseImport('{not json').errors[0], /Not valid JSON/);
  assert.equal(Model.parseImport('[]').ok, false);
  const s = clone(Model.defaultState(NOW));
  s.references[1].dimensions.quest.score = 150;
  s.references[2].status = 'done';
  s.references.push(clone(s.references[0])); // duplicate id
  const res = Model.parseImport(JSON.stringify(s));
  assert.equal(res.ok, false);
  assert.ok(res.errors.some((e) => e.startsWith('references[1].dimensions.quest.score')));
  assert.ok(res.errors.some((e) => e.startsWith('references[2].status')));
  assert.ok(res.errors.some((e) => /duplicate id/.test(e)));
  assert.equal(Model.parseImport(JSON.stringify(Model.defaultState(NOW))).ok, true);
});

test('makeReference creates a separate, empty, not-researched entry with a unique id', () => {
  const r1 = Model.makeReference('Path of Exile', 'https://example.com', ['diablo-ii'], NOW);
  const r2 = Model.makeReference('Path of Exile', '', [r1.id], NOW);
  assert.notEqual(r1.id, r2.id);
  assert.equal(r1.status, 'not researched');
  Model.DIM_KEYS.forEach((k) => assert.equal(r1.dimensions[k].score, null));
});

test('generated prompt JSON parses and validates against the fixed schema', () => {
  for (const cat of Prompt.CATEGORIES) {
    const s = Model.defaultState(NOW);
    Object.assign(s.myGame.config, { tradeFreedom: 90, autoPlay: 90 });
    const payload = Prompt.buildPayload(s, cat, NOW);
    const parsed = JSON.parse(JSON.stringify(payload));
    assert.deepEqual(Prompt.validatePayload(parsed), []);
    assert.equal(parsed.category, cat);
    assert.equal(parsed.conflicts[0].id, 'free-trade-full-auto');
    assert.equal(parsed.selectedReferences.length, 2);
    assert.ok(Prompt.buildText(payload).includes(cat));
  }
  assert.ok(Prompt.validatePayload({ schema: 'x' }).length > 0);
});
