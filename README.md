<p align="center">
  <img src="docs/assets/banner.svg" alt="DBZ Legacy of Goku, SSJ Edition" width="100%">
</p>

<p align="center">
  <b>The first Legacy of Goku story, retold in the Buu's Fury engine.</b><br>
  A fan-made Game Boy Advance project with the sequels' movement and combat.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-early%20development-orange" alt="Status: early development">
  <img src="https://img.shields.io/badge/platform-Game%20Boy%20Advance-6f42c1" alt="Platform: Game Boy Advance">
  <img src="https://img.shields.io/badge/ROMs-not%20included-lightgrey" alt="ROMs not included">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/pull%20requests-welcome-brightgreen" alt="Pull requests welcome"></a>
</p>

> [!IMPORTANT]
> This repository contains no ROMs, patches, screenshots or game art, and none may be posted here. To build anything playable you need your own copies of the three games.

## Why

*The Legacy of Goku* tells the start of the story, but its sequels play much better. This project rebuilds that first story on the last game's engine, with *Legacy of Goku II* as the guide for difficulty.

## Where it stands

There is a playable test scene, not a full game yet.

| Part | State |
|---|---|
| Island and house you can walk through | Working |
| Bulma, child Gohan and Krillin with early-story sprites and portraits | Working, art under review |
| Talking to each of them | Working, placeholder lines |
| Practice fight in a separate test build | Working, balance untested |
| New game that starts with a living Goku | Working, starts at level 1 with stats based on Legacy of Goku II, balance untested |
| Saving and loading | Working, on the island's save pad |
| Story from the opening to Raditz | Planned |

[docs/STATUS.md](docs/STATUS.md) has the evidence behind each result, and [docs/ROADMAP.md](docs/ROADMAP.md) has the order of work.

## Getting started

The scripts are written for Windows. You need [Git](https://git-scm.com) 2.49 or newer, [PowerShell 7](https://github.com/PowerShell/PowerShell), [Python](https://www.python.org) 3.10 or newer and [uv](https://docs.astral.sh/uv/).

**Check the tools, no game needed**

```powershell
pwsh -NoProfile -File setup.ps1
pwsh -NoProfile -File smoke.ps1
```

`setup.ps1` downloads the pinned tools listed in [upstream.lock](upstream.lock). `smoke.ps1` runs their tests and a small patch made from invented data.

**Build the test scene**

Put ZIPs of your own USA copies of the three games in `roms/`, then follow the build order in [docs/CLAUDE_TAKEOVER.md](docs/CLAUDE_TAKEOVER.md#recreate-the-parent-only-if-necessary). The scripts check each game's hash and stop if it doesn't match. The emulator check also needs one exact mGBA core, described in [docs/TOOLING.md](docs/TOOLING.md), and that download may since have changed.

Everything you build stays in ignored folders on your computer.

## What's inside

| Path | What it holds |
|---|---|
| `tools/` | Scripts that import characters, connect maps, build and check |
| `cast.toml` | The test scene's characters, positions and lines |
| `docs/` | Status, roadmap, decisions, character notes and tooling |
| `rag/` | An index of where each piece of evidence lives |
| `.githooks/` | Checks that keep game data out of commits |

## Contributing

Ideas, bug reports and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). Security problems go through [SECURITY.md](SECURITY.md).

## Credits

- [Postboy Advance](https://github.com/siruiusamory-cmyk/postboy-advance), the Webfoot SDK that the build scripts run on
- [DragonByteZ](https://github.com/spicybung/DragonByteZ), [Legacy](https://github.com/Arefu/Legacy) and [DragonBallZBuusFuryRecomp](https://github.com/mstan/DragonBallZBuusFuryRecomp), used as research references
- [mGBA](https://mgba.io), which runs the automated playthroughs
- Webfoot Technologies, who made the original games

These projects are downloaded separately and keep their own licenses.

## License

The original code and docs in this repository are under the [MIT License](LICENSE). You can use, change and share them as long as you keep the copyright notice.

The license does not cover Dragon Ball, its characters or the original games. The tools that `setup.ps1` downloads are not part of this repository and keep their own licenses. Postboy Advance, for example, is under MPL-2.0.

## Legal

This is an unofficial, non-commercial fan project. It is not affiliated with or endorsed by the owners of Dragon Ball or the original games. Dragon Ball, its characters and the original games belong to their respective owners. Please support the official releases.
