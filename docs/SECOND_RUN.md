# The second run
Optional, and only open once the story is over. Goku starts the story again with the level and skills he has, against stronger enemies. The original has nothing like it. Built in tools/second_run.py and called by one line in tools/start.py. Only learn_skill() in tools/script.py relies on it: it gives a skill once, also when Goku has it already.

## What happens
| Step | Where | What happens |
|---|---|---|
| 1 | Goku's house | Goku remembers that Gohan wrote a story about him for school, the first time he goes inside after the end. |
| 2 | Gohan's room, the cabinet beside the bed | He can read it. The game says what stays and what doesn't, and asks. |
| 3 | Kame House | The story starts over. |

After a second ending he can start again. The enemies don't grow any further.

## What stays and what goes
- Stays: level, experience, stats, unspent points, skills and their levels, the bag, and the people the Scouter knows.
- Goes: every save flag and every mark for a visited map, which are the 112 bytes from save block +0x55. The story, the side quests, the journal, the map of the Earth and who stands where all follow from them, so nothing else needs a reset. No quest keeps anything in the bag.
- Stays up: flag 388, which says that this is a second run, and what Goku learned about fighting and flying, so that those lessons don't come again.
- The rewards of side quests can be earned again.
- A save looks as it always did, so saves from earlier builds load, and those from after the ending can start a second run. Nothing is saved until the player uses a save pad.

## The enemies
Every enemy type has a second row of numbers, made by harder() from its first one. The game takes that row while flag 388 is up, and the Scouter shows it.

| Number | In a second run |
|---|---|
| Level | 12 more |
| Strength, power, endurance | 6 more, or 4 for enemies up to level 5, who come in packs, and 2 for the pterodactyls and dinosaurs on Namek and for the four weaker officers at Frieza's ship. An enemy who never fires still doesn't. |
| Health | 7 times as much at level 1, 3.7 times for Raditz and 2.7 times for Frieza, but only twice for the pterodactyls and dinosaurs |
| Experience | 8 times as much, which takes Goku from level 13 to about 22 by the end |

Measured with tools/player.py on Linux: a blow grows with about the square of strength, and endurance changes it by less than a tenth. That is why 6 more is enough. With 6 more for the packs too, Goku could fall in the woods and to the wolves in the snow. Namek's animals stand nine to a map beside the soldiers. With 6 more he fell on 5 of 6 walks from the village to the temple, and with 2 more on 2 of 16. Ten guards stand at Frieza's ship. The three soldiers and the four weaker officers there get 2 more and twice the health. While they noticed Goku from 100 pixels, he still fell on 29 of 56 walks to the pad and into the ship. From 60 pixels he fell on none of 215, with 222 of 366 health left on average, and he beat each of the three strong officers in 8 of 8 fights.

Vegeta and Gohan get a second row too, for the scenes on Namek where they are the player: 12 more levels, 12 more strength, power and endurance, and twice the health. With the numbers of a first run the scenes would nearly always be lost.

## How hard it is
The scripted player only punches. He never blocks, eats, or uses the Super Saiyan, the Kaio-ken or an attack, so a person has more ways to win. The quick one punches without a pause, and the slow one waits a third of a second after every punch. Each had 24 tries at each boss, all from one saved moment, in both runs.

| Fight | Quick, first run | Quick, second run | Slow, first run | Slow, second run |
|---|---|---|---|---|
| Raditz | 24 | 24 | 24 | 24 |
| Nappa | 24 | 23 | 21 | 17 |
| Vegeta | 24 | 24 | 18 | 17 |
| Great Ape | 24 | 22 | 5 | 4 |
| Recoome | 24 | 24 | 23 | 24 |
| Burter and Jeice | 23 | 21 | 19 | 9 |
| Ginyu | 24 | 24 | 24 | 24 |
| Frieza, form 1 | 24 | 24 | 24 | 22 |
| Frieza, form 2 | 24 | 24 | 24 | 21 |
| Frieza, form 3 | 24 | 24 | 21 | 16 |
| Frieza, last form | 23 | 17 | 12 | 13 |

- The woods, still with the retail bandits: he got through 33 of 33 times. The lowest health he left a clearing with was 51 of about 230.
- Raditz, from those 33 walks: he won 263 of 264 fights and lost about 41 of 100 health on average, against 28 in a first run.
- The woods with the original's animals and the Old Wise Man's quests, in four second runs: he got through every time, once he rested on the village's pad before the three wolves on the cliffs and ate the herb in the fifth clearing when he had less than half his health. Without that he fell on two of four. Raditz now has more health and strength in both runs, and he won 21 of 24 fights with him from two of these runs. The table above is from before.
- The three bank robbers take about half of Goku's health and the nine wolves, two of them squirrels now and one a dinosaur, up to 40%. With those he kept 215 of 267 the first time through and 89 on the way back. The nurse in the street helps.
- Burter and Jeice are the largest step up for a slow player.
- Vegeta won 4 of 6 fights with the three soldiers and 6 of 6 with Recoome, Gohan 6 of 6 with the guards and with Frieza. In a first run it is about the same, and losing goes on with the story too.

## Choices made for the owner to review
- That it begins with Gohan's homework.
- The strength of the enemies.
- Everything can be won again: the rewards of the side quests, and the title and the prize of the World Tournament.
- People don't notice that Goku is stronger than he should be, and he can be a Super Saiyan long before the story gets there.

## Evidence
VERIFIED in tools/check_second_run.py, straight on from the ending of a full game: the hint, saying no, starting over, what stays and what goes, and the first chapter up to King Yemma. The restart also works from a save that an earlier build made after its ending.
VERIFIED on Linux, in parts joined by saved states: a whole second run to its second ending with no help, first without the scenes of Vegeta and Gohan (start.gba 584a5839) and later with them. Goku came to Raditz at 232 health with stats of 24, to Vegeta at 265 with 27 and to Frieza at 329 with 32. The quests, soldiers and officers on the way were played by the same checks as in a first run. The table of fights is from the build without those scenes.
VERIFIED that both scenes come back in a second run, and that Goku gets his record and his bag back after each, won or lost.
VERIFIED on Linux, from a save at the landing in a second run: the artifacts outside the temple lie there again although Goku took them the first time, he beats the animals beside each in 6 of 6 tries, and in one of three playthroughs, the only one that ran on that far, he brought all three artifacts to the throne (start.gba d0dac9ce).
VERIFIED in the same way as the whole second run that he can start over again after the second ending.
VERIFIED on Linux, in parts joined by saved states, a whole second run with the Old Wise Man, the saplings and all four steps in speed (start.gba 2314b072). Goku came to Frieza at 343 health with stats of 33.
UNVERIFIED how it feels to a person.
