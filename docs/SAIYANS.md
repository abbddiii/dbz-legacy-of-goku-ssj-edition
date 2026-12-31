# Saiyan chapter
The chapter after OTHERWORLD.md, from Kami's Lookout to Vegeta's escape. It follows The Legacy of Goku and is built in tools/saiyans.py. The original's beats come from the text in the owner's ZIP.

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Kami's Lookout | Kami asks if Goku is ready, and Nimbus takes him to the North woods. | He says yes |
| | North woods | It snows too hard for Nimbus, so Goku walks. Six wolves, two squirrels and a dinosaur roam around a frozen lake, where the original has them. | Any time |
| | Pepper Town | The road goes west. A TV shop shows the news about the Saiyans, and a nurse gives Goku a quick checkup, which fills his health. The bank robbers, the cafe, the homes and the workshop are beside the road, see SIDEQUESTS.md. As in the original, the road west is closed while a boy is missing in the North woods. | The boy is home |
| 2 | Wastelands | Goku feels that Piccolo, Tien, Yamcha and Chiaotzu are gone. Three Saibamen are on the way north. | Any time |
| | Army base | Three soldiers are left of the Northern army. Nobody fights here, and nothing has to be done. | Any time |
| | Before the battlefield | Goku finds where Yamcha, Tien and Chiaotzu fell, King Kai calls, and three more Saibamen stand between him and the save pad. | Any time |
| 3 | Battlefield | Goku reaches Gohan and Krillin and fights Nappa. | Nappa is beaten |
| 4 | Battlefield | Vegeta finishes Nappa off and waits. | Goku takes up the challenge |
| 5 | Battlefield | Krillin throws Goku the last Senzu Bean. The fight with Vegeta. | Vegeta is beaten |
| 6 | Battlefield | Vegeta fires his Gallick Gun at the planet. Goku pushes it back with a Kamehameha and the Kaio-ken. | The talk ends |
| 7 | Battlefield | Vegeta turns into a Great Ape. King Kai fills Goku's strength, and the fight goes straight on. | The ape is beaten |
| 8 | Battlefield | Yajirobe cuts off the tail, and Vegeta is himself again. | The talk ends |
| 9 | Battlefield | The same light turns Gohan into an ape. He knocks Vegeta down, and Krillin cuts off his tail. | The talk ends |
| 10 | Battlefield | Krillin could end it, but Goku asks him to let Vegeta go. Vegeta leaves for Namek's Dragon Balls. | The talk ends |
| 11 | Battlefield | Krillin tells of Namek, and sends Goku to a hospital. | The talk ends |
| 12 | Hospital | A nurse tells Goku not to move for months. Senzu Beans from Korin heal him. | Start of the next chapter |

## Maps and flags
| Place | Map group and number |
|---|---|
| North woods, number 16 in the original | (3, 10) |
| Pepper Town | (3, 2) with the road, (3, 1) with the bank, (3, 20) for the cafe, native |
| Bank and workshop, numbers 21 and 20 in the original | (3, 5) and (3, 6) |
| Homes west and east of the cafe, numbers 18 and 19 in the original | (3, 21) and (3, 22) |
| Wastelands | (20, 1) and (20, 6), native, without their retail people and scenes |
| Army base, number 22 in the original | (20, 10), between (20, 1) and (20, 6) |
| Battlefield, number 23 in the original | (20, 7) |

Save pads are in the North woods, where Goku lands, and on both wasteland maps, so there is one right before the battlefield.
tools/flags.py names the save flags that mark each step. 223 stays free, because the original's scripts use it. The Great Ape only stands there until everyone has spoken, because he breathed fire at Goku while the others talked. The next chapter starts once Vegeta is gone.
Enemy types 47, 48, 62 and 70 are the Saibamen, Nappa, the Great Ape and Vegeta. They fight like the retail bandit, cyborg, destroyer and cyborg, except that Nappa and Vegeta fire energy blasts from afar instead of the cyborg's thin red laser. Nappa fires two slow ones and Vegeta three in quick succession, both after lining up with Goku and standing still for half a second. Guides to the original describe energy attacks for both. The destroyer stands still until Goku is near, and again after every blow, so a player could shoot the Great Ape from afar for nothing. It now comes after Goku from the start, and breathes fire and strikes as before. tools/moves.py makes these moves.

## Choices made for the owner to review
- The road through the snow and the town is the original's, in tools/north_road.py. Goku has to walk it and to bring the lost boy home, but nothing else on it has to be done. Fighting past the wolves is up to the player too. A save from the wastelands or later goes on from there. Goku can also walk back from the wastelands to the town.
- The nurse and what people say about the news are after the original. There the nurse stands outside the bank.
- The army base is the original's own map. There it lies between a city and the battlefield. Here one map of wastelands with a save pad lies on each side of it, so that the walk is about as short. It had four maps more. Nobody can have saved on those, because they had no pad. Goku comes in from the east, so he walks through the base the other way.
- The herb of the original grows behind the barracks.
- The battlefield has the original's twelve herbs, in the same spots. Goku can eat them during the fights.
- In the original, some bushes, boxes and fences break and lay a herb bare. Here nothing breaks, and the herbs grow in plain sight.
- The battlefield is the original's own map. Its rocks and grass use the closest colors in Buu's Fury's palette.
- The original has no Saibamen. These are drawn new. There are six, each worth as much experience as two of the twelve on the longer walk, so Goku comes to Nappa as strong as before. They are gone once he has reached the Saiyans.
- The original's Great Ape only stands and walks, so its blows are lunges.
- Goku can leave any of the three fights for the save pad. When he returns, that fight starts again, and the ape's opening scene heals him again.
- Goku can use the Kaio-ken from OTHERWORLD.md, but the story does not ask for it. King Kai tells him to use the Spirit Bomb before the last fight, where he heals him as well. It is a skill and not a scene, so the player chooses whether to use it, and the end of the fight is no longer than before.
- Yajirobe's art has no walk, so he is already behind the ape when it falls.
- The two beams are a scene and not a fight. The player only watches. The original's text calls Vegeta's attack Gambit Gun, and here it has its name from the show.
- Nobody fights Gohan as an ape. The original's text doesn't say how he turns back. Here Krillin cuts off his tail.
- King Kai's call comes on the last map before the battlefield. The original has it on the way there too. Both he and Vegeta, who explains the ape form before he changes, say what they do there in new words.
- Goku's words in the wastelands are new. He speaks as he arrives, because enemies go on fighting while someone talks, and Saibamen leave him alone at that distance.
- Dialogue is written fresh.

## Evidence
VERIFIED on Linux in tools/check_north_road.py: a Goku who comes to town without the boy is turned back at the west end each time he tries, and the road is open once the boy is home. 103 saves from earlier builds load and go on. With the boy brought home first, Goku then wins 6 of 6 fights with Nappa, 12 of 12 with Vegeta and 12 of 12 with the Great Ape.
VERIFIED on Linux with the shorter walk: a scripted player plays the first three chapters by the controls alone. Goku comes to Nappa with 2820 experience and 145 of 171 health after the last three Saibamen, and wins 6 of 6 fights with Nappa, 12 of 12 with Vegeta and 12 of 12 with the Great Ape. Evidence below that names twelve Saibamen, a healing herb or more wastelands is about the longer walk before it.
VERIFIED tools/check_north_road.py in headless mGBA 0.9.3 on Linux. The scripted player beats all nine animals, which were all wolves then, crosses the town, reads the news and is healed, and walks on to the wastelands and back. It also does everything beside the road and then goes on as if it had not. 38 saves from two earlier builds load and go on, among them those from the wastelands and later. Those were loaded with the build before this one (start.gba c08f9e22), which differs only in other parts. The wolves give one more level before the Saiyans, and the fights with Nappa, Vegeta and the Great Ape are won as often as before.
VERIFIED on Linux that Gohan's change plays through in tools/check_saiyans.py, and that everyone stands where they should, seen in captures of the whole scene.
VERIFIED tools/check_saiyans.py sets the flags of a save from when the story ended with Vegeta's escape, and Goku goes on over the hospital to Dr. Brief. A real save of that kind, from the last pad in the wastelands, goes on as soon as it loads. UNVERIFIED at the first pad there, which has the same scene.
VERIFIED tools/check_saiyans.py in headless mGBA 0.9.3 on Linux. A scripted player starts a new game and plays all three chapters by the controls alone, with the health, stats and experience it earns. It never dodges or uses energy attacks. It beats all twelve Saibamen and reaches Nappa at level 6. Beginning a different way each time, it wins 6 of 6 fights with Nappa, 11 of 12 with Vegeta and 12 of 12 with the Great Ape, and ends at level 8 with 3494 experience. The two songs play and a Saibaman draws correctly. Captures are local/saiyans-*.png.
VERIFIED the same check with the Windows core at commit dc0fc2b, where Nappa, Vegeta and the Great Ape each fell in 5 of 6 fights. At commit e0143f0 Nappa fell in only 3 of 6 there. The scripted player went on punching Saibamen that the game had already removed and stuck in narrow passages, so it left some standing and came to him weaker. Both are repaired, and the Saibamen's strength went from 12 to 10, because the walk could take nearly all of Goku's health. UNVERIFIED on Windows since.
VERIFIED on Windows that one missed Saibaman decides how Nappa goes. The scripted player pushed against the healing herb in the third wasteland and never reached the Saibaman behind it. With every Saibaman beaten Goku comes with stats of 17 and won 66 of 72 fights that each began differently. With that one missed he comes with 16 and won 31 of 48. The player now remembers where something stopped it and walks around. VERIFIED on Linux from 77 spots around the herb: the old player got stuck from 15, the new one from none.
VERIFIED why Goku sometimes fell to the last three Saibamen: the scripted player had a fault, seen in all four falls that were traced. A blow can knock one to the edge of the map, where the player leaves enemies alone. It then took the map for cleared and stood still while the Saibaman came back and beat him. That lost 4 of 24 varied tries on Windows and 1 of 24 walks from the first save pad on Linux. The player now goes on fighting, and 48 of 48 such walks on Linux end with every Saibaman beaten.
VERIFIED on Linux why the wins against Vegeta swung between 6 and 12 of 12. The check stood still for up to 400 frames before each fight, while Vegeta struck, so Goku began with about 115 of 155 health. It also took a Vegeta knocked to the map's left edge for beaten. Now only the experience of a win counts, and Goku doesn't wait. From twelve playthroughs with 9 fights each he won 103 of 108. His health at the start decides it: in 48 fights each he won 47 from 155 health, 44 from 138, 38 from 104 and 33 from 87. A real Goku has just eaten a Senzu Bean and starts with all of it. A weaker one manages too: with 16 in each stat and 147 health, or 15 and 139, he won 45 of 48.
VERIFIED on Linux that the energy blasts leave both about as hard. From twelve playthroughs Goku won 107 of 108 fights with Vegeta, and 24 of 24 with Nappa. From 104 health he won 43 of 48 against Vegeta and from 87 health 42, a little more than before. Someone who never hits back for a minute, standing still or keeping on the move, loses from 11% less to 18% more health to Vegeta than before, and from 19% less to 8% more to Nappa. Both stay in sight while they fire.
VERIFIED on Linux that Goku always comes to the Great Ape with full health, because King Kai's friends lend him their strength. The check stood still before that fight until the ape had taken 60 to 70 of his 182 health, and he won 45 of 48 tries. Now it only waits until the menu opens, and he won 47 of 48 with 177 health. With all 182 he won 48 of 48.
VERIFIED on Linux that the Great Ape is about as hard now that it comes after Goku. With its strength lowered from 30 to 26 for that, he won 39 of 40 fights, as many as before.
VERIFIED on Linux that nobody can be knocked into the way out of the battlefield. A blow could carry Vegeta to the edge of the map, inside the exit, where Goku left the map before he could hit him. keep_in_reach() in tools/maps.py now walls off the edge of the maps with a strong enemy and a way out. In the same build without those walls Goku won 99 of 108, so Vegeta is as strong as before.
VERIFIED in one-off checks on Linux, with the build of commit e0143f0. Goku was walked through the exits between the wastelands and the battlefield every 8 pixels along their width, 79 crossings, and none left him stuck. Random input from nine points of the chapter, with his health held up, never left its maps or stopped the game. Losing to Nappa, Vegeta or the Great Ape plays the losing song and returns to the title. Goku can walk out of each fight, save on the pad and load that save, and the same fight and song start again when he returns. The maps' own song comes back after each fight.
VERIFIED in a one-off check that walked from the first save pad to the last wasteland 24 times, begun at different moments. Goku came through 24 of 24 times with 94 to 129 of about 150 health. Before the herb, and with one Saibaman behind a rock, it was 22 of 24 with as little as 33.
VERIFIED in one-off checks on Linux: every way in and out of the army base, walked at 28 places along its two exits. tools/check_saiyans.py also speaks to the three soldiers and picks the herb, then goes on as if Goku had left them. The original keeps a wall across the road until its story opens it, and here it is open from the start.
VERIFIED in one-off checks: the way back from the battlefield to the save pad and in again before Vegeta's fight, and the way back out of the last wasteland map.
VERIFIED fixed: walking back from the battlefield to the save pad put Goku inside the rocks beside the gate, where he could not move in any direction. This came in with commit 08b4232. He now arrives in the gap, and tools/check_ways.py finds such spots on every map of the story.
UNVERIFIED how much a player enjoys the fights, how the songs suit the fights, and the two sound effects.
Known flaw: an enemy that is knocked into a notch in a wall can stay there until Goku moves to another side, as in the first chapter.
