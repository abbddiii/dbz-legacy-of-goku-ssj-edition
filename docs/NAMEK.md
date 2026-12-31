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
| 5 | Outside the temple | More soldiers, and a second save pad. The red artifact lies at the west end of the ridge, beside a pterodactyl, and the green one on the plateau in the north-east, behind a dinosaur. Only flying leads there. | Any time |
| 6 | The temple | A maze of rooms joined by warp pads, with 21 looters. One of them carries the blue artifact. A keeper at the entrance tells where each artifact is, and then which warp pads lead to the throne. | All three are on their pedestals around the throne |
| 7 | The north hall | The temple shakes, and Goku stands in the hall that leads north. | Any time |
| 8 | The valley, a little earlier | The player is Vegeta. He fights three of Frieza's soldiers and then Recoome, who beats him in the end either way. | Vegeta falls, whether he won or lost |
| 9 | The valley | Goku finds Gohan, Krillin and Vegeta worn out by the Ginyu Squad, and shares his Senzu Beans. A save pad is on the east side. | Any time |
| 10 | The valley's bridge | Recoome blocks it, and fights Goku. | Recoome is beaten |
| 11 | The cliffs | Burter and Jeice fight together. | Both are beaten |
| 12 | The middle of the valley | Captain Ginyu has been practicing a pose all along. Now he fights. | Ginyu is beaten |
| 13 | The valley | The others go ahead to Frieza's ship, and the northwest corner leads to the islands. | The talk ends |
| 14 | The islands | Goku flies from shore to shore, past an outpost of Frieza's. A save pad is on the east island. | Any time |
| 15 | The crater | Frieza's ship, guarded by three soldiers and seven officers. A save pad is at the way in, where none of them notices Goku. Goku can fight the officers or leave them, and flies in through the hatch on top. | Any time |
| 16 | Frieza's ship | Gohan, Krillin and Vegeta wait in the corridor. The armory has a vest, and the throne room a hole that leads back out. | He rests in the rejuvenation chamber, which works once |
| 17 | Outside Frieza's ship, while Goku heals | The player is Gohan. Vegeta is down, Krillin runs to make the wish, and Gohan holds off two guards and then Frieza, who beats him in the end either way. The dragon draws Frieza away. | Gohan falls, whether he won or lost |
| 18 | Frieza's ship | Vegeta is dead. King Kai tells of the wish and warns that Namek is falling apart. | Any time. The way to Frieza opens at the front of the ship |
| 19 | The plains | Frieza fights in three forms, one after the other. Goku's health is full again after each. Krillin and Gohan watch. | The third form is beaten |
| 20 | The plains | Frieza shows his last form and kills Krillin. | The talk ends |
| 21 | The dying plains | Goku becomes a Super Saiyan, sends Gohan away and fights Frieza for the last time. | Frieza is beaten |
| 22 | The dying plains | King Kai tells of Earth's Dragon Balls, and Goku runs for the Ginyu Squad's pods. | The talk ends |
| 23 | Kame House | A year later, everybody is alive and Goku comes back to his friends. | The talk ends |
| 24 | Goku's house | Chi-Chi scolds him and welcomes him home. THE END, and Buu's Fury's credits. A or B ends them. | The credits end |
| 25 | Earth | Goku can now turn into a Super Saiyan, and the blue flight pads take him to his friends. See below. | Any time |

After the end, Goku can fly over the whole Earth on Buu's Fury's own map of it, see tools/earth.py. The blue pads on Roshi's Island, by the bridge at Goku's house, on the Lookout, in the forest village, in Pepper Town and in the wastelands take off, and he can land on each of them. He can also land at Capsule Corporation, where Dr. Brief opens the roof for him to leave, and on the island of the World Tournament once he has won it. Namekians are Dr. Brief's guests, and Mr. Popo can still send Goku to Pepper Town. Whoever spoke of looking for Gohan or of the fights ahead says something else now. This is built in tools/homecoming.py.

## Maps and flags
| Place | Map group and number |
|---|---|
| Lab and ship | (4, 31) and (4, 25), native, with their exits closed |
| Landing, number 24 in the original | (21, 2) |
| Elder's house, roofless house and broken house, 25 to 27 | (21, 3), (21, 5) and (21, 7) |
| Outside the temple, 28 | (21, 8) |
| The temple, 29 | (21, 9) |
| The Ginyu Squad's valley, 30 | (21, 10) |
| The same valley while the player is Vegeta | (21, 11), without exits or a save pad |
| The crater while the player is Gohan | (21, 14), the same |
| Islands, 31, and the crater, 34 | (21, 12) and (21, 13) |
| Barracks, outpost and empty house, 32, 33 and 35 | (21, 21), (21, 19) and (20, 8) |
| Corridor, chamber, throne room and armory, 36 to 39 | (21, 15) to (21, 18) |
| The plains, 40, and the dying plains, 41 | (21, 23) and (21, 25) |

Namek takes the place of the maps inside a monster, which this story does not use. Rows with moving parts, such as (21, 1), (21, 4) and (21, 6), show those parts on the new map, so they are left out. 
tools/flags.py names the save flags that mark each step. Each looter in the temple has one, because every warp pad loads the map again. HOME_AGAIN goes up with the wish, and gives the people on Earth new things to say.
Enemy types 92 to 94 are the three looks of Frieza's soldiers. They fight like the retail cyborg. Types 97, 98, 99 and 101 are Recoome, Burter, Jeice and Ginyu. Jeice fights like the retail gunmen and the others like the cyborg, but each has energy blasts of his own from tools/moves.py. Recoome charges for a second and fires four in a row. Burter fires one with hardly a pause. Jeice fires from middle distance instead of walking up. Ginyu fires three and lines up with Goku again before each. Types 102 to 105 are Frieza's forms, which fight like the cyborg too. Types 87, 95 and 113 are the officers at the ship, who line up with Goku and fire one, two and three blasts.

## Playing as Vegeta and Gohan
tools/vegeta.py builds scene 8 and tools/gohan.py scene 17, both with tools/party.py. Buu's Fury keeps a level, health, energy, stats and skills for each of its characters, so they use their own and Goku's stay as they are. ENGINE.md has the commands. Vegeta is level 14 with 170 health, and has the Energy Blast and the Gallick Gun, which is the Final Flash of Buu's Fury in violet. Gohan is level 14 with 140 health, and has the Energy Blast and the Masenko, which is the Masenkoha of Buu's Fury unchanged but for its name.
- The bag is the one thing the characters share. Goku's is put away while the player is someone else, and comes back with him.
- There is no save pad and no exit, so nobody can save as Vegeta or Gohan or take them elsewhere. Switching the game off means going on from Goku's last save.
- When either loses, the story goes on, because Recoome and Frieza beat them anyway. Only a few lines differ.
- A save from an older build that is already past a scene skips it.

## Flying
In the original Goku can fly over Namek's water and cliffs. Its maps have a flying grid for that, `air` in tools/log1.py, and he follows it here too. It is one open area over nearly the whole map, with a few walls: the pillar in the valley can only be reached from the south, and the cliffs outside the temple only be crossed in certain places. tools/heights.py says where he can fly:

| Map | Fly? | Why |
|---|---|---|
| Village | Once the elder has asked for help | Before, he would pass every soldier on the way to him. |
| Outside the temple | Yes | The ridge in the north and the plateau in the north-east have no exits, and no soldier bars the short way to the door. |
| Valley | After the Ginyu Squad | Before, he would fly past their fights, and two quick blocks take off by accident. |
| Islands | In two parts, and everywhere once he has seen Frieza's ship | On his first way he can't fly from the west to the east, or he would pass every soldier in the air. |
| Around Frieza's ship | Once he has been inside | Before, he would fly past the officers, straight to the hatch. |
| Temple, houses, inside the ship and both plains | No | Doors, artifacts and fights with bosses. |

On his first way over the islands a scene carries Goku from shore to shore, so nobody has to fly there. That stops when the sky opens. No flight reaches a shore while a scene still carries him over, a door, the corner that leads from the valley to the islands, or the place where he first sees Frieza. He has to land and walk there. The lake by Goku's house explains how to fly. In an older save past it, the first map where he can fly does.

A map can have several skies in tools/heights.py, and the first one whose flag is up counts. All of these flags belong to the story, so a second playthrough closes the maps again.

What only flying leads to: Senzu Beans on the plateau outside the temple and on a pillar in the valley, a herb on the ridge outside the temple, and herbs on the islands without a bridge in the north-west and the south-east. They are where the original has them. A flight there takes 6 to 38 of the 73 to 81 points of energy he has by then. Every flight starts with all of them, so he can always leave again.

UNVERIFIED which of the original's items are its flight charges. Kinds 0x20 and 0x21 lie on spots that suit them, such as the shores: (784, 432), (936, 376) and (824, 56) outside the temple, (216, 272), (480, 328), (856, 120) and (912, 560) in the valley, (160, 336), (296, 24), (392, 416), (576, 600) and more on the islands, and (664, 32), (136, 32) and (16, 48) in the crater.

## Choices made for the owner to review
- Namek uses the original's own maps, because Buu's Fury has no Namek. Grass and sky use the closest colors in its palette.
- The original tells of Goku's stay in a hospital but has no map for it. He wakes up in the infirmary of Buu's Fury's tournament, see tools/hospital.py. That Senzu Beans heal him there follows the show.
- The original has no save pads. One from Buu's Fury is drawn beside the landing place.
- Frieza's soldiers stand where the original has them. They are weak for their level, because they follow Goku across the whole map and shoot.
- The temple and its warp pads are the original's. Its map has more different tiles than fit, so the rarest ones look like their most similar neighbors.
- Two artifacts lie outside the temple and one is inside, as in the original. RPGClassics' walkthrough puts the first right of a pterodactyl up on the cliffs, and the second under a dinosaur. Its maps list both animals but not the artifacts, so the exact spots are this build's. The third is behind a wall there, and a looter carries it here.
- So Goku has to fly before he can go on. The explanation comes at the latest when he first sees the temple.
- Soldiers looting the temple stay beaten.
- Goku gets faster when Gregory is bopped, when the temple opens and when Frieza is beaten, about 7% each time. A fourth step is for the old man at the stepping stones, see SIDEQUESTS.md. All four are the original's. A second playthrough can't add more than these four together.
- Pterodactyls and dinosaurs stand where the original has them: six and three by the village, and three and two outside the temple. They come back when Goku does. Four dinosaurs are in the valley, but only after the Ginyu Squad, so they don't join those fights, and five pterodactyls are on the islands. The numbers for them are in tools/creatures.py, with a dinosaur about as tough as three soldiers. A scripted Goku who never blocks fell on 5 of 57 walks from the temple to the landing pad, always near the dinosaur in the east, so their strength went from 14 to 11. The animals stay where they are.
- Herbs and Senzu Beans lie where the original has them: five herbs by the village, five and a bean outside the temple, five and a bean inside it, nine and a bean in the valley, seven on the islands and two in the empty house. The twelve on the plains, where Goku fights Frieza, are left out, because his health is filled up between the forms there.
- The artifacts are new drawings, round jewels in a gold ring.
- The elder dies in his sleep once the artifacts are back, as in the original.
- The eight wall tablets in the temple keep the original's sayings in new words.
- In the original, the player flies Goku between the islands. Here a scene does it on the first way, and the player does afterwards. The original's flight charges are left out, because every flight starts with all of Goku's energy.
- Ten guard Frieza's ship, where the original has them: three soldiers, three squad leaders, three war generals and the commander. One of each rank is strong, says something as he falls, as in the original, and brings 250, 300 or 400 experience. The other officers are only as strong as a soldier and fall without a word, so that several at once aren't too much. None of the ten moves until Goku is within 60 pixels or strikes, where Frieza's other soldiers notice him from 100. With 100 most of them came running at once, and the save pad, then in the middle of them, was no place to rest. Beaten officers stay beaten. One general stands on a ledge in the north-east that nobody can walk to. All ten are gone when Goku leaves to face Frieza, because they kept pushing him off the spot he flies from.
- Goku flies forward over the water as soon as he reaches a shore. To fly back, face up at the shore and press A. When that was automatic too, fights beside the shore kept sending him back.
- The villages, the temple, the valley and the places where Frieza is near each have their own song, and so do the fights. See MUSIC.md.
- From the original, Goku remarks on three sealed houses in the village, the hole in another one, and Frieza's chair. A soldier outside the temple is too lazy to fight, and talks about the Ginyu Squad. He is gone after the temple.
- The vest from the armory fills Goku's health and gives 2 stat points. What it does in the original wasn't looked up.
- The original has nobody who explains the temple's warp pads. Without the keeper a player has 34 pads to try.
- The gardener's saplings are a side quest, as in the original. See SIDEQUESTS.md.
- The original only tells of Vegeta's fight. Here the player fights it as him. The soldiers before it are an addition, as a first try of his controls.
- In the original nobody sees how Vegeta dies or who makes the wish. Here Gohan holds Frieza off for it, against his first form, which Goku meets later too. The guards before that are an addition.
- What enemies drop while the player is someone else goes to Goku, about 100 Zenie for Vegeta's part, and each scene fills Goku's health and energy.
- Vegeta's armor has fewer drawn poses than a character of Buu's Fury, so his kick looks like his punch.
- In the original the squad can be fought in any order. Here Recoome blocks the bridge to the cliffs, and Ginyu waits for the other three.
- Burter and Jeice fight side by side, as in the show. The original has them apart.
- Ginyu does not swap bodies with Goku, as in the original game. The original has no Guldo either.
- The squad stays where it fell. Vegeta complains about that instead of finishing them off.
- Frieza's first three forms were easier than Ginyu, so they have more health and hit harder now, each form more than the one before. The last form is unchanged and stays the hardest.
- On the plains, nobody can be knocked behind the hills, where the picture hid both fighters.
- Frieza's forms each fill Goku's health when they are beaten, because the original has no save pad there either. Losing means starting again from the pad at the crater's way in.
- Krillin dies on the plains, and the Dragon Balls bring him back, as in the original.
- The Super Saiyan has no time limit in the last fight. Goku can use energy attacks as well, and hits much harder.
- Afterwards the Super Saiyan is a skill, as in Buu's Fury: choose it with L and hold B. It is separate from the Kaio-ken in OTHERWORLD.md. It uses up its own energy.
- The original ends with a few lines of text. Here they lead into scenes at Kame House and at home, and the game goes on after them.
- The credits are the ones of Buu's Fury, unchanged, because they name the people whose engine, art and music this is. There they can't be ended early after the story.
- Flying over the Earth replaces a list of places. The other places of Buu's Fury's map can be seen from the air but not entered, because they belong to its own story, and nobody else is in the air. In Buu's Fury the wastelands lie beside the Lookout. Here they are a little west of the forest village, as on the map of the Earth.
- Enemies go on fighting between two texts, and Frieza's last form could take most of Goku's health before the fight. Now he and the two forms before him only talk first, and the map loads again for the fight.
- On the dying plains nobody can walk behind the two columns of lava, where the picture hid both fighters.
- Dialogue is written fresh.

## Evidence
VERIFIED on Linux with the functions of tools/check_creatures.py and tools/check_namek.py, from saves of an earlier build at the landing and outside the temple: no way on foot leads to the red or green artifact, Goku flies to both, beats the animals on each ledge in 6 of 6 tries, carries all three to their pedestals and gets to the north hall. He reached the temple past the animals by the village in 4 of 5 walks, with 82 to 176 health left. The saplings can still be planted.
VERIFIED tools/check_frieza.py on the same emulator, going on from the ship with the same Goku, with 215 health and 22 in each stat. He wins 6 of 6 fights with each of the first three forms and 11 of 12 with the last, where he is a Super Saiyan, gets home as himself, turns into a Super Saiyan with L and B, and flies between all four places. His health does not change while Frieza talks. Captures are local/frieza-*.png.
VERIFIED by eye that the credits run to their end in a little over two minutes and that Goku is at home afterwards.
VERIFIED tools/check_vegeta.py, which tools/check_ginyu.py calls. The player is Vegeta with an empty bag, fires the Gallick Gun, and beats the soldiers in 8 of 12 fights and Recoome in 6 of 6. The story goes on when he loses to either. After each way to the end, everything a save holds of Goku but his money and the clock is as it was: his record, his bag and his skills. Captures are local/vegeta-*.png.
VERIFIED in one-off checks: Goku can save on the valley's pad afterwards and that save loads, and he can come to the valley with the Kaio-ken on and still has it when he is back. The menus as Vegeta were looked at in the game.
VERIFIED tools/check_gohan.py, which tools/check_ship.py calls, in the same way. Gohan throws the Masenko, and beats the guards in 6 of 6 fights and Frieza in 6 of 6. Captures are local/gohan-*.png.
VERIFIED in one-off series of 40 fights each: Vegeta, with 170 health and strength 14, loses 2 to the soldiers and none to Recoome, who leaves him with 40 to 130. Gohan, with 140 and strength 14, loses none to the guards and 1 of 35 to Frieza, whose series stopped there: he stood wedged beside the ship, which a step away solves, but the scripted player only punches. Losing is possible, but rare. A later series against the soldiers, from 18 moments, had Vegeta win 130 of 144: 47 of 48 when he set out in the first two seconds, and 83 of 96 when he stood there until the first blow. The check waits that long too, and its six tries once came out as 3 wins, so it has twelve now. With 240 and 230 health and strength 24 and 22, the scripted player had most of it left every time.
UNVERIFIED how hard the fights are for a person. The scripted player only punches.
VERIFIED tools/check_ginyu.py in headless mGBA 0.9.3 on Linux. Goku goes on from the temple in the same playthrough, rests at the save pad before each fight, can walk on after it, and leaves the valley with 7414 experience. Captures are local/ginyu-*.png.
VERIFIED the squad's fights from many starting moments, none of which froze. With their energy blasts Goku won 40 of 40 fights against Recoome and against Ginyu, and 39 of 40 against Burter and Jeice together. Before them it was the same. Burter's strength went from 15 to 16 and Jeice's from 13 to 16, because the pair got easier once Jeice kept his distance. tools/check_ginyu.py also stands still until each of the four hits Goku from afar.
VERIFIED that solid ground stops an energy blast. With the cells around Goku closed in the game's own collision grid for shots, none of the blasts of the squad, Raditz, Nappa or Vegeta reached him, against 13 to 51 for each fight with the grid untouched. Bosses still fire at a wall, because the engine's conditions for a plan only measure distance. Water and drops stop walkers but not shots.
VERIFIED tools/check_namek.py in headless mGBA 0.9.3 on Linux. A scripted player starts a new game and plays all chapters by the controls alone, to the end of the temple. Goku leaves Earth at 181 health, reaches the temple in 4 of 4 walks past the soldiers with 89 to 137 left, and ends the temple with 146 of 191. In each walk he takes the soldiers on at a different distance, because they stand still until he comes near. Captures are local/namek-*.png.
VERIFIED in one-off checks that fought each of Frieza's forms and Ginyu 48 times, each fight begun differently, with the Goku who played the whole story. In a middling fight his health falls to 144, 128, 108 and 56 of 209 against forms 1 to 4, and he wins 48, 48, 48 and 41. Against Ginyu it falls to 96 of 188, and he wins 48. He starts each fight a few blows short of full health, because the enemy comes at him at once. Gathering the Kaio-ken right in front of the first three forms costs more than it brings: 107, 73 and 81, with 48, 46 and 45 wins.
VERIFIED tools/check_heights.py, which the checks of Namek call: Goku flies to all five finds by the controls, takes each once, and flies back from the ridge, the plateau and the pillar. He can't take off in the valley before the squad is beaten, and is stopped on the way from the western islands to the east. Each part is undone afterwards. The Kaio-ken lasts until he lands. Captures are local/heights-*.png, and the drawings were looked at in the game.
VERIFIED in one-off checks: the ways out taken in the air lead to the next map with Goku on his feet, the shore scenes leave a flying Goku alone and still carry a walking one, and a save from before flying gets the explanation on each of the three maps.
VERIFIED in one-off checks: all three houses both ways, the way between the landing and the temple both ways, and the save pad, which fills Goku's health.
VERIFIED by tracing the temple's walls and its 34 warp pads: every looter, tablet and pedestal can be reached, and every room a pad leads to has a way back out.
VERIFIED with all ten guards at the ship, on Linux: coming from the islands, Goku saved on the pad and got into the ship in 149 of 149 walks of a first run, with two thirds of his health left on average, and in 215 of 215 of a second. Nobody comes to the pad within a minute, also after loading a save there. When they noticed him from 100 pixels and the pad was among them, he fell on 5 of 42 in a first run and on 29 of 56 in a second, measured on Windows.
VERIFIED tools/check_ship.py on the same emulator, going on from the valley with the same Goku. He reaches the ship in 4 of 4 walks and gets in in 4 of 4, visits all four rooms, rests and hears the news. Before that he beats each officer in 8 of 8 fights, starting from the save pad and fighting whoever else comes, and then goes on as if he had left them alone. His next fights with Frieza are not made easier by it. Captures are local/ship-*.png.
UNVERIFIED two strips at the top corners outside the temple, which Goku can't reach on foot, the soldiers' energy attacks up close, and how much a player enjoys the walk.
