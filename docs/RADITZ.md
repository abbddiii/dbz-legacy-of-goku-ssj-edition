# Raditz chapter
The first chapter, from Roshi's Island to King Yemma. It follows The Legacy of Goku's opening and is built in tools/story.py. OTHERWORLD.md is the chapter after it.

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Under the stars, then Roshi's Island | A few lines say who Goku is and where he goes. On the island he greets his friends. Whoever he greets last among Bulma, Krillin and Gohan feels a strange power. Turtle walks along the beach. | He has greeted all three |
| 2 | Roshi's Island | Raditz lands, knocks Goku down and takes Gohan. Piccolo offers a truce. | He tells Piccolo he is ready |
| 3 | Goku's house | Flying Nimbus drops him at home. Chi-Chi can be told what happened. | Any time |
| 4 | The woods | Six clearings with wild animals. The last one has a save pad. | Any time, up to the fifth |
| 5 | The tree stump | The Old Wise Man lives between the last two clearings. He sends Goku to quiet the forest: to find his cat Neko, bring Sue home, take Cory's flowers to her and get a boy's boat out of the pond. Then he teaches the Solar Flare, and the skull in his house leads on. | All four are done |
| 6 | The crash site | Goku and Piccolo meet Raditz. He asks Goku to join him, as in the original, and then they fight. | Raditz is beaten |
| 7 | The crash site | Goku holds Raditz for Piccolo's Special Beam Cannon and dies with him. | The scene ends |
| 8 | King Yemma's office | Goku wakes with a halo. Kami tells him why he will be needed, and Yemma sends him to Snake Way. His assistants can save the game. | Start of the next chapter |

## Maps and flags
All maps are native, except the stump and the house in it, which are the original's. Retail people and scenes are removed, and save pads kept.
| Place | Map group and number |
|---|---|
| The stars | (0, 3) |
| Island and house | (5, 1) to (5, 3) |
| Goku's house, inside and outside | (2, 1) to (2, 5), and (2, 8) |
| Woods | (2, 9) to (2, 14). The original's animals live here instead of the retail enemies, see tools/creatures.py. |
| Stump and the Old Wise Man's house | (2, 16) and (2, 47) |
| Forest village and one of its huts | (15, 1) and (15, 33) |
| Forest north of the village, optional | (15, 2) to (15, 11) |
| Flower hollow, optional | (1, 13) |
| Crash site | (6, 16) |
| King Yemma's office | (1, 3) |

Three woods exits led further into the retail game. The north one in the third clearing now leads to the forest village of SIDEQUESTS.md, and both in the last clearing lead to the crash site. The fifth clearing leads to the stump, and the last one is reached through the skull, see tools/wise_man.py. The way is open too in saves where Goku has already met Raditz.
Snake Way is open but empty until the next chapter, and nothing there leads into the retail story.
tools/flags.py names the save flags that mark each step.

## Enemies
| Animal | Where | Health | Strength | Experience |
|---|---|---|---|---|
| Snake | Clearings 1, 3 and 4 | 12 | 6 | 30 |
| Squirrel | Clearing 2 | 10 | 5 | 20 |
| Wolf | Clearings 2, 3, 4 and 6 | 14 | 7 | 30 |
| Giant crab | By the capsule in clearing 1, and on the shore behind Goku's house | 30 | 9 | 45 |
| Pterodactyl | Clearing 6 | 28 | 10 | 55 |
| Dinosaur | Far bank of the river, which needs flying | 130 | 12 | 120 |

All of them move and strike like the retail bandits. Goku can leave the crab at home and the dinosaur alone. Raditz takes the spare type 30 and fights like the retail cyborg, type 17, except from afar. There he lines up with Goku, stands still to charge for 45 frames and fires one energy blast, as guides describe him in the original. That leaves time to step aside or hit him. The cyborg fires a thin red laser instead. The numbers are in set_enemies. A level 1 Goku loses about 3 health a blow in the woods and about 15 to Raditz. Beating every animal in the six clearings once gives 500 experience.
A blow can knock Goku through an exit, and everybody he beat is back when he returns. Where Buu's Fury has its bandits, that happened in 50 of 96 varied fights in the fourth clearing, and in 16 of 80 fights after he came back into the first one. With five of them moved it was 13 of 96 and none of 80. So the animals keep away from the exits too. How often they throw him out was not counted again.
Chi-Chi's meal and the Senzu Bean at the crash site fill Goku's health and energy. So does his death, because he used to reach HFIL with only what the fight had left him.

## Choices made for the owner to review
- Dialogue is written fresh and follows the original's beats.
- What quiets the forest was read from the original's own rules, a table of 75 at file 0x5439E0. The four quests are the ones it asks for there. The words are new.
- In the original the stump stands in the village, and its skull leads to a waterfall in the deep forest. Here it stands on the way instead of the waterfall.
- Nine herbs grow along the rim of Raditz's crater, as many as in the original. Its six squirrels there are left out, because they would run into the scenes.
- Goku visits home on the way, because the house already exists here and leads to the woods.
- Piccolo stays out of the fight itself. He says he is charging his attack.
- The Special Beam Cannon crosses the screen from the left, where Piccolo stands out of view. It is drawn by tools/cast.py and sounds like the Kamehameha.
- Raditz has 330 health and strength 16. The aim is a hard fight for a player who quieted the forest, with no extra grinding. Before the Old Wise Man asked for that, Goku came with half the experience, and Raditz had 260 and 13.
- Goku eats a Senzu Bean before the fight, so nobody arrives too hurt to win.
- Save pads restore health and energy too.
- The two assistants in front of King Yemma's desk open the same menu as a save pad, because no pad was near.

## Evidence
VERIFIED the way through the stump in tools/check_story.py and tools/check_sidequests.py. In the first, Goku meets the Old Wise Man, finds the skull closed, walks back for the four quests and returns. In the second he has done them before. VERIFIED in one-off runs: a save past Raditz goes through the skull at once, Goku learns the Solar Flare only once if the old man by the river taught him in an older build, and after the story the Old Wise Man has other words.
VERIFIED Raditz with 330 health and strength 16, in different fights from one saved moment. Goku came with 149 health, stats 16, 7 and 16 and 1010 experience. A quick player won 32 of 32, and in half of them never fell below 105. One who waits a third of a second after each punch won 24 of 24, and in half of them never fell below 77. With the numbers Goku used to have, 130 health and stats 14, 7 and 6, the quick one won 22 of 24 and the slow one 18. That is how a save from the last clearing of an older build may find it.
VERIFIED before the Old Wise Man asked for the quests: the animals of the woods next to the bandits they replaced, in different walks by the scripted player. One squirrel that stood out of his reach has moved since, which brings 20 more experience. He got through all 16 walks with the animals and all 18 with the bandits, came to Raditz with 420 to 480 experience against 386 to 454, and won all 64 and all 72 fights with him. His lowest health on leaving a clearing was 61 against 73. A new Goku beats the crab at home in 8 of 8 fights, and loses up to 18 of 100 health with his points unspent.
VERIFIED in one-off checks that the first chapter does not get harder without the Kamehameha. A player who only punches wins 23 of 24 fights against Raditz, one who also fires the Energy Blast whenever Goku is in line 24, and in a build where he has the Kamehameha from the start, one who fires that instead 12, because Raditz hits him while he gathers it. In four of the woods' six clearings, the Kamehameha left him no healthier than the Energy Blast either.
VERIFIED tools/check_story.py in headless mGBA 0.9.3 on Linux, and with the Windows core. A scripted player goes from New Game to King Yemma through every scene above, by the controls alone, with the stats, health and experience it earns. It fights whoever it can reach in the woods, puts its points into strength and arrives at the crash site at level 3 with 424 experience. It never dodges or uses energy attacks, and wins 8 of 8 fights with Raditz begun at different moments. Captures are local/story-*.png.
VERIFIED in one-off checks: a save made after Raditz leaves loads with Gohan still gone and Piccolo waiting, the front door of Goku's house works both ways, and both changed woods exits lead where they should.
VERIFIED tools/check_story.py also saves with an assistant in King Yemma's office, and that save loads there with the same Goku.
VERIFIED on Linux that the energy blast leaves Raditz about as hard. Goku won 24 of 24 fights here and 23 of 24 in HFIL, the same as before it. Someone who never hits back for a minute, standing still or keeping on the move, loses from 10% less to 11% more health in HFIL than before.
VERIFIED on Linux that Raditz can't stand out of sight at the crater. On its three lowest rows the rim, drawn in front, covered much of a fighter, at the corners nearly all, and he once hit Goku from there with only his hair showing. That ground is closed now. Nothing stopped anyone from walking into the rocks in the middle either, and they hid a fighter completely, so they are solid now. Goku won 40 of 40 fights with both.
UNVERIFIED the feel of the fight, and how its music and sounds seem to a listener.
Known flaw: an enemy that is knocked into a notch in a wall can stay there until Goku moves to another side. The retail walking code does this.
