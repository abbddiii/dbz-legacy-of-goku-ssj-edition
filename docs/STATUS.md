# Status
Latest build is build/start.gba. tools/start.py makes it directly from the three ZIPs. build/trial.gba is a separate practice fight. ROADMAP.md has current priorities.
VERIFIED main, see local/handoff.txt for exact commit and status. The GitHub remote is public, see AGENTS.md. Bootstrap commits fcefd60, 648a71e, a38c29d. Original synthetic run 387 passed, 12 skipped without ROM. ROM-backed follow-up 27 passed including those 12 (local/rom-retest.log). Initial sandbox failures in local/rom-tests.log.
VERIFIED all three owner-selected ZIP game payloads match SDK USA revision 0 profiles. Only BG3E was staged, SHA256 940ad5f01db4465b8877dfe739510cbf34f4ea3d390f3df13519808bc36f059e before and after. Archives unchanged.
VERIFIED two independent Postboy builds and BPS round trips produced identical SHA256 values
- build/trial.gba 251cdebc2edac0d8586e3eb4180a2cbcfe54c1d3f8c432489e0be97cd7fb85b5
- build/trial.bps bc5773b23da5efa9083c170decf9a8cec243823efa263e5dd8a712458bfcc867

VERIFIED the practice room in build/trial.gba, with tools/check_trial.py in mGBA 0.9.3 on Linux. Approached from behind, the wall stops Goku at x=288, where Snake Way itself lets him reach x=248. Beating the enemy gives experience and the room can be entered again, with the enemy back. Losing shows the death message and returns to the title.

## Earlier builds
The island, cast, krillin, portrait, roster and faces builds were steps toward the start build. Each was made from the last, and their scripts and hashes are in Git history up to commit b4ef973. VERIFIED that the direct build kept their art: all 72 sprite frames and the three portraits match the faces build pixel for pixel.

## Start build (latest playable)
VERIFIED build/start.gba 80e8c506feaa78d634414e299d6914b2150185a06822d58b835caddf0b2cbdeb and build/start.bps 018674e5bafc17e727cdfb5155ec84cfbc8a42289ba01a202f5402f765360108. Two builds on Linux matched, and tools/check_start.py and tools/check_saiyans.py pass there. The builds of Windows and Linux have matched so far. These hashes include the remade portraits and the Saibamen described in TOOLING.md.
VERIFIED the story plays from New Game to King Yemma. See RADITZ.md for its scenes, evidence and open points.
VERIFIED the story plays from King Yemma to Kami's Lookout. See OTHERWORLD.md.
VERIFIED the story plays from the Lookout to Vegeta's escape. See SAIYANS.md.
VERIFIED in a one-off check that tools/log1.py reads all 42 maps of the original, and all but numbers 2, 17 and 29 fit in one map here. King Kai's planet and the inside of his house are in the game.
VERIFIED tools/check_start.py in headless mGBA, with 0.9.3 on Linux and with the Windows core. From erased battery memory, both save slots open directly on the island with no earlier map, story flag or inventory item, and only the island marked as visited. Goku has no halo, carries Energy Blast and Kamehameha only, and does not transform from any selectable attack. The health and energy bars slide in once the island has faded in, the status screen appears, all three conversations open, and the door works both ways. Captures are local/start-*.png.
VERIFIED starting stats, also in tools/check_start.py. Goku is level 1 with no experience, HP 100, EP 40, STR 5, POW 7, END 6 and SPD 50. Spent energy recovers. With experience set in memory, the status screen reads level 1 at 49, level 2 at 50, level 9 at 3200, level 50 at 22965105 and level 51 at 27791775. See local/start-level*.png.
VERIFIED level-up in a one-off fight on a Buu's Fury map, not in the committed checker. Experience came from real wins, but STR, POW and END were raised to 250 in memory to get them. Goku went from level 1 to 3 and then 4 with the normal messages, 3 stat points per level and higher HP and EP. A repeat with the direct build's level code gave level 3, 6 points and higher HP and EP. An earlier build stopped on an assertion at this point because Goku lacks Instant Transmission. At his real stats he took 5 to 11 damage a hit and did not beat those late-game enemies.
VERIFIED levels across the whole range, in a one-off fight on a Buu's Fury map with Goku's stats raised and his HP held up. One win from just below levels 2, 3, 6, 10, 11, 15, 20, 25, 30, 40, 49, 50, 51, 100, 151, 199 and 200 gave the right level, points and next threshold, and the game played on. Every level above 50 now costs as much as level 50, so a win there no longer gives several levels at once.
VERIFIED 24 runs of random input from a new game, 220 steps each, in a one-off check. Goku stayed on the island and in the two rooms, and the final screens were normal.
VERIFIED saving and loading, also in tools/check_start.py. The Capsule Corporation pad on the island's right side opens the save menu with A. Both slots write the battery memory. A fresh emulator given only that memory loads every saved byte except four that keep changing during play, and puts Goku back on the pad. The save screens name the chapter Saiyan Saga and the place Roshi's Island.
VERIFIED a save pad fills health and energy as its menu opens, also in tools/check_start.py. Otherwise only a new level, Chi-Chi's meal and the Senzu Bean heal Goku, so a save made at low health could leave a player stuck.
VERIFIED both chapters against dead ends, in one-off checks. Goku was walked through the story's exits every 8 pixels along their width, 297 crossings, and none left him stuck. The exits of the Lookout and King Kai's planet, one of the two doors to Goku's house and the last one before the HFIL grove were not reached this way. Random input from 13 points in the story never left its maps or stopped the game. Losing to Raditz returns to the title. Saves on the island, at home and in the woods load and the story goes on.
VERIFIED spending stat points, also in tools/check_start.py. The retail status screen stops each stat at the character's level, so Goku could not spend points before level 6. The limit is now the level plus 10.
VERIFIED a save made by Buu's Fury opens as an empty slot, also in tools/check_start.py, where the save has the checksum the retail game would give it. Saves from start builds before this one are refused too.
VERIFIED a new game's journal is empty. It used to name King Yemma's castle. See local/start-journal.png.
VERIFIED music, by reading the song number and the sound level in one-off checks. Every map visited in both chapters played its own song, with no silent half second in 23 minutes of play. Each song kept playing for over three minutes and through the status screen. Losing plays its own song, then the title's, then the island's. tools/check_story.py checks that Raditz brings his own song and that it ends when he leaves. UNVERIFIED how the loops sound to a listener.
VERIFIED walls in a one-off check, not in the committed checker. Random walking through the island and both rooms never put Goku on a blocked cell of the maps' own walking grids.
VERIFIED the area map on SELECT shows the island. See local/start-map.png.
VERIFIED the round pad at the island's top left stays closed, also in tools/check_start.py. It used to fly Goku to the Buu's Fury world map, where he could land in the retail story.
VERIFIED fishing from the pier in a one-off check. It is the retail minigame and gives a retail item.
UNVERIFIED a save file handled by a normal emulator or cartridge, balance against early enemies, other characters' levels. Zenie starts at 0 because the retail opening grants its 100.

## Phone delivery
VERIFIED tools/to_phone.py finds the owner's phone, ignores phones shared by other people, refuses a non-GBA file, reports a disconnected phone and waits for it. The owner received build/start.gba on an iPhone and played it in an emulator there. UNVERIFIED carrying a save from one build to the next.
