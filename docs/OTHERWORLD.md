# Other World chapter
The chapter after RADITZ.md, from King Yemma's office to Kami's Lookout. It follows The Legacy of Goku and is built in tools/otherworld.py. The original's beats come from the text in the owner's ZIP. The Saiyan fight is the next chapter.

## Scenes
| # | Place | What happens | Goku can move on when |
|---|---|---|---|
| 1 | Snake Way | A long walk. The road repeats once, then Goku mistakes something for a noodle and falls. | He falls |
| 2 | HFIL, landing | Mez, an ogre, says there is no way up, but his friend Goz might help whoever beats him in a race. | Any time |
| 3 | HFIL, wilds | Goz runs off twice and gives up beside the water. | He has caught Goz |
| 4 | HFIL, orchard | Goku eats King Yemma's fruit. Goz was joking, and lets him leave in return for silence. | He has eaten the fruit |
| 5 | King Kai's planet | Catch Bubbles, then bop Gregory. Each runs off twice. | Both are caught |
| 6 | King Kai's planet | Goku gets 10 stat points and news of the wish that revives him. | The talk ends |
| 7 | Kami's Lookout | The halo is gone. Kami sends him to his friends. | Start of the next chapter |

A path from the landing leads up through three clearings with zombies, for players who want to grow stronger.
Below the orchard is a grove with a save pad, where Raditz waits for a rematch. Beating him alone gives 5 stat points. Goku can leave HFIL without meeting him. Goz mentions him after the race.

## Maps and flags
Princess Snake, the lost spirits, Korin, Mr. Popo and Pepper Town are optional, see SIDEQUESTS.md.

All maps are native, without their retail people and scenes. Save pads stay, at the landing and the Lookout among others.
| Place | Map group and number |
|---|---|
| Snake Way | (1, 2), then (1, 1) |
| HFIL landing and wilds | (18, 1), (18, 2), (18, 3), (18, 5), (18, 6) |
| HFIL orchard and grove | (18, 9), (18, 11) |
| HFIL side path | (18, 12) to (18, 14) |
| King Kai's planet, number 13 in the original | (1, 14) |
| Inside his house, number 14 in the original | (1, 15) |
| Kami's Lookout | (6, 1) |

Goku can't cross the ledges and walls on (18, 4), (18, 7) and (18, 8), so the exits go around those maps. They also go around the maze on (18, 10), whose spikes and boulders only open in the retail story.
Story flags 169 to 186, 216 and 217 are used. The rematch uses 300 to 302, away from the story's flags so that chapters can grow. Save flags end at 447, see TOOLING.md. All are named in tools/otherworld.py. The next chapter starts at 218.

## Choices made for the owner to review
- King Kai's planet is the original's map, with its road, car and house. Buu's Fury has none. Colors are the closest ones in Buu's Fury's palette. Walking off one side comes back on the other.
- King Kai's house is the original's room. Lunch on the table fills Goku's health and energy, as often as he likes. The original's garage has no room, so it stays locked.
- Goku already knows the Kamehameha, which the original teaches here, so King Kai gives stat points instead.
- One enemy type, the zombie (66), tuned for the level 4 Goku who beat Raditz. There are two on the ledge and two on the shore. Three on the shore killed Goku in three of four test runs. On the last side path one stood so close to the way in that it could knock Goku back out, so it was moved up. The retail ghost was tried and hit from too far away.
- The rematch is new. The original has no Raditz in HFIL. He fights exactly as he did on Earth.
- The fruit has no picture. Goku eats it from the big tree.
- Dialogue is written fresh.

## Evidence
VERIFIED tools/check_otherworld.py in headless mGBA 0.9.3 on Linux, and with the Windows core. A scripted player starts a new game, beats Raditz, and carries the health, stats and experience earned there through every scene above. Apart from one change of health before lunch, it uses the controls alone. Goku arrives with 128 of 128 health, leaves the ledge with 120 of 136 and the shore with 113. He rests on the save pad in the grove, which lies on the way to Raditz, and then beats him alone in four of four fights that each begin differently. Without that rest it depends on how hurt he arrives: from 34 health he won 3 of 48, from 73 health 36 of 48. Lunch in King Kai's house fills his health, which the check first sets to 20 in memory. The stat points arrive and the halo goes. Captures are local/otherworld-*.png.
VERIFIED in one-off checks: the side path both ways, every way back from the orchard to the landing, all four edges of King Kai's planet, the way out of King Kai's house from seven spots across the room, and that the fruit can't be taken before Goz is caught. A save made on the pads at the landing and at the Lookout loads back in the same place.
VERIFIED in one-off runs with different timing, from the landing with that same Goku: four of four cleared the ledge and the shore and had 85 of 124 left, and four of four cleared the side path, where health fell as low as 68 before the last zombie brought level 5.
VERIFIED in one-off fights: a Goku who comes to Raditz with 43 of 124 health, without using the pad, wins five of eight.
UNVERIFIED the planet's name on screen, how much a player enjoys the chases, and how its music seems to a listener.
