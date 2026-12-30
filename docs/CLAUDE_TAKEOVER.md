# Claude takeover

## Start here
Read AGENTS.md and docs/CHARACTERS.md, then STATUS, ROADMAP, DECISIONS, TOOLING and rag/INDEX.md. Work from the repository root in PowerShell 7. Run git status -sb, git log -10 --oneline and git remote -v. Compare with ignored local/handoff.txt. The working roster milestone is commit 61ed345 on main. Remote rules are in AGENTS.md. Preserve any subsequent owner edits.

The goal is a private conventional GBA patch telling the first Legacy of Goku story in the Buu’s Fury engine. Use sequel movement and combat, Legacy II difficulty as reference, original pixel art and owner-directed balance. Owner supplies local materials and makes creative calls. No public release, branding change, license selection without the owner, and no browser port or native recompilation work. Never commit or upload ROMs, extracted data, saves, screenshots or patches. Read AGENTS.md for the standing era-specific character reporting rule.

## What the owner can play
Open build/start.gba in a GBA emulator and choose New Game. It opens outside Kame House with Goku at level 1. Face each wandering NPC and press A. Stand on the blue pad to the right and press A to save. The earlier build/faces.gba keeps the retail intro and reaches the same island by walking right on the first controllable blue path. The island has a ground floor and upstairs. The separate build/trial.gba contains the combat experiment. No integrated campaign or intended return to Snake Way from the island. Keep trial, island, cast, krillin and portrait as controls. probe31 and probe212 are diagnostics only.

## Resume without rebuilding the parent
1. Check Get-FileHash build/portrait.gba,build/roster.gba against STATUS.md. The portrait parent must start fb537d0e. Review local/ALGE-5700.png and local/roster-12600.png. The latter shows the three imported actors together.
2. Run pwsh -NoProfile -File roster.ps1 -Faces from the root with the existing roster parent. This rewrites only the derived faces outputs and test evidence. If the roster is missing, first run the same command without -Faces. Expect three talk matches, then 24 cell matches per actor. Use the executable commands below if a dependency is missing.
3. Run tools/start.py with the SDK Python, then python tools/check_start.py, to rebuild and check the start build.
4. Resume the first unresolved item in ROADMAP. Keep scripts, tests and evidence notes current. Confirm a new build in mGBA before calling it playable. Make small commits on a branch. Keep the existing demos available as regressions.

## Recreate the parent only if necessary
The ignored inputs are present on this machine. A Git clone alone does not contain them. The exact SDK and supporting checkouts are pinned in upstream.lock. The mGBA DLL digest and archive acquisition notes are in TOOLING.md. Do not overwrite an existing mismatched input. PowerShell commands from the root follow.

    $ErrorActionPreference = 'Stop'
    $PSNativeCommandUseErrorActionPreference = $true
    pwsh -NoProfile -File setup.ps1
    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    & $py tools/prepare.py
    & $py tools/trial.py --krillin
    & $py tools/portrait.py
    pwsh -NoProfile -File roster.ps1
    pwsh -NoProfile -File roster.ps1 -Faces
    & $py tools/start.py
    python tools/check_start.py

The three owner ZIPs are under roms/. BG3E is Buu’s Fury, ALGE is LOG1, ALFE is LOG2. The SDK Python is 3.12. The separate headless runner uses system python. Parent generation also creates local/krillin-0.png and -1.png needed for pose checks. If only these sheets are missing run the SDK Python on tools/krillin.py. The SDK publication step may hit Windows os.link error 5 under sandbox restrictions. Use the approved local build environment. Profiles, tool versions, dependency SHAs and failure details are in TOOLING.md and upstream.lock.

## Critical boundaries
- Postboy supports one new actor identity per build. It generates the Krillin parent. tools/portrait.py and tools/roster.py then extend tables in exact verified images. This is a working proof for those layouts only. Changes to cast.toml, map order, dialogue lengths or the SDK can shift offsets and invalidate the entire downstream chain. Never just change the hash to get past a refusal. Re-derive addresses and validate references first.
- The regular roster script starts from build/portrait.gba but writes a BPS against clean local/base.gba. Never stack these BPS files. The SDK project is temporary and the tracked build scripts are authoritative.
- Retail story conditions hid Bulma during testing. The cloned NPCs use !departed to suppress inherited rules. Verify story flags, entry events, tutorial state, transformations, inventory and save behavior before integrating the campaign.
- The headless core discards save RAM on exit. tools/check_start.py copies it into a second emulator to test saving. No global emulator was installed.
- Character status for the first island visit is VERIFIED extraction, conversion, display, idle and walk for ALGE Bulma 6 to runtime 308, ALGE child Gohan 29 to 309 and ALFE Krillin 76 to 307. Candidates with palette approximations, original opening outfits, red hat for Gohan and bald Krillin. Roster has only portrait 163 for Krillin. The latest faces build also adds matching ALGE Bulma 11 to 164 and red-hat Gohan 49 to 165. Both were doubled to 64px and 13 of 14 visible colors approximated per portrait. VERIFIED playback and 72 pose cells on faces. Owner visual review pending. See CHARACTERS.md for exact differences and outstanding review. Roshi and halo Goku remain native.
