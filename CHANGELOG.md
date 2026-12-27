# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). The app shows its version in the bottom right corner.

## [1.5.1] - 2026-12-27

### Changed

- The return needed for the strong spring now goes up to 60 degrees, instead of 15.

## [1.5.0] - 2026-12-27

### Added

- Spring for when the wheel returns: light while you turn, strong when you let go and the wheel starts to come back.
  How far it has to come back can be adjusted. It starts turned off.

## [1.4.0] - 2026-12-26

Until you change the new options, the wheel responds exactly as in 1.3.0.

### Added

- Pedals tab, with settings for each pedal: strength (at 150%, pressing 20% counts as 30%), ready-made sensitivity curves,
  how much of the start to ignore, and the lowest and highest value sent to the game. A chart and a sentence show
  what the game gets.
- Force tab: overall force, spring stiffness, wheel weight and friction. A button tests the forces for 10 seconds
  without a game, and they can stay on while the wheel is turned off in the app.
- The app can set the rotation of the Logitech G920 and G923 (Xbox), so the wheel itself stops at full lock and G HUB
  doesn't need to be configured. When the app closes, the wheel goes back to the angle set for its own software.

### Changed

- The spring and the game vibration moved to the Force tab, and the pedal curves to the Pedals tab.
- If the wheel refuses one effect, the others keep working and the app says which one was refused.

## [1.3.0] - 2026-12-26

Every new option starts turned off, except the notice about new versions.

### Added

- Steering options: custom curve, movement smoothing, backlash compensation, a different sensitivity for each side,
  center fine-tuning, a range that counts as straight, and a spring that pulls the wheel to the center.
- Custom curves for the accelerator, brake and clutch.
- Gearbox options: shifting with the paddles, progressive clutch, and time taken by each shift.
- The wheel can turn itself on when you press a pedal and off when you walk with the keyboard or controller.
- Cruise control.
- Game vibration on the wheel, for wheels with force feedback.
- Up to six wheel buttons can press keyboard keys.
- The overlay can also show an animated wheel, the steering angle, the pedals, the processing time, and lights for
  handbrake, refused gear and wheel on. It has two themes, and its size, opacity and position can be changed.
- Notice when a new version is out, with a link to the download page. It can be turned off in the Extras tab.

### Changed

- The overlay options moved from the Settings tab to a new Overlay tab, and other options to a new Extras tab.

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
