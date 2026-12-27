# mm_missile_tv

[ModManager](https://github.com/Jdar2/modmanager) module for **Battlefield 2** servers. It detects autoclick macros and external clicker programs on the helicopter TV missile, warns the player and, if you want, kicks.

## How it works

With the TV missile, every click gives the missile a new target. The most common macro is an extra line in the player's `Controls.con` (`c_GIOk` with `0.0334`), which clicks by itself every 33 ms.

The server cannot read that file, so the module looks at its effect: it records the missile path and measures the gap between corrections. With the macro they happen almost always every 2 server ticks. By hand the gap is longer and irregular.

Other intervals make the clicks come in blocks of short, equal gaps. The module counts those too.

There is a second check for external clicker programs. They click out of step with the server, but always at the same pace, flight after flight. A person can click fast too, but the pace changes from one flight to the next. This check needs at least 6 flights and, by default, **only logs**.

The module does not change any game file or weapon.

## Requirements

- Battlefield 2 1.5 with ModManager.
- No other module is needed. `mm_admin_core` is only needed if you use `exemptLevel`. See [VIPs and admins](#vips-and-admins).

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
| `exemptLevel` | `0` | players with this `mm_admin_core` level or higher are only logged, never warned or kicked. `0` nobody is exempt. See [VIPs and admins](#vips-and-admins) |
| `publicWarnings` | `1` | `1` everyone sees the warnings, `0` only the player. The kick is always public |
| `clockAction` | `0` | same values as `action`, for clicker programs. Never does more than `action` allows |
| `kickAtWarning` | `3` | which warning kicks |
| `kickDelay` | `5` | seconds between the message and the kick |
| `alertFlights` | `3` | points needed for the first warning. Each flagged flight is worth 1, a flight with a strong signal is worth 2 |
| `nextFlights` | `2` | points needed for each following warning |
| `strongTwos` | `10` | 2-tick gaps needed for a flight to count as a strong signal |
| `autoclickRun` | `8` | consecutive even gaps needed to flag a flight |
| `autoclickTwos` | `4` | how many of them must be exactly 2 ticks |
| `autoRepeats` | `8` | repeated short gaps needed to flag a flight (other macro intervals). `0` disables |
| `strongRepeats` | `12` | repeated short gaps needed to count as a strong signal |
| `clockFlights` | `6` | flights needed to judge a clicker program. `0` disables |
| `clockScore` | `50` | how closely the flights must follow the same pace (0-100) |
| `logFile` | `"mm_missile_tv5.csv"` | summary of each missile. `""` disables |
| `trackFile` | `""` | full missile paths. Grows fast, use only for testing |

The other options are explained at the top of the `.py` file.

After a kick the player stays on the last warning, so coming back with the macro kicks again without new warnings. A server restart clears the count.

## VIPs and admins

By default nobody is exempt: VIPs and admins are warned and kicked like everyone else, and `mm_admin_core` is not needed.

With `exemptLevel` you can exempt players by their `mm_admin_core` level:

| `exemptLevel` | Never warned or kicked | Can be warned and kicked |
|---|---|---|
| `0` (default) | nobody | everyone |
| `1` | VIPs (level 1) and admins (level 2 or higher) | players without a level |
| `2` | admins (level 2 or higher) | VIPs and players without a level |
| `5` | only level 5 or higher | everyone below level 5 |

Example, exempting only admins:

```
mm_missile_tv.exemptLevel 2
```

- Exempt players are still logged and still appear in `rcon missiletv report`.
- **Only use a value above `0` if `mm_admin_core` is loaded.** The module reads the level from `player.PrivilegesData.adminLevel`. If it cannot read it, it punishes nobody and writes a line in the ModManager log.
- The table assumes that VIPs are level 1. Check the levels used on your server.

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

- **Almost all testing was done by one player**, ping 20 to 40. With the most common `Controls.con` macro, 38 of 52 shots were flagged. With another interval, 20 of 29. With manual clicking, 1 of 121. Some of these shots were used for calibration.
- In the log of one server (58 names, 1,512 shots, v2.2 rules), 48 names fired 1,086 shots and none were flagged. Nobody verified who used a macro. The repeated gaps check, added in v2.4, has not been tested with other players yet.
- **Clicker programs:** tested with only one program, at about 93 ms per click, in 3 sessions. The score was 58 to 67. Manual clicking, up to about 7.5 clicks per second, stayed at 36 or less over 6 or more flights.
- **Sustained manual clicking above about 8 clicks per second has not been tested.** In simulation, from about 11 clicks per second it can look like a macro. Keep `clockAction 0` until you have checked your own logs.
- Clickers slower than about 130 ms, faster than about 75 ms or with random timing may not be detected.
- BF2 does not tell Python who fired. The module uses the nearest gunner and, if two helicopters are plausible, accuses nobody.
- The warning count resets when the server restarts.

A flagged flight proves nothing by itself. Treat the warnings as a hint, not as proof.

## Help wanted

The module needs data from other players and pings. If you run it, please open an issue with:

- your `mm_missile_tv5.csv` (replace the player names first)
- which flights used a macro and which did not, if you know
- any false positive, especially from fast manual clicking

## License

[MIT](LICENSE)
