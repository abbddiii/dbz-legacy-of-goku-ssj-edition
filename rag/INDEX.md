# Evidence index
Resolve OWNER/REPO SHA in upstream.lock as https://github.com/OWNER/REPO/tree/SHA and vendor/REPO locally.
- Base identity in postboy-advance/config/roms.yaml. See docs/rom-profiles.md.
- Capabilities and limits in postboy-advance/docs/creator.md and docs/project-format.md. Audit summary in docs/TOOLING.md.
- Fixture uses tools/webfoot/formats/stat_tables.py decode_enemy_record and bps.py encode/apply under postboy-advance. Selected tests listed in smoke.ps1.
- Search from root with git grep -in collision -- docs rag or git -C vendor/postboy-advance grep -in "Resize layer" -- docs
ROM path from tools/prepare.py to tools/trial.py to tools/boot.py. SDK references in tests/integration/test_creator_maps_rom.py, test_events_rom.py and tests/unit/test_map_enemy_model.py. Evidence in docs/STATUS.md.
Island connections in tools/island.py. See vendor/postboy-advance/tools/webfoot/map_transitions.py and config/sprite-imports/*.json. Run tools/sprite_inventory.py with SDK Python for read-only coverage.
Character IDs and era choices in docs/CHARACTERS.md. Editable test cast in cast.toml. Generate local/catalog/actors.json via tools/catalog.py.
ALFE Krillin to BG3E NPC in tools/krillin.py, placement in tools/island.py, replay and frame matching in tools/boot.py and tools/check_krillin.py. See docs/CHARACTERS.md.
See tools/portrait.py, tools/capacity.py and docs/TOOLING.md for ALFE portrait discovery, two-ID playback and limits.
Latest island roster in tools/roster.py and roster.ps1. Source art IDs and visual differences in docs/CHARACTERS.md. Use docs/TOOLING.md for reproduction.
Start at CLAUDE.md and docs/CLAUDE_TAKEOVER.md. Follow docs/ROADMAP.md for the ranked queue. git grep -in portrait -- tools docs rag searches tracked evidence without scanning private binaries.
Latest faces build and verification in tools/faces.py and roster.ps1 -Faces. See TOOLING original island portraits for discovery method and engine offsets. Current priorities in ROADMAP.md.
Living Goku start in tools/start.py and tools/check_start.py. New-game trace, save layout and native slots in TOOLING under Living Goku start. Level and experience patches under Levels below 50. Shared player for checks in tools/emulator.py, practice room check in tools/check_trial.py.
