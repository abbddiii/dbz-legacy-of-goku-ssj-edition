# Namek chapter
The chapter after SAIYANS.md, from Goku's trip to the fight with Frieza and the end of the story. It follows The Legacy of Goku and is built in tools/namek.py. The original's beats come from the text in the owner's ZIP.

## Plan
| Part | Original maps | What happens | State |
|---|---|---|---|
| 1. The trip and the ruined village | 24 to 28 | Dr. Brief's ship, King Kai's news, the elder's plea and the way to the temple. | Built |
| 2. The temple | 29 | Three artifacts go back on their pedestals. | Built |
| 3. The Ginyu Squad | 30 | Recoome, Burter, Jeice and Ginyu, with Krillin, Gohan and Vegeta. | Built in tools/ginyu.py |
| 4. Frieza's ship | 31 to 39 | Saiyan armor, the healing chamber and the news of Vegeta. | Built in tools/ship.py |
| 5. Frieza | 40, 41 | All of Frieza's forms, and the Super Saiyan. | Built in tools/frieza.py |

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Capsule Corporation's lab | Dr. Brief tells Goku that Bulma, Krillin and Gohan left for Namek. His computer lists everyone Goku scanned. | He asks to take off |
| 2 | The ship | King Kai trains Goku's friends, and warns of Frieza. | The talk ends |
| 3 | Landing and ruined village | Frieza's soldiers patrol among the houses. A save pad is next to the ship's landing place. | Any time |
| 4 | Three houses | The elder asks Goku to put three artifacts back. Two children hide in the others. | Any time |
| 5 | Outside the temple | More soldiers, and a second save pad. | Any time |
| 6 | The temple | A maze of rooms joined by warp pads, with 21 looters. Three of them carry the red, green and blue artifacts. A keeper at the entrance tells which warp pads lead to the next one, and then to the throne. | All three are on their pedestals around the throne |
| 7 | The north hall | The temple shakes, and Goku stands in the hall that leads north. | Any time |
| 8 | The valley | Goku finds Gohan, Krillin and Vegeta worn out by the Ginyu Squad, and shares his Senzu Beans. A save pad is on the east side. | Any time |
| 9 | The valley's bridge | Recoome blocks it, and fights Goku. | Recoome is beaten |
| 10 | The cliffs | Burter and Jeice fight together. | Both are beaten |
| 11 | The middle of the valley | Captain Ginyu has been practicing a pose all along. Now he fights. | Ginyu is beaten |
| 12 | The valley | The others go ahead to Frieza's ship, and the northwest corner leads to the islands. | The talk ends |
| 13 | The islands | Goku flies from shore to shore, past an outpost of Frieza's. A save pad is on the east island. | Any time |
| 14 | The crater | Frieza's ship, guarded by a soldier and three officers, with a save pad. Goku can fight the officers or leave them, and flies in through the hatch on top. | Any time |
| 15 | Frieza's ship | Gohan, Krillin and Vegeta wait in the corridor. The armory has a vest, and the throne room a hole that leads back out. | He rests in the rejuvenation chamber, which works once |
| 16 | Frieza's ship | Vegeta is dead. King Kai tells of the wish and warns that Namek is falling apart. | Any time. The way to Frieza opens at the front of the ship |
| 17 | The plains | Frieza fights in three forms, one after the other. Goku's health is full again after each. Krillin and Gohan watch. | The third form is beaten |
| 18 | The plains | Frieza shows his last form and kills Krillin. | The talk ends |
| 19 | The dying plains | Goku becomes a Super Saiyan, sends Gohan away and fights Frieza for the last time. | Frieza is beaten |
| 20 | The dying plains | King Kai tells of Earth's Dragon Balls, and Goku runs for the Ginyu Squad's pods. | The talk ends |
| 21 | Kame House | A year later, everybody is alive and Goku comes back to his friends. | The talk ends |
| 22 | Goku's house | Chi-Chi scolds him and welcomes him home. THE END, and Buu's Fury's credits. A or B ends them. | The credits end |
| 23 | Earth | Goku can now turn into a Super Saiyan, and the blue flight pads take him to his friends. See below. | Any time |

After the end, the blue pads on Roshi's Island, by the bridge at Goku's house and on the Lookout ask where to fly: Kame House, home, Kami's Lookout or Capsule Corporation. Dr. Brief offers the same. Namekians are his guests, and Mr. Popo can still send Goku to Pepper Town, so its quests can be finished. Whoever spoke of looking for Gohan or of the fights ahead says something else now. This is built in tools/homecoming.py.

## Maps and flags
| Place | Map group and number |
|---|---|
| Lab and ship | (4, 31) and (4, 25), native, with their exits closed |
| Landing, number 24 in the original | (21, 2) |
| Elder's house, roofless house and broken house, 25 to 27 | (21, 3), (21, 5) and (21, 7) |
| Outside the temple, 28 | (21, 8) |
| The temple, 29 | (21, 9) |
| The Ginyu Squad's valley, 30 | (21, 10) |
| Islands, 31, and the crater, 34 | (21, 12) and (21, 13) |
| Barracks, outpost and empty house, 32, 33 and 35 | (21, 21), (21, 19) and (20, 8) |
| Corridor, chamber, throne room and armory, 36 to 39 | (21, 15) to (21, 18) |
| The plains, 40, and the dying plains, 41 | (21, 23) and (21, 25) |

Namek takes the place of the maps inside a monster, which this story does not use. Rows with moving parts, such as (21, 1), (21, 4) and (21, 6), show those parts on the new map, so they are left out. 
Story flags 400 to 410 and 419 are used, named in tools/namek.py. 419 goes up when the temple opens its north hall. Flags 230 to 250 remember each beaten looter, because every warp pad loads the map again. The islands and the ship use 430 to 434, and 444 when Goku is ready for Frieza, named in tools/ship.py. The Ginyu Squad uses 251 to 258 and 260, named in tools/ginyu.py, and Frieza 261 to 266 and 273 to 275, named in tools/frieza.py. The ending uses 268, 271 and 272, named in tools/homecoming.py. 267 is HOME_AGAIN in tools/sidequests.py, which gives the people on Earth new things to say.
Enemy types 92 to 94 are the three looks of Frieza's soldiers. They fight like the retail cyborg. Types 97, 98, 99 and 101 are Recoome, Burter, Jeice and Ginyu. Jeice fights like the gunmen of the woods and the others like the cyborg, but each has energy blasts of his own from tools/moves.py. Recoome charges for a second and fires four in a row. Burter fires one with hardly a pause. Jeice fires from middle distance instead of walking up. Ginyu fires three and lines up with Goku again before each. Types 102 to 105 are Frieza's forms, which fight like the cyborg too. Types 87, 95 and 113 are the officers at the ship, who line up with Goku and fire one, two and three blasts. Their flags are 279 to 284, named in tools/ship.py.

## Flying
In the original Goku can fly over Namek's water and cliffs. Its maps have a flying grid for that, `air` in tools/log1.py, and he follows it here too. It is one open area over nearly the whole map, with a few walls: the pillar in the valley can only be reached from the south, and the cliffs outside the temple only be crossed in certain places. tools/heights.py says where he can fly:

| Map | Fly? | Why |
|---|---|---|
| Outside the temple | Yes | The ridge in the north and the plateau in the north-east have no exits, and no soldier bars the short way to the door. |
| Valley | After the Ginyu Squad | Before, he would fly past their fights, and two quick blocks take off by accident. |
| Islands | Yes, in two parts | He can't fly from the west to the east, or he would pass every soldier in the air. The second shore scene still carries him over. |
| Landing | No | Nothing is out of reach on foot, and he would pass every soldier. |
| Crater | No | He would fly past the officers, straight to the hatch. |
| Temple, houses, ship and both plains | No | Doors, artifacts and fights with bosses. |

No flight reaches a shore where a scene carries Goku over, a door, or the corner that leads from the valley to the islands. He has to land and walk there. The lake by Goku's house explains how to fly. In an older save past it, the first map where he can fly does.

What only flying leads to: Senzu Beans on the plateau outside the temple and on a pillar in the valley, herbs on the ridge outside the temple and on an island south of the middle one, a big healing herb on an island in the south-east, and a boy on one in the north-west, see SIDEQUESTS.md. The beans are where the original has them. Flags 286 to 292 remember what he found. A trip there and back costs 12 to 40 of the 73 to 81 points of energy he has by then. A Goku who lands on an island without any has to wait, because one point comes back every ten seconds.

UNVERIFIED which of the original's items are its flight charges. Kinds 0x20 and 0x21 lie on spots that suit them, such as the shores: (784, 432), (936, 376) and (824, 56) outside the temple, (216, 272), (480, 328), (856, 120) and (912, 560) in the valley, (160, 336), (296, 24), (392, 416), (576, 600) and more on the islands, and (664, 32), (136, 32) and (16, 48) in the crater.

## Choices made for the owner to review
- The boy on the far island is not in the original. The original has only items there.
- Namek uses the original's own maps, because Buu's Fury has no Namek. Grass and sky use the closest colors in its palette.
- The original opens with Goku in the hospital. Dr. Brief mentions it instead.
- The original has no save pads. One from Buu's Fury is drawn beside the landing place.
- Frieza's soldiers stand where the original has them. They are weak for their level, because they follow Goku across the whole map and shoot.
- The temple and its warp pads are the original's. Its map has more different tiles than fit, so the rarest ones look like their most similar neighbors.
- Soldiers looting the temple carry the artifacts, and they stay beaten.
- The artifacts are new drawings, round jewels in a gold ring.
- The elder dies in his sleep once the artifacts are back, as in the original.
- The eight wall tablets in the temple keep the original's sayings in new words.
- In the original, Goku flies between the islands by himself. Here he flies as soon as he reaches a shore that has another one close by.
- Four guard Frieza's ship instead of ten, because they all come running at once: a soldier, a squad leader, a war general and the commander, one of each of the original's ranks. The officers say something as they fall, as in the original, stay beaten and bring 250, 300 and 400 experience. All four are gone when Goku leaves to face Frieza, because they kept pushing him off the spot he flies from.
- Goku flies forward over the water as soon as he reaches a shore. To fly back, face up at the shore and press A. When that was automatic too, fights beside the shore kept sending him back.
- The villages, the temple, the valley and the places where Frieza is near each have their own song, and so do the fights. See MUSIC.md.
- From the original, Goku remarks on three sealed houses in the village, the hole in another one, and Frieza's chair. A soldier outside the temple is too lazy to fight, and talks about the Ginyu Squad. He is gone after the temple.
- The vest from the armory fills Goku's health and gives 2 stat points. What it does in the original wasn't looked up.
- The original has nobody who explains the temple's warp pads. Without the keeper a player has 34 pads to try.
- The gardener's saplings are a side quest, as in the original. See SIDEQUESTS.md.
- In the original the squad can be fought in any order. Here Recoome blocks the bridge to the cliffs, and Ginyu waits for the other three.
- Burter and Jeice fight side by side, as in the show. The original has them apart.
- Ginyu does not swap bodies with Goku, as in the original game. The original has no Guldo either.
- The squad stays where it fell. Vegeta complains about that instead of finishing them off.
- Frieza's first three forms were easier than Ginyu, so they have more health and hit harder now, each form more than the one before. The last form is unchanged and stays the hardest.
- On the plains, nobody can be knocked behind the hills, where the picture hid both fighters.
- Frieza's forms each fill Goku's health when they are beaten, because the original has no save pad there either. Losing means starting again from the pad beside the ship.
- Krillin dies on the plains, and the Dragon Balls bring him back, as in the original.
- The Super Saiyan has no time limit in the last fight. Goku can use energy attacks as well, and hits much harder.
- Afterwards the Super Saiyan is a skill, as in Buu's Fury: choose it with L and hold B. It is separate from the Kaio-ken in OTHERWORLD.md. It uses up its own energy.
- The original ends with a few lines of text. Here they lead into scenes at Kame House and at home, and the game goes on after them.
- The credits are the ones of Buu's Fury, unchanged, because they name the people whose engine, art and music this is. There they can't be ended early after the story.
- Flying from the blue pads is a choice from a list. In Buu's Fury they open a map to fly over, which leads into its own story.
- Enemies go on fighting between two texts, and Frieza's last form could take most of Goku's health before the fight. Now he and the two forms before him only talk first, and the map loads again for the fight.
- On the dying plains nobody can walk behind the two columns of lava, where the picture hid both fighters.
- Dialogue is written fresh.

## Evidence
VERIFIED tools/check_frieza.py on the same emulator, going on from the ship with the same Goku, with 215 health and 22 in each stat. He wins 6 of 6 fights with each of the first three forms and 11 of 12 with the last, where he is a Super Saiyan, gets home as himself, turns into a Super Saiyan with L and B, and flies between all four places. His health does not change while Frieza talks. Captures are local/frieza-*.png.
VERIFIED by eye that the credits run to their end in a little over two minutes and that Goku is at home afterwards.
VERIFIED tools/check_ginyu.py in headless mGBA 0.9.3 on Linux. Goku goes on from the temple in the same playthrough, rests at the save pad before each fight, can walk on after it, and leaves the valley with 7414 experience. Captures are local/ginyu-*.png.
VERIFIED the squad's fights from many starting moments, none of which froze. With their energy blasts Goku won 40 of 40 fights against Recoome and against Ginyu, and 39 of 40 against Burter and Jeice together. Before them it was the same. Burter's strength went from 15 to 16 and Jeice's from 13 to 16, because the pair got easier once Jeice kept his distance. tools/check_ginyu.py also stands still until each of the four hits Goku from afar.
VERIFIED that solid ground stops an energy blast. With the cells around Goku closed in the game's own collision grid for shots, none of the blasts of the squad, Raditz, Nappa or Vegeta reached him, against 13 to 51 for each fight with the grid untouched. Bosses still fire at a wall, because the engine's conditions for a plan only measure distance. Water and drops stop walkers but not shots.
VERIFIED tools/check_namek.py in headless mGBA 0.9.3 on Linux. A scripted player starts a new game and plays all chapters by the controls alone, to the end of the temple. Goku leaves Earth at 181 health, reaches the temple in 4 of 4 walks past the soldiers with 89 to 137 left, and ends the temple with 146 of 191. In each walk he takes the soldiers on at a different distance, because they stand still until he comes near. Captures are local/namek-*.png.
VERIFIED in one-off checks that fought each of Frieza's forms and Ginyu 48 times, each fight begun differently, with the Goku who played the whole story. In a middling fight his health falls to 144, 128, 108 and 56 of 209 against forms 1 to 4, and he wins 48, 48, 48 and 41. Against Ginyu it falls to 96 of 188, and he wins 48. He starts each fight a few blows short of full health, because the enemy comes at him at once. Gathering the Kaio-ken right in front of the first three forms costs more than it brings: 107, 73 and 81, with 48, 46 and 45 wins.
VERIFIED tools/check_heights.py, which the checks of Namek call: Goku flies to all six finds by the controls, takes each once, brings the boy home, and flies back from the ridge, the plateau and the pillar. He can't take off in the valley before the squad is beaten, and is stopped on the way from the western islands to the east. Each part is undone afterwards. Captures are local/heights-*.png, and the drawings were looked at in the game.
VERIFIED in one-off checks: the ways out taken in the air lead to the next map with Goku on his feet, the shore scenes leave a flying Goku alone and still carry a walking one, and a save from before flying gets the explanation on each of the three maps.
VERIFIED in one-off checks: all three houses both ways, the way between the landing and the temple both ways, and the save pad, which fills Goku's health.
VERIFIED by tracing the temple's walls and its 34 warp pads: every looter, tablet and pedestal can be reached, and every room a pad leads to has a way back out.
VERIFIED tools/check_ship.py on the same emulator, going on from the valley with the same Goku. He reaches the ship in 4 of 4 walks and gets in in 4 of 4, visits all four rooms, rests and hears the news. Before that he beats each officer in 8 of 8 fights, starting from the save pad and fighting whoever else comes, and then goes on as if he had left them alone. His next fights with Frieza are not made easier by it. Captures are local/ship-*.png.
UNVERIFIED two strips at the top corners outside the temple, which Goku can't reach on foot, the soldiers' energy attacks up close, and how much a player enjoys the walk.
