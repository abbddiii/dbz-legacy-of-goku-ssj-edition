# Evidence index
Resolve OWNER/REPO SHA in upstream.lock as https://github.com/OWNER/REPO/tree/SHA and vendor/REPO locally.
- Base identity in postboy-advance/config/roms.yaml. See docs/rom-profiles.md.
- Capabilities and limits in postboy-advance/docs/creator.md and docs/project-format.md. Audit summary in docs/TOOLING.md.
- Fixture uses tools/webfoot/formats/stat_tables.py decode_enemy_record and bps.py encode/apply under postboy-advance. Selected tests listed in smoke.ps1.
- Search from root with git grep -in collision -- docs rag or git -C vendor/postboy-advance grep -in "Resize layer" -- docs
The build is tools/start.py with rom.py, cast.py, levels.py and opening.py. See TOOLING under Build and check the game, and under Characters and maps for the ROM layout. Evidence in docs/STATUS.md.
Character IDs, era choices and visual differences in docs/CHARACTERS.md. The cast is in tools/cast.py. tools/catalog.py writes a private reference of native sprites.
New-game trace, save layout and native slots in TOOLING under Living Goku start. Level and experience patches under Levels below 50. Journal rows under Journal goals.
Shared player for checks in tools/emulator.py, used by tools/check_start.py and tools/check_trial.py. The practice fight is tools/trial.py.
Start at CLAUDE.md and docs/CLAUDE_TAKEOVER.md. Follow docs/ROADMAP.md for the ranked queue. git grep -in portrait -- tools docs rag searches tracked evidence without scanning private binaries.
