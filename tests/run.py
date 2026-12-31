#!/usr/bin/env python3
"""Runs the built program in the kit's simulator, and qml/ in the PC's Qt 6 with a stand-in for the program.

  run.py package-folder/ output-folder/ [part...]

kit/sim/ihu_app.py has the helpers and says what this cannot show. A pass says nothing about a car."""
import os
import sys
from pathlib import Path

KIT = Path(os.environ.get('KIT') or Path(__file__).resolve().parents[1] / 'kit')
sys.path.insert(0, str(KIT / 'sim'))
from ihu_app import App  # noqa: E402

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
                if r.top() < 56 or r.bottom() > 912: p.bad.append(f'{where}: a touch area from {r.top()} to {r.bottom()}')

    def look(where, picture, *want):
        """these texts are there, none is cut, and none leaves the app's place at the sides, or at the foot unless it scrolls"""
        have = texts()
        said = [i.property('text') for i in have]
        for w in want:
            if w not in said: p.bad.append(f'{where}: no {w!r}')
        if not any('Sample data' in s for s in said): p.bad.append(f'{where}: does not say that it is sample data')
        x, y, w, h = (p.get(k) for k in ('placeX', 'placeY', 'placeWidth', 'placeHeight'))
        for i in have:
            r, up, scrolls = i.mapRectToScene(QRectF(0, 0, i.width(), i.height())), i, False
            while up := up.parentItem(): scrolls = scrolls or up.objectName() == 'scroll'
            if i.property('truncated') or i.property('paintedWidth') > i.width() + 1: p.bad.append(f'{where}: {i.property("text")!r} is cut')
            if r.left() < x or r.right() > x + w or r.top() < y - p.get('banner') or (r.bottom() > y + h and not scrolls): p.bad.append(f'{where}: {i.property("text")!r} leaves the place')
        return p.shot(picture)

    for n, (name, title, second, score, tires, odd, issue, points) in enumerate(SCENES):
        s = name.replace(' ', '-').lower()
        p.place(8, 499, 748, 397, 0)
        im = look(f'{name}, tile', f'{n + 1}-{s}-tile', title, second, score, 'Tires', 'Doors', issue[1] if len(issue) > 1 else issue[0])
        p.outside(im, (4, 600), (300, 315), (300, 900))
        p.place(10, 56, 748, 856, 1)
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
    p.expect('after the last sample the first', p.get('scenario'), 0)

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


results = app.together({'words': app.words})
results.update(app.usual())
if not app.only or 'page' in app.only: results['page'] = page()     # last and here: Qt wants the first thread
if os.environ.get('GITHUB_ACTIONS'):       # so that the reasons can be read on the run's page, not only in its log
    for name, bad in results.items():
        for b in bad[:8]: print(f'::error title={name}::{b}'.replace('\n', ' '))
app.report(results)
