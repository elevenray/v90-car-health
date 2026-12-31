const test = require('node:test'), eq = require('node:assert').strict;
const { assess, CODES } = require('../src/Health.js');
const good = [2480, 2480, 2410, 2410], scan = (codes = [], tires = good) => assess({ tires, open: [], obd: { codes } });

test("Ray's scan, P0111: 88 and seven of ten checked", () => {
  const a = scan(['P0111']);
  eq.equal(a.score, 88); eq.equal(a.systems.Engine, 'warn'); eq.equal(a.checked, 7); eq.equal(a.total, 10);
});
test('no adapter: no score, and nothing unread looks healthy', () => {
  const a = assess({ tires: good, open: [], obd: null });
  eq.equal(a.score, null); eq.equal(a.systems.Engine, 'off'); eq.equal(a.systems.Airbags, 'off');
});
test('no data at all: everything is off', () => {
  for (const r of [undefined, null, {}]) { const a = assess(r); eq.equal(a.checked, 0); eq.equal(a.score, null); }
});
test('a tire at 0 or missing is unknown, not flat and not fine', () => {
  for (const v of [0, null, undefined, NaN, -1]) {
    const a = scan([], [2480, v, 2410, 2410]); eq.equal(a.systems.Tires, 'off'); eq.equal(a.issues.length, 0);
  }
});
test('one low tire is found even when another is unread', () => {
  const a = scan([], [2480, 1860, null, 2410]); eq.equal(a.systems.Tires, 'warn'); eq.equal(a.issues[0].name, 'Front right tire is low, 27 psi');
});
test('tire limit: 2249 is low, 2250 is not', () => {
  eq.equal(scan([], [2249, 2480, 2480, 2480]).systems.Tires, 'warn'); eq.equal(scan([], [2250, 2480, 2480, 2480]).systems.Tires, 'ok');
});
test('unknown code is reported, never dropped', () => {
  const a = scan(['P1234']); eq.equal(a.issues[0].unknown, true); eq.equal(a.score, 90);
});
test('a code named like an object method is still unknown', () => eq.equal(scan(['toString']).issues[0].unknown, true));
test('duplicate codes count once; the score adds up and stops at 0', () => {
  eq.equal(scan(['P0111', 'P0111']).score, 88); eq.equal(scan(Object.keys(CODES)).score, 30);
  eq.equal(scan([...Object.keys(CODES)], [1000, 1000, 1000, 1000]).score, 0);
});
test('worst issue comes first', () => eq.equal(scan(['P0111', 'P0302']).issues[0].id, 'P0302'));
