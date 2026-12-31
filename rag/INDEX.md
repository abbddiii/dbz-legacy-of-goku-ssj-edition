# Evidence index
Resolve OWNER/REPO SHA in upstream.lock as https://github.com/OWNER/REPO/tree/SHA and vendor/REPO locally.

| Looking for | Where |
|---|---|
| What is tested, with hashes | docs/STATUS.md |
| What each script does, and how to add to the game | docs/TOOLING.md |
| Offsets, records and routines of the three games | docs/ENGINE.md |
| Save flags, enemy types, sprites and portraits by number | tools/flags.py, tools/enemies.py, tools/cast.py |
| Where each look comes from | docs/CHARACTERS.md |
| A picture of every original character | local/catalog, written by tools/catalog.py |
| ROM identity | config/roms.yaml and docs/rom-profiles.md in postboy-advance |
| What the SDK can and can't do | docs/creator.md and docs/project-format.md in postboy-advance |
| The test without a game | tools/smoke.py with fixture.toml, and the SDK tests in smoke.ps1 |

Search with git grep -in portrait -- tools docs rag, or git -C vendor/postboy-advance grep -in "Resize layer" -- docs.
