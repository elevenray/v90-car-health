# What is known (checked Dec 31, 2026)

These projects change almost daily. Check again before relying on a line here.

## From one IHU 3.2, an XC40 (github.com/hex/sensus-glance, MIT code)
- An app can read tire pressures, doors, windows, tailgate, range and fuel use. `host/sources.c` calls them, `host/decode.c` gives them meaning.
- The byte meanings were first read in an IHU 3.0. Which tire or door is which corner is **not verified**.
- The car does not say whether the range is miles or km, or which door number means shut. So the owner has to say once when all is shut.
- The fuel use numbers are taken as tenths of a litre for 100 km. The first is most likely the last km, the second an average, but not the one on the driver display.
- Fuel level in percent was not among the values we found. Range and fuel use were.
- The same app reports that two IHU 3.2 owners saw the gateway close every connection from the unit. So no fault codes from the head unit alone.
- It also reports that one owner's read through the OBD port kept remote start off until the next drive.
- In QML, an item inside a `MouseArea` can stop its clicks on the unit.

## Where an app may draw (checked Dec 31, 2026)
- Full screen is 748 x 856 at 10,56 of 768 x 1024. The status bar is above it, the climate controls are below it, from row 912.
- CarPlay Full, SensusCarPlay and sensus-kit all use that place (github.com/nis057489/Sensus-CarPlay-Core, `core/carplay_core.h`). OpenIHU's CarPlay guide for the IHU 3.0 has 748 x 840 at 10,72, which ends at 912 too.
- Ray's video of full screen CarPlay in this car agrees: its picture ends about 89 % down the screen, and the climate controls stay visible below.

## Toolkit
- github.com/AYastrebov/sensus-kit has the view program, build, simulator and an app template. Needs clang, lld, llvm, make, uv.
- Its root license is GPL-3.0, and some folders have their own license. Check each part before reuse or before making this repo public.

## Ray's car
- IHU 3.2 (Ray's word), wired CarPlay, Homebrew installed Dec 31, 2026.
- The center screen went black once that day and came back. It had also happened on an earlier trip. Cause unknown.
- Scan with another app the same day: score 83, one moderate issue, P0111, 74,951 miles, fuel 47%.
