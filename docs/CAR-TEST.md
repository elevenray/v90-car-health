# First car test, parked, 10 minutes

**The build:** 0.1.0-beta from commit `ee72c05`. Its tests passed on GitHub in [run 53061584438](https://github.com/elevenray/v90-car-health/actions/runs/53061584438): a computer and a simulator, no car. Install only this one.

It only reads, and does not start with the car. It can still fail: the calls it makes have not been tried in this car, and the center screen went black once before the app existed. If anything below goes wrong, stop and go to "Take it off".

> The build is no longer on Homebrew, so the install steps below do not work for now.

## Before
- Parked outside or with the garage open, in P. Nobody drives until the test is over.
- The unit has internet, such as a phone's hotspot.
- A FAT32 USB stick is handy, but not needed: the app copies its log there.
- Have a phone for photos.

## Install
1. In Homebrew's settings, **Update in the background** is off. Then no later version installs by itself.
2. Homebrew > **Repositories** > **Add repository** > `elevenray/v90-car-health@beta`.
3. Homebrew > **Apps** > **V90 Car Health**. It must say **0.1.0-beta**. Tap **Install**.
4. Put the USB stick in, if you have one. Say no if the car itself offers a software update.

## Look
1. **Opens.** Open V90 Car Health from the home screen. Does the tile show? Tap the square button for full screen.
2. **Climate controls.** Are they all visible below the app? Change the temperature one step and back. Does it work? *If not, stop.*
3. **Taps.** Do the four tabs at the bottom answer?
4. **What the car gives.** Log > **What this car gives**. Take photos of the whole page, top and bottom.
5. **Shut.** Close every door, window, the tailgate and the roof, and look at them yourself. Tap **All is shut now**. Does it say "Saved"?
6. **Doors.** Go to **Log**, "Right now". Open one door, wait three seconds, write down what the app calls it, close it. Repeat for each.
7. **Tires.** On **Health**, compare each corner with the car's own tire display. If all four are nearly the same, the corners cannot be told apart this time.
8. **Range.** Compare Log > **Range** with the driver display: miles, km, or neither?
9. **CarPlay.** Open CarPlay for two minutes, then this app again. Do both still work?
10. With a stick in: wait 15 seconds, then take it out.

| You open | The app says | | Tire | Car's display | App |
|---|---|---|---|---|---|
| Front left door | | | Front left | | |
| Front right door | | | Front right | | |
| Rear left door | | | Rear left | | |
| Rear right door | | | Rear right | | |
| Tailgate | | | **Range** | | |

## Stop if
The climate controls do not work, the screen goes black or restarts, or the unit becomes slow. Write down the time and what you did last.

If only the app closes, open it once more: it should leave out what it was asking and say so under "What this car gives".

## Take it off
Homebrew > **Apps** > **Manage** > **V90 Car Health** > **Uninstall**.

## The week after
Write down the date and time of every blackout or restart, and whether the app was open. One also happened before the app was installed, so one alone does not prove the app caused it.
