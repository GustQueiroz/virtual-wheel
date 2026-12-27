<div align="center">

<img src="docs/img/logo.svg" alt="" width="128">

# Virtual Wheel

[![version](https://img.shields.io/github/v/release/GustQueiroz/virtual-wheel?label=version&color=2563eb)](https://github.com/GustQueiroz/virtual-wheel/releases/latest)
[![downloads](https://img.shields.io/github/downloads/GustQueiroz/virtual-wheel/total?label=downloads&color=ff7a1a)](https://github.com/GustQueiroz/virtual-wheel/releases)
[![tests](https://img.shields.io/github/actions/workflow/status/GustQueiroz/virtual-wheel/tests.yml?branch=main&label=tests)](https://github.com/GustQueiroz/virtual-wheel/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/GustQueiroz/virtual-wheel?label=license&color=0f1b3d)](LICENSE)

**English** · [Português](docs/README.pt-BR.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md)

</div>

Turn your racing wheel, pedals and H-shifter into a virtual Xbox controller. Play games without native
steering wheel support, with customizable steering curves, simulated manual transmission, gear overlay and
shareable presets.

It was designed for games where you drive and also get out of the car, such as GTA, Watch Dogs, Sleeping Dogs,
Cyberpunk 2077, Mafia, Saints Row and Just Cause. Walk around with mouse and keyboard (or your controller),
press one key when you get in a car, and drive with the wheel. Any game that accepts an Xbox controller should
work.

| Drive | Gearbox | Pedals |
|---|---|---|
| ![Drive tab](docs/img/drive.en.png) | ![Gearbox tab](docs/img/gearbox.en.png) | ![Pedals tab](docs/img/pedals.en.png) |

## Features

- Analog steering, accelerator and brake, with adjustable rotation, dead zone and curve.
- One key or wheel button turns the wheel on and off without leaving the game.
- Manual gearbox with 2 to 7 gears, using your H-pattern shifter, with or without the clutch.
- Overlay on top of the game with the gear and, if you want, the wheel, pedals and warning lights.
- Pedal strength and sensitivity, one by one, and wheel forces: spring, weight, friction and vibration.
- [Optional extras](#optional-features): custom curves, paddle shifting, cruise control, wheel buttons as keyboard
  keys and more.
- Ready-made presets for each wheel, plus your own, which you can share as files.
- Resumes by itself if the wheel or controller is unplugged and plugged back in.
- Combines your physical controller and the wheel into a single controller.
- Interface in English, Portuguese, Spanish and French.
- One `.exe`, with nothing else to install besides the driver.

## Supported wheels

The list starts from the wheels supported by City Car Driving. What changes between them is the button
numbers, the shifter positions, the maximum rotation and whether there is a clutch.

| Wheel | What is ready |
|---|---|
| Logitech G29, G920, G923 (PlayStation / Xbox) | Buttons, gears and rotation |
| Logitech G25, G27 | Paddles, gears and rotation. Teach the other buttons |
| Logitech Driving Force GT; Thrustmaster T150, TMX, T248, T300 RS, TX, T500 RS; PXN V99 / V10 | Rotation. Teach the buttons and gears once |
| Fanatec, Moza, Simucube, Asetek, Cammus, Simagic, VRS and other Logitech, Thrustmaster and PXN models | Recognized. Use the Universal preset and teach the buttons and gears |
| Any other wheel | Pick it in the **Settings** tab and use the Universal preset |

Every wheel needs its pedals calibrated once. **Only the G920 has been tested on real hardware so far.**
The other numbers come from manufacturers and public files, so please report anything that doesn't match.

## Requirements

- Windows 10 or 11, 64-bit (tested on Windows 10).
- A racing wheel connected by USB.
- [ViGEmBus](https://github.com/nefarius/ViGEmBus/releases/latest), the driver that creates the
  virtual controller. Its author has archived the project: it still works, but gets no more updates.

## Installation

1. Install ViGEmBus. If it is missing, the app warns you and opens the official page.
2. Download the installer or the standalone `VirtualWheel.exe` from the [Releases page](../../releases/latest).
3. Open Virtual Wheel and move the wheel. The first two lines should turn green.
4. Click **Calibrate** for each pedal: press it all the way down and release it before the countdown ends.
5. In the **Buttons** tab, check the wheel's buttons. To change one, click it and press the button you want.

Windows may show an "unknown publisher" warning, because the files are not digitally signed. To run from the
source code instead, install [Python 3.11 or newer](https://www.python.org/downloads/) and open `Virtual Wheel.bat`.

## Playing

1. Open Virtual Wheel **before** the game and leave it open (you can minimize it).
2. When you get in a car, press **F7** or wheel button 11. Press it again when you get out.

Turn the wheel off when you're on foot. In GTA V, for example, the accelerator would fire your weapon.

**Using a physical controller too?** Open Virtual Wheel first, then plug the controller in. That way
the virtual controller takes the first slot, the only one some games read.

## Manual gearbox

Choose the number of gears in the **Gearbox** tab and turn it on there or with **F6**. The count
includes reverse, which is always the last position: 4 gears means 1st, 2nd, 3rd and reverse. If a
shifter position doesn't respond, click its button in the table and engage the gear to teach it.

Each gear limits the accelerator. These are the defaults, and you can change them:

| Gears | 1st | 2nd | 3rd | 4th | 5th | 6th | Reverse |
|---|---|---|---|---|---|---|---|
| 2 | 100% | | | | | | 100% |
| 3 | 40% | 100% | | | | | 100% |
| 4 | 20% | 40% | 100% | | | | 100% |
| 5 | 20% | 40% | 70% | 100% | | | 100% |
| 6 | 20% | 35% | 50% | 75% | 100% | | 100% |
| 7 | 15% | 30% | 45% | 60% | 80% | 100% | 100% |

- **From neutral**, only 1st and reverse can be engaged. Any other gear is refused, and the accelerator
  and brake stop working until you engage 1st or reverse.
- **From any gear**, you can go straight to any other. Crossing neutral on the way doesn't count: the
  shifter has to rest there for 1 second (adjustable).
- **With the clutch option on**, a gear change only takes effect while the clutch is pressed. Pressing
  the clutch also cuts the accelerator.
- **In reverse**, the pedals swap: the accelerator drives backwards and the brake slows you down.

The current gear appears on top of the game: N is neutral, R is reverse, and red means the gear was refused.
Turn it off or move it in the **Overlay** tab. The game must be in borderless window mode.

## Optional features

All of these start turned off. Until you change them, the wheel responds exactly as it would without them.

| Tab | Option | What it does |
|---|---|---|
| Settings | Movement smoothing | Removes shaking and sudden jumps. The higher it is, the later the steering responds |
| Settings | Backlash compensation | For wheels whose gears have some play, it responds sooner when you change direction |
| Settings | Sensitivity to the left / right | Sets how fast each side turns |
| Settings | Let the app set the wheel's own rotation | The wheel itself stops at the rotation you choose, without opening G HUB. Only for the Logitech G920 and G923 (Xbox) |
| Settings | Wheel center | Fine-tunes the center and sets how far still counts as straight |
| Settings | Custom curve | Drag five points to shape the steering |
| Pedals | Pedal strength | Multiplies how far you press. At 150%, 20% of the brake counts as 30% |
| Pedals | Sensitivity | Ready-made curves from softer to very sensitive, or drag five points to make your own |
| Pedals | Start and limits | Ignores the start of the pedal, starts straight at a value, or never goes above another |
| Force | Spring | Pulls the wheel back to the center, with its own strength and stiffness |
| Force | Spring when the wheel returns | Light to turn, strong to return: the spring gets stronger when you let go and the wheel starts to come back |
| Force | Wheel weight and friction | Make the wheel heavier to turn |
| Force | Game vibration on the wheel | The wheel shakes when the game vibrates the controller |
| Force | Keep the forces while the wheel is off | So the wheel isn't loose on foot and in menus |
| Gearbox | Progressive clutch | Engine power fades as you press the pedal, instead of being cut all at once |
| Gearbox | Shift with the paddles | Replaces the shifter. The order is reverse, neutral, 1st, 2nd and so on |
| Gearbox | Time taken by each shift | The car doesn't accelerate while the gear is changing |
| Buttons | Wheel buttons can press keyboard keys | Up to six buttons, for games with actions that exist only on the keyboard |
| Overlay | What to show | Animated wheel, angle, pedals, processing time, and lights for handbrake, refused gear and wheel on. Two themes, with size, opacity and position |
| Extras | Turn the wheel on and off automatically | Pressing the accelerator or brake turns it on. Moving with W, A, S, D or the controller's stick turns it off |
| Extras | Cruise control | Holds the accelerator where it is until you brake, press the clutch or press the button again |

![Overlay in both themes](docs/img/overlay.png)

The Force tab needs a wheel with force feedback. Start low, keep your hands on the wheel and use the test button to
feel it without opening a game. These settings replace the ones in the wheel's software, such as G HUB. It only has to
stay installed, because the driver comes with it.

## Presets

- **Marked with ★**: come with the app, one for each wheel, all based on the same realistic setup. To change
  one, use **Save as...**.
- **Yours**: one for each game or car.
- **Export...** and **Import...** share presets as files. A preset made for another wheel keeps your buttons.

## Tuning

| Problem | What to change (Settings tab) |
|---|---|
| I have to turn the wheel too much | Lower "Total rotation for full lock" |
| The car is twitchy | Raise "Total rotation" or "Center smoothness" |
| Slow to respond near the center | Raise "Compensate for the game's dead zone" |
| The car pulls to one side | Straighten the wheel and click "Set center" in the Drive tab. For small corrections, use "Center fine-tuning" |
| The steering shakes on its own | Raise "Movement smoothing" a little |
| I have to press a pedal too hard | Raise "Pedal strength" in the Pedals tab |
| The brakes lock too easily | Pick a softer sensitivity or lower "Never go above" for the brake, in the Pedals tab |

## Limitations

- **No real force feedback.** The game thinks it is talking to a controller, so it only sends vibration, never
  the feel of the road. The app can pass that vibration on and add a spring, weight and friction, which are the same
  in every situation.
- **One USB device at a time.** Pedals or a shifter plugged into the PC with their own cable are not read yet,
  only those connected to the wheel. Only the first 32 buttons are read.
- **Online games.** Anti-cheat systems may not accept virtual controllers. Use it online at your own risk.
- **Keyboard keys.** If the game runs as administrator, Windows only lets the wheel buttons press keys when
  Virtual Wheel does too.
- **Double input.** If the game also detects your wheel directly, disable the wheel in the game's settings.

## How it works

```mermaid
flowchart LR
    A[Wheel, pedals and shifter] --> B[Virtual Wheel]
    C[Physical controller, optional] --> B
    B --> D[ViGEmBus driver]
    D --> E[Virtual Xbox 360 controller]
    E --> F[Game]
```

The app doesn't touch the game's files or memory. Your settings stay in `config.json` and
`presets.json`, in `%APPDATA%\Virtual Wheel` or, when running from source, in the app's folder. When it opens,
the app asks GitHub for the number of the latest version. It sends nothing about you, and you can turn this off
in the **Extras** tab.

## Contributing

Bug reports, translations and support for other wheels are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [changelog](CHANGELOG.md).

## License

[MIT](LICENSE). ViGEmBus is a separate project, with its own license, and is not included here.

This project is not affiliated with any wheel maker, game publisher, Microsoft or Nefarius. All trademarks
belong to their owners.
