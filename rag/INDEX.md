# Evidence index
Resolve OWNER/REPO SHA in upstream.lock as https://github.com/OWNER/REPO/tree/SHA and vendor/REPO locally.
- Base identity in postboy-advance/config/roms.yaml. See docs/rom-profiles.md.
- Capabilities and limits in postboy-advance/docs/creator.md and docs/project-format.md. Audit summary in docs/TOOLING.md.
- Fixture uses tools/webfoot/formats/stat_tables.py decode_enemy_record and bps.py encode/apply under postboy-advance. Selected tests listed in smoke.ps1.
- Search from root with git grep -in collision -- docs rag or git -C vendor/postboy-advance grep -in "Resize layer" -- docs
