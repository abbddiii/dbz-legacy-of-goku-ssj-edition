<p align="center">
  <img src="docs/assets/banner.svg" alt="DBZ Legacy of Goku, SSJ Edition" width="100%">
</p>

<p align="center">
  <b>The first Legacy of Goku story, retold in the Buu's Fury engine.</b><br>
  A fan-made Game Boy Advance project with the sequels' movement and combat.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-first%20draft%2C%20playable-orange" alt="Status: first draft, playable">
  <img src="https://img.shields.io/badge/platform-Game%20Boy%20Advance-6f42c1" alt="Platform: Game Boy Advance">
  <img src="https://img.shields.io/badge/ROMs-not%20included-lightgrey" alt="ROMs not included">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/pull%20requests-welcome-brightgreen" alt="Pull requests welcome"></a>
</p>

> [!IMPORTANT]
> This repository contains no ROMs, patches, screenshots or game art, and none may be posted here. To build anything playable you need your own copies of the three games.

## Why

*The Legacy of Goku* tells the start of the story, but its sequels play much better. This project rebuilds that first story on the last game's engine, with *Legacy of Goku II* as the guide for difficulty.

## What you can play

The whole story, from Roshi's Island to the end, as a first draft. An automated player finishes it from a new game. What comes next is balance, polish and more to find.

| Chapter | What happens |
|---|---|
| Earth | Raditz takes Gohan, and Goku follows him through the woods |
| The Other World | King Yemma, Snake Way, HFIL and training with King Kai |
| The Saiyans | Pepper Town, the wastelands, Nappa and Vegeta |
| Namek | The temple, the Ginyu Squad and Frieza |

- **Six skills:** Energy Blast, Solar Flare, Kamehameha, Kaio-ken, Spirit Bomb and Super Saiyan.
- **Side quests:** more than a dozen, for stat points and other rewards.
- **Flying:** over water and cliffs on some maps, as in the original.
- **After the story:** free flight over the whole Earth, and a World Tournament with stronger rivals for whoever wins it.
- **Help on the way:** a journal with your next goal, a Scouter that knows everyone in the story, and lessons when you need them.

The [player's guide](docs/GUIDE.md) has the controls, the skills and the known flaws. [docs/STATUS.md](docs/STATUS.md) has the evidence behind each result, and [docs/ROADMAP.md](docs/ROADMAP.md) has the order of work.

## Getting started

The scripts are written for Windows. You need [Git](https://git-scm.com) 2.49 or newer, [PowerShell 7](https://github.com/PowerShell/PowerShell), [Python](https://www.python.org) 3.10 or newer and [uv](https://docs.astral.sh/uv/).

**Check the tools, no game needed**

```powershell
pwsh -NoProfile -File setup.ps1
pwsh -NoProfile -File smoke.ps1
```

`setup.ps1` downloads the pinned tools listed in [upstream.lock](upstream.lock). `smoke.ps1` runs their tests and a small patch made from invented data.

**Build the game**

1. Run `setup.ps1` once, as above.
2. Put a ZIP of each of your own three games in `roms/`: *The Legacy of Goku*, *The Legacy of Goku II* and *Buu's Fury*, all from the USA. The script knows them by their contents, so the file names don't matter.
3. Run the build:

   ```powershell
   python tools/start.py
   ```

It writes two files and never changes your games:

- `build/start.gba` is the game. Open it in a Game Boy Advance emulator.
- `build/start.bps` is a patch that turns your own *Buu's Fury* into the same game, with any BPS patcher. Please don't share either file, because both contain parts of the original games.

If it says `No verified ... ZIP in roms/`, that game is missing or another version. `BG3E` is *Buu's Fury*, `ALGE` is *The Legacy of Goku* and `ALFE` is *The Legacy of Goku II*.

To have the game play itself as a test, follow the emulator notes in [docs/TOOLING.md](docs/TOOLING.md). Everything you build stays in ignored folders on your computer.

## What's inside

| Path | What it holds |
|---|---|
| `tools/` | Scripts that import characters, patch the engine, build and check |
| `docs/` | Player's guide, chapters, side quests, status, roadmap, tooling and engine facts |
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
