# mm_missile_tv

[ModManager](https://github.com/Jdar2/modmanager) module for **Battlefield 2** servers. It detects autoclick macros on the helicopter TV missile, warns the player and, if you want, kicks.

## How it works

With the TV missile, every click gives the missile a new target. The most common macro is an extra line in the player's `Controls.con` (`c_GIOk` with `0.0334`), which clicks by itself every 33 ms.

The server cannot read that file, so the module looks at its effect: it records the missile path and measures the gap between corrections. With the macro they happen almost always every 2 server ticks. By hand the gap is longer and irregular.

The module does not change any game file or weapon.

## Requirements

- Battlefield 2 1.5 with ModManager.
- No other module is needed.

Written for the Python 2.3 embedded in the game.

## Install

1. Copy `admin/modules/mm_missile_tv.py` to the server's `admin/modules/` folder.
2. Add to `mods/bf2/settings/modmanager.con`:
   ```
   modmanager.loadModule "mm_missile_tv"
   mm_missile_tv.action 1
   ```
3. Restart the server and check with `rcon missiletv status`.

By default (`action 0`) the module **only logs**. Run `action 1` for a few days before turning the kick on.

## Configuration

ModManager only accepts integers and quoted strings.

| Option | Default | What it does |
|---|---|---|
| `action` | `0` | `0` only logs, `1` warns, `2` warns and kicks |
| `allowRanked` | `0` | `1` allows warnings and kick on a ranked server |
| `publicWarnings` | `1` | `1` everyone sees the warnings, `0` only the player. The kick is always public |
| `kickAtWarning` | `3` | which warning kicks |
| `kickDelay` | `5` | seconds between the message and the kick |
| `alertFlights` | `3` | points needed for the first warning. Each flagged flight is worth 1, a flight with a strong signal is worth 2 |
| `nextFlights` | `2` | points needed for each following warning |
| `strongTwos` | `10` | 2-tick gaps needed for a flight to count as a strong signal |
| `autoclickRun` | `8` | consecutive even gaps needed to flag a flight |
| `autoclickTwos` | `4` | how many of them must be exactly 2 ticks |
| `logFile` | `"mm_missile_tv3.csv"` | summary of each missile. `""` disables |
| `trackFile` | `""` | full missile paths. Grows fast, use only for testing |

The other options are explained at the top of the `.py` file.

## Rcon commands

| Command | What it shows |
|---|---|
| `rcon missiletv status` | module state |
| `rcon missiletv report` | summary per player |
| `rcon missiletv player <name>` | latest flights of a player |
| `rcon missiletv templates` | projectiles in the air, useful to find names in mods |
| `rcon missiletv reset` | clears the history |

## Limitations

Read this before turning the kick on.

- **Tested with a single player**, ping around 40, on the AH-1Z and the Z-10. Of 31 shots with the macro, 27 were flagged. Of 19 shots with normal clicking, none were. Some of these shots were used for calibration.
- **Very fast manual clicking has not been tested.** In simulation, from about 14 clicks per second it can look like a macro.
- Autoclickers with a different rhythm may not be detected.
- BF2 does not tell Python who fired. The module uses the nearest gunner and, if two helicopters are plausible, accuses nobody.
- Admins and VIPs are not exempt.
- The warning count resets when the server restarts.

A flagged flight proves nothing by itself. Treat the warnings as a hint, not as proof.

## License

[MIT](LICENSE)
