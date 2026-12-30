# Status
Latest build is build/start.gba. See the final section for hashes and tests. Main control at commit 61ed345 is build/roster.gba. See the roster section below for hashes. Earlier entries are separate experiments. Read CLAUDE_TAKEOVER.md for the build chain and ROADMAP.md for current priorities.
VERIFIED main, see local/handoff.txt for exact commit and status. The GitHub remote is public, see AGENTS.md. Bootstrap commits fcefd60, 648a71e, a38c29d. Original synthetic run 387 passed, 12 skipped without ROM. ROM-backed follow-up 27 passed including those 12 (local/rom-retest.log). Initial sandbox failures in local/rom-tests.log.
VERIFIED all three owner-selected ZIP game payloads match SDK USA revision 0 profiles. Only BG3E was staged, SHA256 940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e before and after. Archives unchanged.
VERIFIED two independent Postboy builds and BPS round trips produced identical SHA256 values
- build/trial.gba 251cdebc2edac0d8586e3eb4180a2cbcfe54c1d3f8c432489e0be97cd7fb85b5
- build/trial.bps bc5773b23da5efa9083c170decf9a8cec243823efa263e5dd8a712458bfcc867

VERIFIED mGBA baseline and trial boot, movement, room entry, dialogue, enemy encounter and return. See local/base-9000.png, local/trial-9400.png (room), trial-9480.png and trial-9560.png (both lines), trial-9950.png (fade), trial-10000.png (back), trial-combat-10000.png (enemy) under local/. Repeated dialogue and return frame hashes matched.
UNVERIFIED save persistence (8192 bytes exposed, no save written), isolated collision wall behavior, combat balance, full suite, GUI and clean clone setup. UNVERIFIED campaign readiness pending those gameplay checks and owner feedback.

## Island proof
VERIFIED build/island.gba SHA256 46f041b942e43bc393384d6d9cd3b8360f8d134028b5687fc0420fead289e1a4 and build/island.bps 69eec752c4c7a8d18e2f9380892f71ad0b07320f19120968593ccefc5f72b390 round-trip. Five visually reviewed mGBA frames matched on replay (local/island-9450.png, 9750, 9865, 10000, 10300). Copied BG3E maps 113 through 115. Original game opening remains. This proof has no path back to Snake Way. UNVERIFIED campaign start, saves and cross-game sprite insertion.

## Cast test
VERIFIED build/cast.gba SHA256 4a1c08a398d1da65182e375d233af16846aa03f88aa68bc3cc6029f179d6851d, build/cast.bps 2542ea6648c3ff00033d4afef35cfa85941f754f6dbc9da830602d801aaf785e. Three staged NPCs at local/cast-9450.png and Bulma portrait event at local/cast-9600.png. Two cast and five island checkpoints matched. 297 sprite records indexed, no missing linked previews. UNVERIFIED remaining conversations, period accuracy and ALFE import. Existing campaign start retained.

## Early Krillin proof
VERIFIED build/krillin.gba SHA256 26f6fe887de686355d7cf8c6cd630705f4373e42aa4904d62c04ff7d56a0b157 and build/krillin.bps 15fc9f1a7871af8beeeb961e662427bfe705c708d37f94a85c886a39857acf92 round trip. Base unchanged. Verified early orange-gi NPC from ALFE in BG3E and all 24 converted sheet cells. UNVERIFIED portrait, dialogue and source timing. See CHARACTERS.md for period report.

## Portrait and capacity follow-up
VERIFIED build/portrait.gba fb537d0efb9cd9f5d00710353a434129a0ec8e4df171475e6a4af0b2658dd136 and build/portrait.bps eeb4ecbc0a3d99dae86b8b01a324387be22fb7017ccd7c678c7f178f26b419d2. Two builds matched and BPS reapplied. Talk and idle/walk replays passed using portrait-specific captures. Native portrait table entries 0 through 162 preserved. Use this ROM for playtesting, not the diagnostic variants.
VERIFIED two mGBA checkpoints each for portrait, probe31 and probe212. The latter two are isolated experiments. Postboy refuses a second created character. The game displayed 307 and 308 together using a separate expanded registry. UNVERIFIED independent second imported animation set, other campaigns and save/reload.

## Roster build (parent control)
VERIFIED build/roster.gba 60c174496b3e624bb854aaa4a33b5659650c8f4cdec31237dbec4227576e2ad0 and build/roster.bps 2866c136352d3411b4eaa5e02d1b2ec4b1fba920197c2530215cb52d4d4b7dad. Two final builds matched. BPS reapplied to the clean 8 MiB BG3E source. Source and portrait proof retained their original hashes. pwsh -NoProfile -File roster.ps1 exited 0. Three dialogue checks and 72 converted sheet cells passed in mGBA. Evidence in local/roster-{bulma,gohan,krillin}.txt and local/roster-{bulma,gohan,talk}-9600.png.
UNVERIFIED exact source playback timing, Gohan and Bulma portraits, save persistence and campaign initialization. The scene remains a test warp off Snake Way.

## Faces build (parent of the start build)
VERIFIED build/faces.gba 7d5359b163e0249f25611b68f099739d820fd77f890b2e2ee0e6fdd3e7a9dc78 and build/faces.bps 8081d4bc8e641a9f3638ef7dad76cdabbd6dba7438f8d5a9da9e34e337770783. Two builds matched and the clean-base BPS round trip passed. pwsh -NoProfile -File roster.ps1 -Faces exited 0. All three independent talks matched reviewed captures at frame 9600 and the 72 actor cells passed on this build. Inspect local/faces-{bulma,gohan,talk}-9600.png and local/faces-{bulma,gohan,krillin}.txt. UNVERIFIED original color fidelity, living-player start, save persistence and story progression.
VERIFIED practice room wall and both defeats with tools/check_trial.py in mGBA 0.9.3 on Linux. Approached from behind, the wall stops Goku at x=288, where Snake Way itself lets him reach x=248. Beating the enemy gives experience and the room can be entered again, with the enemy back. Losing shows the death message and returns to the title. The original left return at x=112..120 failed. The rightward exit at x=256..276 worked.

## Start build (latest playable)
VERIFIED build/start.gba beb440f287cbd7bb929005effb433bfd743e9bdea5f376e29cb56ae1cf797511 and build/start.bps 8e18fecaefdfe5e4dbd3fbca790920469dd37994f08d17a8216093264414b4d0. Two builds matched and the clean-base BPS round trip passed. The faces, roster and portrait builds kept their hashes.
VERIFIED tools/check_start.py in headless mGBA 0.9.3 on Linux. From erased battery memory, both save slots open directly on the island with no earlier map, story flag, visited mark or inventory item. Goku has no halo, carries Energy Blast and Kamehameha only, and does not transform from any selectable attack. The health and energy bars slide in once the island has faded in, the status screen appears, all three conversations open, and the door works both ways. Captures are local/start-*.png.
VERIFIED starting stats, also in tools/check_start.py. Goku is level 1 with no experience, HP 100, EP 40, STR 5, POW 7, END 6 and SPD 50. Spent energy recovers. With experience set in memory, the status screen reads level 1 at 49, level 2 at 50, level 9 at 3200 and level 50 at 22965105. See local/start-level*.png.
VERIFIED level-up in a one-off fight on a Buu's Fury map, not in the committed checker. Experience came from real wins, but STR, POW and END were raised to 250 in memory to get them. Goku went from level 1 to 3 and then 4 with the normal messages, 3 stat points per level and higher HP and EP. An earlier build stopped on an assertion at this point because Goku lacks Instant Transmission. At his real stats he took 5 to 11 damage a hit and did not beat those late-game enemies.
VERIFIED saving and loading, also in tools/check_start.py. The Capsule Corporation pad on the island's right side opens the save menu with A. Both slots write the battery memory. A fresh emulator given only that memory loads every saved byte except four that keep changing during play, and puts Goku back on the pad. The save screens name the chapter Saiyan Saga and the place Roshi's Island.
VERIFIED spending stat points, also in tools/check_start.py. The retail status screen stops each stat at the character's level, so Goku could not spend points before level 6. The limit is now the level plus 10.
VERIFIED a save made by Buu's Fury opens as an empty slot, also in tools/check_start.py, where the save has the checksum the retail game would give it. Saves from start builds before this one are refused too.
VERIFIED a new game's journal is empty. It used to name King Yemma's castle. See local/start-journal.png.
VERIFIED sound in a one-off check, not in the committed checker. Music plays on the island and in the house and is still playing after two minutes. The energy blast, punch and status screen each add a sound.
VERIFIED walls in a one-off check, not in the committed checker. Random walking through the island and both rooms never put Goku on a blocked cell of the maps' own walking grids.
FAILED the area map on SELECT. It is empty on the island, because the cloned maps have numbers the map screen does not know.
UNVERIFIED the same checks on the pinned Windows core, a save file handled by a normal emulator or cartridge, balance against early enemies, other characters' levels, and any later scene. Zenie starts at 0 because the retail opening grants its 100.

## Phone delivery
VERIFIED tools/to_phone.py finds the owner's phone, ignores phones shared by other people, refuses a non-GBA file, reports a disconnected phone and waits for it. The owner received build/start.gba on an iPhone and played it in an emulator there. UNVERIFIED carrying a save from one build to the next.
