#!/usr/bin/env python3
"""Runs the built program in the kit's simulator, and qml/ in the PC's Qt 6 with a stand-in for the program.

  run.py package-folder/ output-folder/ [part...]

kit/sim/ihu_app.py has the helpers and says what this cannot show. A pass says nothing about a car."""
import os
import re
import sys
from pathlib import Path

KIT = Path(os.environ.get('KIT') or Path(__file__).resolve().parents[1] / 'kit')
sys.path.insert(0, str(KIT / 'sim'))
import ihu_app  # noqa: E402
from ihu_app import App  # noqa: E402
for part in (ihu_app, ihu_app.ihu_logs, ihu_app.ihu_loop, ihu_app.ihu_trouble): part.SIM = Path(__file__).resolve().parent / 'car_sim.py'      # the kit's checks run with a car too

app = App(sys.argv[1], sys.argv[2], sys.argv[3:])


SEVEN = '7 of 10 systems checked'
GOOD = ['36', '36', '35', '35']
# name, title, second line, score, tires, states that are not the usual ones, and what the issue's page and the score's page say
SCENES = [
    ('Your scan', 'One thing to check', SEVEN, '88', GOOD, {'Engine': 'Check soon'},
     ['P0111 · Engine', 'Intake air temperature reading looks wrong', '97 °F'], ['P0111, intake air temperature reading looks wrong', '−12']),
    ('Low tire', 'One thing to check', SEVEN, '90', ['36', '27', '35', '35'], {'Tires': 'Check soon'},
     ['Tires', 'Front right tire is low, 27 psi', '27 psi'], ['Front right tire at 27 psi', '−10']),
    ('Weak battery', 'One thing to check', SEVEN, '82', GOOD, {'Battery': 'Check soon'},
     ['P0562 · Battery', 'System voltage is low', '8.9 V'], ['P0562, system voltage is low', '−18']),
    ('Misfire', 'Act on this now', SEVEN, '60', GOOD, {'Ignition': 'Act now'},
     ['P0302 · Ignition', 'Cylinder 2 is misfiring', '148'], ['P0302, cylinder 2 is misfiring', '−40']),
    ('No adapter', 'Engine not checked', 'Plug in the adapter to get a score', '–', GOOD, dict.fromkeys(['Engine', 'Ignition', 'Fuel system', 'Battery', 'Exhaust'], 'Not checked'),
     ['Fault codes not read'], ['No score without engine data'])]
STATES = {'Engine': 'No faults', 'Ignition': 'No faults', 'Fuel system': 'No faults', 'Battery': 'No faults', 'Exhaust': 'No faults', 'Tires': 'Normal', 'Doors': 'Closed',
          'Transmission': 'Not checked', 'Brakes and ABS': 'Not checked', 'Airbags': 'Not checked'}


# ---- the program and a made-up car (car_sim.py) ----
RUN = '--state 0.3,3 --exit-after 3 '
ABSENT, CUT = 'This unit does not give it', 'Left out: the app ended while asking it'
NOT_CHECKED = {'tires': {'tire1': '-1', 'tire2': '-1', 'tire3': '-1', 'tire4': '-1'}, 'doors': {'partsState': '0', 'partsSeen': '0', 'partsOpen': '0'},
               'range': {'range': '-1'}, 'fuel': {'fuelLast': '-1', 'fuelAverage': '-1'}}
GIVEN = {'tires': {'tire1': '2475', 'tire2': '2475', 'tire3': '2400', 'tire4': '2400'}, 'doors': {'partsState': '1', 'partsSeen': '0', 'partsOpen': '0'},
         'range': {'range': '412'}, 'fuel': {'fuelLast': '90', 'fuelAverage': '97'}}


def told(log):
    """what the page has at the end: {name: text}"""
    return {m[1]: m[2].strip().strip("'") for m in re.finditer(r"main\.qml gets (\w+) (.*)", log)}


def check(log, says={}, values={}):
    """the app is there to its end, each source says this, and the page has these values: by default all four work"""
    got, bad = told(log), [] if '--exit-after reached' in log else ['the app did not stay open']
    for s in GIVEN:
        want = {f'{s}Says': says.get(s, 'Works'), **(GIVEN[s] if says.get(s, 'Works') == 'Works' else NOT_CHECKED[s]), **values.get(s, {})}
        bad += [f'{k} is {got.get(k)!r}, not {v!r}' for k, v in want.items() if got.get(k) != v]
    return bad


def marks(name): return [f'{p.name} stays' for p in app.data(name).glob('asking-*')]


def car(name, args='', says={}, values={}, asked=None):
    log, bad, _ = app.unit(name, RUN + args)
    bad += check(log, says, values) + marks(name)
    first = re.findall(r'sim: (\w+) is asked first, under (.*)', log)
    bad += [f'{s} is asked under {m}' for s, m in first if m != f'asking-{s}']
    want = [s for s in GIVEN if says.get(s, 'Works') == 'Works'] if asked is None else asked
    if [s for s, _ in first] != want: bad.append(f'asked: {first}, not {want}')
    return bad


def car_ends(source):
    """the first question ends the app. The next start leaves that one source out, the other three work, and so at every start after it"""
    name = f'ends-{source}'
    log, bad, _ = app.unit(name, f'{RUN}--ends {source}')
    if f'{source} ends the app' not in log: bad.append('the car did not end the app')
    if not (app.data(name) / f'asking-{source}').is_file(): bad.append('no mark is left')
    for again in (1, 2):
        log, more, _ = app.unit(name, f'{RUN}--ends {source}')
        bad += [f'start {again + 1}: {b}' for b in more + check(log, {source: CUT})]
    (app.data(name) / f'asking-{source}').write_bytes(b'0.0.1-other')
    log, more, _ = app.unit(name, RUN)
    return bad + [f'another version: {b}' for b in more + check(log)]


def car_shut():
    """the owner says that all is shut; a door opens; the next start still knows; a 0 is no reading"""
    shut, opened, one_silent = '01' * 9 + '00' * 5, '0102' + '01' * 7 + '00' * 5, '0001' + '01' * 7 + '00' * 5
    log, bad, _ = app.unit('shut', f'--state 0.3,3 --exit-after 6 --raw doors,{shut} --signal 1.5,allShut --then 3.5,doors,{opened}')
    seen = [(m[1], m[2]) for m in re.finditer(r'main\.qml gets (partsSeen|partsOpen|partsState) (\d+)', log)]
    if not (('partsSeen', '511') in seen and ('partsOpen', '0') in seen[seen.index(('partsSeen', '511')):]): bad.append('shut doors are not seen as shut')
    bad += check(log, values={'doors': {'partsState': '2', 'partsSeen': '511', 'partsOpen': '2', 'shutSays': 'Saved'}})
    log, more, _ = app.unit('shut', f'{RUN}--raw doors,{one_silent}')
    bad += more + [f'next start: {b}' for b in check(log, values={'doors': {'partsState': '2', 'partsSeen': '510', 'partsOpen': '0'}})]
    log, more, _ = app.unit('shut-zeros', f'{RUN}--raw doors,{"00" * 14} --signal 1.5,allShut')
    if (app.data('shut-zeros') / 'shut').exists(): bad.append('zeros are saved as shut')
    return bad + more + check(log, values={'doors': {'shutSays': 'Not saved: the car does not give the doors'}})


def car_private():
    """range and fuel use are not in the log that other apps can read"""
    log, bad, root = app.unit('private', RUN)
    text = b''.join(f.read_bytes() for f in (root / 'HDD3/homebrew/logs').rglob('*.log')).decode()
    if '[tires] Works: 99 99 96 96' not in text: bad.append('the log does not have the tires')
    return bad + [f'the log has {ln!r}' for ln in text.splitlines() if re.search(r'\[(range|fuel)\]', ln) and not ln.rstrip().endswith('Works')]


LEFT_OUT = lambda why: dict.fromkeys(GIVEN, why)
CARS = {
    'car': lambda: car('car'),
    'no-settings-dll': lambda: car('no-settings-dll', '--without appsettinglib.dll', {'tires': ABSENT, 'fuel': ABSENT}),
    'no-signals-dll': lambda: car('no-signals-dll', '--without qtvictoriaif.dll', {'doors': ABSENT, 'range': ABSENT}),
    'no-tires': lambda: car('no-tires', '--lacks GetTirePressure', {'tires': ABSENT}),
    'no-doors': lambda: car('no-doors', '--lacks GetInfoExtension', {'doors': ABSENT}),
    'no-range': lambda: car('no-range', '--lacks GetInfo@', {'range': ABSENT}),
    'no-fuel': lambda: car('no-fuel', '--lacks GetAvgFuel', {'fuel': ABSENT}),
    'odd-doors': lambda: car('odd-doors', f'--raw doors,{"01" * 16}', {'doors': 'Left out: 16 bytes, expected 14'}, {'doors': {'doorsRaw': ' '.join(['01'] * 16)}}, asked=list(GIVEN)),
    'odd-range': lambda: car('odd-range', f'--raw range,{"07" * 60}', {'range': 'Left out: 60 bytes, expected 40'}, asked=list(GIVEN)),
    'zeros': lambda: car('zeros', f'--raw tires,00ff00ff --raw doors,{"00" * 14} --raw range,{"00" * 40} --raw fuel,{"00" * 8}',
                         values={**{s: NOT_CHECKED[s] for s in ('tires', 'range', 'fuel')}, 'doors': {'partsState': '1'}}),
    'unit-3.0': lambda: car('unit-3.0', '--unit 3.0', LEFT_OUT('Left out: this is no IHU 3.2'), asked=[]),
    'unit-none': lambda: car('unit-none', '--unit none', LEFT_OUT('Left out: this is no IHU 3.2'), asked=[]),
    'disk-full': lambda: car('disk-full', '--fail full', LEFT_OUT('Left out: the disk takes no mark'), asked=[]),
    **{f'ends-{s}': lambda s=s: car_ends(s) for s in GIVEN},
    'shut': car_shut, 'private': car_private,
}


def page():
    from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
    from PySide6.QtTest import QTest
    p = app.page()
    if p.bad: return p.result()

    def shown(item=None):
        """what is visible, also what a Repeater made, which findChild does not see"""
        for c in (item or p.view.contentItem()).childItems():
            if c.isVisible():
                yield c
                yield from shown(c)

    def named(name): return next((i for i in shown() if i.objectName() == name), None)

    def texts(): return [i for i in shown() if i.property('paintedWidth') is not None and i.property('text')]

    def tap(name):
        p.view.grabWindow()         # Qt puts a grid's items in their places only when it draws: before that they lie on each other
        i = named(name)
        if not i: p.bad.append(f'nothing visible is named {name}'); return
        c = i.mapToScene(i.boundingRect().center())
        QTest.mouseClick(p.view, Qt.LeftButton, Qt.NoModifier, QPoint(int(c.x()), int(c.y())))
        p.app.processEvents()

    def clear(where, im):
        """the unit's own bars are left alone: the status bar above 56 and the climate controls from 912, in the picture and for touches"""
        x, w = p.get('placeX'), p.get('placeWidth')
        for at in range(x + 2, x + w, 40):
            for y in (0, 55, 912, 960, 1023): p.expect(f'{where}: the unit\'s bar at {at},{y}', im.pixelColor(at, y).name(), '#4060a0')
        p.expect(f'{where}: the page reaches the climate controls', im.pixelColor(x + 100, 911).name() != '#4060a0', True)
        for i in shown():
            if i.metaObject().className().startswith('QQuickMouseArea'):
                r, up = i.mapRectToScene(QRectF(0, 0, i.width(), i.height())), i
                while up := up.parentItem():        # what clips, clips touches too
                    if up.clip(): r = r.intersected(up.mapRectToScene(QRectF(0, 0, up.width(), up.height())))
                if not r.isEmpty() and r.top() < 56 or not r.isEmpty() and r.bottom() > 912: p.bad.append(f'{where}: a touch area from {r.top()} to {r.bottom()}')

    def look(where, picture, *want, sample=True):
        """these texts are there, none is cut, and none leaves the app's place at the sides, or at the top or foot unless it scrolls"""
        have = texts()
        said = [i.property('text') for i in have]
        for w in want:
            if w not in said: p.bad.append(f'{where}: no {w!r}')
        p.expect(f'{where}: says that it is sample data', any('Sample data' in s for s in said), sample)
        if not sample: p.expect(f'{where}: nothing of the car is called a sample', [s for s in said if s.startswith('Sample')], [])
        x, y, w, h = (p.get(k) for k in ('placeX', 'placeY', 'placeWidth', 'placeHeight'))
        for i in have:
            r, up, scrolls = i.mapRectToScene(QRectF(0, 0, i.width(), i.height())), i, False
            while up := up.parentItem(): scrolls = scrolls or up.objectName() == 'scroll'
            if i.property('truncated') or i.property('paintedWidth') > i.width() + 1: p.bad.append(f'{where}: {i.property("text")!r} is cut')
            if r.left() < x or r.right() > x + w or (r.top() < y - p.get('banner') or r.bottom() > y + h) and not scrolls: p.bad.append(f'{where}: {i.property("text")!r} leaves the place')
        return p.shot(picture)

    # the car's own values: nothing known at first, then the good ones, then one low tire and an open door
    real = lambda where, picture, *want: look(where, picture, *want, sample=False)
    state = lambda system: next(t.property('text') for t in shown(named(f'system {system}').parentItem()) if t.property('text') not in (None, '', system))
    def give(**values):
        for k, v in values.items(): p.set(k, v)
    p.hear('allShut')
    def to_end(): v = named('scroll'); v.setProperty('contentY', v.property('contentHeight') - v.height()); p.app.processEvents()
    NOTHING = 'Not checked'
    im = real('nothing known, tile', '0-nothing-tile', 'Nothing checked yet', 'Plug in the adapter to get a score', '–', NOTHING)
    p.outside(im, (4, 600), (300, 315), (300, 900))
    p.place(10, 56, 748, 856, 1)
    im = real('nothing known, Health', '0-nothing-1-health', 'Nothing checked yet', NOTHING); clear('nothing known', im)
    p.expect('nothing known: systems', {s: state(s) for s in STATES}, dict.fromkeys(STATES, NOTHING))
    p.expect('nothing known: tires', [named(f'tire{i}').property('text') for i in range(4)], ['–'] * 4)
    tap('tab Log'); real('nothing known, Log', '0-nothing-4-log', 'Right now', 'Range', NOTHING)
    tap('gives'); real('nothing known, sources', '0-nothing-5-gives', 'What this car gives', 'Waiting', NOTHING)
    to_end(); tap('allShut'); p.expect('no door state to save', p.told, [])

    good = dict(tire1=2475, tire2=2475, tire3=2400, tire4=2400, partsState=1, range=412, fuelLast=90, fuelAverage=97, tiresSays='Works', doorsSays='Works', rangeSays='Works',
                fuelSays=CUT, tiresRaw='99 99 96 96', doorsRaw='1 1 1 1 1 1 1 1 1 0 0 0 0 0', rangeRaw=' '.join(['00'] * 40))
    give(**good); named('scroll').setProperty('contentY', 0); p.app.processEvents()
    im = real('sources', '0-car-5-gives', 'Works', '36, 36, 35, 35 psi', CUT, '412 (miles or km not known)', 'Not checked until you save them shut, below'); clear('sources', im)
    to_end(); real('sources, end', '0-car-5-gives-end', 'All is shut now'); tap('allShut'); p.expect('told to the program', p.told, [('allShut',)]); p.told.clear()
    tap('tab Health'); p.expect('doors not saved as shut', state('Doors'), NOTHING); p.expect('tires', state('Tires'), 'Normal')
    tap('tab Score'); real('car, Score', '0-car-3-score', 'No score without engine data', 'For the doors, open Log, then What this car gives.')
    give(partsState=2, partsSeen=511, partsOpen=0, shutSays='Saved')
    tap('tab Health'); im = real('car, Health', '0-car-1-health', 'Engine not checked', '–'); p.expect('doors shut', state('Doors'), 'Closed')
    give(partsSeen=510); p.expect('one door gives nothing', state('Doors'), NOTHING)
    give(partsSeen=511, partsOpen=1 << 4 | 1 << 6, tire2=1850)
    real('low tire, Health', '0-low-1-health', 'One thing to check'); p.expect('a door is open', state('Doors'), 'Open'); p.expect('a tire is low', state('Tires'), 'Check soon')
    tap('tab Issues'); real('low tire, Issues', '0-low-2-issues', 'A tire is low, 27 psi', '27 psi', 'Fault codes not read')
    tap('tab Log'); real('low tire, Log', '0-low-4-log', 'Tailgate open', 'Window 2 open', '26 mpg', '24 mpg', '412 (miles or km not known)')
    p.place(8, 499, 748, 397, 0); real('low tire, tile', '0-low-tile', 'A tire is low, 27 psi', 'Open')

    p.place(10, 56, 748, 856, 1); tap('nextSample')
    for n, (name, title, second, score, tires, odd, issue, points) in enumerate(SCENES):
        s = name.replace(' ', '-').lower()
        p.expect('no full screen button in full screen', named('fullScreen'), None)
        p.expect('the sample', named('sampleName').property('text'), f'Sample data: {name}')
        tap('tab Health')
        im = look(f'{name}, Health', f'{n + 1}-{s}-1-health', title, second, score, 'Adapter not connected' if name == 'No adapter' else 'Scan again')
        p.outside(im, (4, 600))
        clear(f'{name}, Health', im)
        p.expect(f'{name}: tires', [named(f'tire{i}').property('text') for i in range(4)], tires)
        below = lambda n: named(n).mapToScene(named(n).boundingRect().bottomLeft()).y()
        p.expect(f'{name}: the button is below the last system', below('system Airbags') <= named('scan').mapToScene(named('scan').boundingRect().topLeft()).y(), True)
        states = {}
        for system in STATES:
            i = named(f'system {system}')
            states[system] = next(t.property('text') for t in shown(i.parentItem()) if t.property('text') not in (None, '', system))
        p.expect(f'{name}: systems', states, {**STATES, **odd})
        at = [named(f'system {k}').mapToScene(QPointF(0, 0)) for k in STATES]
        p.expect(f'{name}: the systems in their order', at, sorted(at, key=lambda q: (q.y(), q.x())))
        tap('tab Issues'); look(f'{name}, Issues', f'{n + 1}-{s}-2-issues', *issue)
        tap('tab Score'); look(f'{name}, Score', f'{n + 1}-{s}-3-score', score, 'Not checked', *points)
        p.expect(f'{name}: not checked', named('unchecked').property('text'), ', '.join(k for k in STATES if {**STATES, **odd}[k] == 'Not checked'))
        tap('tab Log'); look(f'{name}, Log', f'{n + 1}-{s}-4-log', 'Car log', 'Right now', *(['Adapter not found', 'Not checked'] if name == 'No adapter' else []))
        tap('nextSample')
    p.expect('after the last sample the car', p.get('scenario'), -1)
    p.expect('and its own values', named('sampleName').property('text'), 'Your car · tap for samples')
    tap('nextSample'); p.place(8, 499, 748, 397, 0); p.expect('the tile is never a sample', p.get('scenario'), -1)
    p.place(10, 56, 748, 856, 1); p.set('scenario', 0)

    tap('tab Health'); tap('system Engine'); p.expect('a system with an issue opens Issues', p.get('tab'), 1)
    tap('tab Health'); tap('system Airbags'); p.expect('one that was not checked opens Score', p.get('tab'), 2)
    tap('tab Health'); tap('bay'); p.expect('the engine bay opens Issues', p.get('tab'), 1)
    tap('tab Health'); tap('scan'); p.expect('it reads', named('scanText').property('text'), 'Reading the car…')
    p.wait(1700); p.expect('it has read', named('scanText').property('text'), 'Scan again')
    p.set('scenario', 4); tap('scan'); p.expect('no scan without the adapter', p.get('busy'), False)

    # a place that is too large, as if the unit gave the whole screen
    p.set('scenario', 0); p.place(0, 0, 768, 1024, 1)
    for t in ('Health', 'Issues', 'Score', 'Log'): tap(f'tab {t}'); clear(f'the whole screen, {t}', p.shot(f'whole-{t.lower()}'))
    p.place(10, 56, 748, 856, 1)

    # a long page can be scrolled to its end, and another tab begins at its top
    p.set('scenario', 0); tap('tab Issues')
    long = named('scroll')
    QTest.mousePress(p.view, Qt.LeftButton, Qt.NoModifier, QPoint(300, 780))
    for y in range(760, 200, -20): QTest.mouseMove(p.view, QPoint(300, y), 5)
    QTest.mouseRelease(p.view, Qt.LeftButton, Qt.NoModifier, QPoint(300, 200))
    p.wait(800)
    p.expect('Issues scrolls if it is longer than its room', long.property('contentY') > 0, long.property('contentHeight') > long.height())
    p.shot('issues-scrolled')
    tap('tab Score'); tap('tab Issues'); p.expect('and begins at the top again', long.property('contentY'), 0)

    p.place(8, 499, 748, 397, 0)
    p.told.clear(); tap('fullScreen')
    p.expect('told to the program', p.told, [('wantsFullScreen',)])
    if sys.platform == 'darwin':        # a Mac has no font called "Sans Serif", and Qt says so; it is no fault of the page
        p.said = [s for s in p.said if not s.startswith('Populating font family aliases')]
    return p.result()


results = app.together({'words': app.words, **CARS})
results.update(app.usual())
if not app.only or 'page' in app.only: results['page'] = page()     # last and here: Qt wants the first thread
if os.environ.get('GITHUB_ACTIONS'):       # so that the reasons can be read on the run's page, not only in its log
    for name, bad in results.items():
        for b in bad[:8]: print(f'::error title={name}::{b}'.replace('\n', ' '))
app.report(results)
