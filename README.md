# V90 car health

A read-only car health app for the center screen of a Volvo V90 Cross Country with a Sensus head unit (IHU 3.2). It is meant to show what needs attention, how urgent it is, and what to check first, in plain language.

> [!CAUTION]
> This is an early, unofficial project. A first beta ran parked in one car. It is no longer offered through Homebrew. Unofficial software can damage a head unit.

## Status

| Part | State |
|---|---|
| Scoring and diagnosis logic | Done, with automated tests on a computer |
| App for the head unit | Four tabs and a home tile. Tested on a computer, not in a car |
| Real readings from the car | Tires, doors, range and fuel use. Tested with a made-up car in a simulator, not in a real one |
| Fault codes through an OBD-II adapter | Not started |

## What it will show

- **Health:** the car from above, tire pressures, the state of each system, and an overall score
- **Issues:** each problem with its urgency, likely causes, and what to check first
- **Score:** what took points off, and what was not checked
- **Log:** recent scans and events

Tires, doors, range and fuel use come from the head unit itself. Which tire or door is at which corner is not confirmed yet, and the app says so. **Log > What this car gives** shows each source, its state and its raw numbers. The sample data can still be seen in full screen, and is always marked.

Fault codes are expected to need a separate OBD-II adapter, so without one the app gives no score.

## How the score works

The score starts at 100, and each issue takes points off. A few rules keep it honest:

- A system that was not read says "Not checked". It is never shown as healthy.
- A tire reading of 0 counts as no reading, not as a flat tire.
- Without fault code data there is no score at all.
- A code the app does not know is still reported.

The logic can explain three codes so far: P0111, P0302 and P0562. The point values and the low tire limit are first guesses. The score is a guide, not a mechanic's inspection.

## Safety limits

- The first time it asks the head unit for something, it leaves a note on disk. If that ends the app, the next start leaves that source out.
- It only reads. It does not clear codes, change settings, or write to the car's modules.
- It does not start with the car or run in the background.
- It keeps the VIN, position, and passwords out of its logs.
- Each version has to pass its tests before it goes in the car, and is first tried while parked.

## Try it on a computer

You need [Node.js](https://nodejs.org) 20 or later for the tests. There are no packages to install.

    git clone https://github.com/elevenray/v90-car-health.git
    cd v90-car-health
    npm test

To see the layout, open `docs/prototype.html` in a browser and pick a scenario.

To test the app's own pages, install [uv](https://docs.astral.sh/uv/), run `git submodule update --init` once, and then `make page`. It saves pictures in `build/test/page`. `make test` also builds the program and runs it in the simulator, which needs Linux. GitHub runs it for every push.

## What is in here

| Path | Contents |
|---|---|
| `src/` | Scoring and diagnosis, and the sample data |
| `qml/`, `icons/` | The pages and drawings of the app |
| `kit/` | [sensus-kit](https://github.com/AYastrebov/sensus-kit), which builds and simulates the app |
| `host/` | The part that reads the car |
| `tests/` | Tests for the logic, the pages and the reading. `tests/car_sim.py` is GPL-3.0 and not part of the app |
| `docs/prototype.html` | The clickable layout |
| `docs/PLAN.md` | The milestones and open questions |
| `release/` | The first beta's run and checksum, and the script that made its Homebrew index. Nothing is published now |
| `docs/CAR-TEST.md` | The steps of the first car test |
| `docs/FACTS.md` | What is known about the head unit, with sources |

Not affiliated with or endorsed by Volvo.
