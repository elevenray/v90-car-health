# Plan

**0. Logic. Done.** `src/Health.js` with tests.

**1. An app that opens in the simulator. Done.**
Read sensus-kit's own instructions and license, then create the app from its template with the kit pinned as a submodule. Pick a PackageID that is free in the kit's `ids.md` and in the public app lists.
Done when the app builds and its tests pass in the simulator.

**2. The page, with sample data. Done.**
Rebuild the prototype's four tabs (Health, Issues, Score, Log) in QML, plus the small home tile, using `Health.js`.
Done when all five prototype scenarios are tested and screenshots match the layout.

**3. Real values from the unit. Done in the simulator, not seen in the car.**
Add tires, then doors, then range and fuel use, one at a time. Study sensus-glance for the calls and keep its MIT notice for any code used.
The page shows `Samples.js` until then: real readings take its place, and "Sample data" goes only where a value is real.
Add a page, "What this car gives", with each source's state and raw values.
Done when a missing, odd-sized or crashing source shows "Not checked" in the simulator and the app stays open.

**4. First car test, parked, 10 minutes.**
The steps and the exact build are in `CAR-TEST.md`.
Ray first looks that the climate controls stay visible and still work in full screen. Then Ray opens Log, "What this car gives", and takes a photo of it. With everything shut, Ray taps "All is shut now". Then Ray compares each tire with the car's own display and opens each door in turn. Fix the corner order from that, and the unit of the range. Then watch for blackouts for a week.

**5. Fault codes through an adapter.**
Start on a laptop with a read-only OBD-II reader and no car app. Watch for side effects such as remote start staying off. Then design how the readings reach the tile.
Choose the adapter only after checking it against this car.

**6. Plain-language help.** Explain a code with an AI model. It gets codes and readings, never the VIN or position. The API key never goes on the head unit.

## Open questions
- Does Ray want this repo private? Homebrew can only install from a public repository or from USB. The first beta was on the public branch `beta` and was taken down the same day.
- The scoring points and the tire limit are first guesses.
