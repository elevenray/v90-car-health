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

const H = require('../src/Health.js'), { SAMPLES } = require('../src/Samples.js'), fs = require('node:fs'), path = require('node:path');
test('the five samples: score, headline and what is wrong', () => {
  const seen = SAMPLES.map(s => { const a = assess(s.reading); return [s.name, a.score, H.level(a), H.headline(a), H.subline(a), a.issues.map(i => i.brief)]; });
  const seven = '7 of 10 systems checked';
  eq.deepEqual(seen, [
    ['Your scan', 88, 'warn', 'One thing to check', seven, ['P0111, intake air temperature reading looks wrong']],
    ['Low tire', 90, 'warn', 'One thing to check', seven, ['Front right tire at 27 psi']],
    ['Weak battery', 82, 'warn', 'One thing to check', seven, ['P0562, system voltage is low']],
    ['Misfire', 60, 'bad', 'Act on this now', seven, ['P0302, cylinder 2 is misfiring']],
    ['No adapter', null, 'off', 'Engine not checked', 'Plug in the adapter to get a score', []]]);
});
test('every issue of a sample has its readings', () => {
  for (const s of SAMPLES) eq.deepEqual(assess(s.reading).issues.map(i => i.id), Object.keys(s.evidence));
});
test('headline: several issues, only a door, nothing wrong, nothing read', () => {
  const line = r => H.headline(assess(r)), none = { codes: [] };
  eq.equal(line({ tires: [1860, 1860, 2410, 2410], obd: none }), '2 things to check');
  eq.equal(line({ tires: good, open: ['Tailgate'], obd: none }), 'Something is open');
  eq.equal(line({ tires: good, open: [], obd: none }), 'No issues found');
  eq.equal(line(null), 'Nothing checked yet');
});
test('without fault codes the level is never ok, and a low tire still shows', () => {
  eq.equal(H.level(assess({ tires: good, open: [] })), 'off'); eq.equal(H.level(assess({ tires: [1860, 2480, 2410, 2410] })), 'warn');
});
test('tires for the page: an unread one has no number and is not low', () => {
  eq.deepEqual(scan([], [2480, 1860, 0, null]).tires, [{ psi: 36, low: false }, { psi: 27, low: true }, { psi: null, low: false }, { psi: null, low: false }]);
  eq.deepEqual(assess(null).tires.map(t => t.psi), [null, null, null, null]);
});
test('the systems come in the order of the page', () => eq.deepEqual(Object.keys(assess(null).systems),
  ['Engine', 'Ignition', 'Fuel system', 'Battery', 'Exhaust', 'Tires', 'Doors', 'Transmission', 'Brakes and ABS', 'Airbags']));
test('words for a state: unread is "Not checked" for every system', () => {
  for (const s of Object.keys(assess(null).systems)) eq.equal(H.stateText(s, 'off'), 'Not checked');
  eq.deepEqual([H.stateText('Doors', 'ok'), H.stateText('Doors', 'warn'), H.stateText('Tires', 'ok'), H.stateText('Engine', 'ok'), H.stateText('Tires', 'warn'), H.stateText('Ignition', 'bad')],
    ['Closed', 'Open', 'Normal', 'No faults', 'Check soon', 'Act now']);
});
test('each code can be explained in full', () => {
  for (const c of Object.values(CODES)) { eq.ok(c.name && c.urgency && c.meaning); eq.ok(c.causes.length && c.first.length); }
});
test('src/ is ES5, which is all the unit takes', () => {
  const dir = path.join(__dirname, '../src');
  for (const f of fs.readdirSync(dir)) {
    const code = fs.readFileSync(path.join(dir, f), 'utf8').replace(/"(?:[^"\\\n]|\\.)*"|\/\/[^\n]*/g, '""');
    eq.doesNotMatch(code, /=>|`|\.\.\.|\b(let|const|class)\b/, f);
  }
});

const car = over => Object.assign({ tires: [2475, 2475, 2400, 2400], seen: 511, open: 0, range: 412, fuelLast: 90, fuelAverage: 97 }, over);
const doors = over => H.stateText('Doors', assess(H.fromCar(car(over))).systems.Doors);
test('doors from the car: closed only if all five are seen shut; an open one counts even if another is not seen', () => {
  eq.deepEqual([doors(), doors({ seen: 0 }), doors({ seen: 510 }), doors({ seen: 31 }), doors({ open: 16 }), doors({ seen: 2, open: 2 })],
    ['Closed', 'Not checked', 'Not checked', 'Closed', 'Open', 'Open']);
});
test('a window or the roof is no door', () => {
  eq.equal(doors({ open: 1 << 6 }), 'Closed');
  const now = Object.fromEntries(H.nowLines(car({ open: 1 << 4 | 1 << 6 })));
  eq.deepEqual([now['Doors and tailgate'], now.Windows, now.Roof], ['Tailgate open', 'Window 2 open', 'Not checked']);
});
test('the car alone: no score, nothing healthy that was not read, -1 is not checked', () => {
  const a = assess(H.fromCar(car())), none = assess(H.fromCar({ tires: [-1, -1, -1, -1], seen: 0, open: 0, range: -1, fuelLast: -1, fuelAverage: -1 }));
  eq.equal(a.score, null); eq.equal(a.checked, 2); eq.equal(none.checked, 0); eq.equal(H.level(none), 'off');
  for (const l of H.nowLines({ seen: 0, open: 0, range: -1, fuelLast: -1, fuelAverage: -1 })) eq.equal(l[1], 'Not checked', l[0]);
});
test('a low tire of the car does not claim a corner as sure', () => {
  const i = assess(H.fromCar(car({ tires: [2475, 1860, 2400, 2400] }))).issues[0];
  eq.equal(i.name, 'A tire is low, 27 psi'); eq.match(i.first[0], /all four.*not confirmed/);
});
test('fuel use, range and tires in words', () => {
  eq.deepEqual([H.mpg(97), H.mpg(0), H.mpg(-1), H.rangeText(412), H.rangeText(0)], ['24 mpg', 'Not checked', 'Not checked', '412 (miles or km not known)', 'Not checked']);
  eq.deepEqual([H.tiresText(assess(H.fromCar(car())).tires), H.tiresText(assess(null).tires)], ['36, 36, 35, 35 psi', 'Not checked']);
});
