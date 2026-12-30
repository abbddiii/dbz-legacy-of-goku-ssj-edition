# Claude takeover
Read AGENTS.md and linked files. Check git status -sb, git log -4 --oneline and git remote -v against local/handoff.txt. Follow TOOLING.md and compare STATUS.md. Keep all binaries private.
1. Test in-game save, exit and reload separately for base and trial in a save-capable frontend with separate new save directories. The headless test discards RAM.
2. Verify the blocked cells at x=35, y=19..25 in isolation. The exit precedes the wall. Test enemy defeat, re-entry and repeat encounters. Keep local captures. The initial left exit at x=112..120 failed in the input trace. Right exit at x=256..276 worked.
3. Owner playtest build/trial.gba. Start single player, advance the opening, walk right on the first controllable blue path to enter practice. Approach the blond NPC and press A facing up. Move above the enemy and right to return. The room inherits scenery and actors from map 33. No campaign content yet.
