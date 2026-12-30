# Claude takeover

## Start here
Read AGENTS.md and docs/CHARACTERS.md, then STATUS, ROADMAP, DECISIONS, TOOLING and rag/INDEX.md. Work from the repository root in PowerShell 7. Run git status -sb, git log -10 --oneline and git remote -v. Compare with ignored local/handoff.txt. Remote rules are in AGENTS.md. Preserve any subsequent owner edits.

The goal is a private conventional GBA patch telling the first Legacy of Goku story in the Buu’s Fury engine. Use sequel movement and combat, Legacy II difficulty as reference, original pixel art and owner-directed balance. Owner supplies local materials and makes creative calls. No public release, branding change, license selection without the owner, and no browser port or native recompilation work. Never commit or upload ROMs, extracted data, saves, screenshots or patches. Read AGENTS.md for the standing era-specific character reporting rule.

## What the owner can play
Open build/start.gba in a GBA emulator and choose New Game. It opens outside Kame House with Goku at level 1. Face each wandering NPC and press A. Stand on the blue pad to the right and press A to save. The island has a ground floor and upstairs. The separate build/trial.gba contains a practice fight off Snake Way. Greeting Bulma, Krillin and Gohan starts the story, which now runs to its end, after the fight with Frieza. RADITZ.md, OTHERWORLD.md, SAIYANS.md and NAMEK.md list its scenes.

## Build and check
The ignored inputs are present on this machine. A Git clone alone does not contain them. The three owner ZIPs are under roms/. BG3E is Buu’s Fury, ALGE is LOG1, ALFE is LOG2. The SDK and supporting checkouts are pinned in upstream.lock, and setup.ps1 fetches them. From the root:

    python tools/start.py
    python tools/check_start.py
    python tools/check_frieza.py

TOOLING.md explains the scripts, the emulator core and the practice fight. Resume the first unresolved item in ROADMAP. Keep scripts, tests and evidence notes current. Confirm a new build in mGBA before calling it playable. Make small commits on a branch.

## Critical boundaries
- Build from the original ROMs only, never from another build. A patch in build/ applies to the clean Buu's Fury ROM, so never stack them.
- Retail story data is still in the ROM. Before opening a map or region to the player, check that it does not lead into the retail story.
- The headless core discards save RAM on exit. tools/check_start.py copies it into a second emulator to test saving. No global emulator was installed.
- Character art and its open reviews are in CHARACTERS.md.
