# Decisions
Why things are the way they are. The newest choices about people, maps and quests are in the documents of their chapters.

## Scope
Decided by the owner on 2026-12-30.
- This is a remaster of The Legacy of Goku, the first game. Being complete and faithful to it comes before anything new.
- No new sagas and no people from later stories, such as Trunks, the androids or anyone from the time of Buu. Buu's Fury and Legacy II lend their engine, maps and art, not their stories.
- The owner wants these although the original doesn't have them: the Kaio-ken, the optional second fight with Raditz, a harder second playthrough, and a tournament after the ending against villains or people from the first game. Short scenes in which one plays Vegeta and Gohan are being tried at the owner's wish.
- Ask before adding anything else that the original doesn't have.

## How the game is built
- One build in one step from the original ROMs, never from another build. The first proof builds depended on the exact layout of the one before.
- Allocate new data in order, find tables through the code that uses them, and keep fixed offsets only for the originals, whose hashes are checked.
- Edit the original's maps in place instead of copying them, because the retail story is not used. A copy loses its area map.
- Use Buu's Fury's own maps, and maps of The Legacy of Goku only where Buu's Fury has none. Chosen by the owner on 2026-12-30.
- Tell the story with the retail game's own conversations, flags and maps, written as short Python files, one for each chapter. Load the same map again to change who is there, because the engine picks a map's people only when it loads.
- Keep every number that chapters share in one list: save flags, enemy types, characters and maps. The build stops when two names take the same one.
- Use the SDK for its codecs, unchanged and outside the repository. Read the notices of other projects before using anything of theirs.

## Game data
- Never commit or hand out ROMs, patches, saves, captures or art. Patches can hold original data too.
- Read values such as Legacy II's stats from the owner's ZIPs at build time.
- Remade portraits stay on the owner's computer, with a checked hash. Without them the build uses the original ones, so anyone with the three games can build.

## The start of the game
- Goku starts at level 1, tuned like Legacy II, chosen by the owner on 2026-12-30. HP, STR, POW, END and the experience for levels 1 to 50 come from there. From 50 to 200 each level costs as much as level 50 did, because Buu's Fury's own numbers start over there and would give a level after almost every fight.
- He has 40 energy rather than Legacy II's 20, because this engine never recovers energy at 20. Speed is Buu's Fury's, because Legacy II has none.
- Each stat can reach the level plus 10. The retail limit is the level itself, and Goku starts above it.
- Replace the script of a new game instead of the maps or art it uses, so that the Other World and the halo stay intact for later scenes.
- Close the flight pad on the island, because it leads into the retail story.
- Refuse saves of Buu's Fury by starting the checksum from another value, rather than converting them. Their place in the story means nothing here.

## Art
- Every character fits the period of the scene. CHARACTERS.md records each choice.
- New faces start from an original face that is already close, with few changes. Drawn from nothing they don't look like the show.
- Keep Buu's Fury's shared palette and match other art to it.
