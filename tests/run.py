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


def page():
    p = app.page()
    if p.bad: return p.result()
    p.expect('nothing is read, so nothing is healthy', p.find('state').property('text'), 'Not checked')
    im = p.shot('tile')
    p.outside(im, (4, 600), (300, 315), (300, 900))
    p.tap('fullScreen')
    p.expect('told to the program', p.told, [('wantsFullScreen',)])
    p.place(10, 56, 748, 856, 1)
    p.expect('no full screen button in full screen', p.find('fullScreen').property('visible'), False)
    p.shot('full')
    if sys.platform == 'darwin':        # a Mac has no font called "Sans Serif", and Qt says so; it is no fault of the page
        p.said = [s for s in p.said if not s.startswith('Populating font family aliases')]
    return p.result()


results = app.together({'words': app.words})
results.update(app.usual())
if not app.only or 'page' in app.only: results['page'] = page()     # last and here: Qt wants the first thread
app.report(results)
