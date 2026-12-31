# Tooling
VERIFIED on Windows 11 with PowerShell 7.7.0. Run each with --version: git 2.56.1.windows.1, python 3.10.11, node v26.13.1, npm.cmd 11.20.0, uv 0.13.14. No C compiler, build tools or emulator are needed on PATH.
From repo root run pwsh -NoProfile -File setup.ps1 then pwsh -NoProfile -File smoke.ps1. See scripts for exact commands. Initial clones used git clone -q --depth 1 https://github.com/OWNER/REPO.git vendor/REPO for each upstream.lock line. Setup checks SHAs and clean trees. uv selected existing CPython 3.12.16 and built webfoot-toolchain 0.1.0 with PyYAML 6.0.3 and pytest 8.4.2. See pyproject.toml and uv.lock. Recreate environment if interpreter moves. INSTALL.md describes additional desktop extras excluded here.
Sandbox denied git init -b main and git add .gitignore, GitHub DNS and default uv cache writes. Approved elevated retries and local cache worked. Missing Git email handled with per-commit -c user.name=Codex -c user.email=codex@localhost.
 
## Audit at upstream.lock revisions
VERIFIED from checkout LICENSE files and documentation, runtime UNVERIFIED except selected tests.
- Postboy MPL-2.0. README.md and docs/creator.md describe cloning maps, resizing layers, tile and collision edits, doors, NPC placement and copying, talk/area/entry events, flags and choices. Separate string table and dialogue editors. Duplicate existing conversations for structural changes. Sprite repaint and one new character via PNG. Clone enemy types and edit HP, experience, strength and endurance. Enemy placement differs from battle scripting, listed unsupported. Arbitrary map count expansion UNVERIFIED. docs/project-format.md describes Thumb BL hooks within branch range. BPS encode/apply tested. See THIRD-PARTY-NOTICES.md.
- Arefu/Legacy README.md, Scripts and OpCodes.csv are research leads. No root LICENSE found. Reuse permission and BG3E coverage UNVERIFIED. Keep isolated, checkout includes saves.
- DragonByteZ MIT with THIRD_PARTY_NOTICES.md. README documents BG3E USA rev 0 analysis, graphics inspection and decompression CLI. Windows build_windows.bat with VS 2022 developer environment. No build attempted or writer assumed.
- DragonBallZBuusFuryRecomp PolyForm Noncommercial 1.0.0. Experimental per README. See PERMISSIONS.md, game.toml and .gitmodules. No submodule setup or build. Secondary tools are not dependencies of smoke tests.

## Build and check the game
Put ZIPs of the three USA games in roms/ and run setup.ps1 once, then from the repository root:

    python tools/start.py
    python tools/check_start.py
    python tools/check_frieza.py

Each chapter's check plays the ones before it too, so check_frieza.py runs them all, from check_story.py to check_ship.py. It takes a few minutes.
tools/check_ways.py needs no emulator and takes a few seconds. It follows every exit and scripted trip of the story and checks that Goku can stand where he arrives, that nobody who is always there blocks his way to an exit, a region or a person, and that the Scouter knows everyone he meets. Run it after changing a map or an exit, or after placing anyone.
tools/check_saves.py loads saves from an earlier build, which players carry over. It checks that nothing in them changes, that Goku can walk on and that the journal knows how far he is. The other checks leave a save for each save pad they use, in a folder of local/saves for each build. Copy that folder to local/old-saves when a build goes out to players.

tools/check_random.py lets a player who presses anything loose from those saves, with exits, menus, fights and saving. It checks that the game still runs, that Goku can walk and that what he saved loads. Its runs differ, and a failure names the seed that repeats it. VERIFIED on 2026-12-30 that it notices Goku inside a wall. A longer one-off version of it found nothing broken in about 220 short games, begun at every map of the story, before bosses, and with Sue following.

The build needs only Python 3.10 or newer and takes a few seconds. It uses the SDK in vendor/ for its codecs, not its project builder.
- tools/rom.py reads and verifies the ZIPs, grows Buu's Fury to 16 MB, hands out new space and repoints tables. Everything after the build's own data stays erased.
- tools/art.py adds sprites and portraits to the game's tables, and tools/log1.py decodes characters, portraits and maps from the original.
- tools/maps.py turns a map of the original into one for this game.
- tools/cast.py names everyone's sprite and portrait and adds the new ones.
- tools/script.py writes the game's bytecode, conversations and text.
- tools/places.py edits a map's people, enemies, scenes and exits.
- tools/sidequests.py, tools/village.py, tools/river.py and tools/saplings.py hold optional content.
- tools/story.py, tools/otherworld.py, tools/north_road.py, tools/saiyans.py, tools/namek.py and those after it up to tools/homecoming.py hold the story itself, one file per chapter: who stands where and what they say.
- tools/moves.py gives a boss moves of his own.
- tools/kaioken.py makes the Kaio-ken from Super Saiyan 3.
- tools/spirit_bomb.py makes the Spirit Bomb from the Big Bang, with its code where Gohan's Masenkoha was.
- tools/flare.py makes the Solar Flare from the Burning Attack.
- tools/herbs.py makes herbs for the bag from the Miso Soup.
- tools/fishing.py puts the big fish in the lake at home.
- tools/flying.py lets the player fly Goku on chosen maps.
- tools/levels.py starts the engine at level 1 and sets Goku's stats.
- tools/opening.py starts a new game on the island and closes off the retail story.
- tools/journal.py lists the goals in the journal.
- tools/lessons.py holds the lines that explain the controls. key() gives a button's name the game's own color.
- tools/scouter.py lists everyone the Scouter knows, with a line about each.
- tools/worldmap.py marks the story's places on the map of the Earth.
- tools/start.py runs these and writes build/start.gba and build/start.bps.

The build looks for remade portraits in the ignored local/portraits folder, as NAME.raw with one shared palette color per byte, and checks each one's hash. They contain game art, so they are not in Git. The Saibamen are in local/sprites/saibaman.raw in the same way, as 32x32 cells: two standing frames, four walking, four attacking and three hurt, each facing down, up, left and right. Without these files the original art is used and the hashes in STATUS.md will not match.

## Add to the story
Write a chapter as one file with a function per map, called from tools/start.py. Open a map with open_place(), which takes out its retail people and scenes, or with Place to keep them. Add people, enemies and scenes, then save() it.

    place = open_place(image, text, (2, 8))
    place.person(ROSHI, (288, 256), [
        When(unset(MET), say(ROSHI, 'Hello!'), raise_flag(MET)),
        say(ROSHI, 'Hello again.')])
    place.save()

- A conversation is a list of steps: say(), an action such as walk() or travel(), or When(check, steps). Speech pages itself. A choice is speech ending in lines that start with "- ", and first_choice() tells which was taken. Its question and answers must fit one box. Speech is kept in containers of 64 KB, and Text starts another when one is full. The game can name 64 of them, and 7 are the original's.
- Story progress is kept in save flags. until(flag) and once(flag) decide whether a person is there. This is settled when the map loads, so travel to the same map after raising the flag, or reload() it to keep Goku where he stands.
- reroute() points an exit at another place. It also turns the exit into a door (class 0x08007675), because an exit between joined maps (class 0x080072CD) adds Goku's own position to the arrival spot.
- To try a fight several times in a check, use repeat() or start_over() in tools/check_story.py. Many enemies stand still until Goku comes near, so tries that differ only in how long he waits can all be the same fight. repeat() prints how many tries really differed. The game's random numbers are the 8 bytes at 0x03004A5C and only move on when something asks for one, so all tries from one saved moment used to share a run of luck, and two moments could score very differently. start_over() now sets them anew for each try. Bosses walk up to him instead, and strike about 110 frames after the map loads and every 255 after that, so don't wait before such a fight. wait_for_enemy() waits only until the enemy is there, and look_on() takes the capture without costing Goku health. A fight counts as won only once it brings experience, so an enemy who is out of sight or a save screen opened by a punch on a save pad doesn't count.
- Script command 77 takes a character off the map without loading it again. The original uses it 50 times or so. It finds someone by sprite, so use it only where nobody else on the map has the same one.
- Script commands are Thumb routines named at file 0x55098. tools/otherworld.py replaces number 153, which our scripts don't use, with one that gives stat points.
- The bag is one byte per item from save block +0x02, in the order of the item table at file 0x3BD2F8. Script command 127 counts an item, 128 gives one and shows it over Goku's head, 129 gives several without a word, 130 takes one and 131 several. Senzu Bean is 21, Dyna-Cap 22. A row there is 52 bytes: a halfword that is 1 for story items, four text numbers from +2, two pictures with their pointers at +0x18 and +0x28, a price at +0x2C and the script for eating it at +0x30. A picture is 16 by 16 pixels, a byte each, row by row. Commands 146 to 148 do the same for equipment, which is kept elsewhere. tools/script.py has the ones in use.
- Everyone stands still while a text is open, but not during a walk() or wait() between texts. tools/truce.py makes blows, shots and explosions miss Goku for as long as a scene runs. The word at 0x03000F98 counts what is running: 1 with a text open, 2 during a walk or a wait, 0 when the player is in control. VERIFIED in tools/check_sidequests.py.
- Some engine calls leave a number behind, which the game takes as the next step of the conversation. End those with DROP, as heal() does.
- replace_map() gives a map of this game new graphics, walls and exits from log1.read_map(). It keeps its group and number. The most a map can hold is 896 different tiles, as in Buu's Fury's own maps. Numbers 2, 17 and 29 of the original have more, so trim() gives their rarest tiles the pixels of the most similar ones. door() is an exit to one spot, given as the place where Goku ends up, and joined_exit() keeps Goku's place along the edge. `pads` draws save pads on open ground and makes them work. Use rows whose graphics record has 0 at 0x24, because others keep their own moving parts.
- wall_off() closes chosen cells of a map to walkers. Energy blasts still cross them, because the game keeps a second grid for shots. The front layer of a map is drawn over people, so ground that lies behind it is a good place to close.
- To let Goku fly on a map, add a Sky to the list that tools/start.py gives to add_flying(): the map, a save flag that allows it, and a grid of open air. Make the grid with open_air() in tools/maps.py after the place is saved. It starts from the original's flying grid, or from the map's grid for shots, which is open over water and across every wall made by wall_off(). It closes doors, the water along the edge of the map, or else Goku could leave there and stand in water on the next one, and any areas you list. List those where a scene starts, because it would move Goku in the middle of a flight. Leave out maps with a boss, because two quick blocks take off. Each flight starts with all his energy, and landing gives him back what he had before, so he is never stuck on an island. The Kaio-ken doesn't run out in the air, because changing back is an action of its own that would end the flight, over water too. Blows miss him while he flies, so close the air wherever he would pass a group of guards. He can't talk to people or pick things up from the air, but regions work, also those that need A, such as a save pad. flying_lesson() in tools/lessons.py explains the controls, for the first such map a player comes to.
- What a character does right now is an object at its +0x14 that begins with a row of 19 routines, counted from the row. The first four begin it, animate it, run each frame and end it. A row needs all 19, because the game calls the later ones when a conversation starts. Standing is the row at file 0x4C790, walking 0x4C3A8 and blocking 0x4C744.
- keep_in_reach() walls off the edge of a map and moves its exits to just inside. Use it where Goku fights someone strong near a way out. Otherwise a blow can knock the enemy into the exit, where Goku leaves the map before he can hit him.
- warp() takes Goku elsewhere as soon as he steps into an area, whichever way he faces. An exit only works in the direction it faces. log1.read_exits() lists the original's exits.
- learn_skill() gives Goku a skill. Skills are 24-byte rows from file 0x71DAFC: two icons, the numbers of its name and explanation, the routines that allow and use it, and 255 or 2. 20 is the Super Saiyan and 22 was Super Saiyan 3, now the Kaio-ken. A character's look is a 24-byte row at file 0x6B82EC. Bytes 14 and 15 are its sprite, byte 22 the look a transformation leads to and byte 23 the look it returns to, with 255 for none. The meter is at 0x1E of the character's save record and holds as much as the energy bar. Animation 10 gathers it, 16 ticks for each frame, so its number of frames sets the time. The word at 4 of that record counts the rest down.
- close_exits() shuts every way out of a map, for scenes that end in travel().
- scene() plays steps when the map appears and hides the health bars meanwhile. Characters walk through walls in scenes.
- play_music() changes the song until a map loads, and each map then starts its own, the number at 0x24 of its record, which Place.play() sets. tools/music.py names the songs in use and MUSIC.md lists where they play. Songs are 20-byte rows from file 0x3BB78C, and 0x030038B0 points at the one playing. In the original, 32 plays as Majin Buu arrives, 44 between Goku's and Vegeta's lines before their fight, and 39 as bandits attack. 8 is for losing.
- play_sound() plays one sound, a 12-byte row from file 0x3192A8. 48 and 49 are swings, 50 and 51 blows that land, 20 the energy blast, and 3, 32 and 33 the Kamehameha charging, firing and ending. The byte at 4 tells whether a sound repeats, as 0, 3, 6, 22, 29, 32, 43, 54, 60 and 63 do. A repeating sound goes on across maps until stop_sound() or the title screen ends it, so use blast() for the roar of a great blast. The scripted player fails when a scene leaves one playing.
- New characters go in tools/cast.py, in the order they are numbered.

Add to a pointer table with Image.extend_table. It copies the table to new space and repoints every use in the code, so nothing depends on where an earlier step put its data. Offsets in the scripts are only for the original ROMs, whose hashes are checked. Image.swap checks the original bytes before it patches code, and Image.call puts a call to a routine in the place of two instructions.

tools/check_story.py holds a scripted player that finds its way across maps, talks to people and fights. Import its Player class to check a new chapter.

## Practice fight and catalog
These use the SDK's project builder, so run them with its Python 3.12:

    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    & $py tools/trial.py
    python tools/check_trial.py
    & $py tools/prepare.py
    & $py tools/catalog.py

SDK publish_new_files uses os.link, which fails with WinError 5 in some sandboxes. The catalog writes a private reference of all native sprites to local/catalog/index.html.
For the SDK's own ROM tests, set WEBFOOT_BUU_ROM to local/base.gba and run pytest in vendor/postboy-advance on tests/unit/test_map_enemy_model.py, tests/integration/test_creator_maps_rom.py and tests/integration/test_events_rom.py.

## Emulator core
The checks use a portable mGBA Libretro core at local/core/mgba_libretro.dll, or the one given with --core. It came from https://buildbot.libretro.com/nightly/windows/x86_64/latest/mgba_libretro.dll.zip, a rolling address, with archive SHA256 3b96b0f1c8873e15d7eb6507777b0d8a11eacc7cbf4cc0f750230c9a82ac443f. Keep the existing copy. On Linux the checks ran with Ubuntu's libretro-mgba 0.9.3+dfsg-1 (mgba_libretro.so, package SHA256 95e45ee62a05e2fb23b9ea41d30efcd925c11937b1821fded9e20831031008b3), which also needs libinih1. No emulator is installed globally.

## Characters and maps
Offsets are in the original files.
- The island is map group 5, number 1, with the house as 2 and upstairs as 3. Maps are 56-byte rows named at 0x8A58, with group and number first, the character count at +4, regions at +0x10 and character pointers at +0x14. The build edits the island's row in place, because the retail story is not used. Copies with new numbers lost the area map on SELECT.
- A character is a 28-byte record: class 0x08017DA3, an optional condition, x and y, conversation, sprite number, 1 and a movement record. A wandering movement record is 0x0800A7A1, a pause and the left, top, right and bottom limits.
- Sprites are named at 0x3C0 and 0x1715C, from number 10. Portraits are named at 0x12194 and packed text at 0x123CC.
- A condition is 0 for always, or a pointer to a script that ends with 17. The bytes 0, 0, 17 answer no, and 0, 1, 17 answer yes.
- An enemy is a 32-byte record: class 0x0800FD55, a condition, enemy type, x and y, sprite, an event for its defeat, 1 and a movement record. Enemy types are 28-byte rows at 0x711274. tools/places.py names the fields that are understood.
- How an enemy behaves decides how many frames of each animation the engine asks for, and it doesn't check that the sprite has them. A missing one is read from whatever follows, unpacked over other memory, and can freeze the game much later. Give a new sprite at least as many frames as the original sprite of the type it is tuned like. The gunmen, type 44, need four of animation 18, and the cyborgs, type 17, need two.
- A movement record names a routine that makes a behavior: an object whose table has a routine for each frame. tools/follow.py adds one that walks behind Goku in his own steps. Give it to Place.person(), and use Place.follower() for the other maps on the way.
- Enemies come after Goku while people walk or wait in a scene. Place.talk_first() shows someone harmless while they talk and brings the enemy when the map loads again.
- Command 209 rolls the credits and waits for their end. The text numbers 0x54B to 0x5A8 are their lines, two to a page. The byte at 0x3726 says whether a button may end them.
- A flight pad is a region with STEPPED_ON, which runs its conversation when Goku stands on it and the player presses A.
- What an enemy does is a plan of numbered steps. The word at +8 of its type names the first of them. The 940 steps are pairs of pointers at 0x70F514, to what it does and to what can interrupt that. Both are trees of records that begin with a class: do these in turn, do these at once, go to a step, wait, walk, strike, fire. tools/moves.py names the ones that are understood. Plan copies the steps of the cyborg, the gunman or the destroyer for one type, so that changing them leaves the others alone. Plan.fire() puts energy blasts in, and Plan.hunt() makes the destroyer come after Goku. An enemy's strength also decides how hard his blasts hit: with the Great Ape's 30, one took half of Goku's health. The energy ball, the record at 0x752ED4, uses animation 3 for three frames. A sprite without it isn't drawn while it fires.
- A sprite is an 84-byte header, whose first byte counts the animation pointers after it. Animation 0 is standing, 1 walking, 3 firing an energy ball, 4 to 6 blows, 7 blocking, 9 hurt and 18 firing a laser. The four bytes at +8 are the shadow's size and place, and all zero means none. Animation 1 repeats, and the others play once when a script asks for them. The halfword at +2 is how many bytes the engine sets aside for a frame: 1024 for most characters, 4096 for giants. A stored frame is drawn straight from the ROM, but when a blow makes the character flash, the engine copies it into that space. One that needs more overruns other memory, so tools/art.py asks for enough and refuses more than 4096. An animation is a frame count and four facings per frame.
- A map's exits are 24-byte records listed in its graphics record at +0x44, with the destination group and number at +0x11 and the arrival place at +0x14.
- Flags are bits from save + 0x55. Story flags end at 447. From 448 on, the engine marks each map as visited when Goku enters it. A melee blow is A and an energy attack is B.
- A region is a condition and a record pointer. The island's four are the flight pad, the door, the fishing pier and the save pad.
- ALGE art is in the table at 0x5C0C80, decoded by tools/log1.py. ALGE portraits are named at 0x15A4E8. Each record points to a 16-color palette and tiles. The two used here are method 8, BIOS LZ77. Others use method 4 run lengths, or 20 and 24 with a Huffman layer, which tools/log1.py also reads.
- ALGE maps are 42 rows of 52 bytes at 0x1C7C48. A row has halfwords for screens across and down and for width and height in tiles, then pointers: walking, flying and energy attack grids with one bit per tile, people, a byte per screen for its tile set, the list of those sets, three layers from front to back, 256 colors, and the shared tiles. A layer is a pointer per screen to 30 by 20 screen entries. Tiles are 64 bytes and compressed like portraits, with method 1 for differences between bytes. Shared tiles start at number 146 and a screen's own at 346.
- Some ALGE map numbers, named by eye: 0 island, 2 Goku's woods, 3 and 11 Snake Way, 4 the river, 5 the forest village with houses 7 and 8, 9 crash site, 10 King Yemma, 12 HFIL, 13 King Kai's planet, 15 the Lookout, 17 a city, 22 the army base, 23 the wastelands, 24 to 41 Namek and spaceships.
- ALFE portraits are named at 0x3EC9F4, with the object palette at 0x1DA6C8. Krillin is portrait 65 and the sprite definition at 0x2E94B4.

## Living Goku start
How a new game starts, traced in BG3E. The save block is at 0x03001068 and the active map's group and number at 0x0300197C. The branch at 0x5C44 clears the save through 0x42FC, then plays the script array named at 0x5DEC, normally 0x0877CBF0. That array and the scripts it leads to run the recap maps and Snake Way. Party defaults are nine 18-byte rows at 0x6FDA4C, with the appearance in byte 10. A party record is 0x68 bytes from save + 0x4F8, with flags at +0, the skill count and list at +0x0C and the appearance at +0x14. Appearances are 24-byte rows at 0x6B82EC with the runtime sprite in the halfword at +0x0E. In the first byte, bits 0 and 1 are the level of the transformation, and bit 6 makes the engine undo the look after a scene. At +8 is the record of the rules the character follows: 0x03001B70 for plain ones, 0x03001B78 for a Super Saiyan, whose energy at party record +0x1E runs down. At +0x16 and +0x17 are the rows to change into and back to, or 255. Row 0 is Goku, 2 Goku with a halo, 3 and 4 their Super Saiyan looks and 5 the third level. The build turns row 4 into a Super Saiyan that lasts. Skill 20 is the transformation.
Native slots used by the opening script, named by observed effect: 151 activates a party member, 164 teaches a skill, 165 removes one, 47 shows the HUD, 118 loads a playable map with a fade. Slot 119 takes the same arguments but kept the menu's palettes when used here. The replacement script is in tools/opening.py.

## Levels below 50
Buu's Fury starts at level 50. Its 151 thresholds are at file 0x6B7084, right after a save pointer word at 0x6B7080. Literals at 0x13610 and 0x13908 name the table, and 0x13BA0 names the word. tools/levels.py writes that word and a 200-entry table in new space, repoints the literals, lowers two level guards at 0x13378 and 0x13414, adjusts two word-to-table offsets at 0x1378A and 0x13A0E, and rewrites the level lookup at 0x135D2 to search from level 1. A 28-byte party default row in ALFE starts at 0x1D9548, Goku is row 4, and the ALFE thresholds are at 0x1D9834.
Experience is at party record +0x24, STR, POW, END and SPD at +0x28, unspent stat points at +0x2C, and current and maximum HP and EP at +0x16 to +0x1C. Energy recovers about every 596 frames by a share of the maximum, rounded down. The share was 0 at maximum 20 and 30, and 1 at 38 to 64.
The skill level query at 0x13BCC halts the game for a skill the character lacks, and the level-up script asks it about Instant Transmission. The build makes it return 255 instead, which that script treats as already upgraded. Any other script that relied on the assertion would now see 255.
The status screen allows a stat to grow only while it is below the level, at 0x15862. The build compares with the level plus STAT_ROOM instead.

## Journal goals
The journal reads 16-byte rows at file 0x720564, named by the literal at 0x1441C. A row is a halfword, a text number and three script pointers. The last script answers whether to show the goal. The text number counts from the pointer table at file 0x6BCE8, where the first goal is 0x266. The first script hides the goal and the second says whether it is complete. The halfword picks the mark, 0 for the story and 2 for a side quest. The menu always reads 40 rows, and has room for no more. tools/journal.py rewrites all of them. Add a goal to STORY_GOALS or QUESTS there. A goal should fit two lines of about 30 letters.
The menu does not open while Goku is hit, moves or reads. The word 0x08049880 is in work RAM only while it is open. open_menu() and close_menu() in tools/check_story.py wait for that, so no key meant for the menu moves Goku.

## Scouter
SELECT opens the map, and L there opens the Scouter. It only shows people it knows. It finds them in a table of 232 rows of 16 bytes at file 0x74D380: the text numbers of a name and a description, a sprite, a portrait and an enemy type. The function at 0x27948 looks for the first row with the same sprite, and for an enemy with the same type too. The type says whose numbers to show: -1 for question marks and -2 for Goku. Rows beside each other with one name are looks of one person. A save marks each scanned row with a bit from 0xC5, so moving a row changes who counts as scanned. tools/scouter.py rewrites the whole table. Every new look needs a row in ENTRIES there, or a place in THINGS, and new names belong at the end.
The class 0x08007543 is a computer that lists everyone scanned. Place.database() puts one on a map, with no art of its own.

## Solar Flare
Skill 4 was the Burning Attack, which nobody in this story has. An attack is four routines, counted from file 0x4DF18 for this one: begin, one that nothing needs, each frame, and finish. The new ones fit in the space of the old at 0x1AA90. They brighten the screen through 0x04000054 and send every enemy the message of a blow, as the old ball did when it hit, but with the whole screen as its area and no damage. The kind of blow at 0x086B80D8 is what stuns: the enemy's plan goes to a step that waits 120 frames. A blow that lands on Goku in the first 12 frames ends the attack before the flash, and the energy is lost. It costs 20 energy at every skill level, at 0x71DAB0 and 0x71DABC.

## Map of the Earth
SELECT opens the map of the place Goku is in, and R there opens the map of the Earth. A script draws its marks, named by the pointer at file 0x77D0C0. Command 236 draws one from x, y and whether it blinks. Commands 18 and 19 give the group and number of Goku's map. The original's script asked for its flags 398 to 407 and others, so walking around on Namek could put a mark on the Earth. A new place needs a line in tools/worldmap.py with the flag for having been there. The engine numbers those in an order of its own, so find it by going there and reading the flags from 448 up.

## Play checks and saving
tools/emulator.py holds the headless player shared by check_start.py and check_trial.py: input, memory access, screenshots, walking to a map position and opening a save slot. Use it for new checks. The core keeps global state, so only the newest Emulator in a process works.
Goku's actor is at the word at 0x03002BE0, plus 4, then followed again. Its position is x and y at +0x1A0 in 1/256 pixels.
A save pad is a map region, a 16-byte record with 0x08007499, 0x0800770D and left, top, right and bottom as halfwords. Regions are the eight-byte entries listed at map record +0x10. The retail game has 43. The pad art is part of the map. The island already has one at 515,430 to 551,473. The save is 0x8A8 bytes from 0x03001068. The battery holds each slot from 0x10 in steps of 0x8B0, with every 8 bytes reversed, and an Adler-32 checksum after the 0x8A8 bytes. The build starts that checksum from 2 instead of 1, at 0x3FC5A, so it refuses retail saves. Every pad opens the conversation at 0x77CE00. The build puts native command 202, which fills the party's health and energy, at the start of that conversation's first script. Its later steps are named by position, so don't move them. Any person can open that conversation too: Place.always() can give an original person one, as in King Yemma's office. The chapter name on the save screens is the UTF-16 string at file 0x5DE1C.
A map holds at most 47 regions and exits at once. The engine lists the ones it loads at 0x03002A64, count first, without checking the end, and the word where the 48th would go is a counter. When Goku leaves, the engine follows that broken address and can freeze. Only regions whose rule is true as the map loads count, so give a region a rule when it is not always needed. The most in the retail game is 35.

## Phone testing
tools/to_phone.py sends a build through Tailscale's file transfer (Taildrop), which only reaches devices on the same account. The phone must be connected to Tailscale at the time, so use --wait. The script refuses files without a GBA header and skips builds it already sent, noted in build/phone-sent.txt.
On iPhone, open the file from the Tailscale notification and share it to Delta. Delta identifies a game by the SHA1 of its file (DatabaseManager.swift upstream), so each new build appears as a separate game with its own empty save. To carry a save over, long-press the old build, then Manage Save File, Export Save File, and import it on the new build the same way. Save states should not be carried between builds.
