# V90 car health

A read-only health app for Ray's 2018 Volvo V90 Cross Country T6, installed through Homebrew (SPAppstore) on a Sensus IHU 3.2.
Read `docs/PLAN.md` for the work and `docs/FACTS.md` for what is known about the unit. `docs/prototype.html` is the layout to start from.

## Safety rules
1. Read only. Never clear codes, write to a module, change settings, or run a service routine.
2. Do not connect to the car's gateway (198.18.32.1:13400) or try to get around it.
3. No start with car, no background service, no writes outside the app's own folder and the shared log folder.
4. Unknown is never healthy. Show "Not checked". A 0 from the car may mean "no reading".
5. Every new call into the unit gets a mark on disk before its first use, so a crash turns that source off on the next start.
6. No VIN, position, tokens or passwords in logs. Other apps can read them.
7. Nothing is installed in the car until `make test` and `npm test` pass and Ray agrees to that exact build. Ray does the install, parked.
8. Say what was tested: PC, simulator, or car. Never call something working in the car unless Ray has seen it there.

## Code
- The unit runs Windows CE 7 on ARM with Qt 5.1. QML is `import QtQuick 2.0` with ES5 JavaScript. The page is portrait, 768 x 1024.
- `src/Health.js` holds all scoring and diagnosis. No I/O there. Every rule change comes with a test.
- Do not add a fault code from memory. Note its source in the commit message.
- Use no Volvo logos or pictures.

## Commands
`npm test` runs the logic tests. `make page` tests the pages on any computer with uv. `make test` also builds the program and runs the simulator: Linux only, so GitHub runs it on every push.
