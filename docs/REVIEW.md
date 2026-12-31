# Story review
The whole game, read as a player would play it and compared with the original, from New Game to THE END. The original's side comes from the text in the owner's ZIP. Difficulty and distances come from the scripted player. Done on 2026-12-30, with things to carry in Goku's bag already in the game.

## Fixed after the review
| Problem | Where | Now |
|---|---|---|
| The game began without a word about who Goku is or why he is there. The original opens with narration. | Roshi's Island | Two lines set the scene. |
| Goku ate a Senzu Bean that nobody had given him. | Crash site | Krillin gives him his last one at the truce. |
| Piccolo knew of two more Saiyans without having heard of them. | Crash site | Raditz says so before he dies. |
| Nobody said that Goku's friends would wish him back until it had happened. | King Yemma's office | Kami says so. |
| Yemma said nobody had ever reached King Kai. King Kai then compared Goku with Yemma. | King Yemma's office | Yemma is the only one who got there before him. |
| Chiaotzu was missing among the fallen. | Wastelands and battlefield | Named with Piccolo, Tien and Yamcha. |
| The story jumped from the battlefield to Goku leaving a hospital. | Battlefield | Krillin sends him there, and says the others fly ahead. |
| Vegeta fought beside Gohan and Krillin without a reason. | Ginyu's valley | Krillin explains the truce. |
| The wish that brings Piccolo back came from nowhere. | Frieza's ship | Gohan says they got to the Dragon Balls while Frieza was busy with Vegeta. |
| Frieza claimed to be a million times stronger. In the show his power is over a million. | Plains | Corrected. |
| No hint of where to go after the temple, after Ginyu and after the ship. The village only said north. | Namek | Goku feels Gohan's power in the north, Gohan names the path in the north-west, Goku names the hole in the throne room's window, and a villager names the corner the path starts in. |
| No place to save between the last clearing and HFIL. Losing to Princess Snake meant fighting Raditz again. | King Yemma's office | Either assistant in front of the desk opens the save menu. |
| Twelve Saibamen between two save pads, with nothing to heal Goku. The scripted player fell in 2 of 24 walks. One of them stood in a pocket behind a rock, where Goku was cornered. | Wastelands | The walk is four maps shorter, with three Saibamen on each side of the army base. |
| Picking up the capsule in the North woods brought back every wolf Goku had beaten there. | Side quest of the lost boy | A beaten wolf stays gone. |
| Gohan didn't turn into an ape, and Vegeta never spoke of Namek's Dragon Balls. | Battlefield | Both happen, as in the original. |
| The story ended in a text box, with half of Goku's friends hidden behind it. Afterwards people still told him to find Gohan, and the Lookout and Pepper Town were out of reach. | Kame House | He comes home to Chi-Chi, the credits run, people know that it is over, and the blue pads take him around. |
| The Great Ape and Frieza hit Goku while they were still talking. | Battlefield and plains | They wait. |
| Vegeta never fired his Gallick Gun. | Battlefield | He does before he changes, and Goku's Kamehameha beats it. |
| The wastelands were four maps of Saibamen without a word about them, or about the friends who fell there. | Wastelands | Two maps are left, and Goku has something to say on both. |
| Nobody said which way leads out of the army base. | Army base | The guard at the gate does. |
| Goku could fire the Kamehameha from the first minute. In the original, King Kai teaches it. | King Kai's planet | He teaches it after the race with Bubbles and Gregory. |
| King Yemma's fruit had no barrier, nobody lifted it, and Goz let Goku go after a joke. | HFIL | The lost spirits, the assistant, the race and the trade belong together, as in the original. |
| Kami never spoke to Goku after his death, as he does in the original. | King Yemma's office | He stands beside Goku, and tells him about the Saiyans and the wish. |
| Kami still stood on the Lookout after Piccolo's death, for a Goku who walked back there. | Kami's Lookout | He is gone until the wish. Mr. Popo says why and sends Goku on. |
| Goku, Krillin and the children said "I will" and "do not", like the Namekians and Vegeta. | Everywhere | They say "I'll" and "don't". Only those who speak stiffly in the show still do. |
| Gohan and Krillin gave the same hints, word for word. | Battlefield, Ginyu's valley, plains | Each has his own. |
| Gohan knew of the armor on a ship he had never entered. | Ginyu's valley | He has it from Vegeta. |
| A room in Goku's house was named after Goten, who isn't born yet, and Pepper Town's cafe after Hercule. The plains and houses of Namek were named after Frieza's ship or the wasteland. | Names of places | Corrected. |
| Some lines were close to the original's own words. | Everywhere | Written anew. |
| One song played in nearly every big fight, and one on every map of Namek. | Everywhere | See MUSIC.md. |

## How hard it is
Measured on Linux on 2026-12-30, before Goku could fly (start.gba 97b28dfe for the Great Ape, and a test build with only his numbers changed for the rest). Two scripted Gokus play from New Game to the end. One does everything on the way. The other only follows the story and skips every fight he can leave out. Both only punch.
- The quick one punches without a pause. He had 48 tries at each boss.
- The slow one waits a third of a second after every punch, which is closer to a person. He had 24 tries.

| Fight | Everything: level, health | Quick | Slow | Only the story: level, health | Quick | Slow |
|---|---|---|---|---|---|---|
| Raditz | 5, 139 | 48 | 24 | 4, 131 | 48 | 24 |
| Nappa | 9, 183 | 48 | 24 | 7, 161 | 48 | 23 |
| Vegeta | 9, 183 | 48 | 23 | 7, 161 | 48 | 18 |
| Great Ape | 9, 183 | 47 | 10 | 8, 174 | 45 | 3 |
| Recoome | 12, 214 | 48 | 24 | 10, 199 | 48 | 23 |
| Burter and Jeice | 12, 214 | 48 | 20 | 10, 199 | 47 | 20 |
| Ginyu | 12, 214 | 48 | 24 | 11, 212 | 48 | 24 |
| Frieza, forms 1 and 2 | 13, 225 | 48 each | 24 each | 12, 226 | 48 each | 24 and 23 |
| Frieza, form 3 | 13, 225 | 48 | 23 | 12, 226 | 48 | 23 |
| Frieza, last form | 14, 235 | 45 | 17 | 12, 226 | 44 | 15 |

- Doing everything gives one or two levels, and helps a slow player most against Vegeta. No boss becomes a walkover through it that isn't one for the other Goku too.
- The Great Ape is the one boss out of line for a slow player. Goku also lost all 32 fights in which he stepped back after each punch, because he then stood in the ape's fire.
- PROPOSED for him, not in the game: strength 22 instead of 26 for his blows, and power 3 instead of 14 for his fire, both in set_enemies() of tools/saiyans.py. Tried in a separate build. The quick Goku then won 48 of 48 in both games, the slow one 18 and 15 of 24, and the one who steps back 48 of 56. The owner decides after playing.
- Burter and Jeice still beat whoever steps back from one into the other: 1 of 32. Weaker blows hardly changed that, so they stay as they are. A save pad is close by.
- Recoome, Ginyu and Frieza's first two forms are the easiest for their place in the story. Recoome falls in five seconds to someone who never stops punching.

What these numbers can't tell: the scripted Goku never dodges, blocks or eats, and uses no energy attack, no Kaio-ken and no Spirit Bomb, so a person has more ways to win. He also always finds his enemy, spends every stat point at once and rests at the save pads, which a person may not. UNVERIFIED with a person.

## Distance between places to save
Save pads are on the island, at Goku's house, in the last clearing, at King Yemma's desk, where Goku lands in HFIL, on one side path there and in the grove, at Kami's Lookout, in the North woods, on both wasteland maps, at the landing on Namek, outside the temple, in Ginyu's valley, on the east island and beside Frieza's ship.
- The temple is the longest stretch: 21 soldiers and three artifacts. Beaten soldiers and placed artifacts stay that way, and every room leads back to the entrance, one step from the pad outside.
- From HFIL to Kami's Lookout there is only the pad in the grove, which the story does not lead to. Nothing on the way after the shore can beat Goku.
- Frieza's four forms are one stretch, as in the original. Each one beaten fills Goku's health.

## Still different from the original
| In the original | Here |
|---|---|
| Korin gives Goku Senzu Beans on his way through. | Korin waits on the Lookout, and gives one bean at a time. |
| Soldiers keep Goku out of the army base until the aliens come. | The base stands open, right before the battlefield, see SAIYANS.md. |

UNVERIFIED how the pace feels to a person, and whether the hints are enough for someone who doesn't know the story.
