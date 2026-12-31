# Claude takeover

## Start here
Read AGENTS.md, then STATUS, ROADMAP, DECISIONS and TOOLING. Read CHARACTERS.md before touching anyone's look, and ENGINE.md before touching the game's code or data. Work from the repository root. Run git status -sb, git log -10 --oneline and git remote -v, and compare with the ignored local/handoff.txt. Keep any later edits by the owner.

The goal is the first Legacy of Goku story in the Buu's Fury engine, as a normal GBA patch: the sequels' movement and combat, Legacy II as the guide for difficulty, original pixel art and the owner's taste. The repository is public under the MIT License. Builds, ROMs, art, saves and captures never go into it.

## What the owner can play
build/start.gba, the whole story from New Game to the end, with side quests. GUIDE.md explains it to a player. RADITZ, OTHERWORLD, SAIYANS, NAMEK, SIDEQUESTS, TOURNAMENT and SECOND_RUN list every scene, and MUSIC.md every song.

## Build and check

    python tools/start.py
    python tools/check_ways.py
    python tools/check_start.py
    python tools/check_sidequests.py
    python tools/check_frieza.py

The ROM ZIPs are in the ignored roms/ folder of the owner's computer. A Git clone doesn't have them. setup.ps1 fetches the SDK named in upstream.lock. TOOLING.md says what each file does.

## Before changing something
- Save flags, enemy types, characters and maps each have one list in tools/: flags.py, enemies.py, cast.py and atlas.py. Take a new number there.
- A change to the code that shouldn't change the game leaves the hash of build/start.gba in STATUS.md the same. That is the quickest check.
- Retail story data is still in the ROM. Before opening a map or a region to the player, check that it doesn't lead into the retail story.
- Build from the original ROMs only. A patch in build/ applies to the clean Buu's Fury ROM, so never stack them.
- Play a new scene with the scripted player before calling it done, and keep the evidence in STATUS.md and the chapter's document current.
