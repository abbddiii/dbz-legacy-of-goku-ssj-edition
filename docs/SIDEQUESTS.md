# Side quests
Optional content of The Legacy of Goku, compared with this build. The list comes from the text in the owner's ZIP and from published walkthroughs. Dialogue here is written fresh. Built in tools/sidequests.py, which the chapters call for their own places.

Rewards are stat points, because experience on the original's scale would skip levels here. The woods and the island give 6 in all, two levels' worth, the lake at home 2, the forest village and the river 9, the Other World and Pepper Town 7, and the army base 1. tools/flags.py has their save flags. The ones that begin with ASKED_FOR put a quest in the journal.

## In the build
| Quest | Where | What happens | Reward |
|---|---|---|---|
| Roshi's lost magazines | Roshi's Island | Three magazines: on the east beach, behind Kame House to the west, and upstairs by the bed. Bring them all to Roshi, before Goku leaves the island. | 2 points |
| Tien and Chiaotzu | First clearing of the woods | They offer help and a warm-up. | 1 point |
| The lost cat | Third and fifth clearing | An old man misses Neko, who sits south of the ledges. He can be found before or after meeting the man. | 2 points |
| Yamcha and Puar | Last clearing, by the save pad | Yamcha shows Goku a trick. | 1 point |
| The big fish | The lake by Goku's house | A huge fish swims east of the bridge. The game explains flying there, on the way to the woods. Goku catches it from the air, as soon as he is above it, and Chi-Chi cooks it. | 2 points |
| Healing herb | Fifth clearing, by the way out | One herb fills health and energy. The scripted player arrives here with as little as a fifth of his health. | Health |
| Sue who is lost | Forest village, north of the third clearing | Her father waits by the hut Goku can enter. She is on the cliffs north of the village, kept there by three wolves. Once they are beaten, she follows Goku home on foot, as in the original, see tools/follow.py. She doesn't leave the village with him. | 2 points |
| Cory's flowers | Forest village | Cory wants to give Sue something once she is home. The flowers grow in a hollow that only Nimbus reaches. | 1 point |
| The toy boat | Pond north-west of the village | Cory's little brother stands on the shore. His boat drifts out of his reach, and Goku floats over the water for it. | 1 point |
| The stepping stones | River north of the village, reached past the pond or the cliffs | A bridge broke behind an old man who hates water and flying. Three flat stones lie in the clearings around, with two wolves near each. Once Goku has them all, he throws them into the gap and the old man walks over. As thanks, he teaches Goku the Solar Flare, as in the original. In a save from before he taught it, Goku only has to talk to him. | 1 point and the Solar Flare |
| The stolen egg | East of the river | A mother pterodactyl cries by her empty nest. Another one further east has her egg and fights for it. Goku takes it back to her. | 2 points |
| The far bank | North of the river | Goku can fly over, see TOOLING.md. A herb grows there, and further east lies the rock his grandfather had him push as a boy. | One herb, 2 points |
| The village itself | Forest village | Sue's mother has chocolate cake for Goku, as often as he asks. The brothers' mother stands outside another hut. There is a save pad. | Health |
| Princess Snake | Snake Way, halfway along | She asks Goku to dance. If he says yes, she tries to eat him and he fights her. He can also walk past. | 1 point |
| The lost spirits | HFIL, the dead end above the landing | An attendant lost three spirits, one on each side path. Each one follows Goku back to the attendant, and refuses while another does, as in the original. Zombies return each time Goku comes to a path alone, but stay away while a spirit is with him. That is this build's choice. The middle path has a save pad. | 2 points, and part of the story, see OTHERWORLD.md |
| Korin and Mr. Popo | Kami's Lookout | Korin feeds Goku a Senzu Bean as often as he asks, and gives him one to carry if he has none. Mr. Popo tells of the robbers in Pepper Town. Once Piccolo is dead, Kami is gone, and Mr. Popo sends Goku to the North woods if he comes back. After the story he can send Goku there. | Health, one bean |
| The bank robbers | Pepper Town, the street south of the road to the wastelands | Three robbers keep the police away from the bank. An officer on the road tells of them. Four townspeople and a second officer have something to say before and after, and then Goku can look into the bank. After the story Mr. Popo can send Goku back here, see NAMEK.md. | 2 points |
| The boy on the ledge | Pepper Town and the North woods | His mother asks Goku to look for him. Wolves chased him up the rocks in the north-west of the woods. Goku can also find him first, on his way through. | 2 points |
| The saplings | Namek, around the ruined village and outside the temple | The gardener asks for baby trees that Frieza's soldiers tore out. There are four, two on each map. Goku plants each one where it lies, before or after meeting him. Works until the fight with Frieza. | 2 points |
| The boy who flew away | Namek, the empty house and an island in the north-west | A boy fled from Frieza's soldiers and is too tired to fly back. Goku carries him home, where his brother hid under the floor. Goku has to fly there, see NAMEK.md. | 2 points |
| Herbs to carry | Behind Goku's house, over the river north of the forest village, by the lake in HFIL, and on Namek by the ruined village, in the valley, on the ridge outside the temple and on one of the islands | Each herb goes in the bag and gives back a quarter of Goku's health when he eats it, as in the original. Roshi gives one for his magazines, and the old man with the cat gives two. The bigger herbs in the woods and the wastelands are still eaten on the spot and heal him fully. | Up to ten herbs |
| Goku's house | East District 439, before the woods | Buu's Fury's five rooms. Goku has something to say about the telephone, a picture of his grandfather, Gohan's painting, bed and books, and his wedding picture, and something else after the story. The meal on the kitchen table heals him. In tools/house.py. | Health |
| Capsules to trade | First clearing of the woods, Pepper Town and the North woods | Three Dyna-Caps lie on the ground. The inventor in the workshop behind Pepper Town's TV shop trades a Senzu Bean for each. | One bean each |
| Training weights | Army base, behind the barracks | They lie in the grass between the last hut and the fence. | 1 point |
| Goz's race and King Yemma's fruit | HFIL | Part of the story, see OTHERWORLD.md. | None |
| Bubbles and Gregory | King Kai's planet | Part of the story, see OTHERWORLD.md. | 10 points |

The North woods and Pepper Town are in tools/north_road.py, see SAIYANS.md for the way through them.

## Still missing
| In the original | Where | Notes |
|---|---|---|
| Flying | Most outdoor maps | So far the player can fly Goku only at home, over the river in the forest and on three maps of Namek. |

## Choices made for the owner to review
- The original counts four saplings too. Where they lie there is not known, so the places are this build's. The torn-out tree and the planted one are new drawings after the round trees on Namek's maps.
- Pepper Town is two streets of Buu's Fury's Hercule City, renamed. tools/signs.py paints new signs, and takes down the poster and the statues of Hercule. The original's own town map is not used, but its bank and its workshop are, because Buu's Fury has neither.
- The robbers' art fires a gun, but they fight up close like the bandits of the woods. With the gunmen's behavior they kept away from Goku in the open street and the fight dragged on.
- The Z-Mart stays shut.
- The forest village is Buu's Fury's own village with the forest around it, cleared of its retail people and enemies. The original's village looks different: its pond, Sue and both houses are on one map. The forest goes on in Buu's Fury, but here Goku turns back past the egg thief and beyond the river. The blue flight pad in the village works once the story is over, as the others do.
- In the original Goku carries the flowers and the boat in his bag. Here nothing goes into the bag, and Nimbus takes him to the flowers. The stepping stones and the egg are not shown there either.
- Which art belongs to which villager was judged by eye.
- Senzu Beans are used from the Inventory page, as in Buu's Fury. The original's townsman wants capsules too, but what he gave for them is not known here, so the bean is this build's choice.

- In the original R takes off, and Goku has charges that run down as he moves, 5 of 6 in 40 frames. Here R blocks, so two quick taps take off, and flying uses the energy bar, which the screen already shows. Every flight starts with a full bar, and landing gives him back what he had before, so nobody has to wait on an island for energy.

## Evidence
VERIFIED flying in tools/check_sidequests.py: Goku crosses the river and comes back, stays up when the player tries to land on water, returns to where he took off when the energy runs out, and can take off again with none. VERIFIED in one-off runs on the two river maps: wolves put there for the test took 27 health from a Goku who stood still for ten seconds, and none from one in the air. The menu and the map open and close while he flies. In 2440 random steps, 649 of them in the air, he never ended up standing where he can't walk. In 240 random blocks between blows he took off by accident 4 times, which is one reason to keep flying away from bosses. VERIFIED the big fish in the same check. In one-off runs at home Goku never got stuck in 1910 random steps, 645 of them in the air, and a game saved while he hovered over the pad loads with him standing there. In a test build where he could fly on the cliffs, Sue followed him through the air. Everything Goku can land on at home can also be reached on foot.
VERIFIED the saplings in tools/check_namek.py. The scripted player fights his way to all four, the gardener isn't satisfied with three, the journal shows the quest and then counts it as done, and the 2 points arrive. A planted tree still stands after the map loads again.
VERIFIED tools/check_sidequests.py in headless mGBA 0.9.3 on Linux. A scripted player finishes every quest on the island and in the woods in one new game, with no help to his stats, and beats Raditz in 8 of 8 fights. It passed on Windows too before the forest village was added. Captures are local/sidequests-*.png.
VERIFIED the forest village in the same check. The scripted player comes from the third clearing with 248 experience, does its quests, wins the egg back in 4 of 4 fights, helps the old man, stops a wolf with the Solar Flare, eats the cake, rests on the save pad and walks back.
VERIFIED with all 13 early points, stats 15, 13, 15, in 12 different fights against Raditz for each health Goku arrives with. He won 12 with 141 of 141, 10 with 70 and 6 with 42. In them his lowest health was 45 to 113 from full health and 3 to 51 from half.
VERIFIED two wolves prowl near each stepping stone, in the same check. They come back when Goku does, so each gives 10 experience instead of a bandit's 30. Before, eight clearings north of the village had nobody to meet or fight.
VERIFIED in the same check that Goku can eat at home, that Sue follows him from the cliffs to her father, and that she turns back at the way out of the village. VERIFIED by eye that the texts in the house fit their boxes and that he can reach all seven things to look at.
VERIFIED the egg thief is no wall. In 12 different fights a new Goku with 100 health won all, and his lowest health was 61 to 89.
VERIFIED by eye that the village, the hut, the people, the flowers and the boat draw correctly. In a one-off run of random input from eighteen places on these maps, twice each, Goku never got stuck, and he can walk between all open spots of the outdoor maps, and flies to the far bank of the river. A game saved on the village's pad loads there again.
VERIFIED tools/check_otherworld.py and tools/check_north_road.py, same emulator. Korin gives one bean at a time, a bean eaten from the bag fills Goku's health, and the inventor trades two capsules for two beans. tools/check_sidequests.py picks up the third capsule, and tools/check_start.py saves and loads a bag with beans in it. Princess Snake falls in 4 of 4 fights, the bank robbers are beaten, the boy gets home, the spirits follow Goku back over up to three maps, one at a time, and Korin fills Goku's health. Each quest there is played and then undone, so the chapter itself is still checked without its rewards.
VERIFIED in one-off runs with the lost spirits: a spirit stays behind when another follows, a game saved on the pad goes on with the spirit at Goku's side, and saves from builds where the spirits floated back by themselves still finish the quest, whether none, one or all of them had gone.
VERIFIED before the forest village was added: the 6 early points do not make Raditz easy. With them Goku came to him with 129 health and stats 14, 7, 12, and won 7 of 8 fights. In a playthrough without them he had 119 health and stats 11, 7, 6, and won 8 of 8. The level caps strength, so most of the points went to power, which blows do not use. In the fights he won, his lowest health was 71 to 100 with them and 30 to 99 without.
VERIFIED by eye that the magazines, Neko, the herb and the new people draw correctly before Goku reaches them.
VERIFIED the bank robbers in one-off fights begun at four moments. Goku came from the Lookout with 140 health, won all four and kept 42 to 55.
VERIFIED the herb helps a weak Goku, in one-off runs of the last clearing begun at six moments. Coming from the fifth clearing with 25 health he won every time, but fell to 13 to 25. With the herb he never fell below 105.
VERIFIED a bean can be eaten in the middle of a fight.
VERIFIED herbs in tools/check_sidequests.py: Goku picks the one behind his house, gets the others from Roshi and the old man, and eating one with 20 health gives a quarter of his most. In one-off checks it never took him above his most, and he could take each of the five where it grows.
VERIFIED how much four beans help the scripted player, who ate one whenever he fell below 50 health and punched only from the side. Up to 120 different tries each, all from one saved moment per fight, won without and with beans: Nappa 106 and 120 of 120, Vegeta 98 and 120 of 120, the Great Ape 87 and 104 of 120, Recoome 118 and 120 of 120, Burter with Jeice 118 of 120 and 117 of 119, Ginyu 72 of 72 and 120 of 120. Another moment can give other numbers.
UNVERIFIED how much beans help against Frieza.
UNVERIFIED how the points change the balance for a player who spends them on endurance or fights with energy attacks, the last fights of the Saiyan chapter with all 13 points.
