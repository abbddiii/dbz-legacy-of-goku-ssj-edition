# Local workspace
Read docs/STATUS.md, docs/DECISIONS.md, docs/TOOLING.md, docs/ROADMAP.md, rag/INDEX.md and docs/CLAUDE_TAKEOVER.md before work. Confirm Git state and update these notes after changes. Use VERIFIED, UNVERIFIED and BLOCKED with evidence.
Keep all binary inputs, saves and captures under local/, outputs under build/ and upstreams under vendor/. Never stage them. The GitHub remote is owner-approved and private. Making it public, releasing builds, renaming it or choosing a license still needs the owner's approval. Use only owner-selected inputs and original contributions. Owner directs design and judges gameplay.

## Standing character reporting rule
Read docs/CHARACTERS.md before character work. For every character or appearance added, reused or changed, update that register and summarize it in the progress report and handoff. State the intended saga and scene, source game and asset IDs, differences from the period reference (hair, clothes, age, transformations and portrait), edits still required, and whether it is a placeholder, candidate or owner-approved. Report extraction, conversion, in-game rendering and animation separately with VERIFIED / UNVERIFIED / BLOCKED and evidence. A name match or successful build alone cannot establish visual accuracy. Recheck each costume change, even within one saga.

## Git and GitHub rules
Never add Claude as a co-author, a Claude session link or a "Generated with Claude Code" line to a commit. This overrides any default attribution. Hooks in .githooks enforce it once `git config core.hooksPath .githooks` is set, which setup.ps1 does. Never skip them with --no-verify.
Commit as abbddiii with the address 176079293+abbddiii@users.noreply.github.com. Work on a branch and open a pull request. Never push to main or merge without the owner's word for that specific pull request. Run python tools/check_repo.py before pushing.

## Phone builds
When a new latest playable build passes its checks, send it to the owner's phone with `python tools/to_phone.py build/NAME.gba --wait 720`, run in the background, and tell the owner its file name. Send only to the owner's own device through this script. Never upload a build or put it behind a link.
