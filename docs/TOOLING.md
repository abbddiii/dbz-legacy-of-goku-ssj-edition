# Tooling
How to set up, build, check and extend the game. [ENGINE.md](ENGINE.md) has what is known about the game's code and data.

- [Set up](#set-up)
- [Build](#build)
- [What each file does](#what-each-file-does)
- [Add to the story](#add-to-the-story)
- [Check the game](#check-the-game)
- [Phone testing](#phone-testing)
- [Catalog of characters](#catalog-of-characters)
- [Other projects](#other-projects)

## Set up
From the repository root run `pwsh -NoProfile -File setup.ps1`, then `pwsh -NoProfile -File smoke.ps1`. Setup fetches the checkouts named in upstream.lock into vendor/, checks their commits and builds the SDK's Python environment. If the Python it uses moves, run it again. No compiler and no emulator on PATH are needed.
VERIFIED on Windows 11 with PowerShell 7.7.0, git 2.56.1, Python 3.10.11 and uv 0.13.14. uv used CPython 3.12.16 for the SDK.

## Build
Put ZIPs of the three USA games in roms/, then:

    python tools/start.py

It needs Python 3.10 or newer and takes a few seconds. It uses the SDK in vendor/ for its codecs, not its project builder. Everything after the build's own data stays erased.

The build looks for remade portraits in the ignored local/portraits folder, as NAME.raw with one shared palette color per byte, and checks each one's hash. They contain game art, so they are not in Git. The Saibamen are in local/sprites/saibaman.raw in the same way, as 32x32 cells: two standing frames, four walking, four attacking and three hurt, each facing down, up, left and right. Without these files the original art is used and the hashes in STATUS.md will not match.

## What each file does
All are in tools/.

| Where to look | What it does |
|---|---|
| start.py | Runs all of the below and writes build/start.gba and build/start.bps |
| **Lists** | |
| flags.py | Every save flag. Run it to see which numbers are free |
| enemies.py | Every enemy type |
| atlas.py | Every map, and the map of the original it gets. Run it to see which are taken |
| cast.py | Everyone's sprite and portrait number |
| music.py, script.py | Songs. Sounds, items, skills and the commands of the game's scripts |
| journal.py, scouter.py, worldmap.py | The journal's goals, who the Scouter knows, and the marks on the map of the Earth |
| scanned.py | Which bit of a save stands for each person the Scouter knows |
| **The story** | |
| story.py | From the island to King Yemma |
| otherworld.py | From Snake Way to Kami's Lookout |
| north_road.py, saiyans.py | Pepper Town and the wastelands, up to Vegeta's escape |
| namek.py, ginyu.py, ship.py, frieza.py | Namek |
| vegeta.py, gohan.py | The scenes on Namek where the player is Vegeta or Gohan |
| party.py | Hands the game over to another character and back |
| speed.py | Goku gets faster in the story, as in the original |
| hospital.py | Goku wakes up between Vegeta and Namek |
| homecoming.py | The ending, and what Goku can do after it |
| earth.py | Flying over the whole Earth after the ending, and where he may land |
| **Beside the story** | |
| wise_man.py | The Old Wise Man's stump and house, and the way through them to Raditz |
| sidequests.py, village.py, river.py, spirits.py, army.py, saplings.py | Side quests and old friends |
| tournament.py, champions.py | The World Tournament after the ending and its stronger rivals, see TOURNAMENT.md |
| creatures.py | The animals of the woods and of Namek, and the artifacts outside the temple |
| second_run.py | The story from the start with stronger enemies, see SECOND_RUN.md |
| house.py, herbs.py, fishing.py, heights.py | Small things to find, some of them only by flying |
| drops.py | What beaten enemies leave behind: Zenie, herbs and food, but no gear |
| lessons.py | The lines that explain the controls. key() gives a button's name the game's own color |
| **Tools for chapters** | |
| places.py | A map's people, enemies, scenes and exits |
| signs.py | Paints over Hercule's name and face in Pepper Town |
| maps.py | Turns a map of the original into one for this game, and changes where Goku can walk and fly |
| script.py | The game's bytecode, conversations and text |
| steps.py | Steps that many conversations share, such as goku() and reward() |
| moves.py, follow.py | Moves of a boss's own, and people who walk behind Goku |
| **Art** | |
| casting.py | Makes the new people in cast.py from the art of the first two games |
| drawings.py, portraits.py | Things drawn for this game, and the faces |
| art.py, log1.py | Adds sprites and portraits to the game's tables, and reads the original's art and maps |
| **The engine** | |
| rom.py | Reads and verifies the ZIPs, grows Buu's Fury to 16 MB, hands out new space and repoints tables |
| levels.py, opening.py | Starts the engine at level 1, starts a new game under the stars and closes off the retail story |
| title.py, film.py | The original's title and opening film |
| flying.py | Lets the player fly Goku on chosen maps |
| kaioken.py, spirit_bomb.py, flare.py | Skills, made from Super Saiyan 3, the Big Bang and the Burning Attack |
| truce.py | Makes blows miss Goku while a scene runs |
| registry.py | Stops the build when a list has a number twice |
| **Checks** | |
| check_ways.py | Reads the build. No emulator needed |
| check_start.py, check_story.py and the rest up to check_frieza.py | A scripted player goes through the game |
| check_title.py | The opening film and the title's menu |
| check_tournament.py | The World Tournament, from saves made after the ending |
| check_second_run.py | The whole story, then a second run up to King Yemma |
| check_saves.py, check_random.py | Saves of earlier builds, and a player who presses anything |
| player.py | The scripted player, who finds his way, talks and fights |
| emulator.py | The headless emulator they share |
| check_repo.py | Keeps game data out of Git |
| **Others** | |
| prepare.py, catalog.py | A private catalog of all original characters |
| smoke.py, to_phone.py | A test of the SDK without a game, and phone delivery |

## Add to the story
Write a chapter as one file with a function per map, called from tools/start.py. Open a map with open_place(), which takes out its retail people and scenes, or with Place to keep them. Add people, enemies and scenes, then save() it.

    place = open_place(image, text, (2, 8))
    place.person(ROSHI, (288, 256), [
        When(unset(MET), say(ROSHI, 'Hello!'), raise_flag(MET)),
        say(ROSHI, 'Hello again.')])
    place.save()

**Conversations and scenes**
- A conversation is a list of steps: say(), an action such as walk() or travel(), or When(check, steps). Speech pages itself. A choice is speech ending in lines that start with "- ", and first_choice() tells which was taken. Its question and answers must fit one box of four lines, so with two answers the question gets two lines, about 50 characters. Speech is kept in containers of 64 KB, and Text starts another when one is full. The game can name 64 of them, and 7 are the original's.
- Story progress is kept in save flags. Name a new one in tools/flags.py, which shows the free numbers when it is run. until(flag) and once(flag) decide whether a person is there. This is settled when the map loads, so travel to the same map after raising the flag, or reload() it to keep Goku where he stands.
- scene() plays steps when the map appears and hides the health bars meanwhile. Characters walk through walls in scenes.
- Everyone stands still while a text is open, but not during a walk() or wait() between texts. tools/truce.py makes blows, shots and explosions miss Goku for as long as a scene runs. The word at 0x03000F98 counts what is running: 1 with a text open, 2 during a walk or a wait, 0 when the player is in control. VERIFIED in tools/check_sidequests.py.
- Some engine calls leave a number behind, which the game takes as the next step of the conversation. End those with DROP, as heal() does.

**People and enemies**
- To add someone, name the next sprite and portrait in tools/cast.py, and add a line at the end of the list in tools/casting.py. The build stops if the numbers don't agree. Record the look in CHARACTERS.md, and add a line to ENTRIES or THINGS in tools/scouter.py. A look in ENTRIES also needs a line at the end of SAVED in tools/scanned.py. When a build goes out to players, raise RELEASED there, so that nobody changes a line that is in their saves.
- A new enemy type goes in tools/enemies.py. Set its numbers with tune(), and give a boss moves of his own with tools/moves.py.
- vanish() takes someone off the map without loading it again. The game finds him by sprite, so use it only where nobody else on the map has the same one.
- Enemies come after Goku while people walk or wait in a scene. Place.talk_first() shows someone harmless while they talk and brings the enemy when the map loads again.
- A movement record names a routine that makes a behavior: an object whose table has a routine for each frame. tools/follow.py adds one that walks behind Goku in his own steps. Give it to Place.person(), and use Place.follower() for the other maps on the way.

**Maps and exits**
- reroute() points an exit at another place. It also turns the exit into a door (class 0x08007675), because an exit between joined maps (class 0x080072CD) adds Goku's own position to the arrival spot.
- replace_map() gives a map of this game new graphics, walls and exits from log1.read_map(). It keeps its group and number. The most a map can hold is 896 different tiles, as in Buu's Fury's own maps. Numbers 2, 17 and 29 of the original have more, so trim() gives their rarest tiles the pixels of the most similar ones. door() is an exit to one spot, given as the place where Goku ends up, and joined_exit() keeps Goku's place along the edge. `pads` draws save pads on open ground and makes them work. The signs, chairs and other furniture of the old map go, a list that starts at 0x24 of its graphics record. So do its barriers, the pieces that show the level they ask for. Their count is byte 7 of the map's row, and the game follows an empty pointer if one is left without its furniture.
- wall_off() closes chosen cells of a map to walkers. Energy blasts still cross them, because the game keeps a second grid for shots. The front layer of a map is drawn over people, so ground that lies behind it is a good place to close.
- keep_in_reach() walls off the edge of a map and moves its exits to just inside. Use it where Goku fights someone strong near a way out. Otherwise a blow can knock the enemy into the exit, where Goku leaves the map before he can hit him.
- warp() takes Goku elsewhere as soon as he steps into an area, whichever way he faces. An exit only works in the direction it faces. log1.read_exits() lists the original's exits.
- Picture reads one layer of one of this game's own maps, and paint() changes pixels on that map alone. The layers don't begin at the same place: the one overhead starts at the map's left edge, the next 64 pixels further left, and so on. tools/signs.py is an example.
- close_exits() shuts every way out of a map, for scenes that end in travel().
- To use another map, name it in tools/atlas.py and import it from there. A map of the original also needs its number in ORIGINALS. The build stops if two names share a map.
- A new map needs a song, see MUSIC.md. A new place on Earth needs a line in tools/worldmap.py, and one in tools/earth.py if Goku may land there.

**Flying**
- To let Goku fly on a map, add a Sky to the list that tools/start.py gives to add_flying(): the map, a save flag that allows it, and a grid of open air. Make the grid with open_air() in tools/maps.py after the place is saved. It starts from the original's flying grid, or from the map's grid for shots, which is open over water and across every wall made by wall_off(). It closes doors, the water along the edge of the map, or else Goku could leave there and stand in water on the next one, and any areas you list. List those where a scene starts, because it would move Goku in the middle of a flight. Goku can't take off from closed ground, where he could only hover. Leave out maps with a boss, because two quick blocks take off. Each flight starts with all his energy, and landing gives him back what he had before, so he is never stuck on an island. The Kaio-ken doesn't run out in the air, because changing back is an action of its own that would end the flight, over water too. Blows miss him while he flies, so close the air wherever he would pass a group of guards. He can't talk to people or pick things up from the air, but regions work, also those that need A, such as a save pad. flying_lesson() in tools/lessons.py explains the controls, for the first such map a player comes to.

**Music, sounds and skills**
- play_music() changes the song until a map loads, and each map then starts its own, the number at 0x24 of its record, which Place.play() sets. tools/music.py names the songs in use and MUSIC.md lists where they play. Songs are 20-byte rows from file 0x3BB78C, and 0x030038B0 points at the one playing. In the original, 32 plays as Majin Buu arrives, 44 between Goku's and Vegeta's lines before their fight, and 39 as bandits attack. 8 is for losing.
- play_sound() plays one sound, a 12-byte row from file 0x3192A8. 48 and 49 are swings, 50 and 51 blows that land, 20 the energy blast, and 3, 32 and 33 the Kamehameha charging, firing and ending. The byte at 4 tells whether a sound repeats, as 0, 3, 6, 22, 29, 32, 43, 54, 60 and 63 do. A repeating sound goes on across maps until stop_sound() or the title screen ends it, so use blast() for the roar of a great blast. The scripted player fails when a scene leaves one playing.
- learn_skill() gives Goku a skill. Skills are 24-byte rows from file 0x71DAFC: two icons, the numbers of its name and explanation, the routines that allow and use it, and 255 or 2. 20 is the Super Saiyan and 22 was Super Saiyan 3, now the Kaio-ken. A character's look is a 24-byte row at file 0x6B82EC. Bytes 14 and 15 are its sprite, byte 22 the look a transformation leads to and byte 23 the look it returns to, with 255 for none. The meter is at 0x1E of the character's save record and holds as much as the energy bar. Animation 10 gathers it, 16 ticks for each frame, so its number of frames sets the time. The word at 4 of that record counts the rest down.

**The game's tables**
Add to a pointer table with Image.extend_table. It copies the table to new space and repoints every use in the code, so nothing depends on where an earlier step put its data. Offsets in the scripts are only for the original ROMs, whose hashes are checked. Image.swap checks the original bytes before it patches code, and Image.call puts a call to a routine in the place of two instructions.

## Check the game
    python tools/check_ways.py
    python tools/check_start.py
    python tools/check_sidequests.py
    python tools/check_frieza.py

- tools/check_ways.py needs no emulator and takes a few seconds. It follows every exit and scripted trip of the story and checks that Goku can stand where he arrives, that nobody who is always there blocks his way to an exit, a region or a person, that the Scouter knows everyone he meets, that no exit begins at the last pixel he can reach, and that no map's barrier has lost its furniture. Run it after changing a map or an exit, or after placing anyone.
- Each chapter's check plays the ones before it too, so check_frieza.py runs them all, from check_story.py to check_ship.py. It takes a few minutes.
- check_forest.py holds the steps through the woods and the village that check_story.py and check_sidequests.py share. It is not run by itself.
- tools/check_title.py watches the opening film to its end, which takes about ten seconds, and leaves pictures of it and of the title's menu.
- check_sidequests.py does every quest up to Raditz and then fights him.
- tools/check_saves.py loads saves from an earlier build, which players carry over. It checks that nothing in them changes, that Goku can walk on and that the journal knows how far he is. The other checks leave a save for each save pad they use, in a folder of local/saves for each build. Copy that folder to local/old-saves when a build goes out to players.
- tools/check_random.py lets a player who presses anything loose from those saves, with exits, menus, fights and saving. It checks that the game still runs, that Goku can walk and that what he saved loads. Its runs differ, and a failure names the seed that repeats it. VERIFIED on 2026-12-30 that it notices Goku inside a wall. A longer one-off version of it found nothing broken in about 220 short games, begun at every map of the story, before bosses, and with Sue following.
- tools/player.py holds the scripted player, which finds its way across maps, talks to people and fights. Import its Player class to check a new chapter. tools/emulator.py has the input, memory access and screenshots under it. It also stops a check when the core reports that the game followed an empty pointer. What it finds there differs from one emulator to the next, so such a game may freeze in one and go on in another. The emulator keeps global state, so only the newest Emulator in a process works.
- The menu does not open while Goku is hit, moves or reads. The word 0x08049880 is in work RAM only while it is open. open_menu() and close_menu() in tools/player.py wait for that, so no key meant for the menu moves Goku.
- To try a fight several times in a check, use repeat() or start_over() in tools/player.py. Many enemies stand still until Goku comes near, so tries that differ only in how long he waits can all be the same fight. repeat() prints how many tries really differed. The game's random numbers are the 8 bytes at 0x03004A5C and only move on when something asks for one, so all tries from one saved moment used to share a run of luck, and two moments could score very differently. start_over() now sets them anew for each try. Bosses walk up to him instead, and strike about 110 frames after the map loads and every 255 after that, so don't wait before such a fight. wait_for_enemy() waits only until the enemy is there, and look_on() takes the capture without costing Goku health. A fight counts as won only once it brings experience, so an enemy who is out of sight or a save screen opened by a punch on a save pad doesn't count.

The checks use a portable mGBA Libretro core at local/core/mgba_libretro.dll, or the one given with --core. It came from https://buildbot.libretro.com/nightly/windows/x86_64/latest/mgba_libretro.dll.zip, a rolling address, with archive SHA256 3b96b0f1c8873e15d7eb6507777b0d8a11eacc7cbf4cc0f750230c9a82ac443f. Keep the existing copy. On Linux the checks ran with Ubuntu's libretro-mgba 0.9.3+dfsg-1 (mgba_libretro.so, package SHA256 95e45ee62a05e2fb23b9ea41d30efcd925c11937b1821fded9e20831031008b3), which also needs libinih1. No emulator is installed globally.

## Phone testing
tools/to_phone.py sends a build through Tailscale's file transfer (Taildrop), which only reaches devices on the same account. The phone must be connected to Tailscale at the time, so use --wait. The script refuses files without a GBA header and skips builds it already sent, noted in build/phone-sent.txt.
On iPhone, open the file from the Tailscale notification and share it to Delta. Delta identifies a game by the SHA1 of its file (DatabaseManager.swift upstream), so each new build appears as a separate game with its own empty save. To carry a save over, long-press the old build, then Manage Save File, Export Save File, and import it on the new build the same way. Save states should not be carried between builds.

## Catalog of characters
The catalog is a private reference of all original sprites, in local/catalog/index.html. It uses the SDK's project builder, so run it with the SDK's Python 3.12:

    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    & $py tools/prepare.py
    & $py tools/catalog.py

For the SDK's own ROM tests, set WEBFOOT_BUU_ROM to local/base.gba and run pytest in vendor/postboy-advance on tests/unit/test_map_enemy_model.py, tests/integration/test_creator_maps_rom.py and tests/integration/test_events_rom.py.

## Other projects
VERIFIED from checkout LICENSE files and documentation, runtime UNVERIFIED except selected tests.
- Postboy MPL-2.0. README.md and docs/creator.md describe cloning maps, resizing layers, tile and collision edits, doors, NPC placement and copying, talk/area/entry events, flags and choices. Separate string table and dialogue editors. Duplicate existing conversations for structural changes. Sprite repaint and one new character via PNG. Clone enemy types and edit HP, experience, strength and endurance. Enemy placement differs from battle scripting, listed unsupported. Arbitrary map count expansion UNVERIFIED. docs/project-format.md describes Thumb BL hooks within branch range. BPS encode/apply tested. See THIRD-PARTY-NOTICES.md.
- Arefu/Legacy README.md, Scripts and OpCodes.csv are research leads. No root LICENSE found. Reuse permission and BG3E coverage UNVERIFIED. Keep isolated, checkout includes saves.
- DragonByteZ MIT with THIRD_PARTY_NOTICES.md. README documents BG3E USA rev 0 analysis, graphics inspection and decompression CLI. Windows build_windows.bat with VS 2022 developer environment. No build attempted or writer assumed.
- DragonBallZBuusFuryRecomp PolyForm Noncommercial 1.0.0. Experimental per README. See PERMISSIONS.md, game.toml and .gitmodules. No submodule setup or build. Secondary tools are not dependencies of smoke tests.
