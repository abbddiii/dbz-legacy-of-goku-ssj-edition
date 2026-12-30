# Local workspace
Read docs/CLAUDE_TAKEOVER.md, docs/STATUS.md, docs/ROADMAP.md, docs/DECISIONS.md and docs/TOOLING.md before work. rag/INDEX.md says where to look for anything else. Confirm Git state and update these notes after changes. Use VERIFIED, UNVERIFIED and BLOCKED with evidence.
Keep all binary inputs, saves and captures under local/, outputs under build/ and upstreams under vendor/. Never stage them. The GitHub remote is public and the license is MIT, both chosen by the owner. Everything pushed, including branches and pull requests, is public at once, so keep personal details, device names and home folder paths out. Releasing builds, renaming the repository or changing the license still needs the owner's approval. Use only owner-selected inputs and original contributions. Owner directs design and judges gameplay.

## Standing character reporting rule
Read docs/CHARACTERS.md before character work. For every character or appearance added, reused or changed, update that register and summarize it in the progress report and handoff. State the intended saga and scene, source game and asset IDs, differences from the period reference (hair, clothes, age, transformations and portrait), edits still required, and whether it is a placeholder, candidate or owner-approved. Report extraction, conversion, in-game rendering and animation separately with VERIFIED / UNVERIFIED / BLOCKED and evidence. A name match or successful build alone cannot establish visual accuracy. Recheck each costume change, even within one saga.

## Git and GitHub rules
Hooks in .githooks check for game data once `git config core.hooksPath .githooks` is set, which setup.ps1 does unless another hooks folder is configured. Never skip them with --no-verify.
Commit as abbddiii with the address 176079293+abbddiii@users.noreply.github.com. Work on a branch and open a pull request. Never push to main. The project's own pull requests may be merged once their checks pass. Pull requests from anyone else need the owner's approval. Run python tools/check_repo.py before pushing.

## Phone builds
After about every tenth merged pull request, send the latest playable build that passes its checks to the owner's phone with `python tools/to_phone.py build/NAME.gba --wait 720`, run in the background, and tell the owner its file name. Send only to the owner's own device through this script. Never upload a build or put it behind a link.
