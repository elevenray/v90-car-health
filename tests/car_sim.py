#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["unicorn>=2.1", "glfw>=2.7"]
# ///
# SPDX-License-Identifier: GPL-3.0-only
"""The kit's simulator with a made-up car behind the four sources of host/sources.c. Only for tests: it builds on kit/sim, which is GPL-3.0,
and is no part of the app's package. It knows nothing of a real car: a pass here says how the app behaves, not what a car gives.

  car_sim.py app.exe [the kit's options] [--raw SOURCE,HEX] [--then T,SOURCE,HEX] [--lacks TEXT] [--ends SOURCE]"""
import argparse
import importlib.util
import os
import struct
import sys
from pathlib import Path

KIT = Path(os.environ.get('KIT') or Path(__file__).resolve().parents[1] / 'kit').resolve()
spec = importlib.util.spec_from_file_location('ihu_tile_sim', KIT / 'sim/ihu-tile-sim.py')
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

CAR = 0x7104
GOOD = {'tires': bytes([99, 99, 96, 96]), 'doors': bytes([2] + [1] * 9 + [0] * 4), 'range': bytes(36) + struct.pack('<i', 412), 'fuel': struct.pack('<2i', 90, 97)}


class CarSim(T.TileSim):
    own, ready, made, asked_first = None, False, set(), set()

    def raw(self, source):
        if source not in self.asked_first:
            self.asked_first.add(source)
            marks = sorted(p.name for p in (Path(self.o.root) / f'HDD3/Qt/0x{self.o.id:08X}/data').glob('asking-*'))
            print(f'sim: {source} is asked first, under {" ".join(marks) or "no mark"}', flush=True)
        if source in self.own.ends: print(f'sim: {source} ends the app', flush=True); os._exit(0)
        now = dict(self.own.raw)
        for t, s, v in sorted(self.own.then):
            if t <= self.now(): now[s] = v
        return now.get(source, GOOD[source])

    def q_setProperty_QObject(self, o, name, v, *_):
        """the kit prints texts only; the tests want the numbers too"""
        if v not in self.texts: print(f'sim: main.qml gets {self.cstr(name).decode()} {struct.unpack("<i", self.rd(v, 4))[0]}', flush=True)
        return super().q_setProperty_QObject(o, name, v)

    def GetProcAddressW(self, mod, name, *_):
        if any(t in self.wstr(name) for t in self.own.lacks): return self.no(127)
        return super().GetProcAddressW(mod, name)

    def q_GetInstance_QVICIFCarSignal(self, *_): return CAR
    def q_Initialize_QVICIFCarSignal(self, this, *_): self.ready = this == CAR
    def fill(self, source, this, out):
        if this != CAR or not self.ready: self.problem(f'{source}: the car object is not ready')
        self.wr(out, self.raw(source))
        return out
    def q_GetInfo_QVICIFCarSignal(self, this, out, *_): return self.fill('range', this, out)
    def q_GetInfoExtension_QVICIFCarSignal(self, this, out, *_): return self.fill('doors', this, out)

    def q_0APS_UserDataSetting(self, this, *_): self.made.add(this); return super().q_0APS_UserDataSetting(this)
    def q_1APS_UserDataSetting(self, this, *_): self.made.discard(this); return 0
    def setting(self, source, this):
        if this not in self.made: self.problem(f'{source}: the settings object was not made')
        return self.raw(source)
    def q_GetTirePressure_APS_UserDataSetting(self, this, wheel, *_): return 0xAB00 | self.setting('tires', this)[wheel]     # only the low byte counts
    def q_GetCurrentFuelConsumption_APS_UserDataSetting(self, this, *_): return struct.unpack('<2i', self.setting('fuel', this))[0]
    def q_GetAvgFuelConsumption_APS_UserDataSetting(self, this, *_): return struct.unpack('<2i', self.setting('fuel', this))[1]


if __name__ == '__main__':
    parts = lambda s: s.split(',')
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    ap.add_argument('--raw', action='append', default=[], type=lambda s: (parts(s)[0], bytes.fromhex(parts(s)[1])))
    ap.add_argument('--then', action='append', default=[], type=lambda s: (float(parts(s)[0]), parts(s)[1], bytes.fromhex(parts(s)[2])))
    ap.add_argument('--lacks', action='append', default=[])
    ap.add_argument('--ends', action='append', default=[], choices=GOOD)
    CarSim.own, rest = ap.parse_known_args()
    sys.argv[1:] = rest
    T.TileSim = CarSim
    T.main()
