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

## Local ROM run from repository root
Use setup.ps1 first. Owner ZIPs stay in roms/. Run in PowerShell.

    $py = "$PWD/vendor/postboy-advance/.venv/Scripts/python.exe"
    & $py tools/prepare.py
    $env:WEBFOOT_BUU_ROM="$PWD/local/base.gba"
    Push-Location vendor/postboy-advance
    & $py -m pytest -q tests/unit/test_map_enemy_model.py tests/integration/test_creator_maps_rom.py tests/integration/test_events_rom.py
    Pop-Location
    & $py tools/trial.py
    python tools/boot.py local/base.gba
    python tools/boot.py build/trial.gba
    python tools/boot.py build/trial.gba --combat

SDK publish_new_files uses os.link. Sandbox WinError 5 caused 6 failures and 21 passes. Approved retry outside sandbox passed 27 in 130.33s. Temporary project builds regenerate both outputs.
Portable mGBA Libretro Windows x64 core in local/core. Downloaded via Invoke-WebRequest https://buildbot.libretro.com/nightly/windows/x86_64/latest/mgba_libretro.dll.zip -OutFile local/mgba.zip then Expand-Archive local/mgba.zip local/core. Rolling URL, archive SHA256 3b96b0f1c8873e15d7eb6507777b0d8a11eacc7cbf4cc0f750230c9a82ac443f. Keep existing local copy. boot.py pins DLL digest and refuses changed builds. Checks require visual review of PNGs, no audio output or persistent saves. No emulator installed globally.

## Island commands from root after prepare
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/trial.py --island
    python tools/boot.py build/island.gba --island
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/sprite_inventory.py

Expect five matching frames on the pinned core. Input trace starts a new game and walks right to a test warp, then through the house and back. Recheck captures before updating pixel hashes. Inventory reads ZIPs in memory. The five SDK manifests reference 320 base Goku, 304 transformed Goku, 32 Roshi and 238 Krillin frames (two Krillin manifests overlap). These are references, not unique images. SDK manifests target LOG1. No cross-game write performed.

## Character reference and private cast build
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/catalog.py
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/sprite_inventory.py
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/trial.py --cast
    python tools/boot.py build/cast.gba --cast
    python tools/boot.py (Get-ChildItem 'roms/*Legacy of Goku (*zip').FullName

Catalog generates ignored local/catalog/index.html and actors.json. Sprite inventory now writes local/krillin2.png using the ALFE palette from SDK sprite_runtime_assets.py. ALGE boot reads the matching ZIP in memory. Cast uses cast.toml and the island route. Bulma donors 103/0 and 116/7 were absent on entry when inheriting conditions. Replacing the condition with !departed on made NPCs worked for 116/7. Frame hashes must be reviewed after intentional visual changes.

## Early Krillin commands after prepare, with ALFE ZIP in roms/
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/trial.py --krillin
    python tools/boot.py build/krillin.gba --krillin
    & vendor/postboy-advance/.venv/Scripts/python.exe tools/check_krillin.py > local/krillin-check.txt

SDK os.link requires the same approved build environment as trial. Standalone tools/krillin.py regenerates ignored sheets. Replay samples every seventh frame from 9450 through 13000. Match tuples are (slot, direction, frame) followed by first observed (emulator frame, top left). Expect 24 matches and exit 0. Earlier 25-frame sampling missed poses. Captures are local and must be regenerated before checking a changed build.

## Portrait and capacity commands after the exact Krillin build
    $py = 'vendor/postboy-advance/.venv/Scripts/python.exe'
    & $py tools/portrait.py
    & $py tools/capacity.py
    foreach ($name in 'portrait','probe31','probe212') { python tools/boot.py "build/$name.gba" --talk }
    python tools/boot.py build/portrait.gba --krillin
    & $py tools/check_krillin.py --capture portrait > local/portrait-walk.txt

Expect two matches per talk trace and 24 sheet cells on the final check. Default check_krillin.py reads older krillin captures so specify --capture portrait. Confirmed 24 after correcting this. Walk right from first control to enter island, approach Krillin on right and press A.
The portrait script verifies input hashes before touching build-specific offsets. Found ALFE pointer run by looking for sequences of pointers to 4096-byte Webfoot containers, inspecting 64x64 images with ALFE object palette. SDK dialogue limit 162 in conversations.py. The experiment moves the table, appends slot 163 and changes only the cloned Krillin speech to reference it. Both scripts require exact layout and unused tail ranges. No upstream changes.
Capacity reproduction in a temporary CreatorProject: call CharacterMaker.create twice with distinct names, WALKS and size 32 by 32 pixels. Second call raises CreatorError. See AuthoredSprites.__post_init__ in tools/webfoot/project/model.py. The probe clones a native header and animation references and changes one NPC ID. Compare local/probe31-talk-9450.png and local/probe212-talk-9450.png.

## Three independent imported NPCs
From the project root, after generating local/base.gba, Krillin sheets and build/portrait.gba per earlier steps, run pwsh -NoProfile -File roster.ps1. Requires owner ALGE ZIP and the same local emulator DLL. Build only with vendor/postboy-advance/.venv/Scripts/python.exe tools/roster.py. The output patch applies to clean BG3E, even though assembly starts from the pinned portrait proof. No upstream edits.
The importer reads ALGE table 0x085C0C80 via sprite_import.read_log1_art. Supports these 16x32 single-piece 4bpp actors with 2 standing and 4 walking frames per facing. Centered in the verified 32x32 walker envelope with horizontal flips preserved. Registry pointers 0x3C0 and 0x1715C, island NPC list and text selector 7 are proof-specific. Allocation starts at 0x900000 in checked blank space below the portrait extension. Changing the parent requires revalidating offsets. CAST in tools/roster.py selects the two original actors, dialogue and bounds.
The three interaction routes are --bulma, --gohan and --talk. The --krillin route observes all wandering NPCs. Early sampling through frame 13000 missed one idle pose. The extended trace checks through frame 16500. tools/check_krillin.py --capture roster --actor gohan also accepts bulma and krillin. Matches opaque pixels on a quantized grid. Identical cells can match the same image. These checks do not measure timing or prove precise donor colors.
The minimal parent build order is in CLAUDE_TAKEOVER.md. The earlier island, cast and capacity controls are independent optional diagnostics. Preserve the installed core when refreshing dependencies.

## Original island portraits
Run pwsh -NoProfile -File roster.ps1 -Faces after the roster control. For assembly alone run vendor/postboy-advance/.venv/Scripts/python.exe tools/faces.py. It reads the verified roster, ALGE and clean BG3E. The table at ALGE file 0x15A4E8 was identified by matching the Goku and Roshi palette references in tools/webfoot/patchsource/log1-bf-presentation/SOURCE.md to records named by the table. Each record points to a 16-color palette and tiled data. The two selected entries are method 8 with a BIOS type 0x10 LZ77 stream, 512 bytes after decompression. Other portraits include method 4 RLE and methods 20/24 with a Huffman layer. The tracked decoder intentionally handles only the two proven records. Exploratory private contact sheet local/faces.png is optional and not a build input.
The derived image stores the extended pointer table at file 0x920000 after checking the space, changes the literal at 0x12194, and selects 164/165 only for the new actors’ first speech records. The parent digest is a mandatory layout check. Run the normal roster script without -Faces for the prior baseline. Earlier notes in this file describe historical controls.
For the next task consult the upstream FIRST_SCENE_PROJECT.md lines 128 onward. It discusses Yemma map rows 35/36, separate from the working test warp on 33. Confirm actual execution order by tracing a fresh game. Do not assume the test warp changes initialization.

## Living Goku start
Run vendor/postboy-advance/.venv/Scripts/python.exe tools/start.py after the faces build, then python tools/check_start.py. The checker takes --core PATH for another libretro mGBA core. It was run on Linux with Ubuntu's libretro-mgba 0.9.3+dfsg-1 (mgba_libretro.so, package SHA256 95e45ee62a05e2fb23b9ea41d30efcd925c11937b1821fded9e20831031008b3), which also needs libinih1. It reads emulated memory rather than comparing pinned frames.
How a new game starts, traced in BG3E. The save block is at 0x03001068 and the active map's group and number at 0x0300197C. The branch at 0x5C44 clears the save through 0x42FC, then plays the script array named at 0x5DEC, normally 0x0877CBF0. That array and the scripts it leads to run the recap maps and Snake Way. Party defaults are nine 18-byte rows at 0x6FDA4C, with the appearance in byte 10. A party record is 0x68 bytes from save + 0x4F8, with flags at +0, the skill count and list at +0x0C and the appearance at +0x14. Appearances are 24-byte rows at 0x6B82EC with the runtime sprite in the halfword at +0x0E.
Native slots used by the opening script, named by observed effect: 151 activates a party member, 165 removes a skill, 47 shows the HUD, 118 loads a playable map with a fade. Slot 119 takes the same arguments but kept the menu's palettes when used here. The replacement script sits at file 0x930000 after a blank-space check.

## Levels below 50
Buu's Fury starts at level 50. Its 151 thresholds are at file 0x6B7084, right after a save pointer word at 0x6B7080. Literals at 0x13610 and 0x13908 name the table, and 0x13BA0 names the word. tools/start.py writes that word and a 200-entry table at 0x930800, repoints the three literals, lowers two level guards at 0x13378 and 0x13414, adjusts two word-to-table offsets at 0x1378A and 0x13A0E, and rewrites the level lookup at 0x135D2 to search from level 1. A 28-byte party default row in ALFE starts at 0x1D9548, Goku is row 4, and the ALFE thresholds are at 0x1D9834.
Experience is at party record +0x24, STR, POW, END and SPD at +0x28, unspent stat points at +0x2C, and current and maximum HP and EP at +0x16 to +0x1C. Energy recovers about every 596 frames by a share of the maximum, rounded down. The share was 0 at maximum 20 and 30, and 1 at 38 to 64.
The skill level query at 0x13BCC halts the game for a skill the character lacks, and the level-up script asks it about Instant Transmission. The build makes it return 255 instead, which that script treats as already upgraded. Any other script that relied on the assertion would now see 255.
The status screen allows a stat to grow only while it is below the level, at 0x15862. The build compares with the level plus STAT_ROOM instead.

## Journal goals
The journal reads 16-byte rows at file 0x720564, named by the literal at 0x1441C. A row is a zero halfword, a text number and three script pointers. The last script answers whether to show the goal. The text number counts from the pointer table at file 0x6BCE8, where the first goal is 0x266. The build points the first row's last script at one that answers 0.

## Play checks and saving
tools/emulator.py holds the headless player shared by check_start.py and check_trial.py: input, memory access, screenshots, walking to a map position and opening a save slot. Use it for new checks. tools/boot.py is the older frame-matching player for the parent builds. The core keeps global state, so only the newest Emulator in a process works.
Goku's actor is at the word at 0x03002BE0, plus 4, then followed again. Its position is x and y at +0x1A0 in 1/256 pixels.
A save pad is a map region, a 16-byte record with 0x08007499, 0x0800770D and left, top, right and bottom as halfwords. Regions are the eight-byte entries listed at map record +0x10. The retail game has 43. The pad art is part of the map. Island map 113 already has one at 515,430 to 551,473, and the cloned island keeps it. The save is 0x8A8 bytes from 0x03001068. The battery holds each slot from 0x10 in steps of 0x8B0, with every 8 bytes reversed, and an Adler-32 checksum after the 0x8A8 bytes. The build starts that checksum from 2 instead of 1, at 0x3FC5A, so it refuses retail saves. The chapter name on the save screens is the UTF-16 string at file 0x5DE1C.

## Phone testing
tools/to_phone.py sends a build through Tailscale's file transfer (Taildrop), which only reaches devices on the same account. The phone must be connected to Tailscale at the time, so use --wait. The script refuses files without a GBA header and skips builds it already sent, noted in build/phone-sent.txt.
On iPhone, open the file from the Tailscale notification and share it to Delta. Delta identifies a game by the SHA1 of its file (DatabaseManager.swift upstream), so each new build appears as a separate game with its own empty save. To carry a save over, long-press the old build, then Manage Save File, Export Save File, and import it on the new build the same way. Save states should not be carried between builds.
