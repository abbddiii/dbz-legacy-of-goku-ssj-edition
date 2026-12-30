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

## Maps and flags
All maps are native, without their retail people and scenes. Save pads stay, at the landing and the Lookout among others.
| Place | Map group and number |
|---|---|
| Snake Way | (1, 2), then (1, 1) |
| HFIL landing and wilds | (18, 1), (18, 2), (18, 3), (18, 5), (18, 6) |
| HFIL orchard, and an empty arena and grove behind it | (18, 9), (18, 10), (18, 11) |
| HFIL side path | (18, 12) to (18, 14) |
| King Kai's planet, number 13 in the original | (1, 14) |
| Kami's Lookout | (6, 1) |

Goku can't cross the ledges and walls on (18, 4), (18, 7) and (18, 8), so the exits go around those maps.
Story flags 169 to 186, 216 and 217 are used. They are named in tools/otherworld.py. The next chapter starts at 218.

## Choices made for the owner to review
- King Kai's planet is the original's map, with its road, car and house. Buu's Fury has none. Colors are the closest ones in Buu's Fury's palette. Walking off one side comes back on the other.
- The house and garage have no way in yet.
- Goku already knows the Kamehameha, which the original teaches here, so King Kai gives stat points instead.
- One enemy type, the zombie (66), weakened for level 4. The retail ghost was tried and hit from too far away.
- The fruit has no picture. Goku eats it from the big tree.
- Dialogue is written fresh.

## Evidence
VERIFIED tools/check_otherworld.py in headless mGBA 0.9.3 on Linux. A new game that begins in King Yemma's office with level 4 stats is played by a scripted player through every scene above. It walks the whole way with its health held up, and beats one zombie with 136 of 142 health left. The stat points arrive and the halo goes. Captures are local/otherworld-*.png.
VERIFIED in one-off checks: the side path both ways, every way back from the orchard to the landing, all four edges of King Kai's planet, and that the fruit can't be taken before Goz is caught. A save made on the pads at the landing and at the Lookout loads back in the same place.
VERIFIED with real health in one-off fights: a level 4 Goku beats three zombies on the side path and has 98 of 142 left.
UNVERIFIED the planet's name on screen, how much a player enjoys the chases, and sound.
