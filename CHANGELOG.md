# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). The app shows its version in the bottom right corner.

## [1.2.0] - 2026-12-26

### Changed

- New look: dark theme in the colors of the logo, on/off switches, and a steering wheel in the Drive tab
  that turns along with yours. It also uses less processor than before.
- The language list is now in the bottom left corner.
- New logo and app icon.

## [1.1.0] - 2026-12-26

### Added

- Support for other wheels. Known models are recognized automatically and any other can be picked in
  the Settings tab. Buttons, gears and calibration are remembered for each wheel.
- Factory presets (marked ★) for the wheels supported by City Car Driving and a few more, plus a
  universal one.
- Import and export presets as files. Imported files are fully validated.
- Gear indicator on top of the game, which can be turned off and moved to any corner.
- Clear message when the wheel is unplugged; it resumes by itself when plugged back in.
- On startup, the app checks for ViGEmBus and offers its official page if it is missing.
- Standalone `.exe` and installer build, so Python is no longer required.

### Changed

- The app is now called Virtual Wheel. It used to be Volante Virtual.
- Only one copy of the app can be open at a time, because two would read each other's output.

## [1.0.0] - 2026-12-26

First version.

### Added

- Logitech G920 steering, pedals and buttons exposed to games as a virtual Xbox 360 controller.
- Key or wheel button to turn the wheel on and off in game.
- Pedal calibration, wheel center, rotation, dead zone and curve settings.
- Option to combine a physical controller with the wheel.
- Manual gearbox with 2 to 7 gears, with an accelerator limit for each gear and swapped pedals in reverse.
- Optional clutch, and only 1st and reverse can be engaged from neutral.
- Named presets.
- Interface in Portuguese, English, Spanish and French, starting in the Windows language.
