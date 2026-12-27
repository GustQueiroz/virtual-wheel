# Contributing

Thanks for helping! Issues and pull requests are welcome in English, Portuguese, Spanish or French.
Please be kind and assume good intentions.

## Reporting a problem

Open an issue using the bug report form. It asks for the app version (bottom right corner), the game, and
what the three status lines at the top of the Drive tab say.

## Running from source

There is nothing to install besides Python 3.11+ and ViGEmBus:

```powershell
py -3 app.py
```

Run the tests before opening a pull request. They need Windows, but no wheel and no driver:

```powershell
py -3 -m unittest
```

## Code map

The code, comments and tests are in Portuguese. This table should get you started:

| File | What it does |
|---|---|
| `app.py` | Window (tkinter): what each control does and what the screen shows |
| `abas.py` | Layout of the window, tab by tab |
| `componentes.py` | Scrollable tab and curve editor |
| `tema.py` | Colors and look of the controls. Draws its own images, so there are no files to bundle |
| `painel.py` | Steering wheel and pedals drawn in the Drive tab |
| `motor.py` | Loop that reads the wheel about 200 times per second and updates the virtual controller |
| `mapeamento.py` | All the driving logic: steering, pedals, gears. No hardware access, so it is easy to test |
| `dispositivos.py` | Windows access: wheel (winmm), physical controller (XInput), virtual controller (ViGEmBus) |
| `volantes.py` | Known wheels, factory presets and what is remembered for each wheel |
| `forca.py` | Vibration, centering spring, weight and friction on the wheel (DirectInput), in its own thread |
| `logitech.py` | Rotation of the Logitech wheels that are set up through HID++, in its own thread |
| `overlay.py` | Gear, pedals and other information on top of the game |
| `atualizacao.py` | Checks GitHub for a new version |
| `compartilhar.py` | Import and export of preset files, with validation |
| `presets.py` | Settings and presets on disk, including migration from older formats |
| `idiomas.py` | Every text shown on screen, in all languages |
| `versao.py` | App version |
| `empacotar/` | Builds the `.exe` and the installer |

Words you will see often: *volante* = wheel, *acelerador* = accelerator, *freio* = brake,
*embreagem* = clutch, *câmbio* = gearbox, *marcha* = gear, *ré* = reverse, *ponto morto* = neutral,
*alavanca* = shifter, *leitura* = reading, *botão* = button.

## Common contributions

**Fixing or adding a translation.** Edit `idiomas.py`. Each text has one entry per language, in the order of
`IDIOMAS`. For a new language, add it to `IDIOMAS`, to every text, to `ordinal()` and to
`idioma_do_windows()` in `dispositivos.py`. The tests check that nothing is missing.

**Supporting another wheel.** Any wheel already works through the Settings tab, so this is about making
one ready to use. Add it to `MODELOS` in `volantes.py`, with its USB number (`VVVV:PPPP`), rotation, buttons and gear
positions. The app shows buttons counting from 1 and the code counts from 0. Leave out what you can't confirm on
real hardware or in a trustworthy source: an empty button is better than a wrong one.

**Changing saved settings.** Add new keys to `CONFIG_PADRAO` in `mapeamento.py`. If an existing key changes
format, convert it in `migrar()` in `presets.py` so nobody loses their settings. Settings that go into presets
also need a rule in `REGRAS`, in `compartilhar.py`, because presets come from strangers.

## Releasing a version

1. Update `VERSAO` in `versao.py`: patch for fixes, minor for features, major for changes that break
   existing settings.
2. Add the version to the top of `CHANGELOG.md`. A test checks that both match.
3. Commit, tag it as `vX.Y.Z` and push the tag. GitHub Actions runs the tests, builds the `.exe` and the installer
   and creates a draft release for you to review and publish.

To build on your computer, run `empacotar\construir.bat`. The files go to `dist`. The installer also needs
[Inno Setup](https://jrsoftware.org/isinfo.php).
